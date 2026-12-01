# Descubrimiento pasivo y asignación de propietario

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Configuración y baseline](Baseline.md) · [Validación](Validacion.md) · [Modelo de flujos](contrato.json)

> Patrón de referencia propuesto, no validado ni adoptado como arquitectura corporativa. Todos los identificadores, valores, fechas, endpoints y datos son sintéticos. Los contratos son ilustrativos; no equivalen a un wire schema del proveedor.

## Aplicabilidad y decisiones de diseño

Escenario de attack surface management que involucra **Inventario DNS y certificados**, **Correlador de exposición** y **Dueño de activo**. El control se ubica donde se puede verificar la decisión antes de que llegue al recurso o proceso protegido. Si el escenario no presenta estos límites, adaptar el patrón sin transferir confianza implícita. La alternativa directa sin este punto de control debe justificar mitigaciones equivalentes y pruebas. Current / Target / GAP corporativos no establecidos.

## Arquitectura y puntos de validación

```mermaid
flowchart LR
 subgraph Z1["Zona de origen"]
 A["Inventario DNS y certificados"]
 end
 subgraph Z2["Zona de decisión / validación"]
 B["Correlador de exposición"]
 P["Política versionada"]
 end
 subgraph Z3["Zona de ejecución o consumo"]
 C["Dueño de activo"]
 end
 subgraph Z4["Evidencia segregada"]
 E[("Registro protegido")]
 end
 A -->|"F01: hostname, cert_ref, asset_ref, observed_at"| B
 P -->|"Parámetros y autoridad"| B
 B -->|"F02: exposure_id, hostname, owner_status, verification"| C
 C -->|"Resultado verificable"| B
 B -->|"F03: decisión o error"| A
 B -->|"F04: evento mínimo"| E
```

Los límites son funcionales; si dos componentes comparten proceso o dominio de confianza, el despliegue debe explicitarlo. No se supone conectividad de red donde existe un procedimiento humano.

## Flujos y detalles de datos

| Flujo | Origen / destino | Interfaz | Campos | Punto de validación |
|---|---|---|---|---|
| F01 | Inventario DNS y certificados → Correlador de exposición | Fuentes pasivas autorizadas | hostname, cert_ref, asset_ref, observed_at | Analista verifica propiedad y alcance; no ejecuta pruebas activas sobre tercero incierto |
| F02 | Correlador de exposición → Dueño de activo | Hallazgo de activo | exposure_id, hostname, owner_status, verification | Dueño confirma activo y remediación por proceso autorizado |
| F03 | Correlador de exposición → Inventario DNS y certificados | Respuesta o estado del mismo proceso autorizado | correlation_id, decision, reason_code | Origen correlaciona con solicitud; no interpreta error como autorización. |
| F04 | Correlador de exposición → Registro protegido | Canal de auditoría autorizado | correlation_id, timestamp, actor_ref, decision, policy_version | Colector valida origen, integridad, minimización y retención. |

Clasificación real por campo a establecer por el dueño; referencias a identidad, recursos y decisiones pueden ser confidenciales. No copiar tokens, claves, payloads sensibles o evidencia completa al log. F01 y F02 son representaciones normalizadas del escenario; la serialización real depende del protocolo o herramienta citada.

### Ejemplo F01
```json
{
  "hostname": "lab.example.invalid",
  "cert_ref": "C-01",
  "asset_ref": "unknown",
  "observed_at": "2030-01-01"
}
```

### Ejemplo F02
```json
{
  "exposure_id": "X-01",
  "hostname": "lab.example.invalid",
  "owner_status": "unassigned",
  "verification": "passive"
}
```

## Secuencia de validación

```mermaid
sequenceDiagram
 participant A as Inventario DNS y certificados
 participant B as Correlador de exposición
 participant C as Dueño de activo
 participant E as Registro protegido
 A->>B: F01 hostname, cert_ref, asset_ref, observed_at
 B->>B: Verificar datos, autoridad y política
 alt Solicitud autorizada
 B->>C: F02 exposure_id, hostname, owner_status, verification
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
| Dominio observado no pertenece a organización | Excluir de pruebas activas y registrar incertidumbre |
| Datos o contexto alterados | Analista verifica propiedad y alcance; no ejecuta pruebas activas sobre tercero incierto |
| Ejecución fuera de permiso | Dueño confirma activo y remediación por proceso autorizado |
| Pérdida de evidencia | Alertar ausencia de F04; distinguir ausencia de eventos de ausencia de actividad. |

## Ingeniería y configuración

El [baseline](Baseline.md) identifica parámetros y su ubicación; el [contrato](contrato.json) permite inspeccionar flujos y datos. Configurar primero en ambiente autorizado, comprobar alcance y dependencias, validar casos positivos y negativos, registrar cambio y plan de recuperación. No usar los valores sintéticos como política corporativa.

```mermaid
flowchart TD
 I["Entrada de configuración versionada"] --> P["Correlador de exposición"]
 P --> T["Validación previa a promoción"]
 T -->|V01 y V02 correctos| C["Dueño de activo"]
 T -->|Falla| R["Corregir, no promover"]
 R --> T
```

## Operación y fallos

```mermaid
flowchart TD
 E["F04 y verificación de resultado"] --> M{"Control efectivo y evidencia disponible"}
 M -->|Sí| N["Operación dentro del alcance"]
 M -->|No| F["Excluir de pruebas activas y registrar incertidumbre"]
 F --> R["Escalar, corregir y retestar"]
 R --> E
```

Fallo de dependencia: declarar estado degradado; no otorgar autorización ni declarar éxito sin base verificable. La estrategia física de continuidad se acuerda según el impacto del proceso. Responsable operativo, frecuencia y retención deben definirse en la implementación.

## Preguntas regentes

- ¿Cuál es la fuente autoritativa de hostname, cert_ref, asset_ref, observed_at y qué componente tiene autoridad de decisión?
- ¿Cómo prueba el destino la integridad, el permiso y el alcance de exposure_id, hostname, owner_status, verification?
- ¿Qué valor y qué autoridad justifican active_scan, ownership_check, scope?
- ¿Cómo reproducir el caso negativo y demostrar que no hubo efecto no autorizado?
- ¿Qué dependencia, excepción o degradación cambia el diseño y requiere ADR?

## Validación y evidencia

[Casos V01 a V03](Validacion.md). Ningún caso fue ejecutado. Los resultados de referencia son expectativas y no evidencia operativa.

## Estándares y fundamentos técnicos

- [Basado en marco CIS Controls](https://www.cisecurity.org/controls/v8-1).
- [NIST SP 800-53 Rev. 5, controles de la capacidad](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final), mapeo candidato en la ficha de ingeniería.
- [Modelo transversal ATLAS](../../../../.atlas/feature-01/README.md).
- [Fuentes y autoridad](../../../../.atlas/feature-01/Fuentes.md).

El escenario es una reconstrucción de referencia; las fuentes no se presentan como validación de esta implementación ni como equivalencia normativa.
