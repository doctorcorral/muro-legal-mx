# Hilo para X (8 posts)

**1/8**
Según su anuncio, Lexifina formalizó el derecho federal de EE.UU. en Lean y lo usó como linter para hallar errores lógicos en la ley: x.com/lexifinadotcom/status/2129733723381706938

Hice un piloto con la ley fiscal mexicana (RESICO: LISR 113-E a 113-J, CFF, LIF 2026 y 2027, RMF 2026 y RMF 2027) en Muro. Esto encontré 🧵

**2/8**
Por qué Muro (muro-lang.dev): separa spec (qué significa), evidence (prueba) y run (lo que se ejecuta). Y tiene coinducción: una obligación mensual es un flujo infinito que se cumple este mes *y* sigue el siguiente. El modelo, junto con sus hechos de ejemplo, pasa `muro check`.

**3/8**
Solo comparo normas que rigen al mismo tiempo: veredicto por periodo (consistente, inconsistente o indeterminado si falta una norma). Si la regla vieja difiere de la ley nueva con la que no coexiste, lo anoto aparte como riesgo de arrastre.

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
Los topes ya no son arrastre incumplido: la RMF 2027 (DOF 29-12-2026) actualiza la 3.13.4 a $5’000,000.00 y las 3.13.10/3.13.11 a $1’000,000.00. Veredicto 2027: consistente.

La 3.13.5 se reescribió y desapareció la fr. II que chocaba con los "pagos definitivos" del 113-E p3 2027. También consistente.

**7/8**
Lo que sí se arrastró: el Décimo Octavo de la RMF 2027 sigue diferiendo e.firma y buzón "a partir del día siguiente al 31 de diciembre de 2027" frente al 113-G fr. II. Y la errata tipográfica «3,13.18.» sigue en el Vigésimo.

Novedades PF: pagos trimestrales (3.13.35) y parcialidades para permanecer (3.13.37).

**8/8**
Siguiente: todo el corpus federal y lintear iniciativas antes de que se aprueben.

Busco fiscalistas, contadores y devs que quieran revisar o colaborar. Artículo completo: [enlace]
Repo del piloto: github.com/doctorcorral/muro-legal-mx
Muro: github.com/murolang/muro
