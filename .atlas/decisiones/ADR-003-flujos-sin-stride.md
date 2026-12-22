# ADR-003 · Flujos sin fila STRIDE

**Estado** — Propuesto para revisión.

## Contexto

De 640 flujos medidos, 247 no tienen ninguna fila STRIDE. Las filas STRIDE existentes (660) tienen caso válido: la brecha es de cobertura, no de consistencia ([ranking.md](evidencia/ranking.md)). El estándar pide amenazas por flujo, pero también prohíbe el relleno.

## Decisión

No se amplía el análisis a todos los flujos. Se agregan filas STRIDE solo en flujos que:

- cruzan un límite de confianza,
- tocan identidad, secretos o datos sensibles, o
- son administrativos.

Cada fila nueva lleva mitigación, parámetro y caso `V##`. No se inventan amenazas para completar una tabla.

Los demás flujos se declaran de forma explícita «sin análisis STRIDE», con la razón, y quedan en el informe de la ola como riesgo residual visible.

## Alternativas consideradas

- **STRIDE en los 247 flujos.** Cierra la métrica, pero produce filas genéricas sin parámetro ni caso reales.
- **Declarar todo fuera de alcance.** Deja sin análisis flujos de identidad y datos sensibles.

## Consecuencias

- La métrica «flujos sin STRIDE» no llegará a cero. Una declaración explícita con razón deja de contar como brecha oculta, pero hay que decidir cómo la lee `medir_profundidad.py` (cambio de la herramienta fuera de este ADR; se propone en la primera ola).
- El revisor de cada ola valida la razón de cada exclusión.
- El riesgo residual por flujos no analizados queda registrado y visible, no se asume cubierto.

Ver también: [ADR-002](ADR-002-rubrica-de-rigor.md), [índice](README.md).
