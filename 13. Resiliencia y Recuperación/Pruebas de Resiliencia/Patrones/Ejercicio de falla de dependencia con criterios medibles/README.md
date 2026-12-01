# Ejercicio de falla de dependencia con criterios medibles

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Configuración y baseline](Baseline.md) · [Validación](Validacion.md) · [Modelo de flujos](contrato.json)

> Patrón de referencia propuesto, no validado ni adoptado como arquitectura corporativa. Todos los identificadores, valores, fechas, endpoints y datos son sintéticos. Los contratos son ilustrativos; no equivalen a un wire schema del proveedor.

## Aplicabilidad y decisiones de diseño

Escenario de pruebas de resiliencia que involucra **Coordinador de ejercicio**, **Entorno autorizado y observador** y **Backlog de mejoras**. El control se ubica donde se puede verificar la decisión antes de que llegue al recurso o proceso protegido. Si el escenario no presenta estos límites, adaptar el patrón sin transferir confianza implícita. La alternativa directa sin este punto de control debe justificar mitigaciones equivalentes y pruebas. Current / Target / GAP corporativos no establecidos.

## Arquitectura y puntos de validación

```mermaid
flowchart LR
 subgraph Z1["Zona de origen"]
 A["Coordinador de ejercicio"]
 end
 subgraph Z2["Zona de decisión / validación"]
 B["Entorno autorizado y observador"]
 P["Política versionada"]
 end
 subgraph Z3["Zona de ejecución o consumo"]
 C["Backlog de mejoras"]
 end
 subgraph Z4["Evidencia segregada"]
 E[("Registro protegido")]
 end
 A -->|"F01: exercise_id, scenario, target, objective_ref, stop_condition"| B
 P -->|"Parámetros y autoridad"| B
 B -->|"F02: exercise_id, observed_rto_seconds, observed_rpo_seconds, target_ref, status"| C
 C -->|"Resultado verificable"| B
 B -->|"F03: decisión o error"| A
 B -->|"F04: evento mínimo"| E
```

Los límites son funcionales; si dos componentes comparten proceso o dominio de confianza, el despliegue debe explicitarlo. No se supone conectividad de red donde existe un procedimiento humano.

## Flujos y detalles de datos

| Flujo | Origen / destino | Interfaz | Campos | Punto de validación |
|---|---|---|---|---|
| F01 | Coordinador de ejercicio → Entorno autorizado y observador | Plan de prueba y autorización | exercise_id, scenario, target, objective_ref, stop_condition | Coordinador verifica alcance y condiciones de parada; observador registra tiempos y datos |
| F02 | Entorno autorizado y observador → Backlog de mejoras | Resultado medido | exercise_id, observed_rto_seconds, observed_rpo_seconds, target_ref, status | Evaluador compara contra objetivos aprobados y confirma evidencia; no usa números de ejemplo como SLA |
| F03 | Entorno autorizado y observador → Coordinador de ejercicio | Respuesta o estado del mismo proceso autorizado | correlation_id, decision, reason_code | Origen correlaciona con solicitud; no interpreta error como autorización. |
| F04 | Entorno autorizado y observador → Registro protegido | Canal de auditoría autorizado | correlation_id, timestamp, actor_ref, decision, policy_version | Colector valida origen, integridad, minimización y retención. |

Clasificación real por campo a establecer por el dueño; referencias a identidad, recursos y decisiones pueden ser confidenciales. No copiar tokens, claves, payloads sensibles o evidencia completa al log. F01 y F02 son representaciones normalizadas del escenario; la serialización real depende del protocolo o herramienta citada.

### Ejemplo F01
```json
{
  "exercise_id": "X-01",
  "scenario": "dependency-unavailable",
  "target": "lab",
  "objective_ref": "BIA-01",
  "stop_condition": "impact-limit"
}
```

### Ejemplo F02
```json
{
  "exercise_id": "X-01",
  "observed_rto_seconds": "120",
  "observed_rpo_seconds": "60",
  "target_ref": "BIA-01",
  "status": "review"
}
```

## Secuencia de validación

```mermaid
sequenceDiagram
 participant A as Coordinador de ejercicio
 participant B as Entorno autorizado y observador
 participant C as Backlog de mejoras
 participant E as Registro protegido
 A->>B: F01 exercise_id, scenario, target, objective_ref, stop_condition
 B->>B: Verificar datos, autoridad y política
 alt Solicitud autorizada
 B->>C: F02 exercise_id, observed_rto_seconds, observed_rpo_seconds, target_ref, status
 C->>C: Validación propia del destino
 C-->>B: Resultado verificable
 B-->>A: F03 resultado
 else Entrada inválida o no autorizada
 B-->>A: F03 rechazo o revisión
 end
 B->>E: F04 decisión y correlación
```

## Amenaza y defensa

| Escenario | Control y resultado |
|---|---|
| Ejercicio excede límite de impacto | Detener y registrar brecha y acciones |
| Datos o contexto alterados | Coordinador verifica alcance y condiciones de parada; observador registra tiempos y datos |
| Ejecución fuera de permiso | Evaluador compara contra objetivos aprobados y confirma evidencia; no usa números de ejemplo como SLA |
| Pérdida de evidencia | Alertar ausencia de F04; distinguir ausencia de eventos de ausencia de actividad. |

## Ingeniería y configuración

El [baseline](Baseline.md) identifica parámetros y su ubicación; el [contrato](contrato.json) permite inspeccionar flujos y datos. Configurar primero en ambiente autorizado, comprobar alcance y dependencias, validar casos positivos y negativos, registrar cambio y plan de recuperación. No usar los valores sintéticos como política corporativa.

```mermaid
flowchart TD
 I["Entrada de configuración versionada"] --> P["Entorno autorizado y observador"]
 P --> T["Validación previa a promoción"]
 T -->|V01 y V02 correctos| C["Backlog de mejoras"]
 T -->|Falla| R["Corregir, no promover"]
 R --> T
```

## Operación y fallos

```mermaid
flowchart TD
 E["F04 y verificación de resultado"] --> M{"Control efectivo y evidencia disponible"}
 M -->|Sí| N["Operación dentro del alcance"]
 M -->|No| F["Detener y registrar brecha y acciones"]
 F --> R["Escalar, corregir y retestar"]
 R --> E
```

Fallo de dependencia: declarar estado degradado; no otorgar autorización ni declarar éxito sin base verificable. La estrategia física de continuidad se acuerda según el impacto del proceso. Responsable operativo, frecuencia y retención deben definirse en la implementación.

## Preguntas regentes

- ¿Cuál es la fuente autoritativa de exercise_id, scenario, target, objective_ref, stop_condition y qué componente tiene autoridad de decisión?
- ¿Cómo prueba el destino la integridad, el permiso y el alcance de exercise_id, observed_rto_seconds, observed_rpo_seconds, target_ref, status?
- ¿Qué valor y qué autoridad justifican test_scope, stop, retest?
- ¿Cómo reproducir el caso negativo y demostrar que no hubo efecto no autorizado?
- ¿Qué dependencia, excepción o degradación cambia el diseño y requiere ADR?

## Validación y evidencia

[Casos V01 a V03](Validacion.md). Ningún caso fue ejecutado. Los resultados de referencia son expectativas y no evidencia operativa.

## Estándares y fundamentos técnicos

- [Basado en guía NIST SP 800-34 Rev. 1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final).
- [NIST SP 800-53 Rev. 5, controles de la capacidad](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final), mapeo candidato en la ficha de ingeniería.
- [Modelo transversal ATLAS](../../../../.atlas/feature-01/README.md).
- [Fuentes y autoridad](../../../../.atlas/feature-01/Fuentes.md).

El escenario es una reconstrucción de referencia; las fuentes no se presentan como validación de esta implementación ni como equivalencia normativa.
