# Ola 7, dominio 02. Personas y Concientización: verificación de las correcciones de la reseña global (v2)

Esta segunda pasada revisa `git diff 817e2ea..HEAD` en `ola-02-personas` (HEAD `c817cc6`) y comprueba que `ca630ef`, `6fd37bc`, `b3bede9` y `c817cc6` resuelven las observaciones 1 a 4 de `2026-global-review.md` y el detalle de `politica.json`. Las cuatro se resuelven sin regresiones: `min_evidence: 2` quedó en `Baseline.md` (tabla y bloque JSON, en el orden de `config.yaml`) y en `contrato.json`; el criterio de V11 de Laboratorio en el contrato es textual al de `casos.json` y `Validacion.md`; el valor de «Campos del evento de decisión» dice «nueve campos, con el aprobador cuando lo hay» en `parametros.json` y en las tres filas del README; y las notas `laboratorio-hardening.md` y `escalamiento-hallazgo.md` coinciden con los commits y con los artefactos (16 y 15 parámetros y casos, 9 flujos, 17 y 16 filas STRIDE, solo F07 `sin_stride`, 14 y 13 claves de configuración, 15 y 11 controles OSCAL). Las verificaciones mecánicas se repitieron y salen limpias; el árbol está limpio.

Watch for: (1) `2026-global-review.md` tenía una observación "likely" de que `politica.json` usaba `ge` para `humanrisk.min_evidence` mientras la prueba trata 3 como defectuoso; `ca630ef` la cierra con `eq` (confirmed). (2) La nota de Simulación (`simulacion-autorizada.md`, fuera del alcance de los commits de esta pasada) conserva la línea inicial «16 parámetros y 16 casos», aunque la propia nota aclara entre paréntesis que el estado final es 17; menor, confirmed. (3) La observación 5 (cierre administrativo) queda para el orquestador y no bloquea.

**Verdict**: APPROVED

## High-level view

Los fixes de contenido son mínimos y no tocan simuladores, pruebas ni `config.yaml`; el conteo de pruebas no cambia (94, 80, 82 y 77). El visor `Explorar/ATLAS.html` del HEAD es idéntico al que regenera `refresh --apply` sobre una copia exportada del HEAD, y esa corrida no modifica otro archivo versionado.

Las dos notas nuevas son fieles: cada cifra, lista de controles y referencia a commit que se pudo contrastar coincide con el repo. La de Laboratorio registra que `contrato.json` se corrigió después (`6fd37bc`).

<details>
<summary>Issues (1)</summary>

1. **Línea inicial de la nota de Simulación (confirmed, menor, no bloquea)** `ola7/notas/simulacion-autorizada.md` abre «Qué quedó» con «16 parámetros y 16 casos (V01 a V16)», con la aclaración del 17 entre paréntesis. Reescribir como «17 parámetros y 17 casos (V01 a V17)». Ya figuraba en la v1 como nota menor y las notas no estaban en el alcance de los cuatro commits.

</details>

<details>
<summary>Details</summary>

## Resolución de las observaciones 1 a 4 y del detalle de politica.json

`ca630ef` agrega `min_evidence` a `Baseline.md` entre `human_review` y `reviewer_independent`, igual que `config.yaml`, y al bloque `configuration.parameters` de `contrato.json` en la misma posición. Los tres valores (`config.yaml:13`, `Baseline.md` líneas 16 y 42, `contrato.json:142`) son 2, igual que el mínimo que usa V06 en el simulador (`test_intervencion_simulado.py:135`) con las variantes defectuosas 1 y 3 (línea 454). El mismo commit cambia el operador de la regla «Evidencias mínimas para corroborar» de `ge` a `eq`, con lo que la política coincide con la prueba: 3 ya no pasa ninguna de las dos. No quedan otros valores de `config.yaml` ausentes de `Baseline.md` o `contrato.json` en este patrón.

`6fd37bc` copia a `contrato.json` de Laboratorio el criterio de V11 con el tope de 24 horas. Ahora es textual al de `Validacion.md` (V11) y a `casos.json`, y el README (línea 549) declara el tope como valor de laboratorio ligado a `MAX_PLAZO_H`.

`b3bede9` corrige el valor en `parametros.json` y en las tres filas del README (tabla de parámetros, de hipótesis y de componentes). No quedan ocurrencias de «nueve campos y el aprobador» en el dominio 02.

`c817cc6` es solo el visor binario (3419249 a 3419266 bytes), consistente con los 17 bytes de diferencia por el texto cambiado en Simulación y el contrato de Intervención.

## Fidelidad de las notas nuevas

`laboratorio-hardening.md`: los commits citados (`18c0f7e`, `bba08de`) existen y tocan lo que dice la nota. «Había 8 flujos, 4 sin STRIDE» coincide con `817e2ea` (F05 a F08). Los 14 valores de `training`, los 16 parámetros y casos, los 9 flujos, las 17 filas STRIDE sin flujo `sin_stride` y los 15 controles de OSCAL (AC-5, AC-6, AT-3, AT-4, AU-12, AU-3, IA-2, SA-3(2), SC-7, SI-11, SI-12 con sus tres mejoras, SI-7) coinciden con el repo. Las 11 hipótesis listadas son 11. La mención de que `contrato.json` quedó fuera de `bba08de` es exacta (ese commit toca README, Validacion y casos).

`escalamiento-hallazgo.md`: `3df145c`, `3785367` y `bba08de` existen. «7 flujos, 3 sin STRIDE» coincide con la base (F05 a F07). Los 13 valores de `champions`, 15 parámetros y casos, 9 flujos, 16 filas STRIDE, F07 como único `sin_stride` y los 11 controles (con PM-15 fuera) coinciden. `bba08de` toca solo el README de este patrón, que es lo que la nota atribuye. Las 10 hipótesis listadas son 10. Ninguna de las dos notas contiene em dashes.

Las cifras de mutación (29 valores con solo `status`, `authority` y `environment` vivos) y los puntajes de profundidad (22,0 a 0,0 y 19,0 a 2,0) dependen de `_med/` y no se reejecutaron. Las pruebas de 80 y 77 casos que las sustentan sí pasan.

## Verificaciones mecánicas repetidas

`f02.py audit`: `structural_errors` y `unresolved_links` vacíos. `build_diagramas.py --check`, `build_pruebas.py --check` y `build_oscal.py --check`: 0 desactualizados. Pruebas de los cuatro patrones bajo `env -i`: Laboratorio 80, Escalamiento 77, Intervención 82, Simulación 94, todas pasan. `.atlas/feature-02`: 21 pasan (más 17 subpruebas). `.atlas/visual`: 32 pasan. Visor idéntico al regenerado.

</details>

<details>
<summary>File map</summary>

Rutas bajo `02. Personas y Concientización/`. Diff completo: `git diff 817e2ea..HEAD` en `ola-02-personas`; las correcciones de esta pasada son `git diff c817cc6~4..c817cc6`.

- `Riesgo Humano/Patrones/Intervención proporcional con revisión humana/` (`ca630ef`): `Baseline.md` y `contrato.json` con `min_evidence: 2`; `politica.json` con operador `eq`.
- `Formación Técnica/Patrones/Laboratorio de hardening con rúbrica/contrato.json` (`6fd37bc`): criterio de V11 con el tope de 24 horas.
- `Concientización/Patrones/Simulación autorizada y reporte seguro/` (`b3bede9`): valor de «Campos del evento de decisión» en `parametros.json` y README.
- `Explorar/ATLAS.html` (`c817cc6`): visor regenerado.
- Fuera del repo, `.agents/tasks/rigor-resto/ola7/notas/`: `laboratorio-hardening.md` y `escalamiento-hallazgo.md`.

</details>

**Verdict**: APPROVED
