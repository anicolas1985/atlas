# Estándar de profundidad de un patrón (nivel A, referencia: API REST)

> Propuesta, pendiente de aprobación del dueño de ATLAS. La precisión de cómo se mantiene la referencia está en [ADR-011](../decisiones/ADR-011-referencia-api-rest.md), también propuesto. Define qué debe tener un patrón para considerarse «completo» y se mide con `medir_profundidad.py`. Complementa a `Estandar-de-diagramas.md`, que define la forma de la página.

## Por qué existe

Los 94 patrones comparten la misma estructura de página y la misma fuente (`arquitectura.json`), pero no la misma profundidad. `API REST` es a lo que aspira cada patrón dentro de su dominio: el mismo detalle, con la ficha OSA que ese patrón ya cita, no con la información de API REST. El umbral numérico está debajo de esa referencia a propósito.

## Qué tiene el nivel A (lo que aporta API REST)

| Capa | Qué se exige | Cómo se mide |
|---|---|---|
| Arquitectura | ≥ 4 zonas, ≥ 8 componentes, ≥ 9 flujos, ≥ 3 vistas | `arquitectura.json` |
| Flujos | Cada flujo con interfaz, campos, validación y STRIDE; al menos un flujo de identidad o de telemetría | `arquitectura.json` |
| Recorrido | Una narración de extremo a extremo del caso principal («El recorrido de una petición») | sección del README |
| Parametría | ≥ 12 parámetros; cada uno con riesgo si es laxo, riesgo si es estricto, prueba y fundamento (o declarado `advisory`) | `parametros.json` |
| Casos | ≥ 12 casos con preparación, estímulo, criterio y evidencia; ≥ 20 % con ejecución parcial o automatizada | `casos.json` |
| Contrato formal | La interfaz principal descrita en un formato formal (OpenAPI, AsyncAPI o JSON Schema) cuando existe una interfaz de ese tipo | archivo `openapi.yaml` etc. |
| Pruebas | Política como código sobre `config.yaml` y, donde aplique, un laboratorio opt-in y una colección ejecutable | `pruebas/` |
| Trazabilidad | Flujo ⇄ amenaza STRIDE ⇄ parámetro ⇄ caso, validada al generar | `build_diagramas.py` |

Los umbrales se fijaron **por debajo** de API REST a propósito: es un caso hecho a mano para un protocolo rico, y el umbral debe poder alcanzarse en patrones más simples sin inventar relleno.

### Qué fija la referencia, además del umbral

Estas capas son el detalle de [ADR-011](../decisiones/ADR-011-referencia-api-rest.md): el mismo nivel semántico en cada patrón, con las amenazas y los controles de su ficha OSA (`osa/patterns/sp-0NN.md`, [opensecurityarchitecture.org](https://www.opensecurityarchitecture.org/)), no con la información de API REST. No suben los números de la tabla. Exigirlas rellenando conteos, copiando amenazas de la referencia o pegando el texto de OSA no cumple el estándar.

1. Cada fila STRIDE cita el caso cuyos parámetros incluyen los de esa fila. Si el caso no observa esa mitigación, la fila se parte. Un caso vecino no sirve de prueba.
2. Si la interfaz es HTTP, el contrato formal nombra los estados que afirman los casos parciales o automatizados. Un caso sigue en manual cuando el estímulo no es una petición reproducible: red, base, SIEM, revisión de código o configuración del emisor. API REST no tiene cuerpo ni listado, así que V16 no inventa un 413 sobre el GET.

La referencia, medida el 2026-12-31: 5 zonas, 9 nodos, 11 flujos, 31 parámetros, 24 casos, 54 % parcial o automatizado. El puntaje de rigor es 8,5 (3 hipótesis de laboratorio y 11 casos manuales). Las pruebas de comportamiento siguen escritas y sin ejecución contra un entorno.

### Flujos «sin análisis STRIDE» declarados

Un flujo sin fila STRIDE cuenta como brecha (`flujos_sin_stride`, y suma a `stride_sin_caso`), salvo que el patrón lo declare de forma explícita. La declaración es el campo `sin_stride` del flujo en `arquitectura.json`: una cadena no vacía con la razón (criterio de [ADR-003](../decisiones/ADR-003-flujos-sin-stride.md)). El README del patrón repite la razón y el riesgo residual en una sección «Flujos sin análisis STRIDE».

- Con razón no vacía: el flujo se cuenta en `flujos_sin_stride_declarados` y no es brecha. Sigue visible como riesgo residual.
- Sin razón (ausente, vacía, solo espacios o que no sea cadena) o sin el campo: sigue siendo brecha.
- Un flujo con filas STRIDE y a la vez `sin_stride` es una incoherencia.

Formato y decisión: [ADR-010](../decisiones/ADR-010-lectura-de-flujos-sin-stride.md). La medición no juzga si la razón es válida: lo hace el revisor de cada ola.

## Regla contra el relleno

Subir de nivel no es agregar filas. Cada parámetro y cada caso nuevo debe derivarse de una amenaza STRIDE o de un riesgo real del patrón. Si un patrón de verdad no necesita 12 casos, se declara una excepción justificada en lugar de inflar la lista. Los valores siguen siendo hipótesis de laboratorio, no política corporativa.

## Estado medido (94 patrones)

Medido el 2026-12-31 con `python3 .atlas/visual/medir_profundidad.py`. El censo citado por ADR-002 (1 nivel A, al 2026-12-21) quedó atrás; manda el script.

- Nivel A: 47. Nivel B: 47.
- Cumplen el umbral de zonas 72/94, de componentes 63/94, de flujos 53/94, de parámetros 74/94, de casos 75/94 y de ejecución automatizada o parcial 82/94.
- API REST sigue siendo la referencia, no la mediana. Pasar a nivel A no la iguala.

Reproducir: `python3 .atlas/visual/medir_profundidad.py` (resumen) o `--md ruta.md` (tabla por patrón con sus brechas).

## Cómo escalar

1. Aprobar o ajustar los umbrales de esta propuesta.
2. Elegir por riesgo los patrones a subir primero (por ejemplo los de dominios 04, 07, 09 y 10, que son los de mayor superficie).
3. Para cada uno: ampliar `arquitectura.json`, completar `parametros.json` y `casos.json` desde el STRIDE, regenerar y correr las pruebas.
4. Repetir la medición y registrar el avance en el README de la biblioteca.
