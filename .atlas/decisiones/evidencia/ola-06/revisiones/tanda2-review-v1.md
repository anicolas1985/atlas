# Tanda 2 de la ola 6, dominio 06. Redes e Infraestructura: TLS 1.3 con validación de nombre, Firewall entre zona de aplicación y datos, Política este-oeste por identidad de workload (v1)

La tanda sube tres patrones de 4 o 5 parámetros y casos manuales a 16 o 17 parámetros y casos, con 8 o 9 flujos, STRIDE con mitigación, parámetro y caso, un simulador en 127.0.0.1 por patrón y `politica.json`. Conservan todos los IDs de flujos, parámetros y casos y todos los enlaces del README (`diffest.py comparar`: solo altas y cambios). Contrasté con el texto real las citas de RFC 8446, 9325 y 9525, NIST SP 800-52r2, SP 800-41r1, SP 800-207 y SPIFFE X509-SVID y SPIFFE-ID, y casi todas se sostienen. Las pruebas pasan bajo `env -i` (89, 84 y 89 pruebas en total por patrón, con `test_politica.py`) y la mutación de `config.yaml` mata todo valor relajado salvo metadatos.

Watch for: (1) dos cláusulas de Firewall suben un «should» de la fuente a «debe» (SP 800-41r1 4.1.1 y SP 800-207 principio 2) mientras el README afirma que conserva el modo; confirmed. (2) Firewall F06 (la base valida credenciales) queda `sin_stride` por estar en una sola zona aunque toca credenciales, y ADR-003 usa criterios disyuntivos; likely. (3) Microsegmentación V01 cita SP 800-207 3.1.2 como respaldo de «denegar por defecto» y esa sección no lo dice; el README lo admite, `parametros.json` no; confirmed.

Los 8 flujos de Firewall y de Microsegmentación (umbral 9) son razonables: cada flujo es un camino distinto del patrón y no se agregó ninguno artificial.

**Verdict**: NEEDS_CHANGES

## High-level view

TLS 1.3 es el patrón mejor fundamentado de la tanda. Las citas de RFC y de SP 800-52r2 que contrasté coinciden con el texto, los MUST y SHOULD se conservan, el host `www.rfc-editor.org` y `nvlpubs.nist.gov` se declaran «fuente no registrada» y la discrepancia con RFC 9325 (que exige soportar TLS 1.2, mientras el patrón lo trata como excepción) está escrita en la cláusula y en las notas. Su único flujo sin STRIDE (F07, comparación de nombre dentro del cliente) tiene razón y riesgo residual.

Firewall repite el método con SP 800-41r1 y SP 800-207. Las cláusulas se sostienen en contenido, pero dos pasan de «should» a «debe», y F06 se declara sin STRIDE con un criterio de zona que ADR-003 no usa como única salida. Los parámetros de valor propio (vigencia de 180 días, 10 denegaciones, siete campos) son hipótesis y lo dicen.

Microsegmentación es la más honesta sobre lo que falta: la tabla «Qué respalda cada cita y qué falta» marca una corrección propia (la versión anterior citaba SC-7(5) para «Política por identidad») y siete hipótesis de valor o de mecanismo. Queda un parámetro cuyo respaldo en SP 800-207 no es el que su nombre sugiere.

Los tres simuladores escuchan solo en 127.0.0.1, usan un cliente HTTP con `ProxyHandler({})` y una prueba con `HTTP_PROXY` definido lo comprueba, lo que cierra la observación 3 de la tanda 1. `audit.exclude` ya se cubre con sus tres elementos. Las mutaciones que sobreviven son metadatos y seis valores donde el mutante no es una relajación real.

<details>
<summary>Issues (6)</summary>

1. **«Should» convertido en «debe» en Firewall V06 (confirmed)**: la cláusula de «Origen validado por interfaz» dice que el tráfico con direcciones inválidas «debe bloquearse siempre»; SP 800-41r1 4.1.1 dice «should always be blocked». Cambiar a «debería bloquearse siempre» y mantener la nota de que el texto trata del perímetro.
2. **«Should» convertido en «deben» en Firewall V15 (confirmed)**: «todas las comunicaciones deben protegerse...» cita SP 800-207 (2.1, principio 2). La fuente afirma «All communication is secured» y agrega «should be done in the most secure manner available». Reescribir con «deberían» o «se protegen» según la frase de origen. Revisar el párrafo del README que dice conservar «should», «must» y «may» (línea 478 del README de Firewall), porque hoy es falso para estas dos cláusulas.
3. **Firewall F06 sin STRIDE con credenciales en juego (likely)**: F06 («autenticar la conexión», C a BAS) lleva las credenciales de la aplicación. ADR-003 pide STRIDE si el flujo cruza un límite, toca identidad o secretos, o es administrativo; basta uno. Agregar una fila (por ejemplo S: la base acepta una conexión sin validar la credencial) con parámetro «Autenticación propia de la base» y caso V03, o justificar por qué F02 ya la cubre. Misma revisión, con confianza possible, para Microsegmentación F06 (consulta de política por identidad de workload) y TLS F07 (comparación de nombre), que son decisiones sobre identidad dentro de una zona.
4. **Respaldo débil de Microsegmentación V01 en `parametros.json` (confirmed)**: «Denegación por defecto» cita SP 800-207 3.1.2, que describe puertas de enlace y agentes por recurso y no pide denegar por defecto. El README lo admite, pero la cláusula del JSON no lleva «Cobertura parcial». Agregar esa frase a la cláusula (el apoyo real es SC-7(5) y AC-4) o quitar la cita.
5. **Cita traducida entre comillas en TLS (possible)**: la tabla de respaldo del README de TLS escribe «en general no debería aceptarse» entre comillas para SP 800-52r2 3.6, cuyo original en inglés es «In general, 0-RTT data should not be accepted by the server». Quitar las comillas o citar el inglés.
6. **Guion largo generado en el recorrido (possible)**: las líneas «1 · Negociar» seguidas de una pregunta de TLS y Microsegmentación (diez líneas en total) llevan un guion largo y las produce `build_diagramas.py` línea 182, por lo que no se editan a mano sin romper `--check`. Cambiar el generador si la regla de «sin em dashes» incluye bloques derivados; no es una falla de la tanda.

</details>

<details>
<summary>Details</summary>

## Cláusulas de Firewall que suben el modo normativo

El README de Firewall dice que, cuando la fuente usa «should», «must» o «may», la cláusula lo conserva. Dos cláusulas no lo cumplen. En «Origen validado por interfaz», SP 800-41r1 4.1.1 escribe «Traffic with invalid source or destination addresses should always be blocked, regardless of the firewall location», y el JSON lo traduce como «debe bloquearse siempre, esté donde esté el firewall». La segunda mitad de la misma cláusula sí conserva «debería». En «Conexión a la base cifrada», SP 800-207 dice en el principio 2 «All communication is secured regardless of network location» y luego «All communication should be done in the most secure manner available, protect confidentiality and integrity, and provide source authentication»; el JSON escribe «deben protegerse... de la forma más segura disponible». En un patrón `advisory` la diferencia importa porque «debe» se lee como exigencia de la fuente y el parámetro ya queda marcado `revisada`, no `hipotesis`.

El resto de las cláusulas de SP 800-41r1 coincide con el texto: denegación por defecto para TCP y UDP entrantes (4.1.3), reglas «as specific as possible» (5.2.2), IPv6 nativo y tunelizado bloqueado si no se usa (4.1.2), cambios bajo gestión formal de configuración con registro mínimo y restricciones sobre quién cambia las reglas y desde qué direcciones (5.5), revisión periódica (5.5), el registro de denegaciones como decisión caso por caso (5.2.3), la identidad en los registros (4.3) y las alertas en tiempo real por cambios o desactivación de reglas (5.2.3). Las tres cláusulas «Cobertura parcial» (denegación de salida, 180 días, 10 denegaciones) declaran con precisión que la fuente no fija ese valor.

## Criterio de flujos sin STRIDE

TLS declara F07 sin STRIDE y justifica que el certificado llega por F01; los riesgos de nombre y comodines tienen filas en F01 con V05 y V09. Firewall declara F05 (almacén de reglas al motor, ambos en la zona del firewall; el contenido se analiza en F07) y F06. Microsegmentación declara F06. El problema es el criterio. ADR-003 enumera tres condiciones separadas por «o»: cruzar un límite de confianza, tocar identidad, secretos o datos sensibles, o ser administrativo. F05 de Firewall solo pasa reglas ya aprobadas y se sostiene por zona. F06 de Firewall es otra cosa: la base valida las credenciales de la aplicación, y esa validación es el control cuyo fallo describe la amenaza de F02 («la red permite, la base no autentica»). Declararla sin STRIDE porque ambos componentes están en la zona de datos deja sin fila una amenaza propia de ese paso (aceptar una conexión sin comprobar la credencial, o con una credencial vencida). Microsegmentación F06 y TLS F07 comparten la forma, pero su amenaza principal sí tiene fila en F01 de cada patrón, por eso quedan en possible.

## Ocho flujos frente al umbral de nueve

El umbral de `Estandar-de-profundidad.md` se fijó «por debajo de API REST a propósito» y «sin inventar relleno». Firewall tiene los flujos de conexión, paso a la base, respuesta, registro, cambio de regla, carga de reglas, autenticación de la base y salida de la zona de datos. Microsegmentación tiene conexión, emisión de identidad, consulta de política, paso al backend, respuesta, registro, cambio de política y consulta de revocación. No hay un camino de datos o de control que falte, y cualquier flujo adicional sería un subflujo del mismo mensaje. Las notas de cada patrón registran el motivo del 8, el README muestra los 8 y la métrica de brechas no pierde nada (`flujos_sin_stride`: 0). Recomiendo aceptar la excepción. Convendría copiar la frase de las notas al README o a `Validacion.md` de los dos patrones para que no dependa de un archivo fuera del repositorio.

## Respaldo de Microsegmentación

Las citas de SP 800-207 (2.1 principios 3, 4 y 6, 3.4.1 requisito 2, 7.3.6) y de SPIFFE (X509-SVID 5: `cA` falso, `keyCertSign` y `cRLSign` sin activar, esquema `spiffe`, ruta no raíz, más de un URI SAN se rechaza; SPIFFE-ID: vigencia limitada y revocación lenta porque deben vencer todos los SVID) coinciden con el texto, con MUST conservados. La corrección declarada de «Política por identidad» (antes SC-7(5)) mejora el patrón.

Queda V01. «Denegación por defecto» tiene SC-7(5) y AC-4, que sí lo piden, y SP 800-207 3.1.2, que no. Como el párrafo del README admite que 3.1.2 «no dice denegar por defecto con esas palabras», basta trasladar esa salvedad a la cláusula del JSON, que es lo que lee el visor y la medición. Las OSA (SP-017 y SP-029) se mapean con IDs de amenaza que existen en las tarjetas locales (T-ZTA-001, 002, 010; T-NZ-001, 006) y con licencia citada; SP-029 aparece en TLS con la salvedad de que no es un patrón de TLS.

## Pruebas: aislamiento y sensibilidad a la reversión

Los tres simuladores atan el servidor a 127.0.0.1 con puerto 0, usan `SIN_PROXY` y no importan `socket`, `subprocess` ni `requests`. Los «hosts» como `api.lab.example` son cadenas de un diccionario. Cada criterio de caso se prueba contra el conjunto conforme y contra variantes relajadas de `config.yaml`.

Para medir sensibilidad copié cada patrón a un directorio temporal, mutué una hoja de `config.yaml` por vez (valor, elemento de lista o lista vacía) y corrí el simulador (94 mutantes). Sobreviven los metadatos (`status`, `authority`, `environment`) y seis valores donde el mutante es un texto inválido, no una relajación real: `tls.legacy_exception` y `tls.session_key_logging` en TLS (los variantes `open` y `enabled` de las pruebas sí los matan), y `direction`, `identity_source`, `rollout_stage` y `cert_lifetime_minutes` en Microsegmentación (la vigencia duplicada queda dentro del tope de laboratorio de 5 a 1440 minutos que declara el README). No hay mutantes vivos en `audit.exclude`, por lo que la observación 6 de la tanda 1 está resuelta.

## Resultados de las verificaciones

`f02.py audit` no reporta errores estructurales ni enlaces sin resolver; `build_diagramas.py --check` y `build_pruebas.py --check` informan 0 desactualizados; `build_oscal.py --check` informa 1 desactualizado, que es el fallo esperado hasta el cierre. Los controles NIST de cada etiqueta de diagrama coinciden con los que citan los parámetros (en Firewall, SC-7 es anterior a la tanda). `--brechas` da puntaje 12,0 en TLS (12 citas de `www.rfc-editor.org` declaradas «fuente no registrada») y 0,0 en Firewall y Microsegmentación, sin incoherencias ni citas sospechosas. No se agregaron guiones largos en texto escrito a mano (solo los del generador, ver Issues 6).

## Citas contrastadas

Leí el texto completo de RFC 8446 (4.1.3, 4.4.3, 8), RFC 9325 (3.1.1, 3.2, 3.7, 3.10, 7.1, 7.5), RFC 9525 (4.1, 6.1.1, 6.3, 6.6, 7.1), SP 800-52r2 (resumen, 3.1, 3.2, 3.6, 4.5.1, 4.5.2), SP 800-41r1 (resumen, 4.1.1 a 4.1.3, 4.3, 5.2.2, 5.2.3, 5.5), SP 800-207 (2.1, 3.4.1, 7.3.6), X509-SVID (5) y SPIFFE-ID (vigencia y revocación), más las tarjetas OSA locales. No contrasté SP 800-53 más allá de los títulos de control (el catálogo OSCAL local lo cubre según las notas), la sección 3.1.2 de SP 800-207 más allá de su lectura general, ni las secciones 5.1 y 5.2 de SPIFFE por número.

</details>

<details>
<summary>File map</summary>

Tres directorios en `06. Redes e Infraestructura/<capacidad>/Patrones/<patrón>/`, comparados contra `edf846f` (fin de la tanda 1) con `git diff edf846f..2fea8d2`. Commits: fca19f3 (TLS), 4a7ebc4 (Firewall), 2fea8d2 (Microsegmentación). Todos modifican README.md, Validacion.md, Baseline.md, arquitectura.json, casos.json, config.yaml, contrato.json, diagrama.json, parametros.json y politica.json, y agregan `pruebas/test_*_simulado.py`:

- Comunicaciones Seguras / TLS 1.3 con validación de nombre: 17 parámetros, 17 casos, 9 flujos (F07 sin STRIDE; F08 y F09 nuevos), 18 filas STRIDE, 19 reglas de política, 49 pruebas de simulador. Bloque de diagrama con 10 controles NIST.
- Segmentación / Firewall entre zona de aplicación y datos: 16 parámetros, 16 casos, 8 flujos (F05 y F06 sin STRIDE; F07 y F08 nuevos), 17 filas STRIDE, 18 reglas, 46 pruebas.
- Microsegmentación / Política este-oeste por identidad de workload: 17 parámetros, 17 casos, 8 flujos (F06 sin STRIDE; F07 y F08 nuevos), 18 filas STRIDE, 21 reglas, 47 pruebas.

Diff completo: `git diff edf846f..2fea8d2` en `/projects/sandbox/atlas-wt/ola-06-redes`. Notas de la tanda en `.agents/tasks/rigor-resto/ola6/notas/`.

</details>

**Verdict**: NEEDS_CHANGES
