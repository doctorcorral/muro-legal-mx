# Un linter para la ley fiscal mexicana: lo que encontramos al formalizar el RESICO

*Ricardo Corral-Corral · Chihuahua, diciembre de 2026*

La Ley del ISR dice que el CFDI global de un contribuyente del RESICO "sólo podrá ser cancelado en el mes en que se emitió". La Resolución Miscelánea Fiscal 2026 dice que se puede cancelar hasta el último día de abril del año siguiente. Las dos normas están vigentes y regulan lo mismo. Ninguna persona tuvo que ir a buscar esta diferencia: la encontró un programa al cruzar la ley con las reglas.

Esto no quiere decir que el SAT viole la ley. Muchas reglas de la RMF son facilidades administrativas que benefician al contribuyente, y esta es una de ellas. Lo que muestra es otra cosa: el derecho fiscal mexicano es un sistema de normas que se citan entre sí, y una herramienta puede detectar inconsistencias formales mucho antes de que se vuelvan un problema de certeza jurídica.

## Lo que hizo Lexifina

El 6 de diciembre de 2026, Lexifina [anunció](https://x.com/lexifinadotcom/status/2129733723381706938) que formalizó el derecho federal de Estados Unidos en Lean: 302,443 secciones de la Constitución, el US Code y el Code of Federal Regulations. Usaron 1.2 millones de referencias cruzadas y 2.2 millones de reglas para identificar errores lógicos, y rastrearon cada uno hasta la ley que lo introdujo. También mostraron cómo "lintear" una iniciativa antes de que llegue al Congreso, para atrapar esos errores antes de que se vuelvan ley.

Como un linter de código, no sustituye al abogado, pero señala con precisión dónde mirar.

## Por qué Muro

Quise intentar lo mismo con el derecho fiscal mexicano usando [Muro](https://muro-lang.dev) ([código](https://github.com/doctorcorral/muro)), el lenguaje que desarrollo. Dos de sus características le quedan bien a una ley fiscal.

**Spec, evidence y run por separado.** Cada definición de un archivo `.muro` es de uno de tres tipos: `spec` (qué significa algo), `evidence` (una prueba sobre un programa) o `run` (el programa que se ejecuta). En derecho la separación es natural: "es elegible para el RESICO" es una especificación, la tabla de tasas es un cálculo y la demostración de que alguien cumple es evidencia. `muro check` acepta el archivo o nombra cada definición que falla. Las pruebas se revisan al compilar y no llegan a ejecución: solo se compila lo que es `run`, por ejemplo a Elixir. Un fragmento del núcleo del verificador está demostrado en Agda.

**Coinducción de primera clase.** Las obligaciones fiscales son periódicas y no tienen fin: después de cada mes viene otro. Lo natural es modelarlas como un flujo infinito, un tipo coinductivo (`ν`), y no como una lista finita. En Muro, "cumplir con el pago mensual" se escribe como una obligación que se cumple este mes *y* sigue vigente los meses siguientes.

Este es un extracto literal del modelo del artículo 113-E de la LISR (texto vigente en 2026):

```
-- p1: "no hubieran excedido de la cantidad de tres millones quinientos mil pesos"
def limite-ingresos-centavos : run U64 := toU64 350000000
```

```
def PagoMensualConforme : spec Π (h : HechosMes) → Type :=
  λ (h : HechosMes) →
    {estatus-mes h ≡ pagado : Estatus} × {declarado-mes h ≡ isr-mensual-a-pagar (ingresos-mes h) : Resultado}

-- Coinducción: una historia de meses es un flujo (el siguiente mes siempre llega).
ν Historia (s : Stream HechosMes) : Type where
  uncons : Historia s → HechosMes × Historia (tail s)

-- La obligación persiste: se cumple en el mes actual y sigue en los meses siguientes.
ν CumplimientoMensual (s : Stream HechosMes) : Type where
  uncons : CumplimientoMensual s → PagoMensualConforme (head s) × CumplimientoMensual (tail s)
```

Los dos archivos del piloto (`resico_113E.muro` y `hechos.muro`) pasan `muro check` con Muro v0.27.1: "All terms check."

## El piloto

Empecé por el RESICO de personas físicas, que es acotado y muy usado. El corpus:

- LISR, texto consolidado con última reforma DOF 13-11-2026 (en vigor el 1 de enero de 2027), y el decreto de 2021 que rige la Sección IV entre 2022 y 2026.
- CFF, última reforma DOF 09-04-2026.
- RMF 2026 (DOF 28-12-2025), capítulo 3.13.

Con eso se construyó un grafo de 208 nodos y 469 referencias. El grafo produjo 11 hallazgos, cada uno con cita textual y línea de la fuente oficial. Estos son cinco.

## Cinco hallazgos

**1. Cancelación del CFDI global.** El artículo 113-G, fracción V, segundo párrafo, de la LISR dice que el comprobante global "sólo podrá ser cancelado en el mes en que se emitió". La regla 3.13.29 de la RMF 2026 permite cancelarlo "a más tardar el último día del mes de abril correspondiente al ejercicio fiscal siguiente". La regla favorece al contribuyente y se parece al plazo general del artículo 29-A del CFF, pero se aparta del plazo especial que fija la ley.

**2. La declaración anual.** El artículo 113-F dice que los contribuyentes del RESICO "están obligados a presentar su declaración anual en el mes de abril del año siguiente", y el 113-G, fracción VII, lo repite como obligación. La regla 3.13.7 considera definitivo el pago mensual, "por lo que quedarán relevados de presentar la declaración anual". Es una simplificación razonable, pero una regla dispensa una obligación legal.

**3. Agropecuarios que rebasan el monto exento.** El 113-E dice que, al exceder el monto, "se deberá pagar el impuesto conforme al Título IV, Capítulo II, Sección IV" en los términos que determinen las reglas del SAT. La regla 3.13.11 limita el pago "únicamente por los ingresos obtenidos que excedan de dicho límite". La ley delega en las reglas, y la regla también cita el artículo 25, fracción II, de la Ley de Ingresos de la Federación, que no está en este corpus. Por eso el hallazgo queda marcado para revisión humana y no como error.

**4. Las cantidades de 2027 (el más urgente).** El decreto publicado en el DOF el 13-11-2026 sube el tope del RESICO de tres millones quinientos mil pesos a "cinco millones de pesos", y el monto exento agropecuario de novecientos mil pesos a "un millón de pesos", a partir del 1 de enero de 2027. Las reglas 3.13.4, 3.13.10 y 3.13.11 de la RMF 2026 traen las cantidades escritas a mano: "$3’500,000.00" y "$900,000.00". Hoy son correctas. Si la RMF 2027, que normalmente se publica a finales de diciembre, repite esos montos, las reglas quedarán desfasadas respecto de la ley desde el primer día de su vigencia.

**5. ¿Pagos definitivos o no?** Desde 2027, el párrafo tercero del 113-E dice que, al salir del régimen, "los pagos efectuados en los meses transcurridos se considerarán pagos definitivos". La regla 3.13.5, fracción II, de la RMF 2026 regula el caso de "los contribuyentes que no consideren como definitivos los pagos efectuados en el Régimen Simplificado de Confianza". Con la ley de 2027, esa opción pierde sustento.

La herramienta también señala lo que *no* es una contradicción. La retención del 1.25% del artículo 113-J es mayor que las tasas del 1.00% y 1.10% de los dos primeros tramos de la tabla mensual. Eso genera saldos a favor, pero la regla 3.13.34 prevé su devolución, así que el linter lo reporta como observación estructural y no como error. Un buen linter tiene que distinguir esos casos.

## Lo importante: atrapar el error antes de que se publique

La RMF 2027 todavía no sale, así que es el momento ideal para correr el linter. Si las reglas nuevas se revisan contra la LISR de 2027 antes de publicarse, el hallazgo 4 se corrige cambiando dos cifras. Después de publicadas, cada inconsistencia se vuelve una consulta, una aclaración o un litigio. Por eso el modelo está versionado por vigencia: el 113-E tiene un texto para 2022-2026 y otro desde 2027.

## Siguientes pasos

- **Todo el corpus federal:** LISR, LIVA, CFF, LIF y las RMF completas, con sus reformas históricas, para rastrear cada inconsistencia hasta el decreto que la introdujo, como hizo Lexifina.
- **Lintear iniciativas:** correr el linter sobre el Paquete Económico y las iniciativas de reforma fiscal antes de que se aprueben.

## Una invitación

Este es un piloto. Busco fiscalistas, contadores, académicos y desarrolladores que quieran revisar los hallazgos, corregir interpretaciones o formalizar otros capítulos. Los textos de origen, el grafo y los archivos Muro están disponibles: [enlace al repositorio del piloto]. Si trabajas en esto, escríbeme.

El objetivo no es exhibir a nadie. Es que la ley y sus reglas digan lo mismo, para que quien paga impuestos sepa a qué atenerse.

---

*Fuentes: LISR (Cámara de Diputados, última reforma DOF 13-11-2026); decreto de reforma a la LISR, DOF 12-11-2021; decreto de reforma a la LISR, DOF 13-11-2026; CFF (última reforma DOF 09-04-2026); RMF 2026, DOF 28-12-2025. Las citas son textuales.*
