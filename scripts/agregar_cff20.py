#!/usr/bin/env python3
"""Genera articles/CFF/20.json (CFF art. 20) con el mismo formato que los demás artículos.
El parser cuenta como «párrafos» las dos líneas de nota que siguen al párrafo séptimo (medios de pago);
aquí se pasan a `notes` de p7 y se renumera para que pN sea el N-ésimo párrafo de la ley.
Resultado: el ajuste de centavos para el pago es el párrafo décimo (p10)."""
import json, os
import lexmx as L
cff = L.read(L.C('doc_txt', 'CFF.txt')).split('\n')
end = [i for i, l in enumerate(cff) if l.strip() == 'TRANSITORIOS'][0]
a = L.parse_articles(cff[:end], 'CFF')['20']
U = a['units']; byid = {u['id']: u for u in U}
n1, n2 = byid['p8'], byid['p9']
assert n1['text'].startswith('Cantidades del párrafo') and n2['text'].startswith('Actualizadas DOF')
byid['p7']['notes'] = [n1['text'].strip(), n2['text'].strip()]
new, k = [], 0
for u in U:
    if u['id'] in ('p8', 'p9'): continue
    if u['kind'] == 'parrafo':
        k += 1; u = dict(u); u['id'] = f'p{k}'
    new.append(u)
out = {'id': 'CFF:20', 'law': 'CFF', 'article': '20', 'level': 1, 'status': a['status'],
       'source': 'corpus/doc_txt/CFF.txt (de corpus/CFF.doc), línea %d' % a['line'], 'paragraph_count': k, 'units': new,
       'nota_numeracion': 'Los ids pN cuentan los párrafos de la ley, no las líneas del texto: las dos líneas «Cantidades del párrafo actualizadas… / Actualizadas DOF…» son notas del párrafo séptimo (medios de pago) y no cuentan. El ajuste de centavos para el pago es el párrafo décimo (p10); el séptimo (p7) es el de los medios de pago.'}
with open(os.path.join(L.ROOT, 'articles/CFF/20.json'), 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print('CFF 20:', k, 'párrafos')
