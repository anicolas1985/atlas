# Ola 4 (dominio 09 Cloud y Plataformas): nueve patrones elevados al rigor de API REST

Rama `ola-09-cloud` contra `origin/main` (2900a34), HEAD 5006601. La ola eleva los nueve patrones del dominio 09 (IaC, Kubernetes, Serverless, Seguridad de Contenedores, Cloud Security Posture, Virtualización, Cloud Landing Zones, Policy as Code y Servicios Gestionados) con STRIDE por flujo, parámetros con cláusula de fuente, casos V## y pruebas simuladas en 127.0.0.1, y regenera OSCAL y `Explorar/ATLAS.html`. Las revisiones de tanda ya corregidas dejaron la estructura limpia: ninguna ID, enlace ni relación transversal se perdió, ningún dominio fuera del 09 cambió salvo los dos derivados, y los controles NIST de cada patrón están en OSCAL. Lo que queda es de coherencia entre patrones: el criterio con que se marca `revisada` frente a `hipotesis` en valores de laboratorio y la clasificación de los flujos de aprobación no se aplicaron igual en las tres tandas.

Watch for: (1) diez parámetros con un valor de laboratorio siguen como `revisada` en IaC, Kubernetes, Serverless y Virtualización, mientras que el mismo tipo de valor se bajó a `hipotesis` en Contenedores, Cloud Security Posture y Landing Zones (confirmed). (2) Los flujos de aprobación se clasifican distinto según el patrón: «interno» sin marca confidencial en IaC F10 y Virtualización F08, «identidad» confidencial en Landing Zones F07, Policy as Code F07 y Servicios Gestionados F08; Contenedores F07 es «identidad» pero no confidencial (confirmed). (3) Seis parámetros `hipotesis` llevan cláusula de `docs.aws.amazon.com`, host no registrado (confirmed); depende de la decisión abierta sobre ese host, no es un defecto nuevo. (4) V07 de Servicios Gestionados no lista el parámetro «Datos excluidos del registro» que F04 le asigna (confirmed, menor).

**Verdict**: NEEDS_CHANGES

## High-level view

La estructura se sostiene: los tres `--check` dan 0, `f02.py audit` no tiene errores estructurales, las pruebas pasan, `Explorar/ATLAS.html` coincide con una regeneración propia salvo el campo `revision`, no se perdió ninguna ID ni enlace, y OSCAL contiene los controles de cada patrón (Kubernetes pasa de 0 a 9). Los detalles de la verificación están al final del bloque de detalle.

Las citas que recontrasté coinciden con la fuente. El único defecto de citas es de procedencia: seis parámetros `hipotesis` llevan cláusula de AWS, host fuera de `sources.json`, y queda atado a la decisión abierta del host.

El criterio de `revisada` frente a `hipotesis` no es uniforme. La tanda 2 fijó que un valor numérico de laboratorio es hipótesis aunque la cláusula respalde la parte no numérica, y la tanda 3 lo aplicó a Landing Zones. IaC, Kubernetes, Serverless y Virtualización no lo siguieron, y IaC dice en la cláusula «24 h es hipótesis de laboratorio» sobre un parámetro marcado `revisada`.

La clasificación de flujos tiene la misma deriva. Los flujos de aprobación llevan los mismos campos (`approval_id`, `approver_ref`, `change_ref`) en cinco patrones y se clasifican de dos maneras.

<details>
<summary>Issues (7)</summary>

1. **Valores de laboratorio marcados `revisada`** (confirmed) — Bajar a `hipotesis` los diez parámetros de IaC (aprobación 3600 s, credencial 900 s, drift 24 h), Kubernetes (revisión 90 días), Serverless (límites 5 s y 10, evento 64 KiB, gasto 50, cola 14 días, credencial 15 min) y Virtualización (9 campos del evento), conservando las cláusulas, y alinear README y notas.
2. **Clasificación de los flujos de aprobación** (confirmed) — Unificar IaC F10 y Virtualización F08 con Landing Zones F07, Policy as Code F07 y Servicios Gestionados F08 (`identidad`, `confidencial: true`), o documentar por qué difieren; regenerar diagramas.
3. **Contenedores F07 con `confidencial: false`** (confirmed) — Es «identidad» y lleva el usuario autenticado, igual que F08 y F09 que sí son confidenciales; alinear la marca o explicar la diferencia en el README.
4. **Hipótesis con cláusula de host no registrado** (confirmed) — Seis parámetros (Landing Zones «Entidades que la política no alcanza, documentadas»; Servicios Gestionados «Versionado y retención», «Purga con aprobación», «Credenciales de corta duración», «Excepción de acceso público acotada», «Alerta de registro desactivado») citan `docs.aws.amazon.com`. Si el usuario registra el host, no hay nada que hacer; si no, quitar la cláusula de esos seis.
5. **V07 sin el parámetro de F04** (confirmed) — Agregar «Datos excluidos del registro» a `parametros` de V07 en Servicios Gestionados, o mover la fila de F04 a un caso que lo pruebe.
6. **STRIDE en flujos de lectura de configuración dentro de una zona** (possible) — Landing Zones F05 y Policy as Code F05 y F06 llevan STRIDE; Cloud Security Posture F05 y F06 y Contenedores F05 y F06, de forma parecida, van `sin_stride`. Confirmar con el dueño del criterio que la diferencia es deliberada (integridad de la política cargada) y dejarla escrita en los README de Cloud Security Posture y Contenedores.
7. **Conteos de `.atlas/oscal/README.md` desactualizados** (confirmed, bajo) — Dice 91 de 94 patrones con controles, 3 sin controles y 120 `control-id`; el export tiene 92, 2 y 129. No lo toca esta rama (tampoco las olas anteriores lo actualizaron); decidir si se corrige aparte.

</details>

<details>
<summary>Details</summary>

## Revisión de valores de laboratorio: criterio de la tanda 2 aplicado solo en parte

Al corregir la tanda 2, el criterio quedó fijado: un valor numérico que sale del laboratorio y no de la fuente se marca `hipotesis`, aunque la cláusula siga respaldando la parte cualitativa. Contenedores («Excepciones explícitas», 90 días), Cloud Security Posture (cuatro parámetros) y Landing Zones («Campos del evento de decisión») lo cumplen. Quedan sin alinear:

IaC: «Aprobación ligada al plan y de un solo uso» (3600 s), «Credencial de aplicación de corta duración» (900 s) y «Detección de drift tras aplicar» (24 h). Este último es el caso más claro, porque su cláusula de CM-3(7) dice «no fija la periodicidad; 24 h es hipótesis de laboratorio» y el parámetro igual figura `revisada`. Cloud Security Posture marca `hipotesis` su «Frecuencia de evaluación continua» de 24 h con la misma cláusula de fondo.

Kubernetes: «Revisión de enlaces de rol» (cada 90 días); la cláusula de AC-6(7) dice «los 90 días son un valor de laboratorio», y Contenedores marca `hipotesis` sus 90 días de excepciones.

Serverless: cinco parámetros con cifra de laboratorio (5 s y 10, 64 KiB, 50 unidades, 14 días, 15 minutos), todos `revisada`; las cláusulas de IA-5 y SC-28 ya dicen que no fijan vigencia ni plazo. La tanda 1 dejó esa decisión sin cambio; la 2 la adoptó para otros patrones.

Virtualización: «Campos del evento de decisión» (9 campos) es `revisada`, mientras que Landing Zones, con la misma lista de campos y la misma cobertura parcial de AU-3 y AU-12, la marca `hipotesis`.

La medición no lo detecta: `medir_profundidad.py` cuenta `hipotesis` solo cuando `fundamento` está vacío, así que los puntajes no cambian con este arreglo. El cambio es de etiqueta; las cláusulas y los valores se conservan.

## Flujos de aprobación y marca confidencial entre patrones

Los flujos que llevan una aprobación transportan los mismos tres campos en cinco patrones. En Landing Zones F07, Policy as Code F07 y Servicios Gestionados F08 son «🔒 identidad» con `confidencial: true`. En IaC F10 y Virtualización F08 son «🔒 interno» y `confidencial: false`. Los cinco llevan STRIDE de elevación o manipulación sobre la propia aprobación, de modo que el tratamiento de la amenaza es el mismo y solo cambia la etiqueta. La regla de la tanda 1 (credenciales o secretos son confidenciales, identidad lleva la marca) no cubría la aprobación; conviene fijar una sola para el dominio.

Contenedores F07 («¿solicitud exenta?») es «identidad», lleva el usuario autenticado y `confidencial: false`, mientras que F08 y F09 del mismo patrón, también «identidad», son `true`. Es el único caso dentro de un patrón con la misma clase y marcas distintas; el README no lo explica, a diferencia de lo que sí hizo en Virtualización y Cloud Security Posture.

## Seis hipótesis con cláusula de `docs.aws.amazon.com`

ADR-006 y las reglas de la ola piden que una hipótesis con cláusula use solo fuentes de `sources.json`. Landing Zones («Entidades que la política no alcanza, documentadas») y Servicios Gestionados (cinco parámetros) cumplen la otra mitad de la regla, que es declarar el host no registrado en cada cláusula, pero siguen siendo hipótesis con cláusula de un host fuera del registro. Los 20 usos de AWS (7 en Landing Zones, 13 en Servicios Gestionados) son los que ya suben el puntaje a 7,0 y 13,0, y la decisión abierta de registrar `docs.aws.amazon.com` resuelve los seis a la vez. No las cuento aparte como un defecto nuevo; las dejo atadas a esa decisión.

## Trazabilidad de V07 en Servicios Gestionados

La fila I de F04 («El registro guarda el contenido de los objetos o claves de acceso») nombra el parámetro «Datos excluidos del registro» y el caso V07. El caso V07 lista solo «Registro de acceso a datos» en `parametros`, aunque su criterio sí comprueba la ausencia de contenido y claves. Es el único caso de los 9 patrones donde un parámetro de una fila STRIDE no figura en el caso que la fila cita, y el parámetro queda sin caso asociado en `casos.json`.

## Asimetría de STRIDE en flujos internos de una zona

Landing Zones F05 (organización a política preventiva), Policy as Code F05 y F06 (motor a política y excepción) llevan STRIDE de manipulación, porque una política alterada cambia todas las decisiones. Cloud Security Posture F05 y F06 (evaluador a línea base y excepciones) y Contenedores F05 y F06 (controlador a etiqueta) van `sin_stride` con razón de que no cruzan límite ni llevan identidades o datos sensibles. En CSP el riesgo de alterar la línea base se trata en F08 y F09 (el administrador que la edita), lo que sostiene la omisión; en Contenedores se trata en F08. La diferencia es defendible, pero el criterio («lee configuración dentro de la zona» frente a «carga la regla que decide») no está escrito en ningún README. Es posible, no confirmado, que un revisor lo lea como inconsistencia.

## Recontraste de citas (muestra distinta de las tandas)

Leí de nuevo, en sus sitios, el 2026-12-23: OPA «Terraform» (la advertencia de valores desconocidos, bloques dinámicos y llamadas a funciones, y «confirmar que la información esté en el JSON»); Kubernetes «Configure Service Accounts» (opt-out por cuenta o por pod, precedencia del pod); Kubernetes «Using RBAC Authorization» (aditivo, `system:masters`, `escalate`, protección que aplica aunque no se use el autorizador RBAC); «Enforce Pod Security Standards with Admission Controller» (valores por defecto `privileged` y `latest`, exenciones por usuario, runtimeClass y namespace); «Auditing» (niveles, ausencia de archivo de política); «Network Policies» (efecto nulo sin controlador, DNS bloqueado por denegación de salida, etiqueta `kubernetes.io/metadata.name`, ausencia de registro de eventos); OWASP CI/CD Security Cheat Sheet (revisión sin omisión, aprobación manual a producción, escaneo de IaC, credenciales efímeras, no registrar contraseñas ni tokens); y NIST SP 800-125 en PDF (red de gestión «one option», «must» de cifrado FIPS en redes no confiables, `should` del firewall, contraseñas solas y controles compensatorios, servicios de portapapeles y archivos, punto único de falla). Todas coinciden con la cláusula, incluyendo las coberturas parciales que el autor declara.

Contra el catálogo OSCAL 5.2.0 comprobé nueve cláusulas NIST de una muestra aleatoria de las 42 distintas de IaC, Serverless y Servicios Gestionados: AC-3, CM-5, CM-3(7), SI-10, AU-12, CM-5(1), CM-3, AU-3 y AC-5. Coinciden. Los nueve controles nuevos de Kubernetes, y los 129 `control-id` del export, existen en el catálogo.

No pude recontrastar, o lo hice solo en parte: el PDF de SP 800-125A Rev. 1 (solo SP 800-125 fue releído) y SP 800-190; las páginas de AWS de Landing Zones y Servicios Gestionados (13 cláusulas, ya releídas por la tanda 3); las de OPA «security», «policy-testing», «management-bundles» y «management-decision-logs» y la de Validating Admission Policy; Pod Security Standards y Pod Security Admission (solo leí la página de configuración del controlador); los cheat sheets de OWASP de Logging y Secrets Management y la página API4; las fichas OSA y el documento de CSA. El catálogo OSCAL que usé es la misma copia local (`_rev/NIST_SP-800-53_rev5_catalog.json`) que usaron los autores, así que esa parte no es independiente en origen, solo en lectura.

## Verificación mecánica

Corrí `build_diagramas.py`, `build_pruebas.py` y `build_oscal.py` con `--check` (0 en los tres), `f02.py audit` (sin errores estructurales ni enlaces sin resolver), las suites de `.atlas/feature-02`, `.atlas/visual` y `.atlas/oscal` (63 pasan) y las pruebas de cada patrón con `env -i` (Landing Zones 73, Cloud Security Posture 79, IaC 83, Kubernetes 97, Policy as Code 86, Contenedores 82, Serverless 82, Servicios Gestionados 81, Virtualización 80). Los 24 puntos de la medición del dominio coinciden con `tanda-3-fix.json`; Serverless sigue marcando API4 por la heurística conocida y la medición no cambió en ningún otro dominio. Regeneré el visor con `search.py --graph | viewer.py` en un archivo aparte y lo comparé con el commiteado. No corrí `check_mcp.py`. Los conteos de IDs, enlaces del README, relaciones transversales y la presencia de cada control en OSCAL los comprobé con scripts propios contra `origin/main`.

</details>

<details>
<summary>File map</summary>

Por cada uno de los nueve patrones de `09. Cloud y Plataformas/<capacidad>/Patrones/<patrón>/`: `README.md`, `Validacion.md`, `arquitectura.json`, `casos.json`, `config.yaml`, `diagrama.json`, `parametros.json`, `politica.json` (ampliados o reescritos) y `pruebas/test_*_simulado.py` (nuevo). Derivados regenerados: `.atlas/oscal/atlas-component-definition.json` y `Explorar/ATLAS.html`. Diff completo: `git diff origin/main` en `/projects/sandbox/atlas-wt/ola-09-cloud` (83 archivos; 74 modificados, 9 nuevos).

</details>
