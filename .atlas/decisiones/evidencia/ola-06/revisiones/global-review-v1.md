# Ola 6, dominio 06. Redes e Infraestructura: siete patrones elevados al rigor de API REST (v1)

La rama sube los siete patrones del dominio (ZTNA, Cuotas de costo, DNS administrado con DNSSEC, Proxy de borde, TLS 1.3, Firewall entre zona de aplicación y datos, Política este-oeste) a 15 a 19 parámetros y casos, 8 o 9 flujos, STRIDE con mitigación, parámetro y caso, un simulador en 127.0.0.1 por patrón y `politica.json`. Regenera el export OSCAL y `Explorar/ATLAS.html`. Los seis hallazgos de la revisión v1 de la tanda 2 quedaron resueltos en a3c36f5, y el cambio de Firewall F06 a STRIDE es coherente en todos los archivos. Las verificaciones mecánicas pasan: `build_oscal.py --check`, `build_diagramas.py --check` y `build_pruebas.py --check` dan 0 desactualizados, `f02.py audit` no tiene errores estructurales ni enlaces rotos, no se pierde ningún ID de flujo, parámetro, caso ni enlace del README frente a origin/main, y una regeneración de `f02.py refresh --apply` en una copia temporal no cambia ningún archivo versionado.

Watch for: (1) cuatro simuladores de la tanda 1 (ZTNA, Cuotas, DNS, Proxy) usan `urllib.request.urlopen` sin `ProxyHandler({})`. Con `HTTP_PROXY` definido, el tráfico a 127.0.0.1 va al proxy y fallan 35 de 37 pruebas en ZTNA y 52 de 54 en DNS; confirmed. Los tres simuladores de la tanda 2 ya lo resuelven y tienen una prueba que lo comprueba. (2) La justificación de Microsegmentación F06 afirma que una consulta suplantada se trata en F01 (V11), pero V11 solo cubre «servicio de política caído, se deniega»; confirmed.

**Verdict**: NEEDS_CHANGES

## High-level view

La tanda 2 queda resuelta. Firewall V06 y V15 vuelven a «debería» y a la afirmación de hecho de SP 800-207, y la nota del README sobre el modo normativo ya describe lo que hace. F06 de Firewall pasó a STRIDE con una fila de suplantación, parámetro «Autenticación propia de la base» y caso V03, y README, `arquitectura.json`, `casos.json`, diagrama (candado en F06) y contadores coinciden. Microsegmentación V01 lleva «Cobertura parcial» en la cláusula del JSON, TLS ya no cita en comillas una traducción, y las justificaciones de TLS F07 y Microsegmentación F06 nombran los criterios de ADR-003.

El cierre de las observaciones de la tanda 1 es parcial. El `ProxyHandler` se agregó solo a los tres simuladores nuevos; los cuatro de la tanda 1 siguen expuestos al entorno, lo que contradice la regla de pruebas solo contra 127.0.0.1 cuando el entorno define un proxy.

OSCAL conserva todos los controles anteriores salvo `sc-7` de Microsegmentación, que se reemplaza por `sc-7.5` y `sc-7.21` tras la corrección declarada en el README de ese patrón. El visor `Explorar/ATLAS.html` coincide con lo que regenera `f02.py refresh`. `Baseline.md` y `contrato.json` quedan alineados en TLS, Firewall y Microsegmentación y sin alinear (declarado en cada README) en ZTNA, Cuotas, DNS y Proxy.

<details>
<summary>Issues (3)</summary>

1. **Simuladores de la tanda 1 sin `ProxyHandler` (confirmed)**: en `test_ztna_simulado.py` (línea 217), `test_cuotas_simulado.py` (208), `test_dns_simulado.py` (260) y `test_proxy_simulado.py` (189), `llamar` usa `urllib.request.urlopen`. Reemplazar por un opener con `ProxyHandler({})` (como en TLS, Firewall y Microsegmentación) y agregar la prueba con `HTTP_PROXY` definido.
2. **Microsegmentación F06 promete cobertura que V11 no da (confirmed)**: `sin_stride` de F06 en `arquitectura.json` y el párrafo de «Flujos sin análisis STRIDE» del README dicen que una consulta suplantada o perdida «se trata en F01 (V11)». V11 solo prueba el fallo cerrado ante servicio caído. Quitar «suplantara o» y dejar «se perdiera», o declarar la suplantación de la respuesta de política como riesgo residual.
3. **`contrato.json` y `Baseline.md` sin alinear en cuatro patrones (confirmed, no bloqueante)**: ZTNA, Cuotas, DNS y Proxy conservan `contrato.json` con F01 a F04 y V01 a V03, y `Baseline.md` sin los parámetros nuevos, mientras que TLS, Firewall y Microsegmentación se alinearon. El README lo declara y hay precedente en la ola 4; alinearlos si el costo es bajo, para que el dominio sea uniforme.

</details>

<details>
<summary>Details</summary>

## Resolución de los hallazgos de la tanda 2

El hallazgo 1 (Firewall V06): la cláusula de «Origen validado por interfaz» ahora dice «debería bloquearse siempre», igual que «should always be blocked» de SP 800-41r1 4.1.1. El hallazgo 2 (V15): la cláusula de «Conexión a la base cifrada» separa el hecho («toda la comunicación se protege») del «debería» («debería hacerse de la forma más segura disponible»), y el párrafo de método del README agrega que los hechos se escriben como afirmación, de modo que la frase «la cláusula conserva should, must y may» ya es verdadera. El hallazgo 4 (Microsegmentación V01): la cláusula de SP 800-207 3.1.2 en `parametros.json` lleva «Cobertura parcial: describe los puntos de aplicación por recurso y no pide denegar por defecto; ese apoyo está en SC-7(5) y AC-4». El hallazgo 5 (TLS): la tabla de respaldo ya no pone la traducción entre comillas. El hallazgo 6 (guion largo del generador) se mantiene como estaba: son las líneas «1 · Negociar» seguidas de una pregunta que produce `build_diagramas.py` y que el resto de los dominios ya tienen en origin/main; no hay otro guion largo en el texto agregado a mano (los únicos restantes son los «F01–F09» con guion corto y esas líneas generadas).

El hallazgo 3 se resolvió en dos direcciones. Firewall F06 pasó a STRIDE: `arquitectura.json` marca el flujo `confidencial: true` y agrega la fila S (la base acepta una conexión sin validar la credencial) con el parámetro «Autenticación propia de la base» y el caso V03; el README tiene la fila en la tabla STRIDE, el candado en el diagrama de flujo y de secuencia, el criterio por flujo en «siete de ocho», y se quitó el párrafo de F06 de «Flujos sin análisis STRIDE». `casos.json` V03 ya listaba ese parámetro, `diagrama.json` se regenera sin diferencia, `politica.json` no cambia porque la regla ya mapeaba parámetro a caso, y el simulador y `test_politica.py` pasan (84 pruebas). Para TLS F07 y Microsegmentación F06 se explicitó el criterio de ADR-003; la frase señalada en el Issue 2 es el único defecto.

## Simuladores sin aislamiento del entorno en la tanda 1

Los tres simuladores de la tanda 2 usan un opener con `ProxyHandler({})`. Los cuatro de la tanda 1 abren `http://127.0.0.1:<puerto>/<op>` con `urllib.request.urlopen`, que respeta `HTTP_PROXY` y `http_proxy`. Ejecuté ZTNA, DNS y Firewall bajo `env -i` con `HTTP_PROXY=http://127.0.0.1:9`: ZTNA falla 35 de 37, DNS falla 52 de 54 y Firewall pasa 46 de 46. En un entorno con proxy corporativo, el tráfico del laboratorio sale hacia ese proxy y las pruebas fallan o dependen de la regla `no_proxy`. La suite del repositorio las corre con `env -i` y por eso pasan (154 con rc=0). Es una observación de la tanda 1 que la tanda 2 corrigió solo en sus tres patrones; el cambio en los otros cuatro son unas pocas líneas por archivo.

## Justificación de F06 en Microsegmentación

El texto nuevo justifica que la consulta de política no es administrativa ni lleva credenciales, pero termina diciendo que, si la consulta se suplantara o se perdiera, el fallo se trata en F01 (V11). V11 («Servicio de política caído», criterio «Se deniega») cubre solo la pérdida. Una respuesta de política falsificada entre el punto de aplicación y el de decisión, ambos dentro de la zona del enforcement, no tiene fila ni caso, y el riesgo residual ya declarado (host comprometido) no la nombra. Basta ajustar la frase.

## OSCAL, visor y pérdidas de ID

`build_oscal.py --check` da 0 desactualizados. El diff del export agrega 304 líneas y quita 9, sin quitar ningún componente, y cada patrón conserva los controles de origin/main con una excepción: Microsegmentación pierde `sc-7` y gana `sc-7.5` y `sc-7.21`, consistente con la corrección que el README registra («Política por identidad» ya no cita SC-7(5) y V01 se apoya en SC-7(5) y AC-4). Los controles que cita cada `parametros.json` aparecen en el componente de su patrón, incluidas las mejoras (`ia-2.2`, `sc-8.1` en ZTNA). `diffest.py comparar` contra el snapshot anterior no reporta flujos, casos ni enlaces quitados, y ningún nombre de parámetro se perdió en los siete patrones. `Explorar/ATLAS.html` es el que produce `f02.py refresh --apply` sobre una copia del HEAD (el único archivo nuevo, `.atlas/feature-02/derived/`, es una salida sin versionar). La métrica de brechas da 0 incoherencias, 0 parámetros sin fundamento y 0 `stride_sin_caso` en los siete; las 10 citas sospechosas de Cuotas son el falso positivo de OWASP fuera de «Seguridad de APIs» ya documentado en las notas, y las fuentes no registradas (`www.rfc-editor.org`) están declaradas en cada cláusula.

## Observaciones de la tanda 1

Cuotas y DNS ya no tienen flujos sin STRIDE y Proxy F06 desapareció de los sin análisis, de modo que el criterio «decide algo» solo queda en ZTNA F07 (con su riesgo residual y referencia a SP 800-207 5.1), Proxy F05 (tráfico descifrado, con el riesgo declarado) y Firewall F05, aceptables. Los topes de los casos de DNS V12 (300 s), V13 (100) y V15 (7 a 90 días) rodean valores marcados «laboratorio» y no tienen fuente, pero no se presentan como normativos; no ameritan un cambio. `Baseline.md` y `contrato.json` desactualizados en la tanda 1 se cuentan en el Issue 3. El `ProxyHandler` es el único punto que merece corregirse ahora.

## Pruebas y aislamiento

Todos los servidores se atan a 127.0.0.1 con puerto 0 y los «hosts» son cadenas. Ningún archivo de pruebas importa `socket`, `subprocess` ni `requests`. La suite completa de la rama (154 ejecuciones, todas rc=0) se corrió a los cuatro segundos del último commit; repetí las pruebas de Firewall (84 con `test_politica.py`).

</details>

<details>
<summary>File map</summary>

71 archivos frente a origin/main (6204e24), todos bajo `06. Redes e Infraestructura/<capacidad>/Patrones/<patrón>/`, más `.atlas/oscal/atlas-component-definition.json` y `Explorar/ATLAS.html`. Cada patrón modifica README.md, Validacion.md, arquitectura.json, casos.json, config.yaml, diagrama.json y parametros.json, modifica `politica.json` (en Proxy es nuevo) y agrega `pruebas/test_*_simulado.py`; TLS, Firewall y Microsegmentación también modifican Baseline.md y contrato.json.

- Commits: be9b1ac (ZTNA), bd20c22 (Cuotas), d825a10 (DNS), edf846f (Proxy), fca19f3 (TLS), 4a7ebc4 (Firewall), 2fea8d2 (Microsegmentación), a3c36f5 (fix de la tanda 2: ocho archivos de TLS, Firewall y Microsegmentación), 67120fc (OSCAL), 3adddda (visor).
- Diff completo: `git diff origin/main` en `/projects/sandbox/atlas-wt/ola-06-redes`; el fix de la tanda 2 con `git show a3c36f5`.

</details>

**Verdict**: NEEDS_CHANGES
