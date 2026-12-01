# Acceso móvil condicionado por postura e integridad

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Configuración y baseline](Baseline.md) · [Validación](Validacion.md) · [Modelo de flujos](contrato.json)

> Patrón de referencia propuesto, no validado ni adoptado como arquitectura corporativa. Todos los identificadores, valores, fechas, endpoints y datos son sintéticos. Los contratos son ilustrativos; no equivalen a un wire schema del proveedor.

## Aplicabilidad y decisiones de diseño

Escenario de dispositivos móviles que involucra **App y dispositivo**, **MDM/servicio de postura** y **Backend de negocio**. El control se ubica donde se puede verificar la decisión antes de que llegue al recurso o proceso protegido. Si el escenario no presenta estos límites, adaptar el patrón sin transferir confianza implícita. La alternativa directa sin este punto de control debe justificar mitigaciones equivalentes y pruebas. Current / Target / GAP corporativos no establecidos.

## Arquitectura y puntos de validación

```mermaid
flowchart LR
 subgraph Z1["Zona de origen"]
 A["App y dispositivo"]
 end
 subgraph Z2["Zona de decisión / validación"]
 B["MDM/servicio de postura"]
 P["Política versionada"]
 end
 subgraph Z3["Zona de ejecución o consumo"]
 C["Backend de negocio"]
 end
 subgraph Z4["Evidencia segregada"]
 E[("Registro protegido")]
 end
 A -->|"F01: device_ref, os_version, compliance, observed_at"| B
 P -->|"Parámetros y autoridad"| B
 B -->|"F02: subject, device_ref, posture_decision, decision_ref"| C
 C -->|"Resultado verificable"| B
 B -->|"F03: decisión o error"| A
 B -->|"F04: evento mínimo"| E
```

Los límites son funcionales; si dos componentes comparten proceso o dominio de confianza, el despliegue debe explicitarlo. No se supone conectividad de red donde existe un procedimiento humano.

## Flujos y detalles de datos

| Flujo | Origen / destino | Interfaz | Campos | Punto de validación |
|---|---|---|---|---|
| F01 | App y dispositivo → MDM/servicio de postura | HTTPS reporte autenticado de postura | device_ref, os_version, compliance, observed_at | Servicio valida atestación cuando disponible, origen y frescura; señales no equivalen a identidad |
| F02 | MDM/servicio de postura → Backend de negocio | HTTPS API con token y decisión | subject, device_ref, posture_decision, decision_ref | Backend valida token, postura confiable y permiso de objeto |
| F03 | MDM/servicio de postura → App y dispositivo | Respuesta o estado del mismo proceso autorizado | correlation_id, decision, reason_code | Origen correlaciona con solicitud; no interpreta error como autorización. |
| F04 | MDM/servicio de postura → Registro protegido | Canal de auditoría autorizado | correlation_id, timestamp, actor_ref, decision, policy_version | Colector valida origen, integridad, minimización y retención. |

Clasificación real por campo a establecer por el dueño; referencias a identidad, recursos y decisiones pueden ser confidenciales. No copiar tokens, claves, payloads sensibles o evidencia completa al log. F01 y F02 son representaciones normalizadas del escenario; la serialización real depende del protocolo o herramienta citada.

### Ejemplo F01
```json
{
  "device_ref": "d-01",
  "os_version": "example",
  "compliance": "pass",
  "observed_at": "2030-01-01T00:00:00Z"
}
```

### Ejemplo F02
```json
{
  "subject": "u-01",
  "device_ref": "d-01",
  "posture_decision": "allow",
  "decision_ref": "P-01"
}
```

## Secuencia de validación

```mermaid
sequenceDiagram
 participant A as App y dispositivo
 participant B as MDM/servicio de postura
 participant C as Backend de negocio
 participant E as Registro protegido
 A->>B: F01 device_ref, os_version, compliance, observed_at
 B->>B: Verificar datos, autoridad y política
 alt Solicitud autorizada
 B->>C: F02 subject, device_ref, posture_decision, decision_ref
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
| Dispositivo presenta postura alterada o vencida | Rechazar o requerir remediación según criticidad |
| Datos o contexto alterados | Servicio valida atestación cuando disponible, origen y frescura; señales no equivalen a identidad |
| Ejecución fuera de permiso | Backend valida token, postura confiable y permiso de objeto |
| Pérdida de evidencia | Alertar ausencia de F04; distinguir ausencia de eventos de ausencia de actividad. |

## Ingeniería y configuración

El [baseline](Baseline.md) identifica parámetros y su ubicación; el [contrato](contrato.json) permite inspeccionar flujos y datos. Configurar primero en ambiente autorizado, comprobar alcance y dependencias, validar casos positivos y negativos, registrar cambio y plan de recuperación. No usar los valores sintéticos como política corporativa.

```mermaid
flowchart TD
 I["Entrada de configuración versionada"] --> P["MDM/servicio de postura"]
 P --> T["Validación previa a promoción"]
 T -->|V01 y V02 correctos| C["Backend de negocio"]
 T -->|Falla| R["Corregir, no promover"]
 R --> T
```

## Operación y fallos

```mermaid
flowchart TD
 E["F04 y verificación de resultado"] --> M{"Control efectivo y evidencia disponible"}
 M -->|Sí| N["Operación dentro del alcance"]
 M -->|No| F["Rechazar o requerir remediación según criticidad"]
 F --> R["Escalar, corregir y retestar"]
 R --> E
```

Fallo de dependencia: declarar estado degradado; no otorgar autorización ni declarar éxito sin base verificable. La estrategia física de continuidad se acuerda según el impacto del proceso. Responsable operativo, frecuencia y retención deben definirse en la implementación.

## Preguntas regentes

- ¿Cuál es la fuente autoritativa de device_ref, os_version, compliance, observed_at y qué componente tiene autoridad de decisión?
- ¿Cómo prueba el destino la integridad, el permiso y el alcance de subject, device_ref, posture_decision, decision_ref?
- ¿Qué valor y qué autoridad justifican os_minimum, root_jailbreak, signal_age?
- ¿Cómo reproducir el caso negativo y demostrar que no hubo efecto no autorizado?
- ¿Qué dependencia, excepción o degradación cambia el diseño y requiere ADR?

## Validación y evidencia

[Casos V01 a V03](Validacion.md). Ningún caso fue ejecutado. Los resultados de referencia son expectativas y no evidencia operativa.

## Estándares y fundamentos técnicos

- [Basado en estándar OWASP MASVS](https://mas.owasp.org/).
- [NIST SP 800-53 Rev. 5, controles de la capacidad](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final), mapeo candidato en la ficha de ingeniería.
- [Modelo transversal ATLAS](../../../../.atlas/feature-01/README.md).
- [Fuentes y autoridad](../../../../.atlas/feature-01/Fuentes.md).

El escenario es una reconstrucción de referencia; las fuentes no se presentan como validación de esta implementación ni como equivalencia normativa.
