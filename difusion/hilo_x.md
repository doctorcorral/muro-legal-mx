# Hilo para X (8 posts)

**1/8**
Según su anuncio, Lexifina formalizó el derecho federal de EE.UU. en Lean y lo usó como linter para hallar errores lógicos en la ley: x.com/lexifinadotcom/status/2129733723381706938

Hice un piloto con la ley fiscal mexicana (RESICO: LISR 113-E a 113-J, CFF, LIF 2026 y 2027, más la RMF 2026) en Muro. Esto encontré 🧵

**2/8**
Por qué Muro (muro-lang.dev): separa spec (qué significa), evidence (prueba) y run (lo que se ejecuta). Y tiene coinducción: una obligación mensual es un flujo infinito que se cumple este mes *y* sigue el siguiente. El modelo, junto con sus hechos de ejemplo, pasa `muro check`.

**3/8**
Grafo: 210 nodos, 469 referencias, 14 observaciones activas (de 15 entradas; no es un inventario cerrado, y no todas son contradicciones: varias son notas de vigencia o de estructura).

Ojo: son inconsistencias formales, no "el SAT viola la ley". Varias reglas son facilidades que favorecen al contribuyente. El punto es la certeza jurídica.

Y solo comparo normas que rigen al mismo tiempo: veredicto por periodo (consistente, inconsistente o indeterminado si falta una norma del periodo).

**4/8**
CFDI global. LISR 113-G fr. V: "sólo podrá ser cancelado en el mes en que se emitió".

RMF 3.13.29: se puede cancelar "a más tardar el último día del mes de abril correspondiente al ejercicio fiscal siguiente".

**5/8**
Declaración anual. LISR 113-F y 113-G fr. VII la exigen en abril.

RMF 3.13.7: el pago mensual "será definitivo, por lo que quedarán relevados de presentar la declaración anual", únicamente por los ingresos del RESICO.

Es una facilidad a favor del contribuyente, pero una regla dispensa una obligación de ley. El 113-I, primer párrafo, pone en la causal de salida a quien no presenta la declaración anual. Quien sigue la regla cae en ese texto en una lectura literal; si el relevo impide contar la omisión como incumplimiento es lo que hay que resolver.

**6/8**
Los topes no son inconsistencia: la RMF 2026 rige hasta el 31-dic-2026 y los topes nuevos de la LISR (5 millones y 1 millón) desde el 1-ene-2027. Nunca coexisten.

Es riesgo de arrastre: la 3.13.4 trae $3’500,000.00; la 3.13.10 y la 3.13.11, $900,000.00. La LIF 2027 ya dice "un millón de pesos". Para 2027 el veredicto es indeterminado hasta que salga la RMF 2027.

**7/8**
La RMF 2026 se publicó el 28 de diciembre de 2025. Este corpus no trae las de años anteriores ni la de 2027, y cerrado el 9 de diciembre de 2026 no incluye esta última. Es el momento de revisarla contra la ley de 2027, antes de que salga. Si repite las cifras viejas, 2027 pasa a inconsistente; si las actualiza, a consistente.

También: si la RMF 2027 repite la regla 3.13.5 fr. II (no considerar definitivos los pagos), chocaría con la oración que el 113-E p3 añade desde 2027 para el exceso de ingresos (los pagos "se considerarán pagos definitivos"). La RMF 2026 rige hasta el 31-dic-2026: es riesgo de arrastre, no un choque de hoy.

**8/8**
Siguiente: todo el corpus federal y lintear iniciativas antes de que se aprueben.

Busco fiscalistas, contadores y devs que quieran revisar o colaborar. Artículo completo: [enlace]
Repo del piloto: github.com/doctorcorral/muro-legal-mx
Muro: github.com/murolang/muro
