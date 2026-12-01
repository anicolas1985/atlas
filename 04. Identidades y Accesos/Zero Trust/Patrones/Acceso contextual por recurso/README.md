# Acceso contextual por recurso

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Configuración y baseline](Baseline.md) · [Validación](Validacion.md) · [Modelo de flujos](contrato.json)

> Patrón de referencia propuesto, no validado ni adoptado como arquitectura corporativa. Todos los identificadores, valores, fechas, endpoints y datos son sintéticos. Los contratos son ilustrativos; no equivalen a un wire schema del proveedor.

## Aplicabilidad y decisiones de diseño

Escenario de zero trust que involucra **Usuario y dispositivo**, **PDP con PEP** y **Aplicación privada**. El control se ubica donde se puede verificar la decisión antes de que llegue al recurso o proceso protegido. Si el escenario no presenta estos límites, adaptar el patrón sin transferir confianza implícita. La alternativa directa sin este punto de control debe justificar mitigaciones equivalentes y pruebas. Current / Target / GAP corporativos no establecidos.

## Arquitectura y puntos de validación

```mermaid
flowchart LR
 subgraph Z1["Zona de origen"]
 A["Usuario y dispositivo"]
 end
 subgraph Z2["Zona de decisión / validación"]
 B["PDP con PEP"]
 P["Política versionada"]
 end
 subgraph Z3["Zona de ejecución o consumo"]
 C["Aplicación privada"]
 end
 subgraph Z4["Evidencia segregada"]
 E[("Registro protegido")]
 end
 A -->|"F01: subject, device_id, posture, observed_at, resource"| B
 P -->|"Parámetros y autoridad"| B
 B -->|"F02: decision_id, resource, decision, policy_version"| C
 C -->|"Resultado verificable"| B
 B -->|"F03: decisión o error"| A
 B -->|"F04: evento mínimo"| E
```

Los límites son funcionales; si dos componentes comparten proceso o dominio de confianza, el despliegue debe explicitarlo. No se supone conectividad de red donde existe un procedimiento humano.

## Flujos y detalles de datos

| Flujo | Origen / destino | Interfaz | Campos | Punto de validación |
|---|---|---|---|---|
| F01 | Usuario y dispositivo → PDP con PEP | HTTPS autenticado y señales de postura | subject, device_id, posture, observed_at, resource | PDP comprueba emisor, frescura, riesgo y recurso; PEP aplica decisión acotada |
| F02 | PDP con PEP → Aplicación privada | Canal proxy por recurso | decision_id, resource, decision, policy_version | Aplicación conserva autorización por acción; no confiar solo en proxy |
| F03 | PDP con PEP → Usuario y dispositivo | Respuesta o estado del mismo proceso autorizado | correlation_id, decision, reason_code | Origen correlaciona con solicitud; no interpreta error como autorización. |
| F04 | PDP con PEP → Registro protegido | Canal de auditoría autorizado | correlation_id, timestamp, actor_ref, decision, policy_version | Colector valida origen, integridad, minimización y retención. |

Clasificación real por campo a establecer por el dueño; referencias a identidad, recursos y decisiones pueden ser confidenciales. No copiar tokens, claves, payloads sensibles o evidencia completa al log. F01 y F02 son representaciones normalizadas del escenario; la serialización real depende del protocolo o herramienta citada.

### Ejemplo F01
```json
{
  "subject": "u-01",
  "device_id": "d-01",
  "posture": "compliant",
  "observed_at": "2030-01-01T00:00:00Z",
  "resource": "app-a"
}
```

### Ejemplo F02
```json
{
  "decision_id": "Z-01",
  "resource": "app-a",
  "decision": "allow",
  "policy_version": "p1"
}
```

## Secuencia de validación

```mermaid
sequenceDiagram
 participant A as Usuario y dispositivo
 participant B as PDP con PEP
 participant C as Aplicación privada
 participant E as Registro protegido
 A->>B: F01 subject, device_id, posture, observed_at, resource
 B->>B: Verificar datos, autoridad y política
 alt Solicitud autorizada
 B->>C: F02 decision_id, resource, decision, policy_version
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
| Postura cambia a no conforme o queda vencida | Reevaluar y denegar o restringir según política de riesgo |
| Datos o contexto alterados | PDP comprueba emisor, frescura, riesgo y recurso; PEP aplica decisión acotada |
| Ejecución fuera de permiso | Aplicación conserva autorización por acción; no confiar solo en proxy |
| Pérdida de evidencia | Alertar ausencia de F04; distinguir ausencia de eventos de ausencia de actividad. |

## Ingeniería y configuración

El [baseline](Baseline.md) identifica parámetros y su ubicación; el [contrato](contrato.json) permite inspeccionar flujos y datos. Configurar primero en ambiente autorizado, comprobar alcance y dependencias, validar casos positivos y negativos, registrar cambio y plan de recuperación. No usar los valores sintéticos como política corporativa.

```mermaid
flowchart TD
 I["Entrada de configuración versionada"] --> P["PDP con PEP"]
 P --> T["Validación previa a promoción"]
 T -->|V01 y V02 correctos| C["Aplicación privada"]
 T -->|Falla| R["Corregir, no promover"]
 R --> T
```

## Operación y fallos

```mermaid
flowchart TD
 E["F04 y verificación de resultado"] --> M{"Control efectivo y evidencia disponible"}
 M -->|Sí| N["Operación dentro del alcance"]
 M -->|No| F["Reevaluar y denegar o restringir según política de riesgo"]
 F --> R["Escalar, corregir y retestar"]
 R --> E
```

Fallo de dependencia: declarar estado degradado; no otorgar autorización ni declarar éxito sin base verificable. La estrategia física de continuidad se acuerda según el impacto del proceso. Responsable operativo, frecuencia y retención deben definirse en la implementación.

## Preguntas regentes

- ¿Cuál es la fuente autoritativa de subject, device_id, posture, observed_at, resource y qué componente tiene autoridad de decisión?
- ¿Cómo prueba el destino la integridad, el permiso y el alcance de decision_id, resource, decision, policy_version?
- ¿Qué valor y qué autoridad justifican signal_max_age, continuous_recheck, fallback?
- ¿Cómo reproducir el caso negativo y demostrar que no hubo efecto no autorizado?
- ¿Qué dependencia, excepción o degradación cambia el diseño y requiere ADR?

## Validación y evidencia

[Casos V01 a V03](Validacion.md). Ningún caso fue ejecutado. Los resultados de referencia son expectativas y no evidencia operativa.

## Estándares y fundamentos técnicos

- [Basado en guía NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final).
- [NIST SP 800-53 Rev. 5, controles de la capacidad](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final), mapeo candidato en la ficha de ingeniería.
- [Modelo transversal ATLAS](../../../../.atlas/feature-01/README.md).
- [Fuentes y autoridad](../../../../.atlas/feature-01/Fuentes.md).

El escenario es una reconstrucción de referencia; las fuentes no se presentan como validación de esta implementación ni como equivalencia normativa.
