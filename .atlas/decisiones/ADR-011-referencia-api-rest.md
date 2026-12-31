# ADR-011 · Cómo se mantiene la referencia API REST

**Estado** — Propuesto (2026-12-31). La pide el dueño junto con el [PR #44](https://github.com/anicolas1985/atlas/pull/44). No cierra las filas abiertas de [ADR-009](ADR-009-decisiones-abiertas.md).

## Contexto

[ADR-002](ADR-002-rubrica-de-rigor.md) adopta el nivel A de API REST como estándar y fija los umbrales por debajo de ese patrón. Dos cosas quedaron desalineadas:

- El censo escrito el 2026-12-21 decía «1 nivel A y 93 B». `medir_profundidad.py`, corrido el 2026-12-31, da 47 y 47. Cumplir el umbral no es paridad con la referencia.
- En la referencia, varias filas STRIDE citaban un caso que no observaba esa mitigación (la inyección y el rol de la base iban a V03; la telemetría, a V07). El OpenAPI no nombraba estados que los casos ya afirmaban. V24 no estaba en la colección de Postman.

## Decisión

1. API REST es a lo que aspira cada patrón dentro de su dominio: el mismo detalle, no la misma información. El umbral numérico de ADR-002 no se sube a sus conteos (31 parámetros, 24 casos). Igualar esos conteos no es el objetivo. Las olas siguen siendo una por dominio, en el orden de [ADR-007](ADR-007-estructura-de-entrega.md).
2. El censo vigente es la salida de `medir_profundidad.py`. La tabla commiteada es [profundidad-medida.md](../visual/profundidad-medida.md). Pasar el umbral no iguala el detalle de la referencia.
3. Cada patrón llega al mismo nivel semántico y al mismo detalle, con su propia información. Esa información sale de la ficha OSA que el patrón ya cita (`osa/patterns/sp-0NN.md`), copia local de [Open Security Architecture](https://www.opensecurityarchitecture.org/). No sale de API REST ni de `opensecurityarchitecture.com`. El detalle son las capas: recorrido con problema e idea, zonas de confianza, fila STRIDE cuyo caso observa esa mitigación, parámetro con fundamento o hipótesis declarada y riesgo en los dos sentidos, caso con preparación, estímulo, criterio, evidencia y modo honesto, contrato formal solo si ese patrón tiene una interfaz de ese tipo, y pruebas generadas desde `casos.json` cuando la petición es reproducible.
   De la ficha se toman el alcance, las amenazas (`T-…`) y los controles críticos que caen dentro del patrón. Cada amenaza dentro de alcance tiene fila, control o parámetro, y caso que la observa. Las que quedan fuera se nombran como riesgo residual, como API REST hace con T-API-006, 007, 008 y 013 de SP-030. Una ficha OSA puede alimentar varios patrones; cada uno se queda con su recorte. No se copia el texto de OSA (CC BY-SA 4.0, [ADR-006](ADR-006-politica-de-fuentes.md)): se cita el id de amenaza, el control NIST y la ficha local. Si un patrón no necesita 12 casos, declara la excepción en lugar de inventar filas.
   En cada ola se comprueba, sobre esa ficha:
   - Cada fila STRIDE cita un caso cuyos parámetros incluyen los de esa fila. Si el caso no observa la mitigación, la fila se parte.
   - Si la interfaz es HTTP, el contrato formal nombra los estados que afirman los casos parciales o automatizados. Si no hay esa interfaz, no se escribe un OpenAPI para parecerse a la referencia.
4. Un caso sale de `manual` solo si el estímulo es una petición reproducible. En la referencia, V16 sigue manual: ese contrato no tiene cuerpo ni listado, y no se inventa un 413 sobre el GET. Siguen manuales V07, V09, V10, V11, V14, V15 y V20 a V23. La misma regla vale para los demás: lo que depende del SIEM, de la red, de la base o de leer código no se marca automatizado.
5. La colección de Postman se genera desde `casos.json` (`build_pruebas.py`). Incluye las peticiones al API y las cuatro de V24 contra el Authorization Server. El entorno de ejemplo queda vacío; los codes son de un solo uso y no se versionan.
6. No se absorben API5, API6, API7 ni API10. No se inventa una cita para las tres hipótesis que [ADR-009](ADR-009-decisiones-abiertas.md) deja abiertas: vigencia 300 s, caché JWKS 300 s y tolerancia de reloj 30 s.
7. Nada de esto es validación operativa. [ADR-005](ADR-005-alcance-de-pruebas.md) sigue vigente: las pruebas de comportamiento están escritas y no se ejecutaron contra un entorno.

## Alternativas consideradas

- **Copiar la información de API REST en los demás patrones.** Iguala el texto y no el detalle. Un patrón de respaldo no tiene BOLA ni JWT.
- **Copiar en extenso las fichas OSA.** La licencia es CC BY-SA 4.0. ADR-006 ya exige citar, no reproducir el texto.
- **Subir el umbral a los números de API REST.** Obliga a inventar parámetros y casos en patrones más simples. ADR-002 ya la descartó.
- **Dejar el caso vecino como prueba de la fila STRIDE.** El 404 de otro tenant no demuestra la consulta parametrizada ni el rol de la base.
- **Marcar V16 automatizado con un estímulo que el contrato no tiene.** Parecería más riguroso y afirmaría un control que esta API no expone.
- **Escribir la colección de Postman a mano.** Se desalinea de `casos.json` y de `Validacion.md`.

## Consecuencias

- Referencia al 2026-12-31: 5 zonas, 9 nodos, 11 flujos, 31 parámetros, 24 casos, 54 % parcial o automatizado. Puntaje de rigor 8,5 (3 hipótesis y 11 casos manuales), antes 10.
- OpenAPI 0.4.0. La colección tiene 13 carpetas y 24 peticiones.
- Los otros 93 llegan a ese detalle en las olas de ADR-007. La información de cada uno sale de su ficha OSA, no de los hechos de API REST, y no se los empuja a 31 parámetros.
- ADR-002 y ADR-009 siguen vigentes. Este ADR no los reemplaza.

Ver también: [ADR-002](ADR-002-rubrica-de-rigor.md), [ADR-005](ADR-005-alcance-de-pruebas.md), [ADR-009](ADR-009-decisiones-abiertas.md), [Estándar de profundidad](../visual/Estandar-de-profundidad.md), [índice](README.md).
