# ¿Puede un programa encontrar contradicciones en la ley fiscal mexicana?

Lexifina anunció que formalizó el derecho federal de Estados Unidos en Lean y lo usó como *linter*: un programa que señala errores lógicos, referencias rotas y contradicciones entre normas. El anuncio habla de decenas de miles de secciones y de cientos de miles de referencias. La idea es atractiva: si la ley es un texto con estructura, un verificador debería poder decir cuándo dos disposiciones no caben a la vez.

¿Se puede hacer lo mismo con la ley fiscal mexicana? Este texto describe un piloto: formalizar un régimen concreto —el Régimen Simplificado de Confianza (RESICO) de personas físicas— en [Muro](https://muro-lang.dev), un lenguaje de verificación con tres modos (especificación, evidencia y ejecución) y coinducción. El repositorio está en [github.com/doctorcorral/muro-legal-mx](https://github.com/doctorcorral/muro-legal-mx).

## Por qué Muro

Muro separa lo que una norma *significa* (`spec`), lo que se *demuestra* (`evidence`) y lo que se *ejecuta* (`run`). Esa separación encaja con el derecho: la elegibilidad es una especificación; una prueba `refl` fija un caso; el cálculo del impuesto es un programa. Además trae coinducción: una obligación mensual se modela como un flujo infinito que se cumple este mes *y* sigue el siguiente.

```
-- Coinducción: una historia de meses es un flujo (el siguiente mes siempre llega).
ν Historia (s : Stream HechosMes) : Type where
  uncons : Historia s → HechosMes × Historia (tail s)

-- La obligación persiste: se cumple en el mes actual y sigue en los meses siguientes.
-- `c` es el contribuyente de toda la historia: el p9 se lee en él, no en el mes suelto.
ν CumplimientoMensual (c : Persona) (s : Stream HechosMes) : Type where
  uncons : CumplimientoMensual c s → PagoMensualConforme c (head s) × CumplimientoMensual c (tail s)
```

El modelo declara como parámetros los hechos del contribuyente, así que se verifica a través de un libro de hechos de ejemplo: `muro check muro/hechos.muro` con Muro v0.28.7 responde "All terms check." (el archivo de la norma, solo, no pasa porque cada parámetro lo suministra un archivo que lo importa). Desde la versión `v1.3` hay un libro por versión del texto: uno para el que rige en 2026 y otro para el que rige desde el 1 de enero de 2027, más un libro de vigencias que fecha cada norma y da el veredicto por periodo.

## El piloto

Empecé por el RESICO de personas físicas, que es acotado y muy usado. El corpus:

- LISR, texto consolidado con última reforma DOF 13-11-2026 (en vigor el 1 de enero de 2027), y el decreto de 2021 que rige la Sección IV entre 2022 y 2026.
- CFF, última reforma DOF 09-04-2026.
- RMF 2026 (DOF 28-12-2025) y RMF 2027 (DOF 29-12-2026, nota 5809324), capítulo 3.13.
- LIF para el Ejercicio Fiscal de 2026 (DOF 07-11-2025) y LIF para el Ejercicio Fiscal de 2027 (DOF 13-11-2026), artículos 11 y 25.

Con eso se construyó, en la primera etapa del piloto, un grafo de 210 nodos y 469 referencias. Sobre él, un script de búsqueda dirigida arma observaciones con cita textual: 14 activas, de 15 entradas (una retirada). No es un inventario cerrado del capítulo. No todas son contradicciones: varias son notas de vigencia o de estructura. Los veredictos por periodo viven en el libro de vigencias (incluidas las reglas nuevas de la RMF 2027). Ese inventario cubre las tensiones del escrito revisado más las reglas nuevas; no es un censo exhaustivo del capítulo 3.13. Hay otras tensiones ya identificadas (entre ellas las de las reglas 3.13.9, 3.13.24, 3.13.25 y 3.13.26) que siguen sin codificarse como veredictos por periodo.

## Comparar solo lo que rige al mismo tiempo

La primera versión del piloto comparó la RMF 2026 con el texto de la LISR que entra en vigor en 2027. Esas dos normas nunca rigen a la vez: la RMF 2026 dice que "estará vigente hasta el 31 de diciembre de 2026", y el decreto del 13-11-2026 "entrará en vigor el 1 de enero de 2027". Una diferencia entre ellas no es una inconsistencia.

Desde `v1.3`, cada norma y cada versión de un texto llevan su fecha de inicio y de fin, tomadas de sus transitorios, y el linter solo compara normas que rigen en el mismo periodo. El veredicto es por periodo y tiene tres valores: consistente, inconsistente o indeterminado. Es indeterminado cuando falta una de las normas del periodo. Cuando la regla vigente difiere de la versión siguiente de la ley, con la que no coexiste, el linter lo anota aparte como "riesgo de arrastre".

La RMF 2027 se publicó en el DOF el 29 de diciembre de 2026 (edición vespertina, nota 5809324). Su Transitorio Primero dice que "entrará en vigor el 1o. de enero de 2027 y estará vigente hasta el 31 de diciembre de 2027". Con ella, el veredicto de 2027 deja de ser indeterminado: se recalcula regla por regla, mapeando por contenido (algunas se renumeraron).

Con ese criterio, en 2026 las tensiones de la 3.13.29, la 3.13.7 y del Décimo Quinto (e.firma y buzón) son contradicciones entre normas vigentes; los topes y la 3.13.5 fr. II coinciden con la ley de ese año (riesgo de arrastre hacia 2027: la RMF 2026 difería de la ley 2027, con la que no coexistía). En 2027 los topes se actualizan y la 3.13.5 pierde la fr. II (consistente); la 3.13.29, la 3.13.7 y el diferimiento de e.firma/buzón (ahora Décimo Octavo) siguen inconsistentes; y aparecen inconsistencias nuevas: la 3.13.35 (pagos trimestrales) y la 3.13.37 (una regla con dos tensiones: frente a la LISR y frente al CFF 66-A).

Salvo en los topes (donde se comparan cifras), esos veredictos reproducen una lectura humana ya justificada en el corpus: el verificador no las inventa; las fija por periodo y las clasifica.

## Hallazgos

**1. Cancelación del CFDI global.** El artículo 113-G, fracción V, segundo párrafo, de la LISR dice que el comprobante global "sólo podrá ser cancelado en el mes en que se emitió". La regla 3.13.29 (RMF 2026 y RMF 2027) permite cancelarlo "a más tardar el último día del mes de abril correspondiente al ejercicio fiscal siguiente". La regla favorece al contribuyente y se funda además en el cuarto párrafo del artículo 29-A del CFF; pero se aparta del «sólo» que fija la LISR. Inconsistente en 2026 y en 2027.

**2. La declaración anual.** El artículo 113-F dice que los contribuyentes del RESICO "están obligados a presentar su declaración anual en el mes de abril del año siguiente", y el 113-G, fracción VII, lo repite. La regla 3.13.7 considera definitivo el pago mensual, "por lo que quedarán relevados de presentar la declaración anual", solo "por los ingresos que correspondan al Régimen Simplificado de Confianza". El 113-I, primer párrafo, en una lectura literal, pone en la causal de salida a quien "no presenten su declaración anual"; si el relevo impide contar esa omisión como incumplimiento es lo que hay que resolver. La RMF 2027 conserva el relevo. Inconsistente en ambos periodos.

**3. Agropecuarios que rebasan el monto exento.** No hay contradicción: la LIF (art. 25, fr. II) ordena pagar únicamente por el excedente, y la regla 3.13.11 detalla el mes y el CFDI. En 2027 el monto es "un millón de pesos efectivamente cobrados".

**4. Las cantidades de 2027 (riesgo de arrastre resuelto).** El decreto del 13-11-2026 sube el tope a "cinco millones de pesos" y el exento agropecuario a "un millón de pesos". La RMF 2026 traía "$3’500,000.00" y "$900,000.00": riesgo de arrastre (RMF 2026 frente a ley 2027 sin coexistencia), no inconsistencia en 2026. La RMF 2027 actualiza la 3.13.4 a "$5´000,000.00 (cinco millones de pesos 00/100 M.N.)" y las 3.13.10/3.13.11 a "$1´000,000.00". Veredicto 2027: consistente.

**5. ¿Pagos definitivos o no? (riesgo de arrastre resuelto)** Desde el 1-ene-2027, el 113-E p3 añade que "los pagos efectuados en los meses transcurridos se considerarán pagos definitivos". La fr. II de la 3.13.5 de 2026 regulaba a quien "no consideren como definitivos" esos pagos. La RMF 2027 reescribe la 3.13.5 sin fracciones y manda presentar "los pagos provisionales únicamente por los meses que restan": desaparece la opción conflictiva. Veredicto 2027: consistente.

**6. Diferimiento de e.firma y buzón.** El artículo 113-G, fracción II, exige "Contar con firma electrónica avanzada y buzón tributario activo". El Décimo Quinto de la RMF 2026 difería ese cumplimiento "a partir del 1o. de enero de 2027"; el Décimo Octavo de la RMF 2027 lo vuelve a diferir "a partir del día siguiente al 31 de diciembre de 2027". Inconsistente en 2026 y en 2027.

**7. Pagos trimestrales (regla 3.13.35, nueva en 2027).** La LISR dice que los contribuyentes "calcularán y pagarán el impuesto en forma mensual" (113-E p4) y determinarán "los pagos mensuales" con tabla en "(pesos mensuales)" (p5); el 113-G, fracción VI, exige "Presentar el pago mensual". La 3.13.35 permite "optar por declarar el ISR en forma trimestral" con tabla "(pesos trimestrales)" (último tramo: "Hasta 5,000,000.00"). Remite a la 3.13.7. El pie cita el CFF 6o. (causación, determinación y plazos genéricos) y el 17-A (actualización por INPC): ninguno cambia la periodicidad mensual del 113-E. El CFF 33, fracción I, inciso g), habilita publicar la RMF y señala: "Las resoluciones que se emitan conforme a este inciso y que se refieran a sujeto, objeto, base, tasa o tarifa, no generarán obligaciones o cargas adicionales a las establecidas en las propias leyes fiscales." La LIF 2027 (art. 25 y art. 11) no abre una opción trimestral de ISR para RESICO PF. Facilidad a favor del contribuyente; misma clase de tensión formal que la 3.13.7. Inconsistente en 2027.

**8. Permanecer con parcialidades (regla 3.13.37, nueva en 2027): una regla, dos tensiones.** La regla permite "permanecer tributando" y pagar "hasta en 12 parcialidades" por pagos mensuales o trimestrales "que debieron pagarse en el año de calendario en curso o en los seis meses anteriores". La ficha de trámite 171/CFF del Anexo 2 no se revisó: ese anexo no venía en la publicación del 29-12-2026.

- Frente a la LISR: el 113-G, fracción VI, exige el pago mensual; el 113-E p3 manda a salir si se incumple el 113-G o se actualiza el 113-I. El 113-I dice que los contribuyentes que "omitan tres o más pagos mensuales en un año calendario" o no presenten la anual "dejarán de tributar conforme a esta Sección": la tensión con esa causal exige tres o más omisiones (o la falta de la anual). El pie de la regla cita el CFF 20; ese artículo trata del pago en moneda nacional, el INPC y los medios de pago, no del pago a plazos. La tasa de "1.42%" coincide con la LIF 2027, artículo 11, fracción II, punto 1 (parcialidades de hasta 12 meses), condicionada a que el CFF autorice el pago a plazos.
- Frente al CFF: el pago a plazos está en los artículos 66 y 66-A. El 66-A, fracción VI, inciso a), dice que "No procederá la autorización" tratándose de "Contribuciones que debieron pagarse en el año de calendario en curso o las que debieron pagarse en los seis meses anteriores al mes en el que se solicite la autorización": la misma ventana que cubre la regla.

Inconsistente en 2027 en ambas lecturas.

La herramienta también señala lo que *no* es contradicción de ISR PF en este inventario: la devolución del saldo (contenido de la 3.13.34 de 2026, renumerada como 3.13.33 en 2027). Fuera del piloto por ser IVA (no porque dejen de aplicar a personas físicas): 3.13.38–39 (IVA al 7%, LIF 25 fr. XVIII). Fuera por ser de personas morales: 3.13.36. La errata tipográfica «3,13.18.» del Vigésimo no es inconsistencia ley/regla.

## Lo que cambió al publicarse la RMF 2027

Correr el linter con la miscelánea ya publicada cierra el veredicto de 2027. Los topes y la 3.13.5 fr. II dejan de ser riesgo abierto: la autoridad actualizó las cifras y reescribió la salida. Las contradicciones de la cancelación del CFDI global, del relevo de la anual y del diferimiento de e.firma/buzón siguen vigentes; se suman la 3.13.35 y la 3.13.37 (con sus dos tensiones). Por eso los textos están partidos por vigencia y hay un libro de Muro por periodo; el de 2027 incluye la lógica nueva del reingreso, los pagos definitivos del p3, las tablas, el bloque de reglas RMF 2027 y las tensiones de periodicidad, permanencia y pago a plazos.

## Siguientes pasos

- **Todo el corpus federal:** LISR, LIVA, CFF, LIF y las RMF completas, con sus reformas históricas, para rastrear cada inconsistencia hasta el decreto que la introdujo, como hizo Lexifina.
- **Lintear iniciativas:** correr el linter sobre el Paquete Económico y las iniciativas de reforma fiscal antes de que se aprueben.

## Una invitación

Este es un piloto. Busco fiscalistas, contadores, académicos y desarrolladores que quieran revisar los hallazgos, corregir interpretaciones o formalizar otros capítulos. Los textos de origen, el grafo y los archivos Muro están disponibles: [github.com/doctorcorral/muro-legal-mx](https://github.com/doctorcorral/muro-legal-mx) (versión `v1.3`). Si trabajas en esto, escríbeme.

El objetivo no es exhibir a nadie. Es que la ley y sus reglas digan lo mismo, para que quien paga impuestos sepa a qué atenerse.

---

*Fuentes: LISR (Cámara de Diputados, última reforma DOF 13-11-2026); decreto DOF 12-11-2021; decreto DOF 13-11-2026; CFF (última reforma DOF 09-04-2026), arts. 6o., 17-A, 20, 33 fr. I inciso g), 66 y 66-A; RMF 2026, DOF 28-12-2025; RMF 2027 y anexos 3, 4, 5, 6, 7, 8, 15 y 25, DOF 29-12-2026 (edición vespertina, nota 5809324); Quinta RM a la RMF 2026, DOF 17-12-2026 (nota 5807946); LIF 2026 y LIF 2027 (art. 11 y art. 25). Las citas son textuales.*
