# Tanda 1 de la ola 4 (dominio 09): IaC, Kubernetes y Serverless elevados al rigor ADR-002..ADR-010

Esta tanda eleva tres patrones del dominio 09 Cloud y Plataformas: "Plan revisado y aplicación por identidad separada" (IaC), "NetworkPolicy default-deny y RBAC por namespace" (Kubernetes) y "Función por evento con permisos acotados" (Serverless). Cada patrón gana flujos y filas STRIDE con parámetro y caso V##, citas releídas contra su fuente, un simulador en 127.0.0.1 y controles NIST visibles en OSCAL (Kubernetes pasa de 0 a 9). Cruce de README, Validacion.md, parametros.json, casos.json, arquitectura.json, config.yaml y pruebas/: sin parámetros ni casos huérfanos, y todas las URL citadas tienen prefijo en `sources.json`. Las citas que recontrasté se sostienen. La cita OWASP API4 de Serverless se sostiene con su texto fuente.

Watch for: (1) el flujo F13 de IaC se declara `sin_stride` con una razón que contradice la premisa del propio patrón, porque el plan que transporta contiene valores sensibles en claro (confirmado). (2) F05 y F13 de IaC están clasificados "interno" y `confidencial: false` aunque el patrón trata el plan como artefacto sensible (confirmado). (3) La premisa "el plan contiene valores sensibles en claro" depende de documentación de Terraform que no está registrada, y el parámetro figura como `revisada`, no como hipótesis (confirmado, la premisa es cierta: la releí).

**Verdict**: NEEDS_CHANGES

## High-level view

IaC: el diseño separa plan y aplicación con una aprobación ligada al digest del plan. La cobertura STRIDE es amplia (12 de 13 flujos), pero el único flujo declarado sin análisis es el que recupera el plan aprobado, y ese plan es el dato más sensible del patrón. La razón dada no resiste el criterio de ADR-003 ("tocan datos sensibles"). Las citas de OWASP CI/CD, OPA y NIST se sostienen con su texto.

Kubernetes: sin hallazgos propios. Las citas recontrastadas coinciden con kubernetes.io y F05 declara `sin_stride` con una razón consistente con ADR-003.

Serverless: la hipótesis de reintentos y cola de fallidos se declara sin cláusula inventada, que es la conducta que pide ADR-004. La cita API4 se mantiene porque su texto nombra el código sin servidor, los tiempos de ejecución, la memoria y los límites de gasto. Queda un matiz: API4 no nombra la concurrencia, y la cláusula del parámetro "Límites de tiempo y concurrencia" no lo dice. Las reglas de `politica.json` tienen rangos mucho más laxos que los valores de laboratorio.

Verificación local: los tres `pruebas/` pasan con `env -i` (83, 97 y 82 pruebas); Serverless repetido seis veces sin fallos (la prueba de ráfaga usa hilos). `build_diagramas.py --check`, `build_pruebas.py --check` y `build_oscal.py --check` dan 0 desactualizados.

<details>
<summary>Issues (7)</summary>

1. **F13 de IaC sin STRIDE, razón insuficiente** (confirmed) — F13 transporta el plan, que el patrón declara con valores sensibles en claro, y F05 (misma zona y mismo artefacto) sí lleva filas I y T. Agregá filas STRIDE a F13 (I y T, reutilizando V07 y V02) o justificá con una razón que no diga "no lleva credenciales" como si bastara.
2. **Clasificación del plan en IaC** (confirmed) — F05 y F13 quedan "interno" y `confidencial: false`, y F09 (estado) es "confidencial". Alineá la clasificación con la premisa del patrón o explicá por qué el plan cifrado en reposo es "interno".
3. **Premisa del plan sin fuente registrada** (confirmed) — "el plan guardado contiene valores sensibles en claro" viene de documentación de Terraform que no está en `sources.json`, y el parámetro "Plan guardado como artefacto sensible" figura `revisada`. Marcalo como hipótesis declarada, o registrá `developer.hashicorp.com/terraform/` (decisión del dueño de las fuentes). La premisa es cierta: la página `terraform plan` lo dice.
4. **API4 sin matiz sobre concurrencia** (confirmed) — la cláusula de "Límites de tiempo y concurrencia" no avisa de que API4 no nombra la concurrencia (solo SC-5 la cubre de forma general). Agregá "Cobertura parcial" como en las otras cláusulas.
5. **Rangos laxos en politica.json de Serverless** (confirmed) — `lab_max_concurrency` acepta 1 a 1000 (el valor es 10), `lab_timeout_seconds` 1 a 900 (el valor es 5) y `lab_spend_limit_units` 1 a 100000 (el valor es 50). Los tests de política aceptarían una relajación de 100 veces. Ajustá los rangos o documentá que el simulador es el control real (las notas ya lo reconocen para la concurrencia).
6. **Fuentes de reglas de política que el propio patrón desmiente** (confirmed) — la regla de idempotencia declara `fuente: SI-10` aunque el parámetro admite que SI-10 no habla de duplicados, y la regla que excluye `event_payload` declara AU-3, que define qué incluir y no qué excluir. OSCAL lee esos campos. Quitá `fuente` de esas dos reglas o cambiala por una que las respalde.
7. **Alcance real de las pruebas simuladas** (likely) — el simulador implementa el control y el test lo comprueba; las variantes defectuosas demuestran que el criterio distingue, pero no que una plataforma real lo cumpla. Las notas lo dicen; mantené "escrito en parte" y evitá que el README o Validacion.md den a entender cobertura de nube real.

</details>

<details>
<summary>Details</summary>

### F13 de IaC: un flujo "sin análisis" que lleva el dato más sensible

El patrón de IaC declara en V07 que el plan guardado contiene valores sensibles en claro y que por eso se guarda cifrado con acceso restringido. F05 (runner hacia el plan versionado) recibe por eso dos filas, una de divulgación (V07) y una de manipulación (V02). F13 es el camino inverso: el runner de aplicación recupera ese mismo artefacto y recalcula el digest. La razón en `arquitectura.json` dice que ambos extremos están en la zona del runner y que el flujo no lleva credenciales, y remite a F05 y F02.

ADR-003 pide STRIDE en flujos que tocan datos sensibles, no solo credenciales, y deja la validación de cada razón al revisor. Aquí la razón omite que el campo `plan` es el dato sensible. Además el riesgo residual de la propia tabla dice que "un almacén de artefactos que devuelva otro plan lo detecta la comparación del digest (V02)". Eso es una amenaza de manipulación sobre F13 con mitigación y caso ya existentes. No hace falta un parámetro nuevo: dos filas (I con V07, T con V02) cierran el hueco. Si el autor prefiere mantener `sin_stride`, la razón debe reconocer que el plan es sensible y explicar por qué la lectura en F13 no agrega riesgo respecto de F05.

La clasificación refuerza el punto. F05 y F13 quedan "🔒 interno" y `confidencial: false`, mientras F09 (estado) y las credenciales son "confidencial". Si el plan es sensible, la etiqueta subestima el flujo; si el plan es interno, la fila I de F05 pierde sustento.

### Premisa del plan: cierta, pero sin fuente registrada

La nota del autor lo declara con transparencia: la documentación de Terraform se usó como contexto y no como fundamento. El README (sección de riesgo residual y límites) también lo dice. El problema es de estado: el parámetro "Plan guardado como artefacto sensible" lleva `revision: revisada` y tres fundamentos que, según su propia cláusula, no mencionan planes de IaC. ADR-004 pide que lo que no tiene fuente registrada sea hipótesis declarada. Releí la página `terraform plan` de HashiCorp: dice que si el plan incluye datos sensibles, aunque la salida de la terminal los oculte, se guardan en claro en el archivo, y que hay que tratar los archivos de plan guardados como artefactos potencialmente sensibles. La premisa se sostiene; falta reflejarla como hipótesis o registrar la fuente.

### API4 en Serverless: la cita se sostiene

Leí API4:2023 completa en `api-security.owasp.org`. El texto dice que la API es vulnerable si falta o está mal fijado al menos uno de estos límites: tiempos de ejecución, memoria asignable máxima, descriptores de archivo, procesos, tamaño de carga, operaciones por petición, registros por página y el límite de gasto de proveedores externos. En prevención pide una solución que limite memoria, CPU, reinicios, descriptores y procesos, y nombra "Containers / Serverless code (e.g. Lambdas)". También pide límites de gasto para proveedores e integraciones y, cuando no se puedan fijar, alertas de facturación. El escenario 3 describe una factura que sube de unos 13 a unos 8 mil dólares sin alertas de consumo ni tope de costo.

Las cláusulas de V02 y V08 reproducen la fuente sin forzarla y conservan la alerta como alternativa cuando no se puede fijar un límite. La heurística de `medir_profundidad.py` marca cualquier cita de "API Security" fuera de "Seguridad de APIs"; aquí el aviso es un falso positivo de la herramienta y no un defecto de la cita. Recomiendo mantener la cita y dejar la decisión sobre la heurística al usuario, como proponen las notas.

Dos matices. El primero: el límite de gasto de API4 habla de proveedores e integraciones de terceros; su aplicación al gasto de la propia plataforma de funciones descansa en el escenario 3 (almacenamiento en la nube), no en la lista de la sección "Is the API Vulnerable?". La cláusula de V08 ya cita el escenario, así que se sostiene. El segundo: API4 no nombra la concurrencia, solo "rate limiting" como prevención general. El parámetro "Límites de tiempo y concurrencia" dice "contrastada con la fuente" sin decir que la concurrencia queda cubierta solo por SC-5. Agregá "Cobertura parcial" para ser coherente con las otras cláusulas.

### Rangos de politica.json frente a los valores de laboratorio

En Serverless, las reglas de política tienen rangos como `lab_max_concurrency` de 1 a 1000, `lab_timeout_seconds` de 1 a 900 y `lab_spend_limit_units` de 1 a 100000, mientras `config.yaml` fija 10, 5 y 50. El test generado de política acepta cualquier valor del rango, así que una relajación de 100 veces pasa ese test. Las notas lo reconocen para la concurrencia y dicen que el simulador comprueba el tope real; vale para V02, pero no para el tiempo máximo ni el gasto si el simulador no los ata a los mismos valores.

En la misma línea, dos reglas nuevas declaran una `fuente` que el propio patrón desmiente. La regla de idempotencia usa SI-10, y el parámetro dice que "la guía no menciona los duplicados". La regla de exclusión de `event_payload` usa AU-3, y las notas dicen que AU-3 define qué incluir, no qué excluir. Como `build_oscal.py` lee `fuente`, esos vínculos aparecen en el export como si el control respaldara la regla. SI-10 y AU-3 ya figuran en OSCAL por otras reglas, así que el export no cambia, pero la trazabilidad de la regla queda engañosa.

### Qué recontrasté y qué no

Con `curl` y extracción de texto (no hay `web_fetch` en esta sesión) recontrasté el 2026-12-23:

- kubernetes.io, NetworkPolicy: crear el recurso sin controlador no tiene efecto; las políticas se suman y el orden no cambia el resultado; sin políticas en un namespace se permite todo; la denegación de salida bloquea el DNS (aviso "Caution"); la etiqueta inmutable `kubernetes.io/metadata.name`; la API no registra eventos de red ni ofrece políticas por defecto para todos los namespaces; `namespaceSelector` con `podSelector` en un solo elemento.
- kubernetes.io, buenas prácticas de RBAC: permisos por namespace con RoleBinding; comodines "cuando se pueda"; cluster-admin; `system:masters` no se revoca quitando enlaces; `automountServiceAccountToken: false` y que el valor del pod manda; list y watch sobre Secrets revelan contenido; "Ideally, pods shouldn't be assigned service accounts that have been granted powerful permissions"; patch de Namespace y etiquetas con NetworkPolicy.
- kubernetes.io, referencia de RBAC: el verbo `escalate` y la restricción de creación de enlaces; `cluster-admin` con `system:masters`; comodines. kubernetes.io, auditoría: sin `--audit-policy-file` no se registra nada y definición de los niveles.
- OWASP CI/CD Security Cheat Sheet: denegar por defecto, mínimo privilegio, no compartir credenciales entre pipelines de distinta sensibilidad, secretos fuera de artefactos, secretos no impresos ni registrados, aprobación manual antes de producción, escaneo de IaC, credenciales efímeras con TTL, separar el intercambio de token del acceso a secretos, detener un runner no revoca lo emitido, no registrar nunca contraseñas ni tokens.
- OPA, Terraform: valores desconocidos, bloques dinámicos y funciones fuera del plan. OWASP Secrets Management: TTL solo vale si el destino valida. OWASP Logging: sección "Data to exclude" existe y lista datos que no se registran.
- Catálogo OSCAL local de NIST (`_rev/`, Rev.5.2.0, no recargado de la red): SC-5, IA-9, CM-5, SI-10, AC-6(1), SC-28 e IA-5(7) coinciden con el enunciado usado.
- API4 completa y la página `terraform plan` de HashiCorp.

No recontrasté: la página de cuentas de servicio de Kubernetes (la precedencia del pod la verifiqué en la página de buenas prácticas, no en esa), el resto de los controles NIST de las tablas (AC-5, AC-3, CM-3, CM-3(7), CM-4, CM-6, SA-11, AU-3, AU-10, AU-12, IA-5, SC-7, SC-7(5), AC-6(5), AC-6(7), SI-11, SC-8, AC-6), las fichas OSA (SP-011, SP-017, SP-028, SP-037), el texto íntegro de la sección "Data to exclude" y las afirmaciones del patrón sobre CIS, que no se citan. Tampoco verifiqué que el "ancla" de cada enlace de README resuelva más allá de lo que revisa `f02.py audit` en las notas.

### Pruebas y evidencia

Los tres simuladores escuchan solo en 127.0.0.1 con puerto efímero y no usan red externa ni variables de entorno. Cada uno comprueba el criterio de cada caso contra el conjunto conforme y contra variantes defectuosas de `config.yaml`; esto prueba que el criterio discrimina, no que una plataforma real lo cumpla. README y Validacion.md dicen "propuesto, sintético, no ejecutado" y los 46 casos están como "parcial", coherente con la parte manual pendiente.

</details>

<details>
<summary>File map</summary>

Diff completo: `git diff origin/main` en `/projects/sandbox/atlas-wt/ola-09-cloud` (29 archivos, 5409 inserciones, 539 borrados).

- `09. Cloud y Plataformas/Infrastructure as Code/Patrones/Plan revisado y aplicación por identidad separada/`: README, Validacion, parametros (16), casos (16), arquitectura (13 flujos), diagrama, config, politica y `pruebas/test_iac_simulado.py`.
- `09. Cloud y Plataformas/Kubernetes/Patrones/NetworkPolicy default-deny y RBAC por namespace/`: README, Validacion, parametros (19), casos (17), arquitectura (9 flujos), diagrama, config, politica (26 reglas) y `pruebas/test_k8s_simulado.py`.
- `09. Cloud y Plataformas/Serverless/Patrones/Función por evento con permisos acotados/`: README, Validacion, parametros (13, 1 hipótesis), casos (13), arquitectura (7 flujos), diagrama, config, politica (25 reglas) y `pruebas/test_serverless_simulado.py`.
- `.atlas/oscal/atlas-component-definition.json`: controles NIST de los tres patrones (15, 9 y 12).
- `Explorar/ATLAS.html`: visor regenerado.

</details>
