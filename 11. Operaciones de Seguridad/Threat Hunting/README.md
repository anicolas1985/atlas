![Operaciones de Seguridad](../../.atlas/visual/domain-11.svg)

[Inicio](../../README.md) · [Operaciones de Seguridad](../README.md) · [Patrones](../../Patrones/README.md)

# Threat Hunting

> **Arquitectura de referencia propuesta · no normativa · no probada.** No representa la arquitectura corporativa actual.

## Propósito y riesgo
Reducir el riesgo de búsquedas sin hipótesis ni resultados reproducibles. Aplicar cuando el proceso o recurso esté dentro del alcance de esta capacidad. Dimensionar controles por impacto, exposición, datos y dependencias; no asumir adopción universal.

## Arquitectura funcional

```mermaid
flowchart LR
  A["Hipótesis"] -->|"Entrada y contexto"| B["Consulta sobre datos"]
  B -->|"Resultado o decisión controlada"| C["Hallazgo o cierre"]
  B -->|"Evidencia sin secretos"| D["Registro autorizado"]
```

Flujo lógico de referencia, no topología de despliegue. Identificar límites organizativos y de confianza reales antes de implementar; no confundir el paso de información con autorización.

## Ingeniería de seguridad
| Elemento | Propuesta contextual |
|---|---|
| Riesgo principal | Búsquedas sin hipótesis ni resultados reproducibles |
| Controles | Definir técnica, cobertura, fuentes, ventana y evidencia; registrar falsos negativos posibles |
| Parametría | Ventana y retención según hipótesis; límites de consulta |
| Dependencias | Identidad, dueño del recurso, fuente de datos confiable y registro de decisiones según aplicabilidad. |
| Fallo | Si la decisión, configuración o evidencia no es verificable, no asumir éxito; escalar, aplicar estrategia de fallo aprobada y documentar impacto. |

## Preguntas regentes
- ¿Qué activos, actores y procesos intervienen en threat hunting?
- ¿Qué evidencia demuestra que se controla búsquedas sin hipótesis ni resultados reproducibles?
- ¿Quién define y autoriza la parametría, las excepciones y la respuesta ante una dependencia indisponible?
- ¿Qué alternativa reduce mejor el riesgo y qué efectos operativos introduce?

## Implementación y operación
1. Inventariar alcance, asignar dueño, identificar entradas y dependencias.
2. Diseñar el control: Definir técnica, cobertura, fuentes, ventana y evidencia; registrar falsos negativos posibles.
3. Establecer configuración y criterios de fallo: Ventana y retención según hipótesis; límites de consulta.
4. Implementar en entorno autorizado; registrar versión y cambios, monitorear desvíos y definir escalamiento y recuperación.
5. Ejecutar pruebas antes de declarar efectividad. Las excepciones requieren autoridad formal cuando afectan requisitos vinculantes.

## Validación propuesta
| Caso | Criterio |
|---|---|
| Positivo | Flujo autorizado y válido produce resultado esperado, con evidencia trazable. |
| Negativo | Hipótesis sobre evento sintético; identificar o explicar ausencia de datos |
| Falla de dependencia | Indisponibilidad o datos inválidos: observar estrategia prevista y evitar éxito silencioso. |
| Evidencia | Resultado, fecha, alcance, versión, ejecutor y artefactos de prueba sin secretos. |

Indicador sugerido: **Hunts con hipótesis y evidencia reproducible**. Definir población, ventana y fuente antes de medir. Sin datos reales ni resultados de pruebas.

## Referencias y relación transversal
- [Marco de referencia del dominio](https://attack.mitre.org/) (referencia primaria; mapeo exacto por cláusula pendiente).
- [Criterios transversales de arquitectura e ingeniería](../../.atlas/feature-01/README.md).
- [Patrones del dominio](../README.md#patrones-de-referencia).

## Estado
Reference: propuesta inicial. Current/Target/GAP/ADR corporativos: no establecidos sin evidencia autorizada. Patrones especializados, contratos, configuración por tecnología y pruebas ejecutadas requieren desarrollo y revisión según aplicabilidad.
