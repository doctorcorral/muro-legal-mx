# muro-legal-mx

Formalización del derecho mexicano en [Muro](https://muro-lang.dev), inspirada en la formalización de la ley federal de EE.UU. en Lean de Lexifina.

**Piloto:** Régimen Simplificado de Confianza (RESICO) para personas físicas — LISR arts. 113-E a 113-J, artículos relacionados de la LISR y el CFF, y las reglas 3.13 de la RMF 2026.

**Versión: v1.0, alcance cerrado** (tag `v1.0`). Texto vigente en 2026. Verificado con **Muro 0.27.8**: `muro check muro/hechos.muro` y `muro emit muro/hechos.muro --backend elixir` (el `eqi` sobre campos de constructor se esquiva con `igual-u64`: [murolang/muro#435](https://github.com/murolang/muro/issues/435)). `python3 scripts/verificar_citas.py --md` comprueba las citas.

## Alcance de v1.0

Modelado, con cita verbatim y pruebas `refl` positivas y negativas: elegibilidad del 113-E (p1, p2, p6, p7 reingreso y p8 exclusiones) con los requisitos del 113-H; salida del p3 (113-G, 113-I p1); prohibición del 113-I p3 y exención agropecuaria (p9, p10) como predicados aparte; pago mensual (tabla del p5, retención del 113-J, ajuste del CFF 20); plazo del día 17 con la prórroga del CFF art. 12 sobre un calendario inyectado; y, en un bloque separado de la ley, las reglas 3.13.3 p1, 3.13.9 y 3.13.11 de la RMF 2026.

Fuera de alcance: la declaración anual del 113-F y su acreditamiento; el texto de 2027 (tendrá su propio libro); la base de CFDI cobrados sin IVA; el cálculo de la anualización del p2; el mes y el régimen tras la salida; las reglas 3.13.4, 3.13.3 p2 y 3.13.10; los p4, p6 y p7 del CFF 12; y las definiciones externas (art. 90, regímenes preferentes, CFF 32-D, 69-B), que entran como hechos. Razones en `DESIGN.md`, sección 0.

**Interpretaciones abiertas** (para validar con un fiscalista): el truncado al centavo antes del ajuste del CFF 20, la lectura del p6 («únicamente» y la suma contra el límite) y el tramo de la tabla que aplica la regla 3.13.11 al excedente agropecuario. Otras decisiones de lectura, en `DESIGN.md` §2.2.

- `corpus/` — textos fuente descargados (Cámara de Diputados, DOF, SAT) con `SHA256SUMS`; incluye la Ley Orgánica de la PRODECON (`LOPDC.pdf`), que cita el escrito.
- `articles/` — artículos y reglas extraídos verbatim en JSON (incluye `CFF/12.json`, cómputo de plazos, y `CFF/20.json`, redondeo de pago). Los artículos con reformas que rigen desde 2027 llevan `status: consolidado_con_reformas_vigentes_desde_2027-01-01`.
- `graph/` — grafo de referencias (`graph.json`) y banderas (`flags.json`: 12 entradas, 11 activas y la 10 retirada como falso positivo; `flags_auto.json`).
- `muro/` — `resico_113E.muro` (elegibilidad con 113-H y reingreso, salida, 113-I p3, agropecuarios, tabla mensual, retención, plazo con el CFF art. 12, obligación mensual coinductiva y, aparte, las reglas 3.13.3, 3.13.9 y 3.13.11 de la RMF) y `hechos.muro` (34 personas de juguete, cinco periodos con calendario real de 2026 y 127 pruebas). `muro/emitidos/` tiene el Elixir emitido y `comprobar.exs`, que lo ejecuta.
- `scripts/` — parser y build (`cd scripts && python3 build.py`); `verificar_citas.py` (cada cita del código y de DESIGN contra `corpus/`); `gen_personas.py` y `gen_calendario.py` (bloques generados de `hechos.muro`); `agregar_cff12.py` y `agregar_cff20.py`.
- `DESIGN.md` — enfoque de codificación.
- `difusion/` — borradores (artículo, hilo de X, escrito para PRODECON).
- `review/` — revisión escéptica del piloto (`REVISION_GROK_XHIGH.md`) y el prompt con que se pidió (`PROMPT.md`).

Las banderas son observaciones formales armadas con un script de búsqueda dirigida; no todas son contradicciones y todas requieren revisión de un especialista fiscal.
