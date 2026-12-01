![Cloud y Plataformas](../../.atlas/visual/domain-09.svg)

[Inicio](../../README.md) · [Cloud y Plataformas](../README.md) · [Patrones](../../Patrones/README.md)

# Serverless

> **Arquitectura de referencia propuesta · no normativa · no probada.** No representa la arquitectura corporativa actual.

## Propósito y riesgo
Reducir el riesgo de funciones con permisos amplios y entradas no confiables. Aplicar cuando el proceso o recurso esté dentro del alcance de esta capacidad. Dimensionar controles por impacto, exposición, datos y dependencias; no asumir adopción universal.

## Arquitectura funcional

```mermaid
flowchart LR
  A["Evento"] -->|"Entrada y contexto"| B["Función con identidad"]
  B -->|"Resultado o decisión controlada"| C["Servicio destino"]
  B -->|"Evidencia sin secretos"| D["Registro autorizado"]
```

Flujo lógico de referencia, no topología de despliegue. Identificar límites organizativos y de confianza reales antes de implementar; no confundir el paso de información con autorización.

## Ingeniería de seguridad
| Elemento | Propuesta contextual |
|---|---|
| Riesgo principal | Funciones con permisos amplios y entradas no confiables |
| Controles | Validar evento y origen, permisos por función, controlar concurrencia y dependencias |
| Parametría | Timeout, concurrencia, tamaño de evento y política de errores por servicio |
| Dependencias | Identidad, dueño del recurso, fuente de datos confiable y registro de decisiones según aplicabilidad. |
| Fallo | Si la decisión, configuración o evidencia no es verificable, no asumir éxito; escalar, aplicar estrategia de fallo aprobada y documentar impacto. |

## Preguntas regentes
- ¿Qué activos, actores y procesos intervienen en serverless?
- ¿Qué evidencia demuestra que se controla funciones con permisos amplios y entradas no confiables?
- ¿Quién define y autoriza la parametría, las excepciones y la respuesta ante una dependencia indisponible?
- ¿Qué alternativa reduce mejor el riesgo y qué efectos operativos introduce?

## Implementación y operación
1. Inventariar alcance, asignar dueño, identificar entradas y dependencias.
2. Diseñar el control: Validar evento y origen, permisos por función, controlar concurrencia y dependencias.
3. Establecer configuración y criterios de fallo: Timeout, concurrencia, tamaño de evento y política de errores por servicio.
4. Implementar en entorno autorizado; registrar versión y cambios, monitorear desvíos y definir escalamiento y recuperación.
5. Ejecutar pruebas antes de declarar efectividad. Las excepciones requieren autoridad formal cuando afectan requisitos vinculantes.

## Validación propuesta
| Caso | Criterio |
|---|---|
| Positivo | Flujo autorizado y válido produce resultado esperado, con evidencia trazable. |
| Negativo | Evento de origen no autorizado o inválido; no ejecutar operación sensible |
| Falla de dependencia | Indisponibilidad o datos inválidos: observar estrategia prevista y evitar éxito silencioso. |
| Evidencia | Resultado, fecha, alcance, versión, ejecutor y artefactos de prueba sin secretos. |

Indicador sugerido: **Funciones con roles mínimos y DLQ o estrategia de error**. Definir población, ventana y fuente antes de medir. Sin datos reales ni resultados de pruebas.

## Referencias y relación transversal
- [Marco de referencia del dominio](https://www.cisecurity.org/controls/v8-1) (referencia primaria; mapeo exacto por cláusula pendiente).
- [Criterios transversales de arquitectura e ingeniería](../../.atlas/feature-01/README.md).
- [Patrones del dominio](../README.md#patrones-de-referencia).

## Estado
Reference: propuesta inicial. Current/Target/GAP/ADR corporativos: no establecidos sin evidencia autorizada. Patrones especializados, contratos, configuración por tecnología y pruebas ejecutadas requieren desarrollo y revisión según aplicabilidad.
