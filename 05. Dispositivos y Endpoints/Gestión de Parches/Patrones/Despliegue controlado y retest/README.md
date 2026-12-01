# Despliegue controlado y retest

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Configuración y baseline](Baseline.md) · [Validación](Validacion.md) · [Modelo de flujos](contrato.json)

> Patrón de referencia propuesto, no validado ni adoptado como arquitectura corporativa. Todos los identificadores, valores, fechas, endpoints y datos son sintéticos. Los contratos son ilustrativos; no equivalen a un wire schema del proveedor.

## Aplicabilidad y decisiones de diseño

Escenario de gestión de parches que involucra **Inventario y boletines**, **Orquestador de parcheo** y **Grupo de hosts**. El control se ubica donde se puede verificar la decisión antes de que llegue al recurso o proceso protegido. Si el escenario no presenta estos límites, adaptar el patrón sin transferir confianza implícita. La alternativa directa sin este punto de control debe justificar mitigaciones equivalentes y pruebas. Current / Target / GAP corporativos no establecidos.

## Arquitectura y puntos de validación

```mermaid
flowchart LR
 subgraph Z1["Zona de origen"]
 A["Inventario y boletines"]
 end
 subgraph Z2["Zona de decisión / validación"]
 B["Orquestador de parcheo"]
 P["Política versionada"]
 end
 subgraph Z3["Zona de ejecución o consumo"]
 C["Grupo de hosts"]
 end
 subgraph Z4["Evidencia segregada"]
 E[("Registro protegido")]
 end
 A -->|"F01: asset_id, package, installed_version, target_version, change_id"| B
 P -->|"Parámetros y autoridad"| B
 B -->|"F02: asset_id, observed_version, healthcheck, reboot_required"| C
 C -->|"Resultado verificable"| B
 B -->|"F03: decisión o error"| A
 B -->|"F04: evento mínimo"| E
```

Los límites son funcionales; si dos componentes comparten proceso o dominio de confianza, el despliegue debe explicitarlo. No se supone conectividad de red donde existe un procedimiento humano.

## Flujos y detalles de datos

| Flujo | Origen / destino | Interfaz | Campos | Punto de validación |
|---|---|---|---|---|
| F01 | Inventario y boletines → Orquestador de parcheo | Registro de actualización firmado por proveedor | asset_id, package, installed_version, target_version, change_id | Orquestador verifica origen, aplicabilidad, dependencia y autorización |
| F02 | Orquestador de parcheo → Grupo de hosts | Gestión de paquetes y verificación | asset_id, observed_version, healthcheck, reboot_required | Validador confirma versión efectiva y salud; no cerrar solo por envío de tarea |
| F03 | Orquestador de parcheo → Inventario y boletines | Respuesta o estado del mismo proceso autorizado | correlation_id, decision, reason_code | Origen correlaciona con solicitud; no interpreta error como autorización. |
| F04 | Orquestador de parcheo → Registro protegido | Canal de auditoría autorizado | correlation_id, timestamp, actor_ref, decision, policy_version | Colector valida origen, integridad, minimización y retención. |

Clasificación real por campo a establecer por el dueño; referencias a identidad, recursos y decisiones pueden ser confidenciales. No copiar tokens, claves, payloads sensibles o evidencia completa al log. F01 y F02 son representaciones normalizadas del escenario; la serialización real depende del protocolo o herramienta citada.

### Ejemplo F01
```json
{
  "asset_id": "h-01",
  "package": "example",
  "installed_version": "1.0",
  "target_version": "1.1",
  "change_id": "CHG-01"
}
```

### Ejemplo F02
```json
{
  "asset_id": "h-01",
  "observed_version": "1.1",
  "healthcheck": "pass",
  "reboot_required": "false"
}
```

## Secuencia de validación

```mermaid
sequenceDiagram
 participant A as Inventario y boletines
 participant B as Orquestador de parcheo
 participant C as Grupo de hosts
 participant E as Registro protegido
 A->>B: F01 asset_id, package, installed_version, target_version, change_id
 B->>B: Verificar datos, autoridad y política
 alt Solicitud autorizada
 B->>C: F02 asset_id, observed_version, healthcheck, reboot_required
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
| Parche rompe healthcheck en grupo de prueba | Detener expansión, rollback autorizado y retest |
| Datos o contexto alterados | Orquestador verifica origen, aplicabilidad, dependencia y autorización |
| Ejecución fuera de permiso | Validador confirma versión efectiva y salud; no cerrar solo por envío de tarea |
| Pérdida de evidencia | Alertar ausencia de F04; distinguir ausencia de eventos de ausencia de actividad. |

## Ingeniería y configuración

El [baseline](Baseline.md) identifica parámetros y su ubicación; el [contrato](contrato.json) permite inspeccionar flujos y datos. Configurar primero en ambiente autorizado, comprobar alcance y dependencias, validar casos positivos y negativos, registrar cambio y plan de recuperación. No usar los valores sintéticos como política corporativa.

```mermaid
flowchart TD
 I["Entrada de configuración versionada"] --> P["Orquestador de parcheo"]
 P --> T["Validación previa a promoción"]
 T -->|V01 y V02 correctos| C["Grupo de hosts"]
 T -->|Falla| R["Corregir, no promover"]
 R --> T
```

## Operación y fallos

```mermaid
flowchart TD
 E["F04 y verificación de resultado"] --> M{"Control efectivo y evidencia disponible"}
 M -->|Sí| N["Operación dentro del alcance"]
 M -->|No| F["Detener expansión, rollback autorizado y retest"]
 F --> R["Escalar, corregir y retestar"]
 R --> E
```

Fallo de dependencia: declarar estado degradado; no otorgar autorización ni declarar éxito sin base verificable. La estrategia física de continuidad se acuerda según el impacto del proceso. Responsable operativo, frecuencia y retención deben definirse en la implementación.

## Preguntas regentes

- ¿Cuál es la fuente autoritativa de asset_id, package, installed_version, target_version, change_id y qué componente tiene autoridad de decisión?
- ¿Cómo prueba el destino la integridad, el permiso y el alcance de asset_id, observed_version, healthcheck, reboot_required?
- ¿Qué valor y qué autoridad justifican deployment_ring, rollback, sla?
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
