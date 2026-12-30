# Hilo para X (8 posts)

**1/8**
Según su anuncio, Lexifina formalizó el derecho federal de EE.UU. en Lean y lo usó como linter para hallar errores lógicos en la ley: x.com/lexifinadotcom/status/2129733723381706938

Hice un piloto con la ley fiscal mexicana (RESICO: LISR 113-E a 113-J, CFF, LIF 2026 y 2027, RMF 2026 y RMF 2027) en Muro. Esto encontré 🧵

**2/8**
Por qué Muro (muro-lang.dev): separa spec (qué significa), evidence (prueba) y run (lo que se ejecuta). Y tiene coinducción: una obligación mensual es un flujo infinito que se cumple este mes *y* sigue el siguiente. El modelo, junto con sus hechos de ejemplo, pasa `muro check`.

**3/8**
Solo comparo normas que rigen al mismo tiempo: veredicto por periodo (consistente, inconsistente o indeterminado si falta una norma). Si la RMF 2026 difiere de la ley 2027, con la que no coexiste, lo anoto aparte como riesgo de arrastre —no como inconsistencia.

Ojo: son inconsistencias formales, no "el SAT viola la ley". Varias reglas son facilidades. El punto es la certeza jurídica.

**4/8**
CFDI global. LISR 113-G fr. V: "sólo podrá ser cancelado en el mes en que se emitió".

RMF 3.13.29 (2026 y 2027): se puede cancelar "a más tardar el último día del mes de abril correspondiente al ejercicio fiscal siguiente".

Inconsistente en 2026 y en 2027.

**5/8**
Declaración anual. LISR 113-F y 113-G fr. VII la exigen en abril.

RMF 3.13.7: el pago mensual "será definitivo, por lo que quedarán relevados de presentar la declaración anual", únicamente por los ingresos del RESICO.

Sigue en la RMF 2027. El 113-I p1 pone en la causal de salida a quien no presenta la anual. Inconsistente en ambos periodos.

**6/8**
RMF 2027 (nueva). 3.13.35: "podrán optar por declarar el ISR en forma trimestral" con tabla "(pesos trimestrales)" hasta 5,000,000.00.

La LISR exige pago "en forma mensual" (113-E p4) y tabla "(pesos mensuales)" (p5); 113-G fr. VI: "Presentar el pago mensual". Sin autorización en el decreto. Inconsistente en 2027.

**7/8**
También nueva: 3.13.37 permite "permanecer" en RESICO pagando adeudos "hasta en 12 parcialidades".

113-I: quien omita tres o más pagos mensuales "dejarán de tributar"; 113-E p3 y 113-G fr. VI empujan a la salida. Inconsistente en 2027.

Los topes y la 3.13.5 fr. II sí se alinearon con la ley 2027 (consistente). El Décimo Octavo sigue diferiendo e.firma/buzón.

**8/8**
Siguiente: todo el corpus federal y lintear iniciativas antes de que se aprueben.

Busco fiscalistas, contadores y devs que quieran revisar o colaborar. Artículo completo: [enlace]
Repo del piloto: github.com/doctorcorral/muro-legal-mx
Muro: github.com/murolang/muro
