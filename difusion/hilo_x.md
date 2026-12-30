# Hilo para X (9 posts)

**1/9**
Según su anuncio, Lexifina formalizó el derecho federal de EE.UU. en Lean y lo usó como linter para hallar errores lógicos en la ley: x.com/lexifinadotcom/status/2129733723381706938

Hice un piloto con la ley fiscal mexicana (RESICO: LISR 113-E a 113-J, CFF, LIF 2026 y 2027, RMF 2026 y RMF 2027) en Muro. Esto encontré 🧵

**2/9**
Por qué Muro (muro-lang.dev): separa spec (qué significa), evidence (prueba) y run (lo que se ejecuta). Y tiene coinducción: una obligación mensual es un flujo infinito que se cumple este mes *y* sigue el siguiente. El modelo, junto con sus hechos de ejemplo, pasa `muro check`.

**3/9**
Solo comparo normas que rigen al mismo tiempo: veredicto por periodo (consistente, inconsistente o indeterminado si falta una norma). Si la RMF 2026 difiere de la ley 2027, con la que no coexiste, lo anoto aparte como riesgo de arrastre —no como inconsistencia.

Ojo: son inconsistencias formales de un conjunto acotado de tensiones que revisamos más las reglas nuevas, no un censo del capítulo. Hay otras tensiones identificadas (p. ej. 3.13.9, 3.13.24–26) sin codificar aún como veredictos. Varias reglas son facilidades. El punto es la certeza jurídica.

**4/9**
CFDI global. LISR 113-G fr. V: "sólo podrá ser cancelado en el mes en que se emitió".

RMF 3.13.29 (2026 y 2027): se puede cancelar "a más tardar el último día del mes de abril correspondiente al ejercicio fiscal siguiente".

Inconsistente en 2026 y en 2027.

**5/9**
Declaración anual. LISR 113-F y 113-G fr. VII la exigen en abril.

RMF 3.13.7: el pago mensual "será definitivo, por lo que quedarán relevados de presentar la declaración anual", únicamente por los ingresos del RESICO.

Sigue en la RMF 2027. El 113-I, en una lectura literal, pone en la causal de salida a quien no presente la anual; si el relevo impide contar esa omisión como incumplimiento es lo que hay que resolver. Inconsistente en ambos periodos.

**6/9**
e.firma y buzón. LISR 113-G fr. II exige firma electrónica avanzada y buzón activo.

El Décimo Quinto de la RMF 2026 difería ese cumplimiento a partir del 1 de enero de 2027. El Décimo Octavo de la RMF 2027 lo vuelve a diferir a partir del día siguiente al 31 de diciembre de 2027. Inconsistente en ambos periodos.

**7/9**
RMF 2027 (nueva). 3.13.35: "podrán optar por declarar el ISR en forma trimestral".

La LISR exige pago "en forma mensual" (113-E p4) y "Presentar el pago mensual" (113-G fr. VI). El pie cita CFF 6o. y 17-A (plazos genéricos / INPC); no cambian esa periodicidad. Inconsistente en 2027.

**8/9**
También nueva: 3.13.37 — una regla, dos tensiones. Permite "permanecer" en RESICO con hasta 12 parcialidades por adeudos del año en curso o de los seis meses anteriores (pagos mensuales o trimestrales).

Con tres o más pagos mensuales omitidos, el 113-I dice que esos contribuyentes "dejarán de tributar". Y el CFF 66-A fr. VI inciso a) dice que "No procederá la autorización" de pago a plazos justo en esa ventana.

**9/9**
En 2027 los topes y la 3.13.5 ya coinciden con la ley. Siguiente: todo el corpus federal y lintear iniciativas antes de que se aprueben.

Busco fiscalistas, contadores y devs que quieran revisar o colaborar. Artículo completo: [enlace]
Repo del piloto: github.com/doctorcorral/muro-legal-mx
Muro: github.com/murolang/muro
