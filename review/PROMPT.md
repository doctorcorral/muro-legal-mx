Revisa a fondo y con escepticismo el piloto RESICO (personas físicas, LISR arts. 113-E a 113-J, RMF 2026 regla 3.13) de este repo. Escribe tu revisión en español en review/REVISION_GROK_XHIGH.md. No modifiques ningún otro archivo, no hagas commit ni push.

Revisa:
1. Fidelidad jurídica de muro/resico_113E.muro contra el texto de corpus/ y articles/: elegibilidad (113-E y exclusiones de 113-E/113-F), tabla mensual y tope de 3,500,000 (texto vigente 2026) frente a la reforma DOF 13-11-2026 (5,000,000 y exención agrícola 1,000,000 desde 1-ene-2027), redondeo CFF art. 20 (¿es correcto truncar al centavo antes de ajustar?), y qué falta (plazo del día 17, retención de 1.25 %, declaración anual).
2. Las 11 banderas de graph/flags.json: para cada una di si es una inconsistencia real, un falso positivo o algo discutible, citando artículo, regla y renglón. Pon atención especial a la bandera 10 (posible error de transcripción de Diputados del decreto de 13-11-2026).
3. Corrección técnica en Muro: usos de spec, evidence, param y ν; si las pruebas demuestran lo que DESIGN.md afirma; los ejemplos de muro/hechos.muro y emitidos/. Si muro no está instalado, puedes instalar muro v0.27.1 con mise (github:murolang/muro) para correr `muro check`, pero no es obligatorio.
4. Los borradores de difusion/ (articulo.md, hilo_x.md, escrito_prodecon.md): afirmaciones que excedan la evidencia, errores de cita y tono.
Termina con una lista priorizada de correcciones (crítico, importante, menor).
