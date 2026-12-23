# Tanda 1 de la ola 6, dominio 06. Redes e Infraestructura: ZTNA, Cuotas de costo, Resolver DNSSEC y proxy de borde (v1)

La tanda sube cuatro patrones de 4 o 5 parámetros y casos manuales a 15 a 19 parámetros y casos, con 9 flujos cada uno, STRIDE con mitigación, parámetro y caso, un simulador en 127.0.0.1 por patrón (`pruebas/test_*_simulado.py`) y `politica.json`. Los IDs previos de flujos, parámetros, casos, enlaces y encabezados del README se conservan. Las citas que contrasté contra el texto real (RFC 4035, 5011, 7858, 6585, 9110, SP 800-81 Rev.3, SP 800-41 Rev.1, SP 800-207) se sostienen, con MUST/SHOULD conservados y hosts no registrados declarados. Las pruebas pasan (73, 80, 98 y 83) y los mutantes de `config.yaml` (27 a 35 por patrón) mueren salvo metadatos y unos pocos valores.

Watch for: (1) STRIDE aplicado por criterio propio ("decide") a flujos internos en Cuotas y DNS, y trato desigual de flujos dentro del proxy (F05 `sin_stride`, F06 con STRIDE); likely. (2) Los simuladores usan `urllib` sin `ProxyHandler({})`: con `HTTP_PROXY` definido, la llamada a 127.0.0.1 va al proxy; likely. (3) `Baseline.md` y `contrato.json` quedaron con 3 a 4 parámetros viejos frente a 15 a 19 en `parametros.json`; confirmed.

**Verdict**: APPROVED

## High-level view

La aplicación de STRIDE es el punto más discutible. ZTNA y proxy declaran un flujo `sin_stride` con razón y riesgo residual. Cuotas y DNS declaran "Ninguno" y justifican F05 a F07 con "decide algo", criterio que no figura en ADR-002 y que hace que flujos dentro de una misma zona lleven amenazas.

Las pruebas detectan cambios de valores, pero su aislamiento a 127.0.0.1 depende del entorno por el cliente HTTP. `Baseline.md` y `contrato.json` no se alinearon y quedan desfasados, como declaran las notas.

<details>
<summary>Issues (7)</summary>

1. **STRIDE por "decide" en Cuotas y DNS (likely)** — F05 (almacén de cuotas), F06 (caché), F07 (cuota de costo) en Cuotas, y F05, F06, F07 en DNS, están en la misma zona que su origen o no tocan identidad, secretos ni administración; el README los justifica con "decide qué...". Para cada uno, demostrar el criterio ADR-002 (límite, identidad, secreto, dato sensible, administración) o pasarlo a `sin_stride` con razón y riesgo residual. F06 de Cuotas (respuesta autenticada de otro cliente) sí toca datos sensibles y se sostiene.
2. **Proxy F05 frente a F06 (likely)** — F05 (TLS a motor de reglas) es `sin_stride` por estar dentro del proxy, pero F06 (B a WAF, zona BOR) lleva STRIDE de elevación en el mismo proxy. Unificar el criterio: declarar F06 `sin_stride` o justificar por qué la inspección cruza un límite.
3. **`urllib` sin bypass de proxy (likely)** — los cuatro simuladores llaman a `http://127.0.0.1:<puerto>` con `urllib.request.urlopen`, que respeta `HTTP_PROXY`. Con esa variable definida, probé DNS con `HTTP_PROXY=http://10.255.255.1:3128` y la corrida se colgó tras la primera prueba. Usar `urllib.request.build_opener(urllib.request.ProxyHandler({}))` en los cuatro `Cliente`.
4. **Baseline.md y contrato.json desfasados (confirmed)** — `Baseline.md` de Cuotas lista 3 parámetros (`lab_quota_per_minute`, `lab_retry_after_seconds`, `threshold`) frente a 14 en `config.yaml`; `contrato.json` numera sus pruebas con otro criterio. Las notas lo declaran. Regenerar o registrar como deuda en el FEAT.
5. **Cotas inventadas en criterios de casos (possible)** — DNS V12 ("TTL de config.yaml no pasa de 300 s"), V13 (umbral "no pasa de 100") y V15 (retención "entre 7 y 90 días") fijan límites sin fuente; los parámetros asociados son hipótesis de laboratorio. Declarar esos topes como valores de laboratorio en `casos.json` o quitarlos. Faltaría confirmar si el test los impone (no lo verifiqué línea por línea).
6. **Mutaciones sobrevivientes en config (confirmed, menor)** — aparte de metadatos (`status`, `authority`, `environment`), sobreviven `audit.exclude[2]` (`session_contents`) en los cuatro patrones, `ddos.lab_retry_after_seconds` en Cuotas (el test solo exige 1 a 3600) y `dns.resolver_redundancy` subido a 27 en DNS. Agregar aserciones para el tercer elemento de `audit.exclude`; el resto es aceptable como valor de laboratorio.
7. **Observaciones conocidas del orquestador (no bloquean)** — Cuotas queda en 22,0 por la heurística "API Security fuera de Seguridad de APIs" y por RFC 6585/9110/9111 no registrados; SP 800-81 Rev.3 reemplaza a Rev.2 retirada. Decidir si se registran los RFC en `sources.json` (propuesta en las notas).

</details>

<details>
<summary>Details</summary>

## Criterio de STRIDE en flujos internos de Cuotas y DNS

ZTNA declara F07 (motor de política dentro de la zona del broker) como `sin_stride` con razón y riesgo residual, y el proxy hace lo mismo con F05. Cuotas y DNS, en cambio, terminan con 9 flujos y 9 con STRIDE, y la sección "Flujos sin análisis STRIDE" dice "Ninguno. F05, F06 y F07 estaban sin análisis en la versión anterior y ahora lo tienen". El argumento es que cada flujo "decide" algo (si hay cuota, qué se comparte, qué se cachea). Ese no es un criterio de ADR-002: un flujo con decisión interna sin límite de confianza, identidad, secreto, dato sensible ni acción administrativa debería ir a `sin_stride`. Dentro de esos flujos, F06 de Cuotas se sostiene (la caché puede servir datos autenticados de otro cliente) y F08 de DNS, F06 de DNS (cadena de confianza) y F09 (hora) tocan material de confianza; el resto es discutible. El efecto práctico es que se agregan filas de amenaza y parámetros por completitud más que por riesgo real, justo lo que la regla "no inventar amenazas" pretende evitar. Confianza: likely, porque no leí cada razón contra ADR-002 completo.

## Inconsistencia dentro del proxy de borde

F05 va de la terminación TLS (`TLS`) al motor de reglas (`B`) y se declara sin STRIDE porque ocurre dentro del proxy. F06 va de `B` al nodo `WAF`, ambos en la zona `BOR`, y lleva una fila de elevación de privilegios (Modo del WAF, V11). La amenaza (explotar una falla conocida de la aplicación) existe, pero se origina en F01, que cruza el límite; en F06 es el efecto de una regla mal configurada. Mantener F06 con STRIDE exige argumentar el límite de confianza, o declararlo `sin_stride` con el riesgo residual de reglas en modo solo detección.

## Pruebas: aislamiento a 127.0.0.1 y capacidad de detectar reversiones

Cada simulador levanta un `ThreadingHTTPServer` en 127.0.0.1 con puerto 0, lee `config.yaml`, y cada caso se corre contra la configuración y contra variantes relajadas que deben fallar. Eso funciona: mutar cada valor de `config.yaml` (27 a 35 mutantes por patrón) solo dejó vivos los tres metadatos y un elemento de `audit.exclude`, más dos valores de laboratorio sin umbral (Cuotas `lab_retry_after_seconds`, DNS `resolver_redundancy` subido). Ninguna prueba abre sockets hacia fuera ni resuelve nombres, pero el cliente HTTP usa `urllib` sin `ProxyHandler({})`. Con un `HTTP_PROXY` definido, la petición a 127.0.0.1 se envía al proxy configurado (probado: la corrida de DNS se colgó con una dirección inalcanzable). Corre limpio bajo `env -i`, como pide la regla, pero la defensa depende del entorno, no del código.

## Alcance de la contrastación de citas

Contrasté contra el texto original: RFC 4035 4.4, 4.7 y 5.5; RFC 5011 2.2 y 2.4.1; RFC 7858 3.1; RFC 6585 4; RFC 9110 10.2.3; SP 800-81 Rev.3 (bloqueo de DoT, DoH y DoQ, hora, recursión interna, entropía); SP 800-41 Rev.1 (2.1.4, 4.2, 5.5); SP 800-207 (tenets). No encontré discrepancias. Sin contrastar por mí: el resto de SP 800-207, OWASP API4, RFC 8484, RFC 9112 y RFC 7239.

## Artefactos auxiliares sin alinear

`Baseline.md` y `contrato.json` no se tocaron en ningún patrón. Baseline de Cuotas conserva tres parámetros con la cabecera "Valores marcados lab o example son hipótesis" y no incluye `quota_key`, `max_body_bytes`, `cost_quota_per_minute` ni los otros once nuevos. La nota de Cuotas lo declara como discrepancia deliberada para no romper IDs. Como el README enlaza a ambos archivos, un lector que abra Baseline ve una política más pobre que la del patrón.

</details>

<details>
<summary>File map</summary>

Cuatro directorios en `06. Redes e Infraestructura/<capacidad>/Patrones/<patrón>/`, cada uno con README.md, Validacion.md, arquitectura.json, casos.json, config.yaml, diagrama.json, parametros.json, politica.json y `pruebas/test_*_simulado.py`:

- Acceso Remoto / ZTNA hacia aplicación privada: 15 parámetros, 15 casos, 9 flujos (F07 sin STRIDE), 17 reglas de política, 37 pruebas de simulador.
- Protección DDoS / Cuotas de costo en borde y aplicación: 17 parámetros, 17 casos, 9 flujos, 18 reglas, 41 pruebas.
- Seguridad DNS / Resolver administrado y validación DNSSEC: 19 parámetros, 19 casos, 9 flujos, 21 reglas, 54 pruebas.
- Seguridad Perimetral / Publicación de servicio mediante proxy de borde: 17 parámetros, 17 casos, 9 flujos (F05 sin STRIDE), 18 reglas, 44 pruebas.

Diff completo: `git diff origin/main` en `/projects/sandbox/atlas-wt/ola-06-redes` (36 archivos, 7064 inserciones, 572 eliminaciones). Verificaciones: `f02.py audit` sin errores estructurales ni enlaces rotos; `build_diagramas.py --check` y `build_pruebas.py --check` en 0; `build_oscal.py --check` con 1 desactualizado (esperado); sin em dashes agregados salvo el formato ya presente en main de los bloques generados de "Controles por etapa".

</details>

**Verdict**: APPROVED
