# Ola 6, dominio 06. Redes e Infraestructura: siete patrones elevados al rigor de API REST (v2)

Esta pasada verifica los tres hallazgos de la v1 en los commits c47e024, 179959d y 8e982c5. Los tres quedaron resueltos. Los simuladores de ZTNA, Cuotas, DNS y Proxy de borde abren el cliente con un opener con `ProxyHandler({})` y una prueba con `HTTP_PROXY` definido. Microsegmentación F06 declara la respuesta de política falsificada como riesgo residual y ya no promete cobertura de V11. `contrato.json` y `Baseline.md` de los cuatro patrones se regeneraron y coinciden con `config.yaml`, `arquitectura.json` y `casos.json`, sin perder ningún ID ni valor de configuración frente a origin/main. Las verificaciones mecánicas pasan (`build_oscal.py`, `build_diagramas.py` y `build_pruebas.py --check` con 0 desactualizados; `f02.py audit` sin errores estructurales ni enlaces rotos; `Explorar/ATLAS.html` idéntico al que regenera `f02.py refresh --apply` sobre el HEAD) y las pruebas de los 7 patrones pasan con `env -i` y con `HTTP_PROXY=http://127.0.0.1:9`.

Watch for: (1) `contrato.json` de los siete patrones no incluye el bloque `audit` de `config.yaml`, mientras que `Baseline.md` sí; es el mismo criterio que ya tenían TLS, Firewall y Microsegmentación, no bloquea; confirmed. (2) El texto de «Integración y responsabilidades» de `Baseline.md` en los cuatro patrones regenerados conserva la redacción genérica del material original; no contradice F01, pero tampoco se alinea palabra por palabra; possible.

**Verdict**: APPROVED

## High-level view

El aislamiento del entorno quedó uniforme: los siete simuladores usan un opener sin proxy y cada uno tiene la prueba `test_el_cliente_ignora_el_proxy_del_entorno` (las 4 nuevas de c47e024 más las 3 de la tanda 2). Con `HTTP_PROXY` apuntando a 127.0.0.1:9 pasan todas las suites (ZTNA 74, TLS 89, Microsegmentación 89, Cuotas 81, Firewall 84, DNS 99, Proxy 84), igual que con `env -i` limpio.

Microsegmentación F06 cambia solo texto, igual en README y `arquitectura.json`: V11 queda limitado a la pérdida de la consulta y la respuesta falsificada pasa a riesgo residual.

El contrato y el baseline de ZTNA, Cuotas, DNS y Proxy pasaron de la versión genérica (F01 a F04, V01 a V03, tres parámetros) a la que refleja el patrón completo. Cada `Baseline.md` tiene una fila por cada clave de `config.yaml` (con valores idénticos) y un bloque JSON igual a la configuración; cada `contrato.json` tiene la configuración igual a `config.yaml`, los flujos y las pruebas de `arquitectura.json` y `casos.json`. Se conservan los IDs F01 a F04 y V01 a V03, y los valores genéricos antiguos de configuración (`resources`, `session_recheck`, `admin_access`, etc.) siguen presentes.

<details>
<summary>Issues (2)</summary>

1. **`contrato.json` sin el bloque `audit` (confirmed, no bloqueante)**: `configuration.parameters` omite `audit.fields` y `audit.exclude` de `config.yaml` en los siete patrones, aunque `Baseline.md` los incluye. Agregarlos si se quiere que el contrato refleje toda la configuración, o declarar la omisión en el README.
2. **Texto de integración heredado en `Baseline.md` (possible, no bloqueante)**: «Origen», «Destino» y «Fallo de control» de los cuatro Baseline regenerados conservan frases del material original (por ejemplo, en ZTNA «Broker valida autenticación, postura, asignación y ventana» frente a la frase de F01 en `arquitectura.json`). Verificar si se prefiere tomarlas de `arquitectura.json` para que el baseline no diverja si el flujo cambia.

</details>

<details>
<summary>Details</summary>

## Aislamiento del proxy en los cuatro simuladores de la tanda 1

c47e024 agrega `SIN_PROXY = urllib.request.build_opener(urllib.request.ProxyHandler({}))` y reemplaza el `urlopen` de `llamar` en `test_ztna_simulado.py`, `test_cuotas_simulado.py`, `test_dns_simulado.py` y `test_proxy_simulado.py`. Ya no queda ningún `urlopen` en las pruebas del dominio fuera de ese opener. La prueba nueva fija `HTTP_PROXY` y `http_proxy` en 10.255.255.1:3128 con `monkeypatch` y comprueba que una llamada al simulador devuelve 200; sin el opener, la llamada habría ido a un proxy inalcanzable. En la v1 ZTNA fallaba 35 de 37 pruebas y DNS 52 de 54 con proxy; ahora pasan todas con `HTTP_PROXY=http://127.0.0.1:9`. Ningún archivo de pruebas importa `socket`, `subprocess` ni `requests`, y los servidores siguen atados a 127.0.0.1.

## Contrato y baseline regenerados en ZTNA, Cuotas, DNS y Proxy

Se comparó cada patrón con un script de solo lectura contra `config.yaml`, `arquitectura.json`, `casos.json` y origin/main. En los siete patrones las filas de `Baseline.md` y el bloque JSON coinciden con `config.yaml` sin faltantes ni sobrantes. En `contrato.json` coinciden parámetros (salvo `audit`), flujos y pruebas, y no se pierde ningún ID ni valor de configuración frente a origin/main. Los textos genéricos antiguos de flujos y pruebas se reemplazaron por los del patrón, como se pretendía.

El orden de los flujos en `contrato.json` difiere del de `arquitectura.json` aunque el conjunto es el mismo; no afecta ningún chequeo (`audit` no reporta nada).

## Reconfirmación de ADR-002 a ADR-010

La métrica de brechas (escrita en `/tmp`, no en un README) da 0 incoherencias, 0 parámetros sin fundamento, 0 `stride_sin_caso`, 0 `param_sin_contrastar` y 0 flujos sin STRIDE no declarados en los siete patrones. Cuotas y DNS no declaran flujos sin STRIDE; ZTNA, TLS, Microsegmentación, Firewall y Proxy declaran uno cada uno, con justificación y riesgo residual. Proxy tiene 1 hipótesis declarada (legítima según ADR-004). Las 10 citas sospechosas de Cuotas son el falso positivo de OWASP ya documentado. Las fuentes no registradas son solo `www.rfc-editor.org` (TLS 12, DNS 11, Proxy 8, Cuotas 7), declaradas en cada cláusula (ADR-006). El OSCAL, los diagramas y las pruebas generadas no están desactualizados (ADR-008), `f02.py audit` no reporta errores estructurales ni enlaces rotos, y `f02.py refresh --apply` sobre una copia del HEAD no cambia ningún archivo versionado, incluido `Explorar/ATLAS.html`. Las pruebas no tocan redes externas ni procesos (ADR-005). No hay guiones largos en el texto agregado de los baselines fuera de los títulos heredados.

</details>

<details>
<summary>File map</summary>

- c47e024: `pruebas/test_{ztna,cuotas,dns,proxy}_simulado.py`, opener sin proxy y prueba con `HTTP_PROXY`.
- 179959d: README y `arquitectura.json` de Microsegmentación, F06 con riesgo residual de respuesta falsificada.
- 8e982c5: `contrato.json` y `Baseline.md` de ZTNA, Cuotas, DNS y Proxy regenerados; una línea de README por patrón.
- Diff completo: `git diff origin/main` y `git diff 3adddda` en `/projects/sandbox/atlas-wt/ola-06-redes`.

</details>

**Verdict**: APPROVED
