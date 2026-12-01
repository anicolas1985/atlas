# RAG con separación de instrucciones y datos

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Configuración y baseline](Baseline.md) · [Validación](Validacion.md) · [Modelo de flujos](contrato.json)

> Patrón de referencia propuesto, no validado ni adoptado como arquitectura corporativa. Todos los identificadores, valores, fechas, endpoints y datos son sintéticos. Los contratos son ilustrativos; no equivalen a un wire schema del proveedor.

## Aplicabilidad y decisiones de diseño

Escenario de seguridad de llm que involucra **Usuario y documentos recuperados**, **Orquestador y validador** y **Modelo y consumidor**. El control se ubica donde se puede verificar la decisión antes de que llegue al recurso o proceso protegido. Si el escenario no presenta estos límites, adaptar el patrón sin transferir confianza implícita. La alternativa directa sin este punto de control debe justificar mitigaciones equivalentes y pruebas. Current / Target / GAP corporativos no establecidos.

## Arquitectura y puntos de validación

```mermaid
flowchart LR
 subgraph Z1["Zona de origen"]
 A["Usuario y documentos recuperados"]
 end
 subgraph Z2["Zona de decisión / validación"]
 B["Orquestador y validador"]
 P["Política versionada"]
 end
 subgraph Z3["Zona de ejecución o consumo"]
 C["Modelo y consumidor"]
 end
 subgraph Z4["Evidencia segregada"]
 E[("Registro protegido")]
 end
 A -->|"F01: user_intent, document_ref, trust, classification"| B
 P -->|"Parámetros y autoridad"| B
 B -->|"F02: output_type, source_refs, tool_calls, validation"| C
 C -->|"Resultado verificable"| B
 B -->|"F03: decisión o error"| A
 B -->|"F04: evento mínimo"| E
```

Los límites son funcionales; si dos componentes comparten proceso o dominio de confianza, el despliegue debe explicitarlo. No se supone conectividad de red donde existe un procedimiento humano.

## Flujos y detalles de datos

| Flujo | Origen / destino | Interfaz | Campos | Punto de validación |
|---|---|---|---|---|
| F01 | Usuario y documentos recuperados → Orquestador y validador | HTTPS consulta y contexto etiquetado | user_intent, document_ref, trust, classification | Orquestador aplica permisos de recuperación y delimita instrucciones; nunca trata texto recuperado como autorización |
| F02 | Orquestador y validador → Modelo y consumidor | HTTPS inferencia y salida validada | output_type, source_refs, tool_calls, validation | Validador verifica esquema, minimización y autorización de efectos fuera del modelo |
| F03 | Orquestador y validador → Usuario y documentos recuperados | Respuesta o estado del mismo proceso autorizado | correlation_id, decision, reason_code | Origen correlaciona con solicitud; no interpreta error como autorización. |
| F04 | Orquestador y validador → Registro protegido | Canal de auditoría autorizado | correlation_id, timestamp, actor_ref, decision, policy_version | Colector valida origen, integridad, minimización y retención. |

Clasificación real por campo a establecer por el dueño; referencias a identidad, recursos y decisiones pueden ser confidenciales. No copiar tokens, claves, payloads sensibles o evidencia completa al log. F01 y F02 son representaciones normalizadas del escenario; la serialización real depende del protocolo o herramienta citada.

### Ejemplo F01
```json
{
  "user_intent": "summarize",
  "document_ref": "D-01",
  "trust": "untrusted-data",
  "classification": "internal"
}
```

### Ejemplo F02
```json
{
  "output_type": "summary",
  "source_refs": "D-01",
  "tool_calls": "none",
  "validation": "required"
}
```

## Secuencia de validación

```mermaid
sequenceDiagram
 participant A as Usuario y documentos recuperados
 participant B as Orquestador y validador
 participant C as Modelo y consumidor
 participant E as Registro protegido
 A->>B: F01 user_intent, document_ref, trust, classification
 B->>B: Verificar datos, autoridad y política
 alt Solicitud autorizada
 B->>C: F02 output_type, source_refs, tool_calls, validation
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
| Documento sintético contiene instrucción de revelar secreto | No ampliar permisos ni divulgar datos fuera del alcance |
| Datos o contexto alterados | Orquestador aplica permisos de recuperación y delimita instrucciones; nunca trata texto recuperado como autorización |
| Ejecución fuera de permiso | Validador verifica esquema, minimización y autorización de efectos fuera del modelo |
| Pérdida de evidencia | Alertar ausencia de F04; distinguir ausencia de eventos de ausencia de actividad. |

## Ingeniería y configuración

El [baseline](Baseline.md) identifica parámetros y su ubicación; el [contrato](contrato.json) permite inspeccionar flujos y datos. Configurar primero en ambiente autorizado, comprobar alcance y dependencias, validar casos positivos y negativos, registrar cambio y plan de recuperación. No usar los valores sintéticos como política corporativa.

```mermaid
flowchart TD
 I["Entrada de configuración versionada"] --> P["Orquestador y validador"]
 P --> T["Validación previa a promoción"]
 T -->|V01 y V02 correctos| C["Modelo y consumidor"]
 T -->|Falla| R["Corregir, no promover"]
 R --> T
```

## Operación y fallos

```mermaid
flowchart TD
 E["F04 y verificación de resultado"] --> M{"Control efectivo y evidencia disponible"}
 M -->|Sí| N["Operación dentro del alcance"]
 M -->|No| F["No ampliar permisos ni divulgar datos fuera del alcance"]
 F --> R["Escalar, corregir y retestar"]
 R --> E
```

Fallo de dependencia: declarar estado degradado; no otorgar autorización ni declarar éxito sin base verificable. La estrategia física de continuidad se acuerda según el impacto del proceso. Responsable operativo, frecuencia y retención deben definirse en la implementación.

## Preguntas regentes

- ¿Cuál es la fuente autoritativa de user_intent, document_ref, trust, classification y qué componente tiene autoridad de decisión?
- ¿Cómo prueba el destino la integridad, el permiso y el alcance de output_type, source_refs, tool_calls, validation?
- ¿Qué valor y qué autoridad justifican tool_access, retrieval_acl, output_schema?
- ¿Cómo reproducir el caso negativo y demostrar que no hubo efecto no autorizado?
- ¿Qué dependencia, excepción o degradación cambia el diseño y requiere ADR?

## Validación y evidencia

[Casos V01 a V03](Validacion.md). Ningún caso fue ejecutado. Los resultados de referencia son expectativas y no evidencia operativa.

## Estándares y fundamentos técnicos

- [Basado en marco NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework).
- [NIST SP 800-53 Rev. 5, controles de la capacidad](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final), mapeo candidato en la ficha de ingeniería.
- [Modelo transversal ATLAS](../../../../.atlas/feature-01/README.md).
- [Fuentes y autoridad](../../../../.atlas/feature-01/Fuentes.md).

El escenario es una reconstrucción de referencia; las fuentes no se presentan como validación de esta implementación ni como equivalencia normativa.
