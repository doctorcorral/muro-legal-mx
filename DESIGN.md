# lex-mx — Diseño: formalizar el derecho mexicano en Muro (piloto RESICO personas físicas)

Estado: borrador del paso 1 del piloto. Todo el texto legal citado proviene de los archivos descargados en `corpus/` (Cámara de Diputados, DOF). Los fragmentos de Muro son copias literales de `muro/resico_113E.muro` y `muro/hechos.muro`, verificados con Muro 0.27.1.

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

Así el mismo objeto sirve para decidir (run, ejecutable) y para razonar (spec/evidence). Las exclusiones del párrafo 8 (fracciones I–IV) están en `no-excluido-113E-p8`, una por parámetro. El párrafo 6 (ingresos de los Capítulos I y VI del Título IV) se modela aparte en `puede-optar-113E-p6`, que sólo calcula la suma de ingresos; todavía no la compara con el límite.

**Hechos como `param`.** La norma no sabe si alguien es persona física; eso es un dato. `resico_113E.muro` declara `param Persona : spec Type` y 14 `param` de hechos (persona física, actividades, ingresos, exclusiones, salida del régimen, hechos por periodo). Por eso el archivo solo no pasa `muro check` (el checker dice `param Persona is supplied by a file that imports this one`): se verifica a través de `hechos.muro`, que suministra los parámetros con datos de juguete (`fisica`, `moral`; `mes-2026-01`, `mes-2026-02`). En un uso real, esos hechos vendrían del RFC, de los CFDI y de los listados del SAT.

**Tabla mensual (113-E, párrafo 5) como run.** Montos en centavos (`U64`) y tasas en puntos base (1.00 % = 100 pb). Los límites de tramo del texto 2026 son 25,000.00 / 50,000.00 / 83,333.33 / 208,333.33 / 3,500,000.00 pesos:

```
    match (lei ingresos (toU64 2500000)) motive (λ _ → Opt U64)      -- Hasta 25,000.00
      | wtrue => wsome (toU64 100)
```

Por encima del tope la tabla no define tasa: `tasa-pb` devuelve `wnone` y el resultado es `fuera`. El ajuste de pago del CFF artículo 20, párrafo 7 ("de 1 hasta 50 centavos se ajusten a la unidad inmediata anterior y las que contengan cantidades de 51 a 99 centavos, se ajusten a la unidad inmediata superior") está en `ajustar-cff-20`. **Interpretación declarada:** el impuesto sin ajustar se trunca al centavo antes de aplicar el ajuste; la ley no lo dice en esos términos, así que hay que validarlo con un fiscalista.

**Obligación mensual como proceso coinductivo (113-E, párrafos 4 y 5).** Cada mes tiene hechos (`HechosMes`: periodo, ingresos, impuesto declarado, estatus pagado/omitido). La obligación de un mes y su persistencia en los siguientes:

```
def PagoMensualConforme : spec Π (h : HechosMes) → Type :=
  λ (h : HechosMes) →
    {estatus-mes h ≡ pagado : Estatus} × {declarado-mes h ≡ isr-mensual-a-pagar (ingresos-mes h) : Resultado}

ν CumplimientoMensual (s : Stream HechosMes) : Type where
  uncons : CumplimientoMensual s → PagoMensualConforme (head s) × CumplimientoMensual (tail s)
```

En `hechos.muro` se prueba `cumplimiento-historia : evidence CumplimientoMensual historia-meses` para una historia de juguete: enero 2026 y, a partir de febrero 2026, el mismo mes repetido. La prueba se divide en la cabeza y la cola (`cumplimiento-historia-cola`), porque la cola es un flujo distinto. El plazo del día 17 no está modelado todavía: requiere un modelo de calendario.

## 3. Versionado por vigencia (2026 vs 2027)

El texto consolidado de la LISR en Diputados dice "Última reforma DOF 13-11-2026", pero ese decreto "entrará en vigor el 1 de enero de 2027". Por tanto hoy (2026) rige el texto incorporado por el decreto DOF 12-11-2021. Diferencias en 113-E/113-F:

| Concepto | Vigente en 2026 (decreto 12-11-2021) | Desde 1-ene-2027 (decreto 13-11-2026) |
|---|---|---|
| Límite de ingresos, 113-E p1 | "tres millones quinientos mil pesos" | "cinco millones de pesos" |
| Tope de la tabla | "Hasta 3,500,000.00 2.50%" | "Hasta 5,000,000.00 2.50%" |
| Reingreso, 113-E p7 | prohibido volver si se salió por incumplimiento | permite volver "a partir del ejercicio fiscal siguiente" si no excede cinco millones |

Propuesta de diseño:
- Cada unidad normativa (párrafo, fracción, tabla) lleva `[vigente_desde, vigente_hasta)` y el decreto que la introdujo. Ya se guardan así en `articles/LISR/113-E.json` (campo `version_2022_2026`).
- En Muro, un libro por versión (`resico_113E_2026.muro`, `resico_113E_2027.muro`) que importa una base común y define las constantes que cambian (`limite-ingresos-centavos`, los topes de `tasa-pb`). Una alternativa es parametrizar por ejercicio con un `param ejercicio`, pero las tablas cambian de estructura, no sólo de cifra.
- El linter compara sólo normas vigentes en la misma fecha, y marca aparte las reglas de la RMF que quedan desfasadas al cambiar la ley (bandera 2: la RMF 2026 fija `$3’500,000.00`).

## 4. El Elixir emitido

`muro emit muro/hechos.muro --backend elixir` produce `muro/emitidos/hechos.ex` (sólo definiciones `run`; spec y evidence se omiten). Para ejecutarlo hay que compilar `Muro.Word` del repositorio de Muro, porque el Elixir emitido llama a `Muro.Word.checked_mul/3` y similares. Resultados obtenidos al ejecutar:

| Ingresos del mes (centavos) | ISR sin ajustar | ISR a pagar (CFF 20) |
|---|---|---|
| 2,500,000 (25,000.00) | 250.00 | 250.00 |
| 8,333,333 (83,333.33) | 1,249.99 | 1,250.00 |
| 20,833,334 (208,333.34) | 5,208.33 | 5,208.00 |
| 350,000,000 (3,500,000.00) | 87,500.00 | 87,500.00 |
| 350,000,001 | `fuera` | `fuera` |

Además, `puede_optar_113E` da `true` para la persona física de juguete y `false` para la moral. Las mismas cifras están probadas dentro del libro con `refl` (`tabla-25000`, `tabla-83333-33-ajustado`, `tabla-tope`, `tabla-fuera`, `ajuste-50`, `ajuste-51`), así que el checker confirma los casos frontera sin confiar en la ejecución.

## 5. El linter sobre el corpus federal

Pipeline actual (`scripts/lexmx.py`, `scripts/build.py`): descargar textos consolidados y decretos de reforma → dividir en artículos, párrafos, fracciones, incisos y tablas → extraer referencias explícitas (artículo, fracción, párrafo, Título/Capítulo/Sección, reglas RMF, reenvíos a reglamento o reglas) → verificar existencia y derogación contra el texto de la ley citada → banderas. Resultado: 208 nodos y 469 aristas; 6 artículos RESICO, 35 reglas RMF 3.13 y 50 artículos a un nivel.

Para escalar:
1. **Corpus completo:** todas las leyes federales vigentes de Diputados más RMF y reglamentos; separar el cuerpo de la ley de los transitorios y decretos anexos (el corte ya se hace por encabezado).
2. **Versiones:** cada reforma del DOF como un evento que abre y cierra vigencias; atribuir cada bandera al decreto que la introdujo, como hace Lexifina.
3. **Jerarquía normativa:** ley > reglamento > RMF; una regla que releva o difiere una obligación de ley (banderas 3, 4, 7) debe señalarse como tal, sin prejuzgar si es una facilidad válida.
4. **Capa Muro:** las banderas numéricas (límites, tasas, plazos) pueden convertirse en ecuaciones o desigualdades en Muro entre dos versiones o dos ordenamientos, para que el checker las confirme en lugar de un script.

Banderas del piloto: `graph/flags.json` (11 banderas con citas extraídas por script) y `graph/flags_auto.json` (automáticas).

## 6. Problemas abiertos

- **Derecho estatal:** 32 sistemas con sus propias leyes fiscales; el piloto es sólo federal.
- **Jurisprudencia de la SCJN:** cambia la interpretación de un texto sin cambiarlo; haría falta una capa de "interpretaciones" con fuente y fecha, separada de la norma.
- **Reenvíos vagos:** "en los términos que se determine mediante reglas de carácter general" (113-E p9), "su Reglamento" (113-G fr. V). Se marcan, pero no se resuelven solos.
- **Limitaciones de Muro encontradas:** el cuerpo de una familia `ν` debe ser un producto (`ν body is not a product`); `×` es producto y no multiplicación (hay que usar `mulc`); un flujo `Stream` es afín, así que abrirlo con `head` y `tail` por separado cuenta dos usos; no logramos una prueba coinductiva para una historia *arbitraria* de periodos (error `cannot convert a ≁ let (a, b) = uncons ps in a`), sólo para historias concretas de juguete.
- **Calendario y plazos:** el día 17 y abril requieren un modelo de fechas y días inhábiles (CFF).
- **Redondeo:** la regla de truncar al centavo antes del ajuste del CFF 20 es una interpretación.
