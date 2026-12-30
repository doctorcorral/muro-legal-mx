#!/usr/bin/env python3
"""Genera en muro/hechos_2027.muro el bloque de personas de juguete del libro 2027 y sus hechos
(los `param` de resico_113E_2027.muro). Igual que gen_personas.py: Muro no tiene comodín en
`match`, así que cada hecho enumera todas las personas. El bloque va entre las marcas
«-- BEGIN personas 2027 (generado …)» y «-- END personas 2027»."""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(ROOT, 'muro', 'hechos_2027.muro')

PERSONAS = [
 ('fisica', 'persona física de juguete: 1,200,000.00 en el ejercicio anterior, sin exclusiones'),
 ('moral', 'persona moral'),
 ('fisica-entre-topes', '4,000,000.00 en el ejercicio anterior: excede el tope 2026, cabe en el 2027'),
 ('fisica-tope', 'ingresos propios exactamente en el límite 2027: 5,000,000.00'),
 ('fisica-sobre-tope', 'un centavo sobre el límite 2027: 5,000,000.01'),
 ('fisica-inicia-tope', 'p2: inicia actividades; estimación anualizada 5,000,000.00 (exacto)'),
 ('fisica-inicia-sobre', 'p2: inicia actividades; estimación anualizada 5,000,000.01'),
 ('fisica-salario-tope', 'p6: 3,000,000.00 de actividad + 2,000,000.00 de salarios: suma exacta en el límite'),
 ('fisica-salario-sobre', 'p6: 3,000,000.00 de actividad + 2,000,000.01 de salarios'),
 ('fisica-socia', 'p8 fr. I: socia de una persona moral'),
 ('fisica-reanuda-tope', '113-H fr. II: reanuda; CFDI del ejercicio anterior 5,000,000.00 (exacto)'),
 ('fisica-reanuda-sobre', '113-H fr. II: reanuda; CFDI del ejercicio anterior 5,000,000.01'),
 ('fisica-salio-incumplimiento-vuelve', 'p7 2027: salió por incumplimiento; ejercicio siguiente, al corriente, dentro del límite (en 2026 nunca volvía)'),
 ('fisica-salio-mismo-ejercicio', 'p7 2027: salió y pide volver en el mismo ejercicio'),
 ('fisica-salio-sin-corriente', 'p7 2027: salió; ejercicio siguiente, dentro del límite, no se encuentra al corriente'),
 ('fisica-salio-sobre', 'p7 2027: salió; ingresos obtenidos del ejercicio anterior 5,000,000.01'),
 ('fisica-exceso', 'p3: ingresos del ejercicio 5,000,000.01: sale; pagos transcurridos definitivos'),
 ('fisica-incumple-113G', 'p3: incumple el 113-G; sale, mes no fijado por el p3'),
 ('fisica-exceso-y-113G', 'p3: excede y además incumple el 113-G'),
 ('fisica-agro-exenta', 'p9: 100 % agropecuaria, 1,000,000.00 (exacto); CFDI con leyenda'),
 ('fisica-agro-sobre', 'p9: 100 % agropecuaria, 1,000,000.01'),
 ('fisica-agro-entre', 'p9: 100 % agropecuaria, 950,000.00: exenta en 2027 (en 2026 excedía 900,000)'),
 ('fisica-socia-3139', 'socia en un supuesto de la regla 3.13.9 y presentó la aclaración SOC_ACC_3.13.9'),
 ('fisica-socia-3139-sin-aclaracion', 'socia en un supuesto de la regla 3.13.9, sin aclaración'),
 ('fisica-parcial-3133', 'regla 3.13.3 p1: no opta por la totalidad de sus actividades'),
 ('fisica-agro-activo', 'regla 3.13.24: 800,000.00 agropecuarios y 100,000.00 de activo fijo afecto; total 900,000.00'),
 ('fisica-agro-activo-no', 'regla 3.13.24, negativa: hay otro ingreso además del activo fijo; no cierra el 100 %'),
 ('fisica-agro-pension', 'regla 3.13.25: 800,000.00 agropecuarios y 100,000.00 del art. 93 fr. IV'),
 ('fisica-agro-pension-no', 'regla 3.13.25, negativa: la pensión no explica todo lo que no es agropecuario'),
 ('fisica-agro-exenta-sin-leyenda', 'p9: 100 % agropecuaria, 1,000,000.00; CFDI sin la leyenda de la 3.13.26'),
]
NAMES = [p for p, _ in PERSONAS]
T, F_ = 'true', 'false'
def u(x): return f'toU64 {x}'
SALIO = ['fisica-salio-incumplimiento-vuelve', 'fisica-salio-mismo-ejercicio', 'fisica-salio-sin-corriente', 'fisica-salio-sobre']
HECHOS = [
 ('es-persona-fisica', 'Bool', T, {'moral': F_}),
 ('realiza-unicamente-actividades-113E-p1', 'Bool', T, {'fisica-salario-tope': F_, 'fisica-salario-sobre': F_}),
 ('realiza-unicamente-actividades-113E-aparte-de-cap-I-VI', 'Bool', T, {}),
 ('ingresos-propios-ejercicio-anterior-centavos', 'U64', u(120000000),
  {'fisica-entre-topes': u(400000000), 'fisica-tope': u(500000000), 'fisica-sobre-tope': u(500000001),
   'fisica-salario-tope': u(300000000), 'fisica-salario-sobre': u(300000000)}),
 ('inicia-actividades', 'Bool', F_, {'fisica-inicia-tope': T, 'fisica-inicia-sobre': T}),
 ('ingresos-estimados-anualizados-centavos', 'U64', u(0), {'fisica-inicia-tope': u(500000000), 'fisica-inicia-sobre': u(500000001)}),
 ('ingresos-capitulos-I-VI-ejercicio-anterior-centavos', 'U64', u(0),
  {'fisica-salario-tope': u(200000000), 'fisica-salario-sobre': u(200000001)}),
 ('es-socio-accionista-o-integrante-de-persona-moral', 'Bool', F_,
  {'fisica-socia': T, 'fisica-socia-3139': T, 'fisica-socia-3139-sin-aclaracion': T}),
 ('es-parte-relacionada-art-90', 'Bool', F_, {}),
 ('residente-extranjero-con-establecimiento-permanente', 'Bool', F_, {}),
 ('ingresos-regimenes-fiscales-preferentes', 'Bool', F_, {}),
 ('percibe-ingresos-art-94-fr-III-IV-V-VI', 'Bool', F_, {}),
 ('ingresos-resico-ejercicio-centavos', 'U64', u(0),
  {'fisica-tope': u(500000000), 'fisica-exceso': u(500000001), 'fisica-exceso-y-113G': u(500000001)}),
 ('incumple-obligaciones-113G', 'Bool', F_, {'fisica-incumple-113G': T, 'fisica-exceso-y-113G': T}),
 ('supuesto-113I-p1', 'Bool', F_, {}),
 ('dejo-de-tributar-antes', 'Bool', F_, {n: T for n in SALIO}),
 ('ejercicio-posterior-al-de-la-salida', 'Bool', F_,
  {'fisica-salio-incumplimiento-vuelve': T, 'fisica-salio-sin-corriente': T, 'fisica-salio-sobre': T}),
 ('ingresos-obtenidos-ejercicio-anterior-p7-centavos', 'U64', u(120000000),
  {'fisica-salio-incumplimiento-vuelve': u(500000000), 'fisica-salio-sobre': u(500000001)}),
 ('se-encuentra-al-corriente-p7', 'Bool', T, {'fisica-salio-sin-corriente': F_}),
 ('activo-en-rfc', 'Bool', T, {}),
 ('reanuda-actividades', 'Bool', F_, {'fisica-reanuda-tope': T, 'fisica-reanuda-sobre': T}),
 ('ingresos-cfdi-ejercicio-anterior-centavos', 'U64', u(120000000),
  {'fisica-reanuda-tope': u(500000000), 'fisica-reanuda-sobre': u(500000001)}),
 ('al-corriente-32D', 'Bool', T, {}),
 ('en-listado-69B-p4', 'Bool', F_, {}),
 ('ingresos-totales-ejercicio-centavos', 'U64', u(120000000),
  {'fisica-agro-exenta': u(100000000), 'fisica-agro-sobre': u(100000001), 'fisica-agro-entre': u(95000000),
   'fisica-agro-activo': u(90000000), 'fisica-agro-activo-no': u(90000000),
   'fisica-agro-pension': u(90000000), 'fisica-agro-pension-no': u(90000000),
   'fisica-agro-exenta-sin-leyenda': u(100000000)}),
 ('ingresos-agropecuarios-ejercicio-centavos', 'U64', u(0),
  {'fisica-agro-exenta': u(100000000), 'fisica-agro-sobre': u(100000001), 'fisica-agro-entre': u(95000000),
   'fisica-agro-activo': u(80000000), 'fisica-agro-activo-no': u(80000000),
   'fisica-agro-pension': u(80000000), 'fisica-agro-pension-no': u(70000000),
   'fisica-agro-exenta-sin-leyenda': u(100000000)}),
 # RMF 2027
 ('en-supuesto-regla-3-13-9', 'Bool', F_,
  {'fisica-socia-3139': T, 'fisica-socia-3139-sin-aclaracion': T}),
 ('presento-aclaracion-SOC-ACC-3-13-9', 'Bool', F_, {'fisica-socia-3139': T}),
 ('opta-por-totalidad-actividades-3-13-3', 'Bool', T, {'moral': F_, 'fisica-parcial-3133': F_}),
 ('ingresos-enajenacion-activos-fijos-afectos-centavos', 'U64', u(0),
  {'fisica-agro-activo': u(10000000), 'fisica-agro-activo-no': u(5000000)}),
 ('ingresos-art-93-fr-IV-centavos', 'U64', u(0),
  {'fisica-agro-pension': u(10000000), 'fisica-agro-pension-no': u(10000000)}),
 ('cfdi-senala-exencion-113E-p9', 'Bool', F_,
  {'fisica-agro-exenta': T, 'fisica-agro-entre': T, 'fisica-agro-activo': T,
   'fisica-agro-activo-no': T, 'fisica-agro-pension': T, 'fisica-agro-pension-no': T,
   'fisica-agro-sobre': T}),
]

def block():
    w = max(len(n) for n in NAMES)
    out = ['-- BEGIN personas 2027 (generado por scripts/gen_personas_2027.py; no editar a mano)', 'data Persona : Type where']
    out += [f'  {n.ljust(w)} : Persona   -- {c}' for n, c in PERSONAS]
    for name, ty, dflt, over in HECHOS:
        assert set(over) <= set(NAMES), (name, set(over) - set(NAMES))
        out += ['', f'def {name} : run Π (+ c : Persona) → {ty} :=', '  λ (+ c : Persona) →',
                f'    match c motive (λ _ → {ty})']
        out += [f'      | {n} => {over.get(n, dflt)}' for n in NAMES]
    out.append('-- END personas 2027')
    return '\n'.join(out)

src = open(F, encoding='utf-8').read()
src = re.sub(r'-- BEGIN personas 2027.*?-- END personas 2027', lambda m: block(), src, flags=re.S)
open(F, 'w', encoding='utf-8').write(src)
print(len(PERSONAS), 'personas,', len(HECHOS), 'hechos')
