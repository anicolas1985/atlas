# Tanda 1 de la ola 8, dominio 03 Seguridad de Terceros: Due diligence de SaaS crítico y Gestión de incidente de proveedor (v2)

Segunda pasada sobre `ola-03-terceros` (HEAD `ce58afe`, base `origin/main`). El commit `9c05108` corrige los hallazgos 1, 3 y 4 de la v1 y las notas justifican el 2 y el 5. Verifiqué cada corrección contra el diff y volví a correr las pruebas y los chequeos. Las correcciones son ciertas, la justificación del 2 y del 5 es aceptable y no encontré regresiones.

Watch for: (1) las notas dejan registrar `nvlpubs.nist.gov`, EUR-Lex y EBA en `sources.json` como decisión del usuario; mientras no se registren, el puntaje de profundidad conserva esos 7 puntos declarados (possible, ya documentado); (2) F06 lleva STRIDE en ambos patrones por un criterio ahora explícito en las notas, pero el README de cada patrón no lo repite (possible, menor).

**Verdict**: APPROVED

## High-level view

SR-6 dice ahora «relevancia, completitud, exactitud» en `parametros.json` (V02) y en el README de Due diligence, igual que la guía C-SCRM. La cláusula de EBA/GL/2019/02, apartado 75(j), en Gestión de incidente dice «debería fijar como mínimo las obligaciones de información del proveedor» y conserva el modal «should set out at least». Las cláusulas de hosts no registrados usan una sola fórmula, «fuente no registrada: ese host no figura en sources.json».

Los hallazgos 2 y 5 de la v1 quedan como decisiones de criterio, no como defectos. Para el 2, las reglas de la ola piden declarar «fuente no registrada» en la cláusula, y la rama principal ya trae cláusulas con esa misma fórmula (11 `parametros.json`, por ejemplo nvlpubs.nist.gov y gdpr-info.eu). Para el 5, las notas fijan el criterio de forma explícita: un flujo interno lleva STRIDE solo si decide un parámetro que cambia la exigencia sobre terceros.

<details>
<summary>Issues (1)</summary>

1. **Criterio de STRIDE en F06 solo en las notas** (possible, menor) — la razón de aplicar STRIDE a un flujo interno está en `notas/*.md` y no en el README del patrón. No bloquea; conviene copiarla en el README si se retoca.

</details>

<details>
<summary>Details</summary>

### Verificación de las correcciones

El commit `9c05108` toca solo `README.md` y `parametros.json` de los dos patrones (4 archivos, 31 líneas). En Due diligence cambian «integridad» por «completitud» en la fila de vigencia de la evidencia y en la cláusula V02, y la fórmula del host en la cláusula de GV.SC-04 e ID.RA-10. En Gestión de incidente cambian el modal de EBA 75(j) y la fórmula en 13 cláusulas de CSF 2.0 y SP 800-161. Una búsqueda sobre ambos patrones confirma cero apariciones de «relevancia, integridad» y de «fija las obligaciones de información». La única frase restante con «ese host no figura en sources.json» (una por patrón) es prosa del README sobre las fuentes leídas, no una cláusula, y ya declara que las cláusulas lo dicen. El commit `ce58afe` regenera `Explorar/ATLAS.html` con el mismo tamaño en bytes (3.487.105), coherente con un cambio que no toca los textos que el visor indexa; el visor no incluye el texto de las cláusulas, así que no se puede verificar la corrección dentro del HTML y se verificó en las fuentes.

### Aceptación de los hallazgos 2 y 5

Sobre el 2, la regla «hipótesis con cláusula solo de fuentes registradas» convive en `reglas.md` con la instrucción de declarar «fuente no registrada» para hosts fuera de `sources.json`. El precedente de la rama principal (olas anteriores) acepta cláusulas con esa fórmula, y ADR-004 trata una cita no registrada como no respaldada, lo que la fórmula ya hace explícito al lector. Bajar todo a hipótesis sin cita quitaría información verificada sin ganar rigor. Se acepta; registrar las fuentes sigue siendo decisión del usuario y está en las notas.

Sobre el 5, el criterio explícito («STRIDE interno solo si el flujo decide un parámetro que cambia la exigencia sobre terceros») es coherente: F06 decide nivel y deduplicación/severidad, y F07 de Due diligence no decide nada, así que queda `sin_stride`. Quitar las filas dejaría V01, V02 y V14 sin amenaza asociada. Se acepta.

### Regresiones

Bajo `env -i` con `/projects/sandbox/_venv-ola5/bin/python` pasan 78 pruebas (Due diligence) y 74 (Gestión de incidente). `f02.py audit` termina en 0 sin enlaces sin resolver, y `build_oscal.py --check`, `build_diagramas.py --check` y `build_pruebas.py --check` terminan en 0 con 0 desactualizados. El árbol queda limpio y no existe `.atlas/feature-02/derived/`. Los em dashes del diff pertenecen a las líneas de etapas generadas por `build_diagramas.py`, cuyo `--check` pasa; no son del autor. El OSCAL no cambia en `9c05108`, y no debía cambiar porque no se tocó ninguna etiqueta de diagrama.

</details>

<details>
<summary>Mapa de archivos</summary>

Diff completo: `git diff origin/main` en `/projects/sandbox/atlas-wt/ola-03-terceros`. Correcciones de esta pasada: `git show 9c05108` (README y parametros.json de ambos patrones) y `git show ce58afe` (`Explorar/ATLAS.html`).

</details>

**Verdict**: APPROVED
