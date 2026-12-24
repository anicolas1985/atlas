# Tanda 1 de Gobierno y Riesgo: tres patrones elevados al rigor ADR-002 a ADR-010 (v1)

La tanda eleva «Tratamiento y aceptación de riesgo residual», «Evaluación basada en resultados observables» y «Cobertura de telemetría con denominador verificable». Cada uno pasa de 4 parámetros y 4 casos manuales a 19, 21 y 21 parámetros y casos con simulador local en 127.0.0.1, más análisis STRIDE por flujo, citas contrastadas con el catálogo OSCAL 5.2.0 y con PDF de NIST, y diagrama con controles Rev.5 que alimentan el export OSCAL. Los tres commits de patrón, el de OSCAL y el del visor son coherentes entre sí. Todas las verificaciones mecánicas pasan, y las pruebas fallan cuando se relaja el comportamiento.

Watch for: (1) las hipótesis citan cláusulas leídas en nvlpubs.nist.gov, host fuera de `sources.json`; están declaradas «fuente no registrada» pero la regla de la ola pide que las hipótesis se apoyen solo en fuentes registradas (possible, no bloqueante); (2) el patrón de riesgo residual asigna la aceptación por severidad aunque SP 800-37 R-4 dice que la aceptación explícita no se delega; la discrepancia está declarada y queda como decisión del usuario (confirmed, no bloqueante); (3) falta el README de `revisiones/` que indique la revisión aprobada (confirmed, tarea del orquestador).

**Verdict**: APPROVED

## High-level view

El rigor STRIDE se aplicó solo donde corresponde. En los tres patrones los flujos que cruzan el límite de confianza o son administrativos (aceptación, exclusión, aprobación de rúbrica, publicación de inventario) llevan mitigación, parámetro y caso V##. Los flujos de lectura dentro de una zona van como `sin_stride` con razón y riesgo residual: uno en los patrones 1 y 2, tres en el 3. No aparecen amenazas inventadas, y toda referencia a parámetro o caso resuelve.

Las citas se sostienen. Los extractos de 800-53 (PM-9, RA-7, AU-3, PM-10, PM-29, AC-5, SI-11, CA-6) coinciden con el catálogo OSCAL local. Las cláusulas declaran cobertura parcial cuando la fuente no dice lo que el parámetro exige, y 12 de 19, 12 de 21 y 16 de 21 parámetros quedan como hipótesis. ISO 27001, 27005, 27004 y 31000 se declaran no leídas y no se marcan contrastadas en ninguna parte.

Las pruebas son reales. Todos los simuladores escuchan en 127.0.0.1 con `ProxyHandler({})` y una prueba que fija un proxy hostil. Relajar cada clave de `config.yaml` (22 a 24 por patrón) hace fallar la suite en los tres patrones, y desactivar el tope de exclusiones en el simulador del patrón 3 hace fallar V12.

La coherencia entre artefactos se mantiene. `f02.py audit`, `build_diagramas.py --check`, `build_pruebas.py --check` y `build_oscal.py --check` dan 0. Los controles NIST de cada patrón están en OSCAL (14, 13 y 21). Los IDs de flujo previos, los enlaces del README y los IDs de política no se perdieron, y los enlaces a `Políticas/` están intactos.

<details>
<summary>Issues (4)</summary>

1. **Hipótesis con cláusulas de host no registrado** (possible) — varias hipótesis (p. ej. «Aviso previo a la expiración», «Tope de exclusiones», «Nivel limitado por la evidencia más débil») llevan cláusulas leídas en nvlpubs.nist.gov. Decidir si esa lectura basta bajo la regla «hipótesis solo con fuentes registradas» o si se registra el host (propuesto en las notas).
2. **«Dueño del riesgo» como `revisada` con una sola fuente leída en host no registrado** (possible) — su único apoyo es IR 8286 tabla 2, leída en nvlpubs.nist.gov. Confirmar que `revisada` es aceptable o bajarla a hipótesis.
3. **Delegación de aceptación frente a SP 800-37 R-4** (confirmed, ya declarada) — el patrón 1 asigna autoridad por severidad y NIST dice que la aceptación explícita es del oficial autorizador. Resolver la decisión 1 de las notas antes de elevar el patrón 4 de la ola.
4. **README de `revisiones/` ausente** (confirmed) — la ola exige un README en `.atlas/decisiones/evidencia/ola-01/revisiones/` que indique la revisión aprobada. Crearlo al cerrar.

</details>

<details>
<summary>Details</summary>

## Fuentes de NIST leídas en un host fuera de `sources.json`

Las cláusulas de SP 800-37, 800-39, 800-30, IR 8286, 800-55 y CSF 2.0 enlazan a csrc.nist.gov o nist.gov (registrados) pero el texto se leyó en el PDF de nvlpubs.nist.gov. Cada cláusula lo dice con la fórmula «fuente no registrada: ese host no figura en sources.json» (108 apariciones), y el README repite el aviso en «Estándares y fundamentos técnicos». La declaración cumple la regla de transparencia.

La tensión está en las hipótesis. La regla de la ola dice que una hipótesis lleva cláusula solo de fuentes registradas y, si no, se declara sin inventar cita. Aquí 8 de 12, 7 de 12 y 11 de 16 parámetros hipótesis incluyen al menos una cláusula leída en nvlpubs, a veces la única (p. ej. «Una escala por evaluación», «Aviso previo a la expiración», «Tope de exclusiones»). Las citas no son inventadas y sí leídas, así que el riesgo es de política y no de veracidad. «Dueño del riesgo» es `revisada` apoyada solo en IR 8286 leído en el mismo host.

## Delegación de la aceptación frente a SP 800-37 R-4

El patrón de riesgo residual define cuatro roles por severidad (comité, dirección, responsable de dominio, dueño del servicio). La cláusula de «Autoridad de aceptación delegada» recoge R-4 («no se puede delegar») como discrepancia con el patrón y la deja en hipótesis con cobertura parcial. El plazo máximo de 180 días, el aviso de 30 y la delegación de 365 no tienen cifra en ninguna fuente leída y también van como hipótesis. Es honesto, pero el patrón queda con un modelo que NIST no respalda hasta que el usuario decida.

## Pruebas: qué demuestran y qué no

La suite de cada patrón carga `config.yaml` y ejecuta el criterio de cada V## contra el simulador conforme y contra variantes con un valor relajado. Las mutaciones de config detectadas fueron todas (patrón 1: 24 de 24, patrón 2: 22 de 22, patrón 3: 23 de 23, copias fuera del árbol). Una mutación del código del simulador (tope de exclusiones) también se detecta. No probado: mutaciones sobre `casos.json` o `contrato.json`, y la fidelidad del simulador respecto de un servicio real, que por diseño no existe (todo «propuesto, sintético, no ejecutado»).

Las pruebas comprueban reglas que el propio simulador implementa a partir del config, así que prueban la coherencia entre la política y su criterio de aceptación, no un sistema desplegado. La tabla de estado de los casos queda en `modo: parcial` y el README lo dice.

## Em dashes en las listas de etapas del README

Las líneas `**1 · Describir** — _¿...?_` contienen em dash en las tres READMEs. Salen del bloque generado por `build_diagramas.py` (`paso_a_paso`), que además tiene un test que fija ese formato; no se editan a mano y ya existían en la base. El texto escrito a mano no tiene em dashes.

</details>

<details>
<summary>File map</summary>

Cada patrón (`01. Gobierno y Riesgo/<capacidad>/Patrones/<patrón>/`) cambió: README (fundamentos, STRIDE, flujos sin STRIDE, hipótesis), Validacion.md y Baseline.md regenerados, arquitectura.json (zonas, flujos, STRIDE, `sin_stride`), casos.json (V01 a V19/V21), parametros.json (19/21/21 con fundamento y cobertura parcial), config.yaml (claves ampliadas), contrato.json y politica.json regenerados, diagrama.json (controles Rev.5, vistas nuevas), `pruebas/test_*_simulado.py` (simulador 127.0.0.1). Además: `.atlas/oscal/atlas-component-definition.json` regenerado y `Explorar/ATLAS.html` regenerado (contiene los parámetros nuevos de los tres patrones). Diff completo: `git diff origin/main` en la rama `ola-01-gobierno`.

</details>
