#!/usr/bin/env python3
"""lex-mx paso 1: corpus estructurado, grafo de referencias y banderas del linter.
Todo texto citado proviene de los archivos descargados en corpus/."""
import re, json, os, sys, hashlib, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = lambda *p: os.path.join(ROOT, 'corpus', *p)

def read(p):
    s = open(p, encoding='utf-8', errors='replace').read()
    return s.lstrip('\ufeff').replace('\r', '')

ROM = r'(?:[IVXL]+)'
ORDS = ['primer','primero','primera','segundo','segunda','tercer','tercero','tercera','cuarto','cuarta','quinto','quinta','sexto','sexta',
        'séptimo','séptima','octavo','octava','noveno','novena','décimo','décima','décimo primer','décimo primero','undécimo',
        'décimo segundo','duodécimo','décimo tercer','décimo tercero','decimoprimer','decimoprimero','decimosegundo','decimotercer','decimotercero',
        'decimocuarto','decimoquinto','vigésimo','último','penúltimo','antepenúltimo']
ORDV = {'primer':1,'primero':1,'primera':1,'segundo':2,'segunda':2,'tercer':3,'tercero':3,'tercera':3,'cuarto':4,'cuarta':4,'quinto':5,'quinta':5,
        'sexto':6,'sexta':6,'séptimo':7,'séptima':7,'octavo':8,'octava':8,'noveno':9,'novena':9,'décimo':10,'décima':10,'décimo primer':11,
        'décimo primero':11,'undécimo':11,'decimoprimer':11,'decimoprimero':11,'décimo segundo':12,'duodécimo':12,'decimosegundo':12,
        'décimo tercer':13,'décimo tercero':13,'decimotercer':13,'decimotercero':13,'decimocuarto':14,'decimoquinto':15,'vigésimo':20,
        'último':-1,'penúltimo':-2,'antepenúltimo':-3}
ORD = '(?:' + '|'.join(sorted(map(re.escape, ORDS), key=len, reverse=True)) + ')'
ARTN = r'(?:\d+(?:o\.?)?(?:-[A-Z])?(?:[\s-](?:Bis|Ter|Quáter|Quater|Quinquies))?)'

def norm_art(a):
    a = a.strip().rstrip('.')
    a = re.sub(r'^(\d+)o\.?', r'\1', a)
    a = re.sub(r'\s+', ' ', a).replace('-Bis', ' Bis')
    return a

def roman(s):
    v = {'I':1,'V':5,'X':10,'L':50,'C':100}; t = 0
    for i, ch in enumerate(s):
        x = v[ch]; t += -x if i + 1 < len(s) and v[s[i+1]] > x else x
    return t

NOTE_RE = re.compile(r'^(Párrafo|Párrafos|Fracción|Fracciones|Artículo|Inciso|Incisos|Tabla|Tarifa|Sección|Capítulo|Apartado|Reforma|Denominación|Título|Cuota|Cuotas|Numeral|Subinciso|Fe de erratas)\b.*DOF \d{2}-\d{2}-\d{4}')
FRAC_RE = re.compile(r'^(' + ROM + r')\.-?[\s\t]+(.*)$')
INC_RE = re.compile(r'^([a-z])\)[\s\t]+(.*)$')
APT_RE = re.compile(r'^([A-H])\.[\s\t]+(.*)$')
ART_HEAD = re.compile(r'^Art[íi]culo\s+(' + ARTN + r')\s*(?:\.-|\.|-)\s*(.*)$')

def parse_articles(lines, law, base_line=0):
    """Divide un rango de líneas de un texto de ley en artículos con unidades (párrafos, fracciones, incisos, tablas)."""
    arts = collections.OrderedDict(); cur = None
    for i, raw in enumerate(lines):
        ln = base_line + i + 1
        line = raw.rstrip()
        m = ART_HEAD.match(line.strip()) if not line.startswith('\t') else None
        if m:
            aid = norm_art(m.group(1))
            if aid in arts:  # repetido (p.ej. en decretos); conservar el primero
                cur = None; continue
            cur = {'law': law, 'article': aid, 'line': ln, 'units': [], 'status': 'vigente', 'notes': []}
            arts[aid] = cur
            st = {'p': 0, 'apt': None, 'frac': None, 'fp': 0, 'table': None}
            cur['_st'] = st
            body = m.group(2).strip()
            if re.fullmatch(r'\(?Se deroga\)?\.?', body):
                cur['status'] = 'derogado'
            if body:
                st['p'] += 1
                cur['units'].append({'id': f'p{st["p"]}', 'kind': 'parrafo', 'text': body, 'line': ln})
            continue
        if cur is None: continue
        s = line.strip(); st = cur['_st']
        if not s: continue
        if re.match(r'^(TÍTULO|CAPÍTULO|SECCIÓN|Sección|Capítulo|Título|TRANSITORIOS|Transitorios)\b', s) and not NOTE_RE.match(s) and len(s) < 140 and not s.endswith('.'):
            cur = None; continue
        if NOTE_RE.match(s) and len(s) < 300:
            tgt = cur['units'][-1] if cur['units'] else cur
            tgt.setdefault('notes', []).append(s)
            if s.startswith('Artículo') and 'erogado' in s: cur['status'] = 'derogado'
            continue
        indented = line.startswith('\t') or line.startswith('    ')
        fm = FRAC_RE.match(s); im = INC_RE.match(s); am = APT_RE.match(s)
        if am and not indented and not fm:
            st['apt'] = am.group(1); st['frac'] = None
            cur['units'].append({'id': f'ap{am.group(1)}', 'kind': 'apartado', 'text': am.group(2), 'line': ln}); continue
        if fm and roman_ok(fm.group(1)):
            st['frac'] = fm.group(1); st['fp'] = 1
            pre = (f'ap{st["apt"]}.' if st['apt'] else '')
            u = {'id': f'{pre}f{fm.group(1)}', 'kind': 'fraccion', 'text': fm.group(2), 'line': ln}
            if re.fullmatch(r'\(?Se deroga\)?\.?', fm.group(2).strip()): u['derogada'] = True
            cur['units'].append(u); continue
        if im:
            pre = (f'ap{st["apt"]}.' if st['apt'] else '') + (f'f{st["frac"]}.' if st['frac'] else f'p{st["p"]}.')
            cur['units'].append({'id': f'{pre}i{im.group(1)}', 'kind': 'inciso', 'text': im.group(2), 'line': ln}); continue
        if s.startswith('TABLA') or s.startswith('TARIFA'):
            st['table'] = {'id': f't{sum(1 for u in cur["units"] if u["kind"]=="tabla")+1}', 'kind': 'tabla', 'title': s, 'rows': [], 'line': ln, 'after_paragraph': st['p']}
            cur['units'].append(st['table']); continue
        if st['table'] is not None and '\t' in s:
            st['table']['rows'].append([c.strip() for c in s.split('\t') if c.strip()]); continue
        st['table'] = None
        if indented and st['frac']:
            st['fp'] += 1
            pre = (f'ap{st["apt"]}.' if st['apt'] else '')
            cur['units'].append({'id': f'{pre}f{st["frac"]}.p{st["fp"]}', 'kind': 'parrafo_fraccion', 'text': s, 'line': ln}); continue
        if s == '...' or s == '…':
            st['p'] += 1; cur['units'].append({'id': f'p{st["p"]}', 'kind': 'elidido', 'text': s, 'line': ln}); continue
        st['frac'] = None; st['apt'] = None if not indented else st['apt']
        st['p'] += 1
        cur['units'].append({'id': f'p{st["p"]}', 'kind': 'parrafo', 'text': s, 'line': ln})
    for a in arts.values():
        st = a.pop('_st', None)
        a['paragraph_count'] = sum(1 for u in a['units'] if u['kind'] in ('parrafo', 'elidido'))
        a['fracciones'] = sorted({u['id'] for u in a['units'] if u['kind'] == 'fraccion'})
    return arts

def roman_ok(r):
    return bool(re.fullmatch(r'M{0,3}(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})', r)) and r != ''

def law_slice(txt, end_marker_line):
    return txt.split('\n')[:end_marker_line]

# ------------------------------------------------------------------ referencias
LAWPAT = [
  (r'(?:esta|la presente) Ley', 'SELF'), (r'este Código', 'SELF'), (r'este ordenamiento', 'SELF'),
  (r'(?:la )?(?:misma|citada|referida|dicha|mencionada) Ley', 'PREV'), (r'(?:del )?(?:mismo|citado|referido) ordenamiento', 'PREV'),
  (r'(?:los |el )?ordenamientos? (?:antes )?citados?', 'PREV'), (r'(?:el )?(?:citado|referido|propio|mencionado) Código|dicho Código', 'PREV'),
  (r'su Reglamento', 'RPREV'), (r'Reglamento del CFF|Reglamento del Código Fiscal de la Federación', 'RCFF'),
  (r'Reglamento de (?:la Ley del ISR|la Ley del Impuesto sobre la Renta|esta Ley)', 'RLISR'),
  (r'Ley del ISR|Ley del Impuesto sobre la Renta|LISR', 'LISR'),
  (r'CFF|Código Fiscal de la Federación', 'CFF'),
  (r'Ley del IVA|Ley del Impuesto al Valor Agregado|LIVA', 'LIVA'),
  (r'Ley del IEPS|Ley del Impuesto Especial sobre Producción y Servicios|LIEPS', 'LIEPS'),
  (r'LIF|Ley de Ingresos de la Federación[^,.;]*', 'LIF'),
  (r'Ley Federal de(?:l)? Trabajo', 'LFT'), (r'Ley de Ingresos sobre Hidrocarburos', 'LISH'), (r'Constitución Política de los Estados Unidos Mexicanos', 'CPEUM'),
  (r'Ley del Sector Hidrocarburos', 'LSH'), (r'Ley Aduanera', 'LA'), (r'Ley del Seguro Social', 'LSS'),
  (r'Ley Federal de Derechos', 'LFD'), (r'Código Penal Federal', 'CPF'), (r'Código Civil Federal', 'CCF'),
  (r'Ley Federal de Procedimiento Contencioso Administrativo', 'LFPCA'), (r'Ley del Mercado de Valores', 'LMV'),
  (r'Ley de Instituciones de Crédito', 'LIC'), (r'Ley General de Sociedades Mercantiles', 'LGSM'),
  (r'Ley del Instituto del Fondo Nacional de la Vivienda para los Trabajadores', 'LINFONAVIT'),
  (r'Ley de los Sistemas de Ahorro para el Retiro', 'LSAR'), (r'Ley de Coordinación Fiscal', 'LCF'),
  (r'Ley Federal para la Prevención e Identificación de Operaciones con Recursos de Procedencia Ilícita', 'LFPIORPI'),
]
DESIG = r'(?:\s*,?\s*(?:ambos\s+|todos\s+)?(?:de\s+la|del|de\s+el|de\s+este|de\s+esta|de\s+su|de|del\s+propio)\s+(?P<law>' + '|'.join(p for p, _ in LAWPAT) + r'))'
INCQ = r'(?:\s*,?\s*incisos?\s+[a-z]\)(?:\s*(?:,|y|o)\s*[a-z]\))*)?'
QUAL = (r'(?:fracci(?:ón|ones)\s+' + ROM + INCQ + r'(?:\s*(?:,|y|o|a)\s*' + ROM + r'\b' + INCQ + r')*'
        r'|incisos?\s+[a-z]\)(?:\s*(?:,|y|o)\s*[a-z]\))*'
        r'|subincisos?\s+[ivx]+\)'
        r'|numerales?\s+\d+'
        r'|apartados?\s+[A-H]\b(?:\s*,?\s*fracci(?:ón|ones)\s+' + ROM + r')?(?:\s*(?:,|y)\s*[A-H]\b(?:\s*,?\s*fracci(?:ón|ones)\s+' + ROM + r')?)*'
        r'|párrafos?\s+' + ORD + r'(?:\s*(?:,|y|o)\s*' + ORD + r')*'
        r'|' + ORD + r'(?:\s*(?:,|y|o)\s*' + ORD + r')*\s+párrafos?'
        r'|primer\s+párrafo|último\s+párrafo)')
ITEM = r'(?P<a>' + ARTN + r')(?P<q>(?:\s*,?\s*' + QUAL + r')*)'
ITEM_N = ITEM.replace('?P<a>', '?:').replace('?P<q>', '?:')
ARTBLOCK = re.compile(r'art[íi]culos?\s+(?P<items>' + ITEM_N + r'(?:\s*(?:,|;|\by\b|\bo\b|\be\b)\s*' + ITEM_N + r')*)' + r'(?:' + DESIG + r')?', re.I)
CONT = re.compile(r'\s*(?:,|;|\by\b)\s*(?:el\s+|los\s+)?(?:art[íi]culos?\s+)?(?P<items>' + ITEM_N + r'(?:\s*(?:,|;|\by\b|\bo\b)\s*' + ITEM_N + r')*)' + DESIG)
PREQ = re.compile(r'(?P<pq>(?:(?:el|la|los|las)\s+)?(?:inciso\s+[a-z]\)|fracci[óo]n(?:es)?\s+' + ROM + r'(?:\s*(?:,|y)\s*' + ROM + r')*|' + ORD + r'(?:\s*(?:,|y)\s*' + ORD + r')*\s+párrafos?|párrafos?\s+' + ORD + r'|apartado\s+[A-H])(?:\s*,?\s*(?:de\s+la|del|de)\s+(?:inciso\s+[a-z]\)|fracci[óo]n\s+' + ROM + r'|' + ORD + r'\s+párrafo|párrafo\s+' + ORD + r'|apartado\s+[A-H]))*\s*,?\s*(?:de\s+la|del|de\s+los|de\s+las|de)\s+)$', re.I)
ITEMRE = re.compile(ITEM)
STRUCT = re.compile(r'(?:del\s+|el\s+|al\s+)?(?P<s>(?:Título\s+' + ROM + r'(?:,\s*Capítulo\s+' + ROM + r'(?:,\s*Secci(?:ón|ones)\s+' + ROM + r'(?:\s*(?:y|o)\s*' + ROM + r')?)?(?:\s+o\s+Capítulo\s+' + ROM + r')?)?)|(?:Capítulos?\s+' + ROM + r'(?:\s*(?:y|o)\s*' + ROM + r')?\s+del\s+Título\s+' + ROM + r'))' + r'(?:' + DESIG + r')?')
VAGUE = re.compile(r'(reglas de carácter general[^.;]*|(?:su|el|este|del) Reglamento(?! del CFF| del Código| de la Ley del)(?: de (?:esta Ley|este Código))?|en los términos que (?:señale|establezca|determine|se determine|fije)[^.;]*|mediante disposiciones de carácter general[^.;]*)', re.I)
RULE_REF = re.compile(r'reglas?\s+((?:\d+\.\d+(?:\.\d+)*\.?(?:\s*(?:,|y)\s*)?)+)')

def parse_qual(q):
    q = q or ''
    out = {}
    fr = re.findall(r'fracci(?:ón|ones)\s+((?:' + ROM + r')(?:\s*(?:,|y|o|a)\s*' + ROM + r'\b)*)', q)
    if fr: out['fracciones'] = re.findall(ROM, ' '.join(fr))
    inc = re.findall(r'\b([a-z])\)', q)
    if inc: out['incisos'] = inc
    ap = re.findall(r'(?:apartados?\s+|(?<=\by\s)|(?<=,\s))([A-H])\b', q) if re.search(r'apartado', q) else []
    if ap: out['apartados'] = ap
    ps = re.findall(r'(' + ORD + r')(?=[^a-zé]|$)', q.lower()) if 'párrafo' in q.lower() else []
    if ps: out['parrafos'] = [ORDV.get(p, p) for p in ps]
    return out

def resolve_law(token, ctx_law, prev_law):
    if token is None: return None
    for pat, code in LAWPAT:
        if re.fullmatch(pat, token.strip(), re.I):
            if code == 'SELF': return ctx_law
            if code == 'PREV': return prev_law or ctx_law
            if code == 'RPREV': return {'CFF': 'RCFF', 'LISR': 'RLISR', 'LIVA': 'RLIVA'}.get(prev_law or ctx_law, 'R' + str(prev_law or ctx_law))
            return code
    return 'OTRA:' + token

def extract_refs(text, ctx_law, default_law):
    """Devuelve referencias explícitas (a artículo), estructurales y reenvíos vagos."""
    t = re.sub(r'\s+', ' ', text)
    t = re.sub(r'\b(\d{2,3})([A-J])\b(?=,| |\.)', r'\1-\2', t)  # 113E -> 113-E (cortes de línea del PDF)
    refs = []; prev = None
    for m in ARTBLOCK.finditer(t):
        items = m.group('items'); lawtok = m.groupdict().get('law')
        law = resolve_law(lawtok, ctx_law, prev) if lawtok else None
        lookahead = False
        if not lawtok:
            nxt = re.search(r'art[íi]culo', t[m.end():m.end() + 220])
            window = t[m.end():m.end() + (nxt.start() if nxt else 220)]
            d = re.search(DESIG, window)
            if d and not re.search(r'[.;]', window[:d.start()]):
                lawtok = d.group('law'); law = resolve_law(lawtok, ctx_law, prev); lookahead = True
        pre = PREQ.search(t[max(0, m.start() - 160):m.start()])
        prequal = parse_qual(pre.group('pq')) if pre else {}
        blocks = [(items, law, lawtok, m.start(), m.end())]
        pos = m.end()
        while lawtok:
            c = CONT.match(t, pos)
            if not c: break
            lt = c.group('law'); l2 = resolve_law(lt, ctx_law, law)
            blocks.append((c.group('items'), l2, lt, c.start(), c.end())); pos = c.end()
        for k, (its, lw, lt, s0, e0) in enumerate(blocks):
            if lw is None: lw = default_law; implicit = True
            else: implicit = False
            first = True
            for im in ITEMRE.finditer(its):
                a = norm_art(im.group('a'))
                q = parse_qual(im.group('q'))
                if first and k == 0 and prequal and not q: q = prequal
                first = False
                refs.append({'type': 'articulo', 'law': lw, 'article': a, **q, 'implicit_law': implicit, 'law_by_lookahead': lookahead and k == 0,
                             'citing_text': t[max(0, s0 - (len(pre.group('pq')) if (pre and k == 0) else 0)):e0].strip()})
            prev = lw
    for m in STRUCT.finditer(t):
        lt = m.groupdict().get('law'); lw = resolve_law(lt, ctx_law, prev) if lt else (default_law or 'LISR')
        refs.append({'type': 'estructura', 'law': lw, 'implicit_law': not lt, 'path': m.group('s'), 'citing_text': m.group(0).strip()})
    for m in VAGUE.finditer(t):
        if re.search(r'\d+\s+de\s+$', t[max(0, m.start() - 8):m.start()]): continue
        refs.append({'type': 'reenvio', 'law': ctx_law, 'citing_text': m.group(0).strip()[:300]})
    for m in RULE_REF.finditer(t):
        for r in re.findall(r'\d+\.\d+(?:\.\d+)*', m.group(1)):
            refs.append({'type': 'regla', 'law': 'RMF2026', 'rule': r + '.', 'citing_text': m.group(0).strip()})
    return refs

# ------------------------------------------------------------------ estructura (títulos/capítulos/secciones) de la LISR
def struct_index(lines):
    idx = {}; T = C_ = S = None
    for i, l in enumerate(lines):
        s = l.strip()
        m = re.match(r'^(TÍTULO|Título)\s+(' + ROM + r')\b', s)
        if m and len(s) < 40: T = m.group(2); C_ = S = None; idx[(T,)] = {'line': i+1, 'status': 'vigente'}; last = (T,); continue
        m = re.match(r'^(CAPÍTULO|Capítulo)\s+(' + ROM + r')\b', s)
        if m and len(s) < 40 and T: C_ = m.group(2); S = None; idx[(T, C_)] = {'line': i+1, 'status': 'vigente'}; last = (T, C_); continue
        m = re.match(r'^(SECCIÓN|Sección)\s+(' + ROM + r')\b', s)
        if m and len(s) < 40 and T and C_: S = m.group(2); idx[(T, C_, S)] = {'line': i+1, 'status': 'vigente'}; last = (T, C_, S); continue
        if re.match(r'^(Sección|Capítulo|Título) derogad[oa]', s) and T:
            idx[last]['status'] = 'derogado'; idx[last]['note'] = s
    return idx

def parse_struct_path(p):
    out = []
    m = re.match(r'Título\s+(' + ROM + r')(?:,\s*Capítulo\s+(' + ROM + r'))?(?:,\s*Secci(?:ón|ones)\s+(' + ROM + r')(?:\s*(?:y|o)\s*(' + ROM + r'))?)?(?:\s+o\s+Capítulo\s+(' + ROM + r'))?', p)
    if m:
        T, Cc, S1, S2, C2 = m.groups()
        if S1: out.append((T, Cc, S1))
        if S2: out.append((T, Cc, S2))
        if Cc and not S1: out.append((T, Cc))
        if not Cc: out.append((T,))
        if C2: out.append((T, C2))
        return out
    m = re.match(r'Capítulos?\s+(' + ROM + r')(?:\s*(?:y|o)\s*(' + ROM + r'))?\s+del\s+Título\s+(' + ROM + r')', p)
    if m:
        a, b, T = m.groups(); out.append((T, a))
        if b: out.append((T, b))
    return out

# ------------------------------------------------------------------ RMF 3.13
def parse_rmf(raw_lines, start, end):
    L = raw_lines[start:end]; clean = []
    for l in L:
        s = l.strip()
        if s == 'DIARIO OFICIAL' or re.fullmatch(r'\d{1,4}', s) or re.fullmatch(r'(Domingo|Lunes|Martes|Miércoles|Jueves|Viernes|Sábado) \d+ de \w+ de 20\d\d', s):
            continue
        clean.append(s)
    rules = collections.OrderedDict(); i = 0; title_buf = []
    blocks = []
    for k, s in enumerate(clean):
        if re.fullmatch(r'3\.13\.\d+\.', s): blocks.append(k)
    for bi, k in enumerate(blocks):
        num = clean[k]
        # título: líneas no vacías previas hasta la línea de referencias del bloque anterior
        t = []; j = k - 1
        while j >= 0 and clean[j] != '' and not re.match(r'^(LISR|CFF|LIVA|LIEPS|LIF|RCFF|RLISR|RMF|Capítulo)\b', clean[j]):
            t.insert(0, clean[j]); j -= 1
        if not t:
            j = k - 2
            while j >= 0 and clean[j] != '' and not re.match(r'^(LISR|CFF|LIVA|LIEPS|LIF|RCFF|RLISR|RMF|Capítulo)\b', clean[j]):
                t.insert(0, clean[j]); j -= 1
        endk = blocks[bi + 1] if bi + 1 < len(blocks) else len(clean)
        body = clean[k + 1:endk]
        # quitar título de la siguiente regla
        footer_idx = max([x for x, s2 in enumerate(body) if re.match(r'^(LISR|CFF|LIVA|LIEPS|LIF|RCFF|RLISR|RMF)\s+\d', s2)], default=None)
        footer = body[footer_idx] if footer_idx is not None else ''
        body = body[:footer_idx] if footer_idx is not None else body
        # armar párrafos y fracciones
        units = []; buf = []; cur_frac = None; p = 0
        def flush():
            nonlocal buf, p
            if not buf: return
            txt = ' '.join(buf).strip(); buf = []
            if cur_frac and units and units[-1].get('_open'):
                units[-1]['text'] = (units[-1]['text'] + ' ' + txt).strip(); return
            p += 1; units.append({'id': f'p{p}', 'kind': 'parrafo', 'text': txt})
        for s2 in body:
            if re.fullmatch(ROM + r'\.', s2):
                flush(); cur_frac = s2[:-1]
                for u in units: u.pop('_open', None)
                units.append({'id': f'f{cur_frac}', 'kind': 'fraccion', 'text': '', '_open': True}); continue
            if s2 == '':
                if buf:
                    flush()
                    if cur_frac:
                        for u in units: u.pop('_open', None)
                continue
            if cur_frac is not None and buf == [] and units and not units[-1].get('_open') and s2[:1].isupper():
                cur_frac = None
            buf.append(s2)
            if s2.endswith('.') and not cur_frac:
                flush()
        flush()
        for u in units: u.pop('_open', None)
        # unir párrafos partidos (líneas que no terminan en punto)
        merged = []
        for u in units:
            if merged and u['kind'] == 'parrafo' and merged[-1]['kind'] == 'parrafo' and not re.search(r'[.:;]$', merged[-1]['text']):
                merged[-1]['text'] += ' ' + u['text']
            else:
                merged.append(u)
        pc = 0
        for u in merged:
            if u['kind'] == 'parrafo': pc += 1; u['id'] = f'p{pc}'
            u['text'] = re.sub(r'(\w)- (\w)', r'\1-\2', u['text'])
        rules[num] = {'law': 'RMF2026', 'rule': num, 'title': ' '.join(t), 'units': merged, 'footer_refs_raw': footer,
                      'footer_refs': parse_footer(footer)}
    return rules, clean

def parse_footer(f):
    out = []; law = None
    for tok in re.split(r',\s*', f):
        tok = tok.strip()
        m = re.match(r'^(LISR|CFF|LIVA|LIEPS|LIF|RCFF|RLISR|RMF)\s+(.*)$', tok)
        if m: law, tok = m.group(1), m.group(2)
        if tok and law: out.append({'law': law, 'article': norm_art(tok) if law != 'RMF' else tok})
    return out
