# Ola 4 (dominio 09 Cloud y Plataformas): segundo pase global sobre los nueve patrones

Rama `ola-09-cloud` contra `origin/main` (2900a34), HEAD 6b033bb. Este pase revisa si las correcciones de la v1 global (commits a1cdd68 y 6b033bb) quedaron bien aplicadas y si introdujeron regresiones, y recontrasta con sus fuentes una muestra distinta a la de la v1. Los siete hallazgos de la v1 están resueltos o quedaron documentados como decisión abierta, no apareció ninguna regresión en parámetros, casos, STRIDE ni derivados, y las citas recontrastadas coinciden con el texto fuente. Queda un defecto de reglas de la ola que ni la v1 ni las tandas detectaron: la cabecera de `Validacion.md` de Servicios Gestionados sigue con el texto anterior a la ola.

Watch for: (1) `Validacion.md` de Servicios Gestionados dice «Estado: no ejecutados» en lugar de «propuesto, sintético, no ejecutado» y no enlaza `pruebas/test_almacenamiento_simulado.py`; los otros ocho patrones sí lo actualizaron (confirmed). (2) Las filas de «Qué respalda cada cita» de Cloud Security Posture (cuatro), Seguridad de Contenedores (una) e IaC (una) siguen rotuladas «Parcial» aunque el parámetro es `hipotesis`, a diferencia de los cuatro README que la v1 alineó (confirmed, bajo). (3) La v1 dejó la línea de flujo «identidad» de las aprobaciones solo en cuatro de cinco patrones: Servicios Gestionados F08 no lleva `tipo: identidad` y se dibuja con trazo común (confirmed, bajo).

**Verdict**: NEEDS_CHANGES

## High-level view

Los hallazgos de la v1 se corrigieron como declara `correcciones-v1.md`. Los diez parámetros con valor de laboratorio pasaron a `hipotesis` con sus cláusulas intactas, los cinco flujos de aprobación y Contenedores F07 son «identidad» y confidenciales, V07 de Servicios Gestionados lista «Datos excluidos del registro», y los conteos de OSCAL coinciden con el export (94 componentes, 92 con controles, 2 sin controles, 129 `control-id`). Los tres `--check` dan 0, `f02.py audit` no tiene errores estructurales, `check_mcp.py` termina en «MCP OK» y las 9 suites de patrón pasan (73, 79, 83, 97, 86, 82, 82, 81 y 80). Regeneré `Explorar/ATLAS.html` y es idéntico al commiteado salvo el campo `revision`.

Recontrasté con la fuente real los textos de Pod Security Standards, Pod Security Admission, Validating Admission Policy, OWASP Logging, OWASP Secrets Management, OWASP API4, NIST SP 800-190 (3.4.3 y 4.4.3) y NIST SP 800-125A Rev. 1 (HY-SR-18, 19 y 20, secciones 6.5, 7.1 y 7.2). Coinciden, incluidas las condiciones MUST/SHOULD («should be enforced/disallowed», «must», «should not» de PSS; «should generally not be exempted» de PSA; «must» de HY-SR-19). No encontré cita que baje a hipótesis.

Las asimetrías que quedan son de forma: una cabecera de `Validacion.md` sin actualizar, el rótulo de seis filas de respaldo, el trazo de una aprobación y texto de historial de revisión dentro de tres README de patrón. Las decisiones abiertas conocidas (hosts `docs.aws.amazon.com` y `nvlpubs.nist.gov`, Landing Zones y Servicios Gestionados en AWS, heurística de API4, CSA sin leer) no se cuentan como defectos.

<details>
<summary>Issues (5)</summary>

1. **Cabecera de `Validacion.md` en Servicios Gestionados** (confirmed) — Reemplazar la línea «Estado: no ejecutados. Scripts: test_politica.py» por la fórmula de los otros ocho patrones: «propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un servicio real)» y enlazar `pruebas/test_almacenamiento_simulado.py` además de `test_politica.py`.
2. **Rótulo «Parcial» en filas de hipótesis** (confirmed, bajo) — Cambiar a «Hipótesis (valor)» las filas de Cloud Security Posture («Antigüedad máxima del reporte», «Excepción con responsable y vencimiento», «Dueño y plazo de remediación», «Frecuencia de evaluación continua»), Seguridad de Contenedores («Excepciones explícitas») e IaC («Plan guardado como artefacto sensible», con «Hipótesis (premisa)»), conservando el texto de la cláusula.
3. **Aprobación de Servicios Gestionados F08 sin `tipo: identidad`** (confirmed, bajo) — Agregar `tipo: identidad` a F08 (y a Seguridad de Contenedores F07 si se quiere la misma regla visual) y regenerar diagramas; hoy IaC F10, Virtualización F08, Landing Zones F07 y Policy as Code F07 se dibujan con trazo de identidad y Servicios Gestionados F08 no.
4. **Historial de revisión dentro del README de patrón** (confirmed, bajo) — Quitar o reformular las frases «pasaron a `hipotesis` en la revisión global v1» (IaC) y «se alineó en la revisión global v1» (Contenedores y Virtualización): el README describe el patrón, la trazabilidad de la corrección ya está en `correcciones-v1.md`.
5. **Criterio sin STRIDE para lecturas de configuración** (possible) — La justificación escrita para Policy as Code («alterarlo cambia todas las decisiones sin tocar el objeto evaluado») también describe la etiqueta de namespace que lee Contenedores F06 y la línea base de Cloud Security Posture F05. Lo que de verdad distingue a Policy as Code es que comprueba la integridad en el propio flujo de lectura (firma, parámetro ausente, excepción vencida); conviene dejar solo ese argumento o confirmar la diferencia con el dueño del criterio.

</details>

<details>
<summary>Details</summary>

## Cabecera de Validacion.md sin actualizar en Servicios Gestionados

El caso de V07 y la tabla de casos de `Validacion.md` de Servicios Gestionados sí se reescribieron en la ola (V01 a V13, todos «Parcial (requiere Runner o SIEM)»), pero la línea 5 conserva el texto de `origin/main`: «Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: pruebas/test_politica.py (verificación estática de config.yaml)». Los otros ocho patrones dicen «Estado: propuesto, sintético, no ejecutado (…)» y enlazan su simulador y `test_politica.py`. Aquí el documento omite `test_almacenamiento_simulado.py`, que sí existe, pasa (81 pruebas) y está descrito en el README (fila de la tabla de pruebas, línea 503). La regla de la ola pide que toda prueba figure como «propuesto, sintético, no ejecutado». El README sí dice «propuesto, ejemplo sintético», de modo que README y documento de validación quedan descoordinados. `build_pruebas.py --check` no lo detecta porque no lee esa línea.

## Rótulos de «Qué respalda cada cita» que no siguen el valor de `revision`

La v1 pidió bajar diez parámetros a `hipotesis` y el commit a1cdd68 lo hizo, con la fila de los cuatro README correspondientes reescrita como «Hipótesis (valor)». Cloud Security Posture y Seguridad de Contenedores ya estaban en `hipotesis` desde la tanda 2, pero sus filas dicen «Parcial» y recién en el texto aclaran que los valores son hipótesis (por ejemplo, «las 24 horas son hipótesis de laboratorio» en la fila de «Antigüedad máxima del reporte»). IaC «Plan guardado como artefacto sensible» también es `hipotesis` en el JSON y el README la rotula «Parcial»; el párrafo de la línea 510 explica que es hipótesis por premisa, pero la fila no lo dice. El contenido es correcto; el rótulo difiere del de Landing Zones, Virtualización, Kubernetes, Serverless y la propia IaC en sus otros tres parámetros, y quien filtre por «Hipótesis» no verá seis filas.

## Trazo de las aprobaciones y marca confidencial

Después de la corrección, las cinco aprobaciones (IaC F10, Landing Zones F07, Policy as Code F07, Servicios Gestionados F08 y Virtualización F08) son «🔒 identidad» con `confidencial: true`, y Contenedores F07 también. El generador de diagramas usa `tipo` para el trazo: con `tipo: identidad` la flecha es discontinua y en la secuencia es `-->>`. IaC F10 y Virtualización F08 recibieron `tipo: identidad` en a1cdd68, igual que Landing Zones F07 y Policy as Code F07, pero Servicios Gestionados F08 (`🔒 identidad`) no lo tiene y se dibuja con flecha común (`APR -->|"F08 · aprobación del cambio 🔒"| IAM`). Lo mismo ocurre con otros flujos de identidad que el pase v1 no tocó (Contenedores F07, F08 y F09, Cloud Security Posture F08 y F09, Kubernetes F03, F07 y F08, Serverless F07), de modo que el dominio no usa `tipo: identidad` de forma uniforme; el efecto es solo visual y no cambia el análisis STRIDE.

## Texto de revisión dentro del README de patrón

Tres README llevan texto sobre el proceso de revisión en lugar del patrón: IaC (línea 510, «pasaron a `hipotesis` en la revisión global v1, con el mismo criterio que Contenedores…»), Contenedores (nota de F07, «se alineó en la revisión global v1») y Virtualización (nota de F08). El README del patrón es lo que lee un adoptante; la trazabilidad de la corrección pertenece a `correcciones-v1.md`. La explicación de la regla (la aprobación lleva la identidad del aprobador) sí conviene conservarla.

## Criterio sin STRIDE en lecturas de configuración

La v1 lo señaló como posible y la corrección lo dejó escrito en los README de Cloud Security Posture, Contenedores y Policy as Code, con la salvedad de que el dueño del criterio no lo confirmó. El texto añadido en Policy as Code justifica el STRIDE de F05 y F06 con que lo leído «decide por sí mismo cada admisión, de modo que alterarlo cambia todas las decisiones sin tocar el objeto evaluado». Ese argumento también vale para la etiqueta de namespace que decide el nivel en Contenedores F06 y para la línea base de Cloud Security Posture F05, que van sin STRIDE. El segundo argumento del mismo texto sí distingue los casos: Policy as Code comprueba la integridad de lo cargado en el propio flujo de lectura (firma del paquete, parámetro ausente, excepción vencida), y los otros dos la tratan en el flujo administrativo que escribe. Conviene dejar solo ese segundo argumento.

## Recontraste de citas (muestra distinta a la v1)

Descargué y leí el 2026-12-23 las páginas y PDF siguientes, y comparé cada cláusula citada contra el texto.

Pod Security Standards: la descripción de Restricted («a costa de cierta compatibilidad»), Baseline sin contenedores privilegiados, espacios de nombres del host ni `hostPath` («must be disallowed» y «must be forbidden»), Restricted con no root, descarte de todas las capacidades («must drop ALL») y seccomp explícito («must be explicitly set»), la introducción de cada nivel con «should be enforced/disallowed», la fila de escalada de privilegios con «should not», y la nota de v1.25 y kubelets anteriores a v1.24 («should be pinned to a version prior to v1.25»).

Pod Security Admission: modos enforce, audit y warn, etiquetas por modo y de versión (`v1.38` o `latest`), audit y warn sobre los recursos de carga y enforce solo sobre pods, exenciones «explicitly enumerated» con usuario, runtime class y namespace, la advertencia sobre cuentas de controladores («should generally not be exempted») y las tres métricas. Coinciden.

Validating Admission Policy: acciones Deny, Warn y Audit y la prohibición de usar Deny con Warn, `failurePolicy` con Fail por defecto, `parameterNotFoundAction` obligatorio y `params` nulo, «declarative, in-process alternative to validating admission webhooks», la frase de que es parte del plano de control y hay que escribirla y desplegarla con mucho cuidado, y `messageExpression` con valores de `params`. Coinciden.

OWASP Logging Cheat Sheet («Data to exclude»), OWASP Secrets Management («Dynamic Secrets» y «Expiration», con el aviso de que el TTL solo expira la credencial si el destino valida la vigencia) y OWASP API4:2023 (límites de gasto y alertas de facturación, tercer escenario de 13 a 8 mil dólares, código sin servidor). Coinciden.

NIST SP 800-190, secciones 3.4.3 (modo privilegiado) y 4.4.3 (automatizar el cumplimiento de la configuración, evaluar de forma continua y aplicar de forma activa, perfiles seccomp por defecto como mínimo). NIST SP 800-125A Rev. 1: HY-SR-20 (NIC dedicada o segmento virtual con firewall y subredes de origen, sección 7.2), HY-SR-19 (administración central, «must» para las configuraciones de referencia, sección 7.1), HY-SR-18 (sección 6.5) y la mención de TLS o SSH en la sección 7. Este PDF como el de SP 800-190 salen del host `nvlpubs.nist.gov`, que sigue sin registrar; las cláusulas lo declaran y cuentan en la decisión abierta.

Sin comillas sobre paráfrasis: las cláusulas con «» son citas en inglés de PSS, «one option» de SP 800-125 (comprobada en la v1) y términos del propio patrón atribuidos como tales («solo adición» «es la forma que elige el patrón», «TLS con verificación del servidor», «sin ruta al plano de gestión»). Las únicas cláusulas con host no registrado son las de `docs.aws.amazon.com` (Landing Zones 7, Servicios Gestionados 13), ya decisión abierta. No hay normas de pago en el dominio.

Lo que no recontrasté en este pase: las páginas de AWS de Landing Zones y Servicios Gestionados (decisión abierta); OPA «security», «policy-testing», «management-bundles» y «management-decision-logs» (OPA «Terraform» lo leyó la v1); NIST SP 800-125A solo en las cláusulas indicadas (el resto de HY-SR no se releyó); OWASP CI/CD Security Cheat Sheet y las demás páginas de Kubernetes (Network Policies, RBAC, Auditing, Service Accounts) ya recontrastadas por la v1; fichas OSA y documento de CSA. Las cláusulas NIST 800-53 no se recontrastaron aquí; la v1 tomó una muestra de nueve y comparó contra la misma copia local del catálogo que usaron los autores.

## Coherencia entre archivos y verificación mecánica

Comprobé por script en los nueve patrones: cada flujo tiene filas STRIDE o `sin_stride` no vacío (nunca ambos); cada fila STRIDE tiene amenaza, mitigación, parámetros existentes y un caso que lista esos parámetros y tiene criterio; cada parámetro apunta a un caso que lo lista; las filas STRIDE del README coinciden en número con `arquitectura.json` y la clasificación de cada flujo coincide con la del README; cada `sin_stride` aparece en el README; los `atlas-id.json` apuntan a su capacidad. Ningún simulador usa direcciones fuera de 127.0.0.1 ni ejecuta procesos.

Corrí todo sobre una copia exportada con `git archive` (más un `git init` en la copia para `check_mcp.py`) para no tocar el repo, que sigue sin cambios. `build_diagramas.py`, `build_pruebas.py` y `build_oscal.py` con `--check` devuelven 0. `check_mcp.py` termina en «MCP OK · BAN-03 → VB-03 → evidencia pendiente · cruces de API con fuentes». `f02.py audit` no reporta errores estructurales ni enlaces sin resolver. Las suites de patrón con `env -i` pasan 73, 79, 83, 97, 86, 82, 82, 81 y 80 pruebas (usé el venv `_venv-ola4` porque `_venv-mcp` no tiene pytest ni PyYAML); `.atlas/feature-02` 21, `.atlas/visual` 32 y `.atlas/oscal` 10. El export OSCAL tiene 94 componentes, 92 con controles, 2 sin controles y 129 `control-id`, igual que el README corregido. `sources.json` no cambió en la rama.

No corrí `medir_profundidad.py` contra `_med/global-fix.json` ni el conjunto de pruebas `retrieval`. No volví a comparar los conteos de IDs y enlaces contra `origin/main`; la v1 los verificó y la corrección v1 solo tocó 16 archivos, todos revisados en su diff.

</details>

<details>
<summary>File map</summary>

Por cada patrón, bajo `09. Cloud y Plataformas/<capacidad>/Patrones/<patrón>/`: `README.md`, `Validacion.md`, `arquitectura.json`, `casos.json`, `config.yaml`, `diagrama.json`, `parametros.json`, `politica.json` y `pruebas/test_*_simulado.py`. Los defectos de este pase están en `Servicios Gestionados/Patrones/Responsabilidad compartida en almacenamiento/Validacion.md` (línea 5), `Cloud Security Posture/.../README.md` (filas de respaldo de las líneas 491, 494, 498 y 499), `Seguridad de Contenedores/.../README.md` (línea 462), `Infrastructure as Code/.../README.md` (líneas 499 y 510) y `Servicios Gestionados/.../arquitectura.json` (F08). Derivados: `.atlas/oscal/atlas-component-definition.json` y `Explorar/ATLAS.html`. Diff completo: `git diff origin/main` en `/projects/sandbox/atlas-wt/ola-09-cloud` (84 archivos). Revisión previa: `2026-12-23-global-review-v1.md`.

</details>
