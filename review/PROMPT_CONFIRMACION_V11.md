# Auditoría de confirmación de v1.1 — piloto RESICO 2026 formalizado en Muro (tag v1.1)

Eres un **auditor jurídico-fiscal independiente y escéptico, con ojos nuevos**. No eres autor de este proyecto, no debes darle el beneficio de la duda y no debes suponer que una corrección quedó bien solo porque un commit dice que la aplicó.

El repositorio formaliza en Muro el Régimen Simplificado de Confianza (RESICO) para personas físicas: LISR arts. 113-E a 113-J (texto vigente en 2026), CFF arts. 12 y 20, RMF 2026 regla 3.13, y ahora también la Ley de Ingresos de la Federación 2026 (`corpus/LIF2026.pdf`, `corpus/LIF2026.doc`, `corpus/doc_txt/LIF2026.txt`, `articles/LIF2026/25.json`). HEAD es el tag `v1.1` (commit c932af1).

## Antecedentes

Sobre la v1.0 (tag `v1.0`, commit 9c697ca) hubo dos revisiones independientes:
- `review/AUDITORIA_AFIRMACIONES.md`: auditoría de afirmaciones con Grok xhigh. 38 proposiciones: 29 se sostienen, 8 hay que matizar, 1 se cae (A01, bloqueante). Lista priorizada en su sección 6.
- `review/REVISION_CLOUD_V1.md`: revisión externa de un agente en la nube. Cuatro bloqueantes (H1 exención agropecuaria del p9 en `PagoMensualConforme`; H2 retención del 113-J en el ISR agropecuario; H3 reglas 3.13.24 y 3.13.25 no modeladas ni declaradas fuera; H4 la base «solo el excedente» está en la LIF 2026 art. 25 fr. II), varios importantes y menores, y una tabla de 50 afirmaciones (31 se sostienen, 4 se caen, 15 hay que matizar).

La v1.1 dice haber aplicado ambas. También añadió las banderas 13–15 sobre las reglas 3.13.24, 3.13.25 y 3.13.26, la LIF 2026 al corpus y nuevas decisiones de lectura en `DESIGN.md` §2.2. Para ver el cambio: `git diff v1.0 v1.1`.

## Qué hacer

### (a) Verificar las correcciones
Verifica que **cada uno de los 4 bloqueantes** de `review/REVISION_CLOUD_V1.md`, **cada punto importante y menor** de esa revisión, y **cada elemento de ambas revisiones** marcado **se cae** o **hay que matizar**, quedó efectivamente corregido en v1.1, y que la corrección es fiel al texto legal. Revisa código (`muro/resico_113E.muro`, `muro/hechos.muro`, `muro/emitidos/`), pruebas, `graph/flags.json`, `difusion/` (artículo, escrito a PRODECON, hilo de X), `DESIGN.md` y `README.md`. Si la v1.1 decidió deliberadamente no aplicar alguna corrección y lo justifica, evalúa la justificación con el texto legal.

Para cada punto: **resuelto / parcial / no resuelto**, con archivo y línea del cambio y la cita textual exacta del texto legal con su ubicación.

### (b) Verificar el material nuevo
Comprueba que el material nuevo es fiel y no introduce errores nuevos ni afirmaciones que excedan la evidencia:
- la cita de la LIF 2026 y su archivo de artículo (`articles/LIF2026/25.json`): ¿coincide con el texto oficial en `corpus/`?, ¿dice lo que se le atribuye sobre la base «solo el excedente»?, ¿sigue vigente en 2027 o muere el 31-12-2026?
- el modelado de las reglas 3.13.24 y 3.13.25 (o su declaración fuera de alcance);
- las pruebas nuevas;
- las banderas 13, 14 y 15;
- las nuevas decisiones de lectura de `DESIGN.md` §2.2.

### (c) Reauditar las afirmaciones públicas
Vuelve a extraer, desde cero, **todas** las afirmaciones sustantivas de `difusion/` (todos los borradores) y de `graph/flags.json` (cada bandera y sus notas), y da a cada una el veredicto **se sostiene / se cae / hay que matizar**. Afirmaciones sustantivas incluyen: qué dice la ley, la LIF o la regla; contradicciones entre RMF/LIF y ley; cifras; estado para 2027; y lo que el modelo prueba o verifica. Cita el texto legal exacto con su ubicación y, si se cae o hay que matizar, propone la redacción corregida. Distingue siempre ley (LISR, CFF, LIF) de regla administrativa (RMF). Si hay varias versiones de la RMF 2026 (original y modificatorias en `corpus/rmf/`), indica cuál usaste.

### (d) Comprobación del código
Corre:
- `MURO_NO_UPDATE_CHECK=1 ~/.local/share/mise/installs/github-murolang-muro/0.27.8/muro check muro/hechos.muro`
- `python3 scripts/verificar_citas.py --md`

Puedes hacer mutaciones para ver si las pruebas detectan errores, **solo en copias bajo /tmp**, nunca en el repositorio.

El bug conocido de `muro emit` (murolang/muro#435, `eqi` sobre variables ligadas a campos de constructor) es un bug de Muro, **no un hallazgo de este proyecto**; no lo reportes como tal.

## Salida

Escribe tu auditoría **únicamente** en `review/CONFIRMACION_V11.md`, en español, con esta estructura:

1. **Resumen ejecutivo** (5–10 líneas).
2. **Tabla de correcciones**: ID de la revisión de origen (H1–H4, A01, …) | punto | estado (resuelto / parcial / no resuelto) | evidencia en v1.1 (archivo:línea) | base legal (cita textual + ubicación). Conteo por estado.
3. **Material nuevo**: hallazgos sobre la LIF 2026, las reglas 3.13.24/3.13.25/3.13.26, banderas 13–15, pruebas nuevas y §2.2.
4. **Hallazgos nuevos**, clasificados en **bloqueante / importante / menor**, cada uno con archivo:línea, cita legal y redacción o cambio propuesto.
5. **Tabla de afirmaciones** reauditadas de `difusion/` y `graph/flags.json`, y **conteo de veredictos** (total y por archivo).
6. **Resultado de la comprobación del código** (comandos y salida).
7. **Veredicto final**: ¿v1.1 es publicable como formalización fiel del alcance que declara?

No modifiques ningún otro archivo. No hagas commit, no hagas push, no crees ni muevas tags.
