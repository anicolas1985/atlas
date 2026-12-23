# Ola 4 (dominio 09 Cloud y Plataformas): tercer pase global sobre los nueve patrones

Rama `ola-09-cloud` contra `origin/main` (2900a34), HEAD 678e161 (corrección e904162). Este pase comprueba que los cinco hallazgos de la v2 quedaron corregidos sin regresiones y recontrasta con su fuente una muestra distinta a las de v1 y v2. Los cinco hallazgos están resueltos, o abiertos como decisión del dueño en el caso del criterio `sin_stride`. Las verificaciones mecánicas pasan y el visor `Explorar/ATLAS.html` coincide con lo que regenera el repo. Las cláusulas recontrastadas de Network Policies, buenas prácticas de RBAC y la hoja de CI/CD de OWASP coinciden con la fuente, salvo un caso de condición SHOULD escrita como hecho (IaC, tres parámetros).

Watch for: (1) las cláusulas «Mínimo privilegio» de la hoja de CI/CD en IaC convierten dos SHOULD de la fuente («one should adopt a deny by default mindset» y «sharing should not occur across pipelines having different levels of sensitivity») en afirmaciones sin condición (confirmed, bajo). (2) El criterio `sin_stride` de F05 y F06 entre Policy as Code y los otros dos patrones sigue pendiente del dueño de ADR-003 (decisión abierta conocida, no defecto).

**Verdict**: APPROVED

## High-level view

Las correcciones de v2 (cabecera de `Validacion.md` de Servicios Gestionados, rótulo «Hipótesis» en seis filas de respaldo, `tipo: identidad` en F08 de Servicios Gestionados, quitar el historial de revisión de los README, y el argumento de Policy as Code) están aplicadas tal como las describe `correcciones-v1.md`, en un commit de 16 líneas que solo toca README, `Validacion.md` y `arquitectura.json`. No hay regresión de coherencia: cada flujo tiene STRIDE o `sin_stride` (nunca ambos), cada fila STRIDE tiene mitigación, parámetros que existen y un caso con criterio que los lista, y cada parámetro `hipotesis` lleva ese rótulo en la fila de «Qué respalda cada cita» de su README.

Las citas recontrastadas esta vez (Network Policies, RBAC buenas prácticas, hoja de CI/CD de OWASP) coinciden con el texto, con una excepción menor de condición modal en IaC. Las decisiones abiertas conocidas (hosts `nvlpubs.nist.gov` y `docs.aws.amazon.com`, AWS en Landing Zones y Servicios Gestionados, API4 en Serverless, CSA sin leer, criterio `sin_stride`) no se cuentan como defectos.

<details>
<summary>Issues (1)</summary>

1. **SHOULD escrito como hecho en «Mínimo privilegio» de IaC** (confirmed, bajo) — En la cláusula de OWASP CI/CD de «Identidad de aplicación restringida», «Identidad de planificación de solo lectura» y «Gate que falla cerrado» (`parametros.json` y README de IaC), reformular «con denegación por defecto» y «no se comparten entre pipelines de sensibilidad distinta» para conservar la condición de la fuente («se debe adoptar una mentalidad de denegar por defecto»; «no debería compartirse entre pipelines de distinta sensibilidad»). Regenerar con los `build_*` y el visor.

</details>

<details>
<summary>Details</summary>

## Condición SHOULD aplanada en tres parámetros de IaC

La hoja de CI/CD de OWASP, sección de mínimo privilegio, dice que «one should adopt a "deny by default" mindset», que las identidades «must be assigned only the minimum permissions necessary» (MUST), y que el reparto de credenciales entre pipelines «should be kept to a minimum; in particular, such sharing should not occur across pipelines having different levels of sensitivity or value» (SHOULD). La cláusula de IaC, repetida en tres parámetros, dice «con denegación por defecto» y «no se comparten entre pipelines de sensibilidad distinta» y lleva la marca «contrastada con el texto de la hoja leído el 2026-12-23». El primer tramo (solo permisos mínimos) conserva el MUST. Los otros dos pasan de recomendación a hecho. La regla de la ola pide conservar las condiciones MUST/SHOULD. El efecto práctico es bajo porque ningún parámetro ni caso depende de esa frase para su valor, pero la marca de contraste promete fidelidad que ahí no se cumple.

## Verificación de las correcciones de v2

Los cinco hallazgos de v2 están en el diff de e904162. La cabecera de `Validacion.md` de Servicios Gestionados dice ahora «propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un servicio real)» y enlaza `test_almacenamiento_simulado.py` y `test_politica.py`. Las seis filas pasaron a «Hipótesis (valor)» o «Hipótesis (premisa)» con la cláusula intacta. Un script sobre los nueve README confirma que todo parámetro con `revision: hipotesis` tiene «Hipótesis» en su fila de respaldo y que ninguno de `revisada` lo tiene. F08 de Servicios Gestionados tiene `tipo: identidad` y su diagrama usa trazo discontinuo y `-->>` en la secuencia. Las menciones a «revisión global v1» desaparecieron de los README (no queda ninguna en el dominio) y se conservó la explicación de la regla. En Policy as Code quedó solo el argumento de la integridad comprobada en el flujo de lectura, y `arquitectura.json` lo respalda: F05 lleva filas T (firma verificada) y E (parámetro ausente) y F06 una fila E (excepción sin vencimiento ni responsable).

## Criterio sin STRIDE para F05 y F06 (decisión abierta)

Sin cambio respecto de v2. La diferencia que queda escrita (Policy as Code comprueba la integridad en el propio flujo de lectura; Cloud Security Posture F05 y F06 y Contenedores F05 y F06 la tratan en el flujo administrativo que escribe) es consistente con las filas STRIDE de Policy as Code. Si el dueño de ADR-003 decide que F05 y F06 deben tratarse igual en los tres patrones, hay que añadir filas STRIDE a los otros dos, con parámetro y caso, o quitarlas a Policy as Code.

## Recontraste de citas (muestra nueva)

Descargué y leí el 2026-12-23 Network Policies, RBAC Good Practices (kubernetes.io, versión v1.38 del sitio) y la OWASP CI/CD Security Cheat Sheet, y comparé cada cláusula citada por los parámetros contra el texto.

Network Policies: el efecto nulo del recurso sin controlador, el aislamiento de entrada y de salida, la regla de que las políticas se suman y el orden no cambia el resultado, el requisito de que permitan la conexión tanto la salida del origen como la entrada del destino, el permiso por defecto sin políticas en el namespace, el aviso de que default-deny de salida bloquea el DNS, la etiqueta inmutable `kubernetes.io/metadata.name`, y las capacidades que la API no ofrece (políticas por defecto para todos los namespaces y registro de eventos de red). Coinciden.

RBAC Good Practices: `RoleBinding` en lugar de `ClusterRoleBinding`, administradores sin `cluster-admin` salvo necesidad, comodines, `automountServiceAccountToken` (el valor del pod sobrescribe el de la cuenta de servicio), revisión periódica, `escalate`, `bind` e `impersonate`, `system:unauthenticated` y `system:masters`, y la modificación de etiquetas del namespace con `patch` (con la consecuencia para Pod Security Admission y NetworkPolicy). Coinciden, incluida la condición («vital», «avoid», «should not»).

OWASP CI/CD: cifrado de secretos en reposo y que no se impriman, registren ni queden en el historial de comandos (MUST de la fuente, conservado), secretos fuera de imágenes y binarios, revisión de cambios sin paso omitible y aprobación manual antes de producción, escaneo de IaC, no registrar nunca contraseñas ni tokens, separar el intercambio de token del acceso a secretos, y credenciales efímeras con TTL (detener un runner no revoca lo emitido). Coinciden, salvo el hallazgo de la sección anterior.

No recontrasté en este pase: OPA («security», «policy-testing», «management-bundles», «management-decision-logs»), las páginas de AWS (decisión abierta), NIST SP 800-190 y SP 800-125A (leídas en v2), Pod Security Standards, Pod Security Admission y Validating Admission Policy (leídas en v2), el catálogo NIST 800-53 (contrastado contra la copia local OSCAL en v1), Auditing y Service Accounts de Kubernetes, las fichas OSA y el documento de CSA.

## Coherencia y verificación mecánica

Trabajé sobre una copia `git archive` de HEAD; el repo no se tocó. `build_diagramas.py`, `build_pruebas.py` y `build_oscal.py` con `--check` devuelven 0. `f02.py audit` no reporta errores estructurales ni enlaces sin resolver (`gap_count` 97, informativo). Las nueve suites de patrón, con `env -i` y el venv `_venv-ola4`, pasan 73, 79, 83, 97, 86, 82, 82, 81 y 80. Un script sobre `arquitectura.json`, `parametros.json` y `casos.json` de los nueve patrones no encontró flujo con STRIDE y `sin_stride` a la vez ni ninguno de los dos, filas sin amenaza o mitigación, parámetros inexistentes, casos sin criterio o que no listan el parámetro, parámetros sin caso, ni flujos de identidad con `confidencial: false`. Regeneré `Explorar/ATLAS.html` con `search.py --graph | viewer.py` y es idéntico byte a byte al commiteado salvo el campo `revision` (mismo tamaño). Las líneas añadidas fuera de bloques generados no tienen rayas largas; las que hay son de la plantilla generada de «Baseline». La rama solo modifica el dominio 09, el export OSCAL y el visor.

No volví a correr `.atlas/feature-02`, `.atlas/visual` ni `.atlas/oscal` (v2: 21, 32 y 10), `check_mcp.py`, `medir_profundidad.py` ni el conjunto `retrieval`; el commit e904162 no toca código ni JSON de esos componentes salvo `arquitectura.json` de Servicios Gestionados, cuyos derivados verifiqué por `--check`. Tampoco comprobé la restricción de 127.0.0.1 de los simuladores, que v2 revisó y no cambió.

</details>

<details>
<summary>File map</summary>

Por patrón, bajo `09. Cloud y Plataformas/<capacidad>/Patrones/<patrón>/`: `README.md`, `Validacion.md`, `arquitectura.json`, `casos.json`, `config.yaml`, `diagrama.json`, `parametros.json`, `politica.json` y `pruebas/test_*_simulado.py`. El hallazgo de este pase está en `Infrastructure as Code/Patrones/Plan revisado y aplicación por identidad separada/parametros.json` (tres parámetros) y su `README.md`. Derivados: `.atlas/oscal/atlas-component-definition.json` y `Explorar/ATLAS.html`. Diff completo: `git diff origin/main` en `/projects/sandbox/atlas-wt/ola-09-cloud` (84 archivos). Revisiones previas: `2026-12-23-global-review-v1.md` y `2026-12-23-global-review-v2.md`.

</details>
