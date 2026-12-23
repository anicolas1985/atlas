# Terceros (ola 8): Due diligence, incidente de proveedor, mapa de dependencia y requisitos de contratación (v2)

La rama `ola-03-terceros` (HEAD `e747985`, base `origin/main`) corrige el único defecto de la v1: la fórmula de «fuente no registrada» quedó exacta y uniforme en los cuatro patrones (`afd83bf`, regenerado el visor en `e747985`). Contra `.atlas/feature-02/sources.json` las tres declaraciones son verdaderas: EUR-Lex solo registra `/eli/reg/2024/1689/oj` (AI Act) y ningún enlace citado en los patrones es ese, `www.eba.europa.eu` y `nvlpubs.nist.gov` no tienen ninguna URL registrada. No hay regresión: audit, OSCAL, diagramas y pruebas `--check` en 0, `refresh --apply` no cambia nada y `Explorar/ATLAS.html` es idéntico al generado.

Watch for: sin hallazgos bloqueantes nuevos. La evidencia en `.atlas/decisiones/evidencia/ola-03/revisiones/` sigue ausente y se hace después de la aprobación, como indicó la orquestación (no bloqueante).

**Verdict**: APPROVED

## High-level view

La fórmula quedó en tres variantes, cada una exacta para su fuente: «ese enlace de eur-lex.europa.eu no figura en sources.json» (DORA y NIS2), «eba.europa.eu no figura en sources.json» y «nvlpubs.nist.gov no figura en sources.json». La variante «ese host» ya no aparece en ningún README ni `parametros.json`. Los `csrc.nist.gov` y `www.nist.gov` sí están registrados como host y no se declaran como no registrados.

El resto del diff no se movió respecto de la v1: puntaje 874,5 a 846,5 reproducido idéntico a `_med/final.json`, sin IDs de flujos, casos, vistas ni zonas quitados, `atlas-id.json` y `relaciones-transversales.json` sin cambios.

<details>
<summary>Issues (1)</summary>

1. **Forma abreviada en la lista de fuentes del README (possible, no bloqueante)** — Las cláusulas de la sección de fuentes de cada README cierran con «(fuente no registrada)» sin nombrar host ni enlace (12 apariciones: DORA, NIS2 y EBA). Es verdadera y la fórmula exacta figura en la tabla de parámetros y en la nota; unificarla solo si se quiere uniformidad textual.

</details>

<details>
<summary>Details</summary>

## Exactitud de las declaraciones contra sources.json

`sources.json` trae 88 URL. De EUR-Lex solo `https://eur-lex.europa.eu/eli/reg/2024/1689/oj` y su forma sin `/oj`; los patrones citan `/eli/reg/2022/2554/oj` (DORA) y `/eli/dir/2022/2555/oj` (NIS2), por lo que «ese enlace» es exacto y «ese host» habría sido falso. De NIST solo constan `csrc.nist.gov`, `www.nist.gov` y `airc.nist.gov` como host; ningún `nvlpubs.nist.gov`. Ninguna URL de `eba.europa.eu`. Conteos de la fórmula en `parametros.json`: EUR-Lex 37+22+3 en total entre patrones, EBA 20+8+6, nvlpubs 76+14; no quedan variantes sobrantes («ese host», «el host») en README ni `parametros.json`. Las frases «leído en hosts que no figuran en `sources.json`» y «host no registrado» de las notas de fuentes también son exactas.

## Regresión

Ejecutado sobre una copia exportada de HEAD con `/projects/sandbox/_venv-ola5/bin/python`: `f02.py audit` con 0 errores estructurales y 0 enlaces sin resolver; `build_oscal.py --check`, `build_diagramas.py --check` y `build_pruebas.py --check` con 0 desactualizados; `refresh --apply` sin diferencias frente a HEAD, incluido `Explorar/ATLAS.html` (cmp idéntico). `test_politica.py`: 37, 37, 45 y 35 pasan; simuladores bajo `env -i`: 41, 40, 48 y 39; tests de `.atlas/feature-02`, `.atlas/visual` y `.atlas/oscal`: 63 pasan. `medir_profundidad.py --brechas` es igual a `_med/final.json`. `diffest.py comparar` contra `snapshot-antes.json` no registra ningún elemento quitado, solo nuevos y modificados. Los 8 IDs de `nombre` ausentes entre `origin/main` y HEAD en `arquitectura.json` y `diagrama.json` son etiquetas visuales reformuladas, no identificadores. `relaciones-transversales.json` no figura en el diff.

</details>

<details>
<summary>File map</summary>

Diff completo: `git diff origin/main` en `/projects/sandbox/atlas-wt/ola-03-terceros`.

- Cuatro patrones de `03. Seguridad de Terceros`: README, Validacion, Baseline, arquitectura, casos, config, contrato, diagrama, parametros, politica y simulador en `pruebas/`; la v2 revisa las correcciones `afd83bf`.
- `.atlas/oscal/atlas-component-definition.json`: export OSCAL regenerado.
- `Explorar/ATLAS.html`: visor regenerado en `e747985`.

</details>

**Verdict**: APPROVED
