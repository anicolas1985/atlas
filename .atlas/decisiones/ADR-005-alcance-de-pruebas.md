# ADR-005 · Alcance de las pruebas

**Estado** — Propuesto para revisión.

## Contexto

Hoy hay 458 casos: 20 parciales o automatizados y 438 manuales ([ranking.md](evidencia/ranking.md)). Ninguna prueba se ejecutó contra un laboratorio. [CONTRIBUTING.md](../../CONTRIBUTING.md) distingue tres niveles de afirmación (recomendación, requisito vinculante, validación operativa) y exige que lo no ejecutado quede «propuesto / no ejecutada».

## Decisión

- Las pruebas solo se **escriben**. Pueden correrse sin conexión o contra servidores simulados, y en ese caso se declara así.
- No se ejecuta nada contra un entorno real.
- Todo sigue «propuesto, sintético, no ejecutado». Ningún caso se marca ejecutado sin `evidence_ref` (lo valida `validate_contract` en `f02.py`).
- Un caso manual pasa a prueba escrita solo si se verifica con una observación concreta (como una respuesta HTTP, el criterio usado en API REST).
- Se ejecuta `pruebas/test_politica.py` de los patrones tocados y se registra la cifra real.

## Alternativas consideradas

- **Ejecutar contra un laboratorio autorizado.** Hoy no existe. Se reevalúa si el usuario provee uno.
- **Solo escribir, sin correr nada.** Pierde la verificación sin conexión de las políticas, que es barata.

## Consecuencias

- El porcentaje de casos manuales bajará poco en patrones cuyos casos no son verificables de forma honesta. Es esperable.
- Ninguna ola afirma validación operativa.

Ver también: [ADR-002](ADR-002-rubrica-de-rigor.md), [índice](README.md).
