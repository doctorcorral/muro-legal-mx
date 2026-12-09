# Revisión externa de v1.0 (tag `v1.0`)

Revisión del piloto RESICO de personas físicas en el tag `v1.0` (commit `9c697ca`, 9 de diciembre de 2026). Texto de contraste: LISR arts. 113-E a 113-J vigentes en 2026 (decreto DOF 12-11-2021, en `corpus/reformas/LISR_ref07_12nov21.txt` y en `articles/LISR/*.json`, campo `version_2022_2026`), CFF arts. 12 y 20 (`articles/CFF/12.json`, `articles/CFF/20.json`, `corpus/doc_txt/CFF.txt`), reglas 3.13 de la RMF 2026 (`corpus/rmf/rmf_3_13_clean.txt`) y, fuera del corpus, el art. 25, fracción II, de la Ley de Ingresos de la Federación para 2026 (DOF 7-11-2025). No se reabre `review/REVISION_GROK_XHIGH.md`: esa revisión está aplicada. Aquí se comprueba que esos arreglos se sostienen y se busca lo que quedó.

Método. Lectura del código contra el texto. `muro check muro/hechos.muro` con el binario oficial Muro 0.27.8 (`muro-0.27.8-linux-x86_64`, SHA-256 `2e89d9a8c449dc7e158ddb47974fbd6d56f660cb3c9fce90f0a1e4e187631b3e`): sale 0, «All terms check. Evidence never becomes a run.» `python3 scripts/verificar_citas.py --md`: 50 fragmentos en los libros y 36 en `DESIGN.md`, 0 sin encontrar. Mutaciones solo en copias bajo `/tmp/muro-mut`. El calendario de 2026 se recalculó con las fechas del art. 12, párrafo primero. El bug de `muro emit` descrito en murolang/muro#435 no es hallazgo de este repositorio.

Clasificación de cada hallazgo: **error**, **omisión**, **decisión discutible** o **estilo**. La ley y la RMF se mantienen separadas; la LIF, que es ley anual, se señala cuando el repositorio la trata como si no existiera.

## 1. Fidelidad jurídica

### 1.1 Lo que cuadra con el texto de 2026

Estos puntos se comprobaron contra el decreto de 2021 y, donde importa el límite, con una mutación que el checker rechaza.

- **113-E p1 y p2.** «No hubieran excedido» y «no excederán» son inclusivos. `cumple-limite-113E-p1` usa `lei` (`muro/resico_113E.muro:144-148`). Bajar el límite un centavo (`350000000` → `349999999`) hace caer `elegible-en-tope`, `salario-tope-por-p6`, `h-reanuda-tope-elegible`, `r-exceso-vuelve` y `p2-inicia-tope-elegible` (`cannot convert false ≁ true`).
- **113-E p3, «excedan».** Es estricto: en el tope no hay salida (`no-sale-en-tope`) y un centavo arriba sí. La misma mutación invierte `no-sale-en-tope` (`true ≁ false`).
- **113-E p5, tabla de 2026.** Tramos en centavos 2,500,000 / 5,000,000 / 8,333,333 / 20,833,333 / 350,000,000, tasas 100, 110, 150, 200 y 250 puntos base, «hasta» inclusivo, tasa sobre el monto del tramo y no marginal. Bajar el primer tope un centavo hace caer `tabla-25000` (`U64#27500 ≁ U64#25000`). Por encima de 3,500,000.00 la tabla no define tasa: `fuera` es lo que el texto da.
- **113-E p8 y 113-H.** Cada fracción excluye por sí sola. La fracción I está partida en socio y en parte relacionada (art. 90), que es lo que permite que la regla 3.13.9 exceptúe solo el primero. La fracción II del 113-H solo corre si hay reanudación, y «no hayan excedido» es inclusivo.
- **113-E p7 (2026).** La veda por incumplimiento no tiene vuelta; el retorno tras exceso exige tope inclusivo y estar al corriente; si hay ambos antecedentes gana la veda. El texto lo dice en ese orden («en ningún caso» / «tratándose de aquellos que hayan excedido»).
- **113-E p9, montos.** 900,000.00 no excede; 900,000.01 sí. Bajar el exento un centavo hace caer `a-exenta-en-limite` y `b-hasta-limite`.
- **113-J p2 en el pago ordinario.** La retención «será considerado en el pago mensual». Restarla antes del ajuste del CFF art. 20, párrafo décimo, es la lectura que corresponde a «para efectuar su pago». `ajuste-sobre-neto` (83,333.33 con retención de 999.48 → 251.00) fija el orden. El párrafo décimo está bien citado: en `articles/CFF/20.json` el ajuste de centavos es `p10` (línea 744 del CFF) y el séptimo párrafo es el de medios de pago (el propio artículo remite a él en la línea 748).
- **CFF art. 20, centavos enteros.** De 1 a 50, a la unidad anterior; de 51 a 99, a la superior; 0 no está en el texto y queda en el peso. `ajuste-50`, `ajuste-51` y `ajuste-resto-0` lo fijan. El truncado de la fracción de centavo sigue siendo interpretación abierta, ya declarada, y el ejemplo de 50.50 pesos al 1.00 % (50.5 centavos → 50 → 0.00 pesos) es aritméticamente correcto.
- **Día 17 como fecha determinada**, no como plazo de 17 días hábiles. Sección 4.
- **Separación de vigencias.** El libro Muro usa 3,500,000 y 900,000. El decreto DOF 13-11-2026 (transitorio único, línea 618: «entrará en vigor el 1 de enero de 2027») sube esos montos, reescribe el p7, añade la oración de pagos definitivos en el p3 y cambia la fracción II del 113-H. La tabla de `DESIGN.md`, sección 3, coincide con el cuerpo del decreto (líneas 162, 164, 169-173, 176, 178 y 193).

### 1.2 Hallazgos

**H1. Error. `PagoMensualConforme` cobra la tabla a quien el 113-E p9 exenta.**

El p9 de 2026 dice que la persona física que se dedica exclusivamente a actividades agrícolas, ganaderas, silvícolas o pesqueras y cuyos ingresos del ejercicio «no excedan de novecientos mil pesos efectivamente cobrados, no pagarán el impuesto sobre la renta por los ingresos provenientes de dichas actividades» (`articles/LISR/113-E.json`, `version_2022_2026`, p9). `exento-113E-p9` (`muro/resico_113E.muro:277-280`) reproduce ese predicado.

`PagoMensualConforme` (`muro/resico_113E.muro:616-620`) exige que lo declarado sea `isr-mensual-a-pagar-neto` de los `ingresos` del mes. El comentario de `HechosMes` (`:456`) define esos ingresos como CFDI efectivamente cobrados, sin IVA: es la base del p5, no la base ya exenta. Con ingresos agropecuarios de 100,000.00 pesos la tabla da 1.10 % sobre todo el monto. Una declaración en ceros, que es el impuesto del p9, no habita la spec.

`DESIGN.md:141` advierte que, para quien excede el exento, el pago que corresponde es `isr-mensual-agropecuario-3-13-11` y que la spec «no distingue al agropecuario». La frase cubre al que excede. No dice que, para quien no excede, el impuesto legal es cero y la spec lo rechaza. Los dos predicados están en el alcance cerrado de la sección 0 y se contradicen si se componen.

**H2. Error. El pago agropecuario que el diseño llama «el que corresponde» no resta el 113-J.**

El 113-J p2 (`articles/LISR/113-J.json:19`): «El impuesto retenido en los términos de este artículo será considerado en el pago mensual que deban presentar las personas físicas.» El pago ordinario sí resta (`isr-mensual-a-pagar-neto`, `:441-447`). `isr-mensual-agropecuario-3-13-11` (`:701-705`) aplica `isr-mensual-a-pagar` a la base excedente: tabla y ajuste, sin parámetro de retención.

La regla 3.13.26 releva de la retención de 1.25 % solo cuando el ingreso está exento en el p9 (`corpus/rmf/rmf_3_13_clean.txt:486-495`). Quien ya excedió 900,000 no está en ese relevo: la persona moral retiene, y el pago mensual tiene que considerar esa retención. Ejemplo dentro de los números que el propio libro fija. Previos 890,000.00 y mes de 20,000.00, todo pagado por una persona moral: la base excedente es 10,000.00 y el ISR al 1.00 % es 100.00 (`b-cruza-isr`, `muro/hechos.muro:1490`). La retención es 1.25 % de 20,000.00 = 250.00. El pago del mes es 0.00 y hay saldo de 150.00. La función devuelve 100.00. `DESIGN.md:141` presenta esa función como el pago mensual que corresponde.

**H3. Omisión. La exclusividad del p10 que se publica no es la de 2026: faltan las reglas 3.13.24 y 3.13.25, y no están en la lista de fuera de alcance.**

El p10 (`articles/LISR/113-E.json`, `version_2022_2026`, p10): el 100 % es «cuando el total de sus ingresos representan el 100% por estas actividades». `se-dedica-exclusivamente-113E-p10` (`muro/resico_113E.muro:273-275`) es igualdad de centavos. Eso es fiel a la ley sola.

La regla 3.13.24, «para los efectos del artículo 113-E, último párrafo» (`corpus/rmf/rmf_3_13_clean.txt:462-469`), mantiene el 100 % «sin incluir los ingresos por las enajenaciones de activos fijos o activos fijos y terrenos, de su propiedad que hubiesen estado afectos a su actividad», y saca esa enajenación de la exención del p9. La regla 3.13.25 (`:476-479`) permite aplicar los párrafos noveno y décimo a quien además obtiene ingresos del art. 93, fracción IV (jubilaciones y pensiones; `articles/LISR/93.json`, fracción IV). Con el predicado del código, la venta del activo o la pensión rompen el 100 % y, en el segundo caso, también «únicamente». En 2026 la regla dice lo contrario.

La sección 0 de `DESIGN.md:32-38` enumera las reglas que se dejan fuera (3.13.4, 3.13.3 p2, 3.13.9 p3, 3.13.10). No menciona 3.13.24 ni 3.13.25. El bloque RMF sí modela la 3.13.9, que exceptúa otro predicado del mismo artículo. El criterio de «si la regla cambia un predicado ya codificado, va en el bloque o en la lista» no se aplicó aquí. `README.md:11` repite la lista corta.

**H4. Error de jerarquía, y afirmación que no puede publicarse como abierta.** La base «solo el excedente» es ley en 2026, no solo regla.

El 113-E p9 remite los términos del pago a reglas. La regla 3.13.11 (`corpus/rmf/rmf_3_13_clean.txt:230-234`) dice pagar, desde el mes en que se exceda, únicamente por el excedente amparado por CFDI cobrado en ese mes. El código pone ese cálculo en el bloque «RMF 2026 (reglas, no ley)» (`muro/resico_113E.muro:640` y `:675-706`). `DESIGN.md:156-166` dice que la regla «fija la base que la ley delega».

La Ley de Ingresos de la Federación para el Ejercicio Fiscal de 2026, art. 25, fracción II (DOF 7-11-2025; no está en `corpus/`), dispone:

> Para los efectos del artículo 113-E, noveno párrafo, de la Ley del Impuesto sobre la Renta, las personas físicas que se dediquen exclusivamente a las actividades agrícolas, ganaderas, silvícolas o pesqueras, que tributen conforme a la Sección IV del Capítulo II del Título IV de la Ley del Impuesto sobre la Renta, cuyos ingresos en el ejercicio excedan de 900 mil pesos efectivamente cobrados, deben pagar el impuesto sobre la renta conforme a dicha Sección únicamente por el monto que exceda de dicho límite.

Eso es ley, vigente del 1 de enero al 31 de diciembre de 2026. La base «únicamente por el monto que exceda» no la inventa la regla. La regla añade el corte mensual y el CFDI del mes, que la LIF no detalla. El rótulo «no ley» es falso para el principio de base. La aritmética de `base-mensual-agropecuaria-3-13-11` (0 hasta el límite inclusive, solo el excedente en el mes que cruza, el mes entero cuando lo previo ya está en el límite o arriba) coincide con esa ley y con la regla. El error es de jerarquía y de lo que se va a publicar: la bandera 5, el hallazgo 3 del artículo y el hallazgo 5 del escrito dejan el punto abierto «hasta revisar la LIF». Leída, la LIF cierra la base y elimina la contradicción que la bandera se cuidaba de no afirmar.

La LIF 2026 no pasa a 2027: es ley anual. El 113-E p9 de 2027 sube el exento a un millón y sigue delegando los términos a reglas, sin escribir «únicamente por el excedente». Si la LIF 2027 o la RMF 2027 no repiten la base, el problema de 2027 no es solo la cifra de 900,000 en la regla 3.13.11.

El tramo de la tabla (H12) sigue siendo una lectura. La LIF dice «conforme a dicha Sección únicamente por el monto que exceda»: lo natural es aplicar la sección al monto que se grava. No es la única lectura gramatical posible.

**H5. Error. La disyunción del p3 es inclusiva y `causa-salida-113E-p3` la vuelve excluyente.**

El p3 sale del régimen si los ingresos exceden, o se incumple el 113-G, o se actualiza el 113-I en lo relativo a las declaraciones. `sale-de-resico-113E-p3` es verdadero si hay cualquiera (`muro/resico_113E.muro:313-319`). `causa-salida-113E-p3` (`:301-311`) devuelve una sola causa, y el exceso gana: si el ingreso ya pasó el tope, no se leen el 113-G ni el 113-I. El momento queda en «mes siguiente», que es la frase pegada al exceso, y el incumplimiento desaparece.

Eso importa porque el p7 de 2026 veda el retorno «por el incumplimiento de sus obligaciones fiscales» y abre un retorno distinto para quien solo excedió. Quien salió por las dos causas está en la veda. El modelo solo lo ve si alguien enciende a mano `salio-antes-por-incumplimiento`, que no se deriva de `causa-salida`. No hay persona de prueba con las dos causas a la vez. No está en la sección 2.2.

**H6. Error. Si ningún día de la ventana cierra el plazo, `ultimo-dia-del-plazo-113E-p4` devuelve 37 igual.**

El último brazo (`muro/resico_113E.muro:595-597`) devuelve 37 tanto si `cierra-plazo` es verdadero en 37 como si es falso. El comentario (`:525-526`) lo dice: si los 21 días fueran inhábiles, devolvería 37. En una copia, con enero de 2026 marcado inhábil en todo `d`, el checker reduce el último día a 37: `c-enero-17` falla con `U64#37 ≁ U64#17`, y `c-enero-18-no` falla con `true ≁ false` (el día 18, inhábil, cuenta como dentro de plazo). El parámetro `es-dia-inhabil-cff-12` está documentado para incluir oficinas cerradas del párrafo quinto (`:81`). Un cierre largo, que el propio tipo admite, produce un plazo que no es hábil y un pago que la spec da por oportuno.

Con solo el párrafo primero el máximo seguido de inhábiles es de tres días (festivo en viernes más fin de semana, o fin de semana más lunes festivo). En ese calendario el fallo no se dispara. No está en la sección 0 ni en la 2.2; solo en el comentario.

**H7. Omisión. El 113-I p1 se recibe ya decidido.**

El párrafo (`articles/LISR/113-I.json`, p1) saca de la sección a quien omite tres o más pagos mensuales en un año de calendario, consecutivos o no, o no presenta la anual. El código (`muro/resico_113E.muro:55-58` y `:308-309`) guarda el resultado en `supuesto-113I-p1`. El flujo `CumplimientoMensual` tiene `estatus` pagado u omitido y no cuenta omisiones. La anual está, con razón, fuera de alcance; el conteo mensual no. La sección 0 dice que se modela la causa. No dice que «tres o más» queda fuera del modelo.

**H8. Omisión. La cita del p6 que pasa el verificador se come las palabras que hacen dudosa la suma.**

El comentario (`muro/resico_113E.muro:165-168`) cita el p6 con puntos suspensivos y salta «por las actividades mencionadas». El texto íntegro (`articles/LISR/113-E.json`, `version_2022_2026`, p6, línea 271 del decreto) es: «el total de los ingresos obtenidos en el ejercicio inmediato anterior por las actividades mencionadas, en su conjunto». `scripts/verificar_citas.py:34-37` parte la cita en los puntos suspensivos y acepta cada fragmento. Una cita puede pasar y haber omitido el sintagma que obliga a interpretar. La sección 2 del diseño sí discute la suma; el comentario que se presenta como texto de la ley no.

**H9. Decisión implícita. No hay invariante entre «únicamente» y los montos.**

La ruta del p1 (`:156-160`) no ve `ingresos-capitulos-I-VI-ejercicio-anterior-centavos`. Si `realiza-unicamente-actividades-113E-p1` llega en verdadero y aun así hay salarios, el tope del p1 se aplica sin sumarlos y la ruta del p6 ni se necesita. `DESIGN.md:133` dice que no se distingue la base de los capítulos I y VI. No dice que los dos booleanos de «únicamente» pueden contradecir las cifras. En las 34 personas de juguete el caso no ocurre: quien tiene salario tiene el booleano del p1 en falso. Un uso con hechos reales no tiene esa red.

**H10. Decisión discutible, menor. El saldo a favor vive en el bloque de la ley.**

`saldo-a-favor-mensual` (`muro/resico_113E.muro:431-439`) está antes del bloque RMF. La diferencia aritmética es correcta. El derecho a pedirla es la regla 3.13.34, que el comentario cita y que no es ley. El CFF art. 20 ajusta el pago, no el saldo: un neto de 50 centavos baja a 0 y no se convierte en saldo. Eso es defendible. Conviene que la función no parezca consecuencia del 113-J solo.

**H11. Estilo. `redondeo-lectura-alternativa` no calcula la lectura alternativa.**

`muro/hechos.muro:1322-1324` prueba `ajustar-cff-20 (toU64 51) ≡ valor (toU64 100)`. Es el mismo ajuste de 51 centavos que `ajuste-51`, aislado. No parte de 50.5 centavos, que `U64` no representa. `DESIGN.md:212` atribuye a esa prueba el resultado de 1.00 peso para el caso de 50.50 pesos. El caso de 50.50 sí está en `redondeo-sin-ajustar` y `redondeo-a-pagar-0`, del lado de la interpretación actual.

## 2. Plazo del día 17, CFF art. 12 y el calendario

El 113-E p4 y el 113-G, fracción VI, fijan «a más tardar el día 17 del mes inmediato posterior». Eso es fecha determinada. El art. 12, párrafo tercero (`articles/CFF/12.json:25`): «En los plazos establecidos por períodos y aquéllos en que se señale una fecha determinada para su extinción se computarán todos los días.» El código no cuenta 17 días hábiles. Cuenta días naturales desde el último día del periodo, de modo que `d = 17` es siempre el día 17 del mes siguiente, con cualquier longitud de mes, incluido febrero. Eso es correcto.

El párrafo quinto (`articles/CFF/12.json:37`) prorroga hasta el siguiente día hábil si en esa fecha la oficina está cerrada en horario normal o el día es inhábil, y también «cuando sea viernes el último día del plazo en que se deba realizar el pago de contribuciones, ante las instituciones de crédito autorizadas.» `cierra-plazo` (`muro/resico_113E.muro:529-531`) exige día hábil y, si `banco` es verdadero, que no sea viernes. `cumple-plazo-113E-p4` acepta cualquier `d` menor o igual a ese día (`caber`). «A más tardar» incluye el pago anterior, también el del propio mes (`d = 0`). La prueba de febrero, pagado en `d = 10`, hace que un cambio de `<=` a igualdad tumbe `en-plazo`. Afirmar que el 19 de mayo de 2026 cumple es rechazado (`c-abril-19-no`: `false ≁ true`).

Lecturas que se sostienen:

- Sábado, domingo y las fechas del párrafo primero son los días inhábiles del párrafo quinto. El artículo no define «inhábil» en una línea, y esa identificación es la que el párrafo sexto supone al hablar de habilitar días inhábiles. No está escrita como decisión en la sección 2.2; debería estarlo, y es la lectura correcta.
- El párrafo segundo declara hábiles, para declaraciones y pago de contribuciones, los días de vacaciones generales de las autoridades fiscales. El generador no las marca (`scripts/gen_calendario.py:5-6`). Correcto para este plazo.
- El viernes solo corre si el pago es ante institución de crédito. `banco` es un hecho del pago, no del calendario. Las pruebas de marzo de 2026 (el 17 de abril cae en viernes) cubren los dos lados: con banco, lunes 20; sin banco, el 17. Lo recalculé: 17 de abril de 2026 es viernes.
- Aplicar otra vez la prórroga si el día al que se llegó es viernes es la lectura más fiel de «cuando sea viernes el último día del plazo»: después de la primera prórroga, ese viernes es el último día. `DESIGN.md:151` la declara. En 2026 no se actualiza para ningún mes del RESICO: ningún día 17 es festivo de los listados en el párrafo primero, y ninguno cae en jueves inhábil seguido de viernes. La mutación que limita el viernes a `d = 17` pasa `muro check` completo. La lectura está declarada y no está probada.

Calendario real de 2026, día 17 del mes siguiente (recalculado; inhábil = fin de semana o fecha del párrafo primero):

| Periodo | Día 17 | Qué hace el art. 12 |
|---|---|---|
| Enero | martes 17 de febrero | vence ese día |
| Febrero | martes 17 de marzo | vence ese día; el lunes 16 es festivo y no corre el 17 |
| Marzo | viernes 17 de abril | sin banco, el 17; con banco, lunes 20 |
| Abril | domingo 17 de mayo | lunes 18 |
| Mayo | miércoles 17 de junio | vence ese día |
| Junio | viernes 17 de julio | igual que marzo |
| Julio | lunes 17 de agosto | vence ese día |
| Agosto | jueves 17 de septiembre | vence ese día; el miércoles 16 es festivo y no corre el 17 |
| Septiembre | sábado 17 de octubre | lunes 19 |
| Octubre | martes 17 de noviembre | vence ese día; el lunes 16 es festivo y no corre el 17 |
| Noviembre | jueves 17 de diciembre | vence ese día |
| Diciembre | domingo 17 de enero de 2027 | lunes 18 |

Los cinco periodos del libro (enero, febrero, marzo, abril, septiembre) tienen el día de la semana que el generador anota (`muro/hechos.muro:1194-1198`). 1 de mayo y 5 de mayo de 2026 caen en la ventana de marzo (`d = 31` y `d = 35`) y la búsqueda se detiene el 20, así que no deciden ningún plazo probado. Quitar esos festivos de la copia deja el checker en 0. La lista de festivos es correcta y, para el RESICO de 2026, inerte: el plazo del día 17 solo se mueve por fin de semana o por viernes ante banco (marzo, junio y, el 17 de enero de 2027, el domingo). Diciembre de 2026 no está entre los cinco periodos. El mecanismo lo cubre si se inyecta; no hay prueba.

El 1 de diciembre sexenal no toca 2026. El párrafo sexto («no alterará el cálculo de plazos») y el séptimo (fuerza mayor) están declarados fuera. Correcto.

## 3. Decisiones de lectura e interpretaciones abiertas

Las tres interpretaciones que `DESIGN.md:42-46` deja abiertas, y las de la sección 2.2:

1. **Truncado al centavo antes del CFF 20.** Sigue abierta y puede cambiar el peso. El art. 20 considera las fracciones del peso al determinar y ajusta al pagar cantidades ya expresadas en centavos enteros («de 1 hasta 50», «de 51 a 99»). El hueco es la fracción de centavo. Truncar hacia cero es una convención, no el texto. Está declarada, con el caso que la delata. Publicarla como interpretación, no como ley, es lo correcto. H11: la prueba que lleva el nombre de la lectura alternativa no la calcula.

2. **Párrafo sexto.** El código suma ingresos de la actividad e ingresos de los capítulos I y VI, exige persona física, pasa por el p8, el 113-H y el p7, y devuelve falso si se inician actividades (`muro/resico_113E.muro:171-179`). Es defendible, y es más fiel que leer «actividades mencionadas» como solo los capítulos I y VI: «en su conjunto» y la regla 3.13.4, que aplica el mismo monto de 3,500,000 a los párrafos primero, segundo y sexto y solo excluye ingresos de artículos tasados (`corpus/rmf/rmf_3_13_clean.txt:57-62`), presuponen un tope común, no un tope que ignore la actividad. `DESIGN.md:99` dice que no es consecuencia del texto. Conviene matizar: no se sigue del sintagma aislado, y sí del párrafo leído con la regla que el propio piloto deja fuera de modelo a propósito. Quien inicia actividades y además tiene salario no entra: el p2 habla de «el párrafo anterior» (el primero, con «únicamente») y el p6 exige ejercicio inmediato anterior. Excluirlo es la lectura más pegada al texto. Sigue bien marcada como interpretación porque el p6 no escribe la negativa.

3. **Tramo de la regla 3.13.11.** Elegir el tramo por la base excedente (`:698-705`) es la lectura más natural de «conforme a dicha Sección únicamente por el monto que exceda» (LIF) y de «únicamente por los ingresos obtenidos que excedan» (regla). Si el tramo saliera del ingreso bruto del mes, 890,000 previos más un mes de 35,000 darían base de 25,000 al 1.00 % (250 pesos) o, con la tasa del mes (1.10 %), 275 pesos. Ningún `refl` usa un mes que cruce de tramo. La mutación que aplica `tasa-pb` al mes y el impuesto a la base pasa el checker entero, incluidos `b-cruza-isr` y `b-ya-excedido-isr`. La interpretación está declarada. Las pruebas no la fijan. H12.

Otras decisiones de la sección 2.2:

- **Inclusivo / estricto.** Se sostiene en todos los límites que el código nombra. La mutación del tope y la del exento agropecuario lo confirman.
- **p7, incumplimiento = 113-G o 113-I p1.** Defendible: el p3 separa esas dos causas del exceso, y el p7 reparte la veda y el retorno sobre esa misma pareja. Un incumplimiento ajeno al 113-G y al 113-I (otro impuesto, por ejemplo) quedaría en el booleano solo si quien carga el hecho lo decide así. Está declarado como lectura, no calculado.
- **«Ingresos obtenidos» del p7 distintos de los «propios de la actividad».** El texto usa las dos fórmulas. Dos parámetros es lo fiel.
- **113-H y p7 también en la ruta del p6.** El 113-H obliga a «quienes opten» por la sección. El p6 dice que también podrán aplicar la sección, no que se salten sus requisitos. Correcto.
- **p8 también en la ruta del p6.** El encabezado del p8 habla de «las personas físicas a que se refiere el primer párrafo». Aplicarlo a quien entra solo por el p6 es una lectura, no está en la lista de la sección 2.2, y es la correcta: el p6 no deroga las fracciones, y la regla 3.13.9 tampoco las limita a la ruta del p1. Conviene declararla en 2.2. No es un error.
- **Fracción II del 113-H solo con reanudación.** El texto de 2026 trae la coma: «En el caso de reanudación de actividades, que en el ejercicio inmediato anterior…». El de 2027 mueve la coma («actividades que,») y cambia el monto. La condición no cambia. El código hace lo que las dos redacciones dicen.
- **p10, total 0 es exclusivo.** Igualdad 0 = 0. El porcentaje no está definido. La sección 2.2 lo declara. Es una decisión menor y no tiene prueba. H3 la vuelve secundaria: la regla 3.13.24 ya no usa la igualdad desnuda.
- **3.13.9, párrafo segundo, como condición.** «Deberán presentar» la aclaración «a fin de optar». Sin ella la excepción no opera. Es la lectura más fiel, y `rmf-3139-sin-aclaracion` la fija. Las cuatro fracciones (remanente, art. 79-XIII, cooperativas del art. 74, uniones de crédito) están comprimidas en `en-supuesto-regla-3-13-9`. Es el mismo patrón que el art. 90: el hecho llega resuelto. Conviene decirlo junto a la regla, no solo en el nombre del parámetro.
- **Prórroga repetida del viernes.** Sección 2. Defendible, sin caso en 2026, sin prueba.

**H12. Omisión de prueba (importante).** Tres lecturas que el diseño presenta como fijadas por `refl` no lo están. Se comprobó por mutación, en copia:

| Mutación | Qué debía detectar | Resultado de `muro check` |
|---|---|---|
| Límite de elegibilidad un centavo abajo | inclusivo del p1, p6, p7, 113-H y salida | rechazo |
| `moral` como persona física | `moral-no-elegible` | rechazo (`true ≁ false`) |
| Primer tramo de la tabla un centavo abajo | «hasta» inclusivo | rechazo (`27500 ≁ 25000`) |
| Exento agropecuario un centavo abajo | «no excedan» inclusivo | rechazo |
| `c-abril-19-no` afirmado en verdadero | negativo del plazo | rechazo (`false ≁ true`) |
| Rama «previo ≥ 900,000 → mes entero» sustituida por el excedente `t − límite` | el caso «ya excedido» | **acepta** |
| Viernes solo si `d = 17` | prórroga repetida | **acepta** |
| Festivos de mayo borrados del calendario de marzo | párrafo primero del art. 12 | **acepta** |
| Tasa del 1.00 % cambiada al 1.10 %, y actualizados solo los literales que citan esa tasa | historia, `declarado-igual-tabla`, `estatus-pagado`, coinducción | **aceptan** |
| Tramo agropecuario tomado del mes, impuesto sobre la base | interpretación abierta 3 | **acepta** |

`b-ya-excedido` (`muro/hechos.muro:1493-1495`) usa previos de 900,000.00 exactos. En ese punto el mes entero y el excedente son el mismo número (30,000.00). El comentario lo llama «ya excedido». Con «excedan», 900,000.00 todavía no excede: el mes es el que cruza, y gravar el mes entero coincide con gravar el excedente. No hay prueba con previos de 900,000.01, que es el caso en que las dos fórmulas se separan (el mes entero, o el excedente acumulado, que regrava el centavo anterior).

## 4. Afirmaciones publicables

Veredicto: **se sostiene**, **se cae** o **hay que matizar**. La redacción corregida va solo cuando hace falta. Las cifras de Lexifina que el artículo atribuye a un anuncio ajeno y marca como no verificadas no se reabren: el propio texto ya no las da por hallazgo de este piloto.

| # | Dónde | Afirmación | Veredicto | Texto que la sostiene o la corrige | Redacción |
|---|---|---|---|---|---|
| 1 | `README.md:3-7` | El piloto es el RESICO de personas físicas, texto vigente en 2026, verificado con Muro 0.27.8. | Se sostiene | Decreto 12-11-2021; esta revisión reprodujo `muro check` en 0.27.8. | |
| 2 | `README.md:7` | `verificar_citas.py --md` comprueba las citas. | Hay que matizar | El script encuentra fragmentos (`scripts/verificar_citas.py:34-37`). H8: el p6 citado con «…» omite «por las actividades mencionadas». | «Comprueba que cada fragmento entre comillas aparece en el corpus. No impide que los puntos suspensivos se coman el sintagma que hay que interpretar.» |
| 3 | `README.md:11` | Alcance modelado: elegibilidad, salida, 113-I p3, agropecuario, pago mensual, plazo y reglas 3.13.3 p1, 3.13.9 y 3.13.11. | Se sostiene | Es el inventario del archivo. No dice que esos predicados compongan un pago único. | |
| 4 | `README.md:13` | La lista de fuera de alcance es la del cierre. | Hay que matizar | Faltan 3.13.24, 3.13.25, 3.13.26 y la LIF 2026 art. 25-II. H3, H4, H2. | Añadir esas cuatro, o modelarlas en el bloque que corresponda. |
| 5 | `README.md:15` | Tres interpretaciones abiertas, en el mismo grado. | Hay que matizar | El truncado sigue abierto. El p6 es la lectura más fiel, con la salvedad del H8. El tramo agropecuario es la lectura natural de la LIF y no está probado (H12). | Separar: truncado, abierto; p6, lectura preferible ya articulada; tramo, preferible y sin prueba que lo distinga. |
| 6 | `README.md:19-20` | 34 personas, cinco periodos, 127 pruebas; 12 banderas, 11 activas y la 10 retirada. El grafo de 208 nodos y 469 aristas está en `DESIGN.md:243` y en el artículo. | Se sostiene | Conteo de esta revisión: 34 personas, 127 `evidence`, `graph.json` con 208 nodos y 469 aristas, `flags.json` con 12 entradas. | |
| 7 | `README.md:26` | Las banderas no son todas contradicciones. | Se sostiene | El propio `flags.json` lo dice en los tipos. | |
| 8 | `DESIGN.md:145` | «No exceda» es inclusivo y «excedan» es estricto. | Se sostiene | Decreto, p1, p3, p6, p7, p9 y 113-H fr. II. Mutaciones del §3. | |
| 9 | `DESIGN.md:109` | Truncar al centavo puede cambiar el peso (50.50 al 1 % → 0.00, y la otra lectura → 1.00). | Se sostiene | CFF art. 20 p10, línea 744: fracciones del peso al determinar; ajuste de 1 a 50 y de 51 a 99 al pagar. El ejemplo es correcto. | |
| 10 | `DESIGN.md:98-99` | La suma del p6 y la exclusión de quien inicia son lectura, no consecuencia del texto. | Hay que matizar | P6, decreto línea 271, y regla 3.13.4, líneas 57-62 del texto limpio: el monto de 3,500,000 vale para los párrafos primero, segundo y sexto. | «No se sigue de “actividades mencionadas” leído solo. Es la lectura que hace coherente el p6 con la regla 3.13.4, que este libro no modela.» |
| 11 | `DESIGN.md:146` y `:148` | La veda del p7 gana si hay ambos antecedentes; el 113-H y el p7 valen en la ruta del p6. | Se sostiene | P7, decreto línea 272; 113-H, «quienes opten». | |
| 12 | `DESIGN.md:150` | El 100 % es igualdad de centavos; con total 0 hay exclusividad. | Hay que matizar | P10, decreto línea 279. Regla 3.13.24, líneas 462-469: se restan las enajenaciones de activos fijos afectos. | «Igualdad, como lectura de la ley sola. En 2026 la regla 3.13.24 quita del denominador la venta del activo afecto. El caso 0 = 0 no está probado.» |
| 13 | `DESIGN.md:151` | Si el día prorrogado es viernes y el pago es ante banco, se prorroga otra vez. | Hay que matizar | CFF 12 p5: «cuando sea viernes el último día del plazo». La frase da para esa lectura. En 2026 no hay mes del RESICO en ese supuesto, y ninguna prueba lo fija (H12). | Conservar la lectura y añadir: «no ocurre en los doce meses de 2026 y el checker no la distingue de aplicar el viernes solo al día 17». |
| 14 | `DESIGN.md:153` y `:46` | El tramo de la 3.13.11 es una lectura abierta, y si se eligiera por el mes el resultado cambiaría. | Hay que matizar | LIF 2026 art. 25-II y regla 3.13.11: se paga por el excedente, conforme a la sección. La frase condicional es verdadera y los `refl` publicados no son un mes que cruce tramos (H12). | «Lectura preferible. Los casos `b-cruza-isr` y `b-ya-excedido-isr` caen en el mismo tramo si la tasa se toma del mes o de la base.» |
| 15 | `DESIGN.md:154` | La aclaración SOC_ACC_3.13.9 es condición para optar. | Se sostiene | Regla 3.13.9 p2 (`rmf_3_13_clean.txt:198-203`): «deberán presentar un caso de aclaración … a fin de optar». | |
| 16 | `DESIGN.md:156-166` y `muro/resico_113E.muro:640` | La base del excedente la fija la regla; el bloque es «reglas, no ley». | Se cae | LIF 2026 art. 25-II, citada en el H4. La LISR delega; no es la única ley. | «El principio “solo el excedente” está en la LIF 2026, art. 25, fracción II. La regla 3.13.11 fija el corte mensual y el CFDI del mes. No es una facilidad huérfana de ley.» |
| 17 | `DESIGN.md:174-184` | Tabla de diferencias 2026 / 2027. | Se sostiene | Decreto 13-11-2026, líneas 162, 164, 169-176, 178, 193 y 618. | |
| 18 | `DESIGN.md:184` | La RMF 2026 rige hasta el 31-12-2026; el choque con 2027 solo si la RMF 2027 repite las reglas. | Hay que matizar | Transitorio Primero, `RMF2026_DOF_281225.txt:36773-36774`. La LIF 2026 también muere con el año, y es la que ordena la base del excedente. | Añadir: «y si la LIF 2027 no repite el art. 25, fracción II, la base “solo el excedente” deja de tener ley el 1-ene-2027, porque el 113-E p9 de 2027 sigue sin escribirla». |
| 19 | `DESIGN.md:235` | `declarado-igual-tabla` y `estatus-pagado` no pueden fallar con estos hechos; la coinducción es de juguete. | Se sostiene | Definiciones en `muro/hechos.muro:1248-1252` y `:1264-1268`. La mutación de tasa lo confirma: la historia sigue en pie cuando los literales de la tabla ya no. | |
| 20 | `DESIGN.md:226` | `b-ya-excedido` fija «ya excedido, el mes entero (330.00)». | Se cae | Regla 3.13.11: «cuyos ingresos en el ejercicio excedan de $900,000.00». Previos de 900,000.00 exactos no han excedido. El 330.00 coincide con gravar el excedente del mes que cruza. | «900,000.00 previos más 30,000.00: el mes cruza y la base es el mes, que aquí es el excedente. No prueba el mes posterior al cruce (previos de 900,000.01).» |
| 21 | `DESIGN.md:212` | `redondeo-lectura-alternativa` muestra que la otra lectura de 50.50 pesos daría 1.00. | Se cae | La prueba es `ajustar-cff-20` de 51 centavos (`muro/hechos.muro:1324`), no de 50.5. | «`ajuste-51` ya muestra que 51 centavos suben a un peso. La alternativa de 50.5 centavos no cabe en `U64` y no está calculada.» |
| 22 | `DESIGN.md:109` y `muro/resico_113E.muro:374` | El ajuste de centavos es el párrafo décimo del art. 20. | Se sostiene | `corpus/doc_txt/CFF.txt:744` y la remisión interna al séptimo párrafo en la línea 748. | |
| 23 | `DESIGN.md:126-127` | El día 17 es fecha determinada; las vacaciones del SAT no corren este plazo; el calendario inyectado usa el párrafo primero. | Se sostiene | CFF 12 p2 y p3 (`articles/CFF/12.json:19` y `:25`). Calendario de la sección 2 de esta revisión. | |
| 24 | `DESIGN.md:141` | Para quien excede el exento, el pago que corresponde es la función de la 3.13.11, y la spec no distingue al agropecuario. | Hay que matizar | P9: quien no excede no paga. 113-J p2: la retención se considera en el pago. H1 y H2. | «La spec ordinaria contradice al exento (el impuesto es cero). La función de la 3.13.11 no resta el 113-J, que sigue obligado cuando el ingreso ya no está exento (regla 3.13.26, a contrario).» |
| 25 | `difusion/articulo.md:60` | CFDI global: la ley dice «sólo» en el mes de emisión; la regla 3.13.29 permite abril del ejercicio siguiente; es facilidad; «forma y medios» es discutible; el CFF 29-A p4 es el otro fundamento. | Se sostiene | 113-G fr. V, segundo párrafo; regla 3.13.29; CFF 29-A p4. Las dos normas están vigentes en 2026. | |
| 26 | `difusion/articulo.md:62` | La regla 3.13.7 releva de la anual solo por ingresos del RESICO; los copropietarios pueden presentarla; el 113-I p1 saca a quien no la presenta. | Se sostiene | `rmf_3_13_clean.txt:133-147`; 113-F p1; 113-G fr. VII; 113-I p1. | |
| 27 | `difusion/articulo.md:64` | El agropecuario que excede queda abierto porque la LIF art. 25-II no está en el corpus, y no se afirma contradicción. | Hay que matizar | La cautela de no llamar contradicción es correcta. La LIF, leída, ordena pagar solo el excedente. El punto de base ya no está abierto. | «No hay contradicción: la LIF 2026, art. 25, fracción II, ordena pagar conforme a la sección únicamente por el excedente de 900 mil, y la regla 3.13.11 detalla el mes y el CFDI. La LIF no está en el corpus de este piloto; el texto público cierra la base.» |
| 28 | `difusion/articulo.md:66` | Desde 2027 el tope es cinco millones y el exento un millón; las reglas 3.13.4, 3.13.10 y 3.13.11 traen las cifras viejas; hoy son correctas. | Se sostiene | Decreto líneas 162 y 178; reglas en `rmf_3_13_clean.txt:57-58`, `:217` y `:231`. En diciembre de 2026 esas cifras coinciden con la LISR y con la LIF. | |
| 29 | `difusion/articulo.md:68` | La oración de pagos definitivos de 2027 va con el exceso; el choque con la 3.13.5 fr. II es prospectivo. | Se sostiene | Decreto línea 164: la oración sigue a «a partir del mes siguiente a la fecha en que tales ingresos excedan la referida cantidad». RMF vigente hasta el 31-12-2026. | |
| 30 | `difusion/articulo.md:70` | El 1.25 % no es contradicción; puede generar saldo cuando el ingreso viene de personas morales; la 3.13.34 prevé la devolución. | Se sostiene | 113-J p1; tabla mensual, renglones de 1.00 % y 1.10 %. El artículo no dice que el saldo sea imposible arriba de 1.10 %. | |
| 31 | `difusion/articulo.md:74` | «El modelo está versionado por vigencia: el 113-E tiene un texto para 2022-2026 y otro desde 2027.» | Hay que matizar | El JSON guarda las dos versiones. El libro Muro es solo 2026. `DESIGN.md:186-188` llama propuesta a `resico_113E_2027.muro`, y ese archivo no existe. | «El corpus JSON guarda el texto de 2026 y el de 2027. El libro Muro de v1.0 solo formaliza 2026. El libro de 2027 está propuesto, no escrito.» |
| 32 | `difusion/articulo.md:46` y `:56` | `muro check` pasa con los hechos de ejemplo; el archivo de la norma, solo, no. 208 nodos, 469 referencias, 11 observaciones, no todas contradicciones. | Se sostiene | Reproducido. `resico_113E.muro` solo sigue en código 1 por los `param`. | |
| 33 | `difusion/hilo_x.md:13-36` | Hilo: no es «el SAT viola la ley»; CFDI; anual solo por ingresos del RESICO y choque con el 113-I; cifras separadas (3,500,000 en la 3.13.4; 900,000 en la 3.13.10 y la 3.13.11); pagos definitivos solo si la RMF 2027 repite la fracción II y solo con seguridad en el exceso. | Se sostiene | Mismos textos que las filas 25, 26, 28 y 29. El post 6 ya no atribuye las dos cifras a cada regla. | |
| 34 | `difusion/escrito_prodecon.md:21` | Las cuatro resoluciones de modificaciones no tocan las reglas 3.13 citadas. | Se sostiene | `1aRM`, `2aRM`, `3aRM` y `4aRM` en `corpus/rmf/`: ninguna contiene «3.13.». | |
| 35 | `difusion/escrito_prodecon.md:37-42` | Hallazgos 1, 2, 3, 4, 6 y 8 del escrito (cifras, pagos definitivos, CFDI, anual, e.firma, coma). | Se sostiene | Transitorio Décimo Quinto (`RMF2026_DOF_281225.txt:36906` en el extracto usado por la bandera 7); coma `3,13.18.` en la línea 36926 de ese extracto y en `RMF2026_raw.txt:55786`. El 113-G fr. II existe desde el decreto de 2021; el diferimiento termina el 1-ene-2027. | |
| 36 | `difusion/escrito_prodecon.md:41`, hallazgo 5 | La base agropecuaria se somete a valoración porque la LIF no se revisó; no se afirma contradicción. | Hay que matizar | Igual que la fila 27. La petición de no afirmar contradicción se sostiene. Dejar el fundamento sin cerrar, ya no. | Cerrar con la cita de la LIF 2026, art. 25, fracción II, y pedir que la LIF 2027 y la RMF 2027 la conserven al nuevo monto de un millón. |
| 37 | `difusion/escrito_prodecon.md:46-70` | El escrito cabe en las fracciones X, XI y XVI del art. 5 de la LOPDC, y no es recurso ni medio de defensa. | Se sostiene | `corpus/doc_txt/LOPDC.txt:178-183`, `:219-220` y `:224-228`. Última reforma DOF 11-05-2022, como dice el encabezado de ese archivo. El párrafo siguiente a las fracciones habla de quejas, reclamaciones o sugerencias. | |
| 38 | `difusion/articulo.md:66` y `escrito_prodecon.md:31` | La RMF del año siguiente «normalmente» se publica a finales de diciembre, y la de 2027 aún no ha salido. | Hay que matizar | No es una norma del corpus. Al 9-12-2026 el corpus no la contiene. No se consultó el DOF de esa fecha para descartar una publicación adelantada. | «La RMF del ejercicio siguiente se ha publicado, en años recientes, en los últimos días de diciembre. Este corpus, cerrado el 9-12-2026, no la incluye.» |
| 39 | `graph/flags.json:42-144`, bandera 1 | El límite, las tablas, el reingreso, el exento y el 113-H fr. II cambian el 1-ene-2027; no es contradicción entre normas simultáneas. | Se sostiene | Decreto, transitorio único, línea 618, y cuerpo citado en la fila 17. | |
| 40 | `graph/flags.json:151-181`, bandera 2 | 3.13.4, 3.13.10 y 3.13.11 quedarán desfasadas solo si la RMF 2027 repite las cifras. | Hay que matizar | Cierto para esas reglas. La LIF 2026 art. 25-II trae también «900 mil» y no sobrevive al cambio de ley de ingresos. | Añadir la LIF al lado de la 3.13.10 y la 3.13.11. |
| 41 | `graph/flags.json:188-236`, bandera 3 | Plazo del CFDI global: ley contra regla, con el CFF 29-A y con la duda de «forma y medios». | Se sostiene | 113-G fr. V; regla 3.13.29; CFF 29-A p4. El cruce con la bandera 4 (abril sin anual) está bien visto. | |
| 42 | `graph/flags.json:243-300`, bandera 4 | La 3.13.7 releva solo por ingresos del RESICO, y el 113-I p1 convierte la omisión de la anual en salida. | Se sostiene | Textos de la fila 26. La nota ya no presenta el relevo como total. | |
| 43 | `graph/flags.json:307-355`, bandera 5 | La diferencia de base es real y queda discutible hasta revisar la LIF; no es contradicción demostrada. | Hay que matizar | LIF 2026 art. 25-II. No es contradicción. Ya no es un punto pendiente de lectura. | «Leída la LIF 2026, art. 25, fracción II, la base del excedente es ley de vigencia anual. La regla 3.13.11 añade el mes y el CFDI. No hay contradicción con el 113-E p9, que delega los términos.» |
| 44 | `graph/flags.json:362-392`, bandera 6 | El choque de los pagos definitivos es prospectivo y seguro solo en el exceso de ingresos. | Se sostiene | Decreto línea 164, gramática de la oración, y vigencia de la RMF. | |
| 45 | `graph/flags.json:399-447`, bandera 7 | En 2026 el Décimo Quinto difiere e.firma y buzón; el deber legal existe desde 2022; el 1-ene-2027 termina el diferimiento. | Se sostiene | 113-G fr. II, decreto de 2021; transitorio Décimo Quinto de la RMF 2026. | |
| 46 | `graph/flags.json:454-493`, bandera 8 | «El saldo a favor solo puede surgir en los tramos de 1.00 % y 1.10 %.» | Se cae | 113-J: 1.25 % sobre pagos de personas morales, sin IVA. La tabla grava la base del p5. La propia nota dice que las bases no son idénticas. Si lo retenido se calcula sobre un pago mayor que la base del mes (cobro en otro mes, por ejemplo), 1.25 % puede pasar la tasa de 1.50 % o más. | «Si la base de la retención no excede la base del p5, el saldo solo aparece en los tramos de 1.00 % y 1.10 %, y solo en la parte pagada por personas morales. Si la base retenida es mayor, puede aparecer en cualquier tramo.» |
| 47 | `graph/flags.json:500-539`, bandera 9 | Los tramos bajos son el anual entre doce; el último no; por encima del tope no hay tasa; 83,333.33 × 12 = 999,999.96. | Se sostiene | 83,333.33 × 12 = 999,999.96, dentro de «Hasta 1,000,000.00» al 1.50 % en la tabla anual de 2026. Sobre el tope inclusivo sí hay 2.50 %; la nota ya lo dice. | |
| 48 | `graph/flags.json:543-620`, bandera 10 | Retirada: el decreto de 13-11-2026 no está mutilado. | Se sostiene | Cuerpo del decreto, líneas 162-178: párrafos y tabla completos; la prosa del p5 queda en puntos suspensivos porque no cambia. No debe publicarse como hallazgo. | |
| 49 | `graph/flags.json:626-658`, bandera 11 | La coma `3,13.18.` es errata; la cita de la regla 3.13.30 es referencia imprecisa, no errata. | Se sostiene | `RMF2026_raw.txt:55786` y extracto DOF línea 36926. El 113-I p2 es la suspensión; el 113-E p3 es la salida. | |
| 50 | `graph/flags.json:665-713`, bandera 12 | La 3.13.9 exceptúa socios que la fracción I no exceptúa; no alcanza a la parte relacionada; la aclaración es requisito en el modelo. | Se sostiene | Fracción I, decreto línea 274, sin remisión a reglas. Regla 3.13.9, fracciones I a IV y párrafo segundo. El modelo separa ley y regla (`rmf-3139-ley-no` junto a `rmf-3139-regla-si`). No prejuzga la validez de la facilidad. | |

**Cuenta de esta tabla: 50 afirmaciones. 31 se sostienen, 4 se caen (filas 16, 20, 21 y 46) y 15 hay que matizar (filas 2, 4, 5, 10, 12, 13, 14, 18, 24, 27, 31, 36, 38, 40 y 43).**

## 5. Corrección en Muro

Muro 0.27.8, sobre el tag, sin tocar el repositorio:

- `muro check muro/hechos.muro` termina en 0.
- `muro check muro/resico_113E.muro` termina en 1: cada `param` lo suministra quien importa. `DESIGN.md` lo dice con la precisión que el artículo ya recuperó (fila 32).
- `verificar_citas.py --md`: 50 y 36, cero faltantes. El límite del script es el H8.
- No se reemitió Elixir. El #435 sigue siendo del compilador; `igual-u64` lo esquiva y el checker pasa.

Las pruebas que sí detectan un error real están en la tabla del H12 (límite, persona moral, «hasta», exento, día 19 de mayo). Además:

- **Tautológicas, ya declaradas y confirmadas.** `estatus-pagado` (`muro/hechos.muro:1264-1265`) devuelve `pagado` en todo `Periodo`. `declarado-igual-tabla` (`:1267-1268`) compara la función consigo misma, porque `declarado-del-periodo` está definido como esa función (`:1248-1249`). `cumplimiento-historia` (`:1282-1286`) es enero de 2026 y, desde febrero, el mismo febrero pagado el día 10, repetido. No incluye marzo, abril ni septiembre. Esos tres meses viven en `en-plazo` y en los `refl` cerrados, que sí fallan si se miente el día. `DESIGN.md:234-236` lo dice. No es un hallazgo nuevo; la mutación de la tasa muestra que siguen en pie cuando la tabla ya es otra.
- **Vacías respecto de lo que su nombre promete.** `redondeo-lectura-alternativa` (H11). `b-ya-excedido` en el límite exacto (fila 20). `retencion-sobre-tabla-pago` sigue en 0 cuando el primer tramo pasa de 1.00 % a 1.10 % (la retención de 312.50 sigue arriba de 275.00); el saldo sí cambia y `retencion-sobre-tabla-saldo` cae. El pago en cero no fija el impuesto.
- **Historia infinita.** `ν CumplimientoMensual` no termina. La ley sí: doce meses, salida, muerte de la actividad. Es idealización declarada (`DESIGN.md`, sección 6). No se reporta como defecto de código.

## 6. Alcance: qué queda fuera sin decirlo

Declarado, y con razón, fuera del RESICO mensual de 2026: la anual del 113-F y su acreditamiento; el texto de 2027; calcular la base desde CFDI; la fórmula de anualización del p2 (incluida la condición de periodo menor a doce meses y el factor 365); el mes y el régimen posteriores a la salida; la suspensión del 113-I p2 como causa de salida; las reglas 3.13.4, 3.13.3 p2, 3.13.9 p3 y 3.13.10; los párrafos 4, 6 y 7 del CFF 12; la regla 2.8.3.1 y la 3.13.6; que `retenido` coincida con el cálculo del 113-J; art. 90, regímenes preferentes, 32-D y 69-B como hechos.

Queda fuera **sin estar en esa lista**, y cambia el RESICO mensual de 2026 tal como el alcance dice haberlo cerrado:

1. **Reglas 3.13.24 y 3.13.25** (H3). Deciden quién es exclusivo y, por tanto, quién paga cero.
2. **Regla 3.13.26** (H2, a contrario). Decide cuándo no hay retención de 1.25 %. El pago que excede el exento sí la tiene, y la función que el diseño llama el pago que corresponde no la resta.
3. **LIF 2026, art. 25, fracción II** (H4). No está en el corpus ni en la sección 0. Es la ley que ordena la base del excedente durante todo 2026.
4. **Composición del p9 con `PagoMensualConforme`** (H1). No es una norma externa: son dos piezas del alcance que no se hablan.
5. **Conteo del 113-I p1** (H7). El flujo mensual ya tiene el dato que la causa trata como hecho externo.
6. **Causas simultáneas del p3** (H5). El booleano de salida es fiel; la causa única no.
7. **Tope silencioso del plazo en `d = 37`** (H6). El tipo admite cierres de oficina; la función no señala que no encontró día hábil.

No hace falta, para el pago mensual del propio ISR, modelar el entero de retenciones a trabajadores del 113-G (otro día 17, de un impuesto ajeno) ni el PTU del último párrafo del 113-G (anual). Conviene no presentarlos como si estuvieran dentro.

## 7. Veredicto y prioridad

**La v1.0 no es apta para publicarse como formalización fiel y cerrada del alcance que ella declara.** El núcleo sí es fiel y sí se puede enseñar, con las reservas escritas al lado: elegibilidad del 113-E (p1, p2, p6, p7, p8 y 113-H) en los límites inclusivos y estrictos, exclusiones fracción por fracción, tabla mensual de 2026 con «hasta» inclusivo y tasa sobre el tramo, retención del 113-J restada antes del ajuste en el pago ordinario, CFF art. 20 sobre centavos enteros, y día 17 como fecha determinada con fin de semana y con viernes ante banco cuando el 17 es viernes. Eso quedó fijado por pruebas que esta revisión rompió a propósito y el checker rechazó.

No es el cierre impecable que el tag anuncia, por tres razones que cambian un resultado o una jerarquía dentro de lo que la sección 0 dice haber modelado, y por una cuarta que no puede salir en los textos públicos tal como está.

### Bloqueantes

1. **H1. Error.** `PagoMensualConforme` exige la tabla del p5 sobre ingresos que el p9, en el mismo alcance, exenta. Una declaración en ceros del exclusivo que no rebasa 900,000 no cumple la spec. `muro/resico_113E.muro:277-280` y `:616-620`; `DESIGN.md:141` solo nombra a quien excede.
2. **H2. Error.** `isr-mensual-agropecuario-3-13-11`, presentada como el pago que corresponde a quien excede, no resta el 113-J. Con los números de `b-cruza-isr`, un mes de 20,000.00 pagado por una persona moral da retención de 250.00 e ISR de 100.00: el pago legal es 0.00 y la función devuelve 100.00. `muro/resico_113E.muro:701-705`; 113-J p2; regla 3.13.26, que el relevo limita al ingreso exento.
3. **H3. Omisión.** Las reglas 3.13.24 y 3.13.25 cambian el 100 % del p10 (activos fijos afectos; pensiones del 93-IV) y no están modeladas ni declaradas fuera. `muro/resico_113E.muro:273-275`; `corpus/rmf/rmf_3_13_clean.txt:462-479`; `DESIGN.md:32-38`.
4. **H4. Error de lo que se va a publicar.** La base «solo el excedente» está en la LIF 2026, art. 25, fracción II. El bloque dice «reglas, no ley» (`muro/resico_113E.muro:640`) y la bandera 5, el artículo y el escrito dejan el punto abierto por no haber leído esa ley. La cifra del código puede quedarse; el rótulo y las frases públicas, no.

### Importantes

5. **H5. Error.** `causa-salida-113E-p3` (`:301-311`) esconde el incumplimiento cuando también hay exceso. El p7 veda el retorno por incumplimiento. Decisión no declarada en la sección 2.2.
6. **H6. Error.** Plazo fantasma en `d = 37` si la ventana no tiene día que cierre (`:595-597`). Latente con el párrafo primero solo; activo si se inyecta un cierre de oficinas, que el parámetro admite.
7. **H7. Omisión.** El 113-I p1 no cuenta tres omisiones sobre el flujo mensual (`:55-58`).
8. **H12. Omisión de prueba.** No están fijados el tramo agropecuario, el mes ya excedido (previos estrictamente arriba de 900,000), la prórroga repetida del viernes ni un festivo del párrafo primero que mueva un día 17. La afirmación de `DESIGN.md:226` de que `b-ya-excedido` prueba «ya excedido, el mes entero» se cae (fila 20).
9. **H8. Omisión.** La cita del p6 en el código salta «por las actividades mencionadas» y el verificador la da por buena.
10. **H9. Decisión implícita.** «Únicamente» no está atado a las cifras de los capítulos I y VI (`:156-160`).
11. **Regla 3.13.26** no está en la sección 0. Es el relevo de la retención que hace verdadero el H2 para el exento y falso para quien ya excedió.
12. **Filas 18, 40 y 38.** Lo que se dice de 2027 es correcto para la LISR y para la RMF, y calla que la LIF 2026 es la otra norma que muere el 31-12-2026 y la que hoy ordena la base del excedente. La frase «la RMF normalmente sale a fin de diciembre» no es norma del corpus.

### Menores

13. **H10. Decisión discutible.** `saldo-a-favor-mensual` está en el bloque de la ley; el derecho a la devolución es la regla 3.13.34 (`:431-439`).
14. **H11. Estilo.** `redondeo-lectura-alternativa` repite el ajuste de 51 centavos y `DESIGN.md:212` le atribuye el caso de 50.50 pesos (fila 21, se cae).
15. **Estilo.** Declarar en la sección 2.2 que sábado, domingo y las fechas del párrafo primero son los «días inhábiles» del párrafo quinto. La lectura es la correcta y no está escrita.
16. **Estilo.** Decir, junto a `en-supuesto-regla-3-13-9`, que las condiciones internas de las cuatro fracciones (remanente, art. 74, no percibir ingresos) llegan resueltas en el booleano.
17. **Estilo.** Probar el total 0 del p10, que la sección 2.2 ya decide.
18. **Bandera 8, fila 46.** El «solo» en los dos primeros tramos se cae si la base retenida puede ser mayor que la del p5. El artículo (`:70`) está mejor matizado que la bandera y se sostiene.

### Cuenta de la tabla

50 afirmaciones de fondo. **31 se sostienen, 4 se caen** (filas 16, 20, 21 y 46) **y 15 hay que matizar** (filas 2, 4, 5, 10, 12, 13, 14, 18, 24, 27, 31, 36, 38, 40 y 43).

Nada de esto revive la bandera 10, ni el número de párrafo del art. 20, ni la resta de la retención en el pago ordinario, ni la ruta del p6: esos puntos de la revisión anterior están bien cerrados y las mutaciones los dejan en pie.
