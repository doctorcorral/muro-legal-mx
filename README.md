# muro-legal-mx

Formalización del derecho mexicano en [Muro](https://muro-lang.dev), inspirada en la formalización de la ley federal de EE.UU. en Lean de Lexifina.

**Piloto:** Régimen Simplificado de Confianza (RESICO) para personas físicas — LISR arts. 113-E a 113-J, artículos relacionados de la LISR y el CFF, y las reglas 3.13 de la RMF 2026.

- `corpus/` — textos fuente descargados (Cámara de Diputados, DOF, SAT) con `SHA256SUMS`.
- `articles/` — artículos y reglas extraídos verbatim en JSON (incluye `CFF/20.json`, redondeo de pago). Los artículos con reformas que rigen desde 2027 llevan `status: consolidado_con_reformas_vigentes_desde_2027-01-01`.
- `graph/` — grafo de referencias (`graph.json`) y banderas (`flags.json`: 12 entradas, 11 activas y la 10 retirada como falso positivo; `flags_auto.json`).
- `muro/` — `resico_113E.muro` (elegibilidad, tabla mensual, obligación mensual coinductiva) y `hechos.muro` (datos de ejemplo; `muro check muro/hechos.muro`, Muro v0.27.1).
- `scripts/` — parser y build (`cd scripts && python3 build.py`).
- `DESIGN.md` — enfoque de codificación.
- `difusion/` — borradores (artículo, hilo de X, escrito para PRODECON).
- `review/` — revisión escéptica del piloto (`REVISION_GROK_XHIGH.md`) y el prompt con que se pidió (`PROMPT.md`).

Las banderas son observaciones formales armadas con un script de búsqueda dirigida; no todas son contradicciones y todas requieren revisión de un especialista fiscal.
