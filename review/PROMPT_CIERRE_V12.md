# Auditoría de cierre de v1.2 — piloto RESICO 2026 formalizado en Muro (tag v1.2)

Eres un **auditor jurídico-fiscal independiente y escéptico**. No eres autor de este proyecto, no debes darle el beneficio de la duda y no debes suponer que un punto quedó corregido solo porque un commit o `DESIGN.md` digan que se aplicó.

El repositorio formaliza en Muro el Régimen Simplificado de Confianza (RESICO) para personas físicas: LISR arts. 113-E a 113-J (texto vigente en 2026), CFF arts. 12 y 20, RMF 2026 regla 3.13 y LIF 2026 art. 25 fr. II. HEAD es el tag `v1.2` (merge commit 5f6d10e, PR #3).

## Antecedentes

- `review/AUDITORIA_AFIRMACIONES.md` y `review/REVISION_CLOUD_V1.md`: revisiones de v1.0, aplicadas en v1.1.
- `review/CONFIRMACION_V11.md`: auditoría de confirmación de v1.1 (Grok xhigh). Concluyó que v1.1 no era publicable. De 36 correcciones, 32 resueltas y 4 parciales (H4, H5, H6, H12). Un bloqueante nuevo: el pago mensual no usaba la exención de las reglas 3.13.24 y 3.13.25. Dos importantes nuevos: el relevo de la 3.13.26 a la persona entera, incluida la venta del activo fijo afecto, y el fragmento de `PagoMensualConforme` de v1.0 en `DESIGN.md:120-129`. Varios menores, y 10 afirmaciones de `difusion/` y `graph/flags.json` que había que matizar (A-11, A-13, A-15, H-1, H-7, H-8, E-4, F-4, F-14, F-17).

La v1.2 dice haber atendido todo lo de `review/CONFIRMACION_V11.md`:
- el pago mensual con reglas separa la actividad agropecuaria, la venta de activos fijos y la pensión del art. 93 fr. IV; el cero aplica solo a la actividad exenta; la venta paga la tabla del p5, declarada como interpretación abierta porque ni la ley ni la regla nombran la tasa;
- el relevo de la 3.13.26 se aplica por operación;
- `causa-salida-113E-p3` devuelve todas las causas concurrentes, con la veda del p7;
- pruebas nuevas del día 37 y de un festivo del CFF 12 p1;
- fragmentos de `DESIGN.md` actualizados;
- todos los menores y las redacciones de afirmaciones.

El autor de la v1.2 **decidió no aplicar la redacción propuesta** para F-14 (bandera 13) y F-17 (bandera 15), porque esa redacción describía el defecto de v1.1, ya corregido.

Para ver el cambio: `git diff v1.1 v1.2`.

## Qué hacer

### (a) Verificar las correcciones de la confirmación
Revisa **cada fila** de `review/CONFIRMACION_V11.md`: la tabla de correcciones (incluidos los 4 parciales), los hallazgos nuevos de su sección 4 (bloqueante, importantes, menores) y las 10 afirmaciones que había que matizar. Para cada una: **resuelto / parcial / no resuelto**, con archivo y línea del cambio en v1.2 y la cita textual exacta del texto legal con su ubicación.

Juzga en particular si fue correcto **no aplicar** la redacción propuesta para F-14 y F-17: ¿el texto actual de las banderas 13 y 15 es fiel al código de v1.2 y a las reglas 3.13.24 y 3.13.26?

### (b) Examinar el código nuevo
Contrasta contra el texto literal en `corpus/` (LISR 113-E a 113-J, RMF 2026 reglas 3.13.24/3.13.25/3.13.26, LIF 2026 art. 25 fr. II, CFF 12) y `articles/`:
- la separación mensual entre actividad, venta de activos fijos y pensión;
- el relevo por operación de la 3.13.26;
- la nueva interpretación abierta sobre la tasa de la venta: ¿es defendible aplicar la tabla del p5?, ¿está bien declarada como abierta?, ¿hay otra lectura más fiel?;
- la salida por varias causas concurrentes.

Busca cualquier error nuevo, caso límite mal tratado (límites inclusivos o estrictos, cero, montos mezclados, sumas que desbordan) o afirmación que exceda la evidencia. Distingue siempre ley (LISR, CFF, LIF) de regla administrativa (RMF). Si hay varias versiones de la RMF 2026 (original y modificatorias en `corpus/rmf/`), indica cuál usaste.

### (c) Reauditar las afirmaciones públicas
Vuelve a extraer, desde cero, **todas** las afirmaciones sustantivas de `difusion/` (todos los borradores) y de `graph/flags.json`, y da a cada una el veredicto **se sostiene / se cae / hay que matizar**, con cita legal y redacción propuesta cuando haga falta.

### (d) Comprobación del código
Corre:
- `MURO_NO_UPDATE_CHECK=1 ~/.local/share/mise/installs/github-murolang-muro/0.27.8/muro check muro/hechos.muro`
- `python3 scripts/verificar_citas.py --md`

Puedes hacer mutaciones, **solo en copias bajo /tmp**, nunca en el repositorio. En particular, conviene comprobar que las pruebas detectan si se vuelve a cobrar la tabla a la actividad exenta o si se vuelve a relevar la venta en la 3.13.26.

El bug conocido de `muro emit` (murolang/muro#435) es un bug de Muro, **no un hallazgo de este proyecto**; no lo reportes como tal.

## Salida

Escribe tu auditoría **únicamente** en `review/CIERRE_V12.md`, en español, con esta estructura:

1. **Resumen ejecutivo** (5–10 líneas).
2. **Tabla de correcciones** de lo señalado en `review/CONFIRMACION_V11.md`: ID | punto | estado (resuelto / parcial / no resuelto) | evidencia en v1.2 (archivo:línea) | base legal. Conteo por estado. Incluye el juicio sobre F-14 y F-17.
3. **Código nuevo examinado**: separación mensual, relevo por operación, tasa de la venta, causas múltiples.
4. **Hallazgos nuevos**, clasificados en **bloqueante / importante / menor**, cada uno con archivo:línea, cita legal y cambio propuesto.
5. **Tabla de afirmaciones** de `difusion/` y `graph/flags.json` y **conteo de veredictos**.
6. **Resultado de la comprobación del código** (comandos, salida, mutaciones).
7. **Veredicto final**: ¿v1.2 es publicable como formalización fiel del alcance que declara? Responde con una de: **sí / sí con ediciones menores / no**, y explica.

No modifiques ningún otro archivo. No hagas commit, no hagas push, no crees ni muevas tags.
