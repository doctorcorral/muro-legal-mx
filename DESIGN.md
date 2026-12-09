# lex-mx — Diseño: formalizar el derecho mexicano en Muro (piloto RESICO personas físicas)

Estado: borrador del paso 1 del piloto, con la fase 1 de la revisión de 8-dic-2026 aplicada (ver la sección 7 y `review/REVISION_GROK_XHIGH.md`). Todo el texto legal citado proviene de los archivos descargados en `corpus/` (Cámara de Diputados, DOF). Los fragmentos de Muro son copias literales de `muro/resico_113E.muro` y `muro/hechos.muro`, verificados con Muro 0.27.1.

## 1. Idea

Inspirado en Lexifina (derecho federal de EE. UU. en Lean, usado como *linter* de contradicciones y referencias rotas), proponemos representar normas mexicanas en Muro. Muro separa tres modos, y esa separación coincide casi uno a uno con el derecho:

| Muro | Derecho | Ejemplo en el piloto |
|---|---|---|
| `spec` | la norma como significado (un tipo) | `Elegible-113E`, `PagoMensualConforme` |
| `evidence` | prueba de cumplimiento / de una propiedad | `elegible-fisica`, `cumplimiento-historia`, pruebas `refl` de la tabla |
| `run` | cálculo ejecutable (se emite a Elixir) | `tasa-pb`, `isr-mensual-a-pagar`, `puede-optar-113E` |
| `param` | hechos del mundo que la norma no decide | `es-persona-fisica`, `ingresos-del-periodo` |
| `ν` (coinducción) | obligaciones que se repiten indefinidamente | `CumplimientoMensual` |

Los teoremas de la pared (`no-spec-head-⇒`, `no-spec-head-⇐`) impiden que una spec se convierta en evidencia o una evidencia en run. Eso da una garantía útil aquí: el cálculo emitido no puede "inventar" una prueba de cumplimiento.

## 2. Cómo se codifica una norma

**Elegibilidad (LISR 113-E, párrafos 1, 2 y 8) como spec.** Se escribe un evaluador `run` booleano y se define la spec como la ecuación de que ese evaluador da `true`:

```
def puede-optar-113E : run Π (+ c : Persona) → Bool :=
  λ (+ c : Persona) →
    and (es-persona-fisica c)
      (and (realiza-unicamente-actividades-113E-p1 c)
        (and (cumple-limite-113E-p1 c)
             (no-excluido-113E-p8 c)))

def Elegible-113E : spec Π (c : Persona) → Type :=
  λ (c : Persona) →
    {puede-optar-113E c ≡ true : Bool}
```

Así el mismo objeto sirve para decidir (run, ejecutable) y para razonar (spec/evidence). Las exclusiones del párrafo 8 (fracciones I–IV) están en `no-excluido-113E-p8`, una por parámetro. El párrafo 6 (ingresos de los Capítulos I y VI del Título IV) se modela aparte en `puede-optar-113E-p6`, que sólo calcula la suma de ingresos; todavía no la compara con el límite, no exige persona física, no aplica las exclusiones del párrafo 8 y `Elegible-113E` no lo menciona. Lo que el booleano de elegibilidad no ve está listado en la sección 2.1.

**Hechos como `param`.** La norma no sabe si alguien es persona física; eso es un dato. `resico_113E.muro` declara `param Persona : spec Type` y 14 `param` de hechos (persona física, actividades, ingresos, exclusiones, salida del régimen, hechos por periodo). Por eso el archivo solo no pasa `muro check` (el checker dice `param Persona is supplied by a file that imports this one`): se verifica a través de `hechos.muro`, que suministra los parámetros con datos de juguete (`fisica`, `moral`; `mes-2026-01`, `mes-2026-02`). En un uso real, esos hechos vendrían del RFC, de los CFDI y de los listados del SAT.

**Tabla mensual (113-E, párrafo 5) como run.** Montos en centavos (`U64`) y tasas en puntos base (1.00 % = 100 pb). Los límites de tramo del texto 2026 son 25,000.00 / 50,000.00 / 83,333.33 / 208,333.33 / 3,500,000.00 pesos:

```
    match (lei ingresos (toU64 2500000)) motive (λ _ → Opt U64)      -- Hasta 25,000.00
      | wtrue => wsome (toU64 100)
```

Por encima del tope la tabla no define tasa: `tasa-pb` devuelve `wnone` y el resultado es `fuera`. El ajuste de pago del CFF artículo 20, párrafo décimo (el séptimo es el de los medios de pago; el artículo está en `articles/CFF/20.json`) ("de 1 hasta 50 centavos se ajusten a la unidad inmediata anterior y las que contengan cantidades de 51 a 99 centavos, se ajusten a la unidad inmediata superior") está en `ajustar-cff-20`. **Interpretación declarada:** el impuesto sin ajustar se trunca al centavo antes de aplicar el ajuste; la ley no lo dice en esos términos, así que hay que validarlo con un fiscalista. La interpretación puede cambiar el peso adeudado: con ingresos de 50.50 pesos y tasa de 1.00 %, el impuesto exacto es 50.5 centavos; truncado a 50 centavos, el ajuste lo baja a 0.00 pesos, mientras que si el medio centavo se redondeara hacia arriba (51 centavos) el ajuste lo subiría a 1.00 peso. El caso 83,333.33 × 1.50 % no distingue entre las dos lecturas. Ese caso aún no tiene una prueba en el libro (pendiente, fase 2).

**Obligación mensual como proceso coinductivo (113-E, párrafos 4 y 5).** Cada mes tiene hechos (`HechosMes`: periodo, ingresos, impuesto declarado, estatus pagado/omitido). La obligación de un mes y su persistencia en los siguientes:

```
def PagoMensualConforme : spec Π (h : HechosMes) → Type :=
  λ (h : HechosMes) →
    {estatus-mes h ≡ pagado : Estatus} × {declarado-mes h ≡ isr-mensual-a-pagar (ingresos-mes h) : Resultado}

ν CumplimientoMensual (s : Stream HechosMes) : Type where
  uncons : CumplimientoMensual s → PagoMensualConforme (head s) × CumplimientoMensual (tail s)
```

En `hechos.muro` se prueba `cumplimiento-historia : evidence CumplimientoMensual historia-meses` para una historia de juguete: enero 2026 y, a partir de febrero 2026, el mismo mes repetido. La prueba se divide en la cabeza y la cola (`cumplimiento-historia-cola`), porque la cola es un flujo distinto. El plazo del día 17 no está modelado todavía: requiere un modelo de calendario.

### 2.1 Lo que el booleano de elegibilidad no ve

`puede-optar-113E` y `Elegible-113E` se limitan a persona física, actividades únicamente 113-E p1, límite del p1 y las cuatro exclusiones del p8, cada una como un `param` booleano. No ven, y por eso un `true` no significa que el contribuyente pueda tributar en el RESICO:

- **113-E p2 (inicio de actividades):** recibe `ingresos-estimados-anualizados-centavos` ya calculado; no calcula la anualización (ingresos manifestados entre los días del periodo, por 365) ni exige que el periodo sea menor de doce meses.
- **113-E p6 (ingresos de los Capítulos I y VI):** `puede-optar-113E-p6` solo suma; no compara con el límite ni aplica las exclusiones, y no está en `Elegible-113E`. Quien además tiene salarios o intereses queda fuera del predicado principal si `realiza-unicamente-actividades-113E-p1` se lee al pie de la letra.
- **113-E p7 (reingreso):** ni la veda por incumplimiento ni el retorno de quien salió por rebasar el tope (en 2026, si el ejercicio anterior no excedió 3,500,000 y estuvo al corriente; desde 2027, a partir del ejercicio siguiente si no excedió cinco millones y está al corriente).
- **113-E p9 y p10 (agropecuarios):** el exento de 900,000 pesos efectivamente cobrados en 2026 (1,000,000 desde 2027), la exclusividad al 100 % y la consecuencia de rebasarlo.
- **113-E p8, matices:** la fracción I funde socios, accionistas o integrantes y partes relacionadas del art. 90 en un solo booleano (el art. 90 no está definido); no hay definición de regímenes fiscales preferentes (fr. III); y la regla 3.13.9 exceptúa de la fracción I a ciertos socios (bandera 12), de modo que el código, fiel a la ley, deja fuera a quienes la regla admite.
- **113-H (cuatro requisitos):** estar activo en el RFC (fr. I); en reanudación de actividades, no haber rebasado el límite en el ejercicio anterior (fr. II: 3,500,000 en 2026; cinco millones desde 2027); estar al corriente según el CFF 32-D (fr. III); y no estar en el listado del CFF 69-B, cuarto párrafo (fr. IV). Ninguno está en el booleano.
- **113-I p3:** no aplicar conjuntamente otros tratamientos fiscales que otorguen beneficios o estímulos.
- **Reglas 3.13.3 y 3.13.4:** la opción es por la totalidad de las actividades (y por plataformas tecnológicas no se puede usar la Sección por esos ingresos), y ciertos ingresos de los arts. 93, 95, 119, 130, 137 y 142 no cuentan para el tope de 3,500,000; el parámetro de ingresos no dice si ya vienen netos de esa regla.
- **Salida (`sale-de-resico-113E-p3`):** es un booleano instantáneo. No calcula la consecuencia (pagar conforme a la Sección I o al Capítulo III desde el mes siguiente), no define «los ingresos a que se refiere este artículo» (solo la actividad del p1, o también el conjunto del p6), y `supuesto-113I` no distingue el párrafo primero del 113-I (omisión de pagos o de la anual, que es el «supuesto relativo a las declaraciones») del párrafo segundo (suspensión en el RFC).

Tampoco `PagoMensualConforme` ni `isr-mensual-a-pagar` son todavía un juicio de cumplimiento: no restan la retención de 1.25 % del 113-J p2 antes del ajuste, no modelan el día 17 del mes siguiente ni la declaración anual de abril, y no exigen que la base sea de CFDI efectivamente cobrados, sin IVA. Con la especificación actual, un pago neto correcto de la retención no la habita y un pago hecho el día 18 sí. No debe usarse como oráculo de cumplimiento mientras no se resuelva (fase 2).

## 3. Versionado por vigencia (2026 vs 2027)

El texto consolidado de la LISR en Diputados dice "Última reforma DOF 13-11-2026", pero ese decreto "entrará en vigor el 1 de enero de 2027". Por tanto hoy (2026) rige el texto incorporado por el decreto DOF 12-11-2021. Diferencias en 113-E/113-F:

| Concepto | Vigente en 2026 (decreto 12-11-2021) | Desde 1-ene-2027 (decreto 13-11-2026) |
|---|---|---|
| Límite de ingresos, 113-E p1 | "tres millones quinientos mil pesos" | "cinco millones de pesos" |
| Tope de la tabla mensual | "Hasta 3,500,000.00 2.50%" | "Hasta 5,000,000.00 2.50%" |
| Tope de la tabla anual, 113-F | "Hasta 3,500,000.00 2.50%" | "Hasta 5,000,000.00 2.50%" |
| Exento agropecuario, 113-E p9 | "novecientos mil pesos efectivamente cobrados" | "un millón de pesos efectivamente cobrados" |
| Reingreso, 113-E p7 | quien dejó de tributar por incumplimiento nunca vuelve; quien excedió los 3,500,000 puede volver si el ejercicio anterior no excedió ese monto y estuvo al corriente | puede volver "a partir del ejercicio fiscal siguiente" si no excede cinco millones y está al corriente (sin la veda por incumplimiento) |
| Salida por exceso, 113-E p3 | no dice que los pagos mensuales sean definitivos | añade "y los pagos efectuados en los meses transcurridos se considerarán pagos definitivos" (la oración va pegada a la cláusula del exceso de ingresos) |
| 113-H fr. II (reanudación) | 3,500,000 | cinco millones |

La RMF 2026 rige del 1-ene-2026 al 31-dic-2026 (transitorio Primero), así que una colisión entre ella y el texto de 2027 solo puede darse si la RMF 2027 repite sus reglas (banderas 2 y 6).

Propuesta de diseño:
- Cada unidad normativa (párrafo, fracción, tabla) lleva `[vigente_desde, vigente_hasta)` y el decreto que la introdujo. Ya se guardan así en `articles/LISR/113-E.json` (campo `version_2022_2026`). Como la raíz de esos JSON es el consolidado, que ya incluye el texto de 2027, el campo `status` de los artículos con reformas del decreto de 2026 es `consolidado_con_reformas_vigentes_desde_2027-01-01` (y no `vigente`), cada unidad reformada lleva `vigente_desde: 2027-01-01` y `status_nota` explica dónde está el texto en vigor en 2026.
- En Muro, un libro por versión (`resico_113E_2026.muro`, `resico_113E_2027.muro`) que importa una base común y define las constantes que cambian (`limite-ingresos-centavos`, los topes de `tasa-pb`). Una alternativa es parametrizar por ejercicio con un `param ejercicio`, pero las tablas cambian de estructura, no sólo de cifra.
- El linter compara sólo normas vigentes en la misma fecha, y marca aparte las reglas de la RMF que quedan desfasadas al cambiar la ley (bandera 2: la regla 3.13.4 de la RMF 2026 fija `$3’500,000.00` y las reglas 3.13.10 y 3.13.11 fijan `$900,000.00`).

## 4. El Elixir emitido

`muro emit muro/hechos.muro --backend elixir` produce `muro/emitidos/hechos.ex` (sólo definiciones `run`; spec y evidence se omiten). Para ejecutarlo hay que compilar `Muro.Word` del repositorio de Muro, porque el Elixir emitido llama a `Muro.Word.checked_mul/3` y similares. Resultados obtenidos al ejecutar el Elixir emitido (no todos tienen una prueba `refl` en el libro; ver abajo):

| Ingresos del mes (centavos) | ISR sin ajustar | ISR a pagar (CFF 20) |
|---|---|---|
| 2,500,000 (25,000.00) | 250.00 | 250.00 |
| 8,333,333 (83,333.33) | 1,249.99 | 1,250.00 |
| 20,833,334 (208,333.34) | 5,208.33 | 5,208.00 |
| 350,000,000 (3,500,000.00) | 87,500.00 | 87,500.00 |
| 350,000,001 | `fuera` | `fuera` |

Además, `puede_optar_113E` da `true` para la persona física de juguete y `false` para la moral: son resultados de ejecutar el Elixir, no hay una `evidence` de que la persona moral quede fuera.

Qué prueba el checker, con `refl`, y qué no:

- **Sí hay `refl` (la tabla se reduce a un literal):** 25,000.00 → 250.00 (`tabla-25000`); 25,000.01 sin ajustar → 275.00 (`tabla-25000-01`); 50,000.00 → 550.00 (`tabla-50000`); 83,333.33 sin ajustar 1,249.99 y a pagar 1,250.00 (`tabla-83333-33`, `tabla-83333-33-ajustado`); 208,333.33 → 4,167.00 (`tabla-208333-33-ajustado`); 3,500,000.00 → 87,500.00 (`tabla-tope`); 3,500,000.01 → `fuera` (`tabla-fuera`); y el ajustador aislado, 123.50 → 123.00 y 123.51 → 124.00 (`ajuste-50`, `ajuste-51`, que no son impuestos que caigan en .50 o .51).
- **No hay `refl`:** la fila de 208,333.34 de la tabla de arriba (la aritmética es correcta: 520,833.35 centavos truncados a 520,833; 33 centavos bajan a 5,208.00, pero solo viene de la ejecución en Elixir, que aquí no se repitió); el resultado `false` para la persona moral; el tope exacto de elegibilidad; la salida; el párrafo 6; y un impuesto cuya fracción de centavo caiga entre 50 y 51. `elegible-fisica` solo prueba la elegibilidad de la persona física de juguete.
- `cumplimiento-historia` muestra que el checker acepta una coinducción sobre una historia de juguete (enero 2026 y, desde febrero, el mismo mes repetido); como `declarado-del-periodo` se define como `isr-mensual-a-pagar (ingresos-del-periodo p)`, la prueba es verdadera por construcción. No muestra que un contribuyente real haya cumplido el 113-E.
- `muro check muro/resico_113E.muro` solo sale con código 1 (cada `param` lo suministra un archivo que lo importa); el modelo, junto con sus hechos de ejemplo, pasa con `muro check muro/hechos.muro`.

## 5. El linter sobre el corpus federal

Pipeline actual (`scripts/lexmx.py`, `scripts/build.py`): descargar textos consolidados y decretos de reforma → dividir en artículos, párrafos, fracciones, incisos y tablas → extraer referencias explícitas (artículo, fracción, párrafo, Título/Capítulo/Sección, reglas RMF, reenvíos a reglamento o reglas) → verificar existencia y derogación contra el texto de la ley citada → banderas. Resultado: 208 nodos y 469 aristas; 6 artículos RESICO, 35 reglas RMF 3.13 y 50 artículos a un nivel.

Para escalar:
1. **Corpus completo:** todas las leyes federales vigentes de Diputados más RMF y reglamentos; separar el cuerpo de la ley de los transitorios y decretos anexos (el corte ya se hace por encabezado).
2. **Versiones:** cada reforma del DOF como un evento que abre y cierra vigencias; atribuir cada bandera al decreto que la introdujo, como hace Lexifina.
3. **Jerarquía normativa:** ley > reglamento > RMF; una regla que releva, difiere o exceptúa una obligación o prohibición de ley (banderas 3, 4, 7 y 12) debe señalarse como tal, sin prejuzgar si es una facilidad válida.
4. **Capa Muro:** las banderas numéricas (límites, tasas, plazos) pueden convertirse en ecuaciones o desigualdades en Muro entre dos versiones o dos ordenamientos, para que el checker las confirme en lugar de un script.

Banderas del piloto: `graph/flags.json` (12 entradas: 11 activas y la 10 retirada como falso positivo; citas extraídas por script) y `graph/flags_auto.json` (automáticas). Las banderas de `flags.json` las arma `scripts/flags_manual.py` con fragmentos buscados a propósito, no son la salida de un detector que solo liste contradicciones: varias son observaciones de vigencia o de estructura (1, 2, 8, 9), una es una referencia discutible (11) y la 10 se retiró.

## 6. Problemas abiertos

- **Derecho estatal:** 32 sistemas con sus propias leyes fiscales; el piloto es sólo federal.
- **Jurisprudencia de la SCJN:** cambia la interpretación de un texto sin cambiarlo; haría falta una capa de "interpretaciones" con fuente y fecha, separada de la norma.
- **Reenvíos vagos:** "en los términos que se determine mediante reglas de carácter general" (113-E p9), "su Reglamento" (113-G fr. V). Se marcan, pero no se resuelven solos.
- **Limitaciones de Muro encontradas:** el cuerpo de una familia `ν` debe ser un producto (`ν body is not a product`); `×` es producto y no multiplicación (hay que usar `mulc`); un flujo `Stream` es afín, así que abrirlo con `head` y `tail` por separado cuenta dos usos; no logramos una prueba coinductiva para una historia *arbitraria* de periodos (error `cannot convert a ≁ let (a, b) = uncons ps in a`), sólo para historias concretas de juguete.
- **Calendario y plazos:** el día 17 y abril requieren un modelo de fechas y días inhábiles (CFF).
- **Redondeo:** la regla de truncar al centavo antes del ajuste del CFF 20 (párrafo décimo) es una interpretación que puede cambiar el peso adeudado (ver la sección 2).
- **Referencias externas:** las cifras que el artículo de difusión atribuye a Lexifina (secciones, referencias, reglas, fecha de su anuncio) no están en este repositorio y no se verificaron aquí; son un antecedente externo.

## 7. Revisión de 8-dic-2026 y estado de su aplicación

La revisión escéptica está en `review/REVISION_GROK_XHIGH.md` (con el prompt en `review/PROMPT.md`). Fase 1, aplicada: retirada de la bandera 10 (el DOF del 13-11-2026 publica completos los párrafos reformados; también verificado contra el DOF); la colisión de la regla 3.13.5 fr. II con el 113-E p3 se presenta como prospectiva (desde el 1-ene-2027, y solo si la RMF 2027 repite la regla); cita del CFF corregida al párrafo décimo del art. 20 y artículo añadido a `articles/CFF/20.json`; bandera 12 nueva (regla 3.13.9 frente al 113-E p8 fr. I); matices en las banderas 1 a 9 y 11; `status` de los JSON con reformas de 2027; calendario de e.firma y buzón corregido en el escrito a PRODECON; y lo que dice este documento sobre las pruebas.

Fase 2, pendiente (código Muro y pruebas): restar la retención del 113-J y modelar el día 17 y la declaración anual en `PagoMensualConforme` (crítico 2); terminar o renombrar `puede-optar-113E-p6` (crítico 3); caso de prueba con fracción de centavo entre 50 y 51 (6); acotar `supuesto-113I` al párrafo primero y separar la consecuencia «a partir del mes siguiente» (8); pruebas que puedan fallar (14); renombrar `percibe-ingresos-art-94-fr-III-VI` (15); y `addi` con desborde en `ajustar-por-resto` (22).
