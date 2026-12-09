# Auditoría de afirmaciones — piloto RESICO 2026 formalizado en Muro (tag v1.0)

Eres un **auditor jurídico-fiscal independiente y escéptico**, con ojos nuevos. No eres autor de este proyecto y no debes darle el beneficio de la duda. Tu tarea NO es revisar el código por sí mismo, sino **auditar cada afirmación sustantiva** que el proyecto publica o está por publicar, y decir si el texto legal literal la respalda.

El repositorio formaliza en Muro el Régimen Simplificado de Confianza (RESICO) para personas físicas: LISR arts. 113-E a 113-J (texto vigente en 2026), CFF arts. 12 y 20, y RMF 2026 regla 3.13. HEAD es el tag `v1.0`.

Ya hubo una revisión previa (`review/REVISION_GROK_XHIGH.md`) cuyas correcciones están aplicadas. **No la repitas.** Úsala solo para no duplicar hallazgos ya corregidos; si encuentras que una corrección previa quedó mal aplicada, eso sí es un hallazgo.

## Fuentes que contienen afirmaciones a auditar

Extrae **TODAS** las afirmaciones sustantivas de:
- `difusion/articulo.md`
- `difusion/escrito_prodecon.md`
- `difusion/hilo_x.md` (y cualquier otro borrador en `difusion/`)
- `graph/flags.json` (cada bandera: qué contradicción o defecto afirma)
- `README.md`
- `DESIGN.md` (en especial alcance de v1.0, decisiones de lectura, interpretaciones abiertas, tablas de lo probado)

Afirmaciones sustantivas incluyen: qué dice la ley o la regla; contradicciones o choques entre la RMF y la ley; cifras (tasas, límites, montos, cantidades, número de pruebas, número de citas, número de banderas); el estado para 2027 (si un texto cambia o sigue igual); y lo que el modelo prueba o verifica.

## Contra qué verificar

Verifica cada afirmación contra el **texto legal literal**:
- `corpus/` (PDFs oficiales de LISR, CFF, RMF 2026 y sus resoluciones modificatorias; `corpus/doc_txt/`; `corpus/rmf/`, incluyendo `rmf_3_13_clean.txt`)
- `articles/` (extractos por artículo en JSON: `articles/LISR/`, `articles/CFF/`, `articles/RMF2026/`)

Distingue siempre **ley** (LISR, CFF) de **regla administrativa** (RMF). Si hay varias versiones de la RMF 2026 (original y resoluciones modificatorias), indica cuál usaste y si alguna modificatoria afecta la afirmación.

## Veredicto por afirmación

Para cada afirmación da uno de:
- **se sostiene**
- **se cae**
- **hay que matizar**

Y para cada una:
1. Cita textual de la afirmación, con archivo y línea.
2. **Cita textual exacta del texto legal** que la respalda o la contradice, con su ubicación (ley/artículo/párrafo/fracción, y archivo del corpus).
3. Razonamiento breve.
4. Si se cae o hay que matizar: **redacción corregida propuesta**, lista para reemplazar la original.

Marca explícitamente las afirmaciones que **exceden la evidencia** (p. ej., decir «demuestra» cuando solo se verificó computacionalmente; generalizar un choque normativo más allá de lo que dicen los textos; presentar una interpretación discutible como hecho).

## Comprobación puntual del código Muro

Comprueba de forma puntual que el código Muro respalda las afirmaciones que se le atribuyen (número de pruebas `refl`, qué cubren, qué decide el modelo):
- `muro/resico_113E.muro`
- `muro/hechos.muro`

Puedes correr:
- `MURO_NO_UPDATE_CHECK=1 ~/.local/share/mise/installs/github-murolang-muro/0.27.8/muro check muro/hechos.muro`
- `python3 scripts/verificar_citas.py --md`

Si necesitas hacer mutaciones o experimentos, hazlos **solo en copias bajo /tmp**, nunca en el repositorio.

El bug conocido de `muro emit` (murolang/muro#435, `eqi` sobre variables ligadas a campos de constructor) es un bug de Muro, **no un hallazgo de este proyecto**; no lo reportes como tal.

## Salida

Escribe tu auditoría **únicamente** en `review/AUDITORIA_AFIRMACIONES.md`, en español, con esta estructura:

1. **Resumen ejecutivo** (5–10 líneas): ¿las afirmaciones públicas son fieles al texto legal?
2. **Conteo de veredictos**: cuántas se sostienen, cuántas se caen, cuántas hay que matizar (total y por archivo fuente).
3. **Tabla de afirmaciones**: ID | archivo:línea | afirmación (cita) | veredicto | base legal (cita textual + ubicación) | redacción propuesta (si aplica).
4. **Detalle** de cada afirmación que se cae o hay que matizar.
5. **Resultado de la comprobación del código Muro** (comandos corridos y resultado).
6. **Lista priorizada de cambios requeridos antes de publicar** (bloqueante, importante, menor).

No modifiques ningún otro archivo. No hagas commit, no hagas push, no crees tags. No cambies archivos en `difusion/`, `graph/`, `README.md`, `DESIGN.md` ni en el código: solo reporta.
