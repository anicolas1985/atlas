# ADR-008 · Derivados e integridad

**Estado** — Propuesto para revisión.

## Contexto

[CLAUDE.md](../../CLAUDE.md) y [CONTRIBUTING.md](../../CONTRIBUTING.md) establecen que HTML, ZIP, Parquet y `Explorar/Por-ID.md` son derivados. Las olas tocan muchos patrones y un derivado editado a mano o desactualizado rompe la integridad.

## Decisión

- No se editan a mano HTML, ZIP, Parquet, `Explorar/Por-ID.md` ni `Explorar/GraphRAG/*`. Se regeneran con `python3 .atlas/feature-02/f02.py refresh --apply`.
- Verificación de cada ola antes de abrir el PR: `f02.py audit` limpio, pruebas de `.atlas/feature-02/` y `.atlas/visual/`, `pruebas/test_politica.py` de los patrones tocados, diff estructural y `check_mcp.py`.
- Los ADR de esta carpeta no tienen `atlas-id.json`, por lo que `f02.py audit` no los descubre como entidades.
- No se usan worktrees dentro del árbol del repo: duplican IDs y rompen `audit`.

## Alternativas consideradas

- **Regenerar solo al final del programa.** Acumula divergencia y dificulta culpar a una ola.

## Consecuencias

- Cada PR de ola incluye los derivados regenerados, lo que agranda el diff.
- Si una ola cambia el conteo de patrones, capacidades o relaciones, se actualizan las cifras de CLAUDE.md solo con aprobación.

Ver también: [ADR-007](ADR-007-estructura-de-entrega.md), [índice](README.md).
