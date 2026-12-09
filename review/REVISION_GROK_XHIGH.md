# Revisión del piloto RESICO (personas físicas)

Revisión escéptica del piloto en este repositorio: LISR arts. 113-E a 113-J, CFF art. 20 y reglas 3.13 de la RMF 2026. Fecha de la revisión: 8 de diciembre de 2026. El texto consolidado de Diputados ya incorpora el decreto del 13 de noviembre de 2026, que entra en vigor el 1 de enero de 2027. Hoy rige el texto de la Sección IV incorporado por el decreto del 12 de noviembre de 2021.

Qué se contrastó: `muro/resico_113E.muro`, `muro/hechos.muro`, `muro/emitidos/hechos.ex`, `articles/LISR/113-E.json` a `113-J.json`, `articles/LISR/94.json`, `articles/CFF/29-A.json`, el CFF en `corpus/CFF.layout.txt`, los decretos `corpus/reformas/LISR_ref07_12nov21.txt` y `LISR_ref09_13nov26.txt`, el texto consolidado `corpus/doc_txt/LISR.txt`, la RMF en `corpus/rmf/rmf_3_13_clean.txt` y `RMF2026_DOF_281225.txt`, las cuatro resoluciones de modificaciones, `graph/flags.json`, `DESIGN.md` y `difusion/`. El decreto se cotejó además con el DOF (nota `codigo=5803758`, 13/11/2026). Se ejecutó `muro check` con Muro 0.27.1 (binario macOS arm64) y se recalcularon en Python los casos de la tabla y el redondeo. No se recompiló el Elixir emitido: depende de `Muro.Word`, que no está en este repo.

El modelo acierta en varias decisiones de lectura del texto 2026. También deja huecos que, si se usa como oráculo de cumplimiento, dan por válidos pagos fuera de plazo y pueden rechazar un pago mensual legalmente correcto. De las once banderas, una (la 10) es un falso positivo, y el propio DOF lo desmiente. Varias de las otras son tensiones reales de jerarquía o de vigencia, con matices que los borradores de difusión a veces pierden.

## 1. Fidelidad de `muro/resico_113E.muro`

El archivo declara, en el encabezado, el texto vigente en 2026 y el tope de tres millones quinientos mil pesos. Esa elección es la correcta para diciembre de 2026. El JSON de `articles/LISR/113-E.json` pone en la raíz el texto consolidado (cinco millones, tabla hasta 5,000,000.00, exención agropecuaria de un millón) con `"status": "vigente"`, y guarda el texto 2022–2026 en `version_2022_2026`. El campo `vigencia` sí avisa que lo reformado rige desde el 1 de enero de 2027. Quien lea solo `status` aplica la ley de 2027 tres semanas antes de tiempo. La bandera 1 describe ese riesgo.

Las notas del consolidado apoyan que la Sección IV no tuvo reformas intermedias: el artículo se adicionó el 12-11-2021 y los párrafos marcados se reforman el 13-11-2026. El decreto del 1 de abril de 2024 incluido en el corpus (`LISR_ref08_01abr24.txt`, renglón 174) solo toca el artículo 79, fracción VI. No revisé un expediente legislativo completo fuera de esas notas y de los tres decretos del repo.

### 1.1 Elegibilidad (113-E) y qué no está en 113-F

El párrafo primero (decreto 2021, renglón 258; el mismo texto sigue en vigor) exige persona física, actividades únicamente empresariales, profesionales o de uso o goce temporal de bienes, e ingresos propios de esas actividades en el ejercicio inmediato anterior que no hubieran excedido de tres millones quinientos mil pesos. `puede-optar-113E` traduce eso en cuatro booleanos, y `cumple-limite-113E-p1` usa `lei` (menor o igual). «No hubieran excedido» incluye el tope exacto. La salida del párrafo tercero usa «excedan», y el código la implementa como la negación de `lei`: solo sale si el monto es estrictamente mayor. Esas dos lecturas son las correctas, y ninguna de las dos está probada en el límite de elegibilidad (sí está probado el tope de la tabla).

El párrafo segundo (decreto 2021, renglón 259) es otra cosa. Quien inicia actividades puede optar si estima que no rebasará el límite. La anualización (ingresos manifestados entre los días del periodo, por 365) solo aplica cuando el periodo es menor de doce meses, y la ley fija 365 también en año bisiesto. El código no calcula esa fórmula. Recibe `ingresos-estimados-anualizados-centavos` ya hecho y, si `inicia-actividades` es verdadero, sustituye con él toda la prueba del ejercicio anterior. Se mezclan la estimación y la anualización, y se ignora el requisito de periodo menor a doce meses.

El párrafo sexto (consolidado, renglón 3112; igual en 2021, renglón 271) permite la Sección a quien además obtiene ingresos de los Capítulos I y VI del Título IV (salarios y asimilados, renglón 2676; intereses, renglón 3488), si el conjunto del ejercicio anterior no excede el tope del párrafo primero. `puede-optar-113E-p6` solo suma los dos montos y devuelve `Suma` o desborde. No compara con el límite, no exige persona física y no pasa por las exclusiones del párrafo octavo. `Elegible-113E` no lo menciona. Quien tiene salario cae, si el hecho `realiza-unicamente-actividades-113E-p1` se interpreta al pie de la letra, fuera de `puede-optar-113E`, y la función que lleva su nombre no lo rescata. `DESIGN.md` lo admite. El nombre sigue afirmando una conclusión que el código no calcula. La suma tampoco tiene camino para quien inicia actividades.

Las exclusiones del párrafo octavo (renglones 3117–3125) están como cuatro parámetros que deben ser falsos:

| Fracción | Texto | En el código |
|---|---|---|
| I | Socios, accionistas o integrantes de personas morales, o partes relacionadas en términos del art. 90 | Un solo booleano. El art. 90 no está definido. El efecto legal de los dos supuestos es el mismo, así que fundirlos es aceptable respecto de la ley sola. |
| II | Residentes en el extranjero con uno o varios establecimientos permanentes | El parámetro coincide. No alcanza a quien es residente en México. |
| III | Ingresos sujetos a regímenes fiscales preferentes | Booleano, sin definición de regímenes preferentes. |
| IV | Ingresos de las fracciones III, IV, V y VI del art. 94 (honorarios de consejeros y administradores; servicios preponderantes a un prestatario; opción de asimilados por honorarios; opción de asimilados por actividad empresarial) | El parámetro se llama `percibe-ingresos-art-94-fr-III-VI`. El rango III a VI es el de la ley. El nombre también se puede leer como «III y VI». |

La fracción I, leída con la RMF, ya no es ese booleano. La regla 3.13.9 (`rmf_3_13_clean.txt`, renglones 165–197) exceptúa, para efectos de esa fracción, a socios de personas morales del Título III que no perciban remanente distribuible, a integrantes de las personas morales del art. 79 fracción XIII, a socios de cooperativas de producción agropecuarias en los términos del art. 74, y a socios de uniones de crédito agropecuarias que no perciban ingresos de ellas. El código los deja fuera. Eso es fiel al párrafo octavo y contrario a la regla que el propio piloto pone en el corpus. Es una tensión ley/regla del mismo tipo que las banderas 4 y 5, y no está entre las once.

Tampoco entran en `Elegible-113E`:

- El art. 113-H (renglones 3175–3184): estar activo en el RFC, al corriente según el CFF art. 32-D, fuera de la lista del 69-B, y, al reanudar, no haber rebasado el tope. La fracción II pasa a cinco millones el 1 de enero de 2027 (decreto, renglón 193). La regla 3.13.2 remite a 113-E y a 113-H.
- El art. 113-I, párrafo tercero (renglón 3191): no aplicar a la vez otros beneficios o estímulos.
- La regla 3.13.3 (renglones 36–51): la opción es por la totalidad de las actividades empresariales, profesionales y de uso o goce, y quien deba pagar por plataformas (113-A y LIVA 18-B) no puede usar la Sección por esos ingresos.
- La regla 3.13.4 (renglones 57–62): ciertos ingresos de los arts. 93, 95, 119, 130, 137 y 142 no cuentan para el tope de 3,500,000. El parámetro de ingresos «propios de la actividad» no dice si ya vienen netos de esa regla.
- El párrafo noveno, agropecuario, y el décimo (exclusividad al 100 %). En 2026 el monto es novecientos mil pesos (decreto 2021, renglón 278). Desde el 1 de enero de 2027 es un millón (DOF y decreto, renglón 178; consolidado, renglón 3127). El archivo Muro no tiene ni el monto ni la consecuencia de rebasarlo.
- El párrafo séptimo, reingreso. En 2026, quien sale por incumplimiento no vuelve; quien salió por rebasar 3,500,000 puede volver si el ejercicio anterior no excede ese monto y estuvo al corriente (decreto 2021, renglón 272). Desde 2027 se puede volver al ejercicio siguiente si los ingresos no exceden de cinco millones y se está al corriente, sin la veda por incumplimiento (renglón 176 y consolidado, renglón 3114). La tabla de `DESIGN.md` (sección 3) solo menciona la veda de 2026. Omite el reingreso permitido cuando la salida fue por el tope.

El art. 113-F no contiene exclusiones de elegibilidad. Su párrafo primero obliga a la declaración anual; el segundo permite acreditar pagos mensuales y retenciones del 113-J; el tercero (renglón 3147) considera actualizado el supuesto del CFF art. 109 fracción I cuando se cancelan CFDI aunque el receptor les haya dado efectos fiscales. Eso es una ficción de delito o infracción, no un filtro para entrar al régimen.

La salida del párrafo tercero (`sale-de-resico-113E-p3`) es un booleano: ingresos por encima del tope, o incumplimiento de cualquier obligación del 113-G, o `supuesto-113I`. Tres problemas:

1. «Los ingresos a que se refiere este artículo» no está definido. Puede ser solo la actividad del párrafo primero, o también el conjunto del párrafo sexto. El parámetro se llama `ingresos-resico-ejercicio-centavos` y la norma no decide qué entra.
2. El 113-E habla del supuesto del 113-I «relativo a las declaraciones». Eso es el párrafo primero del 113-I (omitir tres o más pagos mensuales, o no presentar la anual: renglón 3187). El párrafo segundo es la suspensión en el RFC por no emitir comprobantes y no presentar pagos ni la anual (renglón 3189). El parámetro no distingue, y un hecho de suspensión puede disparar la salida.
3. La consecuencia legal no está: dejar la Sección y pagar conforme al Título IV, Capítulo II, Sección I, o Capítulo III, a partir del mes siguiente a aquel en que los ingresos excedan. El booleano es instantáneo. La frase «a partir del mes siguiente a la fecha en que tales ingresos excedan» está pegada al exceso de ingresos; el incumplimiento del 113-G y el supuesto del 113-I comparten la pérdida de la Sección, y el calendario de esa pérdida está peor escrito. La regla 3.13.5 generaliza el «mes siguiente» a cualquier supuesto.

### 1.2 Tabla mensual y topes: 2026 frente al decreto del 13-11-2026

La tabla de 2026 (decreto 2021, renglones 263–269) y la de `tasa-pb` coinciden, en centavos y con «hasta» inclusivo:

| Hasta (pesos) | Centavos en el código | Tasa | Puntos base |
|---|---:|---:|---:|
| 25,000.00 | 2,500,000 | 1.00 % | 100 |
| 50,000.00 | 5,000,000 | 1.10 % | 110 |
| 83,333.33 | 8,333,333 | 1.50 % | 150 |
| 208,333.33 | 20,833,333 | 2.00 % | 200 |
| 3,500,000.00 | 350,000,000 | 2.50 % | 250 |

Por encima de 3,500,000.00 la función devuelve `fuera`. La tabla no da tasa ahí. Un mes por encima de ese monto ya implica que el ejercicio excedió el tope del párrafo tercero, con la consecuencia de salida desde el mes siguiente, que el código no calcula.

La tasa se aplica al total del tramo, no en forma marginal. Es la lectura natural de «tasa aplicable» sobre el monto, y es la que usa el código. En el límite hay un salto: 25,000.01 pesos cae en 1.10 % sobre todo el ingreso. `tabla-25000-01` fija el impuesto sin ajustar de ese caso en 27,500 centavos (275.00 pesos). El cálculo es correcto para esa lectura.

Desde el 1 de enero de 2027, confirmado en el DOF y en el consolidado (renglones 3090, 3109, 3127, 3142):

| Concepto | En vigor en 2026 | Desde el 1 de enero de 2027 |
|---|---|---|
| Tope del 113-E, párrafo primero | tres millones quinientos mil pesos | cinco millones de pesos |
| Último renglón de la tabla mensual | Hasta 3,500,000.00, 2.50 % | Hasta 5,000,000.00, 2.50 % |
| Último renglón de la tabla anual del 113-F | Hasta 3,500,000.00, 2.50 % | Hasta 5,000,000.00, 2.50 % |
| Exención agropecuaria, párrafo noveno | novecientos mil pesos efectivamente cobrados | un millón de pesos efectivamente cobrados |
| Reingreso, párrafo séptimo | veda si la salida fue por incumplimiento; retorno posible si la salida fue por el tope | retorno al ejercicio siguiente si no se exceden cinco millones y se está al corriente |
| Párrafo tercero, al salir por exceso | no dice que los pagos mensuales sean definitivos | añade que los pagos de los meses transcurridos se consideran definitivos |
| 113-H, fracción II | tres millones quinientos mil | cinco millones |

Los tramos bajos no cambian. El código de 2026 no debe sustituir 350,000,000 por 500,000,000 antes del 1 de enero de 2027. Lo que sí falta, también para 2026, es la exención de novecientos mil y la tabla anual.

Doce meses en el tope del tercer tramo mensual son 83,333.33 × 12 = 999,999.96 pesos, todavía dentro del tramo anual de 1.50 % («Hasta 1,000,000.00»). Un solo mes en 83,333.34 paga 2.00 % sobre ese mes. Si la regla 3.13.7 hace definitivo el pago mensual, esa diferencia con la tabla anual no se corrige en abril. El código, al no tener declaración anual, congela la tabla mensual como si ya fuera el impuesto del ejercicio.

La base del párrafo quinto (ingresos del párrafo primero, amparados por CFDI, efectivamente cobrados, sin IVA y sin deducción) está en un comentario de `HechosMes`. `PagoMensualConforme` no la exige. Un monto con IVA, o no cobrado, o no facturado, puede «cumplir» la especificación.

### 1.3 Redondeo: CFF art. 20

El comentario del código y `DESIGN.md` citan el «párrafo 7» del artículo 20. En el texto vigente (CFF, última reforma DOF 09-04-2026) el ajuste de centavos es otro párrafo.

El propio artículo numera así, y las remisiones internas coinciden:

- Párrafo segundo: INPC. El art. 20-Bis lo llama «segundo párrafo» (`CFF.layout.txt`, renglón 1975).
- Párrafo tercero: tipo de cambio. El párrafo de comercio exterior remite al «tercer párrafo» (renglón 1899).
- Párrafo séptimo: medios de pago, cheques, transferencia y tarjetas (renglón 1907). Más adelante el mismo artículo dice «los medios de pago señalados en el séptimo párrafo» (renglón 1961). La regla 2.1.18 de la RMF 2026 cita ese párrafo para el pago con tarjeta (`RMF2026_DOF_281225.txt`, renglón 2081).
- Párrafo octavo: orden de aplicación de los pagos. Otro precepto del CFF lo llama «artículo 20, octavo párrafo» (`CFF.txt`, renglón 2510).
- Párrafo noveno: medio de defensa contra ese orden.
- Párrafo décimo: «Para determinar las contribuciones se considerarán, inclusive, las fracciones del peso. No obstante lo anterior, para efectuar su pago, el monto se ajustará…» (renglones 1950–1953).
- Párrafo décimo primero: declaración distinta para información estadística. El CFF lo cita así (renglón 9778).

La cita textual del comentario (de 1 a 50 centavos, a la unidad anterior; de 51 a 99, a la superior) reproduce el párrafo décimo. El número de párrafo es incorrecto. El artículo 20 no está en `articles/CFF/`.

Sobre el fondo, el párrafo décimo separa dos momentos. En la determinación se consideran las fracciones del peso. Al pagar, el monto ya expresado en centavos se ajusta: 1 a 50, a la unidad anterior; 51 a 99, a la superior. Cero centavos no está mencionado; dejar el peso entero como está es el resultado correcto, y el código lo hace porque `lei` incluye el 0.

`aplicar` calcula `ingresos × puntos base / 10000` con división entera (`divi` en Muro; en el Elixir emitido, `div/2`, que trunca hacia cero). Eso ocurre antes de `ajustar-cff-20`, y queda dentro de `isr-mensual-sin-ajustar`, es decir, en lo que el código trata como determinación. La ley no ordena truncar la fracción de centavo.

Con centavos enteros, el ajuste está bien calibrado: resto 50 baja (`ajuste-50`, 123.50 → 123.00) y resto 51 sube (`ajuste-51`, 123.51 → 124.00). El daño está en el truncamiento previo. Si el impuesto exacto es mayor que *n* pesos con 50 centavos y menor que *n* pesos con 51, el código lo ve como 50 y baja al peso anterior. El texto no llama «hasta 50 centavos» a 50.5 centavos, ni lo incluye en «51 a 99». Hay un hueco, y truncar lo llena hacia abajo.

Ejemplo dentro del primer tramo. Ingreso de 50.50 pesos (5,050 centavos), tasa de 1.00 %:

- Impuesto exacto: 0.505 pesos, esto es 50.5 centavos.
- Truncado al centavo: 50 centavos. El ajuste baja a 0.00 pesos.
- Si primero se redondea el medio centavo hacia arriba y luego se aplica el artículo 20: 51 centavos, y el ajuste sube a 1.00 peso.

Hay un peso de diferencia. Otros casos del mismo tipo, ya en tramos de la tabla: 25,045.91 pesos al 1.10 % (impuesto exacto 275.50501; el código paga 275.00 y el otro camino paga 276.00); 50,033.67 pesos al 1.50 % (750.50505 contra 750 o 751). El caso que el piloto exhibe, 83,333.33 × 1.50 % = 1,249.99995 pesos, no muestra el problema: 99.995 centavos suben a 1,250.00 tanto si se trunca a 99 como si se conserva el excedente. `tabla-83333-33` fija como impuesto sin ajustar 124,999 centavos (1,249.99). Eso documenta la interpretación; no la vuelve texto legal. `DESIGN.md` tiene razón al pedir que un fiscalista la valide. Conviene añadir que la interpretación cambia el peso adeudado, y que el párrafo es el décimo.

Hay un segundo desajuste de momento. El artículo 20 ajusta «para efectuar su pago». El 113-J, párrafo segundo (renglón 3196), dice que la retención «será considerado en el pago mensual». El monto a pagar es el de la tabla menos la retención, y el ajuste corresponde a ese neto. `isr-mensual-a-pagar` ajusta el impuesto bruto.

Al subir el peso, el fuente usa `addi` sin el `addc` con el que `sumar` detecta desborde. Para montos de ISR no importa. En el Elixir emitido, la suma es la de Elixir, de precisión arbitraria, y luego `muro_u64`.

### 1.4 Plazo del día 17, retención de 1.25 % y declaración anual

Las tres piezas que la pregunta señala faltan, y la primera y la segunda no son solo omisiones: la especificación actual puede dar por cumplido lo extemporáneo y por incumplido lo correcto.

**Día 17.** El 113-E, párrafo cuarto (renglón 3098), y el 113-G, fracción VI (renglón 3166), obligan a calcular y pagar a más tardar el día 17 del mes siguiente. El comentario cita el párrafo cuarto. `PagoMensualConforme` solo pide `estatus = pagado` y que lo declarado sea igual a `isr-mensual-a-pagar`. `pagado` está documentado como «el pago mensual se presentó». Un pago del día 18 cumple el tipo. No hay calendario ni días inhábiles (CFF art. 12). `DESIGN.md` lo dice. La regla 3.13.7, párrafo primero, repite el día 17 y remite a la regla 2.8.3.1; la 3.13.6 permite cumplir en la ADSC si el domicilio está en una zona rural sin internet. Nada de eso está en el modelo.

**Retención de 1.25 %.** El 113-J (renglón 3194) obliga a la persona moral que pague a quien está en esta Sección a retener 1.25 % del pago, sin IVA, y a enterarlo a más tardar el día 17 del mes siguiente. El párrafo segundo manda considerar esa retención en el pago mensual de la persona física. La regla 3.13.13 permite que el CFDI del propio contribuyente haga constar la retención; la 3.13.14 fija el entero en la declaración R14, también el día 17. El código no resta la retención. Como `declarado` tiene que ser idéntico al impuesto bruto ajustado, una declaración que reste 1.25 % —que es lo que el párrafo segundo pide— no habita `PagoMensualConforme`.

La tasa de 1.25 % es mayor que 1.00 % y que 1.10 %, y menor que 1.50 %, 2.00 % y 2.50 %. Solo se retiene sobre pagos de personas morales. En los dos primeros tramos, si una parte relevante del ingreso viene de personas morales, el crédito supera el impuesto del mes y hay saldo a favor. La regla 3.13.34 prevé su devolución. Ver la bandera 8.

**Declaración anual.** El 113-F (renglón 3133) obliga a presentarla en abril, sobre los ingresos del párrafo primero del 113-E amparados por CFDI efectivamente cobrados, sin IVA y sin deducciones, con la tabla anual. Del resultado se restan los pagos mensuales y, en su caso, lo retenido conforme al 113-J (renglón 3145). El 113-G, fracción VII, repite la obligación (renglón 3170). El 113-E, párrafo cuarto, también la menciona. El código no tiene tabla anual, abril, ni acreditamiento.

La regla 3.13.7, párrafo tercero (`rmf_3_13_clean.txt`, renglones 133–137), dice que el pago mensual será definitivo y releva de la anual «únicamente por los ingresos que correspondan al Régimen Simplificado de Confianza». No releva la anual de salarios o intereses (la regla 3.13.8 pide calcular aparte el impuesto de los Capítulos I y VI). Los copropietarios de las reglas 3.13.20 y 3.13.21 pueden optar por presentar la anual (renglones 141–147). Tratar el mensual como definitivo es una facilidad de la RMF, no el texto de los arts. 113-E, 113-F y 113-G. El modelo se parece a la facilidad y no a la ley, sin decirlo.

El 113-I, párrafo primero, saca del régimen a quien no presenta la anual. Quien sigue la regla 3.13.7 y no la presenta queda, en una lectura literal de la ley, en el supuesto de salida. Esa fricción no está modelada ni bandeada.

## 2. Las once banderas

Las citas de `graph/flags.json` localizan frases reales. Las líneas que revisé coinciden con el corpus. El desacuerdo está en la calificación. La RMF 2026 entra en vigor el 1 de enero de 2026 y está vigente hasta el 31 de diciembre de 2026 (transitorio Primero, `RMF2026_DOF_281225.txt`, renglones 36773–36774). Una regla de 2026 y un párrafo que nace el 1 de enero de 2027 no están vigentes el mismo día. Las cuatro resoluciones de modificaciones del corpus no contienen la cadena `3.13`; la afirmación del escrito de PRODECON, de que esas reglas no fueron modificadas, se sostiene en estos archivos.

### Bandera 1. Versión del límite. Observación real de vigencia

Tipo `version_temporal_del_limite`. No es contradicción entre normas simultáneas. La nota lo dice, y es correcta.

Citas comprobadas: decreto 2021, renglón 258 («tres millones quinientos mil pesos») y renglón 269 («Hasta 3,500,000.00 2.50%»); consolidado, renglón 3090 («cinco millones de pesos»), renglón 3109 («Hasta 5,000,000.00 2.50%») y renglón 3127 (un millón, agropecuario); decreto 2026, renglón 618 («entrará en vigor el 1 de enero de 2027»). El DOF trae el mismo transitorio único.

La severidad «alta» se justifica como riesgo de usar el consolidado en 2026, sobre todo con `"status": "vigente"` en el JSON. No se justifica como conflicto de normas en vigor. Falta en el título, aunque está en una cita, que el párrafo noveno agropecuario también cambia (900,000 a 1,000,000) y que cambian el párrafo séptimo, la frase de pagos definitivos del párrafo tercero, el 113-H fracción II y el último renglón de la tabla anual.

### Bandera 2. Cifras de la RMF. Prospectiva, bien acotada

Tipo `desfase_rmf_2027`. En 2026 las cifras coinciden con la ley.

- Regla 3.13.4, renglones 57–58 del texto limpio: no se consideran, para el monto de $3’500,000.00, ciertos ingresos distintos de la actividad empresarial.
- Regla 3.13.10, renglón 217: exención hasta $900,000.00 y opción de no presentar mensual ni anual.
- Regla 3.13.11, renglón 231: al exceder $900,000.00 se paga desde ese mes.

La nota («consistente con el texto vigente en 2026») es correcta. El desfase aparece solo si la RMF 2027 repite las cifras. La bandera está bien redactada en ese condicional. El tope de personas morales (regla 3.13.27, 35 millones; art. 206, que el decreto sube a cincuenta millones) queda fuera del piloto de personas físicas.

### Bandera 3. Cancelación del CFDI global. Inconsistencia real, con delegación y con el CFF

Tipo `contradiccion_ley_regla`. El texto está en vigor hoy: el 113-G fracción V, párrafo segundo, es el mismo en el decreto de 2021 (renglón 298) y en el consolidado (renglón 3162).

La ley dice que el comprobante global «sólo podrá ser cancelado en el mes en que se emitió», y enseguida faculta al SAT para establecer, por reglas, «la forma y los medios» de esa cancelación. La regla 3.13.29 (renglones 530–534) permite cancelarlo a más tardar el último día de abril del ejercicio siguiente, y se funda en el 113-G y en el CFF art. 29-A, párrafo cuarto.

Ese párrafo cuarto (`articles/CFF/29-A.json`, unidad `p4`, renglón 1402 del CFF) permite cancelar a más tardar en el mes en que deba presentarse la declaración anual del ejercicio en que se expidió el comprobante, con aceptación del receptor. Para esta Sección, ese mes es abril (113-F). La regla sigue al CFF y se aparta del «sólo» de la LISR. La delegación de «forma y medios» no menciona el plazo; el adverbio «sólo» sí lo cierra. Es una facilidad a favor del contribuyente y, a la vez, una contradicción de un plazo especial por una regla que prefiere el plazo general del CFF. Discutible queda si «forma y medios» alcanza al plazo, y si el CFDI global —sin receptor que acepte— justifica un trato distinto del 29-A. No es un falso positivo.

Hay un cruce con la bandera 4: si la regla 3.13.7 releva de la anual, «el mes en que se deba presentar la declaración anual» del 29-A pierde el referente que la regla 3.13.29 da por sentado al fijar abril.

### Bandera 4. Relevación de la declaración anual. Inconsistencia real, dicha de más

Tipo `regla_releva_obligacion_legal`. Ley: 113-F, párrafo primero (renglón 3133), y 113-G fracción VII (renglón 3170); también el 113-E, párrafo cuarto (renglón 3098). Regla 3.13.7, párrafo tercero (renglones 133–137): el pago mensual «será definitivo, por lo que quedarán relevados de presentar la declaración anual».

La tensión es real: una regla dispensa una obligación que la ley enuncia tres veces. La cita de la bandera corta antes de «únicamente por los ingresos que correspondan al Régimen Simplificado de Confianza». Tampoco dice que los copropietarios de las reglas 3.13.20 y 3.13.21 pueden presentar la anual. El título trata la relevación como si fuera total.

El 113-I, párrafo primero, convierte la omisión de la anual en causa de salida. Quien obedece la regla puede estar incumpliendo ese párrafo. Conviene que la bandera lo diga. La jerarquía (la regla no deroga la ley) queda para el revisor humano; el texto sí choca.

### Bandera 5. Base agropecuaria. Discutible; como contradicción, cita incompleta

Tipo `regla_modifica_base`. La cita legal es el decreto 2021, renglón 278: al exceder el monto exento «se deberá pagar el impuesto conforme al Título IV, Capítulo II, Sección IV de esta Ley». La frase siguiente, que la cita no incluye, es «en los términos que se determine mediante reglas de carácter general». El texto de 2027 (renglón 3127 y decreto, renglón 178) conserva esa delegación y solo cambia 900,000 por un millón.

La regla 3.13.11 (renglones 230–234) manda pagar únicamente por el excedente de $900,000.00, y cita el art. 113-E, párrafo noveno, y el art. 25 fracción II de la Ley de Ingresos de la Federación. Esa ley no está en el corpus. La diferencia de base es real (todo el ingreso en la tabla de la Sección, frente a solo el excedente). La propia ley remite los términos a reglas. Con la cláusula omitida, esto no queda como contradicción demostrada. El artículo y el escrito de PRODECON son aquí más cuidadosos que `flags.json`.

### Bandera 6. Pagos definitivos. Tensión prospectiva, no simultánea, y más estrecha de lo que dice el título

Tipo `contradiccion_ley_regla_2027`. El consolidado, renglón 3095, añade: «y los pagos efectuados en los meses transcurridos se considerarán pagos definitivos». Esa oración no está en el párrafo tercero de 2021 (renglón 260). La regla 3.13.5, fracción II (renglones 96–106), regula a «los contribuyentes que no consideren como definitivos los pagos efectuados» en el RESICO, y les permite recalcular con la tarifa del art. 106 desde el inicio del ejercicio, acreditando lo ya pagado en la Sección. La fracción I es el camino en el que esos pagos sí se consideran definitivos.

Si la RMF 2027 repite la fracción II, choca con la oración nueva. La RMF 2026 no estará vigente ese día. El título presenta la colisión como si la regla de 2026 y la ley de 2027 coincidieran en el tiempo.

Además, la oración nueva está en la cláusula «a partir del mes siguiente a la fecha en que tales ingresos excedan la referida cantidad». El sujeto gramatical del exceso es el ingreso, no el incumplimiento del 113-G ni el supuesto del 113-I. Leerla como «al salir del régimen, siempre», que es como la leen el artículo y el hilo, es una ampliación. La regla 3.13.5 sí cubre cualquier supuesto de salida. El choque seguro, si la regla se repite, es el de la fracción II frente al exceso de ingresos. El resto es discutible.

### Bandera 7. Diferimiento de e.firma y buzón. Diferimiento real; el calendario del escrito se invierte

Tipo `regla_difiere_obligacion_legal`. Ley: 113-G fracción II, en vigor desde 2022 (consolidado, renglón 3154; decreto 2021, renglón 294). Transitorio Décimo Quinto de la RMF 2026 (`RMF2026_DOF_281225.txt`, renglones 36903–36906): para efectos de esa fracción y de las reglas 3.13.32 y 3.13.33, buzón habilitado y e.firma «serán aplicables a partir del 1o. de enero de 2027». En `RMF2026_raw.txt` el encabezado queda partido («Décimo» / «Quinto.»); el extracto del DOF los junta. La atribución al Décimo Quinto es correcta.

Durante 2026 la regla pospone una obligación que la ley ya impone. El 1 de enero de 2027 se acaba el diferimiento. Las reglas 3.13.32 y 3.13.33, si se repiten, siguen dando dos meses a quien se inscribe, reanuda o actualiza. Decir que «desde 2027 la obligación es exigible», como hace el escrito, suena a que el deber nace en 2027. El deber legal existe desde 2022; lo que nace en 2027 es el fin de la facilidad. La bandera, en su título, está mejor orientada que el escrito.

### Bandera 8. Retención de 1.25 % frente a 1.00 % y 1.10 %. Observación estructural

Tipo `inconsistencia_numerica_estructural`. La nota niega que sea contradicción lógica. De acuerdo.

113-J, renglón 3194: 1.25 % sobre pagos de personas morales, sin IVA. Tabla mensual de 2021, renglones 265–266: 1.00 % hasta 25,000.00 y 1.10 % hasta 50,000.00. Las mismas tasas siguen en 2027. La regla 3.13.34 (renglones 597–599) permite pedir la devolución del saldo a favor manifestado en la declaración mensual definitiva.

La comparación de tasas es cierta. El saldo a favor no es automático: no hay retención si quien paga es una persona física, y la base de la retención (pagos de morales) no es idéntica a la base del impuesto (CFDI cobrados de la actividad). En los tramos de 1.50 % o más, 1.25 % no excede la tasa. La severidad «baja» y el tipo informativo son los que corresponden.

### Bandera 9. Patrón de los tramos. Observación, no inconsistencia

Tipo `patron_numerico`, severidad info. Los tramos mensuales bajos son el anual entre doce:

- 300,000 / 12 = 25,000.00
- 600,000 / 12 = 50,000.00
- 1,000,000 / 12 = 83,333.33…, asentado como 83,333.33
- 2,500,000 / 12 = 208,333.33…, asentado como 208,333.33

El último tramo mensual de 2027 es 5,000,000.00 y no 416,666.67. En 2026 el último es 3,500,000.00 y no 291,666.67. La bandera solo documenta el consolidado. El patrón vale igual para el texto en vigor.

«La tabla no da tasa sobre el tope» se entiende como «por encima del tope». Sobre el tope inclusivo sí hay tasa: 2.50 %. Conviene precisar la frase. No es un error de la tabla ni un falso positivo del linter, si se lee como nota de estructura. Doce meses a 83,333.33 suman 999,999.96, detalle que la bandera no menciona y que importa junto con la 4.

### Bandera 10. Decreto del 13-11-2026. Falso positivo

Tipo `decreto_reformador_incompleto`. El título dice que el artículo Primero anuncia reforma de los párrafos primero, tercero y quinto, de la tabla mensual y de los párrafos séptimo y noveno del 113-E, y que «esos párrafos aparecen como "..." en el cuerpo». La cita de apoyo es el renglón 163 del archivo de Diputados, cuyo texto es `...`. La nota añade que puede ser omisión de transcripción y que no se revisó el DOF.

El renglón 163 es el párrafo segundo, que el artículo Primero no reforma. Los puntos suspensivos son la técnica ordinaria para el texto que no cambia. En el mismo archivo, y en el DOF, el texto reformado está escrito completo:

| Anuncio del artículo Primero | En el cuerpo del decreto (archivo de Diputados) | En el DOF 13/11/2026 |
|---|---|---|
| Párrafo primero | Renglón 162, completo, «cinco millones de pesos» | El mismo párrafo, completo |
| Párrafo tercero | Renglón 164, completo, cinco millones y pagos definitivos | El mismo párrafo, completo |
| Párrafo quinto, prosa | Renglones 165–166, `...` | Igual, puntos suspensivos |
| Tabla mensual | Renglones 167–173, incluida «Hasta 5,000,000.00 2.50%» | Tabla completa, mismo último renglón |
| Párrafo séptimo | Renglón 176, completo | El mismo párrafo, completo |
| Párrafo noveno | Renglón 178, completo, «un millón de pesos» | El mismo párrafo, completo |

La prosa del párrafo quinto es idéntica en el decreto de 2021 (renglón 262) y en el consolidado (renglón 3100). El consolidado marca «Tabla reformada DOF 13-11-2026» (renglón 3110) y no marca «Párrafo reformado» en el quinto. El artículo Primero nombra el párrafo quinto junto con la tabla; el cuerpo deja la prosa en puntos suspensivos y publica la tabla nueva. Es una fórmula un poco redundante, no una transcripción mutilada. El 113-F recibe el mismo trato («Artículo 113-F. ...» y, enseguida, la tabla anual completa) y nadie lo marcó como omisión.

Publicar esta bandera como hallazgo de un decreto incompleto, o como posible error de Diputados, es incorrecto. El DOF y la transcripción coinciden, y el texto operativo (cinco millones, tabla, reingreso, un millón) está en ambos.

### Bandera 11. Erratas de la RMF. La coma es real; la otra cita es discutible

Tipo `errata_referencia`.

La coma está en el DOF. Transitorio Décimo Séptimo (`RMF2026_DOF_281225.txt`, renglones 36919–36929; en el raw, renglón 55786): la lista de reglas de la RMF 2021 que siguen aplicando quienes permanecen en el RIF incluye `3,13.18.` entre `3.13.17.` y `3.13.19.`. Es un error tipográfico del texto publicado, o al menos de las dos extracciones locales del PDF. El escrito lo describe bien.

La segunda cita es la regla 3.13.30 (texto limpio, renglones 541–546): «Para los efectos de los artículos 113-E, tercer párrafo y 113-I, segundo párrafo», cuando la autoridad suspende por no haber emitido comprobantes ni presentado pago mensual, y permite reanudar con la regla 3.13.2. La nota de la bandera dice que la suspensión está en el 113-I, párrafo segundo, y que el 113-E, párrafo tercero, trata de la salida.

Las dos cosas son ciertas, y la cita doble no es por eso una errata. No presentar pagos mensuales es el supuesto «relativo a las declaraciones» del párrafo primero del 113-I, que el párrafo tercero del 113-E convierte en salida. No emitir comprobantes y no presentar pagos es el terreno del párrafo segundo del 113-I (suspensión), que además exige la falta de la anual, requisito que la regla no repite. Citar el 113-E párrafo tercero para un procedimiento de reanudación es impreciso; también es entendible, porque la suspensión y la salida se enciman. Yo la dejaría como referencia discutible, no como errata al lado de la coma.

## 3. Corrección técnica en Muro

Se corrió Muro 0.27.1:

- `muro check muro/hechos.muro` termina en 0: «All terms check. Evidence never becomes a run.»
- `muro check muro/resico_113E.muro` termina en 1. El checker lista cada `param` (desde `Persona` en el renglón 19 hasta `hechos-del-periodo` en el 228) con el mensaje de que lo suministra un archivo que importa a este. `DESIGN.md` describe exactamente ese mensaje.

Los modos se usan con la disciplina que el diseño anuncia, en los sitios donde hay una proposición cerrada:

- `spec`: `Elegible-113E` y `PagoMensualConforme` son tipos de ecuaciones. No calculan.
- `evidence`: `elegible-fisica`, las pruebas `refl` de la tabla y las dos pruebas coinductivas de la historia de juguete.
- `run`: tasas, ajuste, elegibilidad booleana, suma del párrafo sexto, salida.
- `param`: `Persona` y `Periodo` como `spec Type`, más 14 hechos. El conteo de `DESIGN.md` es exacto.
- `ν`: `Stream`, `Historia`, `CumplimientoMensual` y `CumplimientoPeriodos`. El cuerpo de cada una es un producto, que es la restricción que `DESIGN.md` registra.

`×` se usa como producto en `PagoMensualConforme`. La multiplicación va por `mulc`. El Elixir emitido solo trae definiciones `run`; las pruebas no aparecen. El comentario del archivo dice «Evidence never becomes a run», y el checker imprime la misma frase. Eso garantiza que el ejecutable no fabrica la prueba de su propia especificación. No garantiza que la especificación sea la ley.

Desajustes de modo y de nombre:

- `puede-optar-113E-p6` es `run` y devuelve un número. El nombre es el de un predicado jurídico.
- `sale-de-resico-113E-p3` es `run` booleano, sin `spec` gemela ni prueba. La elegibilidad sí tiene las dos capas.
- `ν Historia` y su evidencia `historia` despliegan cualquier flujo. No añaden contenido del 113-E. La obligación está en `CumplimientoMensual`.
- La obligación coinductiva no termina. La ley sí: doce meses, salida, suspensión, muerte de la actividad. El flujo infinito es una idealización, y el propio diseño admite que no lograron probar una historia arbitraria (el error `cannot convert a ≁ let (a, b) = uncons ps in a` no lo reproduje; la limitación que describen es coherente con un `Stream` afín).

### Qué prueban los `refl`, y qué dice DESIGN

Las pruebas de frontera de la tabla sí reducen la función a un literal. Si la tasa estuviera mal, `refl` fallaría. Recalculadas, coinciden:

| Prueba | Ingreso | Resultado fijado | Comprobado |
|---|---|---|---|
| `tabla-25000` | 25,000.00 | 250.00 a pagar | 1.00 % exacto, resto 0 |
| `tabla-25000-01` | 25,000.01, sin ajustar | 275.00 (27,500 centavos) | 1.10 %; el excedente de 0.011 centavo se trunca |
| `tabla-50000` | 50,000.00 | 550.00 | 1.10 % exacto |
| `tabla-83333-33` y `-ajustado` | 83,333.33 | 1,249.99 y luego 1,250.00 | 1,249.99995 truncado a 99 centavos, que suben |
| `tabla-208333-33-ajustado` | 208,333.33 | 4,167.00 | 4,166.66; 66 centavos suben |
| `tabla-tope` | 3,500,000.00 | 87,500.00 | 2.50 % exacto |
| `tabla-fuera` | 3,500,000.01 | `fuera` | por encima del último `lei` |
| `ajuste-50`, `ajuste-51` | 123.50 y 123.51 | 123.00 y 124.00 | el ajustador aislado, no un impuesto que caiga en .50 o .51 |

`DESIGN.md`, sección 4, pone en la tabla de ejecución el ingreso de 208,333.34 pesos (20,833,334 centavos): sin ajustar 5,208.33, a pagar 5,208.00. La aritmética es correcta (cae en 2.50 %; 520,833.35 centavos truncados a 520,833; 33 centavos bajan a 5,208.00). Esa fila no tiene `refl`. La frase «las mismas cifras están probadas dentro del libro» con la lista `tabla-25000`, `tabla-83333-33-ajustado`, `tabla-tope`, `tabla-fuera`, `ajuste-50`, `ajuste-51` no cubre 208,333.34 ni el caso de 83,333.33 en la columna «sin ajustar» de esa tabla de diseño (ese sí está en `tabla-83333-33`). El checker confirma los literales que sí se escribieron. No confirma la fila que solo se atribuye a una ejecución de Elixir, que aquí no se repitió.

`elegible-fisica` reduce `puede-optar-113E fisica ≡ true` para el juguete (persona física, 1,200,000.00 en el ejercicio anterior, sin exclusiones, sin inicio de actividades). No hay prueba de que la moral quede fuera, ni de socio, ni del tope exacto de elegibilidad, ni de la salida, ni del párrafo sexto, ni de un impuesto cuyo centavo fraccionario caiga entre 50 y 51. El resultado `false` para la moral se sigue del código (`es-persona-fisica` devuelve falso y la conjunción lo arrastra). No está en `evidence`. `DESIGN.md` lo presenta como resultado de ejecutar.

`cumplimiento-historia` y `cumplimiento-historia-cola` no someten la tabla a un segundo cálculo. `declarado-del-periodo` está definido como `isr-mensual-a-pagar (ingresos-del-periodo p)`, y la prueba es `refl` de esa ecuación. Es verdadera por construcción mientras la definición no cambie. El flujo es enero de 2026 (25,000.00) y, desde febrero (50,000.01), el mismo mes repetido para siempre. Febrero cae en 1.50 % y el impuesto truncado es 750.00 exactos (75,000.015 centavos → 75,000); tampoco es un caso de ajuste. La prueba muestra que el checker acepta una coinducción sobre ese juguete. No muestra que un contribuyente real haya cumplido el 113-E.

`estatus-pagado` cuantifica sobre todo `Periodo` y ambas ramas devuelven `pagado`. Tampoco puede fallar con los hechos actuales.

El artículo de difusión dice que los dos archivos pasan `muro check`. Pasa el que importa al otro. El archivo de la norma, solo, sale con código 1. `DESIGN.md` lo dice con la precisión que el artículo pierde.

## 4. Borradores de difusión

El tono de los tres es medido: hablan de inconsistencias formales, reconocen facilidades a favor del contribuyente y no piden derogarlas. El escrito pide a PRODECON que valore, y distingue lo informativo. Esa cautela es la correcta. Los excesos están en el alcance de algunas frases y en citas cortadas.

### `difusion/articulo.md`

- «Las dos normas están vigentes y regulan lo mismo», sobre el CFDI global, es cierto en diciembre de 2026. La regla cita el CFF 29-A además del 113-G. El artículo sí menciona el parecido con el 29-A. Bien.
- El hallazgo 2 cita la relevación de la anual y omite «únicamente por los ingresos» del RESICO y la opción de los copropietarios. «Una regla dispensa una obligación legal» es cierto para la anual de esta Sección; suena a dispensa universal.
- El hallazgo 3, agropecuario, sí dice que la ley delega en reglas y que la LIF art. 25 fracción II no está en el corpus. Mejor que la bandera 5.
- El hallazgo 4 presenta el desfase de 3,500,000 y 900,000 como condicional («si la RMF 2027 repite»). Correcto, y urgente en el sentido de calendario: la RMF suele publicarse a fin de diciembre y hoy es 8 de diciembre. «Hoy son correctas» se sostiene con la RMF vigente y con la ausencia de esas reglas en las cuatro modificaciones.
- El hallazgo 5 afirma que, con la ley de 2027, la opción de la regla 3.13.5 fracción II «pierde sustento». La regla de 2026 no convive con esa oración: la RMF muere el 31 de diciembre de 2026. La oración, además, va unida al exceso de ingresos. El escrito de PRODECON lo condiciona («si se reproduce»). El artículo no.
- «El grafo produjo 11 hallazgos». El grafo tiene 208 nodos y 469 aristas (lo confirmé en `graph.json`). Las banderas las arma `scripts/flags_manual.py` con fragmentos buscados a propósito, no un detector que haya listado solo contradicciones. Varias no son contradicciones (1, 2, 8, 9, y la 10 es un falso positivo). El artículo lo matiza para el 1.25 %. El párrafo inicial sigue llamando «inconsistencias» al conjunto.
- «Los dos archivos pasan `muro check`». Ver la sección 3.
- Las cifras de Lexifina (302,443 secciones, 1.2 millones de referencias, 2.2 millones de reglas, el tuit del 6 de diciembre de 2026) no están en este repo. No las verifiqué. No deben presentarse como hallazgo de este piloto.

### `difusion/hilo_x.md`

El post 3 advierte que no se trata de «el SAT viola la ley». El 4 y el 5 resumen bien las banderas 3 y 4, con el mismo recorte de la 4. El 6 dice que las reglas 3.13.4, 3.13.10 y 3.13.11 «traen escritos $3’500,000.00 y $900,000.00». La 3.13.4 trae 3,500,000; la 3.13.10 y la 3.13.11 traen 900,000. Leído como que cada una trae las dos cifras, es falso. El 7 repite que desde 2027 el 113-E párrafo tercero considera definitivos los pagos, frente a la regla 3.13.5, sin el condicional de la RMF 2027 ni el límite gramatical de la oración. En ocho posts el matiz cabe en una línea, y aquí cambia el sentido.

### `difusion/escrito_prodecon.md`

Es el borrador más preciso. Las peticiones piden actualizar cifras o remitir al monto legal, revisar la fracción II de la 3.13.5 y precisar el fundamento de las facilidades sin pedir que se quiten. El fundamento orgánico cuadra con el texto vigente: art. 5 fracción X (proponer al SAT modificaciones normativas internas), fracción XI (problemas sistémicos), fracción XVI (proponer a la Comisión de Hacienda de Diputados), y el párrafo que sigue a las fracciones (las quejas, reclamaciones o sugerencias no son recurso ni medio de defensa). La última reforma de esa ley, DOF 11-05-2022, coincide con la ficha de Diputados. El escrito no es, por su texto, un recurso. Falta llenar fecha, nombre, RFC y domicilio; está marcado como plantilla.

Aun así:

- El hallazgo 1 atribuye bien cada cifra a su regla. Mejor que el hilo.
- El hallazgo 2 condiciona la pérdida de sustento a que la fracción II se reproduzca. Bien. Sigue leyendo la oración de pagos definitivos como regla general de la salida.
- El hallazgo 3 pide precisar el fundamento del plazo de cancelación. La regla 3.13.29 ya cita el CFF 29-A, párrafo cuarto, y el 113-G. Lo que hace falta es reconciliar el «sólo» de la LISR con ese fundamento, no sugerir que la regla no cita ninguno.
- El hallazgo 4 corta la cita en «quedarán relevados de presentar la declaración anual», sin el «únicamente».
- El hallazgo 5 se somete a valoración y menciona la LIF. Correcto.
- El hallazgo 6 dice que desde 2027 la obligación de e.firma y buzón es exigible. Durante 2026 la ley ya la exige y el Décimo Quinto la difiere; en 2027 termina el diferimiento. Las reglas 3.13.32 y 3.13.33 dan dos meses a quien entra. Conviene reescribir esa frase.
- El hallazgo 7 (1.25 %) está marcado como informativo. Correcto, con el matiz de que la retención es solo de personas morales.
- El hallazgo 8 (la coma) es menor y real. No incluye la cita discutible de la regla 3.13.30. En un escrito a PRODECON, dejarla fuera es prudente.
- No incluye la bandera 10. También es prudente: esa bandera no debe salir de este repo en un escrito.

## 5. Correcciones, por prioridad

### Crítico

1. Retirar o reescribir la bandera 10. El renglón 163 es el párrafo segundo, no reformado. El DOF del 13 de noviembre de 2026 publica completos el párrafo primero (cinco millones), el tercero (cinco millones y pagos definitivos), la tabla mensual hasta 5,000,000.00 al 2.50 %, el séptimo y el noveno (un millón). No es un error de transcripción de Diputados.
2. No usar `PagoMensualConforme` ni `isr-mensual-a-pagar` como juicio de cumplimiento. Falta restar la retención del 113-J, párrafo segundo, antes del ajuste de pago; falta el día 17 (113-E párrafo cuarto y 113-G fracción VI); falta la declaración anual del 113-F. Tal como está, un pago neto correcto no cumple el tipo, y un pago del día 18 sí.
3. Sacar a `puede-optar-113E-p6` del nombre de una decisión, o terminar la decisión: comparar la suma con el tope, exigir persona física y las exclusiones del párrafo octavo, e incorporarla a `Elegible-113E`. Hoy, quien tiene ingresos de los Capítulos I y VI queda fuera del predicado principal.
4. En el artículo y en el hilo, no afirmar que la fracción II de la regla 3.13.5 ya perdió sustento. La RMF 2026 rige hasta el 31 de diciembre de 2026. La oración nueva del 113-E está en la cláusula del exceso de ingresos y entra en vigor el 1 de enero de 2027.

### Importante

5. Corregir la cita del CFF: el ajuste de centavos es el párrafo décimo del art. 20. El séptimo es el de los medios de pago (el propio artículo y la regla 2.1.18).
6. Junto a la interpretación de truncar al centavo, poner un caso en que cambia el peso. Ingreso de 50.50 pesos al 1.00 %: impuesto exacto de 50.5 centavos; el código ajusta a 0.00 pesos. El caso 83,333.33 no detecta esa diferencia. Añadir el art. 20 a `articles/CFF/`.
7. Declarar, en la elegibilidad, lo que el booleano no ve: 113-H, 113-I párrafo tercero, párrafo noveno agropecuario (900,000 en 2026; 1,000,000 desde 2027), reglas 3.13.3, 3.13.4 y 3.13.9. La 3.13.9 es una bandera que el linter no emitió: una regla exceptúa socios a los que el 113-E párrafo octavo fracción I cierra la puerta.
8. Acotar `supuesto-113I` al párrafo primero del 113-I, y separar la consecuencia «a partir del mes siguiente» del mero booleano de salida.
9. Completar la bandera 4 con el inciso «únicamente por los ingresos» del RESICO, la opción de las reglas 3.13.20 y 3.13.21, y el choque con el 113-I párrafo primero.
10. En la bandera 5, citar la delegación a reglas que sigue a la frase reproducida, y no llamarla contradicción mientras la LIF art. 25 fracción II no esté en el corpus.
11. En la bandera 6 y en los borradores, marcar la colisión como prospectiva y limitada a la oración del exceso de ingresos.
12. Reescribir en el escrito la frase sobre e.firma y buzón: el Décimo Quinto difiere durante 2026 un deber del 113-G fracción II que existe desde 2022; el 1 de enero de 2027 termina ese diferimiento. Las reglas 3.13.32 y 3.13.33 dan dos meses.
13. Ajustar `DESIGN.md`: la fila de 208,333.34 no está entre los `refl`; el resultado `false` de la persona moral no es una `evidence`; el reingreso de 2026 permite volver a quien salió por rebasar el tope. El artículo no debe decir que `resico_113E.muro` pasa `muro check` por sí solo.
14. Añadir pruebas que puedan fallar: tope exacto de elegibilidad (3,500,000.00 sí, un centavo más no), persona moral, una exclusión del párrafo octavo, la suma del párrafo sexto comparada con el límite, y un impuesto con fracción de centavo entre 50 y 51.

### Menor

15. Renombrar `percibe-ingresos-art-94-fr-III-VI` para que se lea III, IV, V y VI.
16. En la bandera 9, decir «por encima del tope» y anotar que en 2026 el último tramo mensual también es el tope anual (3,500,000.00), no el anual entre doce.
17. En la bandera 8, limitar el saldo a favor a pagos de personas morales y a los tramos de 1.00 % y 1.10 %.
18. En la bandera 11, dejar la coma `3,13.18.` como errata del Décimo Séptimo y bajar la cita de la regla 3.13.30 a «referencia imprecisa».
19. En el JSON, no marcar `status: "vigente"` el texto que rige desde el 1 de enero de 2027 sin una vigencia que el lector tenga que abrir.
20. En el hilo, separar $3,500,000.00 (regla 3.13.4) de $900,000.00 (reglas 3.13.10 y 3.13.11).
21. Tratar las cifras de Lexifina como antecedente externo, no como hecho verificado en este repositorio.
22. `addi` al subir el peso en `ajustar-por-resto` no usa el camino con desborde de `sumar`. Irrelevante para montos de ISR; inconsistente con el cuidado del resto de la aritmética.

No modifiqué ningún otro archivo. No hay commit ni push.
