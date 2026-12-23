# Dominio 10 · Inteligencia Artificial, ola 3: revisión semántica global (v3)

Rama `ola-10-ia` (HEAD `1710049`) contra `origin/main` (`5387f53`). El commit `1710049` corrige los puntos 1 a 5 de la v2 y deja el punto 6 (prefijo RFC 8707) como decisión pendiente del usuario, declarada en `correcciones-v2.md`. Las pruebas pasan en los siete patrones (59, 49, 50, 59, 68, 39 y 50 más 13 omitidas de `lab/` en MCP), `build_diagramas.py --check` y `build_pruebas.py --check` dan 0 desactualizados y el árbol queda limpio tras ejecutarlos. No se detecta pérdida de IDs de flujo, parámetro o caso en el diff de v2 a v3 (solo cambia `revision` en cuatro parámetros y se añade F11).

Watch for: (1) En RAG, F02 sigue ubicado antes de F08 en el diagrama de secuencia (`README.md:200`) y F03 antes de F11, aunque la validación de F02 dice que solo llega al consumidor la salida ya aprobada (probable, no bloqueante). (2) El prefijo `rfc8707` sigue en `sources.json`, pendiente de aprobación del usuario (decisión declarada, no defecto).

**Verdict**: APPROVED

## High-level view

Los puntos 1 a 4 de la v2 están resueltos. «Licencia» salió del texto de Verificación y de `diagrama.json`. La justificación de F07 dice ahora que no cruza zona y se analiza porque ahí corre un artefacto no confiable. La afirmación sobre `-32602` se contrastó con la página Tools de MCP (2025-06-18) y los tres sitios (README, `Validacion.md`, docstring del simulador) reflejan el alcance real, incluido que no se revisó el transporte. Los cuatro parámetros con AI RMF no registrado más una fuente sin leer pasaron a `hipotesis` en `parametros.json` y en la tabla de los README, y los textos de «identificada» se reescribieron para coincidir.

El punto 5 queda resuelto en estructura, con una incoherencia de orden que subsiste en el diagrama. F11 (`SAL`→`B`, «salida aprobada») da un flujo de vuelta, con `sin_stride` razonado, y se propagó a la tabla de interfaces, `arquitectura.json`, el Mermaid con su `linkStyle`, la secuencia y el criterio de ADR-003. No se perdió ningún ID.

El punto 6 está declarado como decisión del usuario. Las citas del AI RMF siguen como hipótesis por falta de prefijo registrado, decisión declarada.

<details>
<summary>Issues (2)</summary>

1. **Orden de F02 y F03 respecto de F08 y F11 en RAG (probable, no bloqueante)**: la secuencia muestra F02 «salida validada» antes de la validación (F08) y F03 «resultado» antes de F11. Renombrar F02 como «inferencia» en una pasada futura, o mover F03 a la sección de salida del diagrama. No se rompe ningún ID.
2. **Prefijo `rfc8707` pendiente (decisión del usuario)**: `sources.json` registra `rfc-editor.org/rfc/rfc8707` (`enabled: false`, `license_review: pending`) sin que ADR-006 lo nombre. Aprobar o quitar antes de integrar.

</details>

<details>
<summary>Details</summary>

## Flujo F11 y el orden de la salida de RAG

La cadena de flujos ahora es `B`→`C` (F02), `C`→`SAL` (F08), `SAL`→`B` (F11) y `B`→`A` (F03). El nodo `C` reúne modelo y consumidor, de modo que F02 hace dos papeles: llevar el prompt al modelo (no modelado, declarado) y entregar la salida aprobada al consumidor. La validación de F02 en `arquitectura.json` y en el README afirma lo segundo, pero la secuencia (`README.md:198-203`) lo dibuja antes de que exista la salida validada, y F03 ya aparece en el bloque 2, antes de F07, F08 y F11. El texto declarado («el patrón no modela el flujo del prompt hacia el modelo») reconoce la limitación, pero la etiqueta «salida validada» de F02 sigue contradiciendo el orden dibujado. Confirmado en la secuencia; como el autor declaró la limitación y los IDs de `contrato.json` y `Baseline.md` dependen de F02, no bloquea.

F11 no figura en `contrato.json`, que conserva su numeración propia, ni en `casos.json` ni `parametros.json`.

## Parámetros bajados a hipótesis

El puntaje de medición no cambia porque esos parámetros ya contaban como sin contrastar.

## Prefijo `rfc8707`

RFC 8707 no está nombrada en ADR-006 punto 1 y el punto 3 exige aprobación. `correcciones-v2.md` lo declara pendiente de decisión del usuario, por lo que no bloquea.

## Cobertura de pruebas

Sin cambios respecto de la v2. Los simuladores siguen sin cubrir aislamiento real, firmas reales ni el comportamiento de un modelo con contenido delimitado, y lo declaran. No hay prueba que mencione F11. Esta pasada no volvió a leer ninguna fuente normativa; las cláusulas conservan el estado de contraste que declaran sus textos.

</details>

<details>
<summary>File map</summary>

Cambios de v2 a v3 (12 archivos):

- Verificación de modelo antes de carga: `README.md` y `diagrama.json` sin «licencia» y justificación de F07 reescrita.
- Evaluación y autorización de caso de uso: `README.md` y `parametros.json` con «Usos prohibidos bloqueados» en hipótesis.
- Gobernanza de IA y IA responsable: `README.md` y `parametros.json` con tres parámetros en hipótesis.
- RAG con separación de instrucciones y datos: `README.md` y `arquitectura.json` con F11 y validación de F02 reescrita.
- Servidor MCP con herramientas de lectura acotadas: `README.md`, `Validacion.md` y docstring de `test_servidor_simulado.py` con la precisión sobre `-32602`.
- `Explorar/ATLAS.html`: visor regenerado.

Diff completo: `git diff origin/main` en `/projects/sandbox/atlas-wt/ola-10-ia`.

</details>
