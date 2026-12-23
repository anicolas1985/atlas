# Terceros (ola 8): Due diligence, incidente de proveedor, mapa de dependencia y requisitos de contratación (v1)

La rama `ola-03-terceros` (HEAD `5b1b978`, base `origin/main`) eleva cuatro patrones del dominio 03 a 15, 16, 15 y 20 parámetros y casos, con STRIDE con mitigación, parámetro y caso en todos los flujos salvo un `sin_stride` justificado en tres patrones, un simulador en 127.0.0.1 por patrón y `politica.json`. Las verificaciones mecánicas salen limpias y las cifras del puntaje (874,5 a 846,5; Requisitos 19,0 a 21,0) se reproducen exactamente. Las citas que contrasté contra los textos de `_ola8src` (DORA, NIS2, EBA, CSF 2.0) se sostienen. El único defecto confirmado está en el commit `d6a3fc8`: la fórmula de «fuente no registrada» quedó unificada solo dentro de la tanda 2 y es inexacta para `eur-lex.europa.eu`.

Watch for: (1) Mapa de dependencia y Requisitos declaran «ese host no figura en sources.json» en 20 cláusulas de `eur-lex.europa.eu`, pero `sources.json` sí registra una URL de ese host (AI Act), y Due diligence e Incidente de proveedor usan la fórmula exacta «ese enlace de eur-lex.europa.eu no figura»; confirmed. (2) Falta `.atlas/decisiones/evidencia/ola-03/revisiones/` con README que indique la reseña aprobada, que `reglas.md` exige; confirmed.

**Verdict**: NEEDS_CHANGES

## High-level view

El puntaje baja 28 puntos en total y lo que queda es solo la regla de fuentes: enlaces a `eur-lex.europa.eu` y `www.eba.europa.eu`. Requisitos sube de 19,0 a 21,0 porque cita más DORA, NIS2 y EBA que los otros tres. No oculta un defecto de contenido, pero la medición cuenta solo el host del enlace y subestima las citas leídas en `nvlpubs.nist.gov`, que también se declaran no registradas.

El commit `d6a3fc8` corrige bien la cita de EBA 82 y 107, pero la unificación de la fórmula de fuente no registrada no es completa ni exacta para EUR-Lex. Las verificaciones mecánicas, la ausencia de pérdidas contra `origin/main` y la identidad de `Explorar/ATLAS.html` con lo que regenera `refresh --apply` no dejan hallazgos.

<details>
<summary>Issues (2)</summary>

1. **Fórmula de EUR-Lex inexacta e inconsistente (confirmed)** — En Mapa (8 parámetros) y Requisitos (12), más sus espejos en README, las cláusulas de `eur-lex.europa.eu` dicen «ese host no figura en sources.json»; usá «ese enlace de eur-lex.europa.eu no figura en sources.json», como en Due diligence e Incidente. Unificá también la variante «eba.europa.eu no figura» de esos dos patrones con la de la tanda 2.
2. **Falta evidencia de revisión (confirmed)** — Agregá `.atlas/decisiones/evidencia/ola-03/revisiones/` con las reseñas y un README que indique cuál es la aprobada, como en las olas 2 a 10.

</details>

<details>
<summary>Details</summary>

## Fórmula de fuente no registrada tras d6a3fc8

`sources.json` registra una sola URL de EUR-Lex (`/eli/reg/2024/1689/oj`, el AI Act) y ninguna de `nvlpubs.nist.gov` ni `www.eba.europa.eu`. Por eso para DORA y NIS2 lo que no figura es el enlace, no el host. Due diligence e Incidente lo dicen así (5 y 6 cláusulas, «ese enlace de eur-lex.europa.eu no figura en sources.json; aplica a entidades financieras o esenciales»). Mapa y Requisitos, tras `d6a3fc8`, escriben «ese host no figura en sources.json» en las 8 y 12 cláusulas de DORA, NIS2 y `eur-lex` (README y `parametros.json` coinciden entre sí: 24 y 40 apariciones). Para `www.eba.europa.eu` «ese host» sí es exacto, pero Due diligence e Incidente usan una tercera variante («eba.europa.eu no figura»). La medición no depende del texto, así que el puntaje no cambia; es una corrección de redacción en README y `parametros.json`, seguida de `refresh --apply` y la regeneración del visor.

## Puntaje: 874,5 a 846,5 y Requisitos 19,0 a 21,0

Reproduje `medir_profundidad.py --brechas` sobre HEAD y el resultado es idéntico a `_med/final.json`. Las sumas cuadran: 94 patrones, 874,5 antes y 846,5 después. Los 19,0 iniciales de cada patrón son 4 casos manuales (2,0) más 3 STRIDE sin caso (9,0) más 4 parámetros sin contrastar (8,0). Después de la elevación quedan solo `fuentes_no_registradas`: 7 (Due diligence e Incidente), 13 (Mapa) y 21 (Requisitos). Esos números son los enlaces a `eur-lex.europa.eu` y `www.eba.europa.eu`.

La medición mira el host del enlace. Las cláusulas con enlace a `csrc.nist.gov` o `www.nist.gov` cuyo texto se leyó en `nvlpubs.nist.gov` (SP 800-161 en PDF, CSWP 29) se declaran «fuente no registrada» en la cláusula pero no suman al puntaje: 2 en Due diligence, 11 en Mapa, 19 en Requisitos y 13 en Incidente. El puntaje real de fuentes es por tanto un piso. Las notas ya proponen registrar los tres hosts como decisión del usuario; no hay corrección que hacer en el código.

## Alcance de la verificación

Citas: contrasté contra `_ola8src` EBA 55(g), 66(a), 75(f), 75(j), 75(m), 78(e), 79, 82, 98, 99, 100, 102, 103 y 107; DORA 28(3), 28(8), 29(1) y 29(2); NIS2 21(2)(d); y CSF 2.0 GV.SC-02, GV.SC-07 e ID.AM-04. Los controles de SP 800-53 y las mejoras de SP 800-161 no los reabrí, porque el catálogo OSCAL no está en `_ola8src`.

Pruebas y herramientas: `test_politica.py` 37, 37, 45 y 35; simuladores bajo `env -i` 41, 40, 48 y 39 (las sumas 78, 77, 93 y 74 coinciden con las notas); audit, OSCAL, diagramas y pruebas `--check` en 0; `suite-final.log` con 162 `rc=0`. OSCAL trae 13, 16, 17 y 14 controles por patrón. Reproduje las mutaciones de `config.yaml` de Mapa (28, vivas `status`, `authority`, `environment`) e Incidente (27, las mismas tres). Los logs `_ola8src/mut_map.log` y `mut_inc.log` están vacíos, así que las notas no archivaron esa evidencia.

Simuladores solo en `127.0.0.1` con `ProxyHandler({})`; los alias «AWS» y «Amazon Web Services» del simulador de Mapa son datos sintéticos sin tráfico. Los tres `sin_stride` (Due diligence F07, Mapa F06, Requisitos F05) tienen razón y riesgo residual en README; Incidente no tiene ninguno y lo dice.

</details>

<details>
<summary>File map</summary>

Diff completo: `git diff origin/main` en `/projects/sandbox/atlas-wt/ola-03-terceros`.

- Cuatro patrones de `03. Seguridad de Terceros` (commits `3084127`, `0101fbd`, `3659e91`, `21944ef` y correcciones `9c05108`, `d6a3fc8`): README, Validacion, Baseline, arquitectura, casos, config, contrato, diagrama, parametros, politica y un simulador en `pruebas/`.
- `.atlas/oscal/atlas-component-definition.json` (`cfa5add`, `cb0ccb2`): export OSCAL regenerado.
- `Explorar/ATLAS.html` (`af67093`, `ce58afe`, `55acc66`, `5b1b978`): visor regenerado.

</details>

**Verdict**: NEEDS_CHANGES
