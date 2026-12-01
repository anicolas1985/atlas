# Ingesta normalizada y detección de pérdida de fuente

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Configuración y baseline](Baseline.md) · [Validación](Validacion.md) · [Modelo de flujos](contrato.json)

> Patrón de referencia propuesto, no validado ni adoptado como arquitectura corporativa. Todos los identificadores, valores, fechas, endpoints y datos son sintéticos. Los contratos son ilustrativos; no equivalen a un wire schema del proveedor.

## Aplicabilidad y decisiones de diseño

Escenario de siem que involucra **Agente de logs**, **Colector y normalizador** y **Motor SIEM**. El control se ubica donde se puede verificar la decisión antes de que llegue al recurso o proceso protegido. Si el escenario no presenta estos límites, adaptar el patrón sin transferir confianza implícita. La alternativa directa sin este punto de control debe justificar mitigaciones equivalentes y pruebas. Current / Target / GAP corporativos no establecidos.

## Arquitectura y puntos de validación

```mermaid
flowchart LR
 subgraph Z1["Zona de origen"]
 A["Agente de logs"]
 end
 subgraph Z2["Zona de decisión / validación"]
 B["Colector y normalizador"]
 P["Política versionada"]
 end
 subgraph Z3["Zona de ejecución o consumo"]
 C["Motor SIEM"]
 end
 subgraph Z4["Evidencia segregada"]
 E[("Registro protegido")]
 end
 A -->|"F01: event_id, source_id, event_time, action, src_ref"| B
 P -->|"Parámetros y autoridad"| B
 B -->|"F02: event_id, event_type, ingest_time, source_id"| C
 C -->|"Resultado verificable"| B
 B -->|"F03: decisión o error"| A
 B -->|"F04: evento mínimo"| E
```

Los límites son funcionales; si dos componentes comparten proceso o dominio de confianza, el despliegue debe explicitarlo. No se supone conectividad de red donde existe un procedimiento humano.

## Flujos y detalles de datos

| Flujo | Origen / destino | Interfaz | Campos | Punto de validación |
|---|---|---|---|---|
| F01 | Agente de logs → Colector y normalizador | Syslog TLS o HTTPS según fuente | event_id, source_id, event_time, action, src_ref | Colector autentica origen, valida esquema y reloj; normalizador conserva referencia original protegida |
| F02 | Colector y normalizador → Motor SIEM | Evento normalizado | event_id, event_type, ingest_time, source_id | SIEM comprueba cobertura, latencia y duplicados; genera alerta por fuente ausente |
| F03 | Colector y normalizador → Agente de logs | Respuesta o estado del mismo proceso autorizado | correlation_id, decision, reason_code | Origen correlaciona con solicitud; no interpreta error como autorización. |
| F04 | Colector y normalizador → Registro protegido | Canal de auditoría autorizado | correlation_id, timestamp, actor_ref, decision, policy_version | Colector valida origen, integridad, minimización y retención. |

Clasificación real por campo a establecer por el dueño; referencias a identidad, recursos y decisiones pueden ser confidenciales. No copiar tokens, claves, payloads sensibles o evidencia completa al log. F01 y F02 son representaciones normalizadas del escenario; la serialización real depende del protocolo o herramienta citada.

### Ejemplo F01
```json
{
  "event_id": "E-01",
  "source_id": "fw-01",
  "event_time": "2030-01-01T00:00:00Z",
  "action": "deny",
  "src_ref": "host-a"
}
```

### Ejemplo F02
```json
{
  "event_id": "E-01",
  "event_type": "network-deny",
  "ingest_time": "2030-01-01T00:00:01Z",
  "source_id": "fw-01"
}
```

## Secuencia de validación

```mermaid
sequenceDiagram
 participant A as Agente de logs
 participant B as Colector y normalizador
 participant C as Motor SIEM
 participant E as Registro protegido
 A->>B: F01 event_id, source_id, event_time, action, src_ref
 B->>B: Verificar datos, autoridad y política
 alt Solicitud autorizada
 B->>C: F02 event_id, event_type, ingest_time, source_id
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
| Detener envío de fuente de laboratorio | Detectar pérdida dentro del objetivo definido; no inferir ausencia de amenazas |
| Datos o contexto alterados | Colector autentica origen, valida esquema y reloj; normalizador conserva referencia original protegida |
| Ejecución fuera de permiso | SIEM comprueba cobertura, latencia y duplicados; genera alerta por fuente ausente |
| Pérdida de evidencia | Alertar ausencia de F04; distinguir ausencia de eventos de ausencia de actividad. |

## Ingeniería y configuración

El [baseline](Baseline.md) identifica parámetros y su ubicación; el [contrato](contrato.json) permite inspeccionar flujos y datos. Configurar primero en ambiente autorizado, comprobar alcance y dependencias, validar casos positivos y negativos, registrar cambio y plan de recuperación. No usar los valores sintéticos como política corporativa.

```mermaid
flowchart TD
 I["Entrada de configuración versionada"] --> P["Colector y normalizador"]
 P --> T["Validación previa a promoción"]
 T -->|V01 y V02 correctos| C["Motor SIEM"]
 T -->|Falla| R["Corregir, no promover"]
 R --> T
```

## Operación y fallos

```mermaid
flowchart TD
 E["F04 y verificación de resultado"] --> M{"Control efectivo y evidencia disponible"}
 M -->|Sí| N["Operación dentro del alcance"]
 M -->|No| F["Detectar pérdida dentro del objetivo definido; no inferir ausencia de amenazas"]
 F --> R["Escalar, corregir y retestar"]
 R --> E
```

Fallo de dependencia: declarar estado degradado; no otorgar autorización ni declarar éxito sin base verificable. La estrategia física de continuidad se acuerda según el impacto del proceso. Responsable operativo, frecuencia y retención deben definirse en la implementación.

## Preguntas regentes

- ¿Cuál es la fuente autoritativa de event_id, source_id, event_time, action, src_ref y qué componente tiene autoridad de decisión?
- ¿Cómo prueba el destino la integridad, el permiso y el alcance de event_id, event_type, ingest_time, source_id?
- ¿Qué valor y qué autoridad justifican source_heartbeat, raw_retention, token_fields?
- ¿Cómo reproducir el caso negativo y demostrar que no hubo efecto no autorizado?
- ¿Qué dependencia, excepción o degradación cambia el diseño y requiere ADR?

## Validación y evidencia

[Casos V01 a V03](Validacion.md). Ningún caso fue ejecutado. Los resultados de referencia son expectativas y no evidencia operativa.

## Estándares y fundamentos técnicos

- [Basado en catálogo NIST SP 800-53 Rev. 5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final).
- [NIST SP 800-53 Rev. 5, controles de la capacidad](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final), mapeo candidato en la ficha de ingeniería.
- [Modelo transversal ATLAS](../../../../.atlas/feature-01/README.md).
- [Fuentes y autoridad](../../../../.atlas/feature-01/Fuentes.md).

El escenario es una reconstrucción de referencia; las fuentes no se presentan como validación de esta implementación ni como equivalencia normativa.
