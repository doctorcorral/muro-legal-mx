# Un linter para la ley fiscal mexicana: lo que encontramos al formalizar el RESICO

*Ricardo Corral-Corral · Chihuahua, diciembre de 2026*

La Ley del ISR dice que el CFDI global de un contribuyente del RESICO "sólo podrá ser cancelado en el mes en que se emitió". La Resolución Miscelánea Fiscal 2026 dice que se puede cancelar hasta el último día de abril del año siguiente. Las dos normas están vigentes en 2026 y regulan lo mismo. Una herramienta de referencias cruzadas ayudó a ubicar esta diferencia entre la ley y las reglas; las citas se extrajeron por script de los textos oficiales y las verifiqué leyendo ambos.

Esto no quiere decir que el SAT viole la ley. Muchas reglas de la RMF son facilidades administrativas que benefician al contribuyente, y esta es una de ellas. Lo que muestra es otra cosa: el derecho fiscal mexicano es un sistema de normas que se citan entre sí, y una herramienta puede detectar inconsistencias formales mucho antes de que se vuelvan un problema de certeza jurídica.

## Lo que hizo Lexifina

El 6 de diciembre de 2026, Lexifina [anunció](https://x.com/lexifinadotcom/status/2129733723381706938) que formalizó el derecho federal de Estados Unidos en Lean. Según ese anuncio (cifras que cito de él, que no verifiqué y que no forman parte de mi piloto), fueron 302,443 secciones de la Constitución, el US Code y el Code of Federal Regulations, con 1.2 millones de referencias cruzadas y 2.2 millones de reglas para identificar errores lógicos, y cada uno se rastreó hasta la ley que lo introdujo. También mostraron cómo "lintear" una iniciativa antes de que llegue al Congreso, para atrapar esos errores antes de que se vuelvan ley.

Como un linter de código, no sustituye al abogado, pero señala con precisión dónde mirar.

## Un antecedente: Catala

No es la primera vez que formalizar la ley destapa errores en el software que la aplica. [Catala](https://catala-lang.org), un lenguaje creado en Inria por Denis Merigoux y colaboradores para traducir ley tributaria y de prestaciones sociales a código, lo mostró en Francia. Al formalizar las asignaciones familiares, Merigoux encontró que OpenFisca, el motor de código abierto detrás del simulador oficial mes-droits-sociaux.gouv.fr, pagaba el complemento degresivo a hogares de ultramar con un solo hijo, aunque el artículo L755-12 del Código de la Seguridad Social los excluye. Lo reportó y [se corrigió en 2020](https://github.com/openfisca/openfisca-france/pull/1428) ([artículo de Catala](https://dl.acm.org/doi/10.1145/3473582)). Después, al replicar el cálculo de las ayudas a la vivienda de la CNAF, el equipo encontró errores en los casos de prueba oficiales, entre ellos montos mal escritos en una tabla de parámetros, como 59.47 en lugar de 459.47 ([reporte](https://hal.inria.fr/hal-03869335)).

## Por qué Muro

Quise intentar lo mismo con el derecho fiscal mexicano usando [Muro](https://muro-lang.dev) ([código](https://github.com/murolang/muro)), el lenguaje que desarrollo. Dos de sus características le quedan bien a una ley fiscal.

**Spec, evidence y run por separado.** Cada definición de un archivo `.muro` es de uno de tres tipos: `spec` (qué significa algo), `evidence` (una prueba sobre un programa) o `run` (el programa que se ejecuta). En derecho la separación es natural: "es elegible para el RESICO" es una especificación, la tabla de tasas es un cálculo y la demostración de que alguien cumple es evidencia. `muro check` acepta el archivo o nombra cada definición que falla. Las pruebas se revisan al compilar y no llegan a ejecución: solo se compila lo que es `run`, por ejemplo a Elixir. Un fragmento del núcleo del verificador está demostrado en Agda.

**Coinducción de primera clase.** Las obligaciones fiscales son periódicas y no tienen fin: después de cada mes viene otro. Lo natural es modelarlas como un flujo infinito, un tipo coinductivo (`ν`), y no como una lista finita. En Muro, "cumplir con el pago mensual" se escribe como una obligación que se cumple este mes *y* sigue vigente los meses siguientes.

El extracto es literal del libro de 2026. `PagoMensualConforme` es el pago de ley más RMF 2026 (`impuesto-mensual-rmf-2026`). El pago de la ley sola es `PagoMensualConforme-Ley`.

```
-- p1: "no hubieran excedido de la cantidad de tres millones quinientos mil pesos"
def limite-ingresos-centavos : run U64 := toU64 350000000
```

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

El modelo (`resico_113E.muro`) declara como parámetros los hechos del contribuyente, así que se verifica a través de `hechos.muro`, que los suministra con datos de ejemplo: `muro check muro/hechos.muro` con Muro v0.27.8 responde "All terms check." (el archivo de la norma, solo, no pasa porque cada `param` lo suministra un archivo que lo importa). Desde la versión `v1.3` hay un libro por versión del texto: `resico_113E.muro` para el que rige en 2026 y `resico_113E_2027.muro` para el que rige desde el 1 de enero de 2027, más `vigencias.muro`, que fecha cada norma y da el veredicto por periodo.

## El piloto

Empecé por el RESICO de personas físicas, que es acotado y muy usado. El corpus:

- LISR, texto consolidado con última reforma DOF 13-11-2026 (en vigor el 1 de enero de 2027), y el decreto de 2021 que rige la Sección IV entre 2022 y 2026.
- CFF, última reforma DOF 09-04-2026.
- RMF 2026 (DOF 28-12-2025), capítulo 3.13.
- LIF para el Ejercicio Fiscal de 2026 (DOF 07-11-2025) y LIF para el Ejercicio Fiscal de 2027 (DOF 13-11-2026), artículo 25.

Con eso se construyó un grafo de 210 nodos y 469 referencias. Sobre él, un script de búsqueda dirigida (`scripts/flags_manual.py`) arma las banderas: 14 observaciones activas, de 15 entradas (la 10 está retirada), cada una con cita textual y línea de la fuente oficial. No es un inventario cerrado. No todas son contradicciones: varias son notas de vigencia o de estructura. Estos son cinco.

## Comparar solo lo que rige al mismo tiempo

La primera versión del piloto comparó la RMF 2026 con el texto de la LISR que entra en vigor en 2027. Esas dos normas nunca rigen a la vez: la RMF 2026 dice que "estará vigente hasta el 31 de diciembre de 2026", y el decreto del 13-11-2026 "entrará en vigor el 1 de enero de 2027". Una diferencia entre ellas no es una inconsistencia.

Desde `v1.3`, cada norma y cada versión de un texto llevan su fecha de inicio y de fin, tomadas de sus transitorios, y el linter solo compara normas que rigen en el mismo periodo. El veredicto es por periodo y tiene tres valores: consistente, inconsistente o indeterminado. Es indeterminado cuando falta una de las normas del periodo. Para 2027 la ley ya está publicada, pero la RMF 2027 no, así que todos los hallazgos ley/regla quedan indeterminados en 2027. Cuando la regla vigente difiere de la versión siguiente de la ley, con la que no coexiste, el linter lo anota aparte como "riesgo de arrastre": el problema aparece solo si la regla nueva repite el texto viejo.

Con ese criterio, los hallazgos 1 y 2 son tensiones entre normas vigentes en 2026, igual que el Décimo Quinto transitorio de la RMF 2026, que difiere durante 2026 la e.firma y el buzón tributario que el 113-G, fracción II, exige desde 2022. Los hallazgos 4 y 5 son riesgo de arrastre y el 3 no es contradicción.

## Cinco hallazgos

**1. Cancelación del CFDI global.** El artículo 113-G, fracción V, segundo párrafo, de la LISR dice que el comprobante global "sólo podrá ser cancelado en el mes en que se emitió". La regla 3.13.29 de la RMF 2026 permite cancelarlo "a más tardar el último día del mes de abril correspondiente al ejercicio fiscal siguiente". La regla favorece al contribuyente y se funda además en el cuarto párrafo del artículo 29-A del CFF, que permite cancelar hasta el mes de la declaración anual (con aceptación de quien recibe el comprobante); pero se aparta del «sólo» que fija la LISR. La propia ley faculta al SAT a establecer por reglas «la forma y los medios» de la cancelación; es discutible que eso alcance al plazo.

**2. La declaración anual.** El artículo 113-F dice que los contribuyentes del RESICO "están obligados a presentar su declaración anual en el mes de abril del año siguiente", y el 113-G, fracción VII, lo repite como obligación. La regla 3.13.7 considera definitivo el pago mensual, "por lo que quedarán relevados de presentar la declaración anual", pero solo "por los ingresos que correspondan al Régimen Simplificado de Confianza". Quien además obtenga ingresos de los Capítulos I y VI del Título IV sigue obligado a determinar por separado el impuesto anual de esos capítulos (regla 3.13.8). Salarios e intereses son ejemplos de esos capítulos, no su lista. Los copropietarios de las reglas 3.13.20 y 3.13.21 pueden optar por presentarla. Es una simplificación razonable, pero una regla dispensa una obligación legal; además, el artículo 113-I, primer párrafo, pone en la causal de salida a quien "no presenten su declaración anual", así que quien sigue la regla queda, en una lectura literal de la ley, en ese supuesto. Si el relevo impide contar la omisión como incumplimiento es lo que hay que resolver.

**3. Agropecuarios que rebasan el monto exento.** El 113-E dice que, al exceder el monto, "se deberá pagar el impuesto conforme al Título IV, Capítulo II, Sección IV" en los términos que determinen las reglas del SAT. No hay contradicción: la LIF 2026, artículo 25, fracción II, ordena pagar conforme a la sección únicamente por el excedente de 900 mil pesos, y la regla 3.13.11 detalla el mes y el CFDI. La LIF es ley del ejercicio. La LIF 2027 (DOF 13-11-2026), en su artículo 25, fracción II, repite esa base con el monto nuevo: paga solo el excedente quien rebase "un millón de pesos efectivamente cobrados".

**4. Las cantidades de 2027 (riesgo de arrastre, no inconsistencia).** El decreto publicado en el DOF el 13-11-2026 sube el tope del RESICO de tres millones quinientos mil pesos a "cinco millones de pesos", y el monto exento agropecuario de novecientos mil pesos a "un millón de pesos", a partir del 1 de enero de 2027. La regla 3.13.4 de la RMF 2026 trae escrita la cantidad "$3’500,000.00", y las reglas 3.13.10 y 3.13.11, "$900,000.00". En 2026 coinciden con la ley que rige ese año, así que no hay inconsistencia. La RMF 2026 se publicó el 28 de diciembre de 2025. Este corpus no trae las de años anteriores ni la de 2027, y cerrado el 9 de diciembre de 2026 no incluye esta última. Si esa resolución repite esos montos, las reglas quedarán desfasadas respecto de la ley desde el primer día de su vigencia; si los actualiza, no habrá nada que corregir. Hasta que se publique, el veredicto para 2027 es indeterminado. La LIF 2026 trae también «900 mil» en el artículo 25, fracción II, pero rige solo en 2026, y la LIF 2027 ya dice «un millón de pesos».

**5. ¿Pagos definitivos o no? (riesgo de arrastre)** Desde el 1 de enero de 2027, el párrafo tercero del 113-E añade que, cuando los ingresos exceden el tope, "los pagos efectuados en los meses transcurridos se considerarán pagos definitivos". La regla 3.13.5, fracción II, de la RMF 2026 regula el caso de "Los contribuyentes que no consideren como definitivos los pagos efectuados en el Régimen Simplificado de Confianza". La RMF 2026 rige hasta el 31 de diciembre de 2026, así que hoy no hay choque: lo habría solo si la RMF 2027 repite esa fracción, y entonces la opción chocaría con la oración nueva, al menos en el supuesto de exceso de ingresos, que es donde la ley la coloca. Si esa oración alcanza también a los otros supuestos de salida es una lectura discutible.

La herramienta también señala lo que *no* es una contradicción. La retención del 1.25% del artículo 113-J es mayor que las tasas del 1.00% y 1.10% de los dos primeros tramos de la tabla mensual, y solo se hace sobre pagos de personas morales. Si la base de la retención no excede la base del párrafo quinto, el saldo a favor queda en esos dos tramos. Si la base retenida es mayor, el saldo puede aparecer en cualquier tramo. La regla 3.13.34 prevé la devolución, así que el linter lo reporta como observación estructural y no como error. Un buen linter tiene que distinguir esos casos.

## Lo importante: atrapar el error antes de que se publique

Este corpus, cerrado el 9 de diciembre de 2026, no incluye la RMF 2027, así que es el momento de correr el linter antes de que salga. Si las reglas nuevas se revisan contra la LISR de 2027 antes de publicarse, el riesgo de arrastre del hallazgo 4 se evita en tres lugares: la cifra de la regla 3.13.4 y los $900,000.00 de las reglas 3.13.10 y 3.13.11. Después de publicadas, cada inconsistencia se vuelve una consulta, una aclaración o un litigio. Por eso los textos están partidos por vigencia: el 113-E del decreto del 12-11-2021 rige de 2022 a 2026 y el del decreto del 13-11-2026 rige desde el 1 de enero de 2027. Hay un libro de Muro para cada uno; el de 2027 incluye la lógica nueva del reingreso (el párrafo séptimo ya no veda para siempre el regreso a quien salió por incumplimiento), los pagos definitivos del párrafo tercero, la tabla anual del 113-F y la fracción II del 113-H. El día que se publique la RMF 2027, el veredicto de 2027 deja de ser indeterminado y pasa a consistente o inconsistente.

## Siguientes pasos

- **Todo el corpus federal:** LISR, LIVA, CFF, LIF y las RMF completas, con sus reformas históricas, para rastrear cada inconsistencia hasta el decreto que la introdujo, como hizo Lexifina.
- **Lintear iniciativas:** correr el linter sobre el Paquete Económico y las iniciativas de reforma fiscal antes de que se aprueben.

## Una invitación

Este es un piloto. Busco fiscalistas, contadores, académicos y desarrolladores que quieran revisar los hallazgos, corregir interpretaciones o formalizar otros capítulos. Los textos de origen, el grafo y los archivos Muro están disponibles: [github.com/doctorcorral/muro-legal-mx](https://github.com/doctorcorral/muro-legal-mx) (versión `v1.3`). Si trabajas en esto, escríbeme.

El objetivo no es exhibir a nadie. Es que la ley y sus reglas digan lo mismo, para que quien paga impuestos sepa a qué atenerse.

---

*Fuentes: LISR (Cámara de Diputados, última reforma DOF 13-11-2026); decreto de reforma a la LISR, DOF 12-11-2021; decreto de reforma a la LISR, DOF 13-11-2026; CFF (última reforma DOF 09-04-2026); RMF 2026, DOF 28-12-2025; LIF para el Ejercicio Fiscal de 2026, DOF 07-11-2025, y LIF para el Ejercicio Fiscal de 2027, DOF 13-11-2026 (texto de la Cámara de Diputados), artículo 25, fracción II. Las citas son textuales.*
