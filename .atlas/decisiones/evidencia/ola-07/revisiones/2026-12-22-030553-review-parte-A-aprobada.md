# Revisión independiente v2 de la tanda 4 (dominio 07): extracto aprobado

Extracto de la revisión `2026-12-22-030553-review.md`. Se copia solo la parte A (v2 de la tanda 4: Pull request protegido, Prueba reproducible de autorización de objeto y Evaluación de política con excepciones acotadas, commits 15f4d76, 5cf89ca, 7ad1ed9 y b59c454). La parte B (tanda 5) tuvo veredicto NEEDS_CHANGES y no se incluye; el archivo completo, con la parte B y su veredicto NEEDS_CHANGES, está en `2026-12-22-030553-review.md` de esta carpeta; la v3 aprobada está en `2026-12-22-031103-review.md`.

**Verdict (parte A, v2 de la tanda 4)**: APPROVED

Resumen de la revisión: los seis issues de la v1 quedaron resueltos. `test_aislamiento_objeto.py` ya no sigue redirecciones y lo comprueba una prueba nueva que falla si se restaura el seguimiento. El modo laboratorio exige todas las variables `LAB_*`. PR protegido y Gates declaran F05 y F06 como excepciones de ADR-003. La redacción se alineó en los tres textos. Quedaba como nota menor que las correcciones no tenían un documento `ajustes-tanda-4.md` (ya escrito en las notas de la tarea).

### Parte A: cómo quedó cada issue de la revisión v1

El seguimiento de redirecciones se resolvió con un manejador que devuelve el 3xx como resultado (`_SinRedirecciones`), y `pedir()` abre las conexiones con ese manejador. La prueba nueva `test_redireccion_a_otro_host_no_se_sigue_ni_reenvia_el_token` levanta un origen que redirige a `localhost` y comprueba que el destino recibe cero peticiones y que la evaluación da «inconcluso». Con `_ABRIR = urllib.request.urlopen` en una copia fuera del repositorio, esa prueba falla (1 fallida, 9 pasan, 1 omitida), así que no es tautológica. El resultado completo es 10 pruebas pasan y 1 omitida, como dice el README, más las 21 de política.

El modo laboratorio ahora se omite si falta cualquiera de las siete variables (`LAB_BASE_URL`, `LAB_TOKEN_A`, `LAB_OBJETO_A`, `LAB_OBJETO_B`, `LAB_MARCAS_A`, `LAB_MARCAS_B`, `LAB_HOSTS`), con el motivo listando las faltantes, y pasa las marcas propias a `evaluar`. Llamé a `evaluar` contra los servidores simulados con marcas propias erróneas y da «inconcluso»; con las correctas, «pasa» contra el conforme y «falla» contra el que no comprueba el objeto.

PR protegido F05 y Gates F06 pasan a «Excepción declarada del patrón», con la lectura de ADR-003 y la razón. Security Testing F05 hace lo mismo. En Gates, la amenaza de la fila F06 T se reescribió («la consulta devuelve la excepción de otro hallazgo o de otro digest porque empareja solo por control») y la razón explica qué la distingue de F02 E, en README y `arquitectura.json`. En Security Testing, la fila F06 I cambió su amenaza a «salida o artefactos de la ejecución del ejecutor». Sigue usando el parámetro y el caso de F04 I (V04), pero son flujos distintos (del emisor al ejecutor frente al registro) y V04 ya pide revisar «la ejecución con tokens de prueba». Lo doy por resuelto.

La redacción (zona «Resultados», «Dos citas de OWASP API Security», `Validacion.md` con los dos scripts, banner «sin ejecución contra entornos reales») y las fichas («revisión independiente: en corrección») quedaron alineadas. Falta una nota `ajustes-tanda-4.md`; las correcciones solo constan en los mensajes de commit (issue 7).
