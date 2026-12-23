# Tanda 2 de la ola 4 (dominio 09): Contenedores, Cloud Security Posture y Virtualización elevados al rigor ADR-002..ADR-010

Esta tanda eleva tres patrones del dominio 09: "Admisión de pod con perfil restringido" (Seguridad de Contenedores), "Detección de drift y verificación de cierre" (Cloud Security Posture) y "Plano de administración segregado" (Virtualización). Cada uno gana flujos y filas STRIDE con parámetro y caso V##, un simulador en 127.0.0.1 y controles NIST visibles en OSCAL (11, 17 y 18). No se perdió ningún ID de flujo, nodo, vista, caso, parámetro, regla de política ni enlace del README. Las citas de Kubernetes, SP 800-53 (OSCAL), SP 800-190, SP 800-125 y SP 800-125A que recontrasté contra la fuente real se sostienen en lo esencial, con las excepciones de abajo.

Watch for: (1) las cláusulas de SP 800-190 en Contenedores no declaran que el texto salió de `nvlpubs.nist.gov` (host no registrado), mientras que las de Virtualización sí; la regla pide declararlo y los dos patrones deben decir lo mismo (confirmed). (2) La cláusula de Pod Security Standards dice que la página redacta los controles con «should», pero casi todas las filas de controles de Restricted dicen «must» (confirmed). (3) CA-5 respalda "Excepciones explícitas" solo por analogía y lleva la etiqueta "contrastada" (confirmed).

**Verdict**: NEEDS_CHANGES

## High-level view

Las lecturas desde `nvlpubs.nist.gov` (SP 800-190, SP 800-125, SP 800-125A) son compatibles con ADR-004 y con la etiqueta "contrastada" siempre que cada cláusula declare el host. El texto leído es el de la publicación que cita el enlace registrado (`csrc.nist.gov`), y recontrasté las cláusulas de esos tres documentos contra los PDF y coinciden, incluidos los «must» y «should». ADR-006 impide registrar el host sin aprobación del usuario, pero no impide leer ahí la misma publicación. Falta uniformidad: Virtualización declara el host y Contenedores no.

Contenedores: cambió el origen de F07 y la zona de EXC, y no se perdió ningún ID. El cambio se sostiene con las páginas de Pod Security Admission y de configuración del controlador, y el README lo documenta. Los 17 casos y las 17 filas STRIDE enlazan parámetro y caso sin huecos. Los defectos son de fidelidad de cita: «should» frente a «must» en PSS y la cita débil de CA-5.

Cloud Security Posture: la cobertura STRIDE y las tres razones `sin_stride` (F05, F06, F07) son coherentes con ADR-003. La fuente OSCAL salió de una copia local, pero es byte a byte la del repositorio oficial de NIST (misma versión 5.2.0). El único reparo es de trazabilidad: la copia vive fuera del repositorio y las cláusulas no dicen de dónde salió.

Virtualización: la reasignación de las tres filas STRIDE (F02 R, F04 R y F03 I, antes V04 y V05, ahora V15 y V17) corrige citas que no probaban la mitigación y deja V04 en F08. Las cláusulas de SP 800-125 y 800-125A conservan los «should» y «must» del texto. Queda una inconsistencia entre la clasificación de los flujos F05 y F06 y lo que sus amenazas dicen que transportan.

Los tres paquetes de `pruebas/` pasan con `env -i` (82, 79 y 80 pruebas), solo abren sockets en 127.0.0.1 y todos los documentos dicen "propuesto, sintético, no ejecutado". `build_oscal.py --check` da 0 desactualizados.

<details>
<summary>Issues (7)</summary>

1. **Host de SP 800-190 sin declarar en Contenedores** (confirmed) — Las cláusulas de "Perfil restringido obligatorio" y "Modo enforce activo" (`parametros.json`) y la fila del README dicen "PDF que enlaza la página de csrc.nist.gov" sin nombrar `nvlpubs.nist.gov` ni que no está registrado. Agregá la misma aclaración que usa Virtualización ("alojado en nvlpubs.nist.gov, host no registrado en sources.json") en esas dos cláusulas, en la fila "Última revisión" y en la fila de "Modo enforce activo" del README, y regenerá los derivados.
2. **Decisión pendiente sobre `nvlpubs.nist.gov`** (confirmed) — Es el mismo caso en Contenedores y Virtualización y lo decide el usuario: registrar el host (ADR-006 punto 3) o bajar esas cláusulas a "no contrastadas". Mientras no se decida, la etiqueta se sostiene solo con la declaración del host de la issue 1. Mantené la decisión abierta en las notas.
3. **«should» frente a «must» en Pod Security Standards** (confirmed) — La cláusula de "Perfil restringido obligatorio" (y el README, filas de la tabla de parámetros y "Qué respalda cada cita") dice que la página redacta los controles con «should». La introducción de Restricted dice «should be enforced/disallowed», pero las filas de Host Namespaces, Privileged Containers, Running as Non-root, Seccomp y Capabilities dicen «must». Reescribí la cláusula para conservar ambas condiciones.
4. **CA-5 como respaldo de "Excepciones explícitas"** (confirmed) — La propia cláusula dice que la analogía con una exención con fecha límite es criterio del patrón; CA-5 trata del plan de acción para corregir debilidades, no de exenciones de admisión (ADR-004 punto 4). Sacá CA-5 de ese parámetro, o dejala citada sin la etiqueta "contrastada" y con la analogía declarada como criterio del patrón. Si CA-5 no figura en otra parte del patrón, el export OSCAL pasa de 11 a 10 controles y hay que regenerarlo.
5. **Valores de laboratorio marcados `revisada`** (likely) — En Cloud Security Posture, 24 horas (antigüedad y frecuencia), 30 días y 90 días, y en Contenedores 90 días, se declaran "hipótesis de laboratorio" en el texto pero el parámetro dice `revision: revisada`; en cambio "Vigencia de la autenticación multifactor" (15 minutos, Virtualización) sí lleva `hipotesis` por la misma razón. Unificá el criterio: o `hipotesis` para todo valor sin respaldo, o una nota en el README que explique por qué el valor numérico no cambia la revisión.
6. **Clasificación de flujos con credenciales o factores** (confirmed para Virtualización, possible para Cloud Security Posture) — En Virtualización, F05 está "interno" y `confidencial: false` aunque su fila STRIDE I habla de que un tercero lee "credenciales o comandos", y F06 transporta la referencia del factor de autenticación. Los `campos` solo listan referencias (`identity_ref`, `factor_ref`), así que o se ajusta la amenaza ("referencias de identidad y comandos") o se sube la clasificación. En Cloud Security Posture, F08 y F09 (cambios administrativos de la línea base y de las excepciones) quedan "interno", mientras que sus equivalentes en Contenedores (F08, F09) son "identidad" y F09 es `confidencial: true`; revisá si la lista de excepciones, que es un mapa de lo que el evaluador no ve, merece el mismo trato.
7. **Procedencia de la copia local del catálogo OSCAL** (likely) — Las cláusulas dicen "contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0" y la copia está en `/projects/sandbox/_rev/` (fuera del repositorio). Es idéntica a la de `usnistgov/oscal-content` (SHA-256 `64ca6b4161de51ab6af098a7d101d326f14c95e1abf721396cd8a049e8115eeb`), pero ningún README lo dice, y el de Cloud Security Posture ni siquiera menciona que fue una copia local. Anotá URL y hash en las notas de la ola o en el README de cada patrón.

</details>

<details>
<summary>Details</summary>

## SP 800-190, SP 800-125 y SP 800-125A leídos en nvlpubs.nist.gov: encaje con ADR-004, ADR-006 y la etiqueta "contrastada"

ADR-004 pide contrastar contra el texto real y marcar "contrastada" solo después. ADR-006 trata como no respaldada una cita a una fuente que no esté registrada ni aprobada, y prohíbe agregar fuentes sin aprobación del usuario. El enlace de cada cláusula apunta a `csrc.nist.gov/pubs/sp/800/...`, que cae bajo el prefijo registrado de `NIST-OSCAL`. Lo que no está registrado es el host desde donde se descargó el PDF. Descargué los tres PDF yo mismo (`NIST.SP.800-190.pdf`, `nistspecialpublication800-125.pdf` y `NIST.SP.800-125Ar1.pdf`, 63, 35 y 39 páginas) y las cláusulas citadas coinciden con el texto, incluidos los matices:

SP 800-190 §3.4.3 describe el modo privilegiado ("access to all the devices on the host") y §4.4.3 dice que las organizaciones "should use tools or processes that continuously assess configuration settings ... and actively enforce them" y "at a minimum ... should ensure that containers are run with the default [seccomp] profiles". SP 800-125 §4.1 dice "must be encrypted using FIPS-approved methods" para comunicaciones de gestión por redes no confiables, "should be restricted by a firewall" si la administración remota está habilitada, y presenta la red de gestión dedicada como "one option". SP 800-125A Rev. 1 trae HY-SR-18, HY-SR-19 y HY-SR-20 con los «should» y el «must» de las configuraciones de referencia tal como las cita el patrón. También es correcta la advertencia del patrón de que TLS o SSH hacia el hipervisor queda fuera del alcance de SP 800-125A (§7, lista de prácticas "not addressed in this document").

Mi lectura: el uso de "contrastada" es legítimo, porque se leyó el texto de la misma publicación que cita el enlace registrado, y ADR-006 regula qué fuentes se agregan al registro, no desde qué mirror oficial se lee una publicación ya registrada. Es una interpretación, y las notas del autor plantean bien que la decisión final es del usuario. Dos condiciones para sostenerla: que cada cláusula declare el host y que el README lo repita. Virtualización cumple (cada cláusula termina en "alojado en nvlpubs.nist.gov, host no registrado en sources.json" y el README lo dice en "Última revisión" y en "Qué respalda cada cita"). Contenedores no: sus dos cláusulas de SP 800-190 y su README dicen "PDF que enlaza la página de csrc.nist.gov", y solo la sección de fuentes del README menciona `nvlpubs.nist.gov` sin decir que no está registrado. Un lector que abra solo `parametros.json` o el visor no se entera. Las notas de Contenedores incluso aclaran que decidieron "sin afirmar que se leyó desde csrc.nist.gov", pero omitir el host real en la cláusula es más débil que declararlo. Además, la lectura se hizo con `curl` y `pypdf` y no con `web_fetch` (las reglas de la ola hablan de `web_fetch`), lo que las notas de Virtualización declaran como decisión abierta y las de Contenedores solo mencionan de pasada.

## Origen de F07 y zona de EXC en Contenedores: sin IDs perdidos

Comparé contra `origin/main` por script: no se perdió ningún flujo, nodo, vista, caso, parámetro, regla de política ni enlace del README. Solo F07 cambió (antes de C, runtime, a EXC; ahora de B, controlador, a EXC) y el nodo EXC pasó de la zona RUN a la zona API, ambos IDs intactos. El cambio se sostiene con las páginas de Kubernetes: la de Pod Security Admission dice que las exenciones se configuran de forma estática en la configuración del controlador y que las solicitudes que cumplen un criterio de exención se ignoran, y la de configuración del controlador las pone en la `AdmissionConfiguration` que recibe el kube-apiserver. El README lo documenta en "Correcciones al modelo". El flujo ahora cae dentro de una misma zona y se mantiene con STRIDE por la regla de identidad de ADR-003; la cita de "Cuentas de controladores sin exención" coincide con la página ("should generally not be exempted, as doing so would implicitly exempt any user that can create the corresponding workload resource").

## «should» frente a «must» en la cláusula de Pod Security Standards

La cláusula de "Perfil restringido obligatorio" termina diciendo "La página redacta los controles con «should» (deberían imponerse o prohibirse)". El texto de la página tiene 11 apariciones de «should» y 12 de «must». La introducción de cada nivel dice "The following listed controls should be enforced/disallowed", pero las filas de controles de Restricted usan «must» (por ejemplo "Containers must drop ALL capabilities", "Seccomp profile must be explicitly set", "Sharing the host namespaces must be disallowed"); «should not be allowed» aparece en escalada de privilegios. Como la regla de la ola pide conservar las condiciones MUST/SHOULD, la cláusula tiene que reflejar ambas, no una sola. La misma frase aparece en el README (tabla de parámetros y "Qué respalda cada cita"). El resto de esa cláusula (Restricted incluye Baseline, a costa de cierta compatibilidad, la versión v1.25 con `os.name` y los kubelets anteriores a v1.24) coincide con la página.

## CA-5 y el valor de las excepciones en Contenedores

La cláusula de CA-5 en "Excepciones explícitas" dice que la analogía con una exención con fecha límite "es criterio del patrón". Las notas del autor reconocen que es "la cita más débil" y que se conservó porque ya estaba. Según ADR-004 punto 4, una cita respalda el valor solo si el texto lo dice; CA-5 (plan de acción y hitos para corregir debilidades) no habla de exenciones de admisión. Los controles que sí respaldan el parámetro son CM-6 y CM-3, con cobertura parcial declarada. En `parametros.json` CA-5 solo figura en este parámetro; si se quita y no queda en otra parte del patrón, el export OSCAL pasaría de 11 a 10 controles y habría que regenerarlo.

## Fuente OSCAL leída de una copia local en Cloud Security Posture

El catálogo local (`_rev/NIST_SP-800-53_rev5_catalog.json`, 10.448.237 bytes) tiene el mismo SHA-256 que `https://raw.githubusercontent.com/usnistgov/oscal-content/main/nist.gov/SP800-53/rev5/json/NIST_SP-800-53_rev5_catalog.json` (versión 5.2.0, OSCAL 1.2.3), así que la lectura es válida. Recontrasté contra él CA-7, CM-8, CA-5, RA-5, IA-9, AU-5, SI-11, AC-12, IA-2(1) y SC-24; las cláusulas coinciden, incluidas las coberturas parciales que el autor declara. El reparo es de trazabilidad: la copia está fuera del repositorio, la cláusula no dice de dónde salió y el README de este patrón no menciona que fue una copia local (el de Virtualización sí). Los enlaces apuntan a la página de csrc.nist.gov del control, que no se leyó; el autor lo declara.

Sobre los valores numéricos: 24 horas, 30 días y 90 días están reconocidos como hipótesis de laboratorio en el texto, pero esos parámetros quedan `revisada`, a diferencia de los 15 minutos de Virtualización, que sí van como `hipotesis`.

## Filas STRIDE reasignadas en Virtualización

Las tres filas reasignadas son F02 R "No se sabe quién hizo un cambio sensible" (antes V04, ahora V15), F04 R "No se puede demostrar qué decisión se tomó" (antes V05, ahora V15) y F03 I "La respuesta revela por qué falló la validación" (antes V05, ahora V17). La reasignación es correcta: el parámetro anterior ("Datos excluidos del registro", "Doble aprobación en cambios sensibles") no mitigaba esas amenazas, y la fila de F02 citaba una doble aprobación que no deja rastro. V04 sigue cubierto por F08, con el parámetro "Doble aprobación en cambios sensibles", y V05 mantiene la fila de F04 sobre credenciales y tokens. Ningún ID cambió de significado: V01 a V04 se reescribieron con criterios más estrictos, y V01 ahora separa la zona de red de la lista de orígenes.

F05 y F06 dejaron de estar sin declarar y llevan filas STRIDE (ningún flujo queda sin análisis), lo que corresponde por ADR-003 (identidad y cruce desde un puesto no confiable). El reparo es de coherencia: F05 está "interno" y `confidencial: false`, y su fila I habla de que un tercero lee "credenciales o comandos", mientras que sus `campos` son `identity_ref, destination, source_id`. F06 transporta `factor_ref` y `authenticated_at` con la misma clasificación. Después de las lecciones de la tanda 1 sobre datos sensibles, conviene que la amenaza y la clasificación digan lo mismo.

En Cloud Security Posture, F08 (cambiar la línea base) y F09 (declarar o renovar una excepción) son flujos administrativos y quedan "interno" con `confidencial: false`. Sus equivalentes en Contenedores (F08, F09) son "identidad" y F09 es confidencial. No es un error de ADR-003, pero deja dos criterios en un mismo dominio; la lista de excepciones vigentes es, en la práctica, el mapa de lo que el evaluador no ve.

## Qué recontrasté y qué no

Recontrasté contra la fuente real (leída el 2026-12-23): Pod Security Standards (todas las referencias a «should»/«must», Restricted frente a Baseline, v1.25 y `os.name`, v1.24), Pod Security Admission (enforce, audit y warn, exenciones, cuentas de controladores, métricas y su comportamiento ante errores no fatales, ejemplo de versión), la página de configuración del controlador (nivel por defecto privileged y versión latest), la de RBAC good practices (sección "Namespace modification"), SP 800-190 §3.4.3, §3.4.5, §3.5.5, §4.1.2, §4.3.1, §4.4.3 y §4.4.5, SP 800-125 (resumen y §3.1 y §4.1), SP 800-125A (HY-SR-12, HY-SR-18, HY-SR-19, HY-SR-20 y la lista de prácticas fuera de alcance), los controles OSCAL ya listados, y el mapa de OSA SP-011 (T-CC-001, T-CC-002 y T-CC-006 con sus controles).

No pude recontrastar: la lectura selectiva de RBAC good practices que hizo el autor (yo leí la página entera, pero solo verifiqué la sección de modificación de Namespace); los controles OSCAL AC-2, AC-3, AC-5, AC-6, AC-6(1), AC-17 y sus mejoras, CM-2, CM-3, CM-5, CM-6, CM-7, SC-7 y SC-7(5), SC-39, SI-4, AU-3, AU-12 y IA-2; la numeración exacta de secciones citada para SP 800-125A (6.5, 7.1 y 7.2; coincide con el orden del texto, pero no verifiqué los títulos); las tarjetas OSA SP-002, SP-028 y SP-041 (solo confirmé que SP-041 menciona "deprecated"); el resto de cada publicación NIST; y las páginas de csrc.nist.gov de cada norma, que solo dan el resumen. Tampoco ejecuté `f02.py audit`, `build_diagramas.py --check` ni `build_pruebas.py --check`; sí corrí las tres carpetas `pruebas/` con `env -i` y `build_oscal.py --check`.

## Pruebas y alcance de lo escrito

Los simuladores implementan la misma regla que declara el parámetro, así que las pruebas comprueban el criterio del caso y que las variantes defectuosas lo incumplen, no que un hipervisor, un kube-apiserver o un evaluador real se comporte así; los README lo declaran como brecha abierta. No se probó, y las notas lo admiten: SELinux, AppArmor, sysctls y exenciones por RuntimeClass (Contenedores); acumulación de "desconocido" sin plazo de escalamiento y regiones que el inventario no expone (Cloud Security Posture); la vía de emergencia (break-glass) y la versión mínima de TLS o SSH (Virtualización).

</details>

## File map

<details>
<summary>Archivos cambiados</summary>

Diff completo: `git diff origin/main` en `/projects/sandbox/atlas-wt/ola-09-cloud` (rama `ola-09-cloud`, commits 47690e9, 3397ae0, 401a3d5, f9ebdbe y cb360b1).

Cada patrón (rutas bajo `09. Cloud y Plataformas/`): `README.md` (flujos, tabla STRIDE, parámetros y fuentes ampliados), `Validacion.md` (casos nuevos), `arquitectura.json` (flujos, nodos, `sin_stride` y filas STRIDE), `casos.json` y `parametros.json` (casos y parámetros con cláusulas), `config.yaml` y `politica.json` (claves y reglas nuevas), `diagrama.json` (etapas y fundamentos por control NIST), y `pruebas/test_*_simulada.py` (simulador y variantes defectuosas, archivo nuevo).

- `Seguridad de Contenedores/Patrones/Admisión de pod con perfil restringido/`: 9 flujos (F08, F09 nuevos), nodo ADM y zona PLT nuevos, EXC movido a la zona API, `pruebas/test_admision_simulada.py`.
- `Cloud Security Posture/Patrones/Detección de drift y verificación de cierre/`: 9 flujos (F08, F09 nuevos), nodo ADM, vista `gob`, `pruebas/test_postura_simulada.py`.
- `Virtualización/Patrones/Plano de administración segregado/`: 7 flujos (F08 nuevo), nodo APR, `pruebas/test_administracion_simulada.py`.
- `.atlas/oscal/atlas-component-definition.json`: regenerado, 11, 17 y 18 controles para los tres patrones.
- `Explorar/ATLAS.html`: regenerado (binario).

</details>
