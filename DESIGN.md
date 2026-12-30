# lex-mx — Diseño: formalizar el derecho mexicano en Muro (piloto RESICO personas físicas)

Estado: **v1.3** (modelo temporal; RMF 2027 incorporada). El libro de 2026 no cambia desde v1.2.1 (`review/CIERRE_V12.md`). Todo el texto legal citado proviene de `corpus/` (Cámara de Diputados, DOF, SAT). Los fragmentos de Muro son copias literales de `muro/*.muro`.

**Versión de Muro fijada: 0.28.7** (`muro --version` → `Muro v0.28.7`). Con ella `muro check muro/hechos.muro` responde “All terms check. Design rule: evidence never becomes a run.” Desde 0.28.0 el `unfold` de una familia declarada recibe el par instanciado, `unfold tt (h, t)`, y no la forma `unfold tt (λ (_ : Unit) → (h, t))`, que 0.28.7 rechaza; los cinco usos de esa forma en `hechos.muro` y `resico_113E.muro` se reescribieron, y por eso estos libros ya no pasan con 0.27.8, con la que se verificaron hasta entonces. Con 0.28.7, `muro emit muro/hechos.muro --backend elixir` genera `muro/emitidos/hechos.ex`. Hasta `1861f7f` se verificó con 0.27.1; el Elixir emitido por 0.27.8 de ese commit era idéntico byte a byte.

**Citas verificadas.** `python3 scripts/verificar_citas.py` toma cada cita entre comillas dobles de los comentarios de `muro/*.muro` y comprueba que el fragmento aparece verbatim (espacios normalizados) en `corpus/`: la LISR en el decreto DOF 12-11-2021 (texto de 2026; el consolidado y el decreto de 2026 se excluyen a propósito, para que una cita del texto de 2027 no pase), el CFF consolidado, la LIF 2026 y la RMF 2026. Una cita con puntos suspensivos se parte y cada fragmento se busca por separado: el script no impide que esos puntos se coman el sintagma que hay que interpretar. Con `--md` revisa también las citas entre «» de este documento (fragmentos de 25 caracteres o más) contra esos textos y, además, el decreto de 2026 y el consolidado de la LISR. El número de la última corrida está en la sección 9 (152 en los libros, 51 en este documento).

## 0. Alcance de v1.2.1

Esta sección describe el libro de 2026 (`resico_113E.muro`), sin cambios desde v1.2.1. Lo que añade v1.3 (libro 2027, vigencias y veredicto por periodo) está en la sección 9.

**Qué cubre** (texto vigente en 2026; cada regla con cita verbatim en el código y pruebas `refl` positivas y negativas, sección 4):

| Norma | Qué se modela | Dónde |
|---|---|---|
| LISR 113-E p1, p2, p6 | elegibilidad por la ruta del p1 (o estimación anualizada del p2 si inicia actividades) o por la del p6 (más Capítulos I y VI) | `ruta-113E-p1`, `ruta-113E-p6`, `puede-optar-113E` |
| LISR 113-E p8 fr. I a IV | exclusiones; la fr. I separada en socio/accionista/integrante y parte relacionada (art. 90) | `no-excluido-113E-p8` |
| LISR 113-H fr. I a IV | requisitos de quien opta: activo en RFC, reanudación ≤ 3,500,000 en CFDI, al corriente (CFF 32-D), fuera del listado del CFF 69-B p4 | `cumple-113H` (dentro de `puede-optar-113E`) |
| LISR 113-E p7 (2026) | reingreso: veda por incumplimiento; retorno tras exceso si el ejercicio anterior no excede 3,500,000 y estuvo al corriente | `cumple-reingreso-113E-p7` (dentro de `puede-optar-113E`) |
| LISR 113-E p3, 113-G, 113-I p1 | causas de salida y su momento | `causa-salida-113E-p3`, `momento-de-salida-113E-p3` |
| LISR 113-I p3 | prohibición de aplicar conjuntamente otros beneficios o estímulos (aparte) | `cumple-113I-p3`, `SinTratamientosConjuntos-113I-p3` |
| LISR 113-E p9, p10 | exención agropecuaria de 900,000 y exclusividad al 100 % (aparte). Si el p9 exenta, el pago del mes es cero y no se exige la tabla | `exento-113E-p9`, `impuesto-mensual-debido` |
| LISR 113-E p4, p5; 113-J p2; CFF 20 p10 | pago mensual: tabla, retención, ajuste al peso | `isr-mensual-a-pagar-neto` |
| LISR 113-E p4; CFF 12 p1, p2, p3, p5 | plazo del día 17 con prórroga a día hábil (y viernes ante banco) sobre un calendario inyectado. El día devuelto tiene que cerrar el plazo | `ultimo-dia-del-plazo-113E-p4`, `cumple-plazo-113E-p4`, `PagoMensualConforme` |
| LIF 2026 art. 25 fr. II | quien excede 900,000 paga conforme a la Sección IV únicamente por el excedente. Ley del ejercicio 2026 | principio de `base-mensual-agropecuaria-3-13-11` |
| RMF 2026: 3.13.3 p1, 3.13.9, 3.13.11, 3.13.24, 3.13.25, 3.13.26 | bloque aparte. La 3.13.11 añade el mes y el CFDI, y el pago resta el 113-J. La 3.13.24 y la 3.13.25 ajustan el 100 % y el cero de la actividad. La 3.13.26 releva la retención por operación de esa actividad, no la venta | `Elegible-113E-RMF-2026`, `isr-mensual-agropecuario-3-13-11`, `impuesto-mensual-rmf-2026`, `se-dedica-exclusivamente-3-13-24`, `puede-aplicar-p9-p10-3-13-25`, `releva-retencion-actividad-3-13-26` |

**Fuera de alcance, explícitamente:**

- **Declaración anual (113-F) y su acreditamiento** (113-F p2: pagos mensuales y retenciones), con la obligación de presentarla (113-E p4, 113-G fr. VII) y la regla 3.13.7, que releva de ella solo por los ingresos del RESICO (bandera 4). Quien además obtenga ingresos de los Capítulos I y VI del Título IV sigue obligado a determinar por separado el impuesto anual de esos capítulos (regla 3.13.8). Salarios e intereses son ejemplos, no la lista. No se inventó una especificación parcial.
- **El texto de 2027** (decreto DOF 13-11-2026, en vigor el 1-ene-2027: tope de cinco millones, exento agropecuario de un millón, p7 sin veda, pagos definitivos en el p3). Tendrá su propio libro (sección 3).
- **Base de los ingresos:** que sean ingresos amparados por CFDI efectivamente cobrados, sin IVA (113-E p5, 113-F). `ingresos` es un hecho dado, no se calcula desde comprobantes.
- **Anualización del p2:** se recibe ya calculada; no se divide entre días ni se exige el periodo menor de doce meses.
- **Mes y régimen tras la salida:** no se calcula el mes en que se deja de tributar para el 113-G y el 113-I, ni la Sección I o el Capítulo III que siguen. El modelo lee que «a partir del mes siguiente a la fecha en que tales ingresos excedan» fija el mes cuando hay exceso, aunque concurran otras causas. Si solo hay 113-G o 113-I, el párrafo tercero no trae otra fecha (`mes-no-fijado-por-el-p3`); el mismo periodo oracional admite leer el mes para las tres causas. La regla 3.13.5 sí pone el mes siguiente para cualquiera de los supuestos (sección 2.2).
- **Conteo del 113-I p1:** «tres o más» pagos mensuales en un año de calendario, o la falta de la anual, llegan decididos en `supuesto-113I-p1`. No se cuentan sobre `CumplimientoMensual`. La anual sigue fuera de alcance, y un conteo parcial sobre los meses de juguete no sería un año de calendario.
- **Regla 3.13.24, segundo párrafo:** el p9 no cubre la enajenación de activos fijos afectos (`enajenacion-activos-cubierta-por-p9-3-13-24` es falso). El «impuesto correspondiente» no tiene tasa nombrada. El pago con reglas aplica la tabla del p5 solo a esa venta y lo deja como interpretación abierta (sección 2.2).
- **Composición de las reglas 3.13.24 y 3.13.25:** cada una resta solo lo suyo. Si hay a la vez venta de activo afecto y pensión del art. 93, fracción IV, ninguna de las dos escribe la fórmula conjunta, y el modelo no la inventa.
- **Leyenda del CFDI de la regla 3.13.26:** el texto del campo Descripcion, sin acento como lo escribe el DOF, llega resuelto en `cfdi-senala-exencion-113E-p9`. No se lee el comprobante. El relevo es por operación de la actividad exenta, no por la venta del activo fijo.
- **113-I p2** (suspensión en el RFC): es una facultad de la autoridad, no una causa de salida.
- **Regla 3.13.4** (ingresos que no cuentan para los 3,500,000): habría que partir los ingresos por artículo (93 fr. XIX inc. a y XXIII, 95, 119 último párrafo, 130 fr. III, 137, 142 fr. IX y XVIII); los `param` de ingresos ya son «ingresos propios de la actividad» y no dicen si traen esos montos. Se declara, no se modela.
- **Regla 3.13.3 p2** (plataformas tecnológicas, 113-A): excluye *ingresos*, no a la persona; el modelo no reparte ingresos por fuente.
- **Regla 3.13.9 p3** (no hay vinculación entre cónyuges o parientes salvo relación comercial): es un criterio para determinar el hecho «parte relacionada», que llega como `param`.
- **Regla 3.13.10** (agropecuarios exentos pueden no presentar declaraciones si emiten CFDI): es una facilidad sobre declaraciones, que el modelo no representa (solo el pago).
- **CFF 12 p4, p6 y p7:** plazos por mes o año, habilitación de días inhábiles («no alterará el cálculo de plazos») y suspensión por fuerza mayor; y la regla 2.8.3.1 / 3.13.6 (zonas rurales).
- **Que `retenido` coincida con el 113-J:** lo retenido es un hecho del comprobante; `retencion-113J` solo calcula el monto esperado.
- **Definiciones externas:** art. 90 (partes relacionadas), regímenes fiscales preferentes (fr. III del p8), qué es «estar al corriente» (CFF 32-D) y el listado del 69-B: todos entran como `param`.

**Interpretaciones abiertas** (decisiones nuestras que debe validar un fiscalista; el código las fija y las pruebas las documentan, no las vuelven ley). No están en el mismo grado:

1. **Truncado al centavo**, abierto. Antes del ajuste del CFF 20 p10 (sección 2; `redondeo-sin-ajustar` y `redondeo-a-pagar-0`). Puede cambiar el peso adeudado. La alternativa de 50.5 centavos no cabe en `U64` y no está calculada. `ajuste-51-aislado` solo repite que 51 centavos suben a un peso, que es lo mismo que `ajuste-51`.
2. **Lectura del p6**, preferible y ya articulada. «únicamente» del p1 se conserva literal y la ruta del p6 usa otro hecho (actividad única aparte de los Capítulos I y VI). No se sigue de «actividades mencionadas» leído solo: es la lectura que hace coherente el p6 con la regla 3.13.4, que este libro no modela. El p6 no cubre a quien inicia actividades (sección 2). La ruta del p1 no ata el booleano a las cifras de los Capítulos I y VI (sección 2.2).
3. **Tramo de la tabla en la regla 3.13.11**, preferible y fijado por prueba, no por el texto. El tramo se elige por la base excedente. `b-cruza-tramo` (890,000.00 previos y un mes de 35,000.00) da 250.00 y no 275.00. `b-cruza-isr` y `b-ya-excedido-isr` caen en el mismo tramo si la tasa se toma del mes o de la base, y no distinguen esta lectura.
4. **Impuesto de la enajenación de activos fijos afectos**, interpretación abierta y fijada en el código. La regla 3.13.24 dice que se paga «el impuesto correspondiente» y no nombra tasa. El modelo aplica la tabla mensual del 113-E p5 solo a ese monto, porque la persona sigue en la Sección IV y la regla solo levanta la exención del p9. No se inventa otra tarifa. `activo-venta-tabla-si` fija 2,000.00 sobre 100,000.00 de venta; el cero sobre esa venta no conforma.

Otras decisiones de lectura, más acotadas, se listan en la sección 2.2.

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

**Elegibilidad (LISR 113-E, párrafos 1, 2, 6, 7 y 8, y 113-H) como spec.** Se escribe un evaluador `run` booleano y se define la spec como la ecuación de que ese evaluador da `true`. Hay dos rutas, la del párrafo 1 y la del párrafo 6; cada una recibe el veredicto de exclusión del p8 como argumento (así la misma ruta sirve para la ley y para la regla 3.13.9). `puede-optar-113E` es la disyunción de las rutas, más el 113-H y el p7:

```
def ruta-113E-p1 : run Π (+ c : Persona) → Π (+ sin-exclusion : Bool) → Bool :=
  λ (+ c : Persona) → λ (+ sin-exclusion : Bool) →
    and (es-persona-fisica c)
      (and (realiza-unicamente-actividades-113E-p1 c)
        (and (cumple-limite-113E-p1 c) sin-exclusion))

def puede-optar-113E-p1 : run Π (+ c : Persona) → Bool :=
  λ (+ c : Persona) → ruta-113E-p1 c (no-excluido-113E-p8 c)
```

```
def puede-optar-113E : run Π (+ c : Persona) → Bool :=
  λ (+ c : Persona) →
    and (or (puede-optar-113E-p1 c) (puede-optar-113E-p6 c))
      (and (cumple-113H c) (cumple-reingreso-113E-p7 c))

-- La especificación: qué significa "puede optar" según el 113-E. Es un tipo;
-- una prueba de él es evidencia de que el contribuyente es elegible.
def Elegible-113E : spec Π (c : Persona) → Type :=
  λ (c : Persona) →
    {puede-optar-113E c ≡ true : Bool}
```

Así el mismo objeto sirve para decidir (run, ejecutable) y para razonar (spec/evidence). Las exclusiones del párrafo 8 (fracciones I–IV) están en `no-excluido-113E-p8`, una por parámetro, y las dos rutas pasan por ellas. La fracción I tiene dos supuestos («Sean socios, accionistas o integrantes de personas morales o cuando sean partes relacionadas en los términos del artículo 90») y van en dos `param` (`es-socio-accionista-o-integrante-de-persona-moral`, `es-parte-relacionada-art-90`), porque la regla 3.13.9 exceptúa solo el primero.

**113-H dentro de la elegibilidad.** El artículo empieza «Los contribuyentes que opten por pagar el impuesto sobre la renta en términos de esta Sección, deberán cumplir con lo siguiente»: son requisitos de quien opta, así que `cumple-113H` entra en `puede-optar-113E` para las dos rutas. Fr. I `activo-en-rfc`; fr. II solo «En el caso de reanudación de actividades»: `ingresos-cfdi-ejercicio-anterior-centavos` contra 3,500,000 (inclusive, «no hayan excedido»); fr. III `al-corriente-32D`; fr. IV `en-listado-69B-p4`. No se modelan como causa de salida: el 113-E p3 enumera el exceso, las obligaciones del 113-G y el 113-I, no el 113-H.

**113-E p7 (reingreso, texto 2026) dentro de la elegibilidad.** «Cuando los contribuyentes dejen de tributar conforme a esta Sección, por el incumplimiento de sus obligaciones fiscales, en ningún caso podrán volver a tributar en los términos de la misma. Tratándose de aquellos contribuyentes que hayan excedido el monto de tres millones quinientos mil pesos [...], podrán volver a tributar conforme a esta Sección, siempre que los ingresos obtenidos en el ejercicio inmediato anterior a aquél de que se trate, no excedan de tres millones quinientos mil pesos y hayan estado al corriente en el cumplimiento de sus obligaciones fiscales.» Es una condición para volver a optar, así que es elegibilidad (`cumple-reingreso-113E-p7`). El antecedente llega en dos `param` (`salio-antes-por-incumplimiento`, `salio-antes-por-exceso`); si hay ambos, gana la veda («en ningún caso»). Quien nunca salió no tiene restricción. «Los ingresos obtenidos» del p7 son un `param` propio (`ingresos-obtenidos-ejercicio-anterior-p7-centavos`), distinto de los «ingresos propios de la actividad» del p1, porque el texto dice cosas distintas. El retorno también tiene que pasar la ruta del p1 o del p6 y el 113-H: el p7 dice cuándo *puede* volver, no exime del resto.

**113-I p3, aparte.** «Los contribuyentes que tributen en esta Sección no podrán aplicar conjuntamente otros tratamientos fiscales que otorguen beneficios o estímulos.» Se dirige a quien ya tributa; no es requisito para optar ni causa de salida (el 113-E p3 cita el 113-I solo en lo «relativo a las declaraciones»). Va como `cumple-113I-p3` y la spec `SinTratamientosConjuntos-113I-p3`; la prueba `i3-estimulo-elegible` fija que no cambia la elegibilidad y `i3-estimulo-no-sale` que no saca del régimen. La ley no dice la consecuencia de violarla; el modelo tampoco.

**Agropecuarios (113-E p9 y p10), aparte.** Es el tratamiento de quien ya está en la Sección, no elegibilidad. p10: «se considera que los contribuyentes se dedican exclusivamente [...] cuando el total de sus ingresos representan el 100% por estas actividades»: `se-dedica-exclusivamente-113E-p10` compara ingresos agropecuarios con el total del ejercicio (igualdad, con `eqi`). p9: exento si es exclusivo y los ingresos «no excedan de novecientos mil pesos efectivamente cobrados» (`exento-113E-p9`, inclusive); si es exclusivo y los excede, «se deberá pagar el impuesto conforme al Título IV, Capítulo II, Sección IV de esta Ley, en los términos que se determine mediante reglas» (`paga-excedente-113E-p9`). La base «únicamente por el monto que exceda» la fija la LIF 2026, art. 25, fracción II; la regla 3.13.11 añade el mes y el CFDI (sección 2.3). La exención no cambia la elegibilidad (`a-exenta-elegible`).

**Decisión sobre «únicamente».** En la ruta del párrafo 1 se conserva en su lectura literal: `realiza-unicamente-actividades-113E-p1` es verdadero solo si los ingresos son únicamente de esas actividades, de modo que quien tiene ingresos de los Capítulos I y VI no pasa por el párrafo 1. Salarios e intereses son ejemplos de esos capítulos, no su lista. El párrafo 6 los rescata expresamente («también podrán aplicar lo dispuesto en esta Sección cuando además obtengan ingresos de los señalados en los Capítulos I y VI»), así que su ruta usa otro hecho, `realiza-unicamente-actividades-113E-aparte-de-cap-I-VI`: la actividad es única *aparte* de esos ingresos. Son dos `param` distintos porque son hechos distintos. La ruta del párrafo 6 compara la suma de ingresos propios más los de los Capítulos I y VI del ejercicio anterior con el límite del párrafo 1 (inclusive, «no excedan»), exige persona física y pasa por las exclusiones del párrafo 8; si la suma desborda `U64` no cabe; y no aplica a quien inicia actividades (no tiene ejercicio anterior). No se sigue de «actividades mencionadas» leído solo. Es la lectura que hace coherente el p6 con la regla 3.13.4, que este libro no modela. La ruta del p1 no compara las cifras de los Capítulos I y VI: si el booleano llega en verdadero y aun así hay esos ingresos, el tope del p1 se aplica sin sumarlos (sección 2.2).

**Hechos como `param`.** La norma no sabe si alguien es persona física; eso es un dato. `resico_113E.muro` declara `param Persona : spec Type`, `param Periodo : spec Type` y 36 `param` más (38 en total): hechos de la persona (persona física, las dos lecturas de «únicamente», ingresos, exclusiones, salida, antecedente del p7, 113-H, 113-I p3, agropecuarios, hechos que solo usan las reglas de la RMF, incluida la enajenación de activos fijos, la pensión del art. 93 fracción IV y la leyenda del CFDI), el calendario del CFF 12 (`es-dia-inhabil-cff-12`, `es-viernes`) y `hechos-del-periodo`. Por eso el archivo solo no pasa `muro check` (el checker dice `param Persona is supplied by a file that imports this one`): se verifica a través de `hechos.muro`, que suministra los parámetros con datos de juguete: 41 personas, cada una de las cuales aísla un requisito (las demás quedan como `fisica`), cinco periodos de 2026 (`mes-2026-01`, `-02`, `-03`, `-04`, `-09`) y tres sintéticos que no son fechas de ese año (`mes-prorroga-viernes`, `mes-festivo-p1`, `mes-sin-dia-habil`). Muro no tiene comodín en `match`, así que el bloque de personas lo genera `scripts/gen_personas.py` (valor por defecto más excepciones) y el calendario `scripts/gen_calendario.py`. En un uso real, esos hechos vendrían del RFC, de los CFDI, de los listados del SAT y de su calendario.

**Tabla mensual (113-E, párrafo 5) como run.** Montos en centavos (`U64`) y tasas en puntos base (1.00 % = 100 pb). Los límites de tramo del texto 2026 son 25,000.00 / 50,000.00 / 83,333.33 / 208,333.33 / 3,500,000.00 pesos:

```
    match (lei ingresos (toU64 2500000)) motive (λ _ → Opt U64)      -- Hasta 25,000.00
      | wtrue => wsome (toU64 100)
```

Por encima del tope la tabla no define tasa: `tasa-pb` devuelve `wnone` y el resultado es `fuera`. El ajuste de pago del CFF artículo 20, párrafo décimo (el séptimo es el de los medios de pago; el artículo está en `articles/CFF/20.json`) ("de 1 hasta 50 centavos se ajusten a la unidad inmediata anterior y las que contengan cantidades de 51 a 99 centavos, se ajusten a la unidad inmediata superior") está en `ajustar-cff-20`. **Interpretación declarada:** el impuesto sin ajustar se trunca al centavo antes de aplicar el ajuste; la ley no lo dice en esos términos, así que hay que validarlo con un fiscalista. La interpretación puede cambiar el peso adeudado: con ingresos de 50.50 pesos y tasa de 1.00 %, el impuesto exacto es 50.5 centavos; truncado a 50 centavos, el ajuste lo baja a 0.00 pesos, mientras que si el medio centavo se redondeara hacia arriba (51 centavos) el ajuste lo subiría a 1.00 peso. El caso 83,333.33 × 1.50 % no distingue entre las dos lecturas. El caso de 50.50 pesos sí está probado del lado de la interpretación actual (`redondeo-sin-ajustar`, `redondeo-a-pagar-0`): 50 centavos truncados y a pagar 0.00. `ajuste-51` y `ajuste-51-aislado` muestran que 51 centavos suben a un peso. La alternativa de 50.5 centavos no cabe en `U64` y no está calculada. Documenta la interpretación, no la vuelve texto legal.

**Retención del 113-J en el pago mensual.** El 113-J p2 manda considerar la retención de 1.25 % en el pago mensual. `isr-mensual-neto-sin-ajustar` resta lo efectivamente retenido (un hecho del mes, `retenido`) del impuesto de la tabla, y el ajuste del CFF 20 se aplica **al neto** (el artículo ajusta «para efectuar su pago»), en `isr-mensual-a-pagar-neto`. Si lo retenido supera el impuesto no hay pago (`valor 0`) y la diferencia sale aparte en `saldo-a-favor-mensual` (la regla 3.13.34 de la RMF permite pedir su devolución). `retencion-113J` calcula el monto esperado (125 pb, truncado al centavo, misma interpretación) pero no interviene en el pago: lo que cuenta es lo retenido. El orden importa: ajustar el bruto y restar da otro resultado que restar y ajustar (`ajuste-sobre-neto`).

**Obligación mensual como proceso coinductivo (113-E, párrafos 4 y 5; 113-G fr. VI; 113-J p2; CFF 12).** Cada mes tiene hechos (`HechosMes`: periodo, ingresos, retención, impuesto declarado, estatus pagado/omitido, días entre el cierre del periodo y el pago, y si se pagó ante una institución de crédito). La obligación de un mes y su persistencia en los siguientes:

```
def PagoMensualConforme : spec Π (c : Persona) → Π (h : HechosMes) → Type :=
  λ (c : Persona) → λ (h : HechosMes) →
    {estatus-mes h ≡ pagado : Estatus}
    × ({declarado-mes h ≡ impuesto-mensual-rmf-2026 c (ingresos-mes h) (venta-mes h) (retenido-mes h) : Resultado}
       × {cumple-plazo-113E-p4 h ≡ true : Bool})

-- Coinducción: una historia de meses es un flujo (el siguiente mes siempre llega).
ν Historia (s : Stream HechosMes) : Type where
  uncons : Historia s → HechosMes × Historia (tail s)

-- La obligación persiste: se cumple en el mes actual y sigue en los meses siguientes.
-- `c` es el contribuyente de toda la historia: el p9 se lee en él, no en el mes suelto.
ν CumplimientoMensual (c : Persona) (s : Stream HechosMes) : Type where
  uncons : CumplimientoMensual c s → PagoMensualConforme c (head s) × CumplimientoMensual c (tail s)
```

**Plazo con día inhábil (CFF art. 12).** El plazo se mide en días naturales `d` desde el último día del periodo: pagar el día 17 del mes siguiente es `d = 17`, y pagar dentro del propio mes cabe. El día 17 es una «fecha determinada» (CFF 12 p3: «se computarán todos los días»), y el p5 la prorroga: «si el último día del plazo o en la fecha determinada, las oficinas ante las que se vaya a hacer el trámite permanecen cerradas durante el horario normal de labores o se trate de un día inhábil, se prorrogará el plazo hasta el siguiente día hábil. [...] También se prorrogará el plazo hasta el siguiente día hábil, cuando sea viernes el último día del plazo en que se deba realizar el pago de contribuciones, ante las instituciones de crédito autorizadas.» `ultimo-dia-del-plazo-113E-p4 p banco` es el primer `d ≥ 17` que es hábil y que, si el pago es ante banco, no es viernes (`cierra-plazo`); `cumple-plazo-113E-p4 h` compara los días del pago con ese último día. El calendario no lo inventa el modelo: `es-dia-inhabil-cff-12 p d` y `es-viernes p d` son `param`. En `hechos.muro` los genera `scripts/gen_calendario.py` con el calendario real de 2026: sábados, domingos y las fechas del p1 («no se contarán los sábados, los domingos ni el 1o. de enero; el primer lunes de febrero [...]; el tercer lunes de marzo [...]; el 1o. y 5 de mayo; el 16 de septiembre; el tercer lunes de noviembre [...] y el 25 de diciembre»). No marca vacaciones del SAT porque el p2 las declara hábiles «cuando se trate de plazos para la presentación de declaraciones y pago de contribuciones», ni cierres de oficinas, que no se conocen de antemano. La búsqueda llega hasta `d = 37` (21 días; con el p1 lo más largo seguido son 3 días inhábiles). `cumple-plazo-dia-17` queda como la comparación sin calendario.

En `hechos.muro` se prueba `cumplimiento-historia : evidence CumplimientoMensual fisica historia-meses` para una historia de juguete de `fisica` (no exenta por el p9): enero 2026 (pagado el día 17) y, a partir de febrero 2026 (pagado el día 10), el mismo mes repetido, sin retención. `en-plazo` cuantifica sobre todos los periodos: los cinco de 2026, el viernes repetido, el festivo del párrafo primero y el de la ventana cerrada (ese último no está en plazo). Los tres de 2026 cuyo plazo se prorroga siguen siendo marzo (lunes 20 de abril, ante banco), abril (lunes 18 de mayo) y septiembre (lunes 19 de octubre). La prueba se divide en la cabeza y la cola (`cumplimiento-historia-cola`), porque la cola es un flujo distinto.

### 2.1 Lo que el booleano de elegibilidad no ve

`puede-optar-113E` (ley) y `puede-optar-113E-rmf-2026` (ley más reglas) deciden con los hechos que reciben como `param`. Un `true` significa “con estos hechos, el texto modelado lo permite”, no que el contribuyente pueda tributar en el RESICO:

- **Los hechos son entradas.** Que sea persona física, que sus ingresos sean «únicamente» de esas actividades, que esté al corriente (CFF 32-D), que sea parte relacionada (art. 90), que tenga ingresos sujetos a regímenes preferentes o que aparezca en el listado del 69-B se reciben, no se deciden.
- **113-E p2:** la estimación anualizada llega ya calculada (ver sección 0).
- **113-E p6:** con la lectura de «únicamente» de la sección 2 (interpretación abierta 2), sin cubrir a quien inicia actividades; no se distingue la base (CFDI cobrados) de los Capítulos I y VI.
- **113-E p7:** el antecedente (por qué salió) es un hecho; el modelo no lo deriva de la historia de meses.
- **Reglas que no se modelan:** 3.13.4 y 3.13.3 p2 (sección 0).
- **Salida (`sale-de-resico-113E-p3`):** el booleano es verdadero si hay cualquiera de las tres causas. `causa-salida-113E-p3` devuelve las tres a la vez (`causas` exceso, 113-G y 113-I). El exceso no apaga a las otras (`causa-exceso-y-113G`). Si el registro incluye incumplimiento, `reingreso-vedado-por-estas-causas` es verdadero: el p7 no deja volver, aunque también haya exceso. La consecuencia «a partir del mes siguiente» se separa en `MomentoSalida`: si hay exceso, esa frase se aplica aunque concurran otras causas; si solo hay 113-G o 113-I, el p3 no trae otra fecha (la regla 3.13.5 de la RMF sí generaliza). El mismo periodo oracional admite leer el mes para las tres causas. «los ingresos a que se refiere este artículo» es el parámetro `ingresos-resico-ejercicio-centavos`: el piloto no decide si entra también el conjunto del p6. `supuesto-113I-p1` llega ya decidido y se limita al párrafo primero del 113-I; la suspensión en el RFC del p2 no dispara la salida. Ni el 113-H, ni el 113-I p3, ni la exención agropecuaria son causas de salida en el texto, y el modelo no los trata como tales.

`PagoMensualConforme-Ley` es el pago de la ley sola: cero solo si `exento-113E-p9`. `PagoMensualConforme` es el pago de ley más RMF 2026. Si la actividad está exenta por el p9 o por la 3.13.24 o por la 3.13.25, el cero vale para esa actividad y la base que queda es la venta del activo fijo afecto (`activo-agro-ceros`; el cero sobre la venta no conforma, `activo-venta-ceros-no`). La pensión del art. 93, fracción IV, no entra en esa base. En otro caso la base es `ingresos` del p5. Resta la retención del 113-J y exige el plazo del día 17. No es un juicio de cumplimiento completo: no modela la declaración anual ni su acreditamiento, ni valida que la retención sea la correcta ni que la base sea de CFDI cobrados, sin IVA. Para quien ya excedió el exento agropecuario, el pago del excedente es `isr-mensual-agropecuario-3-13-11`, que sí resta el 113-J. Esta spec no calcula ese corte entre meses. La regla 3.13.26 releva la retención por operación de la actividad exenta, no por la venta.

### 2.2 Decisiones de lectura (además de las tres interpretaciones abiertas)

- **«No exceda» / «no hayan excedido» / «no excedan»** son inclusivos en todos los límites (3,500,000 del p1, p6, p7 y 113-H fr. II; 900,000 del p9); «excedan» (p3, p9 segunda oración) es estricto.
- **p7, «por el incumplimiento de sus obligaciones fiscales»** abarca la salida por el 113-G y por el 113-I p1 (omitir pagos o la anual). Ambos son incumplimientos; el p3 los distingue del exceso. Con ambos antecedentes gana la veda.
- **p7, «ingresos obtenidos»** se toma como un hecho distinto de los «ingresos propios de la actividad» del p1.
- **p7 y 113-H** se exigen también en la ruta del p6 (el p6 dice que «también podrán aplicar lo dispuesto en esta Sección», no que se salten sus requisitos).
- **113-H fr. II** solo se evalúa si hay reanudación de actividades; si no, la fracción no aplica.
- **p3, todas las causas.** La disyunción es inclusiva. `causa-salida-113E-p3` devuelve exceso, 113-G y 113-I a la vez. Si hay incumplimiento, `reingreso-vedado-por-estas-causas` es verdadero aunque también haya exceso (`causa-ambas-vetan-p7`). Quien solo excedió no queda en esa veda (`causa-solo-exceso-no-veta`). El antecedente histórico del p7 sigue en `salio-antes-por-incumplimiento`: hay que encenderlo cuando el registro de la salida incluye el 113-G o el 113-I.
- **p3, el mes.** «a partir del mes siguiente a la fecha en que tales ingresos excedan» se lee como fecha solo del exceso. El mismo periodo admite la otra lectura. La regla 3.13.5 escribe el mes siguiente para cualquiera de los supuestos; el libro no la modela.
- **p8 también en la ruta del p6.** El encabezado del p8 habla de las personas del primer párrafo. Aplicarlo a quien entra solo por el p6 es lectura, y es la que el código usa: el p6 no deroga las fracciones (`salario-socia-no-elegible`).
- **p10, 100 %** de la ley sola es igualdad exacta de centavos. Con total 0 el porcentaje no está definido; el modelo lo trata como exclusivo (`a-cero-exclusiva`) y, como 0 no excede 900,000, también exento (`a-cero-exenta`). En 2026 la regla 3.13.24 quita del denominador la venta del activo fijo afecto. Las dos definiciones no se mezclan.
- **«Únicamente» y las cifras.** La ruta del p1 no mira `ingresos-capitulos-I-VI-ejercicio-anterior-centavos`. Un booleano en verdadero con salarios cargados en la cifra no se rechaza. En las personas de juguete no ocurre: quien tiene esos ingresos trae el booleano del p1 en falso.
- **Días inhábiles del CFF 12 p5.** Sábado, domingo y las fechas del párrafo primero son los días inhábiles de ese párrafo, más el cierre de oficinas que el parámetro admita. El párrafo sexto supone esa identificación al hablar de habilitar días inhábiles. Las vacaciones generales no corren este plazo (párrafo segundo).
- **CFF 12 p5, prórroga repetida:** si el día al que se prorroga es viernes y el pago es ante banco, se vuelve a prorrogar (17 inhábil → 18 viernes → lunes 21). El texto dice «cuando sea viernes el último día del plazo», y tras la primera prórroga el último día es el viernes. No ocurre en los doce meses de 2026 del día 17. `mes-prorroga-viernes` no es una fecha de ese año: fija la lectura (`c-prorroga-banco-21`, `c-prorroga-19-banco-si`). Sin ese calendario, el checker no la distingue de aplicar el viernes solo al día 17.
- **CFF 12 p5, ventana sin día hábil.** El buscador devuelve 37 también si ese día no cierra. `cumple-plazo-113E-p4` exige que el día devuelto cierre. `mes-sin-dia-habil` marca inhábil todo `d` de 17 a 37: `c-sin-dia-37` fija el 37 y `c-sin-dia-no-oportuno` fija que el pago no es oportuno. No es un calendario de 2026.
- **CFF 12 p5, viernes ante banco** depende de un hecho del pago (`banco` en `HechosMes`), no del calendario. Las pruebas de marzo muestran los dos casos.
- **Regla 3.13.11, tramo de la tabla:** el impuesto del excedente usa la tabla mensual del p5 sobre la base excedente (el tramo lo da la base, no el ingreso del mes). Es la lectura más natural de pagar conforme a la sección únicamente por el monto que exceda. `b-cruza-tramo` la fija: 250.00 y no 275.00. Sigue siendo lectura.
- **Regla 3.13.11, mes ya excedido.** Con previos estrictamente arriba de 900,000.00 se grava el mes entero (`b-ya-excedido-estricto`). `b-ya-excedido` usa 900,000.00 exactos: el mes cruza y la base coincide con el excedente. No prueba el mes posterior al cruce.
- **Regla 3.13.9 p2** (aclaración SOC_ACC_3.13.9) se lee como condición para que la excepción opere («a fin de optar por tributar»). Las condiciones internas de las cuatro fracciones llegan resueltas en `en-supuesto-regla-3-13-9`.
- **Regla 3.13.25.** «además obtengan» ingresos del art. 93, fracción IV, se modela apartando esa pensión del total. Si el total ya la incluyera y no se restara, la regla no tendría caso. Es lectura. No se resta a la vez el activo fijo de la 3.13.24. El parámetro es el monto dentro del tope diario de quince veces el salario mínimo general. «Por el excedente se pagará el impuesto en los términos de este Título»: ese excedente no está en el parámetro ni en el cero del mes, y esta sección no le fija tasa.
- **Armado de los montos de juguete.** `ingresos-totales` incluye la venta del activo afecto o la pensión, y `ingresos-agropecuarios` las excluye. Si el total ya viniera sin ellas, `exclusivo-3-13-24-montos` daría falso. En el mes, `agro-mes` es la actividad, `venta-mes` es la enajenación y `pension-mes` es el art. 93 fracción IV dentro del tope. El pago no lee `agro-mes` ni `pension-mes`: en la rama exenta la base es `venta-mes`, y la pensión queda fuera si no se carga en `venta-mes` ni, cuando no hay exención, en `ingresos`. No se exige que `ingresos` sea la suma de las tres partes. `activo-partes-200` fija 200.00 sobre 20,000.00 de venta junto a 80,000.00 de actividad, y `activo-partes-no-1200` fija que 1,200.00 no es ese impuesto.
- **Regla 3.13.24, el 900,000.** `exento-actividad-3-13-24` compara el límite con el agro, sin sumar la venta. Es la lectura del segundo párrafo, que saca esa enajenación del p9.
- **Regla 3.13.26, por operación.** El relevo alcanza los pagos de la actividad cuyos ingresos están exentos, si el CFDI trae la leyenda en el campo Descripcion. No alcanza la venta del activo fijo (`rmf-31326-activo-venta-no`).

### 2.3 Reglas de la RMF 2026: aparte de la ley

`Elegible-113E` y `PagoMensualConforme-Ley` no llaman a las reglas. `PagoMensualConforme` sí usa `impuesto-mensual-rmf-2026`: es el pago de ley más RMF. La base «solo el excedente» está en la LIF 2026, art. 25, fracción II: no es una facilidad huérfana de ley. La regla 3.13.11 fija el corte mensual y el CFDI del mes. El rótulo de ese bloque no es «reglas, no ley».

| Regla | Texto (verbatim) | Relación con la ley | En el modelo |
|---|---|---|---|
| 3.13.3 p1 | «las personas físicas que opten por tributar conforme al Título IV, Capítulo II, Sección IV del mismo ordenamiento, deberán hacerlo por la totalidad de sus actividades empresariales, profesionales u otorgamiento del uso o goce temporal de bienes» | **añade una condición** que el 113-E no trae en esos términos | `opta-por-totalidad-actividades-3-13-3` en `puede-optar-113E-rmf-2026` (`rmf-3133-ley-si`, `rmf-3133-regla-no`) |
| 3.13.3 p2 | plataformas tecnológicas: «no podrán tributar [...] por los referidos ingresos» | excluye ingresos, no a la persona | no modelada (sección 0) |
| 3.13.4 | «no se considerarán para el monto de los $3’500,000.00 [...] los ingresos que se obtengan distintos a los de la actividad empresarial a que se refieren los artículos 93, [...] 137 y 142» | precisa la base del límite del p1, p2 y p6 | no modelada (sección 0) |
| 3.13.9 | «quedan exceptuados de lo señalado en dicha fracción, los contribuyentes que se ubiquen en alguno de los siguientes supuestos» (fr. I a IV, socios de ciertas personas morales), con aclaración SOC_ACC_3.13.9 (p2) | **exceptúa una prohibición de ley** (113-E p8 fr. I; bandera 12) | `no-excluido-113E-p8-con-regla-3-13-9`: la excepción cubre a socios, accionistas o integrantes, no a partes relacionadas (`rmf-3139-ley-no`, `rmf-3139-regla-si`, `rmf-3139-sin-aclaracion`, `rmf-3139-parte-relacionada`) |
| LIF 2026 art. 25 fr. II | «deben pagar el impuesto sobre la renta conforme a dicha Sección únicamente por el monto que exceda de dicho límite» | **ley del ejercicio 2026** que ordena la base. El 113-E p9 delega los términos y no la contradice (bandera 5) | el principio de `base-mensual-agropecuaria-3-13-11` |
| 3.13.11 | «deberán pagar el ISR a partir del mes en que esto suceda, únicamente por los ingresos obtenidos que excedan de dicho límite, que estén amparados por los CFDI efectivamente cobrados en el mes de que se trate» | **añade el mes y el CFDI** que la LIF no detalla, y el pago resta el 113-J | `base-mensual-agropecuaria-3-13-11`, `isr-mensual-agropecuario-3-13-11`, `saldo-a-favor-agropecuario-3-13-11` |
| 3.13.24 | «sin incluir los ingresos por las enajenaciones de activos fijos o activos fijos y terrenos, de su propiedad que hubiesen estado afectos a su actividad» | **ajusta el 100 %** del p10 y saca esa venta de la exención del p9 (bandera 13). El pago con reglas pone en cero la actividad y grava la venta con la tabla del p5 | `se-dedica-exclusivamente-3-13-24`, `exento-actividad-3-13-24`, `impuesto-mensual-rmf-2026` |
| 3.13.25 | «podrán aplicar lo referido en los párrafos noveno y décimo del citado artículo, cuando además obtengan ingresos de los señalados en el artículo 93, fracción IV de la Ley del ISR» | **permite el p9 y el p10** a quien además tiene esa pensión (bandera 14). Lectura: la pensión se aparta del total | `puede-aplicar-p9-p10-3-13-25` |
| 3.13.26 | «quedarán relevadas de efectuar la retención del 1.25%» si el ingreso de la operación está exento en el p9 y el CFDI trae la leyenda en el campo Descripcion | **releva la retención** de esa operación (bandera 15). No releva la venta del activo fijo. Quien ya excedió no está relevado | `releva-retencion-actividad-3-13-26`, `retencion-esperada-3-13-26` |

`Elegible-113E-RMF-2026` no relaja el 113-H ni el p7 (`rmf-no-salta-113H`, `rmf-no-salta-p7`). Que una regla admita a quien la ley excluye (3.13.9) se muestra como hecho comprobable (`rmf-3139-ley-no` junto a `rmf-3139-regla-si`), sin juzgar si la facilidad es válida.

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

La RMF 2026 rige del 1-ene-2026 al 31-dic-2026 (transitorio Primero), así que una colisión entre ella y el texto de 2027 solo puede darse si la RMF 2027 repite sus reglas (banderas 2 y 6). La LIF 2026 también es ley del ejercicio: el art. 25, fracción II, ordena en 2026 la base del excedente. La LIF 2027 (DOF 13-11-2026, en el corpus desde v1.3) repite esa fracción con el monto nuevo: «cuyos ingresos en el ejercicio excedan de un millón de pesos efectivamente cobrados, deben pagar el impuesto sobre la renta conforme a dicha Sección únicamente por el monto que exceda de dicho límite». La base «solo el excedente» sigue teniendo ley en 2027.

Diseño (propuesto en v1.2.1; implementado en v1.3, sección 9):
- Cada unidad normativa (párrafo, fracción, tabla) lleva `[vigente_desde, vigente_hasta)` y el decreto que la introdujo. Ya se guardan así en `articles/LISR/113-E.json` (campo `version_2022_2026`). Como la raíz de esos JSON es el consolidado, que ya incluye el texto de 2027, el campo `status` de los artículos con reformas del decreto de 2026 es `consolidado_con_reformas_vigentes_desde_2027-01-01` (y no `vigente`), cada unidad reformada lleva `vigente_desde: 2027-01-01` y `status_nota` explica dónde está el texto en vigor en 2026.
- En Muro, un libro por versión (`resico_113E_2026.muro`, `resico_113E_2027.muro`) que importa una base común y define las constantes que cambian (`limite-ingresos-centavos`, los topes de `tasa-pb`). Una alternativa es parametrizar por ejercicio con un `param ejercicio`, pero las tablas cambian de estructura, no sólo de cifra.
- El linter compara sólo normas vigentes en la misma fecha, y marca aparte las reglas de la RMF que quedan desfasadas al cambiar la ley (bandera 2: la regla 3.13.4 de la RMF 2026 fija `$3’500,000.00` y las reglas 3.13.10 y 3.13.11 fijan `$900,000.00`).

## 4. El Elixir emitido y qué está probado

`muro emit muro/hechos.muro --backend elixir` produce `muro/emitidos/hechos.ex` (sólo definiciones `run`; spec y evidence se omiten). Para ejecutarlo hay que compilar `Muro.Word` del repositorio de Muro (`lib/muro/word.ex`), porque el Elixir emitido llama a `Muro.Word.checked_mul/3` y similares: `elixir -r word.ex -r hechos.ex script.exs`. En v1.2.1 se regeneró con Muro 0.27.8 (`muro emit … --backend elixir` escribe el módulo en la salida estándar) y se ejecutó `muro/emitidos/comprobar.exs` (`elixir -r <muro tag 0.27.8>/lib/muro/word.ex -r muro/emitidos/hechos.ex muro/emitidos/comprobar.exs`): 102 comprobaciones, todas iguales a lo que fijan las pruebas `refl`. Resultados de la tabla (centavos):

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
| Redondeo, interpretación | `redondeo-sin-ajustar`, `redondeo-a-pagar-0`, `ajuste-51`, `ajuste-51-aislado` | 50.50 pesos al 1 %: 50 centavos truncados, a pagar 0.00. 51 centavos suben a un peso. La alternativa de 50.5 centavos no está calculada | positivas; es la interpretación actual, no ley |
| Elegibilidad, límite exacto | `elegible-en-tope`, `elegible-tope-mas-1` | 3,500,000.00 sí; 3,500,000.01 no | positiva y negativa |
| Elegibilidad, persona y exclusión | `moral-no-elegible`, `socia-no-elegible`, `elegible-fisica` | moral fuera; socia (p8 fr. I) fuera; persona física de juguete dentro | negativas y positiva |
| Elegibilidad, p6 | `salario-tope-no-por-p1`, `salario-tope-por-p6`, `elegible-salario-tope`, `salario-sobre-no-elegible`, `salario-socia-no-elegible` | 2,000,000.00 + 1,500,000.00 exacto sí (solo por el p6); un centavo más no; el p8 no se salta | positivas y negativas |
| Salida (p3) | `no-sale-en-tope`, `sale-sobre-tope`, `causa-exceso`, `momento-exceso`, `causa-113G`, `momento-113G`, `causa-113I`, `sin-causa` | «excedan» estricto; la causa; el mes siguiente solo para el exceso | positivas y negativas |
| Retención 113-J | `retencion-esperada`, `neto-con-retencion`, `neto-sin-retencion`, `retencion-sobre-tabla-pago`, `retencion-sobre-tabla-saldo`, `ajuste-sobre-neto`, `ajuste-sobre-bruto-difiere` | 1.25 % de 100,000.00 es 1,250.00; neto 750.00; saldo a favor 62.50; el ajuste va sobre el neto (251.00, no 250.52) | positivas y una negativa |
| Plazo del día 17, sin calendario | `dia-17-cabe`, `dia-18-no-cabe`, `dia-0-cabe`, `mes-18-fuera-de-plazo`, `conforme-neto-17` | el 17 conforma; el 18 no | positivas y negativas |
| Plazo, CFF 12 p5 | `c-enero-17`, `c-enero-18-no`, `c-abril-18`, `c-abril-18-conforme`, `c-abril-19-no`, `c-sept-19`, `c-sept-19-conforme`, `c-sept-20-no`, `c-marzo-banco-20`, `c-marzo-sin-banco-17`, `c-marzo-20-banco-conforme`, `c-marzo-18-sin-banco-no`, `c-marzo-21-banco-no` | 17 hábil: el 18 no cumple; 17 domingo: el 18 cumple y el 19 no; 17 sábado y 18 domingo: el 19 cumple y el 20 no; 17 viernes: ante banco vence el lunes 20, sin banco el 17 | positivas y negativas |
| 113-E p2 | `p2-inicia-tope-elegible`, `p2-inicia-sobre-no-elegible`, `p2-inicia-sin-p6` | estimación anualizada inclusiva; el p6 no cubre a quien inicia | positiva y negativas |
| 113-E p8, por fracción | `p8-fisica-no-excluida`, `p8-parte-relacionada-no-elegible`, `p8-extranjera-no-elegible`, `p8-rfp-no-elegible`, `p8-art94-no-elegible` (y `socia-no-elegible`) | cada fracción, y cada supuesto de la fr. I, excluye por sí sola | positiva y negativas |
| 113-H | `h-fisica-cumple`, `h-inactiva-pasa-p1`, `h-inactiva-no-cumple`, `h-inactiva-no-elegible`, `h-reanuda-tope-elegible`, `h-reanuda-sobre-pasa-p1`, `h-reanuda-sobre-no-elegible`, `h-fr-II-sin-reanudar`, `h-sin-32D-no-elegible`, `h-69B-no-elegible` | cada fracción excluye por sí sola (la ruta del p1 pasa y el 113-H la deja fuera); fr. II inclusiva y solo con reanudación | positivas y negativas |
| 113-E p7 | `r-sin-antecedente`, `r-incumplimiento-pasa-p1`, `r-incumplimiento-nunca`, `r-exceso-vuelve`, `r-exceso-sin-corriente`, `r-exceso-sobre-pasa-p1`, `r-exceso-sobre-no-vuelve`, `r-ambos-no-vuelve` | veda por incumplimiento; retorno tras exceso con 3,500,000.00 exacto y al corriente; un centavo más o sin estar al corriente, no; con ambos antecedentes, no | positivas y negativas |
| 113-I p3 | `i3-fisica-cumple`, `i3-estimulo-no-cumple`, `i3-estimulo-elegible`, `i3-estimulo-no-sale` | la prohibición se viola; no cambia elegibilidad ni salida | positivas y negativas |
| 113-E p9, p10 | `a-exenta-en-limite`, `a-exenta-no-paga-excedente`, `a-sobre-no-exenta`, `a-sobre-paga-excedente`, `a-99-no-exclusiva`, `a-99-no-exenta`, `a-99-no-p9`, `a-fisica-no-exclusiva`, `a-exenta-elegible` | 900,000.00 exento; 900,000.01 no; 99 % no es exclusivo | positivas y negativas |
| Regla 3.13.11 | `b-hasta-limite`, `b-un-centavo`, `b-cruza`, `b-cruza-isr`, `b-cruza-no-mes-completo`, `b-cruza-retencion-pago`, `b-cruza-retencion-saldo`, `b-cruza-tramo`, `b-ya-excedido`, `b-ya-excedido-estricto`, `b-desborde` | base 0 hasta el límite; el mes que cruza grava solo el excedente (100.00, no 200.00) y resta el 113-J (20,000.00 de persona moral → pago 0.00 y saldo 150.00); 900,000.00 previos más 30,000.00 es el mes que cruza, no el posterior; 900,000.01 previos grava el mes entero; el tramo sale de la base (250.00, no 275.00) | positivas, negativas y desborde |
| Reglas 3.13.9 y 3.13.3 | `rmf-fisica-elegible`, `rmf-3139-ley-no`, `rmf-3139-regla-si`, `rmf-3139-sin-aclaracion`, `rmf-3139-parte-relacionada`, `rmf-socia-sin-supuesto`, `rmf-3133-ley-si`, `rmf-3133-regla-no`, `rmf-no-salta-113H`, `rmf-no-salta-p7` | la regla admite a la socia que la ley excluye; sin aclaración o siendo parte relacionada, no; la 3.13.3 deja fuera a quien la ley admite | positivas y negativas |
| Retención en la especificación | `conforme-neto-17`, `bruto-era-la-tabla-sola`, `bruto-no-es-el-neto` | declarar el bruto, que la especificación anterior daba por conforme, ya no lo es | positiva y negativa |
| Coinducción, juguete | `cumplimiento-historia`, `cumplimiento-historia-cola`, `cumplimiento-periodos`, `cumplimiento-periodos-cola`, `conforme`, `en-plazo`, `estatus-pagado`, `declarado-igual-tabla`, y `historia` (en `resico_113E.muro`) | el checker acepta una coinducción sobre una historia concreta de `fisica`; `en-plazo` cubre los periodos, tres de 2026 con plazo prorrogado | positivas |
| v1.2, pago con reglas | `activo-agro-ceros`, `activo-venta-ceros-no`, `activo-venta-tabla-si`, `activo-agro-ceros-ley-no`, `pension-ceros`, `pension-como-venta-no`, `rmf-31326-activo-venta-no`, `causa-exceso-y-113G`, `causa-ambas-vetan-p7`, `c-sin-dia-37`, `c-sin-dia-no-oportuno`, `c-festivo-p1-18` | cero sobre la actividad de `fisica-agro-activo` y sobre la pensión, y no sobre la venta; la ley sola sigue cobrando la tabla; la retención de la venta no se releva; las dos causas del p3 quedan; el día 37 no es oportuno; un festivo del p1 corre el día 17 | positivas y negativas |
| v1.2.1, partes y momento | `activo-partes-200`, `activo-partes-no-1200`, `momento-exceso-y-113G` | 80,000.00 de actividad y 20,000.00 de venta dan 200.00, no 1,200.00; con exceso y 113-G a la vez, el momento es el mes siguiente al exceso | positiva y negativa |

**Cuenta (v1.2.1):** `hechos.muro` tiene 194 definiciones `evidence`: 187 pruebas cerradas (`refl` o un producto de `refl`), 3 cuantificadas sobre todo `Periodo` (`estatus-pagado`, `declarado-igual-tabla`, `en-plazo`) y 4 coinductivas (`cumplimiento-*`); más `historia` en `resico_113E.muro`. `en-plazo` ya no dice que todo periodo esté en plazo: `mes-sin-dia-habil` no lo está. `declarado-igual-tabla` compara el declarado con `impuesto-mensual-rmf-2026` de `fisica`, que no está exenta y no tiene venta en el mes, así que sigue sin poder fallar con estos hechos.

Lo que **no** prueban, y no hay que leer de más:

- La coinducción del juguete es verdadera por construcción: `declarado-del-periodo` se define como `isr-mensual-a-pagar-neto` de los hechos del periodo, así que `declarado-igual-tabla` no puede fallar. No muestra que un contribuyente real haya cumplido el 113-E, ni hay prueba para una historia arbitraria (limitación de Muro, sección 6). `estatus-pagado` cuantifica sobre todo `Periodo` y devuelve `pagado` en todo caso.
- Los casos de `PagoMensualConforme` negativos se prueban sobre una componente (el plazo o el monto), no se prueba una negación del tipo completo (Muro no tiene aquí `¬`): se muestra que la componente es `false`, y que afirmar el tipo con `refl` es rechazado.
- No hay prueba de la salida por la ruta del p6 ni de la declaración anual (fuera de alcance). Los calendarios probados son cinco meses reales de 2026 y tres sintéticos (viernes repetido, festivo del párrafo primero y ventana sin día hábil); no hay prueba para un calendario arbitrario.
- Con `fisica-salario-tope` el límite del p6 se prueba en el valor exacto, pero con `ingresos-resico-ejercicio-centavos` en 0: la salida y la elegibilidad no se cruzan.
- `muro check muro/resico_113E.muro` solo sale con código 1 (cada `param` lo suministra un archivo que lo importa); el modelo, junto con sus hechos de ejemplo, pasa con `muro check muro/hechos.muro`.

## 5. El linter sobre el corpus federal

Pipeline actual (`scripts/lexmx.py`, `scripts/build.py`): descargar textos consolidados y decretos de reforma → dividir en artículos, párrafos, fracciones, incisos y tablas → extraer referencias explícitas (artículo, fracción, párrafo, Título/Capítulo/Sección, reglas RMF, reenvíos a reglamento o reglas) → verificar existencia y derogación contra el texto de la ley citada → banderas. Resultado de ese pipeline, más el artículo de la LIF añadido en v1.1: 210 nodos y 469 aristas. La arista de la regla 3.13.11 al art. 25 de la LIF, que estaba `fuera_de_corpus`, queda en `ok`. Las demás aristas `fuera_de_corpus` siguen siendo leyes que este piloto no descarga. 6 artículos RESICO, 35 reglas RMF 3.13 y 50 artículos a un nivel, más `LIF:25` y su fracción II.

Para escalar:
1. **Corpus completo:** todas las leyes federales vigentes de Diputados más RMF y reglamentos; separar el cuerpo de la ley de los transitorios y decretos anexos (el corte ya se hace por encabezado).
2. **Versiones:** cada reforma del DOF como un evento que abre y cierra vigencias; atribuir cada bandera al decreto que la introdujo, como hace Lexifina.
3. **Jerarquía normativa:** ley > reglamento > RMF; una regla que releva, difiere o exceptúa una obligación o prohibición de ley (banderas 3, 4, 7 y 12) debe señalarse como tal, sin prejuzgar si es una facilidad válida.
4. **Capa Muro:** las banderas numéricas (límites, tasas, plazos) pueden convertirse en ecuaciones o desigualdades en Muro entre dos versiones o dos ordenamientos, para que el checker las confirme en lugar de un script.

Banderas del piloto: `graph/flags.json` (15 entradas: 14 activas y la 10 retirada como falso positivo; citas extraídas por script) y `graph/flags_auto.json` (automáticas). No son un inventario cerrado de las tensiones del capítulo 3.13. Las arma `scripts/flags_manual.py` con fragmentos buscados a propósito, no son la salida de un detector que solo liste contradicciones: varias son observaciones de vigencia o de estructura (1, 2, 8, 9), una es una referencia discutible (11), la 10 se retiró y las 13, 14 y 15 registran las reglas 3.13.24, 3.13.25 y 3.13.26. La 5, leída la LIF, ya no deja la base del excedente como punto pendiente.

## 6. Problemas abiertos

- **Derecho estatal:** 32 sistemas con sus propias leyes fiscales; el piloto es sólo federal.
- **Jurisprudencia de la SCJN:** cambia la interpretación de un texto sin cambiarlo; haría falta una capa de "interpretaciones" con fuente y fecha, separada de la norma.
- **Reenvíos vagos:** "en los términos que se determine mediante reglas de carácter general" (113-E p9), "su Reglamento" (113-G fr. V). Se marcan, pero no se resuelven solos.
- **Limitaciones de Muro encontradas:** el cuerpo de una familia `ν` debe ser un producto (`ν body is not a product`); `×` es producto y no multiplicación (hay que usar `mulc`); un flujo `Stream` es afín, así que abrirlo con `head` y `tail` por separado cuenta dos usos; no logramos una prueba coinductiva para una historia *arbitraria* de periodos (error `cannot convert a ≁ let (a, b) = uncons ps in a`), sólo para historias concretas de juguete.
- **Calendario y plazos:** el plazo del día 17 se modela como días desde el cierre del periodo, con el calendario del CFF 12 inyectado como `param`; abril (declaración anual) y el mes de la consecuencia de salida siguen sin modelo de fechas.
- **Emisión (Muro 0.27.1 y 0.27.8), [murolang/muro#435](https://github.com/murolang/muro/issues/435):** `muro emit` con `--backend elixir` falla con `word kind` (`Muro.Emit.operand_kind`) si se usa `eqi` directamente sobre dos variables ligadas por un `match` a campos de un constructor (un `eqi x y` con `x` y `y` de `valor x` / `valor y`); `muro check` no lo detecta. Se evitaba llamando a una función auxiliar, `igual-u64` (en `resico_113E.muro`; la usaban `mismo-resultado`, la exclusividad del p10 y el calendario), que recibía los dos valores como parámetros. Corregido en 0.27.13; con 0.28.7 el `eqi` va directo, dentro del mismo `match` que pasa `wtrue`/`wfalse` a Bool, y `igual-u64` ya no está. Sin comodín en `match`, los hechos por persona se generan con un script. También: los brazos de un `match` deben seguir el orden de declaración de los constructores (`true` antes que `false`).
- **Redondeo:** la regla de truncar al centavo antes del ajuste del CFF 20 (párrafo décimo) es una interpretación que puede cambiar el peso adeudado (ver la sección 2).
- **Referencias externas:** las cifras que el artículo de difusión atribuye a Lexifina (secciones, referencias, reglas, fecha de su anuncio) no están en este repositorio y no se verificaron aquí; son un antecedente externo.

## 7. Revisión de 8-dic-2026 y estado de su aplicación

La revisión escéptica está en `review/REVISION_GROK_XHIGH.md` (con el prompt en `review/PROMPT.md`). Fase 1, aplicada: retirada de la bandera 10 (el DOF del 13-11-2026 publica completos los párrafos reformados; también verificado contra el DOF); la colisión de la regla 3.13.5 fr. II con el 113-E p3 se presenta como prospectiva (desde el 1-ene-2027, y solo si la RMF 2027 repite la regla); cita del CFF corregida al párrafo décimo del art. 20 y artículo añadido a `articles/CFF/20.json`; bandera 12 nueva (regla 3.13.9 frente al 113-E p8 fr. I); matices en las banderas 1 a 9 y 11; `status` de los JSON con reformas de 2027; calendario de e.firma y buzón corregido en el escrito a PRODECON; y lo que dice este documento sobre las pruebas.

Fase 2, aplicada: `puede-optar-113E-p6` ahora decide (Bool) y es una ruta alternativa dentro de `Elegible-113E`, con «únicamente» decidido (sección 2); retención del 113-J p2 restada antes del ajuste de pago; plazo del día 17 en `PagoMensualConforme` (declaración anual marcada como no modelada); caso de redondeo de 50.50 pesos como interpretación documentada; `supuesto-113I-p1` acotado al 113-I p1 y consecuencia separada (`CausaSalida`, `MomentoSalida`); pruebas `refl` positivas y negativas (tabla de la sección 4); `percibe-ingresos-art-94-fr-III-IV-V-VI` renombrado; ajuste de pago sin desborde (`addc`), con una prueba que falla con el código anterior (`ajuste-desborde`).

Ronda de cierre (9-dic-2026, v1.0): Muro fijado en 0.27.8; 113-H y 113-E p7 dentro de la elegibilidad; 113-I p3 y agropecuarios (p9, p10) como predicados aparte; fr. I del p8 separada en dos hechos; plazo del día 17 con la prórroga del CFF 12 p5 sobre un calendario inyectado (y `articles/CFF/12.json`); bloque RMF con las reglas 3.13.3 p1, 3.13.9 y 3.13.11; `igual-u64` movida al modelo; `scripts/verificar_citas.py`; sección 0 con el alcance; 70 pruebas nuevas; Elixir regenerado y ejecutado (`comprobar.exs`).

Pendiente, fuera del alcance de la sección 0: declaración anual (113-F) y acreditamiento; libro del texto de 2027; reglas 3.13.4 y 3.13.3 p2; el excedente del art. 93, fracción IV, sobre quince veces el salario mínimo diario, que se declara y no se tasa aquí; validar con un fiscalista las interpretaciones abiertas (incluida la tabla del p5 sobre la venta del activo fijo) y las decisiones de la sección 2.2.

## 8. Cambios desde v1.2

`review/CIERRE_V12.md` cerró el tag `v1.2` con «sí con ediciones menores». Esta versión aplica esas cinco piezas y no abre otra.

- **N1.** El encabezado del libro dice alcance v1.2.1. La tasa de la venta sale de lo no modelado: se calcula con la tabla del p5 sobre esa venta, como interpretación abierta.
- **N2.** `PagoMensualConforme` usa `impuesto-mensual-rmf-2026`. `PagoMensualConforme-Ley` es el de la ley sola y no llama al bloque de reglas.
- **N3.** El comentario de `fisica-exceso-y-113G` dice que las dos causas quedan. `momento-exceso-y-113G` fija `desde-mes-siguiente-al-exceso` cuando el exceso y el 113-G concurren.
- **N4.** `activo-partes-200` fija 200.00 sobre 20,000.00 de venta junto a 80,000.00 de actividad. `activo-partes-no-1200` fija que 1,200.00 no es ese impuesto. El pago no lee `agro-mes` ni `pension-mes`: se declara junto al constructor, y no se exige que `ingresos` sea la suma de las partes.
- **A-5.** El artículo presenta el extracto como literal del libro de 2026 y distingue el pago de ley más RMF del de la ley sola.

`python3 scripts/verificar_citas.py --md`: 54 fragmentos en los libros y 43 en este documento, 0 sin encontrar. `muro check muro/hechos.muro` con Muro 0.27.8 responde “All terms check. Evidence never becomes a run.” `comprobar.exs`, con `word.ex` del tag 0.27.8, termina en «todo bien» (102 comprobaciones). La mutación C de esa auditoría, en una copia, cobra la tabla de `ingresos` cuando la venta no es cero: `muro check` la rechaza en `activo-partes-200` (`U64#20000 ≁ U64#200000`).

## 9. Vigencias y veredicto por periodo (v1.3)

**Problema.** Hasta v1.2.1 el piloto comparó reglas de la RMF 2026 con el texto de la LISR que rige desde el 1-ene-2027 (banderas 1, 2 y 6, y filas 1 y 2 del escrito a PRODECON). La RMF 2026 dice: «La presente Resolución entrará en vigor el 1o. de enero de 2026 y estará vigente hasta el 31 de diciembre de 2026». El decreto de reforma dice: «Único. El presente Decreto entrará en vigor el 1 de enero de 2027». Esas normas nunca coexisten, así que su diferencia no es una inconsistencia. La RMF 2027 (DOF 29-12-2026) cierra esa mitad: «entrará en vigor el 1o. de enero de 2027 y estará vigente hasta el 31 de diciembre de 2027».

**Vigencias** (`muro/vigencias.muro`). Cada norma o versión es un constructor de `Norma` con `inicio`, `fin` (U64 AAAAMMDD) y `publicada-en-dof`. Fuentes de cada fecha:

| Norma / versión | Publicación | Inicio | Fin | Fuente en el corpus |
|---|---|---|---|---|
| LISR Sección IV, texto 2022–2026 | DOF 12-11-2021 | 20220101 | 20261231 | `reformas/LISR_ref07_12nov21.txt`, Transitorio Único; fin: día anterior al inicio del decreto 2026 |
| LISR Sección IV, texto 2027 | DOF 13-11-2026 | 20270101 | abierto (99991231) | `reformas/LISR_ref09_13nov26.txt`, Transitorio Único |
| LIF 2026 | DOF 07-11-2025 | 20260101 | 20261231 | `doc_txt/LIF2026.txt`, Transitorio Primero; ley del ejercicio 2026 |
| LIF 2027 | DOF 13-11-2026 | 20270101 | 20271231 | `doc_txt/LIF2027.txt` (de `LIF2027.pdf`, Cámara de Diputados), Transitorio Primero; ley del ejercicio 2027 |
| CFF (arts. usados) | DOF 09-04-2026 (última reforma en corpus) | 20260101 | abierto (99991231) | `doc_txt/CFF.txt`; `inicio = 20260101` es simplificación de vigencia continua para arts. 6, 17-A, 20, 33, 66 y 66-A |
| RMF 2026 | DOF 28-12-2025 | 20260101 | 20261231 | `rmf/RMF2026_DOF_281225.txt`, Transitorio Primero |
| RMF 2026, 1a a 4a Modificaciones | DOF 09-07, 01-10, 02-10 y 30-10-2026 | — | 20261231 | `rmf/1aRM…4aRM`; ninguna reforma una regla del capítulo 3.13 |
| RMF 2026, 5a Modificación | DOF 17-12-2026 (nota 5807946) | 20261218 | 20261231 | `rmf/5aRM_RMF2026_DOF_17122026.doc`; «entrará en vigor a partir del día siguiente al de su publicación en el DOF»; reforma 3.13.1 (y otras fuera de 3.13). No cubre todo el ejercicio 2026 (`rige-en` falso) |
| RMF 2027 | DOF 29-12-2026, ed. vespertina (nota 5809324) | 20270101 | 20271231 | `rmf/RMF2027_DOF_29122026.doc` (SIDOF `getDoc/5809324`); Transitorio Primero: «entrará en vigor el 1o. de enero de 2027 y estará vigente hasta el 31 de diciembre de 2027» |

La LIF 2027 entró al corpus desde el PDF de la Cámara de Diputados («TEXTO VIGENTE a partir del 01/01/2027»; sha256 en `corpus/SHA256SUMS`). La RMF 2027 se cotejó contra el `.doc` SIDOF: las frases clave del capítulo 3.13 y de los transitorios coinciden con el texto publicado.

**Veredicto de tres valores.** `veredicto h p` compara el hallazgo `h` en el periodo `p` solo si la RMF del periodo y la ley del periodo rigen en todo el periodo. Si falta una, `indeterminado`. Si rigen las dos, `consistente` o `inconsistente` según `relacion-rmf-2026-con` o `relacion-rmf-2027-con`. Solo `h1-topes` compara cifras de verdad; para `h2`–`h11`, `relacion-rmf-*-con` **guarda como dato una lectura humana** (coincide/difiere/falta) ya justificada en el corpus — el verificador no «descubre» esas tensiones; las reproduce y clasifica por periodo. Las reglas nuevas de 2027 ausentes en la RMF 2026 (`h9`–`h11`) usan `falta` → `indeterminado` en 2026. Mapeo 2026→2027 por contenido: `corpus/rmf/MAPEO_3_13_2026_2027.md`. `rige-en` exige cubrir el año completo, así que una RM de vigencia parcial dentro del ejercicio (p. ej. la Quinta RM 2026) no dispara veredicto por sí sola.

**Riesgo de arrastre.** `riesgo-de-arrastre h` sigue siendo la nota de que la RMF **2026** difiere de la ley de 2027, con la que no coexiste. No se borra porque la RMF 2027 ya resolvió algunos de esos riesgos: documenta el riesgo que había al cerrar 2026. `clase` mira ambos periodos: si cualquiera es `inconsistente`, el resultado es `contradiccion-vigente` (no `solo-arrastre`).

| Escrito | Bandera | 2026 | 2027 | Arrastre (RMF2026↔ley2027) | Clase |
|---|---|---|---|---|---|
| 1. Topes (3.13.4, 3.13.10, 3.13.11) | 1, 2 | consistente | **consistente** (cifras actualizadas a $5’000,000.00 y $1’000,000.00) | sí | solo arrastre |
| 2. Regla 3.13.5 fr. II | 6 | consistente | **consistente** (la 3.13.5 2027 ya no tiene fr. II) | sí | solo arrastre |
| 3. Regla 3.13.29 | 3 | inconsistente | **inconsistente** (mismo plazo hasta abril) | sí | contradicción vigente |
| 4. Regla 3.13.7 | 4 | inconsistente | **inconsistente** (mismo relevo de la anual) | sí | contradicción vigente |
| 5. Regla 3.13.11, base | 5 | consistente | **consistente** | no | sin conflicto |
| 6. Diferimiento e.firma/buzón | 7 | inconsistente (Décimo Quinto) | **inconsistente** (Décimo Octavo: «a partir del día siguiente al 31 de diciembre de 2027») | sí | contradicción vigente |
| 7. Devolución del saldo | 8 | consistente (3.13.34) | **consistente** (contenido en 3.13.33) | no | sin conflicto |
| 8. Errata «3,13.18.» | 11 | consistente (Décimo Séptimo) | **consistente** / errata (persiste en el Vigésimo) | no | errata |
| 9. Regla 3.13.35 (trimestral) | — | indeterminado (no existía) | **inconsistente** (vs 113-E p4/p5, 113-G fr. VI; CFF 6o./17-A/33-I-g y LIF 2027 no abren trimestral) | no | contradicción vigente |
| 10. Regla 3.13.37 vs LISR | — | indeterminado (no existía) | **inconsistente** (permanencia vs 113-E p3 / 113-G VI; vs 113-I si ≥3 omisiones) | no | contradicción vigente |
| 11. Regla 3.13.37 vs CFF 66-A | — | indeterminado (no existía) | **inconsistente** (ventana año en curso / 6 meses = 66-A fr. VI inciso a)) | no | contradicción vigente |

Tabla completa 3.13 2026↔2027: `corpus/rmf/MAPEO_3_13_2026_2027.md`. Fuera del piloto ISR PF por materia: 3.13.36 (trimestral PM); 3.13.38–39 (**IVA** al 7 %; LIF 2027 art. 25 fr. XVIII autoriza la opción de IVA — no están fuera por no aplicar a personas físicas). Pendiente fuera de alcance: posible tensión de la 3.13.39 p2 («deberán contar con el registro contable») frente a LIF 2027 art. 25 fr. XVIII p5 (PF no obligadas a llevar contabilidad en esa opción). La **devolución del saldo** (3.13.34 → 3.13.33 en 2027, bandera 8) sigue sin ser conflicto ley/regla. Las **banderas 12 a 15** (reglas 3.13.9, 3.13.24, 3.13.25 y 3.13.26) identifican la misma clase de tensión formal (relevo o excepción sin habilitación expresa); en 2027 el texto material se conserva y **no están codificadas en `vigencias.muro`**: el inventario de veredictos cubre el escrito revisado más las reglas nuevas 3.13.35 y 3.13.37, no un censo del capítulo. La 3.13.37 cubre pagos **mensuales o trimestrales**; la ficha 171/CFF del Anexo 2 **no se revisó** porque el Anexo 2 de 2027 no venía en la publicación del 29-12-2026 (Transitorio Segundo). El pie de la 3.13.37 cita el CFF 20; ese artículo no regula parcialidades (sí el 66/66-A). «Arrastre» solo nombra RMF 2026 ↔ ley 2027 sin coexistencia; una tensión entre normas vigentes en el mismo periodo es inconsistencia, aunque sea una facilidad.

**Libro 2027** (`muro/resico_113E_2027.muro`, hechos en `muro/hechos_2027.muro`). Ley 2027 más bloque RMF 2027: `Elegible-113E-2027` (ley sola) frente a `Elegible-113E-RMF-2027` / `impuesto-mensual-rmf-2027` (3.13.3 p1, 3.13.9, 3.13.11, 3.13.24–26); `isr-trimestral-3-13-35` / `PeriodicidadPago`; `omisiones-activan-113I` / `tension-permanencia-con-113I`; `cff-66A-VI-a-no-procede` / `tension-3-13-37-vs-cff-66A` (ventana por fechas de adeudo y solicitud) y tasa 1.42% frente a LIF art. 11. Límite de cinco millones; p3 con `mes-siguiente-y-pagos-definitivos` solo para el exceso; p7 sin veda por incumplimiento; p9 con un millón y LIF 2027; tablas hasta 5,000,000.00.

**Qué da Muro 0.28.7 y qué no.** Da `data`, U64 con `lei` y `eqi`, `match` con motivo explícito y pruebas `refl` cerradas, y eso basta para fechas como números e intervalos cerrados. No da un tipo fecha ni vigencia jurídica: lo «temporal» de Muro es de protocolos (`always`, `leads_to`). Tampoco hay comodín en `match`, así que cada tabla por norma enumera todos los constructores. El `eqi` sobre campos de constructor se esquivaba con `igual-u64` ([murolang/muro#435](https://github.com/murolang/muro/issues/435), cerrado el 11-dic-2026 con la versión 0.27.13); con 0.28.7 el `eqi` va directo.

**Verificación (RMF 2027 + hallazgos 3.13.35/37).** `muro check` (0.28.7) de `muro/hechos.muro`, `muro/hechos_2027.muro` y `muro/vigencias.muro`: “All terms check. Design rule: evidence never becomes a run.” `python3 scripts/verificar_citas.py --md`: 152 fragmentos en los libros y 51 en este documento, 0 sin encontrar. `muro emit … --backend elixir` de los tres; `comprobar.exs`, `comprobar_2027.exs` y `comprobar_vigencias.exs` terminan en «todo bien» (incluye h9/h10/h11, la tabla trimestral completa y la regresión de `clase`). `sha256sum -c corpus/SHA256SUMS` OK (incluye el `.doc` de la RMF 2027 y de la Quinta RM 2026).

