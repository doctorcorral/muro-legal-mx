#!/usr/bin/env python3
"""Genera graph/flags.json: banderas del piloto (1–12; la 10 está retirada), con citas extraídas por script
de los archivos descargados (no se teclea texto legal a mano)."""
import json, os, re, unicodedata, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def src(rel):
    return open(os.path.join(ROOT, rel), encoding='utf-8', errors='replace').read().lstrip('\ufeff')
SOURCES = {
  'LISR_consolidada': ('corpus/doc_txt/LISR.txt', 'https://www.diputados.gob.mx/LeyesBiblio/doc/LISR.doc', 'Última reforma DOF 13-11-2026 (vigor 1-ene-2027)'),
  'LISR_2021_decreto': ('corpus/reformas/LISR_ref07_12nov21.txt', 'https://www.diputados.gob.mx/LeyesBiblio/ref/lisr/LISR_ref07_12nov21.doc', 'Decreto DOF 12-11-2021 (texto vigente 2022–2026 para la Sección IV)'),
  'LISR_2026_decreto': ('corpus/reformas/LISR_ref09_13nov26.txt', 'https://www.diputados.gob.mx/LeyesBiblio/ref/lisr/LISR_ref09_13nov26.doc', 'Decreto DOF 13-11-2026 (vigor 1-ene-2027)'),
  'CFF_consolidado': ('corpus/doc_txt/CFF.txt', 'https://www.diputados.gob.mx/LeyesBiblio/doc/CFF.doc', 'Última reforma DOF 09-04-2026'),
  'RMF2026': ('corpus/rmf/RMF2026_raw.txt', 'https://dof.gob.mx/2025/SHCP/SHCP_281225_01.pdf', 'RMF 2026, DOF 28-12-2025'),
}
TEXT = {k: src(v[0]) for k, v in SOURCES.items()}
def norm_with_map(s):
    out, idx = [], []
    prev_space = False
    for i, ch in enumerate(s):
        if ch.isspace():
            if prev_space: continue
            out.append(' '); idx.append(i); prev_space = True
        else:
            out.append(ch); idx.append(i); prev_space = False
    return ''.join(out), idx
NORM = {k: norm_with_map(v) for k, v in TEXT.items()}
PAGEHDR = re.compile(r'\s*(?:\d{1,4}\s+)?(?:DIARIO OFICIAL\s+)?(?:(?:Domingo|Lunes|Martes|Miércoles|Jueves|Viernes|Sábado) \d+ de \w+ de 20\d\d)?\s*(?:\d{1,4})?\s*')

def cite(source, snippet, occurrence=1, window=None, calif=None):
    """Localiza `snippet` (con espacios normalizados) y devuelve la cita con líneas."""
    n, idx = NORM[source]
    pat = r'\s+'.join(re.escape(w) for w in snippet.split())
    ms = list(re.finditer(pat, n))
    if window:
        a, b = window
        ms = [m for m in ms if a <= idx[m.start()] and idx[m.end() - 1] < b]
    if len(ms) < occurrence:
        return {'source': source, 'file': SOURCES[source][0], 'snippet_buscado': snippet, 'encontrado': False}
    m = ms[occurrence - 1]
    s0, e0 = idx[m.start()], idx[m.end() - 1] + 1
    raw = TEXT[source][s0:e0]
    text = re.sub(r'\s+', ' ', raw)
    text = re.sub(r'\s*\d{1,4}\s+DIARIO OFICIAL\s+(?:Domingo|Lunes|Martes|Miércoles|Jueves|Viernes|Sábado) \d+ de \w+ de 20\d\d\s*', ' ', text)
    line = TEXT[source].count('\n', 0, s0) + 1
    line_end = TEXT[source].count('\n', 0, e0) + 1
    out = {'source': source, 'file': SOURCES[source][0], 'url': SOURCES[source][1], 'version': SOURCES[source][2],
           'lines': f'{line}' if line == line_end else f'{line}-{line_end}', 'texto': text.strip(), 'encontrado': True}
    if calif: out['calificacion'] = calif
    return out

def window_between(source, start_pat, end_pat, nth=1):
    t = TEXT[source]
    starts = [m.start() for m in re.finditer(start_pat, t, re.M)]
    a = starts[nth - 1]
    b = re.search(end_pat, t[a + 1:], re.M).start() + a + 1
    return a, b

flags = []
def add(f):
    f.setdefault('estado', 'activa')
    flags.append(f)

w21 = window_between('LISR_2021_decreto', r'^Artículo 113-E\.', r'^Artículo 113-F\.')
w21F = window_between('LISR_2021_decreto', r'^Artículo 113-F\.', r'^Artículo 113-G\.')
w21H = window_between('LISR_2021_decreto', r'^Artículo 113-H\.', r'^Artículo 113-I\.')
w26 = window_between('LISR_2026_decreto', r'^Artículo 113-E\.', r'^Artículo 113-F\.')
w27 = window_between('LISR_consolidada', r'^Artículo 113-E\.', r'^Artículo 113-F\.')
w27F = window_between('LISR_consolidada', r'^Artículo 113-F\.', r'^Artículo 113-G\.')
wG = window_between('LISR_consolidada', r'^Artículo 113-G\.', r'^Artículo 113-H\.')
w27H = window_between('LISR_consolidada', r'^Artículo 113-H\.', r'^Artículo 113-I\.')
wI = window_between('LISR_consolidada', r'^Artículo 113-I\.', r'^Artículo 113-J\.')
wJ = window_between('LISR_consolidada', r'^Artículo 113-J\.', r'^CAPÍTULO III')

# 1. límite 2026 vs 2027
add({'id': 1, 'tipo': 'version_temporal_del_limite', 'severidad': 'alta (riesgo de lectura, no conflicto entre normas en vigor)',
  'titulo': 'El límite de ingresos, la tabla (mensual y anual), el reingreso, el exento agropecuario y el 113-H fr. II cambian el 1-ene-2027; el texto consolidado ya muestra 2027',
  'citas': [cite('LISR_2021_decreto', 'no hubieran excedido de la cantidad de tres millones quinientos mil pesos', window=w21),
            cite('LISR_2021_decreto', 'Hasta 3,500,000.00 2.50%', window=w21),
            cite('LISR_consolidada', 'no hubieran excedido de la cantidad de cinco millones de pesos', window=w27),
            cite('LISR_consolidada', 'Hasta 5,000,000.00 2.50%', window=w27),
            cite('LISR_2021_decreto', 'Hasta 3,500,000.00 2.50%', window=w21F),
            cite('LISR_consolidada', 'Hasta 5,000,000.00 2.50%', window=w27F),
            cite('LISR_2021_decreto', 'cuyos ingresos en el ejercicio no excedan de novecientos mil pesos efectivamente cobrados', window=w21),
            cite('LISR_consolidada', 'cuyos ingresos en el ejercicio no excedan de un millón de pesos efectivamente cobrados', window=w27),
            cite('LISR_2021_decreto', 'no hayan excedido de tres millones quinientos mil pesos', window=w21H),
            cite('LISR_consolidada', 'no hayan excedido de cinco millones de pesos', window=w27H),
            cite('LISR_2026_decreto', 'Único. El presente Decreto entrará en vigor el 1 de enero de 2027.')],
  'nota': 'No es contradicción jurídica: son dos versiones con vigencias distintas, y en 2026 rige el texto del decreto de 2021. La severidad refleja el riesgo de leer el consolidado (que ya trae el texto de 2027) como si estuviera en vigor en 2026. Cambian también el párrafo séptimo (reingreso), la frase de pagos definitivos del párrafo tercero (ver bandera 6), el 113-F (tabla anual) y el 113-H fr. II. El linter debe versionar por vigencia.'})
# 2. RMF cifras fijas
add({'id': 2, 'tipo': 'desfase_rmf_2027', 'severidad': 'media (prospectiva)',
  'titulo': 'La regla 3.13.4 fija $3,500,000 y las reglas 3.13.10 y 3.13.11 fijan $900,000; quedarán desfasadas si la RMF 2027 no las actualiza',
  'citas': [cite('RMF2026', 'no se considerarán para el monto de los $3’500,000.00 (tres millones quinientos mil pesos 00/100 M.N.)'),
            cite('RMF2026', 'y que sus ingresos se encuentren exentos hasta por el monto de $900,000.00 (novecientos mil pesos 00/100 M.N.)'),
            cite('RMF2026', 'las personas físicas cuyos ingresos en el ejercicio excedan de $900,000.00')],
  'nota': 'Consistente con el texto vigente en 2026. El desfase aparece solo si la RMF 2027 repite las cifras. Cada cifra se atribuye a su regla: $3,500,000 en la 3.13.4; $900,000 en la 3.13.10 y en la 3.13.11. El tope de personas morales (regla 3.13.27) queda fuera del piloto.'})
# 3. cancelación CFDI global
add({'id': 3, 'tipo': 'contradiccion_ley_regla', 'severidad': 'alta',
  'titulo': 'Plazo de cancelación del CFDI global: ley (mes de emisión) vs regla 3.13.29 (abril del ejercicio siguiente)',
  'citas': [cite('LISR_consolidada', 'mismo que sólo podrá ser cancelado en el mes en que se emitió', window=wG),
            cite('LISR_consolidada', 'establecerá la forma y los medios para llevar a cabo la cancelación del comprobante fiscal global', window=wG),
            cite('RMF2026', 'Para los efectos de los artículos 29-A, cuarto párrafo del CFF y 113-G, fracción V, segundo párrafo de la Ley del ISR'),
            cite('RMF2026', 'podrán cancelar los CFDI globales que emitan, a más tardar el último día del mes de abril correspondiente al ejercicio fiscal siguiente, en el cual se expidió el citado comprobante'),
            cite('CFF_consolidado', 'se podrán cancelar a más tardar en el mes en el cual se deba presentar la declaración anual del impuesto sobre la renta que corresponda al ejercicio fiscal en el cual se expidió el referido comprobante')],
  'nota': 'La regla se funda en el 113-G y en el CFF 29-A, párrafo cuarto, y sigue el plazo del CFF (abril, mes de la declaración anual) en lugar del «sólo» de la LISR. La propia ley faculta al SAT a fijar por reglas «la forma y los medios» de la cancelación; es discutible que eso alcance al plazo. El 29-A p4 exige además que quien recibe el comprobante acepte la cancelación; es discutible cómo se aplica eso a un CFDI global, que se expide al público en general. Es una facilidad a favor del contribuyente. Se cruza con la bandera 4: si la regla 3.13.7 releva de la declaración anual, el «mes en que se deba presentar la declaración anual» del 29-A pierde su referente.'})
# 4. declaración anual
add({'id': 4, 'tipo': 'regla_releva_obligacion_legal', 'severidad': 'alta',
  'titulo': 'La regla 3.13.7 releva de la declaración anual (únicamente por los ingresos del RESICO) que el 113-F y el 113-G fr. VII imponen; y el 113-I p1 saca del régimen a quien no la presenta',
  'citas': [cite('LISR_consolidada', 'están obligados a presentar su declaración anual en el mes de abril del año siguiente al que corresponda la declaración', window=w27F),
            cite('LISR_consolidada', 'VII. Presentar su declaración anual en el mes de abril del año siguiente a aquél al que corresponda la declaración.', window=wG),
            cite('RMF2026', 'será definitivo, por lo que quedarán relevados de presentar la declaración anual'),
            cite('RMF2026', 'únicamente por los ingresos que correspondan al Régimen Simplificado de Confianza'),
            cite('RMF2026', 'podrán optar por presentar su declaración anual. Para tal efecto, los copropietarios'),
            cite('LISR_consolidada', 'o bien, no presenten su declaración anual, dejarán de tributar conforme a esta Sección', window=wI)],
  'nota': 'La tensión es real: una regla dispensa una obligación que la ley enuncia varias veces. Pero el alcance es menor que el del título corto: la relevación es solo por ingresos del RESICO (no por salarios o intereses; la regla 3.13.7 p4 mantiene la determinación de renta gravable en lo que corresponda) y los copropietarios de las reglas 3.13.20 y 3.13.21 pueden optar por presentar la anual. Además, el 113-I p1 convierte la omisión de la anual en causa de salida del régimen, de modo que quien aplica la regla queda, en una lectura literal de la ley, en ese supuesto. Si la regla prevalece sobre la ley es una cuestión de jerarquía que corresponde a un revisor humano.'})
# 5. agropecuarios
add({'id': 5, 'tipo': 'regla_modifica_base', 'severidad': 'baja (discutible; no demostrada como contradicción)',
  'titulo': 'Agropecuarios que exceden el monto exento: la ley remite a pagar conforme a la Sección IV «en los términos que se determine mediante reglas de carácter general»; la regla 3.13.11 limita el pago al excedente',
  'citas': [cite('LISR_2021_decreto', 'a partir de la declaración mensual correspondiente se deberá pagar el impuesto conforme al Título IV, Capítulo II, Sección IV de esta Ley', window=w21),
            cite('LISR_2021_decreto', 'en los términos que se determine mediante reglas de carácter general que al efecto emita el Servicio de Administración Tributaria', window=w21),
            cite('LISR_consolidada', 'en los términos que se determine mediante reglas de carácter general que al efecto emita el Servicio de Administración Tributaria', window=w27),
            cite('RMF2026', 'Para los efectos de los artículos 113-E, noveno párrafo de la Ley del ISR y 25, fracción II de la LIF'),
            cite('RMF2026', 'deberán pagar el ISR a partir del mes en que esto suceda, únicamente por los ingresos obtenidos que excedan de dicho límite')],
  'nota': 'La diferencia de base es real (la ley remite a la Sección IV; la regla manda pagar solo por el excedente), pero la propia ley delega los términos en reglas de carácter general y la regla se funda además en el art. 25 fr. II de la Ley de Ingresos de la Federación, que no está en el corpus. Por eso no se califica como contradicción: queda como punto discutible hasta revisar la LIF.'})
# 6. pagos definitivos
add({'id': 6, 'tipo': 'contradiccion_ley_regla_2027', 'severidad': 'media (prospectiva, a partir de 2027; condicionada a la RMF 2027)',
  'titulo': 'Prospectiva: desde el 1-ene-2027 el 113-E p3 añade que los pagos de los meses transcurridos se consideran definitivos; chocaría con la regla 3.13.5 fr. II solo si la RMF 2027 la repite',
  'citas': [cite('LISR_consolidada', 'a partir del mes siguiente a la fecha en que tales ingresos excedan la referida cantidad y los pagos efectuados en los meses transcurridos se considerarán pagos definitivos', window=w27),
            cite('RMF2026', 'Los contribuyentes que no consideren como definitivos los pagos efectuados en el Régimen Simplificado de Confianza'),
            cite('RMF2026', 'La presente Resolución entrará en vigor el 1o. de enero de 2026 y estará vigente hasta el 31 de diciembre de 2026')],
  'nota': 'No es una colisión entre normas simultáneas: la RMF 2026 rige hasta el 31-dic-2026 y la oración nueva del 113-E p3 rige desde el 1-ene-2027. Además, la oración está pegada a la cláusula del exceso de ingresos («a partir del mes siguiente a la fecha en que tales ingresos excedan la referida cantidad»); que alcance también a los otros supuestos de salida (incumplimiento del 113-G, supuesto del 113-I) es una lectura discutible. El choque seguro, si la RMF 2027 repite la fracción II, es con el exceso de ingresos.'})
# 7. transitorio décimo quinto
add({'id': 7, 'tipo': 'regla_difiere_obligacion_legal', 'severidad': 'media',
  'titulo': 'En 2026 el transitorio Décimo Quinto de la RMF difiere hasta el 1-ene-2027 la e.firma y el buzón que el 113-G fr. II exige desde 2022; el 1-ene-2027 termina el diferimiento',
  'citas': [cite('LISR_2021_decreto', 'II. Contar con firma electrónica avanzada y buzón tributario activo.'),
            cite('LISR_consolidada', 'II. Contar con firma electrónica avanzada y buzón tributario activo.', window=wG),
            cite('RMF2026', 'el cumplimiento de las obligaciones de contar con buzón tributario habilitado, así como con e.firma, respectivamente, serán aplicables a partir del 1o. de enero de 2027.'),
            cite('RMF2026', 'deberán contar con buzón tributario habilitado, a más tardar dentro de los dos meses siguientes a aquel en que presenten su respectivo aviso en el RFC'),
            cite('RMF2026', 'deberán contar con e.firma a más tardar dentro de los dos meses siguientes a aquel en que presenten su respectivo aviso en el RFC')],
  'nota': 'La obligación legal existe desde 2022 (decreto de 2021); lo que nace el 1-ene-2027 es el fin de la facilidad, no el deber. Las reglas 3.13.32 y 3.13.33, si se repiten, dan dos meses a quien se inscribe, reanuda o actualiza. La atribución al transitorio Décimo Quinto es correcta (en RMF2026_raw.txt el encabezado aparece partido; el extracto del DOF lo junta).'})
# 8. retención 1.25 vs tasas
add({'id': 8, 'tipo': 'inconsistencia_numerica_estructural', 'severidad': 'baja',
  'titulo': 'La retención de 1.25% (113-J, solo sobre pagos de personas morales) excede las tasas mensuales de 1.00% y 1.10% de los dos primeros tramos',
  'citas': [cite('LISR_consolidada', 'a personas morales, estas últimas deberán retener, como pago mensual, el monto que resulte de aplicar la tasa del 1.25% sobre el monto de los pagos que les efectúen', window=wJ),
            cite('LISR_2021_decreto', 'Hasta 25,000.00 1.00%', window=w21),
            cite('LISR_2021_decreto', 'Hasta 50,000.00 1.10%', window=w21),
            cite('RMF2026', 'podrán solicitar la devolución del saldo a favor que hayan manifestado en la declaración mensual definitiva')],
  'nota': 'No es contradicción lógica. El saldo a favor solo puede surgir en los tramos de 1.00% y 1.10% y solo en la medida en que el ingreso provenga de pagos de personas morales (no hay retención si paga una persona física, y la base de la retención no es idéntica a la del impuesto). En los tramos de 1.50% o más, 1.25% no excede la tasa. La regla 3.13.34 prevé la devolución.'})
# 9. patrón de tablas
add({'id': 9, 'tipo': 'patron_numerico', 'severidad': 'info',
  'titulo': 'Los tramos mensuales bajos son los anuales/12; el último tramo mensual no (5,000,000.00 en 2027 y 3,500,000.00 en 2026, no 416,666.67 ni 291,666.67); por encima del tope la tabla no da tasa',
  'citas': [cite('LISR_consolidada', 'Hasta 208,333.33 2.00%', window=w27),
            cite('LISR_consolidada', 'Hasta 2,500,000.00 2.00%', window=w27F),
            cite('LISR_consolidada', 'Hasta 5,000,000.00 2.50%', window=w27),
            cite('LISR_2021_decreto', 'Hasta 3,500,000.00 2.50%', window=w21)],
  'nota': 'Observación de estructura, no inconsistencia. En 2026 el último tramo mensual (3,500,000.00) coincide con el tope anual; en 2027, con los cinco millones. Sobre el tope, inclusive, sí hay tasa (2.50%); la tabla no da tasa por encima de él. Aritmética: doce meses en el tope del tercer tramo (83,333.33 × 12) suman 999,999.96 pesos, todavía dentro del tramo anual de 1.50% («Hasta 1,000,000.00»); si el pago mensual se considera definitivo (regla 3.13.7), esa diferencia con la tabla anual no se corrige en abril (ver bandera 4).'})
# 10. RETIRADA
add({'id': 10, 'tipo': 'decreto_reformador_incompleto', 'estado': 'retirada', 'severidad': 'retirada (falso positivo)',
  'titulo': 'RETIRADA. Se había señalado que el Artículo Primero del decreto DOF 13-11-2026 anunciaba la reforma de 113-E párrafos primero, tercero y quinto, pero que esos párrafos aparecían como "..." en el cuerpo',
  'citas': [cite('LISR_2026_decreto', '113-E, párrafos primero, tercero, quinto, TABLA MENSUAL, séptimo y noveno', calif='anuncio del artículo Primero'),
            cite('LISR_2026_decreto', '...', window=w26, calif='cita original de la bandera: es el párrafo segundo, que el decreto no reforma; los puntos suspensivos son la técnica ordinaria para el texto que no cambia'),
            cite('LISR_2026_decreto', 'no hubieran excedido de la cantidad de cinco millones de pesos', window=w26, calif='párrafo primero reformado, completo'),
            cite('LISR_2026_decreto', 'y los pagos efectuados en los meses transcurridos se considerarán pagos definitivos', window=w26, calif='párrafo tercero reformado, completo'),
            cite('LISR_2026_decreto', 'Hasta 5,000,000.00 2.50%', window=w26, calif='tabla mensual reformada, completa'),
            cite('LISR_2026_decreto', 'no excedan de cinco millones de pesos y se encuentren al corriente en el cumplimiento de sus obligaciones fiscales', window=w26, calif='párrafo séptimo reformado, completo'),
            cite('LISR_2026_decreto', 'cuyos ingresos en el ejercicio no excedan de un millón de pesos efectivamente cobrados', window=w26, calif='párrafo noveno reformado, completo')],
  'nota': 'Retirada tras la revisión del 8-dic-2026 y verificada contra el DOF del 13-11-2026 (dof.gob.mx, nota_detalle.php?codigo=5803758): el DOF publica completos los párrafos primero, tercero, séptimo y noveno y la tabla mensual; la prosa del párrafo quinto queda en "..." porque no cambia (idéntica a la del decreto de 2021), y solo cambia la tabla. No es una omisión de la transcripción de Diputados ni un decreto incompleto. No debe publicarse como hallazgo. Se conserva la entrada, y su número, para que el historial sea trazable.'})
# 11. erratas de referencia
add({'id': 11, 'tipo': 'errata_referencia', 'severidad': 'baja',
  'titulo': 'RMF 2026: una errata tipográfica (coma en «3,13.18.») y una referencia imprecisa (regla 3.13.30)',
  'citas': [cite('RMF2026', '3,13.18.', calif='errata'),
            cite('RMF2026', 'Para los efectos de los artículos 113-E, tercer párrafo y 113-I, segundo párrafo de la Ley del ISR, cuando la autoridad fiscal suspenda', calif='referencia imprecisa, no errata'),
            cite('LISR_consolidada', 'la autoridad fiscal podrá suspenderlo en el Registro Federal de Contribuyentes', window=wI)],
  'nota': 'La coma de «3,13.18.» está en el transitorio Décimo Séptimo y es errata. La cita doble de la regla 3.13.30 no lo es: la suspensión en el RFC está en el 113-I p2 (que además exige la falta de la anual, requisito que la regla no repite) y el 113-E p3 trata de la salida; las dos figuras se enciman. Se deja como referencia imprecisa, discutible, no como errata.'})
# 12. regla 3.13.9 vs 113-E p8 fr. I (nueva, de la revisión)
add({'id': 12, 'tipo': 'regla_exceptua_prohibicion_legal', 'severidad': 'media',
  'titulo': 'La regla 3.13.9 exceptúa de la exclusión del 113-E p8 fr. I (socios, accionistas o integrantes de personas morales) a ciertos supuestos que la ley no exceptúa',
  'citas': [cite('LISR_2021_decreto', 'No podrán aplicar lo previsto en esta Sección las personas físicas a que se refiere el primer párrafo de este artículo en los supuestos siguientes', window=w21),
            cite('LISR_2021_decreto', 'I. Sean socios, accionistas o integrantes de personas morales o cuando sean partes relacionadas en los términos del artículo 90 de esta Ley.', window=w21),
            cite('LISR_consolidada', 'I. Sean socios, accionistas o integrantes de personas morales o cuando sean partes relacionadas en los términos del artículo 90 de esta Ley.', window=w27),
            cite('RMF2026', 'Para los efectos del artículo 113-E, octavo párrafo, fracción I de la Ley del ISR, quedan exceptuados de lo señalado en dicha fracción, los contribuyentes que se ubiquen en alguno de los siguientes supuestos'),
            cite('RMF2026', 'Sean socios, accionistas o integrantes de las personas morales que tributen en el Título III de la Ley del ISR, siempre que no perciban de estas el remanente distribuible')],
  'nota': 'Bandera añadida por la revisión del 8-dic-2026; el linter no la había emitido. La fracción I del párrafo octavo no remite a reglas de carácter general para establecer excepciones, y la regla 3.13.9 exceptúa a socios de personas morales del Título III que no perciban remanente distribuible, a integrantes de las personas morales del art. 79 fr. XIII, a socios de cooperativas de producción agropecuarias (art. 74) y a socios de uniones de crédito agropecuarias. Es una facilidad a favor del contribuyente y la misma clase de tensión ley/regla que las banderas 4 y 7; no se prejuzga su validez. En Muro la ley y la regla van por separado: `no-excluido-113E-p8` (ley) deja fuera a esos contribuyentes y `no-excluido-113E-p8-con-regla-3-13-9` (bloque RMF) los admite si están en un supuesto de la regla y presentaron la aclaración del p2; la excepción no alcanza a las partes relacionadas del art. 90 (pruebas `rmf-3139-ley-no`, `rmf-3139-regla-si`).'})

missing = [(f['id'], c['snippet_buscado']) for f in flags for c in f['citas'] if not c['encontrado']]
out = {'generated': datetime.datetime.now().isoformat(timespec='seconds'),
       'sources': {k: {'file': v[0], 'url': v[1], 'version': v[2]} for k, v in SOURCES.items()},
       'resumen': {'entradas': len(flags), 'activas': sum(1 for f in flags if f['estado'] == 'activa'), 'retiradas': [f['id'] for f in flags if f['estado'] == 'retirada']},
       'flags': flags, 'citas_no_encontradas': missing}
json.dump(out, open(os.path.join(ROOT, 'graph/flags.json'), 'w'), ensure_ascii=False, indent=2)
print('banderas', len(flags), 'activas', out['resumen']['activas'], 'citas', sum(len(f['citas']) for f in flags), 'no encontradas', missing)
