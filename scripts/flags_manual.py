#!/usr/bin/env python3
"""Genera graph/flags.json: banderas 1–11 del piloto, con citas extraídas por script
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

def cite(source, snippet, occurrence=1, window=None):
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
    return {'source': source, 'file': SOURCES[source][0], 'url': SOURCES[source][1], 'version': SOURCES[source][2],
            'lines': f'{line}' if line == line_end else f'{line}-{line_end}', 'texto': text.strip(), 'encontrado': True}

def window_between(source, start_pat, end_pat, nth=1):
    t = TEXT[source]
    starts = [m.start() for m in re.finditer(start_pat, t, re.M)]
    a = starts[nth - 1]
    b = re.search(end_pat, t[a + 1:], re.M).start() + a + 1
    return a, b

flags = []
# 1. límite 2026 vs 2027
w21 = window_between('LISR_2021_decreto', r'^Artículo 113-E\.', r'^Artículo 113-F\.')
w27 = window_between('LISR_consolidada', r'^Artículo 113-E\.', r'^Artículo 113-F\.')
w27F = window_between('LISR_consolidada', r'^Artículo 113-F\.', r'^Artículo 113-G\.')
flags.append({'id': 1, 'tipo': 'version_temporal_del_limite', 'severidad': 'alta',
  'titulo': 'El límite de ingresos y la tabla cambian el 1-ene-2027; el texto consolidado ya muestra 2027',
  'citas': [cite('LISR_2021_decreto', 'no hubieran excedido de la cantidad de tres millones quinientos mil pesos', window=w21),
            cite('LISR_2021_decreto', 'Hasta 3,500,000.00 2.50%', window=w21),
            cite('LISR_consolidada', 'no hubieran excedido de la cantidad de cinco millones de pesos', window=w27),
            cite('LISR_consolidada', 'Hasta 5,000,000.00 2.50%', window=w27),
            cite('LISR_consolidada', 'cuyos ingresos en el ejercicio no excedan de un millón de pesos efectivamente cobrados', window=w27),
            cite('LISR_2026_decreto', 'Único. El presente Decreto entrará en vigor el 1 de enero de 2027.')],
  'nota': 'No es contradicción jurídica: son dos versiones con vigencias distintas. El linter debe versionar por vigencia.'})
# 2. RMF cifras fijas
flags.append({'id': 2, 'tipo': 'desfase_rmf_2027', 'severidad': 'media (prospectiva)',
  'titulo': 'La RMF 2026 fija 3,500,000 y 900,000; quedarán desfasadas si la RMF 2027 no las actualiza',
  'citas': [cite('RMF2026', 'no se considerarán para el monto de los $3’500,000.00 (tres millones quinientos mil pesos 00/100 M.N.)'),
            cite('RMF2026', 'y que sus ingresos se encuentren exentos hasta por el monto de $900,000.00 (novecientos mil pesos 00/100 M.N.)'),
            cite('RMF2026', 'las personas físicas cuyos ingresos en el ejercicio excedan de $900,000.00')],
  'nota': 'Consistente con el texto vigente en 2026.'})
# 3. cancelación CFDI global
wG = window_between('LISR_consolidada', r'^Artículo 113-G\.', r'^Artículo 113-H\.')
flags.append({'id': 3, 'tipo': 'contradiccion_ley_regla', 'severidad': 'alta',
  'titulo': 'Plazo de cancelación del CFDI global: ley (mes de emisión) vs regla 3.13.29 (abril del ejercicio siguiente)',
  'citas': [cite('LISR_consolidada', 'mismo que sólo podrá ser cancelado en el mes en que se emitió', window=wG),
            cite('RMF2026', 'podrán cancelar los CFDI globales que emitan, a más tardar el último día del mes de abril correspondiente al ejercicio fiscal siguiente, en el cual se expidió el citado comprobante')]})
# 4. declaración anual
wF = window_between('LISR_consolidada', r'^Artículo 113-F\.', r'^Artículo 113-G\.')
flags.append({'id': 4, 'tipo': 'regla_releva_obligacion_legal', 'severidad': 'alta',
  'titulo': 'La regla 3.13.7 releva de la declaración anual que el 113-F y el 113-G fr. VII imponen',
  'citas': [cite('LISR_consolidada', 'están obligados a presentar su declaración anual en el mes de abril del año siguiente al que corresponda la declaración', window=wF),
            cite('LISR_consolidada', 'VII. Presentar su declaración anual en el mes de abril del año siguiente a aquél al que corresponda la declaración.', window=wG),
            cite('RMF2026', 'será definitivo, por lo que quedarán relevados de presentar la declaración anual')]})
# 5. agropecuarios
flags.append({'id': 5, 'tipo': 'regla_modifica_base', 'severidad': 'media',
  'titulo': 'Agropecuarios que exceden el monto exento: la ley remite a pagar conforme a la Sección IV; la regla 3.13.11 limita el pago al excedente',
  'citas': [cite('LISR_2021_decreto', 'a partir de la declaración mensual correspondiente se deberá pagar el impuesto conforme al Título IV, Capítulo II, Sección IV de esta Ley', window=w21),
            cite('RMF2026', 'deberán pagar el ISR a partir del mes en que esto suceda, únicamente por los ingresos obtenidos que excedan de dicho límite')]})
# 6. pagos definitivos
flags.append({'id': 6, 'tipo': 'contradiccion_ley_regla_2027', 'severidad': 'media (a partir de 2027)',
  'titulo': 'Desde 2027 el 113-E p3 considera definitivos los pagos mensuales; la regla 3.13.5 fr. II ofrece no considerarlos definitivos',
  'citas': [cite('LISR_consolidada', 'y los pagos efectuados en los meses transcurridos se considerarán pagos definitivos', window=w27),
            cite('RMF2026', 'Los contribuyentes que no consideren como definitivos los pagos efectuados en el Régimen Simplificado de Confianza')]})
# 7. transitorio décimo quinto
flags.append({'id': 7, 'tipo': 'regla_difiere_obligacion_legal', 'severidad': 'media',
  'titulo': 'El transitorio Décimo Quinto de la RMF 2026 difiere al 1-ene-2027 e.firma y buzón del 113-G fr. II',
  'citas': [cite('LISR_consolidada', 'II. Contar con firma electrónica avanzada y buzón tributario activo.', window=wG),
            cite('RMF2026', 'el cumplimiento de las obligaciones de contar con buzón tributario habilitado, así como con e.firma, respectivamente, serán aplicables a partir del 1o. de enero de 2027.')]})
# 8. retención 1.25 vs tasas
wJ = window_between('LISR_consolidada', r'^Artículo 113-J\.', r'^CAPÍTULO III')
flags.append({'id': 8, 'tipo': 'inconsistencia_numerica_estructural', 'severidad': 'baja',
  'titulo': 'La retención de 1.25% (113-J) excede las tasas mensuales de 1.00% y 1.10% de los dos primeros tramos',
  'citas': [cite('LISR_consolidada', 'el monto que resulte de aplicar la tasa del 1.25% sobre el monto de los pagos que les efectúen', window=wJ),
            cite('LISR_2021_decreto', 'Hasta 25,000.00 1.00%', window=w21),
            cite('LISR_2021_decreto', 'Hasta 50,000.00 1.10%', window=w21),
            cite('RMF2026', 'podrán solicitar la devolución del saldo a favor que hayan manifestado en la declaración mensual definitiva')],
  'nota': 'Genera saldo a favor; la regla 3.13.34 prevé su devolución. No es contradicción lógica.'})
# 9. patrón de tablas
flags.append({'id': 9, 'tipo': 'patron_numerico', 'severidad': 'info',
  'titulo': 'Los tramos mensuales son los anuales/12 salvo el tope mensual (5,000,000.00 en lugar de 416,666.67); la tabla no da tasa sobre el tope',
  'citas': [cite('LISR_consolidada', 'Hasta 208,333.33 2.00%', window=w27),
            cite('LISR_consolidada', 'Hasta 2,500,000.00 2.00%', window=w27F),
            cite('LISR_consolidada', 'Hasta 5,000,000.00 2.50%', window=w27)]})
# 10. decreto 2026 párrafos elididos
w = window_between('LISR_2026_decreto', r'^Artículo 113-E\.', r'^Artículo 113-F\.')
flags.append({'id': 10, 'tipo': 'decreto_reformador_incompleto', 'severidad': 'media (verificar contra DOF)',
  'titulo': 'El Artículo Primero del decreto DOF 13-11-2026 (transcripción de Diputados) dice reformar 113-E párrafos primero, tercero, quinto, pero esos párrafos aparecen como "..." en el cuerpo',
  'citas': [cite('LISR_2026_decreto', '113-E, párrafos primero, tercero, quinto, TABLA MENSUAL, séptimo y noveno'),
            cite('LISR_2026_decreto', '...', window=w)],
  'nota': 'Puede ser una omisión de la transcripción; no se revisó el DOF original.'})
# 11. erratas de referencia
flags.append({'id': 11, 'tipo': 'errata_referencia', 'severidad': 'baja',
  'titulo': 'Erratas/referencias dudosas en la RMF 2026',
  'citas': [cite('RMF2026', '3,13.18.'),
            cite('RMF2026', 'Para los efectos de los artículos 113-E, tercer párrafo y 113-I, segundo párrafo de la Ley del ISR, cuando la autoridad fiscal suspenda')],
  'nota': 'La suspensión en el RFC por no emitir comprobantes está en el 113-I, segundo párrafo; el 113-E, tercer párrafo trata de la salida del régimen.'})

missing = [(f['id'], c['snippet_buscado']) for f in flags for c in f['citas'] if not c['encontrado']]
out = {'generated': datetime.datetime.now().isoformat(timespec='seconds'),
       'sources': {k: {'file': v[0], 'url': v[1], 'version': v[2]} for k, v in SOURCES.items()},
       'flags': flags, 'citas_no_encontradas': missing}
json.dump(out, open(os.path.join(ROOT, 'graph/flags.json'), 'w'), ensure_ascii=False, indent=2)
print('banderas', len(flags), 'citas', sum(len(f['citas']) for f in flags), 'no encontradas', missing)
