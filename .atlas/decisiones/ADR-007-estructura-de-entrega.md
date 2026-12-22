# ADR-007 · Estructura de entrega por olas

**Estado** — Propuesto para revisión.

## Contexto

Quedan 93 patrones en 13 dominios. El puntaje medio por dominio es casi plano (de 16,8 a 25,8; [ranking.md](evidencia/ranking.md)), así que el orden por puntaje depende de diferencias pequeñas. El estándar marca como de mayor superficie a los dominios 04, 07, 09 y 10.

## Decisión

- 13 olas, una por dominio, un PR por ola, con pausa de aprobación del usuario entre olas. Nadie más que el orquestador publica.
- Orden: **07, 04, 10, 09, 05, 06, 02, 03, 01, 08, 11, 13, 12**. Es el de `ranking.md` con 09 adelantado por el criterio de riesgo.
- Dentro de cada ola, los patrones se atacan por puntaje descendente.
- Las relaciones entre dominios se verifican en `relaciones-transversales.json`. Las dependencias se registran en el informe de la ola y no se edita el otro dominio.
- El patrón MCP queda en la ola del dominio 10.

## Alternativas consideradas

- **Orden por puntaje medio.** Deja 09 y 10 detrás de dominios de menor riesgo.
- **Un PR por patrón.** 93 revisiones; costo de pausa excesivo.
- **Un PR único.** Imposible de revisar.

## Consecuencias

- [olas.md](evidencia/olas.md) y [ranking.md](evidencia/ranking.md) son una instantánea con el orden anterior (09 como ola 8). Este ADR prevalece; hay que regenerar `olas.md` al iniciar la ola 4.
- La ola 1 incluye los otros dos patrones de Seguridad de APIs (Consumo seguro de APIs externas y Autorización por función).
- El usuario puede reordenar entre olas sin invalidar las anteriores.

Ver también: [ADR-008](ADR-008-derivados-e-integridad.md), [índice](README.md).
