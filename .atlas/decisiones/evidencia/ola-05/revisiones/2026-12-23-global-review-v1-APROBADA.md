# Elevación de los cinco patrones del dominio 05 Dispositivos y Endpoints al rigor ADR-002..ADR-010 (v1)

La ola 5 (19 commits entre e4792aa y b508077 en `ola-05-endpoints`) lleva a rigor cinco patrones: Despliegue controlado y retest, Baseline de sistema operativo con verificación de drift, Acceso móvil condicionado por postura e integridad, Acceso a aplicación mediante contenedor administrado, y Detección y aislamiento autorizado. Cada uno gana flujos con STRIDE por flujo (o `sin_stride` con razón), parámetros y casos V## con cláusula y criterio, `politica.json` y un simulador en 127.0.0.1 dentro de `pruebas/`. Los controles NIST de cada patrón están en el export OSCAL y el visor está regenerado. Las trece correcciones de la revisión de la tanda 2 y las seis de la tanda 1 están resueltas en el código y en los documentos.

Watch for: ninguno bloqueante. Quedan dos límites ya declarados por los patrones: los simuladores prueban la configuración y el modelo, no una plataforma real (confirmado), y SP 800-124 Rev. 2 no trata la atestación, que se apoya en MASWE y Play Integrity con developer.android.com declarado como fuente no registrada (confirmado).

**Verdict**: APPROVED

## High-level view

Despliegue controlado ya no deja que la emergencia salte la ventana. `op_ampliar` evalúa la ventana en la ruta de emergencia, la F05 (boletín) declara `sin_stride` apoyada en el origen externo y en que la acción se decide en F01 y F06, y el README ya no dice que SP 800-40 «recomienda» suscribirse.

Baseline rechaza la excepción sin aprobador (409 `sin_aprobador`) antes de comparar con el solicitante, que era el hueco de la tanda 1.

Acceso móvil da STRIDE a F05, liga el desafío al dispositivo y prueba sujeto, nivel alto y versión mínima. BYOD corrige la etiqueta de F01, declara la lista de bloqueo de exportación y prueba la excepción de clase pública.

Detección y aislamiento exige ahora un caso con autorización para ese equipo, trata el equipo no registrado como impacto alto, limita la reversión al SOC con el caso del aislamiento, toma el aprobador de la aprobación registrada, rechaza aprobar sin solicitud o con caso inexistente (409), y `salud` lista también los sensores que nunca reportaron.

Las verificaciones del repositorio pasan en el worktree: 397 pruebas de patrón (79, 77, 91, 78 y 72) con `env -i`, 53 de `.atlas/feature-02` y `.atlas/visual`, `build_oscal.py --check`, `build_diagramas.py --check` y `build_pruebas.py --check` en 0, `f02.py audit` sin errores estructurales ni enlaces sin resolver, y `refresh --apply` sin cambios. Los nombres de los últimos parámetros de los cinco patrones aparecen en `Explorar/ATLAS.html`.

<details>
<summary>Issues (0)</summary>

Sin acciones pendientes. Los dos límites de Watch for son declaraciones del patrón y no requieren cambio.

</details>

<details>
<summary>Details</summary>

## Correcciones de las revisiones previas verificadas en el código

Hardening: `op_excepcion` (test_baseline_simulado.py, línea 168) rechaza con 409 cuando falta el aprobador y con 403 cuando coincide con el solicitante. Despliegue: `op_ampliar` (línea 156) aplica `maintenance_window` también a la emergencia; la emergencia solo acorta la observación al canario de 30 minutos y exige aprobación. Detección: `op_aislar` (líneas 160 a 182) comprueba firma ligada a equipo y caso, caso existente con solicitud y host coincidente, aprobación ligada a caso y host, un solo uso y vigencia; `op_revertir` (186 a 194) exige rol `soc`, el caso del aislamiento y canal. Móvil: la decisión se verifica contra sujeto y dispositivo (línea 182) y el objeto contra el dueño registrado en el backend (línea 186). Los tests de política y los de cada simulador pasan.

## Rigor transversal

Los flujos sin STRIDE quedan limitados a F05 de Despliegue, con razón y riesgo residual en README y `arquitectura.json`; los otros cuatro patrones analizan todos sus flujos. No hay em dashes en las líneas agregadas dentro del dominio. Todas las pruebas son modelos en memoria con servidor 127.0.0.1 y no actúan sobre dispositivos. `.atlas/feature-02/derived/` no queda sin versionar (lo borré tras mis ejecuciones de `audit` y `refresh`). Los dos únicos archivos fuera del dominio son `.atlas/oscal/atlas-component-definition.json` y `Explorar/ATLAS.html`, ambos derivados.

## Alcance de esta pasada

Verifiqué por lectura y ejecución las correcciones señaladas en las dos revisiones previas y las comprobaciones de la herramienta. No releí contra los PDF las cláusulas que las revisiones previas ya contrastaron; los commits posteriores solo tocaron las cláusulas del enlace de API1 y los textos de los hallazgos. No ejecuté mutaciones nuevas sobre los simuladores, de modo que la lista de propiedades ligadas que las revisiones previas encontraron sin prueba quedó verificada por lectura de las pruebas y del código, no por mutación.

</details>

<details>
<summary>File map</summary>

Cinco carpetas bajo `05. Dispositivos y Endpoints/<capacidad>/Patrones/<patrón>/` con README, Validacion, arquitectura, casos, config, diagrama, parametros, politica y `pruebas/test_*_simulado.py`. Derivados: `.atlas/oscal/atlas-component-definition.json` y `Explorar/ATLAS.html`.

Diff completo: `git diff origin/main` en `/projects/sandbox/atlas-wt/ola-05-endpoints`.

</details>
