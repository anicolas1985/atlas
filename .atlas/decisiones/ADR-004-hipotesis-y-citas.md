# ADR-004 · Hipótesis y citas sin contrastar

**Estado** — Propuesto para revisión.

## Contexto

Según [ranking.md](evidencia/ranking.md): 477 parámetros, 84 declarados hipótesis (legítimo, pero candidatos a buscar cláusula), 373 con cita que no dice «contrastada» (78 %) y 17 citas sospechosas por heurística. No hay parámetros sin fundamento ni declaración.

## Decisión

1. **Hipótesis (84).** Se busca una cláusula solo en fuentes ya registradas en [`sources.json`](../feature-02/sources.json). Si no hay respaldo, el parámetro queda como hipótesis declarada. No se inventa cita.
2. **Citas sin contrastar (373).** Se contrastan contra el texto real (por ejemplo con `web_fetch`), con revisión independiente, y recién entonces la cláusula dice «contrastada».
3. **Citas sospechosas (17).** Si no se sostienen y no hay una cita mejor, el parámetro baja a hipótesis.
4. Una cita solo respalda el valor del parámetro si el texto citado lo dice; si apenas trata el tema, el valor sigue siendo hipótesis de laboratorio.

## Alternativas consideradas

- **Aceptar las citas por la heurística.** La heurística solo señala dónde mirar; no verifica nada.
- **Convertir todo lo no contrastado en hipótesis.** Pierde fundamento real que quizá se sostiene.

## Consecuencias

- Habrá más hipótesis declaradas al final de lo que hay hoy. Es un resultado honesto, no una regresión.
- El contraste es el trabajo más caro de cada ola. Si una fuente no se puede leer, el parámetro queda sin «contrastada».
- Las decisiones sobre la fuente a usar siguen [ADR-006](ADR-006-politica-de-fuentes.md).

Ver también: [ADR-002](ADR-002-rubrica-de-rigor.md), [índice](README.md).
