#!/usr/bin/env python3
import json, os, re, collections, datetime, hashlib
import lexmx as L
ROOT = L.ROOT
def W(path, obj):
    p = os.path.join(ROOT, path); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f: json.dump(obj, f, ensure_ascii=False, indent=2)

def find_line(lines, pat):
    for i, l in enumerate(lines):
        if re.match(pat, l.strip()): return i
    raise SystemExit('no encontrado: ' + pat)

lisr_lines = L.read(L.C('doc_txt', 'LISR.txt')).split('\n')
cff_lines = L.read(L.C('doc_txt', 'CFF.txt')).split('\n')
LISR_END = find_line(lisr_lines, r'^DISPOSICIONES DE VIGENCIA TEMPORAL DE LA LEY DEL IMPUESTO SOBRE LA RENTA$'); CFF_END = find_line(cff_lines, r'^TRANSITORIOS$')
LAWS = {'LISR': L.parse_articles(lisr_lines[:LISR_END], 'LISR'), 'CFF': L.parse_articles(cff_lines[:CFF_END], 'CFF')}
STRUCT = {'LISR': L.struct_index(lisr_lines[:LISR_END])}
SRC = {'LISR': 'corpus/doc_txt/LISR.txt (de corpus/LISR.doc)', 'CFF': 'corpus/doc_txt/CFF.txt (de corpus/CFF.doc)',
       'LISR_2022_2026': 'corpus/reformas/LISR_ref07_12nov21.txt (decreto DOF 12-11-2021)',
       'LISR_DEC_2026': 'corpus/reformas/LISR_ref09_13nov26.txt (decreto DOF 13-11-2026)',
       'RMF2026': 'corpus/rmf/RMF2026_raw.txt (de corpus/rmf/RMF2026_DOF_281225.pdf)'}

# versión 2022-2026 (decreto DOF 12-11-2021) de la Sección IV
d21 = L.read(L.C('reformas', 'LISR_ref07_12nov21.txt')).split('\n')
a = find_line(d21, r'^Artículo 113-E\.'); b = find_line(d21[a:], r'^Artículo 118\.') + a
V2026 = L.parse_articles(d21[a:b], 'LISR', base_line=a)
# texto del decreto DOF 13-11-2026 (lo que efectivamente reforma)
d26 = L.read(L.C('reformas', 'LISR_ref09_13nov26.txt')).split('\n')
a = find_line(d26, r'^Artículo 113-E\.'); b = find_line(d26[a:], r'^Artículo 147\.') + a
DEC26 = L.parse_articles(d26[a:b], 'LISR', base_line=a)
DEC26_ENUM = next(l for l in d26 if l.startswith('Artículo Primero.-'))
DEC26_VIGOR = next(l for l in d26 if 'entrará en vigor el 1 de enero de 2027' in l)

rmf_raw = L.read(L.C('rmf', 'RMF2026_raw.txt')).split('\n')
s = find_line(rmf_raw, r'^Capítulo 3\.13\. Del Régimen Simplificado de Confianza$')
s = [i for i, l in enumerate(rmf_raw) if l.strip() == 'Capítulo 3.13. Del Régimen Simplificado de Confianza'][-1]
e = [i for i, l in enumerate(rmf_raw) if l.strip().startswith('Capítulo 3.14. De los ingresos por arrendamiento')][-1]
RMF, _ = L.parse_rmf(rmf_raw, s, e)
ALL_RULES = set(re.findall(r'(?m)^\s*(\d+\.\d+(?:\.\d+)+\.)\s*$', '\n'.join(rmf_raw)))
rmf2027_raw = L.read(L.C('rmf', 'RMF2027_raw.txt')).split('\n')
s27 = [i for i, l in enumerate(rmf2027_raw) if l.strip() == 'Capítulo 3.13. Del Régimen Simplificado de Confianza'][-1]
e27 = [i for i, l in enumerate(rmf2027_raw) if l.strip().startswith('Capítulo 3.14. De los ingresos por arrendamiento')][-1]
RMF2027, clean2027 = L.parse_rmf(rmf2027_raw, s27, e27)
open(L.C('rmf', 'rmf_3_13_2027_clean.txt'), 'w', encoding='utf-8').write('\n'.join(clean2027) + '\n')


RESICO = ['113-E', '113-F', '113-G', '113-H', '113-I', '113-J']
PF_RULES = [r for r in RMF if r not in ('3.13.15.', '3.13.16.', '3.13.27.', '3.13.28.', '3.13.31.', '3.13.35.')]

# ------------------------------------------------------------- artículos nivel 0
VIG27 = re.compile(r'(reform|adicion|derog).*13-11-2026', re.I)
def art_json(law, aid, art, level, extra=None):
    o = {'id': f'{law}:{aid}', 'law': law, 'article': aid, 'level': level, 'status': art['status'],
         'source': SRC[law] + f', línea {art["line"]}', 'paragraph_count': art['paragraph_count'], 'units': art['units']}
    if extra: o.update(extra)
    # Unidades que el decreto DOF 13-11-2026 reforma, adiciona o deroga: rigen desde 2027-01-01.
    marcadas = [u for u in o['units'] if any(VIG27.search(n) for n in u.get('notes', []))]
    if marcadas:
        for u in marcadas: u['vigente_desde'] = '2027-01-01'
        o['status'] = 'consolidado_con_reformas_vigentes_desde_2027-01-01'
        o['status_nota'] = ('El texto de este archivo es el consolidado de la Cámara de Diputados e incluye reformas del decreto DOF 13-11-2026, '
                            'que entran en vigor el 2027-01-01. Las unidades con "vigente_desde": "2027-01-01" NO están en vigor en 2026'
                            + ('; el texto en vigor del 2022-01-01 al 2026-12-31 está en "version_2022_2026".' if 'version_2022_2026' in o else
                               '; el texto que rige en 2026 para esas unidades no está en este repositorio.'))
    return o

for aid in RESICO:
    W(f'articles/LISR/{aid}.json', art_json('LISR', aid, LAWS['LISR'][aid], 0, {
        'vigencia': 'texto consolidado (Cámara de Diputados, última reforma DOF 13-11-2026); las partes reformadas por el decreto DOF 13-11-2026 rigen desde 2027-01-01',
        'version_2022_2026': {'source': SRC['LISR_2022_2026'] + f', línea {V2026[aid]["line"]}', 'vigencia': '2022-01-01 a 2026-12-31 (sin reformas intermedias a la Sección IV según las notas del texto consolidado)',
                              'paragraph_count': V2026[aid]['paragraph_count'], 'units': V2026[aid]['units']}}))
for r in RMF.values():
    W(f'articles/RMF2026/{r["rule"].rstrip(".")}.json', {'id': f'RMF2026:{r["rule"]}', 'level': 0, 'scope': 'PF' if r['rule'] in PF_RULES else 'PM/otro',
       'source': SRC['RMF2026'], **r})

SRC['RMF2027'] = 'corpus/rmf/RMF2027_raw.txt (de corpus/rmf/RMF2027_DOF_29122026.doc, SIDOF getDoc/5809324)'
PM2027 = {'3.13.15.', '3.13.16.', '3.13.27.', '3.13.28.', '3.13.34.', '3.13.36.'}
for r in RMF2027.values():
    rr = dict(r); rr['law'] = 'RMF2027'
    W(f'articles/RMF2027/{rr["rule"].rstrip(".")}.json', {'id': f'RMF2027:{rr["rule"]}', 'level': 0,
       'scope': 'PM/otro' if rr['rule'] in PM2027 else 'PF', 'source': SRC['RMF2027'], **rr})

# ------------------------------------------------------------- grafo
nodes = {}; edges = []; flags = []
def node(nid, **kw):
    nodes.setdefault(nid, {'id': nid, **kw})
def unit_text(u):
    if u['kind'] == 'tabla': return ' '.join(' '.join(r) for r in u['rows'])
    return u.get('text', '')

def add_refs(src_id, law, unit, refs, level):
    for r in refs:
        e = {'from': f'{src_id}:{unit["id"]}', 'level': level, **r}
        if r['type'] == 'articulo' and r['law']:
            e['to'] = f'{r["law"]}:{r["article"]}'
        elif r['type'] == 'estructura':
            e['to'] = f'{r["law"]}:{r["path"]}'
        elif r['type'] == 'regla':
            e['to'] = f'RMF2026:{r["rule"]}'
        else:
            e['to'] = None
        edges.append(e)

level1 = set()
for aid in RESICO:
    art = LAWS['LISR'][aid]; node(f'LISR:{aid}', law='LISR', level=0)
    for u in art['units']:
        node(f'LISR:{aid}:{u["id"]}', law='LISR', level=0, kind=u['kind'])
        refs = L.extract_refs(unit_text(u), 'LISR', 'LISR'); add_refs(f'LISR:{aid}', 'LISR', u, refs, 0)
for rn in RMF:
    node(f'RMF2026:{rn}', law='RMF2026', level=0, scope='PF' if rn in PF_RULES else 'PM/otro')
    for u in RMF[rn]['units']:
        node(f'RMF2026:{rn}:{u["id"]}', law='RMF2026', level=0, kind=u['kind'])
        add_refs(f'RMF2026:{rn}', 'RMF2026', u, L.extract_refs(u['text'], 'RMF2026', None), 0)
for e in list(edges):
    if e['type'] == 'articulo' and e['law'] in LAWS and not (e['law'] == 'LISR' and e['article'] in RESICO):
        level1.add((e['law'], e['article']))
# también lo que citan los pies de referencia de la RMF
for rn in RMF:
    for fr in RMF[rn]['footer_refs']:
        if fr['law'] in LAWS and not (fr['law'] == 'LISR' and fr['article'] in RESICO): level1.add((fr['law'], fr['article']))

for law, aid in sorted(level1):
    art = LAWS[law].get(aid)
    if not art: continue
    node(f'{law}:{aid}', law=law, level=1, status=art['status'])
    W(f'articles/{law}/{aid}.json', art_json(law, aid, art, 1))
    for u in art['units']:
        add_refs(f'{law}:{aid}', law, u, L.extract_refs(unit_text(u), law, law), 1)

# ------------------------------------------------------------- verificación de existencia
def get_art(law, aid, version=None):
    if version == '2026' and law == 'LISR' and aid in V2026: return V2026[aid]
    return LAWS.get(law, {}).get(aid)

def check_edge(e):
    out = []
    ver = '2026' if e['from'].startswith('RMF2026') else None
    if e['type'] == 'articulo':
        if e['law'] not in LAWS:
            return [('fuera_de_corpus', f'{e["law"]} no está en el corpus del piloto')] if e['law'] else [('ley_no_resuelta', 'no se pudo determinar la ley citada')]
        art = get_art(e['law'], e['article'], ver)
        if not art: return [('articulo_inexistente', f'{e["law"]} art. {e["article"]} no existe en el texto vigente descargado')]
        if art['status'] == 'derogado': out.append(('articulo_derogado', f'{e["law"]} art. {e["article"]} está derogado'))
        ap = e.get('apartados') or []
        for k, fr in enumerate(e.get('fracciones') or []):
            ids = art['fracciones']
            if ap:
                apk = ap[min(k, len(ap) - 1)]; ok = f'ap{apk}.f{fr}' in ids
            else:
                ok = any(i == f'f{fr}' or i.endswith(f'.f{fr}') for i in ids)
            if not ok: out.append(('fraccion_inexistente', f'{e["law"]} art. {e["article"]} no tiene fracción {fr}' + (f' en apartado {apk}' if ap else '') + f' (fracciones: {", ".join(ids) or "ninguna"})'))
            else:
                u = next((u for u in art['units'] if u['id'] == (f'ap{apk}.f{fr}' if ap else f'f{fr}')), None)
                if u and u.get('derogada'): out.append(('fraccion_derogada', f'{e["law"]} art. {e["article"]}, fracción {fr} está derogada'))
        for p in e.get('parrafos') or []:
            if isinstance(p, int) and p > 0 and not e.get('fracciones') and p > art['paragraph_count']:
                out.append(('parrafo_inexistente', f'{e["law"]} art. {e["article"]} tiene {art["paragraph_count"]} párrafos (conteo de párrafos de primer nivel); se cita el párrafo {p}'))
    elif e['type'] == 'estructura' and e['law'] == 'LISR':
        for path in L.parse_struct_path(e['path']):
            st = STRUCT['LISR'].get(path)
            if not st: out.append(('estructura_inexistente', f'LISR {"/".join(path)} no existe'))
            elif st['status'] == 'derogado': out.append(('estructura_derogada', f'LISR {"/".join(path)}: {st.get("note")}'))
    elif e['type'] == 'regla':
        if e['rule'] not in ALL_RULES: out.append(('regla_inexistente', f'regla {e["rule"]} no aparece en la RMF 2026 descargada'))
    return out

SEV = {'articulo_inexistente': 'alta', 'fraccion_inexistente': 'alta', 'parrafo_inexistente': 'media', 'articulo_derogado': 'alta',
       'fraccion_derogada': 'alta', 'estructura_inexistente': 'alta', 'estructura_derogada': 'media', 'regla_inexistente': 'media'}
for e in edges:
    probs = check_edge(e)
    e['check'] = [p[0] for p in probs] or ['ok']
    for kind, msg in probs:
        if kind in ('fuera_de_corpus', 'ley_no_resuelta'): continue
        hist = bool(re.search(r'vigente hasta', e['citing_text'])) or bool(re.search(r'vigente hasta', ' '.join(
            u.get('text', '') for u in (RMF.get(e['from'].split(':')[1], {}).get('units', []) if e['from'].startswith('RMF2026') else []))))
        sev = 'info' if hist else ('baja' if e.get('implicit_law') else SEV.get(kind, 'media'))
        if e.get('implicit_law'): msg += ' — la ley citada no está explícita en el texto (se asumió la misma ley); posible falso positivo del parser'
        flags.append({'tipo': kind, 'severidad': sev, 'nivel': e['level'], 'desde': e['from'], 'hacia': e['to'],
                      'texto_citante': e['citing_text'], 'detalle': msg + (' — el texto citante declara vigencia histórica ("vigente hasta …")' if hist else ''),
                      'fuente': 'automática (verificación de existencia)'})

# reenvíos vagos (sólo nivel 0 y 1 dentro de LISR/CFF y la RMF)
def implementing_rules(aid, uid):
    """reglas RMF que citan explícitamente esa unidad (artículo + párrafo/fracción)."""
    out = []
    pn = int(uid[1:]) if re.fullmatch(r'p\d+', uid) else None
    fr = re.match(r'f([IVXL]+)', uid); fr = fr.group(1) if fr else None
    for e in edges:
        if e['from'].startswith('RMF2026') and e.get('to') == f'LISR:{aid}':
            if (pn and pn in (e.get('parrafos') or [])) or (fr and fr in (e.get('fracciones') or [])):
                out.append(e['from'].rsplit(':', 1)[0].split(':', 1)[1])
    return sorted(set(out))
for e in edges:
    if e['type'] == 'reenvio' and e['level'] == 0 and e['from'].startswith('LISR'):
        _, aid, uid = e['from'].split(':', 2)
        impl = implementing_rules(aid, uid.split('.')[0] if not uid.startswith('f') else uid.split('.')[0])
        flags.append({'tipo': 'reenvio_sin_destino_concreto', 'severidad': 'media' if not impl else 'baja', 'nivel': 0, 'desde': e['from'], 'hacia': None,
                      'texto_citante': e['citing_text'],
                      'detalle': 'remite a reglas/reglamento sin identificar disposición; ' + (f'reglas RMF 2026 que citan esta unidad: {", ".join(impl)}' if impl else 'ninguna regla RMF 2026 de la sección 3.13 cita esta unidad explícitamente'),
                      'fuente': 'automática (reenvío)'})

# pies de referencia RMF vs referencias del cuerpo
for rn, r in RMF.items():
    body = {(e['law'], e['article']) for e in edges if e['from'].startswith(f'RMF2026:{rn}:') and e['type'] == 'articulo' and e['law']}
    body |= {('RMF', e['rule']) for e in edges if e['from'].startswith(f'RMF2026:{rn}:') and e['type'] == 'regla'}
    foot = {(f['law'], f['article']) for f in r['footer_refs']}
    only_foot = sorted(foot - body); only_body = sorted(x for x in body - foot if x[0] in ('LISR', 'CFF', 'LIVA', 'LIEPS', 'LIF', 'RCFF', 'RMF'))
    if only_foot or only_body:
        flags.append({'tipo': 'pie_de_referencias_inconsistente', 'severidad': 'baja', 'nivel': 0, 'desde': f'RMF2026:{rn}', 'hacia': None,
                      'texto_citante': r['footer_refs_raw'],
                      'detalle': (f'en el pie pero no en el cuerpo: {only_foot}. ' if only_foot else '') + (f'en el cuerpo pero no en el pie: {only_body}.' if only_body else ''),
                      'fuente': 'automática (pie de referencias de la regla vs cuerpo)'})

W('graph/graph.json', {'generated': datetime.datetime.now().isoformat(timespec='seconds'), 'nodes': list(nodes.values()), 'edges': edges})
json.dump(flags, open(os.path.join(ROOT, 'graph/flags_auto.json'), 'w'), ensure_ascii=False, indent=2)
cnt = collections.Counter(e['type'] for e in edges)
print('nodos', len(nodes), 'aristas', len(edges), dict(cnt))
print('nivel0', sum(1 for e in edges if e['level'] == 0), 'nivel1', sum(1 for e in edges if e['level'] == 1))
print('artículos nivel1', len(level1), sorted(level1))
print('banderas', collections.Counter((f['tipo'], f['severidad']) for f in flags))
import pickle
pickle.dump({'LAWS': LAWS, 'V2026': V2026, 'DEC26': DEC26, 'DEC26_ENUM': DEC26_ENUM, 'DEC26_VIGOR': DEC26_VIGOR, 'RMF': RMF, 'edges': edges}, open('/tmp/lexmx_state.pkl', 'wb'))
