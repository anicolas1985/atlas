![Inteligencia Artificial](../../.atlas/visual/domain-10.svg)

[Inicio](../../README.md) · [Inteligencia Artificial](../README.md) · [Patrones](../../Patrones/README.md)

# Gobierno de IA

> **Arquitectura de referencia propuesta · no normativa · no probada.** No representa la arquitectura corporativa actual.

## Propósito y riesgo
Reducir el riesgo de uso de ia sin dueño ni evaluación. Aplicar cuando el proceso o recurso esté dentro del alcance de esta capacidad. Dimensionar controles por impacto, exposición, datos y dependencias; no asumir adopción universal.

## Arquitectura funcional

```mermaid
flowchart LR
  A["Caso de uso"] -->|"Entrada y contexto"| B["Evaluación de riesgo IA"]
  B -->|"Resultado o decisión controlada"| C["Decisión y monitoreo"]
  B -->|"Evidencia sin secretos"| D["Registro autorizado"]
```

Flujo lógico de referencia, no topología de despliegue. Identificar límites organizativos y de confianza reales antes de implementar; no confundir el paso de información con autorización.

## Ingeniería de seguridad
| Elemento | Propuesta contextual |
|---|---|
| Riesgo principal | Uso de IA sin dueño ni evaluación |
| Controles | Inventariar modelos, datos, finalidad, supervisión y responsabilidades |
| Parametría | Criticidad por impacto, revisión ante cambios de modelo o uso |
| Dependencias | Identidad, dueño del recurso, fuente de datos confiable y registro de decisiones según aplicabilidad. |
| Fallo | Si la decisión, configuración o evidencia no es verificable, no asumir éxito; escalar, aplicar estrategia de fallo aprobada y documentar impacto. |

## Preguntas regentes
- ¿Qué activos, actores y procesos intervienen en gobierno de ia?
- ¿Qué evidencia demuestra que se controla uso de ia sin dueño ni evaluación?
- ¿Quién define y autoriza la parametría, las excepciones y la respuesta ante una dependencia indisponible?
- ¿Qué alternativa reduce mejor el riesgo y qué efectos operativos introduce?

## Implementación y operación
1. Inventariar alcance, asignar dueño, identificar entradas y dependencias.
2. Diseñar el control: Inventariar modelos, datos, finalidad, supervisión y responsabilidades.
3. Establecer configuración y criterios de fallo: Criticidad por impacto, revisión ante cambios de modelo o uso.
4. Implementar en entorno autorizado; registrar versión y cambios, monitorear desvíos y definir escalamiento y recuperación.
5. Ejecutar pruebas antes de declarar efectividad. Las excepciones requieren autoridad formal cuando afectan requisitos vinculantes.

## Validación propuesta
| Caso | Criterio |
|---|---|
| Positivo | Flujo autorizado y válido produce resultado esperado, con evidencia trazable. |
| Negativo | Caso de alto impacto sin evaluación; mantener pendiente de decisión |
| Falla de dependencia | Indisponibilidad o datos inválidos: observar estrategia prevista y evitar éxito silencioso. |
| Evidencia | Resultado, fecha, alcance, versión, ejecutor y artefactos de prueba sin secretos. |

Indicador sugerido: **Casos con evaluación de riesgo vigente sobre inventario**. Definir población, ventana y fuente antes de medir. Sin datos reales ni resultados de pruebas.

## Referencias y relación transversal
- [Marco de referencia del dominio](https://www.nist.gov/itl/ai-risk-management-framework) (referencia primaria; mapeo exacto por cláusula pendiente).
- [Criterios transversales de arquitectura e ingeniería](../../.atlas/feature-01/README.md).
- [Patrones del dominio](../README.md#patrones-de-referencia).

## Estado
Reference: propuesta inicial. Current/Target/GAP/ADR corporativos: no establecidos sin evidencia autorizada. Patrones especializados, contratos, configuración por tecnología y pruebas ejecutadas requieren desarrollo y revisión según aplicabilidad.
