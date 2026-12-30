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

El modelo (`resico_113E.muro`) declara como parámetros los hechos del contribuyente, así que se verifica a través de `hechos.muro`, que los suministra con datos de ejemplo: `muro check muro/hechos.muro` con Muro v0.28.7 responde "All terms check." (el archivo de la norma, solo, no pasa porque cada `param` lo suministra un archivo que lo importa). Desde la versión `v1.3` hay un libro por versión del texto: `resico_113E.muro` para el que rige en 2026 y `resico_113E_2027.muro` para el que rige desde el 1 de enero de 2027, más `vigencias.muro`, que fecha cada norma y da el veredicto por periodo.

## El piloto

Empecé por el RESICO de personas físicas, que es acotado y muy usado. El corpus:

- LISR, texto consolidado con última reforma DOF 13-11-2026 (en vigor el 1 de enero de 2027), y el decreto de 2021 que rige la Sección IV entre 2022 y 2026.
- CFF, última reforma DOF 09-04-2026.
- RMF 2026 (DOF 28-12-2025) y RMF 2027 (DOF 29-12-2026, nota 5809324), capítulo 3.13.
- LIF para el Ejercicio Fiscal de 2026 (DOF 07-11-2025) y LIF para el Ejercicio Fiscal de 2027 (DOF 13-11-2026), artículos 11 y 25.

Con eso se construyó, en la primera etapa del piloto, un grafo de 210 nodos y 469 referencias. Sobre él, un script de búsqueda dirigida (`scripts/flags_manual.py`) arma las banderas: 14 observaciones activas, de 15 entradas (la 10 está retirada), cada una con cita textual y línea de la fuente oficial. No es un inventario cerrado. No todas son contradicciones: varias son notas de vigencia o de estructura. Los veredictos por periodo viven ahora en `vigencias.muro` (incluidas las reglas nuevas de la RMF 2027). Ese inventario cubre un conjunto acotado de tensiones que revisamos más las reglas nuevas; no es un censo exhaustivo del capítulo 3.13. Hay otras tensiones ya identificadas (entre ellas las de las reglas 3.13.9, 3.13.24, 3.13.25 y 3.13.26) que siguen sin codificarse como veredictos por periodo.

## Comparar solo lo que rige al mismo tiempo

La primera versión del piloto comparó la RMF 2026 con el texto de la LISR que entra en vigor en 2027. Esas dos normas nunca rigen a la vez: la RMF 2026 dice que "estará vigente hasta el 31 de diciembre de 2026", y el decreto del 13-11-2026 "entrará en vigor el 1 de enero de 2027". Una diferencia entre ellas no es una inconsistencia.

Desde `v1.3`, cada norma y cada versión de un texto llevan su fecha de inicio y de fin, tomadas de sus transitorios, y el linter solo compara normas que rigen en el mismo periodo. El veredicto es por periodo y tiene tres valores: consistente, inconsistente o indeterminado. Es indeterminado cuando falta una de las normas del periodo. Cuando la regla vigente difiere de la versión siguiente de la ley, con la que no coexiste, el linter lo anota aparte como "riesgo de arrastre".

La RMF 2027 se publicó en el DOF el 29 de diciembre de 2026 (edición vespertina, nota 5809324). Su Transitorio Primero dice que "entrará en vigor el 1o. de enero de 2027 y estará vigente hasta el 31 de diciembre de 2027". Con ella, el veredicto de 2027 deja de ser indeterminado: se recalcula regla por regla, mapeando por contenido (algunas se renumeraron).

Con ese criterio, en 2026 las tensiones de la 3.13.29, la 3.13.7 y del Décimo Quinto (e.firma y buzón) son contradicciones entre normas vigentes; los topes y la 3.13.5 fr. II coinciden con la ley de ese año (riesgo de arrastre hacia 2027: la RMF 2026 difería de la ley 2027, con la que no coexistía). En 2027 los topes se actualizan y la 3.13.5 pierde la fr. II (consistente); la 3.13.29, la 3.13.7 y el diferimiento de e.firma/buzón (ahora Décimo Octavo) siguen inconsistentes; y aparecen inconsistencias nuevas: la 3.13.35 (pagos trimestrales) y la 3.13.37 (una regla con dos tensiones: frente a la LISR y frente al CFF 66-A).

Salvo en los topes (donde se comparan cifras), esos veredictos reproducen una lectura humana ya justificada en el corpus: el verificador no las inventa; las fija por periodo y las clasifica.

## Hallazgos

**1. Cancelación del CFDI global.** El artículo 113-G, fracción V, segundo párrafo, de la LISR dice que el comprobante global "sólo podrá ser cancelado en el mes en que se emitió". La regla 3.13.29 (RMF 2026 y RMF 2027) permite cancelarlo "a más tardar el último día del mes de abril correspondiente al ejercicio fiscal siguiente". La regla favorece al contribuyente y se funda además en el cuarto párrafo del artículo 29-A del CFF; pero se aparta del «sólo» que fija la LISR. Inconsistente en 2026 y en 2027.

**2. La declaración anual.** El artículo 113-F dice que los contribuyentes del RESICO "están obligados a presentar su declaración anual en el mes de abril del año siguiente", y el 113-G, fracción VII, lo repite. La regla 3.13.7 considera definitivo el pago mensual, "por lo que quedarán relevados de presentar la declaración anual", solo "por los ingresos que correspondan al Régimen Simplificado de Confianza". El 113-I, primer párrafo, en una lectura literal, pone en la causal de salida a quien "no presente su declaración anual"; si el relevo impide contar esa omisión como incumplimiento es lo que hay que resolver. La RMF 2027 conserva el relevo. Inconsistente en ambos periodos.

**3. Agropecuarios que rebasan el monto exento.** No hay contradicción: la LIF (art. 25, fr. II) ordena pagar únicamente por el excedente, y la regla 3.13.11 detalla el mes y el CFDI. En 2027 el monto es "un millón de pesos efectivamente cobrados".

**4. Las cantidades de 2027 (riesgo de arrastre resuelto).** El decreto del 13-11-2026 sube el tope a "cinco millones de pesos" y el exento agropecuario a "un millón de pesos". La RMF 2026 traía "$3’500,000.00" y "$900,000.00": riesgo de arrastre (RMF 2026 frente a ley 2027 sin coexistencia), no inconsistencia en 2026. La RMF 2027 actualiza la 3.13.4 a "$5´000,000.00 (cinco millones de pesos 00/100 M.N.)" y las 3.13.10/3.13.11 a "$1´000,000.00". Veredicto 2027: consistente.

**5. ¿Pagos definitivos o no? (riesgo de arrastre resuelto)** Desde el 1-ene-2027, el 113-E p3 añade que "los pagos efectuados en los meses transcurridos se considerarán pagos definitivos". La fr. II de la 3.13.5 de 2026 regulaba a quien "no considere como definitivos" esos pagos. La RMF 2027 reescribe la 3.13.5 sin fracciones y manda presentar "los pagos provisionales únicamente por los meses que restan": desaparece la opción conflictiva. Veredicto 2027: consistente.

**6. Diferimiento de e.firma y buzón.** El artículo 113-G, fracción II, exige "Contar con firma electrónica avanzada y buzón tributario activo". El Décimo Quinto de la RMF 2026 difería ese cumplimiento "a partir del 1o. de enero de 2027"; el Décimo Octavo de la RMF 2027 lo vuelve a diferir "a partir del día siguiente al 31 de diciembre de 2027". Inconsistente en 2026 y en 2027.

**7. Pagos trimestrales (regla 3.13.35, nueva en 2027).** La LISR dice que los contribuyentes "calcularán y pagarán el impuesto en forma mensual" (113-E p4) y determinarán "los pagos mensuales" con tabla en "(pesos mensuales)" (p5); el 113-G, fracción VI, exige "Presentar el pago mensual". La 3.13.35 permite "optar por declarar el ISR en forma trimestral" con tabla "(pesos trimestrales)" (último tramo: "Hasta 5,000,000.00"). Remite a la 3.13.7. El pie cita el CFF 6o. (causación, determinación y plazos genéricos) y el 17-A (actualización por INPC): ninguno cambia la periodicidad mensual del 113-E. El CFF 33, fracción I, inciso g), habilita publicar la RMF y señala: "Las resoluciones que se emitan conforme a este inciso y que se refieran a sujeto, objeto, base, tasa o tarifa, no generarán obligaciones o cargas adicionales a las establecidas en las propias leyes fiscales." La LIF 2027 (art. 25 y art. 11) no abre una opción trimestral de ISR para el RESICO de personas físicas. Facilidad a favor del contribuyente; misma clase de tensión formal que la 3.13.7. Inconsistente en 2027.

**8. Permanecer con parcialidades (regla 3.13.37, nueva en 2027): una regla, dos tensiones.** La regla permite "permanecer tributando" y pagar "hasta en 12 parcialidades" por pagos mensuales o trimestrales "que debieron pagarse en el año de calendario en curso o en los seis meses anteriores". La ficha de trámite 171/CFF del Anexo 2 no se revisó: ese anexo no venía en la publicación del 29-12-2026.

- Frente a la LISR: el 113-G, fracción VI, exige el pago mensual; el 113-E p3 manda a salir si se incumple el 113-G o se actualiza el 113-I. El 113-I dice que los contribuyentes que "omitan tres o más pagos mensuales en un año calendario" o no presenten la anual "dejarán de tributar conforme a esta Sección": la tensión con esa causal exige tres o más omisiones (o la falta de la anual). El pie de la regla cita el CFF 20; ese artículo trata del pago en moneda nacional, el INPC y los medios de pago, no del pago a plazos. La tasa de "1.42%" coincide con la LIF 2027, artículo 11, fracción II, punto 1 (parcialidades de hasta 12 meses), condicionada a que el CFF autorice el pago a plazos.
- Frente al CFF: el pago a plazos está en los artículos 66 y 66-A. El 66-A, fracción VI, inciso a), dice que "No procederá la autorización" tratándose de "Contribuciones que debieron pagarse en el año de calendario en curso o las que debieron pagarse en los seis meses anteriores al mes en el que se solicite la autorización": la misma ventana que cubre la regla.

Inconsistente en 2027 en ambas lecturas.

La herramienta también señala lo que *no* es contradicción de ISR de personas físicas en el alcance del piloto: la retención del 1.25% del 113-J frente a las tasas bajas de la tabla mensual, y la devolución del saldo (contenido de la 3.13.34 de 2026, renumerada como 3.13.33 en 2027). Fuera del piloto por ser IVA (no porque dejen de aplicar a personas físicas): 3.13.38–39 (IVA al 7%, LIF 25 fr. XVIII). Fuera por ser de personas morales: 3.13.36. La errata tipográfica «3,13.18.» del Vigésimo es clase errata, no inconsistencia ley/regla.

## Lo que cambió al publicarse la RMF 2027

Correr el linter con la miscelánea ya publicada cierra el veredicto de 2027. Los topes y la 3.13.5 fr. II dejan de ser riesgo abierto: la autoridad actualizó las cifras y reescribió la salida. Las contradicciones de la cancelación del CFDI global, del relevo de la anual y del diferimiento de e.firma/buzón siguen vigentes; se suman la 3.13.35 y la 3.13.37 (con sus dos tensiones). Por eso los textos están partidos por vigencia y hay un libro de Muro por periodo; el de 2027 incluye la lógica nueva del reingreso, los pagos definitivos del p3, las tablas, el bloque de reglas RMF 2027 y las tensiones de periodicidad, permanencia y pago a plazos.

## Siguientes pasos

- **Todo el corpus federal:** LISR, LIVA, CFF, LIF y las RMF completas, con sus reformas históricas, para rastrear cada inconsistencia hasta el decreto que la introdujo, como hizo Lexifina.
- **Lintear iniciativas:** correr el linter sobre el Paquete Económico y las iniciativas de reforma fiscal antes de que se aprueben.

## Una invitación

Este es un piloto. Busco fiscalistas, contadores, académicos y desarrolladores que quieran revisar los hallazgos, corregir interpretaciones o formalizar otros capítulos. Los textos de origen, el grafo y los archivos Muro están disponibles: [github.com/doctorcorral/muro-legal-mx](https://github.com/doctorcorral/muro-legal-mx). Si trabajas en esto, escríbeme.

El objetivo no es exhibir a nadie. Es que la ley y sus reglas digan lo mismo, para que quien paga impuestos sepa a qué atenerse.

---

*Fuentes: LISR (Cámara de Diputados, última reforma DOF 13-11-2026); decreto DOF 12-11-2021; decreto DOF 13-11-2026; CFF (última reforma DOF 09-04-2026), arts. 6o., 17-A, 20, 33 fr. I inciso g), 66 y 66-A; RMF 2026, DOF 28-12-2025; RMF 2027 y anexos 3, 4, 5, 6, 7, 8, 15 y 25, DOF 29-12-2026 (edición vespertina, nota 5809324); Quinta RM a la RMF 2026, DOF 17-12-2026 (nota 5807946); LIF 2026 y LIF 2027 (art. 11 y art. 25). Las citas son textuales.*
