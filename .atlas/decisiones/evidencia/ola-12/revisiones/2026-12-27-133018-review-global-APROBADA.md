# Ola 13 completa, dominio 12 (Respuesta a Incidentes): cinco patrones elevados al rigor ADR-002 a ADR-010 (v1)

La rama `ola-12-incidentes` (HEAD 7939200, base `origin/main` aa03149) eleva Cadena de custodia, Aislamiento reversible, Adquisición y análisis de copia verificada, Comité de crisis y Declaración y coordinación de incidente. Cada patrón pasa de 6 flujos, 7 filas STRIDE y 4 o 5 parámetros a entre 8 y 11 flujos, 14 a 18 filas STRIDE y 10 a 13 parámetros y casos. Verifiqué los cambios posteriores a las revisiones por tanda y las afirmaciones de `informe.md` y `cierre-tecnico.md`. Coinciden con el repo: puntajes (84,0 a 25,0 en el dominio; 387,5 a 328,5 en el repo, recalculado con `medir_profundidad.py`), conteos de flujos, filas STRIDE, parámetros y casos, 89 patrones sin cambios en la medición, OSCAL, diagramas y pruebas en 0 desactualizados, árbol limpio, y 52, 56, 61, 62 y 68 pruebas verdes con `env -i`. Los tres puntos de la v3 de la tanda 1 están resueltos en 6d03024. Los 16 nombres de nodo con emoji coinciden con `origin/main`, y el `riesgo_laxo` de la notificación ya no habla de «datos de más».

Watch for: (1) **confirmed**, menor: el informe registra una dependencia con el dominio 02 para Comité de crisis (ejercicios y capacitación) que el README del patrón no lista; (2) **confirmed**, de cierre: `informe.md` y `cierre-tecnico.md` conservan los marcadores `SHA_FINAL_A_COMPLETAR` y `REVISIONES_A_COMPLETAR`; hay que completarlos con los SHA y la lista de revisiones (incluida esta) antes de entregar; (3) **possible**: el valor de `revision` embebido en `Explorar/ATLAS.html` (6811543) difiere de HEAD, ya declarado en el informe.

**Verdict**: APPROVED

## High-level view

La corrección v3 de la tanda 1 quedó aplicada donde la v3 lo pidió. La marca «cita parcial» de AU-9 está en «Acceso no autorizado alertado», AU-9 salió de «Datos excluidos del registro» (parámetro, fila de la tabla de explicación y bloque de citas) y la nota del patrón describe el estado real del archivo.

Los cambios de la tanda 2 se sostienen. La fila STRIDE sin respaldo de Declaración no deja referencias en ningún artefacto, y el `riesgo_laxo` reformulado habla solo de rol y aprobación, que es lo que V11 prueba. La restauración de emoji devolvió el nombre original de los 16 nodos afectados y no cambió ids ni conteos.

Entre patrones, el reparto de dependencias, la relación cruzada (Cadena, Aislamiento y Adquisición se referencian entre sí; Comité y Declaración también) y el tratamiento de SHA-256 como ejemplo, con la discrepancia sobre MD5 y SHA-1 de SP 800-86 declarada, son coherentes. Las brechas abiertas del informe (regex de `build_oscal.py`, pin de `mcp`, fuentes no registradas) coinciden con lo que muestran el medidor y el generador, y son las ya aceptadas.

<details>
<summary>Issues (3)</summary>

1. **Dependencia con el dominio 02 solo en el informe (confirmed)** — `informe.md` y la nota de Comité registran el dominio 02 (ejercicios y capacitación); el README de Comité solo menciona CP-4 e IR-3 en «No modelado» y lista los dominios 13, 04, 06 y 01. Agregá la dependencia al README (y regenerá) o quitá la mención del informe.
2. **Marcadores sin completar en informe y cierre (confirmed)** — Reemplazá `SHA_FINAL_A_COMPLETAR` y `REVISIONES_A_COMPLETAR` en `informe.md` y `cierre-tecnico.md` por el SHA final y la lista de revisiones. Si se agrega un commit, el `revision` embebido del visor seguirá siendo el último de contenido; mantené esa aclaración.
3. **`revision` embebido del visor (possible)** — `Explorar/ATLAS.html` trae 6811543 y no HEAD. Ya está declarado; solo hay que tenerlo presente si alguien compara el visor con un regenerado.

</details>

<details>
<summary>Details</summary>

### Corrección v3 de AU-9 en Cadena de custodia

Las tres observaciones de la v3 están atendidas. En `parametros.json`, la cláusula de AU-9 de «Acceso no autorizado alertado» (línea 427) lleva ahora «cita parcial: AU-9 protege la información de auditoría, así que sostiene la alerta sobre el registro de custodia y no sobre la evidencia, que cubre RFC 3227 §4.2», y el parámetro conserva `revisada`. «Datos excluidos del registro» quedó con AU-3 y RS.AN-06. En el README, la fila de la tabla de citas de ambos parámetros y la fila de la tabla de explicación coinciden con el JSON, y AU-9 ya no aparece en `Validacion.md`, `casos.json`, `Baseline.md` ni `config.yaml` asociado a ese parámetro. La nota del patrón (línea 66) describe el estado verificado. AU-9 sigue en el diagrama y en los parámetros del registro de custodia y de la administración separada, donde sí aplica.

### Tanda 2 y nombres de nodo

El `riesgo_laxo` de «Notificación por el rol designado con aprobación» ya no contiene «datos de más» en ningún archivo del dominio. F08 de Declaración conserva dos filas (E y R) con V11 y V08. Para los nombres de nodo comparé zonas y nodos de `arquitectura.json` contra `origin/main` por id en los cinco patrones: ningún nombre original cambió, y no hay variantes sin selector U+FE0F en el diff de los JSON.

### Coherencia entre patrones y con el informe

Los conteos de la tabla del informe (Cadena 9, 13, 18; Aislamiento 11, 12, 16; Adquisición 9, 12, 16; Comité 8, 10, 14; Declaración 9, 11, 17) coinciden con la medición actual, igual que los cinco puntajes (11,0; 1,0; 8,0; 0,0; 5,0) y los hosts no registrados. Los flujos con `sin_stride` declarado son los que el informe dice: Cadena 1, Aislamiento 2. Adquisición F06 y Aislamiento F05 y F06 siguen con STRIDE, como informa la brecha 10. Las dependencias de los README coinciden con el informe salvo el dominio 02 de Comité. La relación con Backup y Restauración (dominio 13) de Cadena sí está en el README.

La única afirmación de cierre que no pude contrastar es el resultado de `check_mcp.py` con `mcp 1.30.0` y la suite completa de feature-02; no los volví a correr. El pin `mcp==2.3.0` figura en `.atlas/feature-02/retrieval/requirements-mcp.txt`, como defecto aceptado de main.

</details>

<details>
<summary>File map</summary>

Los cinco patrones (`12. Respuesta a Incidentes/<capacidad>/Patrones/<patrón>/`): README, Validacion, Baseline, arquitectura, casos, config, contrato, diagrama, parametros, politica y una prueba nueva en `pruebas/` cada uno. Además `.atlas/oscal/atlas-component-definition.json`, `Explorar/ATLAS.html` y las revisiones de `.atlas/decisiones/evidencia/ola-12/revisiones/`.

Referencia: `git diff origin/main`.

</details>
