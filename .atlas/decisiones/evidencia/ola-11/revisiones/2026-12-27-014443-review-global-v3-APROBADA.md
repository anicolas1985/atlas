# Ola 11, Operaciones de Seguridad: revisión global final (v3 rev. 2)

La corrección del hallazgo de la revisión global previa está resuelta. El README de Detection Engineering ahora declara el retiro de la fila `baseline_tuning`, la declaración es veraz y no hay regresiones. `git diff cc88ab0..HEAD` toca solo ese README, `Explorar/ATLAS.html` y la evidencia. Los tres `--check` terminan con código 0 y «Desactualizados: 0», las pruebas de los nueve patrones pasan y Mermaid no da errores.

Watch for: ninguno bloqueante. Persiste, como cuestión de la evidencia y no del código, el recuento de reasignaciones FEAT-003 que arrastraba la tanda 3 v2 (posible, no verificado de nuevo aquí).

**Verdict**: APPROVED

## High-level view

Alcance. El diff desde la revisión previa es una línea en el README de Detection Engineering más el visor regenerado. No se tocó código, `config.yaml`, `Baseline.md`, `contrato.json` ni otros dominios.

Veracidad de la declaración. La fila `baseline_tuning: required` existía en `Baseline.md` y `contrato.json` de `origin/main` (líneas 11, 26 y 74) y no tenía clave en el `config.yaml` de `origin/main` (0 coincidencias). Los parámetros `lab_threshold` (5), `lab_window_seconds` (300), `privileged_threshold` (3) y `spray_threshold` (5) existen en el `config.yaml` actual. La frase «marcador genérico sin clave» es correcta. Que esos cuatro parámetros «cubren el ajuste» es una afirmación de diseño, no verificable por código: son los umbrales y la ventana de la regla.

Verificaciones. Con `env -i` y el venv `_venv`, `build_diagramas.py --check`, `build_pruebas.py --check` y `build_oscal.py --check` dan código de salida 0 y «Desactualizados: 0». Las pruebas pasan en los nueve patrones: ASM 73, Detection 80, Vulnerabilidades 80, Offensive 92, SIEM 94, SOAR 99, SOC 96, Threat Hunting 73 y Threat Intelligence 74. La medición (`_med11/rev-global2.json`) es idéntica a `rev-global.json` y suma 471,5 en los 94 patrones. Los nueve patrones tienen 0 STRIDE sin caso, 0 parámetros sin fundamento, 0 citas sospechosas, 0 incoherencias y 0 casos manuales. Los 58 diagramas Mermaid de los README del dominio 11 se renderizan sin errores con mermaid y jsdom.

Visor. `f02.py refresh --apply` no modifica ningún archivo versionado, por lo que `Explorar/ATLAS.html` es consistente con el README. No se pudo buscar la frase nueva dentro del HTML porque el contenido no está en texto plano. El directorio no versionado `.atlas/feature-02/derived/` que generó el refresh se eliminó. El árbol queda limpio salvo esta revisión.

<details>
<summary>Issues (0)</summary>

Sin acciones pendientes. El recuento FEAT-003 es informativo y no se lista.

</details>

<details><summary>Details</summary>

La única diferencia respecto a la revisión previa es la frase añadida en la línea 564 del README de Detection Engineering, que explica el retiro de `baseline_tuning` y nombra los cuatro parámetros de ajuste. Los otros dos patrones con filas retiradas (Offensive y SOC) ya lo declaraban.

</details>

<details><summary>File map</summary>

- `11. Operaciones de Seguridad/Detection Engineering/Patrones/Detección de fallos repetidos con contexto/README.md`: declara el retiro de `baseline_tuning`.
- `Explorar/ATLAS.html`: visor regenerado.
- Diff completo: `git diff cc88ab0..HEAD`.

</details>
