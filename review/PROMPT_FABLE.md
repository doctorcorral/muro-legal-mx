Eres un revisor externo, muy exigente, de la versión v1.0 (tag `v1.0`) de este repositorio: la formalización en Muro del RESICO para personas físicas (LISR arts. 113-E a 113-J según el texto vigente en 2026, CFF arts. 12 y 20, y RMF 2026 regla 3.13). El estándar es que la formalización sea impecable; tu trabajo es encontrar cualquier cosa que no lo sea. Escribe tu revisión en español en `review/REVISION_FABLE_V1.md`. No modifiques ningún otro archivo ni hagas commit o push.

Lee primero `DESIGN.md` (en especial §0, alcance de v1.0, e interpretaciones abiertas) y `README.md`. Ya hubo una revisión previa, aplicada (`review/REVISION_GROK_XHIGH.md`); no la repitas, ve más allá.

Revisa:
1. Fidelidad jurídica, artículo por artículo y regla por regla, de `muro/resico_113E.muro` contra el texto literal en `corpus/` y `articles/`. Cualquier diferencia entre lo que dice la ley o la regla y lo que computa el código, aunque sea en un límite, una conjunción, un «o»/«y», un inclusivo o estricto, un caso no previsto o un orden de evaluación. Separa ley de RMF.
2. Las decisiones de lectura (DESIGN §2.2) y las tres interpretaciones abiertas: ¿son defendibles?, ¿hay una lectura más fiel?, ¿falta declarar alguna decisión implícita en el código?
3. El plazo con el CFF art. 12 y el calendario inyectado: ¿es correcta la regla de corrimiento?, ¿y la prórroga del viernes con pago en banco?
4. Corrección técnica en Muro: que las especificaciones (`spec`) digan lo que DESIGN afirma, que las pruebas `refl` y coinductivas prueben lo que dicen probar, que no haya pruebas vacías o tautológicas, y que las negativas detecten errores reales. Puedes correr `~/.local/share/mise/installs/github-murolang-muro/0.27.8/muro check muro/hechos.muro`, el script `scripts/verificar_citas.py --md` y hacer mutaciones en copias bajo /tmp (nunca en el repo).
5. Las banderas (`graph/flags.json`) y los borradores de `difusion/`: afirmaciones que excedan la evidencia, citas mal hechas, tono.
6. ¿Es correcto lo que se declara fuera de alcance, o algo esencial para el RESICO mensual de 2026 quedó fuera sin decirlo?

Para cada hallazgo, cita archivo y línea, y el texto legal exacto con su ubicación. Distingue error, omisión, decisión discutible y estilo. Termina con un veredicto (¿v1.0 es apta para publicarse como formalización fiel del alcance declarado?) y una lista priorizada (bloqueante, importante, menor).
