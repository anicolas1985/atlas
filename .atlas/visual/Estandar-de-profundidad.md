# Estándar de profundidad de un patrón (nivel A, referencia: API REST)

> Propuesta, pendiente de aprobación del dueño de ATLAS. Define qué debe tener un patrón para considerarse «completo» y se mide con `medir_profundidad.py`. Complementa a `Estandar-de-diagramas.md`, que define la forma de la página.

## Por qué existe

Los 94 patrones comparten la misma estructura de página y la misma fuente (`arquitectura.json`), pero no la misma profundidad. `API REST` es el único con nivel A. La brecha está sobre todo en la **parametría y los casos de prueba**, no en el diagrama.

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

## Capa de gobierno y documentación (también nivel A)

Definida en el ADR-0002 de `API REST`. Un patrón de nivel A, además de la capa técnica, tiene:

| Elemento | Qué se exige | Cómo se mide |
|---|---|---|
| Resumen | Sección «En una pantalla»: qué es, cuándo usarlo, controles clave, límite | README |
| Primer resultado | Sección «Cómo probarlo» con el comando y qué esperar sin laboratorio | README |
| Política | Requisitos numerados, cada uno con su parámetro y su caso; tabla de correspondencia con la política de dominio; no tiene autoridad propia | `gobierno/Politica.md` |
| Proceso | RACI y procesos con entradas, salidas, frecuencia y evidencia | `gobierno/Proceso.md` |
| Excepciones | Reglas, requisitos sin excepción, plazo, control compensatorio y plantilla | `gobierno/Excepciones.md` |
| Runbook | Un escenario por modo de fallo del patrón, con qué no hacer y qué caso lo verifica | `gobierno/Runbook.md` |
| Decisiones | Al menos un ADR con alternativas y consecuencias | `gobierno/ADR-*.md` |
| Adopción | Tabla Reference, Current, Target y GAP por requisito | `gobierno/Adopcion.md` |

Reglas: los campos organizacionales (dueño, aprobador, plazos) quedan como «Por asignar»; no se inventa política corporativa; cada dato tiene un solo origen y los demás documentos lo enlazan.

## Regla contra el relleno

Subir de nivel no es agregar filas. Cada parámetro y cada caso nuevo debe derivarse de una amenaza STRIDE o de un riesgo real del patrón. Si un patrón de verdad no necesita 12 casos, se declara una excepción justificada en lugar de inflar la lista. Los valores siguen siendo hipótesis de laboratorio, no política corporativa.

## Estado medido (94 patrones)

- Nivel A: 1 (`API REST`). Nivel B: 93. Capa de gobierno completa: 1/94.
- Cumplen el umbral de zonas 46/94, de componentes 16/94, de flujos 2/94, de parámetros 3/94, de casos 1/94 y de ejecución automatizada o parcial 5/94.
- Mediana actual: 7 componentes, 7 flujos, 3 zonas. Los casos son 455 manuales, 6 parciales y 20 automatizados en total.

Guía para subir un patrón: [Plantilla-de-patron.md](Plantilla-de-patron.md).

Reproducir: `python3 .atlas/visual/medir_profundidad.py` (resumen) o `--md ruta.md` (tabla por patrón con sus brechas).

## Cómo escalar

1. Aprobar o ajustar los umbrales de esta propuesta.
2. Elegir por riesgo los patrones a subir primero (por ejemplo los de dominios 04, 07, 09 y 10, que son los de mayor superficie).
3. Para cada uno: ampliar `arquitectura.json`, completar `parametros.json` y `casos.json` desde el STRIDE, regenerar y correr las pruebas.
4. Repetir la medición y registrar el avance en el README de la biblioteca.
