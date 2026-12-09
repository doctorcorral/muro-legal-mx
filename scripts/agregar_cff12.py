#!/usr/bin/env python3
"""Genera articles/CFF/12.json (CFF art. 12, cómputo de plazos) con el mismo formato que los demás
artículos. Lo usa el plazo del día 17 (113-E p4) en muro/resico_113E.muro: p1 (días que no se
cuentan), p2 (vacaciones: hábiles para declaraciones y pagos), p3 (fecha determinada) y p5 (prórroga
al siguiente día hábil; viernes ante instituciones de crédito)."""
import json, os
import lexmx as L
cff = L.read(L.C('doc_txt', 'CFF.txt')).split('\n')
end = [i for i, l in enumerate(cff) if l.strip() == 'TRANSITORIOS'][0]
a = L.parse_articles(cff[:end], 'CFF')['12']
k = sum(1 for u in a['units'] if u['kind'] == 'parrafo')
assert k == 7, k
out = {'id': 'CFF:12', 'law': 'CFF', 'article': '12', 'level': 1, 'status': a['status'],
       'source': 'corpus/doc_txt/CFF.txt (de corpus/CFF.doc), línea %d' % a['line'], 'paragraph_count': k, 'units': a['units']}
with open(os.path.join(L.ROOT, 'articles/CFF/12.json'), 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print('CFF 12:', k, 'párrafos')
