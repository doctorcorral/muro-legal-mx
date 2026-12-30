#!/usr/bin/env python3
"""Verifica que cada cita entre comillas dobles ("...") de los libros Muro aparezca verbatim en corpus/.
Una cita con «...» o "…" se parte en fragmentos y cada fragmento debe aparecer. Se normalizan espacios
y saltos de línea (las citas largas se parten en varios comentarios `--`). Fragmentos de menos de 12
caracteres no se verifican (son palabras sueltas). Sale con código 1 si alguna cita no aparece.
Cada libro se verifica contra el corpus de su versión (v1.3):
- resico_113E.muro y hechos.muro (texto vigente en 2026): la LISR se busca en el decreto DOF 12-11-2021
  (que publica completa la Sección IV), no en el consolidado ni en el decreto de 2026, que traen el texto
  que rige desde el 1-ene-2027. Así una cita del texto de 2027 no pasa por del de 2026.
- *_2027.muro (texto que rige desde el 1-ene-2027): decreto DOF 13-11-2026, LISR consolidada (que ya trae
  ese texto), CFF, LIF 2027 y RMF 2027 (cap. 3.13 y transitorios). Así una cita del texto de 2026 no pasa por del de 2027.
- vigencias.muro cita transitorios y cifras de las dos versiones: se busca en todo el corpus.
`--md` verifica además las citas entre «» de DESIGN.md (fragmentos de 25 caracteres o más, partidos
en «[...]»), contra todo el corpus, porque DESIGN cita también el texto de 2027."""
import os, re, sys, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def norm(t): return re.sub(r'\s+', ' ', t.replace('’', "'")).strip()
def leer(fs): return ' '.join(norm(open(os.path.join(ROOT, f), encoding='utf-8', errors='replace').read()) for f in fs)
V2026 = ['corpus/reformas/LISR_ref07_12nov21.txt',
         'corpus/doc_txt/CFF.txt', 'corpus/doc_txt/LIF2026.txt',
         'corpus/rmf/rmf_3_13_clean.txt', 'corpus/rmf/RMF2026_raw.txt']
V2027 = ['corpus/reformas/LISR_ref09_13nov26.txt', 'corpus/doc_txt/LISR.txt',
         'corpus/doc_txt/CFF.txt', 'corpus/doc_txt/LIF2027.txt',
         'corpus/rmf/rmf_3_13_2027_clean.txt', 'corpus/rmf/RMF2027_raw.txt',
         'corpus/rmf/RMF2027_transitorios.txt']
TODO = V2026 + V2027 + ['corpus/rmf/RMF2026_DOF_281225.txt', 'corpus/rmf/5aRM_RMF2026_DOF_17122026.txt']
CORPUS = {'2026': leer(V2026), '2027': leer(V2027), 'todo': leer(TODO)}
def version(f):
    b = os.path.basename(f)
    if b == 'vigencias.muro': return 'todo'
    return '2027' if '_2027' in b else '2026'
MD = '--md' in sys.argv
if MD: sys.argv.remove('--md')
files = sys.argv[1:] or sorted(glob.glob(os.path.join(ROOT, 'muro', '*.muro')))
bad = ok = 0
for f in files:
    corpus = CORPUS[version(f)]
    lines = open(f, encoding='utf-8').read().split('\n')
    # une los comentarios contiguos en un bloque de texto
    blocks, cur = [], []
    for l in lines:
        m = re.match(r'\s*--\s?(.*)', l)
        if m: cur.append(m.group(1))
        elif cur: blocks.append(' '.join(cur)); cur = []
    if cur: blocks.append(' '.join(cur))
    for b in blocks:
        for q in re.findall(r'"([^"]+)"', b):
            for frag in re.split(r'\.\.\.|…', q):
                frag = norm(frag).strip(' ,;:')
                if len(frag) < 12: continue
                if frag in corpus: ok += 1
                else: bad += 1; print('NO ENCONTRADA:', os.path.basename(f), f'(corpus {version(f)})', '|', frag[:160])
print(f'{ok} fragmentos verificados, {bad} sin encontrar')
if MD:
    todo = CORPUS['todo']
    mok = mbad = 0
    for q in re.findall(r'«([^»]+)»', open(os.path.join(ROOT, 'DESIGN.md'), encoding='utf-8').read()):
        for frag in re.split(r'\[\.\.\.\]|\.\.\.|…', q):
            frag = norm(frag).strip(' ,;:')
            if len(frag) < 25: continue
            if frag in todo: mok += 1
            else: mbad += 1; print('DESIGN.md NO ENCONTRADA:', frag[:160])
    print(f'DESIGN.md: {mok} fragmentos verificados, {mbad} sin encontrar')
    bad += mbad
sys.exit(1 if bad else 0)
