# ADR-011 · Cómo se mantiene la referencia API REST

**Estado** — Aprobado (2026-12-31) por el dueño. Lo pidió junto con el [PR #44](https://github.com/anicolas1985/atlas/pull/44). No cierra las filas abiertas de [ADR-009](ADR-009-decisiones-abiertas.md).

## Contexto

[ADR-002](ADR-002-rubrica-de-rigor.md) adopta el nivel A de API REST como estándar y fija los umbrales por debajo de ese patrón. Dos cosas quedaron desalineadas:

- El censo escrito el 2026-12-21 decía «1 nivel A y 93 B». `medir_profundidad.py`, corrido el 2026-12-31, da 47 y 47. Cumplir el umbral no es paridad con la referencia.
- En la referencia, varias filas STRIDE citaban un caso que no observaba esa mitigación (la inyección y el rol de la base iban a V03; la telemetría, a V07). El OpenAPI no nombraba estados que los casos ya afirmaban. V24 no estaba en la colección de Postman.

## Decisión

1. API REST sigue siendo la referencia. El umbral numérico de ADR-002 no se sube a sus conteos (31 parámetros, 24 casos).
2. El censo vigente es la salida de `medir_profundidad.py`. La tabla commiteada es [profundidad-medida.md](../visual/profundidad-medida.md). Pasar a nivel A no iguala a la referencia.
3. Dos reglas extra, exigidas hoy solo a la referencia y comprobadas en `pruebas/test_politica_config.py` de API REST. No se aplican a los otros 93: exigirlas en bloque empujaría a rellenar.
   - Cada fila STRIDE cita un caso cuyos parámetros incluyen los de esa fila. Si el caso no observa la mitigación, la fila se parte.
   - Si la interfaz es HTTP, el contrato formal nombra los estados que afirman los casos parciales o automatizados.
4. Un caso sale de `manual` solo si el estímulo es una petición reproducible. V16 sigue manual: este contrato no tiene cuerpo ni listado, y no se inventa un 413 sobre el GET. Siguen manuales V07, V09, V10, V11, V14, V15 y V20 a V23.
5. La colección de Postman se genera desde `casos.json` (`build_pruebas.py`). Incluye las peticiones al API y las cuatro de V24 contra el Authorization Server. El entorno de ejemplo queda vacío; los codes son de un solo uso y no se versionan.
6. No se absorben API5, API6, API7 ni API10. No se inventa una cita para las tres hipótesis que [ADR-009](ADR-009-decisiones-abiertas.md) deja abiertas: vigencia 300 s, caché JWKS 300 s y tolerancia de reloj 30 s.
7. Nada de esto es validación operativa. [ADR-005](ADR-005-alcance-de-pruebas.md) sigue vigente: las pruebas de comportamiento están escritas y no se ejecutaron contra un entorno.

## Alternativas consideradas

- **Subir el umbral a los números de API REST.** Obliga a inventar parámetros y casos en patrones más simples. ADR-002 ya la descartó.
- **Dejar el caso vecino como prueba de la fila STRIDE.** El 404 de otro tenant no demuestra la consulta parametrizada ni el rol de la base.
- **Marcar V16 automatizado con un estímulo que el contrato no tiene.** Parecería más riguroso y afirmaría un control que esta API no expone.
- **Escribir la colección de Postman a mano.** Se desalinea de `casos.json` y de `Validacion.md`.

## Consecuencias

- Referencia al 2026-12-31: 5 zonas, 9 nodos, 11 flujos, 31 parámetros, 24 casos, 54 % parcial o automatizado. Puntaje de rigor 8,5 (3 hipótesis y 11 casos manuales), antes 10.
- OpenAPI 0.4.0. La colección tiene 13 carpetas y 24 peticiones.
- Los otros patrones no heredan las dos reglas del punto 3 hasta una decisión posterior.
- ADR-002 y ADR-009 siguen vigentes. Este ADR no los reemplaza.

Ver también: [ADR-002](ADR-002-rubrica-de-rigor.md), [ADR-005](ADR-005-alcance-de-pruebas.md), [ADR-009](ADR-009-decisiones-abiertas.md), [Estándar de profundidad](../visual/Estandar-de-profundidad.md), [índice](README.md).
