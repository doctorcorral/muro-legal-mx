#!/usr/bin/env python3
"""Genera en muro/hechos.muro el bloque de personas de juguete y sus hechos (los `param` de
resico_113E.muro indexados por Persona). Muro no tiene comodín en `match`, así que cada hecho
enumera todas las personas; aquí se escribe solo lo que difiere del valor por defecto.
El bloque va entre las marcas «-- BEGIN personas (generado …)» y «-- END personas»."""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(ROOT, 'muro', 'hechos.muro')

# (nombre, comentario)
PERSONAS = [
 ('fisica', 'persona física de juguete: 1,200,000.00 en el ejercicio anterior, sin exclusiones'),
 ('moral', 'persona moral'),
 ('fisica-tope', 'ingresos propios exactamente en el límite: 3,500,000.00'),
 ('fisica-sobre-tope', 'un centavo sobre el límite: 3,500,000.01'),
 ('fisica-socia', 'socia de una persona moral (p8 fr. I), sin supuesto de la regla 3.13.9'),
 ('fisica-salario-tope', '2,000,000.00 de actividad + 1,500,000.00 de salarios: suma exacta en el límite (p6)'),
 ('fisica-salario-sobre', '2,000,000.00 de actividad + 1,500,000.01 de salarios: un centavo sobre el límite (p6)'),
 ('fisica-salario-socia', 'como fisica-salario-tope, pero además socia de una persona moral: el p6 no salta el p8'),
 ('fisica-incumple-113G', 'incumple una obligación del 113-G'),
 ('fisica-113I-p1', 'omitió tres o más pagos mensuales o la anual (113-I p1)'),
 ('fisica-inactiva-rfc', '113-H fr. I: no está activa en el RFC'),
 ('fisica-reanuda-tope', '113-H fr. II: reanuda actividades; CFDI del ejercicio anterior 3,500,000.00 (exacto)'),
 ('fisica-reanuda-sobre', '113-H fr. II: reanuda actividades; CFDI del ejercicio anterior 3,500,000.01'),
 ('fisica-sin-32D', '113-H fr. III: no está al corriente (CFF 32-D)'),
 ('fisica-69B', '113-H fr. IV: aparece en el listado del CFF 69-B p4'),
 ('fisica-salio-incumplimiento', '113-E p7: salió antes por incumplimiento (nunca vuelve)'),
 ('fisica-salio-exceso-vuelve', '113-E p7: salió por exceso; ejercicio anterior 3,500,000.00 (exacto) y al corriente'),
 ('fisica-salio-exceso-sin-corriente', '113-E p7: salió por exceso; dentro del límite pero no estuvo al corriente'),
 ('fisica-salio-exceso-sobre', '113-E p7: salió por exceso; ingresos obtenidos del ejercicio anterior 3,500,000.01'),
 ('fisica-salio-ambos', '113-E p7: salió por exceso y por incumplimiento; dentro del límite y al corriente'),
 ('fisica-estimulo', '113-I p3: aplica conjuntamente otro tratamiento con beneficios o estímulos'),
 ('fisica-agro-exenta', '113-E p9: 100 % agropecuaria, 900,000.00 (exacto) en el ejercicio'),
 ('fisica-agro-sobre', '113-E p9: 100 % agropecuaria, 900,000.01 en el ejercicio'),
 ('fisica-agro-99', '113-E p10: 99 % agropecuaria (891,000.00 de 900,000.00): no es exclusiva'),
 ('fisica-socia-3139', 'socia en un supuesto de la regla 3.13.9 y presentó la aclaración SOC_ACC_3.13.9'),
 ('fisica-socia-3139-sin-aclaracion', 'socia en un supuesto de la regla 3.13.9, sin aclaración'),
 ('fisica-parte-relacionada-3139', 'como fisica-socia-3139, pero además parte relacionada (art. 90)'),
 ('fisica-parcial-3133', 'regla 3.13.3 p1: no opta por la totalidad de sus actividades'),
 ('fisica-inicia-tope', '113-E p2: inicia actividades; estimación anualizada 3,500,000.00 (exacto)'),
 ('fisica-inicia-sobre', '113-E p2: inicia actividades; estimación anualizada 3,500,000.01'),
 ('fisica-parte-relacionada', '113-E p8 fr. I, segundo supuesto: parte relacionada (art. 90), no socia'),
 ('fisica-extranjera-ep', '113-E p8 fr. II: residente en el extranjero con establecimiento permanente'),
 ('fisica-rfp', '113-E p8 fr. III: ingresos sujetos a regímenes fiscales preferentes'),
 ('fisica-art94', '113-E p8 fr. IV: ingresos del art. 94 fr. III a VI'),
 ('fisica-agro-bajo', '113-E p9: 100 % agropecuaria, 100,000.00 en el ejercicio (bajo 900,000)'),
 ('fisica-agro-activo', 'regla 3.13.24: 800,000.00 agropecuarios y 100,000.00 de activo fijo afecto; total 900,000.00'),
 ('fisica-agro-activo-no', 'regla 3.13.24, negativa: hay otro ingreso además del activo fijo; no cierra el 100 %'),
 ('fisica-agro-pension', 'regla 3.13.25: 800,000.00 agropecuarios y 100,000.00 del art. 93 fr. IV'),
 ('fisica-agro-pension-no', 'regla 3.13.25, negativa: la pensión no explica todo lo que no es agropecuario'),
 ('fisica-agro-cero', '113-E p10: total 0 y agropecuario 0; el modelo lo trata como exclusivo'),
 ('fisica-exceso-y-113G', '113-E p3: a la vez excedió el tope e incumple el 113-G; las dos causas quedan; el exceso no apaga al 113-G'),
]
NAMES = [p for p, _ in PERSONAS]
T, F_ = 'true', 'false'
def u(x): return f'toU64 {x}'

# (param, tipo, defecto, {persona: valor})
HECHOS = [
 ('es-persona-fisica', 'Bool', T, {'moral': F_}),
 ('realiza-unicamente-actividades-113E-p1', 'Bool', T,
  {'fisica-salario-tope': F_, 'fisica-salario-sobre': F_, 'fisica-salario-socia': F_}),
 ('realiza-unicamente-actividades-113E-aparte-de-cap-I-VI', 'Bool', T, {}),
 ('ingresos-propios-ejercicio-anterior-centavos', 'U64', u(120000000),
  {'fisica-tope': u(350000000), 'fisica-sobre-tope': u(350000001), 'fisica-salario-tope': u(200000000),
   'fisica-salario-sobre': u(200000000), 'fisica-salario-socia': u(200000000), 'fisica-salio-exceso-vuelve': u(350000000),
   'fisica-agro-bajo': u(10000000), 'fisica-agro-cero': u(0)}),
 ('inicia-actividades', 'Bool', F_, {'fisica-inicia-tope': T, 'fisica-inicia-sobre': T}),
 ('ingresos-estimados-anualizados-centavos', 'U64', u(0), {'fisica-inicia-tope': u(350000000), 'fisica-inicia-sobre': u(350000001)}),
 ('ingresos-capitulos-I-VI-ejercicio-anterior-centavos', 'U64', u(0),
  {'fisica-salario-tope': u(150000000), 'fisica-salario-sobre': u(150000001), 'fisica-salario-socia': u(150000000)}),
 ('es-socio-accionista-o-integrante-de-persona-moral', 'Bool', F_,
  {'fisica-socia': T, 'fisica-salario-socia': T, 'fisica-socia-3139': T, 'fisica-socia-3139-sin-aclaracion': T,
   'fisica-parte-relacionada-3139': T}),
 ('es-parte-relacionada-art-90', 'Bool', F_, {'fisica-parte-relacionada-3139': T, 'fisica-parte-relacionada': T}),
 ('residente-extranjero-con-establecimiento-permanente', 'Bool', F_, {'fisica-extranjera-ep': T}),
 ('ingresos-regimenes-fiscales-preferentes', 'Bool', F_, {'fisica-rfp': T}),
 ('percibe-ingresos-art-94-fr-III-IV-V-VI', 'Bool', F_, {'fisica-art94': T}),
 ('ingresos-resico-ejercicio-centavos', 'U64', u(0),
  {'fisica-tope': u(350000000), 'fisica-sobre-tope': u(350000001), 'fisica-exceso-y-113G': u(350000001)}),
 ('incumple-obligaciones-113G', 'Bool', F_, {'fisica-incumple-113G': T, 'fisica-exceso-y-113G': T}),
 ('supuesto-113I-p1', 'Bool', F_, {'fisica-113I-p1': T}),
 ('salio-antes-por-incumplimiento', 'Bool', F_, {'fisica-salio-incumplimiento': T, 'fisica-salio-ambos': T}),
 ('salio-antes-por-exceso', 'Bool', F_,
  {'fisica-salio-exceso-vuelve': T, 'fisica-salio-exceso-sin-corriente': T, 'fisica-salio-exceso-sobre': T, 'fisica-salio-ambos': T}),
 # por defecto igual a los ingresos propios (juguete); el caso «sobre» aísla el p7: sus ingresos
 # propios (los del p1) quedan en 1,200,000.00 y los «obtenidos» del p7 pasan el límite.
 ('ingresos-obtenidos-ejercicio-anterior-p7-centavos', 'U64', u(120000000),
  {'fisica-tope': u(350000000), 'fisica-sobre-tope': u(350000001), 'fisica-salario-tope': u(350000000),
   'fisica-salario-sobre': u(350000001), 'fisica-salario-socia': u(350000000),
   'fisica-salio-exceso-vuelve': u(350000000), 'fisica-salio-exceso-sobre': u(350000001),
   'fisica-agro-bajo': u(10000000), 'fisica-agro-cero': u(0)}),
 ('estuvo-al-corriente-p7', 'Bool', T, {'fisica-salio-exceso-sin-corriente': F_}),
 ('activo-en-rfc', 'Bool', T, {'fisica-inactiva-rfc': F_}),
 ('reanuda-actividades', 'Bool', F_, {'fisica-reanuda-tope': T, 'fisica-reanuda-sobre': T}),
 # el caso «sobre» aísla la fr. II: ingresos propios (p1) de 1,200,000.00, CFDI de 3,500,000.01
 ('ingresos-cfdi-ejercicio-anterior-centavos', 'U64', u(120000000),
  {'fisica-tope': u(350000000), 'fisica-sobre-tope': u(350000001), 'fisica-reanuda-tope': u(350000000),
   'fisica-reanuda-sobre': u(350000001), 'fisica-agro-bajo': u(10000000), 'fisica-agro-cero': u(0)}),
 ('al-corriente-32D', 'Bool', T, {'fisica-sin-32D': F_}),
 ('en-listado-69B-p4', 'Bool', F_, {'fisica-69B': T}),
 ('aplica-otros-tratamientos-con-beneficios-o-estimulos', 'Bool', F_, {'fisica-estimulo': T}),
 ('ingresos-totales-ejercicio-centavos', 'U64', u(120000000),
  {'fisica-agro-exenta': u(90000000), 'fisica-agro-sobre': u(90000001), 'fisica-agro-99': u(90000000),
   'fisica-agro-bajo': u(10000000), 'fisica-agro-activo': u(90000000), 'fisica-agro-activo-no': u(90000000),
   'fisica-agro-pension': u(90000000), 'fisica-agro-pension-no': u(90000000), 'fisica-agro-cero': u(0)}),
 ('ingresos-agropecuarios-ejercicio-centavos', 'U64', u(0),
  {'fisica-agro-exenta': u(90000000), 'fisica-agro-sobre': u(90000001), 'fisica-agro-99': u(89100000),
   'fisica-agro-bajo': u(10000000), 'fisica-agro-activo': u(80000000), 'fisica-agro-activo-no': u(80000000),
   'fisica-agro-pension': u(80000000), 'fisica-agro-pension-no': u(70000000)}),
 ('ingresos-enajenacion-activos-fijos-afectos-centavos', 'U64', u(0),
  {'fisica-agro-activo': u(10000000), 'fisica-agro-activo-no': u(5000000)}),
 ('ingresos-art-93-fr-IV-centavos', 'U64', u(0),
  {'fisica-agro-pension': u(10000000), 'fisica-agro-pension-no': u(10000000)}),
 ('cfdi-senala-exencion-113E-p9', 'Bool', F_,
  {'fisica-agro-bajo': T, 'fisica-agro-sobre': T, 'fisica-agro-activo': T, 'fisica-agro-activo-no': T,
   'fisica-agro-pension': T, 'fisica-agro-pension-no': T}),
 ('en-supuesto-regla-3-13-9', 'Bool', F_,
  {'fisica-socia-3139': T, 'fisica-socia-3139-sin-aclaracion': T, 'fisica-parte-relacionada-3139': T}),
 ('presento-aclaracion-SOC-ACC-3-13-9', 'Bool', F_, {'fisica-socia-3139': T, 'fisica-parte-relacionada-3139': T}),
 ('opta-por-totalidad-actividades-3-13-3', 'Bool', T, {'fisica-parcial-3133': F_}),
]

def block():
    w = max(len(n) for n in NAMES)
    out = ['-- BEGIN personas (generado por scripts/gen_personas.py; no editar a mano)', 'data Persona : Type where']
    out += [f'  {n.ljust(w)} : Persona   -- {c}' for n, c in PERSONAS]
    for name, ty, dflt, over in HECHOS:
        assert set(over) <= set(NAMES), (name, set(over) - set(NAMES))
        out += ['', f'def {name} : run Π (+ c : Persona) → {ty} :=', '  λ (+ c : Persona) →',
                f'    match c motive (λ _ → {ty})']
        out += [f'      | {n} => {over.get(n, dflt)}' for n in NAMES]
    out.append('-- END personas')
    return '\n'.join(out)

src = open(F, encoding='utf-8').read()
if '-- BEGIN personas' in src:
    src = re.sub(r'-- BEGIN personas.*?-- END personas', lambda m: block(), src, flags=re.S)
else:
    a = src.index('data Persona : Type where')
    b = src.index('data Periodo : Type where')
    c = src.index('-- ------------------------------------------------------------------ flujos de meses de juguete')
    periodo = src[b:src.index('\n\n', b)]
    src = src[:a] + block() + '\n\n' + periodo + '\n\n' + src[c:]
open(F, 'w', encoding='utf-8').write(src)
print(len(PERSONAS), 'personas,', len(HECHOS), 'hechos')
