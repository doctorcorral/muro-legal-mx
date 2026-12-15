#!/usr/bin/env python3
"""Genera en muro/hechos.muro el calendario inyectado del CFF art. 12 para los periodos de juguete.
Días inhábiles de los cinco meses de 2026: sábados, domingos y las fechas del CFF art. 12 p1
(1-ene, primer lunes de febrero, tercer lunes de marzo, 1 y 5 de mayo, 16-sep, tercer lunes de
noviembre, 25-dic; el 1-dic sexenal no toca en 2026). Esos meses no incluyen vacaciones (p2: para
declaraciones y pagos son hábiles) ni cierres de oficinas. `mes-prorroga-viernes` es aparte: no es
una fecha de 2026; marca un cierre el día 17 para fijar la prórroga repetida del viernes.
`d` = días naturales desde el último día del periodo; se escribe la ventana 17..37 que usa el modelo."""
import datetime as D, calendar, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(ROOT, 'muro', 'hechos.muro')
PERIODOS = [(2026, 1), (2026, 2), (2026, 3), (2026, 4), (2026, 9)]
def nth_monday(y, m, n):
    d = D.date(y, m, 1); d += D.timedelta((7 - d.weekday()) % 7); return d + D.timedelta(7 * (n - 1))
FERIADOS = set()
for y in (2026, 2027):
    FERIADOS |= {D.date(y, 1, 1), nth_monday(y, 2, 1), nth_monday(y, 3, 3), D.date(y, 5, 1), D.date(y, 5, 5),
                 D.date(y, 9, 16), nth_monday(y, 11, 3), D.date(y, 12, 25)}
def nombre(y, m): return f'mes-{y}-{m:02d}'
def ultimo(y, m): return D.date(y, m, calendar.monthrange(y, m)[1])
def lista(ds):
    if not ds: return 'false'
    e = f'(match (eqi d (toU64 {ds[-1]})) motive (λ _ → Bool) | wtrue => true | wfalse => false)'
    for x in reversed(ds[:-1]): e = f'or ((match (eqi d (toU64 {x})) motive (λ _ → Bool) | wtrue => true | wfalse => false)) ({e})'
    return e
out = ['-- BEGIN calendario (generado por scripts/gen_calendario.py; no editar a mano)', '-- ' + __doc__.split('\n')[1]]
inh, vie = [], []
for y, m in PERIODOS:
    base = ultimo(y, m)
    dias = [(d, base + D.timedelta(d)) for d in range(17, 38)]
    i = [d for d, f in dias if f.weekday() >= 5 or f in FERIADOS]
    v = [d for d, f in dias if f.weekday() == 4]
    out.append(f'-- {nombre(y, m)}: d=17 es {base + D.timedelta(17)} ({(base + D.timedelta(17)).strftime("%A")}); inhábiles d={i}; viernes d={v}')
    inh.append((nombre(y, m), lista(i))); vie.append((nombre(y, m), lista(v)))
# Calendario sintético. No corresponde a un mes de 2026: d=17 es inhábil (oficinas cerradas),
# d=18 es viernes hábil, d=19 y 20 son fin de semana y d=21 es hábil. Sirve para fijar la prórroga
# repetida del viernes ante banco (CFF 12 p5), que en 2026 no se actualiza en ningún día 17 del RESICO.
out.append('-- mes-prorroga-viernes: sintético, no es un mes de 2026; d=17 inhábil, d=18 viernes, d=21 hábil')
inh.append(('mes-prorroga-viernes', lista([17, 19, 20, 26, 27, 33, 34])))
vie.append(('mes-prorroga-viernes', lista([18, 25, 32])))
# d=17 es una fecha del párrafo primero del CFF 12 en día de semana (no viernes). El plazo se corre al 18.
out.append('-- mes-festivo-p1: sintético; d=17 inhábil por fecha del p1, d=18 hábil y no es viernes')
inh.append(('mes-festivo-p1', lista([17, 19, 20, 26, 27, 33, 34])))
vie.append(('mes-festivo-p1', lista([25, 32])))
# Ningún día de 17 a 37 cierra. El buscador devuelve 37 y ese día tampoco cierra.
out.append('-- mes-sin-dia-habil: sintético; d=17..37 inhábiles. No es un calendario de 2026.')
inh.append(('mes-sin-dia-habil', lista(list(range(17, 38)))))
vie.append(('mes-sin-dia-habil', 'false'))
for fn, rows in (('es-dia-inhabil-cff-12', inh), ('es-viernes', vie)):
    out += ['', f'def {fn} : run Π (+ p : Periodo) → Π (+ d : U64) → Bool :=', '  λ (+ p : Periodo) → λ (+ d : U64) →',
            '    match p motive (λ _ → Bool)'] + [f'      | {n} => {e}' for n, e in rows]
out.append('-- END calendario')
blk = '\n'.join(out)
src = open(F, encoding='utf-8').read()
if '-- BEGIN calendario' in src:
    src = re.sub(r'-- BEGIN calendario.*?-- END calendario', lambda m: blk, src, flags=re.S)
else:
    a = src.index('-- ------------------------------------------------------------------ flujos de meses de juguete')
    src = src[:a] + blk + '\n\n' + src[a:]
open(F, 'w', encoding='utf-8').write(src)
print(blk[:1500])
