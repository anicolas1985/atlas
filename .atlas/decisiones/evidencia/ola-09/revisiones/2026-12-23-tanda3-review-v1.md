# Tanda 3 de la ola 4 (dominio 09): Landing Zones, Policy as Code y Servicios Gestionados elevados al rigor de API REST

La tanda eleva tres patrones con el mismo método de las tandas 1 y 2: más flujos con STRIDE, parámetros con cláusula leída, casos V## con criterio de aceptación y un simulador en 127.0.0.1 que prueba cada criterio contra variantes defectuosas. Las citas que recontrasté se sostienen casi todas y las pruebas y derivados pasan. Los problemas están en cómo se etiqueta lo que se leyó y en la trazabilidad de unas filas STRIDE de Policy as Code.

Watch for:
- **Servicios Gestionados, "Bloqueo de acceso público"** muestra «cláusula contrastada con la fuente» en la columna Revisión, pero su primera cita (CSA) es una hipótesis sin texto leído. Una página de AWS que el autor sí leyó dice lo que la hipótesis quería decir y no se usó (confirmado).
- **Policy as Code, F02 fila T (V08)** declara mitigada la alteración de la respuesta del motor con un parámetro que solo autentica al cliente; el README admite que la integridad de la respuesta queda sin modelar ni probar (confirmado).
- **Policy as Code, V05 y V12** (aprobación de cambios y de excepciones) cuelgan de F05 y F06, que el propio README dice que solo modelan lectura. Los patrones hermanos agregaron un actor y un flujo de aprobación; este no (probable).
- **Landing Zones y Servicios Gestionados** apoyan sus cláusulas en AWS dentro de entradas con marco "NIST SP 800-53" y enlace a csrc.nist.gov. La declaración del host está en el texto, pero la métrica de fuentes no registradas da 0 porque solo mira el enlace (confirmado).

**Verdict**: NEEDS_CHANGES

## High-level view

Landing Zones (Guardrail organizacional) pasa de 7 a 13 filas STRIDE y de 4 a 13 parámetros, con un flujo y un actor nuevos para la aprobación (F07, APR). El problema es de encuadre: el README llama genérico al patrón, pero los valores de `config.yaml`, los términos de los parámetros y las lecturas de apoyo hablan de SCP de AWS, y esas lecturas viajan dentro de entradas NIST.

Policy as Code (Política declarativa de admisión) cita Kubernetes y OPA como marcos propios, con hosts registrados. Sus fallas son de trazabilidad. F05 y F06 llevan STRIDE con amenazas del camino de escritura (aprobar, publicar, excepcionar) sobre flujos de lectura, y la fila de la respuesta del motor se apoya en un parámetro que no la cubre. Además, una cláusula de Kubernetes incluye una frase que la página no dice.

Servicios Gestionados (Responsabilidad compartida en almacenamiento) es el que más AWS usa. La cita a CSA se declaró hipótesis sin texto, pero eso no se propagó a la etiqueta de revisión ni a la primera cláusula del patrón, y la página de AWS que sí formula el reparto de responsabilidades quedó sin usar donde hacía falta.

Entre los tres patrones y los de Contenedores hay un bloque repetido de parámetros (excepción, aprobador distinto, respuesta mínima, campos del evento, registro de solo adición) con valores que ya divergen (30 y 90 días; 7, 8 y 9 campos). Las notas lo registran como decisión del usuario. Una frase del README de Policy as Code sobrestima el solapamiento con el patrón de Kubernetes.

<details>
<summary>Issues (16)</summary>

Bloqueantes:

1. **Etiqueta "contrastada" sobre cita CSA no leída (Servicios Gestionados, "Bloqueo de acceso público", README L422 y `parametros.json` ~L102)** (confirmado): bajar la revisión del fundamento CSA a hipótesis visible, o quitar el texto de la cláusula y dejar CSA solo como puntero; no mostrar «cláusula contrastada con la fuente» para el parámetro entero mientras su primera cita no se leyó.
2. **Fila F02 T de Policy as Code (V08)** (confirmado): la alteración de la respuesta entre motor y punto de aplicación no la mitiga "Canal autenticado con el motor" tal como está probado (solo autenticación del cliente). Agregar un parámetro de TLS con verificación del servidor, con SC-8 y un caso, o retirar la fila y declarar la brecha.
3. **V05 y V12 sobre F05 y F06 (Policy as Code)** (probable): mover las filas de aprobación de cambio y de excepción a un flujo de aprobación con actor, como hicieron Landing Zones (F07/APR) y Servicios Gestionados (F07/F08), o justificar por qué un flujo de lectura las sostiene.
4. **Frase de Kubernetes que la página no dice (Policy as Code, "Objeto evaluado tomado de la solicitud")** (confirmado): quitar «no a datos que declare quien la envía» de la cláusula atribuida a la página y dejarlo como regla del patrón; marcar la revisión como hipótesis, que es como la lista el propio autor en sus notas.

Recomendados:

5. **AWS dentro de entradas NIST (Landing Zones y Servicios Gestionados)** (confirmado): separar cada lectura de AWS en su propia entrada de `fundamento` con marco "AWS Organizations" o "Amazon S3 (host no registrado)" y su enlace, para que la métrica de fuentes no registradas la cuente. La decisión de registrar el host sigue siendo del usuario.
6. **`revisada` donde las notas cuentan hipótesis abiertas** (confirmado): alinear Servicios Gestionados ("Purga con aprobación", "Credenciales de corta duración", "Clave separada del acceso a datos"), Policy as Code ("Firma verificada del paquete de política", "Objeto evaluado tomado de la solicitud") y Landing Zones ("Campos del evento de decisión", nueve campos) con lo que dicen las notas, o corregir las notas.
7. **Landing Zones dice "genérico" y usa vocabulario de AWS** (confirmado el vocabulario; posible que no valga en Azure o GCP): decidir si el patrón queda en AWS Organizations o se separa lo específico de AWS. Las notas ya lo dejan como decisión 2 del usuario.
8. **Solapamiento sobrestimado con Kubernetes (Policy as Code README L494)** (confirmado): el patrón de Kubernetes (NetworkPolicy y RBAC) solo comparte "datos excluidos de la auditoría". Limitar la frase a Seguridad de Contenedores.
9. **Deriva de valores entre patrones** (confirmado): excepción a 30 días en Landing Zones, Policy as Code y Servicios Gestionados, a 90 en Contenedores y Cloud Security Posture; campos del evento en 7, 8 y 9. Decidir si el dominio fija un valor común o declara que cada patrón elige el suyo.
10. **V07 y V08 de Landing Zones comprueban la configuración contra sí misma** (confirmado): reconocer en el README que V08 no tiene parte simulada con valor propio, como ya se reconoce para V07, o quitar la marca de "escrito en parte" de ambos.
11. **V08 de Policy as Code** (confirmado): documentar en `casos.json` que el simulador no prueba TLS ni la identidad del servidor (hoy solo lo dice el README).
12. **Fila F06 de Servicios Gestionados** (confirmado): cita "Versionado y retención" con V09, pero ese parámetro se prueba con V05. Citar V05 o separar las filas.
13. **Narrativa de F01 en Landing Zones** (confirmado): "El recorrido de una petición" (L174) usa F01 como intento de crear un recurso, y la etiqueta del flujo es «política y asignación». Alinear el texto o la etiqueta.
14. **Categoría STRIDE de dos filas** (probable): Policy as Code F02 "El motor no responde y se admite todo" está como D, pero la consecuencia es una admisión indebida (E o T); Servicios Gestionados F04 "apagan el registro" está como D. Revisar la categoría.
15. **V06 de Servicios Gestionados** (confirmado): el criterio "Se rechaza o queda pendiente" admite dos resultados distintos. Fijar uno.
16. **Salida de la organización no modelada (Landing Zones)** (posible): la página de buenas prácticas que el autor leyó recomienda una SCP que impida abandonar la organización o cerrar la cuenta. El patrón no menciona ese escape del límite. Evaluar una fila o un límite declarado. Además, las notas llaman «fecha futura» al 10 de julio de 2026 y esa fecha ya pasó.

</details>

<details>
<summary>Details</summary>

## Qué recontrasté y qué no pude recontrastar

Descargué el 2026-12-23 el texto de las páginas de AWS Organizations (SCP, evaluación de SCP, buenas prácticas de la cuenta de administración), de Amazon S3 (bloqueo de acceso público, buenas prácticas de seguridad, versionado, MFA delete), de Kubernetes (Validating Admission Policy, completa) y de OPA (Policy Testing, Security, Bundles, Decision Logs). Las afirmaciones del patrón que comparé coinciden: las SCP no afectan a la cuenta de administración ni a roles vinculados a servicio, la denegación en cualquier nivel prevalece, quitar `FullAWSAccess` sin reemplazo hace fallar todas las acciones, deshabilitar el tipo de política desasocia las SCP, los cuatro ajustes de bloqueo y la recomendación de activarlos en la cuenta, el aviso de que quitar el bloqueo reexpone lo que ya era público, la recomendación de no guardar credenciales de larga duración, `aws:SecureTransport`, SSE-S3 por defecto, Object Lock, el marcador de borrado del versionado y que MFA delete es un segundo factor del mismo titular. De Kubernetes sostienen `validationActions`, `failurePolicy` con `Fail` por defecto, `parameterNotFoundAction` obligatorio, `params` nulo sin parámetro, las anotaciones de auditoría con prefijo y la advertencia de que la política es parte del plano de control. De OPA sostienen `default allow := false` con decisión indefinida rechazada, autenticación apagada por defecto, `--fail-on-empty`, la firma de paquetes (solo un bloque `signing` fuerza la verificación), la máscara de decision logs y el límite de tasa.

De NIST releí el enunciado de 22 controles en `_rev/NIST_SP-800-53_rev5_catalog.json`. El SHA-256 coincide con el declarado y las paráfrasis son fieles. El catálogo está fuera del repositorio, así que quien revise desde el repo no puede repetir ese contraste sin obtener el archivo.

No pude recontrastar: el documento Security Guidance v5 de CSA (la página del artefacto en cloudsecurityalliance.org solo tiene la descripción y la descarga pide iniciar sesión; la portada de la guía solo dice que trata el modelo de responsabilidad compartida, como declara el autor); la página de SP 800-53 en csrc.nist.gov; las tarjetas locales de OSA SP-011 y las correspondencias T-CC-## que los tres README declaran; la sintaxis de SCP y la página de CloudTrail de S3 (las descargué sin compararlas cláusula por cláusula; de la segunda solo confirmé que cubre eventos de nivel de objeto); Azure y GCP, que el autor tampoco leyó. No ejecuté `f02.py audit`, `medir_profundidad.py` ni las pruebas de `.atlas/feature-02` y `.atlas/visual`, porque escriben `derived/` o salidas dentro del repo y el encargo pide no editarlo.

Ejecuté con `env -i` y sin escribir en el repo: `pruebas/` de los tres patrones (73, 81 y 81 pasan), `build_diagramas.py --check`, `build_pruebas.py --check` y `build_oscal.py --check` (los tres en 0). El export OSCAL coincide con las etiquetas de los diagramas (13, 14 y 15 controles). Un script propio cruzó `parametros.json`, `casos.json` y `arquitectura.json`: toda fila apunta a un parámetro existente y todo parámetro tiene caso y fila, salvo la fila que señalo en "Detalles menores". Ningún patrón usa `sin_stride`, y no encontré en el texto nuevo ninguna afirmación de ejecución real.

## AWS dentro de entradas NIST, con la métrica ciega

En Landing Zones y Servicios Gestionados, cada lectura de AWS vive en el campo `clausula` de una entrada con `marco: "NIST SP 800-53 Rev.5"` y `enlace` a csrc.nist.gov, precedida de «Lectura de apoyo: documentación de ... leída ... en docs.aws.amazon.com (host no registrado en sources.json, no se registra)». Cumple el criterio uniforme de la ola, que pide declarar el host en cada cláusula. Pero `medir_profundidad.py` calcula `fuentes_no_registradas` por el prefijo del `enlace` (línea 142), y por eso las notas informan 0 en ambos patrones aunque hay lecturas de un host no registrado en 6 de los 13 parámetros de Landing Zones y en 12 de los 15 de Servicios Gestionados. Quien filtre por marco o por enlace no las encuentra, y la columna Revisión dice «cláusula contrastada con la fuente» sobre la fila entera.

Policy as Code muestra el camino: Kubernetes y OPA son entradas propias, con marco, enlace y host registrado. En Contenedores y Virtualización el texto de SP 800-190 y SP 800-125 vive en nvlpubs.nist.gov pero es el mismo documento que el enlace de csrc, así que no es el mismo caso. Aquí el contenido es de otra fuente. Corresponde una entrada de `fundamento` por fuente (confianza: confirmado). Registrar `docs.aws.amazon.com` o bajar esas lecturas a apoyo sigue siendo decisión del usuario.

## Hipótesis de CSA y etiqueta de revisión en "Bloqueo de acceso público"

El autor leyó la portada de CSA, comprobó que no formula que la configuración sea responsabilidad del cliente y lo declaró: «No contrastada ... Queda como hipótesis declarada, sin cita». Mantener la hipótesis es correcto: el host está registrado y no se inventó cita. Recontrasté la portada: (`/research/guidance`) solo dice que la guía cubre «understanding the shared responsibility model», y el artefacto v5 no se puede leer sin cuenta.

El problema está en lo que rodea a la hipótesis. La entrada CSA es la primera del parámetro, con `enlace` y marco propios, y la fila del README (L422) termina en «cláusula contrastada con la fuente (el valor sigue siendo criterio)». Las otras dos citas de ese parámetro dicen de sí mismas «Cobertura parcial: no habla de acceso público». Lo que sostiene el valor es la página de AWS, que no está registrada. El diagrama (L274 y L353) muestra «Responsabilidad compartida (CSA, sin contrastar; proveedor, leído)», que sí es honesto, pero la tabla de parámetros no lo es (confianza: confirmado).

La misma frase que se buscaba en CSA está en la página «Security in Amazon S3», que el autor leyó completa: el cliente es responsable de gestionar sus datos, incluido el cifrado, de gestionar el acceso con IAM y otras configuraciones del servicio y de activar controles detectivos como CloudTrail. El README la cita al final (L553) pero no la usa en la cláusula del parámetro. Usarla como lectura de apoyo (con el host declarado) y dejar CSA como puntero sin texto resuelve el punto 1 del encargo sin cambiar la decisión del autor.

## F05 y F06 de Policy as Code: STRIDE sobre flujos de lectura

ADR-003 admite STRIDE si el flujo cruza un límite, toca identidad, secretos o datos sensibles, o es administrativo. En Policy as Code F05 (motor lee la política) y F06 (motor busca excepción) están dentro de la zona del motor. El README (L352) justifica que deciden la admisión, y el riesgo residual (L497) concede que «modelan la lectura» y que quién escribe la política o la excepción no se modela. Tres de las cinco filas son válidas como lectura: V06 (solo se activa un paquete con firma verificada, y esa verificación ocurre al cargar), V10 (el parámetro ausente) y V11 (la excepción vencida no aplica al consultarla). Las otras dos no lo son. V05 («se activa una versión que nadie aprobó o que su propio autor aprobó») y V12 («quien pide una excepción la aprueba») son amenazas del camino de publicación, y el caso que las prueba (activar con autoaprobación, aprobar con la misma persona) no ejercita ninguno de los dos flujos del modelo (confianza: probable; lo único que haría falta confirmar es que el simulador no los modele de otra forma, y el README ya dice que la aprobación real queda manual).

Los otros dos patrones de la tanda resolvieron lo mismo con un actor y un flujo de aprobación (F07 y APR en Landing Zones; F07 y F08 en Servicios Gestionados). Policy as Code puede hacerlo igual, o mover V05 y V12 a un flujo que modele la publicación. Que F05 y F06 tengan STRIDE aunque no crucen zona es defendible por ADR-003 y no es el problema: el bundle de OPA se descarga de un servidor, así que la integridad del origen de la política es una frontera real aunque el diagrama la dibuje dentro de la zona. Lo que falta es que las filas apunten a lo que el flujo hace.

## Canal con el motor: autenticar al cliente no protege la respuesta

La fila F02 T dice «La decisión se altera o la emite un tercero entre el motor y el punto de aplicación» y cita "Canal autenticado con el motor" (V08). El valor es `engine.auth: token` en `config.yaml`, y V08 prueba que sin credencial o con credencial inválida el motor no responde. Eso protege al motor del cliente falso; no protege al punto de aplicación de una respuesta falsa ni de una alterada. La integridad del lado servidor es TLS con verificación del servidor, y el README (L500) lo admite: el simulador «solo modela la autenticación del cliente; la integridad de la respuesta en tránsito (TLS) queda manual».

Hay un segundo efecto. La página de seguridad de OPA dice que la autenticación del cliente debe resolverse con TLS, y que `--authentication=tls` no apaga los listeners HTTP. Con `auth: token` sin TLS, el token viaja en claro. El valor propuesto, «token o TLS de cliente», no exige TLS. SC-8 está citado en el parámetro y su propia cláusula dice que no cubre cómo autenticar al cliente (confianza: confirmado).

## Cláusula de Kubernetes con una frase que la página no dice

La cláusula de "Objeto evaluado tomado de la solicitud" dice que las expresiones acceden al objeto de la solicitud, `oldObject`, los atributos y los parámetros, «no a datos que declare quien la envía», y lleva «cláusula contrastada con la fuente: página leída». La lista de variables es correcta (la página la da). La negación final no está en la página, y es la regla del patrón, que el propio README presenta aparte como regla del patrón (L422, «Qué respalda cada cita»). Además, el objeto de la solicitud lo envía el solicitante, así que la frase tal como está puede leerse al revés. El parámetro figura `revisada` y las notas lo cuentan entre las hipótesis abiertas. Debe quedar como hipótesis con la cláusula limitada a lo que la página dice (confianza: confirmado).

Una condición se debilita. La página dice «Deny and Warn may not be used together since this combination needlessly duplicates ...»; la cláusula de "Modo de aplicación" lo pasa a «no deben usarse juntos», que suena a recomendación.

## Landing Zones: un patrón genérico con la semántica de las SCP de AWS

El README (L439) dice que el patrón es genérico y que «las equivalencias con AWS son un ejemplo». Pero `config.yaml` fija `management_account: not-covered` y `uncovered_documented: [management-account, service-linked-roles, principals-outside-org]`, el valor del parámetro de entidades no alcanzadas repite esos tres, V07 prueba que esa lista contenga esas tres entidades (`test_guardrail_simulado.py` L142 y L439 a L441), y las cláusulas de "Unidad de prueba antes de la raíz" y de "Cambio con aprobación" son semántica de SCP (`FullAWSAccess`, desactivar el tipo de política). Que la cuenta de administración quede fuera, que un permiso exija un Allow en cada nivel o que un rol vinculado a servicio no se pueda restringir son propiedades de AWS Organizations. No leí Azure ni GCP y el autor tampoco, así que la generalización no tiene respaldo (confianza: confirmado para el vocabulario; posible para la diferencia con otros proveedores).

Por eso las citas de AWS quedan atadas al patrón, que es la decisión 2 de las notas. Mi lectura: mientras no se decida, la ficha y el alcance deberían decir «ejemplo: AWS Organizations» y los valores de `config.yaml` deberían llevar su origen. La decisión sigue siendo del usuario.

Dos asuntos más de este patrón. La página de buenas prácticas de la cuenta de administración que el autor leyó recomienda una SCP en la raíz que deniegue `organizations:LeaveOrganization` y `account:CloseAccount`, y que las organizaciones creadas por la consola después del 10 de julio de 2026 la reciben automáticamente; el patrón no modela que una cuenta salga de la organización y se libere del límite (confianza: posible; haría falta confirmar que no está cubierto por otra fila). Y las notas llaman «fecha futura» a esa fecha, que a la fecha de la revisión ya pasó.

## Solapamiento con Kubernetes y Seguridad de Contenedores

El README de Policy as Code (L494) dice que comparte con Contenedores «y con el de Kubernetes los parámetros de modo de aplicación, excepciones, respuesta mínima, campos del evento y datos excluidos del registro». Comparé las listas de parámetros. Contenedores tiene "Modo enforce activo", "Excepciones explícitas", "Respuesta de rechazo mínima", "Campos del evento de decisión" y "Datos excluidos del registro". El patrón de Kubernetes (NetworkPolicy y RBAC) tiene solo "Datos excluidos de la auditoría" y "Auditoría de la API". La frase debe limitarse a Contenedores para ese bloque (confianza: confirmado).

El solapamiento con Contenedores está declarado. Lo que merece una decisión es la deriva: la excepción es de 30 días en tres patrones de la tanda y de 90 en Contenedores y Cloud Security Posture, y el evento lleva 7 campos en Policy as Code y Contenedores, 8 en Cloud Security Posture e IaC y 9 en Landing Zones y Virtualización. Todos son valores de laboratorio y las notas lo registran como decisión 1 del usuario.

## Valores marcados revisada que las notas cuentan como hipótesis

La etiqueta que genera el repositorio para `revisada` es «cláusula contrastada con la fuente (el valor sigue siendo criterio)», y las tandas anteriores la usaron así para valores de diseño con cita parcial. Aplico ese criterio. Lo que no cuadra es que las notas de la tanda listan como hipótesis abiertas valores que `parametros.json` deja en `revisada`: en Servicios Gestionados, que la purga exija aprobación de otra persona y que el almacenamiento rechace claves estáticas, y además "Clave separada del acceso a datos", cuyas dos citas dicen «no menciona claves» y «es criterio del patrón»; en Policy as Code, que el motor ignore lo declarado por el solicitante y tratar un paquete como componente de CM-14; en Landing Zones, los nueve campos del evento. O las notas o el JSON están mal (confianza: confirmado). ADR-004 punto 4 manda mantener como hipótesis el valor que el texto citado no dice.

## Pruebas simuladas: dos casos circulares y un criterio flojo

En Landing Zones, V07 y V08 son circulares. El simulador lee `guardrail.uncovered_documented` y `guardrail.rejection_check` de `config.yaml` y los casos comprueban esos mismos valores, de modo que no aportan evidencia más allá de `test_politica.py`. Las notas reconocen a V07 como el caso más débil, pero V08 queda igual de hueco y ambos figuran como «escrito en parte». En Policy as Code, V08 prueba autenticación del cliente por token y nada más (ver arriba). En Servicios Gestionados, V06 acepta «Se rechaza o queda pendiente», dos resultados distintos, y V13 acepta que el acceso siguiente no figure en el registro, lo cual documenta el hueco pero no lo cierra.

## Detalles menores

En Servicios Gestionados, la fila F06 cita los parámetros "Cambio de configuración con aprobación" y "Versionado y retención" con el caso V09, pero el segundo se prueba con V05 (`arquitectura.json`, flujo F06). En Landing Zones, «El recorrido de una petición» usa F01 como el intento de crear un recurso, y la etiqueta del flujo es «política y asignación». En Policy as Code F02 "El motor no responde y se admite todo" y en Servicios Gestionados F04 "apagan el registro" están clasificadas como D: la primera describe una admisión indebida y la segunda manipulación o repudio (confianza: probable). La fila F03 I de Landing Zones y de Policy as Code («la respuesta revela la regla») descansa en una hipótesis declarada sobre cuánto detalle devuelve el servicio real.

</details>

<details>
<summary>File map</summary>

Rutas bajo `09. Cloud y Plataformas/` del worktree `/projects/sandbox/atlas-wt/ola-09-cloud`. Diff completo: `git diff origin/main` (commits 8e7248d, f6c092e, 3c34f8f, b1a588a, 95d8280).

Cloud Landing Zones/Patrones/Guardrail organizacional de creación de recursos/: README.md (STRIDE, 13 parámetros, citas de AWS en L419 a L435, recorrido L174, riesgo residual L513), arquitectura.json (7 flujos, nodo APR), parametros.json (13), casos.json (13 parciales), config.yaml, politica.json (17 reglas), diagrama.json (6 etapas, 13 controles), Validacion.md, pruebas/test_guardrail_simulado.py (nuevo).

Policy as Code/Patrones/Política declarativa de admisión/: README.md (STRIDE L333 a L352, solapamiento L494, límites L489 a L502), arquitectura.json (6 flujos, F05 y F06 con STRIDE), parametros.json (14, marcos Kubernetes y OPA propios), casos.json (14), config.yaml, politica.json, diagrama.json, Validacion.md, pruebas/test_admision_simulada.py (nuevo).

Servicios Gestionados/Patrones/Responsabilidad compartida en almacenamiento/: README.md (CSA en L14, L274, L353, L422, L445, L528 y L552; páginas de S3 en L441), arquitectura.json (8 flujos, nodos ADM y APR), parametros.json (15), casos.json (13), config.yaml, politica.json, diagrama.json, Validacion.md, pruebas/test_almacenamiento_simulado.py (nuevo).

.atlas/oscal/atlas-component-definition.json: 13, 14 y 15 controles para los tres patrones. Explorar/ATLAS.html: regenerado (binario, no revisado).

Fuentes que descargué para esta revisión, en `/projects/sandbox/_rvtmp/t3/`: páginas de AWS Organizations, Amazon S3, Kubernetes, OPA y CSA.

</details>
