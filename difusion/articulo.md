# Un linter para la ley fiscal mexicana: lo que encontramos al formalizar el RESICO

*Ricardo Corral-Corral · Chihuahua, diciembre de 2026*

La Ley del ISR dice que el CFDI global de un contribuyente del RESICO "sólo podrá ser cancelado en el mes en que se emitió". La Resolución Miscelánea Fiscal 2026 dice que se puede cancelar hasta el último día de abril del año siguiente. Las dos normas están vigentes y regulan lo mismo. Una herramienta de referencias cruzadas ayudó a ubicar esta diferencia entre la ley y las reglas; las citas se extrajeron por script de los textos oficiales y las verifiqué leyendo ambos.

Esto no quiere decir que el SAT viole la ley. Muchas reglas de la RMF son facilidades administrativas que benefician al contribuyente, y esta es una de ellas. Lo que muestra es otra cosa: el derecho fiscal mexicano es un sistema de normas que se citan entre sí, y una herramienta puede detectar inconsistencias formales mucho antes de que se vuelvan un problema de certeza jurídica.

## Lo que hizo Lexifina

El 6 de diciembre de 2026, Lexifina [anunció](https://x.com/lexifinadotcom/status/2129733723381706938) que formalizó el derecho federal de Estados Unidos en Lean. Según ese anuncio (cifras que cito de él, que no verifiqué y que no forman parte de mi piloto), fueron 302,443 secciones de la Constitución, el US Code y el Code of Federal Regulations, con 1.2 millones de referencias cruzadas y 2.2 millones de reglas para identificar errores lógicos, y cada uno se rastreó hasta la ley que lo introdujo. También mostraron cómo "lintear" una iniciativa antes de que llegue al Congreso, para atrapar esos errores antes de que se vuelvan ley.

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
    {estatus-mes h ≡ pagado : Estatus}
    × ({declarado-mes h ≡ isr-mensual-a-pagar-neto (ingresos-mes h) (retenido-mes h) : Resultado}
       × {cumple-plazo-dia-17 (dias-mes h) ≡ true : Bool})

-- Coinducción: una historia de meses es un flujo (el siguiente mes siempre llega).
ν Historia (s : Stream HechosMes) : Type where
  uncons : Historia s → HechosMes × Historia (tail s)

-- La obligación persiste: se cumple en el mes actual y sigue en los meses siguientes.
ν CumplimientoMensual (s : Stream HechosMes) : Type where
  uncons : CumplimientoMensual s → PagoMensualConforme (head s) × CumplimientoMensual (tail s)
```

El modelo (`resico_113E.muro`) declara como parámetros los hechos del contribuyente, así que se verifica a través de `hechos.muro`, que los suministra con datos de ejemplo: `muro check muro/hechos.muro` con Muro v0.27.1 responde "All terms check." (el archivo de la norma, solo, no pasa porque cada `param` lo suministra un archivo que lo importa).

## El piloto

Empecé por el RESICO de personas físicas, que es acotado y muy usado. El corpus:

- LISR, texto consolidado con última reforma DOF 13-11-2026 (en vigor el 1 de enero de 2027), y el decreto de 2021 que rige la Sección IV entre 2022 y 2026.
- CFF, última reforma DOF 09-04-2026.
- RMF 2026 (DOF 28-12-2025), capítulo 3.13.

Con eso se construyó un grafo de 208 nodos y 469 referencias. Sobre él, un script de búsqueda dirigida (`scripts/flags_manual.py`) arma las banderas: 11 observaciones, cada una con cita textual y línea de la fuente oficial. No todas son contradicciones: varias son notas de vigencia o de estructura. Estos son cinco.

## Cinco hallazgos

**1. Cancelación del CFDI global.** El artículo 113-G, fracción V, segundo párrafo, de la LISR dice que el comprobante global "sólo podrá ser cancelado en el mes en que se emitió". La regla 3.13.29 de la RMF 2026 permite cancelarlo "a más tardar el último día del mes de abril correspondiente al ejercicio fiscal siguiente". La regla favorece al contribuyente y se funda además en el cuarto párrafo del artículo 29-A del CFF, que permite cancelar hasta el mes de la declaración anual (con aceptación de quien recibe el comprobante); pero se aparta del «sólo» que fija la LISR. La propia ley faculta al SAT a establecer por reglas «la forma y los medios» de la cancelación; es discutible que eso alcance al plazo.

**2. La declaración anual.** El artículo 113-F dice que los contribuyentes del RESICO "están obligados a presentar su declaración anual en el mes de abril del año siguiente", y el 113-G, fracción VII, lo repite como obligación. La regla 3.13.7 considera definitivo el pago mensual, "por lo que quedarán relevados de presentar la declaración anual", pero solo "por los ingresos que correspondan al Régimen Simplificado de Confianza" (no por salarios o intereses), y los copropietarios de las reglas 3.13.20 y 3.13.21 pueden optar por presentarla. Es una simplificación razonable, pero una regla dispensa una obligación legal; además, el artículo 113-I, primer párrafo, saca del régimen a los contribuyentes que "no presenten su declaración anual", así que quien sigue la regla queda, en una lectura literal de la ley, en ese supuesto.

**3. Agropecuarios que rebasan el monto exento.** El 113-E dice que, al exceder el monto, "se deberá pagar el impuesto conforme al Título IV, Capítulo II, Sección IV" en los términos que determinen las reglas del SAT. La regla 3.13.11 limita el pago "únicamente por los ingresos obtenidos que excedan de dicho límite". La ley delega en las reglas, y la regla también cita el artículo 25, fracción II, de la Ley de Ingresos de la Federación, que no está en este corpus. Por eso el hallazgo queda marcado para revisión humana y no como error.

**4. Las cantidades de 2027 (el más urgente).** El decreto publicado en el DOF el 13-11-2026 sube el tope del RESICO de tres millones quinientos mil pesos a "cinco millones de pesos", y el monto exento agropecuario de novecientos mil pesos a "un millón de pesos", a partir del 1 de enero de 2027. La regla 3.13.4 de la RMF 2026 trae escrita la cantidad "$3’500,000.00", y las reglas 3.13.10 y 3.13.11, "$900,000.00". Hoy son correctas. Si la RMF 2027, que normalmente se publica a finales de diciembre, repite esos montos, las reglas quedarán desfasadas respecto de la ley desde el primer día de su vigencia.

**5. ¿Pagos definitivos o no? (prospectivo)** Desde el 1 de enero de 2027, el párrafo tercero del 113-E añade que, cuando los ingresos exceden el tope, "los pagos efectuados en los meses transcurridos se considerarán pagos definitivos". La regla 3.13.5, fracción II, de la RMF 2026 regula el caso de "los contribuyentes que no consideren como definitivos los pagos efectuados en el Régimen Simplificado de Confianza". La RMF 2026 rige hasta el 31 de diciembre de 2026, así que hoy no hay choque: lo habría solo si la RMF 2027 repite esa fracción, y entonces la opción chocaría con la oración nueva, al menos en el supuesto de exceso de ingresos, que es donde la ley la coloca. Si esa oración alcanza también a los otros supuestos de salida es una lectura discutible.

La herramienta también señala lo que *no* es una contradicción. La retención del 1.25% del artículo 113-J es mayor que las tasas del 1.00% y 1.10% de los dos primeros tramos de la tabla mensual. La retención solo se hace sobre pagos de personas morales; en esos casos, y en los dos primeros tramos, puede generar saldos a favor, pero la regla 3.13.34 prevé su devolución, así que el linter lo reporta como observación estructural y no como error. Un buen linter tiene que distinguir esos casos.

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
