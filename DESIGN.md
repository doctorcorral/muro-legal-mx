# lex-mx — Diseño: formalizar el derecho mexicano en Muro (piloto RESICO personas físicas)

Estado: borrador del paso 1 del piloto, con las fases 1 y 2 de la revisión de 8-dic-2026 aplicadas (ver la sección 7 y `review/REVISION_GROK_XHIGH.md`). Todo el texto legal citado proviene de los archivos descargados en `corpus/` (Cámara de Diputados, DOF). Los fragmentos de Muro son copias literales de `muro/resico_113E.muro` y `muro/hechos.muro`, verificados con Muro 0.27.1.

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

**Elegibilidad (LISR 113-E, párrafos 1, 2, 6 y 8) como spec.** Se escribe un evaluador `run` booleano y se define la spec como la ecuación de que ese evaluador da `true`. Hay dos rutas, la del párrafo 1 y la del párrafo 6, y `puede-optar-113E` es su disyunción:

```
def puede-optar-113E-p1 : run Π (+ c : Persona) → Bool :=
  λ (+ c : Persona) →
    and (es-persona-fisica c)
      (and (realiza-unicamente-actividades-113E-p1 c)
        (and (cumple-limite-113E-p1 c)
             (no-excluido-113E-p8 c)))

def puede-optar-113E-p6 : run Π (+ c : Persona) → Bool :=
  λ (+ c : Persona) →
    and (es-persona-fisica c)
      (and (realiza-unicamente-actividades-113E-aparte-de-cap-I-VI c)
        (and (cumple-limite-113E-p6 c)
             (no-excluido-113E-p8 c)))

def puede-optar-113E : run Π (+ c : Persona) → Bool :=
  λ (+ c : Persona) → or (puede-optar-113E-p1 c) (puede-optar-113E-p6 c)

def Elegible-113E : spec Π (c : Persona) → Type :=
  λ (c : Persona) →
    {puede-optar-113E c ≡ true : Bool}
```

Así el mismo objeto sirve para decidir (run, ejecutable) y para razonar (spec/evidence). Las exclusiones del párrafo 8 (fracciones I–IV) están en `no-excluido-113E-p8`, una por parámetro, y las dos rutas pasan por ellas.

**Decisión sobre «únicamente».** En la ruta del párrafo 1 se conserva en su lectura literal: `realiza-unicamente-actividades-113E-p1` es verdadero solo si los ingresos son únicamente de esas actividades, de modo que quien tiene salarios o intereses no pasa por el párrafo 1. El párrafo 6 los rescata expresamente («también podrán aplicar lo dispuesto en esta Sección cuando además obtengan ingresos de los Capítulos I y VI»), así que su ruta usa otro hecho, `realiza-unicamente-actividades-113E-aparte-de-cap-I-VI`: la actividad es única *aparte* de esos ingresos. Son dos `param` distintos porque son hechos distintos. La ruta del párrafo 6 compara la suma de ingresos propios más los de los Capítulos I y VI del ejercicio anterior con el límite del párrafo 1 (inclusive, «no excedan»), exige persona física y pasa por las exclusiones del párrafo 8; si la suma desborda `U64` no cabe; y no aplica a quien inicia actividades (no tiene ejercicio anterior). Es una lectura nuestra del párrafo 6, no una consecuencia del texto.

**Hechos como `param`.** La norma no sabe si alguien es persona física; eso es un dato. `resico_113E.muro` declara `param Persona : spec Type`, `param Periodo : spec Type` y 15 `param` de hechos (persona física, las dos lecturas de «únicamente», ingresos, exclusiones, salida del régimen, hechos por periodo). Por eso el archivo solo no pasa `muro check` (el checker dice `param Persona is supplied by a file that imports this one`): se verifica a través de `hechos.muro`, que suministra los parámetros con datos de juguete (diez personas, de `fisica` y `moral` a casos frontera: `fisica-tope`, `fisica-sobre-tope`, `fisica-socia`, `fisica-salario-tope`, `fisica-salario-sobre`, `fisica-salario-socia`, `fisica-incumple-113G`, `fisica-113I-p1`; y dos periodos, `mes-2026-01`, `mes-2026-02`). En un uso real, esos hechos vendrían del RFC, de los CFDI y de los listados del SAT.

**Tabla mensual (113-E, párrafo 5) como run.** Montos en centavos (`U64`) y tasas en puntos base (1.00 % = 100 pb). Los límites de tramo del texto 2026 son 25,000.00 / 50,000.00 / 83,333.33 / 208,333.33 / 3,500,000.00 pesos:

```
    match (lei ingresos (toU64 2500000)) motive (λ _ → Opt U64)      -- Hasta 25,000.00
      | wtrue => wsome (toU64 100)
```

Por encima del tope la tabla no define tasa: `tasa-pb` devuelve `wnone` y el resultado es `fuera`. El ajuste de pago del CFF artículo 20, párrafo décimo (el séptimo es el de los medios de pago; el artículo está en `articles/CFF/20.json`) ("de 1 hasta 50 centavos se ajusten a la unidad inmediata anterior y las que contengan cantidades de 51 a 99 centavos, se ajusten a la unidad inmediata superior") está en `ajustar-cff-20`. **Interpretación declarada:** el impuesto sin ajustar se trunca al centavo antes de aplicar el ajuste; la ley no lo dice en esos términos, así que hay que validarlo con un fiscalista. La interpretación puede cambiar el peso adeudado: con ingresos de 50.50 pesos y tasa de 1.00 %, el impuesto exacto es 50.5 centavos; truncado a 50 centavos, el ajuste lo baja a 0.00 pesos, mientras que si el medio centavo se redondeara hacia arriba (51 centavos) el ajuste lo subiría a 1.00 peso. El caso 83,333.33 × 1.50 % no distingue entre las dos lecturas. El caso de 50.50 pesos sí está probado en el libro (`redondeo-sin-ajustar`, `redondeo-a-pagar-0` y `redondeo-lectura-alternativa`): documenta la interpretación actual, no la vuelve texto legal.

**Retención del 113-J en el pago mensual.** El 113-J p2 manda considerar la retención de 1.25 % en el pago mensual. `isr-mensual-neto-sin-ajustar` resta lo efectivamente retenido (un hecho del mes, `retenido`) del impuesto de la tabla, y el ajuste del CFF 20 se aplica **al neto** (el artículo ajusta «para efectuar su pago»), en `isr-mensual-a-pagar-neto`. Si lo retenido supera el impuesto no hay pago (`valor 0`) y la diferencia sale aparte en `saldo-a-favor-mensual` (la regla 3.13.34 de la RMF permite pedir su devolución). `retencion-113J` calcula el monto esperado (125 pb, truncado al centavo, misma interpretación) pero no interviene en el pago: lo que cuenta es lo retenido. El orden importa: ajustar el bruto y restar da otro resultado que restar y ajustar (`ajuste-sobre-neto`).

**Obligación mensual como proceso coinductivo (113-E, párrafos 4 y 5; 113-G fr. VI; 113-J p2).** Cada mes tiene hechos (`HechosMes`: periodo, ingresos, retención, impuesto declarado, estatus pagado/omitido y días entre el cierre del periodo y el pago). La obligación de un mes y su persistencia en los siguientes:

```
def PagoMensualConforme : spec Π (h : HechosMes) → Type :=
  λ (h : HechosMes) →
    {estatus-mes h ≡ pagado : Estatus}
    × ({declarado-mes h ≡ isr-mensual-a-pagar-neto (ingresos-mes h) (retenido-mes h) : Resultado}
       × {cumple-plazo-dia-17 (dias-mes h) ≡ true : Bool})

ν CumplimientoMensual (s : Stream HechosMes) : Type where
  uncons : CumplimientoMensual s → PagoMensualConforme (head s) × CumplimientoMensual (tail s)
```

El plazo se mide en días naturales desde el último día del periodo: pagar el día 17 del mes siguiente es `dias = 17` (cabe), el día 18 es `dias = 18` (no cabe) y pagar dentro del propio mes cabe. **No modelado, a propósito:** la declaración anual de abril (113-E p4, 113-F, 113-G fr. VII; la regla 3.13.7 releva de ella solo por ingresos del RESICO, bandera 4) y el acreditamiento de pagos y retenciones en ella (113-F p2): no se inventó una especificación; el corrimiento al día hábil siguiente si el 17 es inhábil (CFF art. 12) y la regla 2.8.3.1 / 3.13.6 de la RMF; y que la base sea de CFDI efectivamente cobrados, sin IVA (`ingresos` se toma como hecho ya cumplido).

En `hechos.muro` se prueba `cumplimiento-historia : evidence CumplimientoMensual historia-meses` para una historia de juguete: enero 2026 (pagado el día 17) y, a partir de febrero 2026 (pagado el día 10), el mismo mes repetido, sin retención. La prueba se divide en la cabeza y la cola (`cumplimiento-historia-cola`), porque la cola es un flujo distinto.

### 2.1 Lo que el booleano de elegibilidad no ve

`puede-optar-113E` y `Elegible-113E` se limitan a las dos rutas descritas arriba (p1 y p6), con persona física, los hechos de «únicamente», el límite y las cuatro exclusiones del p8, cada una como un `param` booleano. No ven, y por eso un `true` no significa que el contribuyente pueda tributar en el RESICO:

- **113-E p2 (inicio de actividades):** recibe `ingresos-estimados-anualizados-centavos` ya calculado; no calcula la anualización (ingresos manifestados entre los días del periodo, por 365) ni exige que el periodo sea menor de doce meses.
- **113-E p6 (ingresos de los Capítulos I y VI):** ya decide (suma frente al límite, persona física y exclusiones del p8), pero con la lectura de «únicamente» descrita arriba y sin cubrir a quien inicia actividades. «Los ingresos obtenidos en el ejercicio inmediato anterior» se toman como los dos montos del ejercicio anterior; no se distingue la base (CFDI cobrados) de los Capítulos I y VI.
- **113-E p7 (reingreso):** ni la veda por incumplimiento ni el retorno de quien salió por rebasar el tope (en 2026, si el ejercicio anterior no excedió 3,500,000 y estuvo al corriente; desde 2027, a partir del ejercicio siguiente si no excedió cinco millones y está al corriente).
- **113-E p9 y p10 (agropecuarios):** el exento de 900,000 pesos efectivamente cobrados en 2026 (1,000,000 desde 2027), la exclusividad al 100 % y la consecuencia de rebasarlo.
- **113-E p8, matices:** la fracción I funde socios, accionistas o integrantes y partes relacionadas del art. 90 en un solo booleano (el art. 90 no está definido); no hay definición de regímenes fiscales preferentes (fr. III); y la regla 3.13.9 exceptúa de la fracción I a ciertos socios (bandera 12), de modo que el código, fiel a la ley, deja fuera a quienes la regla admite.
- **113-H (cuatro requisitos):** estar activo en el RFC (fr. I); en reanudación de actividades, no haber rebasado el límite en el ejercicio anterior (fr. II: 3,500,000 en 2026; cinco millones desde 2027); estar al corriente según el CFF 32-D (fr. III); y no estar en el listado del CFF 69-B, cuarto párrafo (fr. IV). Ninguno está en el booleano.
- **113-I p3:** no aplicar conjuntamente otros tratamientos fiscales que otorguen beneficios o estímulos.
- **Reglas 3.13.3 y 3.13.4:** la opción es por la totalidad de las actividades (y por plataformas tecnológicas no se puede usar la Sección por esos ingresos), y ciertos ingresos de los arts. 93, 95, 119, 130, 137 y 142 no cuentan para el tope de 3,500,000; el parámetro de ingresos no dice si ya vienen netos de esa regla.
- **Salida (`sale-de-resico-113E-p3`):** el booleano ya viene de una causa (`CausaSalida`: exceso de ingresos, incumplimiento del 113-G o 113-I p1) y la consecuencia «a partir del mes siguiente» se separa en `MomentoSalida`: solo el exceso de ingresos lleva la frase en el p3; para los otros dos el p3 no fija el mes (la regla 3.13.5 de la RMF lo generaliza). No se calcula el mes, ni la Sección I o el Capítulo III que se aplican después. «Los ingresos a que se refiere este artículo» sigue siendo el parámetro `ingresos-resico-ejercicio-centavos`: el piloto no decide si entra también el conjunto del p6. `supuesto-113I-p1` se limita al párrafo primero del 113-I (omitir tres o más pagos mensuales o no presentar la anual); la suspensión en el RFC del p2 no dispara la salida.

`PagoMensualConforme` ya resta la retención del 113-J p2 antes del ajuste y exige el plazo del día 17, pero sigue sin ser un juicio de cumplimiento completo: no modela la declaración anual de abril ni su acreditamiento, ni el corrimiento por día inhábil, ni valida que la retención sea la correcta (`retenido` es un hecho del comprobante de retención) ni que la base sea de CFDI cobrados, sin IVA. No debe usarse como oráculo de cumplimiento mientras no se resuelvan.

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

## 4. El Elixir emitido y qué está probado

`muro emit muro/hechos.muro --backend elixir` produce `muro/emitidos/hechos.ex` (sólo definiciones `run`; spec y evidence se omiten). Para ejecutarlo hay que compilar `Muro.Word` del repositorio de Muro (`lib/muro/word.ex`), porque el Elixir emitido llama a `Muro.Word.checked_mul/3` y similares: `elixir -r word.ex -r hechos.ex script.exs`. Al regenerarlo en la fase 2 se ejecutaron los casos de la tabla de abajo, y coinciden con las pruebas `refl`. Resultados del Elixir emitido (centavos):

| Ingresos del mes (centavos) | ISR sin ajustar | ISR a pagar (CFF 20) | ¿Tiene `refl`? |
|---|---|---|---|
| 2,500,000 (25,000.00) | 25,000 (250.00) | 25,000 | sí (`tabla-25000`) |
| 8,333,333 (83,333.33) | 124,999 (1,249.99) | 125,000 (1,250.00) | sí (`tabla-83333-33`, `-ajustado`) |
| 20,833,334 (208,333.34) | 520,833 (5,208.33) | 520,800 (5,208.00) | sí (`tabla-208333-34`, `-ajustado`) |
| 350,000,000 (3,500,000.00) | 8,750,000 | 8,750,000 | sí (`tabla-tope`) |
| 350,000,001 | `fuera` | `fuera` | sí (`tabla-fuera`) |

### Qué prueba el checker

Cada prueba es una ecuación cerrada que se reduce a un literal: si el código cambiara de lectura, `muro check` rechazaría la prueba. Se comprobó por mutación que las negativas son reales: afirmar `Elegible-113E fisica-sobre-tope`, `fisica-socia`, `moral` o `fisica-salario-sobre`, `PagoMensualConforme mes-neto-18` o `PagoMensualConforme mes-bruto-17` con `refl` es rechazado (`cannot convert false ≁ true`, `U64#200000 ≁ U64#75000`).

| Tema | Pruebas (`hechos.muro`) | Qué fija | Tipo |
|---|---|---|---|
| Tabla mensual | `tabla-25000`, `tabla-25000-01`, `tabla-50000`, `tabla-83333-33`, `tabla-83333-33-ajustado`, `tabla-208333-33-ajustado`, `tabla-208333-34`, `tabla-208333-34-ajustado`, `tabla-tope`, `tabla-fuera` | tasa por tramo, «hasta» inclusivo, salto en los límites, tope y `fuera` un centavo después | positivas y `fuera` |
| Ajuste CFF 20 | `ajuste-50`, `ajuste-51`, `ajuste-resto-0` | 1 a 50 centavos bajan, 51 a 99 suben, 0 no cambia | positivas |
| Overflow | `ajuste-desborde` | 2^64−1 pesos con 51 centavos da `desborde` (con `addi` daba `valor 0`) | positiva (corrige el bug) |
| Redondeo, interpretación | `redondeo-sin-ajustar`, `redondeo-a-pagar-0`, `redondeo-lectura-alternativa` | 50.50 pesos al 1 %: 50 centavos truncados, a pagar 0.00; la lectura alternativa daría 1.00 | positivas; es la interpretación actual, no ley |
| Elegibilidad, límite exacto | `elegible-en-tope`, `elegible-tope-mas-1` | 3,500,000.00 sí; 3,500,000.01 no | positiva y negativa |
| Elegibilidad, persona y exclusión | `moral-no-elegible`, `socia-no-elegible`, `elegible-fisica` | moral fuera; socia (p8 fr. I) fuera; persona física de juguete dentro | negativas y positiva |
| Elegibilidad, p6 | `salario-tope-no-por-p1`, `salario-tope-por-p6`, `elegible-salario-tope`, `salario-sobre-no-elegible`, `salario-socia-no-elegible` | 2,000,000.00 + 1,500,000.00 exacto sí (solo por el p6); un centavo más no; el p8 no se salta | positivas y negativas |
| Salida (p3) | `no-sale-en-tope`, `sale-sobre-tope`, `causa-exceso`, `momento-exceso`, `causa-113G`, `momento-113G`, `causa-113I`, `sin-causa` | «excedan» estricto; la causa; el mes siguiente solo para el exceso | positivas y negativas |
| Retención 113-J | `retencion-esperada`, `neto-con-retencion`, `neto-sin-retencion`, `retencion-sobre-tabla-pago`, `retencion-sobre-tabla-saldo`, `ajuste-sobre-neto`, `ajuste-sobre-bruto-difiere` | 1.25 % de 100,000.00 es 1,250.00; neto 750.00; saldo a favor 62.50; el ajuste va sobre el neto (251.00, no 250.52) | positivas y una negativa |
| Plazo del día 17 | `dia-17-cabe`, `dia-18-no-cabe`, `dia-0-cabe`, `mes-18-fuera-de-plazo`, `conforme-neto-17` | el 17 conforma; el 18 no | positivas y negativas |
| Retención en la especificación | `conforme-neto-17`, `bruto-era-la-tabla-sola`, `bruto-no-es-el-neto` | declarar el bruto, que la especificación anterior daba por conforme, ya no lo es | positiva y negativa |
| Coinducción, juguete | `cumplimiento-historia`, `cumplimiento-historia-cola`, `cumplimiento-periodos`, `cumplimiento-periodos-cola`, `conforme`, `en-plazo`, `estatus-pagado`, `declarado-igual-tabla`, y `historia` (en `resico_113E.muro`) | el checker acepta una coinducción sobre una historia concreta | positivas |

Lo que **no** prueban, y no hay que leer de más:

- La coinducción del juguete es verdadera por construcción: `declarado-del-periodo` se define como `isr-mensual-a-pagar-neto` de los hechos del periodo, así que `declarado-igual-tabla` no puede fallar. No muestra que un contribuyente real haya cumplido el 113-E, ni hay prueba para una historia arbitraria (limitación de Muro, sección 6). `estatus-pagado` cuantifica sobre todo `Periodo` y devuelve `pagado` en todo caso.
- Los casos de `PagoMensualConforme` negativos se prueban sobre una componente (el plazo o el monto), no se prueba una negación del tipo completo (Muro no tiene aquí `¬`): se muestra que la componente es `false`, y que afirmar el tipo con `refl` es rechazado.
- No hay prueba de la salida por la ruta del p6, ni del reingreso (p7), ni de los agropecuarios (p9, p10), ni de 113-H, ni de la declaración anual, ni del corrimiento por día inhábil.
- Con `fisica-salario-tope` el límite del p6 se prueba en el valor exacto, pero con `ingresos-resico-ejercicio-centavos` en 0: la salida y la elegibilidad no se cruzan.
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
- **Calendario y plazos:** el plazo del día 17 se modela como días desde el cierre del periodo (`dias ≤ 17`), sin calendario: el corrimiento por día inhábil (CFF art. 12), abril (declaración anual) y el calendario de la consecuencia de salida requieren un modelo de fechas.
- **Emisión (Muro 0.27.1):** `muro emit` con `--backend elixir` falla con `word kind` (`Muro.Emit.operand_kind`) si se usa `eqi` directamente sobre dos variables ligadas por un `match` a campos de un constructor (un `eqi x y` con `x` y `y` de `valor x` / `valor y`); `muro check` no lo detecta. Se evita llamando a una función auxiliar (`igual-u64`) que recibe los dos valores como parámetros. También: los brazos de un `match` deben seguir el orden de declaración de los constructores (`true` antes que `false`).
- **Redondeo:** la regla de truncar al centavo antes del ajuste del CFF 20 (párrafo décimo) es una interpretación que puede cambiar el peso adeudado (ver la sección 2).
- **Referencias externas:** las cifras que el artículo de difusión atribuye a Lexifina (secciones, referencias, reglas, fecha de su anuncio) no están en este repositorio y no se verificaron aquí; son un antecedente externo.

## 7. Revisión de 8-dic-2026 y estado de su aplicación

La revisión escéptica está en `review/REVISION_GROK_XHIGH.md` (con el prompt en `review/PROMPT.md`). Fase 1, aplicada: retirada de la bandera 10 (el DOF del 13-11-2026 publica completos los párrafos reformados; también verificado contra el DOF); la colisión de la regla 3.13.5 fr. II con el 113-E p3 se presenta como prospectiva (desde el 1-ene-2027, y solo si la RMF 2027 repite la regla); cita del CFF corregida al párrafo décimo del art. 20 y artículo añadido a `articles/CFF/20.json`; bandera 12 nueva (regla 3.13.9 frente al 113-E p8 fr. I); matices en las banderas 1 a 9 y 11; `status` de los JSON con reformas de 2027; calendario de e.firma y buzón corregido en el escrito a PRODECON; y lo que dice este documento sobre las pruebas.

Fase 2, aplicada: `puede-optar-113E-p6` ahora decide (Bool) y es una ruta alternativa dentro de `Elegible-113E`, con «únicamente» decidido (sección 2); retención del 113-J p2 restada antes del ajuste de pago; plazo del día 17 en `PagoMensualConforme` (declaración anual marcada como no modelada); caso de redondeo de 50.50 pesos como interpretación documentada; `supuesto-113I-p1` acotado al 113-I p1 y consecuencia separada (`CausaSalida`, `MomentoSalida`); pruebas `refl` positivas y negativas (tabla de la sección 4); `percibe-ingresos-art-94-fr-III-IV-V-VI` renombrado; ajuste de pago sin desborde (`addc`), con una prueba que falla con el código anterior (`ajuste-desborde`).

Pendiente: declaración anual (113-F) y acreditamiento; corrimiento por día inhábil; reingreso (p7), agropecuarios (p9, p10), 113-H, 113-I p3 y reglas 3.13.3, 3.13.4 y 3.13.9 en la elegibilidad; que `retenido` se compare con el 113-J (aquí es un hecho); validar con un fiscalista el truncado al centavo y la lectura del p6; un libro por vigencia (2026 / 2027).
