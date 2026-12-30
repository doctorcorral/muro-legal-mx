# muro-legal-mx

Formalización del derecho mexicano en [Muro](https://muro-lang.dev), inspirada en la formalización de la ley federal de EE.UU. en Lean de Lexifina.

**Piloto:** Régimen Simplificado de Confianza (RESICO) para personas físicas — LISR arts. 113-E a 113-J, artículos relacionados de la LISR y el CFF, la LIF 2026/2027 (art. 25, fracción II) y las reglas 3.13 de la RMF 2026 y de la RMF 2027.

**Versión: v1.3** (modelo temporal). Un libro por versión del texto: el que rige en 2026 (`muro/resico_113E.muro`) y el que rige desde el 1-ene-2027 (`muro/resico_113E_2027.muro`), más `muro/vigencias.muro`, que fecha cada norma y da el veredicto de cada hallazgo por periodo. Verificado con **Muro 0.28.7**: `muro check` de `muro/hechos.muro`, `muro/hechos_2027.muro` y `muro/vigencias.muro`, y `muro emit … --backend elixir` de los tres. `python3 scripts/verificar_citas.py --md` comprueba que cada fragmento entre comillas aparece en el corpus de la versión del libro.

## Vigencias (v1.3)

El linter solo compara normas que rigen al mismo tiempo. Cada norma y cada versión llevan su inicio y su fin, citados de sus transitorios (`DESIGN.md` §9). El veredicto es por periodo y tiene tres valores: consistente, inconsistente o indeterminado, cuando falta una norma del periodo. Si la regla vigente difiere solo de la versión siguiente de la ley, con la que no coexiste, se anota aparte como **riesgo de arrastre**.

- **2026:** las tensiones de las reglas 3.13.29 (cancelación del CFDI global) y 3.13.7 (declaración anual) y del Décimo Quinto transitorio de la RMF 2026 (e.firma y buzón del 113-G fr. II) son contradicciones entre normas vigentes. Los topes de las reglas 3.13.4, 3.13.10 y 3.13.11 ($3’500,000.00 y $900,000.00) y la fracción II de la regla 3.13.5 coinciden con la ley de 2026.
- **2027 (RMF 2027, DOF 29-12-2026, nota 5809324):** Transitorio Primero: «entrará en vigor el 1o. de enero de 2027 y estará vigente hasta el 31 de diciembre de 2027». Los topes de 3.13.4 / 3.13.10 / 3.13.11 se actualizan a $5’000,000.00 y $1’000,000.00 (**consistente**). La 3.13.5 se reescribe y desaparece la fr. II (**consistente**). Siguen **inconsistentes** la 3.13.29, la 3.13.7 y el diferimiento de e.firma/buzón (ahora Décimo Octavo). Se añaden como **inconsistentes** la 3.13.35 (pagos trimestrales frente a 113-E p4/p5 y 113-G fr. VI; pie CFF 6o./17-A sin cambiar esa periodicidad), la 3.13.37 frente a la LISR (permanencia / 113-E p3, 113-G fr. VI y 113-I cuando hay tres o más omisiones) y la misma 3.13.37 frente al CFF 66-A fr. VI inciso a) (ventana año en curso / seis meses). El pie de la 3.13.37 cita el CFF 20; ese artículo no regula el pago a plazos (sí lo hacen el 66 y el 66-A). La errata «3,13.18.» persiste en el Vigésimo (clase errata). El riesgo de arrastre histórico de la RMF 2026 contra la ley 2027 (topes y 3.13.5 fr. II) se conserva como nota. Correspondencias 3.13: `corpus/rmf/MAPEO_3_13_2026_2027.md`.
- La Quinta Resolución de Modificaciones a la RMF 2026 se publicó en el DOF el 17-12-2026 (nota 5807946) y reforma solo la regla 3.13.1 del capítulo 3.13; no cubre todo el ejercicio 2026.

## Alcance

El libro de 2026 no cambia desde v1.2.1. El libro de 2027 modela la ley (tope de cinco millones, pagos definitivos del p3, reingreso del p7, agro de un millón, tablas) y el bloque LIF 2027 + RMF 2027 (3.13.3 p1, 3.13.9, 3.13.11, 3.13.24–26, tabla trimestral 3.13.35, permanencia 3.13.37 y su ventana frente al CFF 66-A). Fuera de alcance PF: 3.13.36 (PM) y 3.13.38–39 (IVA 7 %, LIF 25 fr. XVIII). Detalle en `DESIGN.md` §9.

Libro de 2026 (v1.2.1):

Modelado, con cita verbatim y pruebas `refl` positivas y negativas: elegibilidad del 113-E (p1, p2, p6, p7 reingreso y p8 exclusiones) con los requisitos del 113-H; salida del p3 con las tres causas a la vez (113-G, 113-I p1 y exceso), de modo que el incumplimiento no se esconde detrás del exceso y el p7 veta el retorno si hay incumplimiento; prohibición del 113-I p3 y exención agropecuaria (p9, p10) como predicados aparte; pago mensual de la ley sola (`PagoMensualConforme-Ley`, cero solo por el p9) y pago de ley más RMF 2026 (`PagoMensualConforme`), que acepta el cero de la actividad exenta por el p9, la 3.13.24 o la 3.13.25 y deja la venta del activo fijo afecto en la base; tabla del p5, retención del 113-J y ajuste del CFF 20; plazo del día 17 con la prórroga del CFF art. 12, incluido un festivo del párrafo primero y una ventana sin día hábil; y, en un bloque separado de la elegibilidad de la ley, la LIF 2026 art. 25 fracción II y las reglas 3.13.3 p1, 3.13.9, 3.13.11, 3.13.24, 3.13.25 y 3.13.26. La 3.13.11 añade el mes y el CFDI, y el pago agropecuario resta el 113-J. La 3.13.26 releva la retención por operación, no la venta.

Fuera de alcance: la declaración anual del 113-F y su acreditamiento (en 2027 solo la tabla anual); la base de CFDI cobrados sin IVA; el cálculo de la anualización del p2; el mes y el régimen tras la salida; el conteo de tres omisiones del 113-I p1, que llega decidido; las reglas 3.13.4, 3.13.3 p2, 3.13.9 p3 y 3.13.10; el excedente del art. 93 fracción IV sobre quince veces el salario mínimo diario, que se declara y no se tasa aquí; los p4, p6 y p7 del CFF 12; y las definiciones externas (art. 90, regímenes preferentes, CFF 32-D, 69-B), que entran como hechos. Razones en `DESIGN.md`, sección 0.

**Interpretaciones** (para validar con un fiscalista): el truncado al centavo antes del ajuste del CFF 20 sigue abierto; la lectura del p6 es preferible, no una consecuencia del sintagma aislado, y la hace coherente la regla 3.13.4, que este libro no modela; el tramo con que la regla 3.13.11 grava el excedente agropecuario es preferible y está fijado por una prueba, no por el texto; la tabla del p5 sobre la sola venta del activo fijo es la lectura que se le da a «el impuesto correspondiente», porque ni la ley ni la regla nombran otra tasa. Otras decisiones de lectura, en `DESIGN.md` §2.2.

## Cambios desde v1.2

`review/CIERRE_V12.md` pidió cinco ediciones menores. El encabezado y los comentarios ya no dicen que la tasa de la venta no se calcula: es la tabla del p5, interpretación abierta. `PagoMensualConforme` queda dicho como pago de ley más RMF, y `PagoMensualConforme-Ley` como el de la ley sola. Hay prueba del momento cuando el exceso y el 113-G concurren, y prueba de un mes exento con 80,000.00 de actividad y 20,000.00 de venta (200.00, no 1,200.00). `agro-mes` y `pension-mes` siguen fuera del cálculo: se declara junto al constructor. El detalle está en `DESIGN.md`, sección 8.

- `corpus/` — textos fuente descargados (Cámara de Diputados, DOF, SAT) con `SHA256SUMS`; incluye la LIF 2026, la LIF 2027, la RMF 2027 (`rmf/RMF2027_DOF_29122026.doc`, SIDOF nota 5809324), la Quinta RM a la RMF 2026 (DOF 17-12-2026) y la Ley Orgánica de la PRODECON (`LOPDC.pdf`).
- `articles/` — artículos y reglas extraídos verbatim en JSON (incluye `RMF2026/`, `RMF2027/`, `LIF2026/25.json`, `CFF/12.json` y `CFF/20.json`).
- `graph/` — grafo de referencias (`graph.json`: 210 nodos y 469 aristas) y banderas (`flags.json`: 15 entradas, 14 activas y la 10 retirada; no es un inventario cerrado).
- `muro/` — `resico_113E.muro` y `hechos.muro` (2026). `resico_113E_2027.muro` y `hechos_2027.muro` (ley 2027 + bloque RMF 2027) y `vigencias.muro` (veredictos 2026/2027). `muro/emitidos/` tiene el Elixir emitido y `comprobar*.exs`.
- `scripts/` — parser y build (`cd scripts && python3 build.py`); `verificar_citas.py`; `gen_personas.py`, `gen_personas_2027.py` y `gen_calendario.py`; `agregar_cff12.py` y `agregar_cff20.py`; `flags_manual.py`.
- `DESIGN.md` — enfoque de codificación.
- `difusion/` — borradores (artículo, hilo de X, escrito para PRODECON).
- `review/` — revisión escéptica previa (`REVISION_GROK_XHIGH.md`), las dos revisiones de v1.0 (`REVISION_CLOUD_V1.md`, `AUDITORIA_AFIRMACIONES.md`), la confirmación de v1.1 (`CONFIRMACION_V11.md`) y el cierre de v1.2 (`CIERRE_V12.md`), con sus prompts.

Las banderas son observaciones formales armadas con un script de búsqueda dirigida; no todas son contradicciones, no son la lista cerrada de tensiones del capítulo, y todas requieren revisión de un especialista fiscal.
