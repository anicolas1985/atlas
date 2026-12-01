# NetworkPolicy default-deny y RBAC por namespace

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Configuración y baseline](Baseline.md) · [Validación](Validacion.md) · [Modelo de flujos](contrato.json)

> Patrón de referencia propuesto, no validado ni adoptado como arquitectura corporativa. Todos los identificadores, valores, fechas, endpoints y datos son sintéticos. Los contratos son ilustrativos; no equivalen a un wire schema del proveedor.

## Aplicabilidad y decisiones de diseño

Escenario de kubernetes que involucra **ServiceAccount y pod cliente**, **API server y CNI compatible** y **Pod de destino**. El control se ubica donde se puede verificar la decisión antes de que llegue al recurso o proceso protegido. Si el escenario no presenta estos límites, adaptar el patrón sin transferir confianza implícita. La alternativa directa sin este punto de control debe justificar mitigaciones equivalentes y pruebas. Current / Target / GAP corporativos no establecidos.

## Arquitectura y puntos de validación

```mermaid
flowchart LR
 subgraph Z1["Zona de origen"]
 A["ServiceAccount y pod cliente"]
 end
 subgraph Z2["Zona de decisión / validación"]
 B["API server y CNI compatible"]
 P["Política versionada"]
 end
 subgraph Z3["Zona de ejecución o consumo"]
 C["Pod de destino"]
 end
 subgraph Z4["Evidencia segregada"]
 E[("Registro protegido")]
 end
 A -->|"F01: service_account, namespace, verb, resource, dst_port"| B
 P -->|"Parámetros y autoridad"| B
 B -->|"F02: subject, verb, namespace, network_policy"| C
 C -->|"Resultado verificable"| B
 B -->|"F03: decisión o error"| A
 B -->|"F04: evento mínimo"| E
```

Los límites son funcionales; si dos componentes comparten proceso o dominio de confianza, el despliegue debe explicitarlo. No se supone conectividad de red donde existe un procedimiento humano.

## Flujos y detalles de datos

| Flujo | Origen / destino | Interfaz | Campos | Punto de validación |
|---|---|---|---|---|
| F01 | ServiceAccount y pod cliente → API server y CNI compatible | HTTPS API y conexión TCP entre pods | service_account, namespace, verb, resource, dst_port | API server aplica RBAC por recurso; CNI aplica NetworkPolicy según selectores, no sustituye RBAC |
| F02 | API server y CNI compatible → Pod de destino | Decisión de API y tráfico admitido | subject, verb, namespace, network_policy | Destino autentica workload y autoriza aplicación |
| F03 | API server y CNI compatible → ServiceAccount y pod cliente | Respuesta o estado del mismo proceso autorizado | correlation_id, decision, reason_code | Origen correlaciona con solicitud; no interpreta error como autorización. |
| F04 | API server y CNI compatible → Registro protegido | Canal de auditoría autorizado | correlation_id, timestamp, actor_ref, decision, policy_version | Colector valida origen, integridad, minimización y retención. |

Clasificación real por campo a establecer por el dueño; referencias a identidad, recursos y decisiones pueden ser confidenciales. No copiar tokens, claves, payloads sensibles o evidencia completa al log. F01 y F02 son representaciones normalizadas del escenario; la serialización real depende del protocolo o herramienta citada.

### Ejemplo F01
```json
{
  "service_account": "frontend",
  "namespace": "lab",
  "verb": "get",
  "resource": "pods",
  "dst_port": "8443"
}
```

### Ejemplo F02
```json
{
  "subject": "frontend",
  "verb": "get",
  "namespace": "lab",
  "network_policy": "frontend-to-api"
}
```

## Secuencia de validación

```mermaid
sequenceDiagram
 participant A as ServiceAccount y pod cliente
 participant B as API server y CNI compatible
 participant C as Pod de destino
 participant E as Registro protegido
 A->>B: F01 service_account, namespace, verb, resource, dst_port
 B->>B: Verificar datos, autoridad y política
 alt Solicitud autorizada
 B->>C: F02 subject, verb, namespace, network_policy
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
| Pod no seleccionado intenta acceder a backend | Conexión bloqueada; verificar CNI efectivamente aplica políticas |
| Datos o contexto alterados | API server aplica RBAC por recurso; CNI aplica NetworkPolicy según selectores, no sustituye RBAC |
| Ejecución fuera de permiso | Destino autentica workload y autoriza aplicación |
| Pérdida de evidencia | Alertar ausencia de F04; distinguir ausencia de eventos de ausencia de actividad. |

## Ingeniería y configuración

El [baseline](Baseline.md) identifica parámetros y su ubicación; el [contrato](contrato.json) permite inspeccionar flujos y datos. Configurar primero en ambiente autorizado, comprobar alcance y dependencias, validar casos positivos y negativos, registrar cambio y plan de recuperación. No usar los valores sintéticos como política corporativa.

```mermaid
flowchart TD
 I["Entrada de configuración versionada"] --> P["API server y CNI compatible"]
 P --> T["Validación previa a promoción"]
 T -->|V01 y V02 correctos| C["Pod de destino"]
 T -->|Falla| R["Corregir, no promover"]
 R --> T
```

## Operación y fallos

```mermaid
flowchart TD
 E["F04 y verificación de resultado"] --> M{"Control efectivo y evidencia disponible"}
 M -->|Sí| N["Operación dentro del alcance"]
 M -->|No| F["Conexión bloqueada; verificar CNI efectivamente aplica políticas"]
 F --> R["Escalar, corregir y retestar"]
 R --> E
```

Fallo de dependencia: declarar estado degradado; no otorgar autorización ni declarar éxito sin base verificable. La estrategia física de continuidad se acuerda según el impacto del proceso. Responsable operativo, frecuencia y retención deben definirse en la implementación.

## Preguntas regentes

- ¿Cuál es la fuente autoritativa de service_account, namespace, verb, resource, dst_port y qué componente tiene autoridad de decisión?
- ¿Cómo prueba el destino la integridad, el permiso y el alcance de subject, verb, namespace, network_policy?
- ¿Qué valor y qué autoridad justifican rbac, network_default, dns_egress?
- ¿Cómo reproducir el caso negativo y demostrar que no hubo efecto no autorizado?
- ¿Qué dependencia, excepción o degradación cambia el diseño y requiere ADR?

## Validación y evidencia

[Casos V01 a V03](Validacion.md). Ningún caso fue ejecutado. Los resultados de referencia son expectativas y no evidencia operativa.

## Estándares y fundamentos técnicos

- [Basado en documentación técnica Kubernetes](https://kubernetes.io/docs/concepts/security/).
- [NIST SP 800-53 Rev. 5, controles de la capacidad](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final), mapeo candidato en la ficha de ingeniería.
- [Modelo transversal ATLAS](../../../../.atlas/feature-01/README.md).
- [Fuentes y autoridad](../../../../.atlas/feature-01/Fuentes.md).

El escenario es una reconstrucción de referencia; las fuentes no se presentan como validación de esta implementación ni como equivalencia normativa.
