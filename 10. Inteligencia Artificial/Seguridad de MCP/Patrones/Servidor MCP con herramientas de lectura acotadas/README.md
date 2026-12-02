# Servidor MCP con herramientas de lectura acotadas

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Configuración y baseline](Baseline.md) · [Validación](Validacion.md) · [Modelo de flujos](contrato.json)

> Patrón de referencia propuesto, no validado ni adoptado como arquitectura corporativa. Todos los identificadores, valores, fechas, endpoints y datos son sintéticos. Los contratos son ilustrativos; no equivalen a un wire schema del proveedor.

## Aplicabilidad y decisiones de diseño

Escenario de seguridad de mcp que involucra **Cliente MCP autorizado**, **Servidor MCP y broker** y **Repositorio permitido**. El control se ubica donde se puede verificar la decisión antes de que llegue al recurso o proceso protegido. Si el escenario no presenta estos límites, adaptar el patrón sin transferir confianza implícita. La alternativa directa sin este punto de control debe justificar mitigaciones equivalentes y pruebas. Current / Target / GAP corporativos no establecidos.

## Arquitectura y puntos de validación

```mermaid
flowchart LR
 subgraph Z1["Zona de origen"]
 A["Cliente MCP autorizado"]
 end
 subgraph Z2["Zona de decisión / validación"]
 B["Servidor MCP y broker"]
 P["Política versionada"]
 end
 subgraph Z3["Zona de ejecución o consumo"]
 C["Repositorio permitido"]
 end
 subgraph Z4["Evidencia segregada"]
 E[("Registro protegido")]
 end
 A -->|"F01: name, arguments.resource_id, request_id"| B
 P -->|"Parámetros y autoridad"| B
 B -->|"F02: resource_id, action, principal"| C
 C -->|"Resultado verificable"| B
 B -->|"F03: decisión o error"| A
 B -->|"F04: evento mínimo"| E
```

Los límites son funcionales; si dos componentes comparten proceso o dominio de confianza, el despliegue debe explicitarlo. No se supone conectividad de red donde existe un procedimiento humano.

### Vista por etapas y controles

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Cliente MCP solicita la herramienta"]
  direction TB
  sp1[" "]:::sep
  c1_1["Servidor en lista explícita"]:::ctl
  c1_2["Cliente verifica el servidor autorizado"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Servidor MCP y broker valida"]
  direction TB
  sp2[" "]:::sep
  c2_1["Esquema, identidad y alcance por recurso"]:::ctl
  c2_2["Herramientas de solo lectura"]:::ctl
  c2_3["No reenviar tokens de otros servicios"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3
 end
 subgraph S3["3 · Repositorio aplica permisos"]
  direction TB
  sp3[" "]:::sep
  c3_1["ACL del recurso"]:::ctl
  c3_2["Alcance: carpeta aprobada"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Respuesta y evidencia"]
  direction TB
  sp4[" "]:::sep
  c4_1["Datos no confiables como contenido, no como instrucciones"]:::ctl
  c4_2["Evento mínimo correlacionado"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Seguridad%20de%20MCP/Patrones/Servidor%20MCP%20con%20herramientas%20de%20lectura%20acotadas/Baseline.md" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Seguridad%20de%20MCP/Patrones/Servidor%20MCP%20con%20herramientas%20de%20lectura%20acotadas/Baseline.md" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Seguridad%20de%20MCP/Patrones/Servidor%20MCP%20con%20herramientas%20de%20lectura%20acotadas/Baseline.md" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Seguridad%20de%20MCP/Patrones/Servidor%20MCP%20con%20herramientas%20de%20lectura%20acotadas/Baseline.md" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Seguridad%20de%20MCP/Patrones/Servidor%20MCP%20con%20herramientas%20de%20lectura%20acotadas/Baseline.md" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Seguridad%20de%20MCP/Patrones/Servidor%20MCP%20con%20herramientas%20de%20lectura%20acotadas/Baseline.md" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Seguridad%20de%20MCP/Patrones/Servidor%20MCP%20con%20herramientas%20de%20lectura%20acotadas/Baseline.md" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Seguridad%20de%20MCP/Patrones/Servidor%20MCP%20con%20herramientas%20de%20lectura%20acotadas/Baseline.md" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Seguridad%20de%20MCP/Patrones/Servidor%20MCP%20con%20herramientas%20de%20lectura%20acotadas/Baseline.md" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Pruebas propuestas"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Solicitud válida"]:::amen
  g1_2["Recurso fuera de perímetro"]:::amen
  g1_3["Dependencia no disponible"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3
 end
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Seguridad%20de%20MCP/Patrones/Servidor%20MCP%20con%20herramientas%20de%20lectura%20acotadas/Validacion.md" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Seguridad%20de%20MCP/Patrones/Servidor%20MCP%20con%20herramientas%20de%20lectura%20acotadas/Validacion.md" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Seguridad%20de%20MCP/Patrones/Servidor%20MCP%20con%20herramientas%20de%20lectura%20acotadas/Validacion.md" "Abrir en el repositorio" _blank
```

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Cliente MCP solicita la herramienta | Servidor en lista explícita | [Baseline.md](Baseline.md) |
|  | Cliente verifica el servidor autorizado | [Baseline.md](Baseline.md) |
| 2 · Servidor MCP y broker valida | Esquema, identidad y alcance por recurso | [Baseline.md](Baseline.md) |
|  | Herramientas de solo lectura | [Baseline.md](Baseline.md) |
|  | No reenviar tokens de otros servicios | [Baseline.md](Baseline.md) |
| 3 · Repositorio aplica permisos | ACL del recurso | [Baseline.md](Baseline.md) |
|  | Alcance: carpeta aprobada | [Baseline.md](Baseline.md) |
| 4 · Respuesta y evidencia | Datos no confiables como contenido, no como instrucciones | [Baseline.md](Baseline.md) |
|  | Evento mínimo correlacionado | [Baseline.md](Baseline.md) |

**Pruebas propuestas:** [Solicitud válida](Validacion.md) · [Recurso fuera de perímetro](Validacion.md) · [Dependencia no disponible](Validacion.md)

</details>
<!-- /atlas:diagrama -->

## Flujos y detalles de datos

| Flujo | Origen / destino | Interfaz | Campos | Punto de validación |
|---|---|---|---|---|
| F01 | Cliente MCP autorizado → Servidor MCP y broker | JSON-RPC tools/call por transporte autenticado según despliegue | name, arguments.resource_id, request_id | Cliente verifica servidor autorizado; servidor valida esquema, identidad y scope por recurso; no pasar tokens de otros servicios sin control |
| F02 | Servidor MCP y broker → Repositorio permitido | API de lectura del recurso | resource_id, action, principal | Repositorio aplica ACL y devuelve datos no confiables como contenido, no instrucciones |
| F03 | Servidor MCP y broker → Cliente MCP autorizado | Respuesta o estado del mismo proceso autorizado | correlation_id, decision, reason_code | Origen correlaciona con solicitud; no interpreta error como autorización. |
| F04 | Servidor MCP y broker → Registro protegido | Canal de auditoría autorizado | correlation_id, timestamp, actor_ref, decision, policy_version | Colector valida origen, integridad, minimización y retención. |

Clasificación real por campo a establecer por el dueño; referencias a identidad, recursos y decisiones pueden ser confidenciales. No copiar tokens, claves, payloads sensibles o evidencia completa al log. F01 y F02 son representaciones normalizadas del escenario; la serialización real depende del protocolo o herramienta citada.

### Ejemplo F01
```json
{
  "name": "read_document",
  "arguments.resource_id": "doc-01",
  "request_id": "1"
}
```

### Ejemplo F02
```json
{
  "resource_id": "doc-01",
  "action": "read",
  "principal": "delegated-reader"
}
```

## Secuencia de validación

```mermaid
sequenceDiagram
 participant A as Cliente MCP autorizado
 participant B as Servidor MCP y broker
 participant C as Repositorio permitido
 participant E as Registro protegido
 A->>B: F01 name, arguments.resource_id, request_id
 B->>B: Verificar datos, autoridad y política
 alt Solicitud autorizada
 B->>C: F02 resource_id, action, principal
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
| Herramienta pide leer recurso fuera de perímetro | Denegar antes de acceso y no expandir scope |
| Datos o contexto alterados | Cliente verifica servidor autorizado; servidor valida esquema, identidad y scope por recurso; no pasar tokens de otros servicios sin control |
| Ejecución fuera de permiso | Repositorio aplica ACL y devuelve datos no confiables como contenido, no instrucciones |
| Pérdida de evidencia | Alertar ausencia de F04; distinguir ausencia de eventos de ausencia de actividad. |

## Ingeniería y configuración

El [baseline](Baseline.md) identifica parámetros y su ubicación; el [contrato](contrato.json) permite inspeccionar flujos y datos. Configurar primero en ambiente autorizado, comprobar alcance y dependencias, validar casos positivos y negativos, registrar cambio y plan de recuperación. No usar los valores sintéticos como política corporativa.

```mermaid
flowchart TD
 I["Entrada de configuración versionada"] --> P["Servidor MCP y broker"]
 P --> T["Validación previa a promoción"]
 T -->|V01 y V02 correctos| C["Repositorio permitido"]
 T -->|Falla| R["Corregir, no promover"]
 R --> T
```

## Operación y fallos

```mermaid
flowchart TD
 E["F04 y verificación de resultado"] --> M{"Control efectivo y evidencia disponible"}
 M -->|Sí| N["Operación dentro del alcance"]
 M -->|No| F["Denegar antes de acceso y no expandir scope"]
 F --> R["Escalar, corregir y retestar"]
 R --> E
```

Fallo de dependencia: declarar estado degradado; no otorgar autorización ni declarar éxito sin base verificable. La estrategia física de continuidad se acuerda según el impacto del proceso. Responsable operativo, frecuencia y retención deben definirse en la implementación.

## Preguntas regentes

- ¿Cuál es la fuente autoritativa de name, arguments.resource_id, request_id y qué componente tiene autoridad de decisión?
- ¿Cómo prueba el destino la integridad, el permiso y el alcance de resource_id, action, principal?
- ¿Qué valor y qué autoridad justifican server_allowlist, tool_scope, resource_scope?
- ¿Cómo reproducir el caso negativo y demostrar que no hubo efecto no autorizado?
- ¿Qué dependencia, excepción o degradación cambia el diseño y requiere ADR?

## Validación y evidencia

[Casos V01 a V03](Validacion.md). Ningún caso fue ejecutado. Los resultados de referencia son expectativas y no evidencia operativa.

## Estándares y fundamentos técnicos

- [Basado en especificación MCP](https://modelcontextprotocol.io/specification).
- [NIST SP 800-53 Rev. 5, controles de la capacidad](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final), mapeo candidato en la ficha de ingeniería.
- [Modelo transversal ATLAS](../../../../.atlas/feature-01/README.md).
- [Fuentes y autoridad](../../../../.atlas/feature-01/Fuentes.md).

El escenario es una reconstrucción de referencia; las fuentes no se presentan como validación de esta implementación ni como equivalencia normativa.
