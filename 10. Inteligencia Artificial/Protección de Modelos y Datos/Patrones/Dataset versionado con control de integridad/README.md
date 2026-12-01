# Dataset versionado con control de integridad

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Configuración y baseline](Baseline.md) · [Validación](Validacion.md) · [Modelo de flujos](contrato.json)

> Patrón de referencia propuesto, no validado ni adoptado como arquitectura corporativa. Todos los identificadores, valores, fechas, endpoints y datos son sintéticos. Los contratos son ilustrativos; no equivalen a un wire schema del proveedor.

## Aplicabilidad y decisiones de diseño

Escenario de protección de modelos y datos que involucra **Dueño de datos**, **Pipeline de preparación** y **Entrenamiento o inferencia**. El control se ubica donde se puede verificar la decisión antes de que llegue al recurso o proceso protegido. Si el escenario no presenta estos límites, adaptar el patrón sin transferir confianza implícita. La alternativa directa sin este punto de control debe justificar mitigaciones equivalentes y pruebas. Current / Target / GAP corporativos no establecidos.

## Arquitectura y puntos de validación

```mermaid
flowchart LR
 subgraph Z1["Zona de origen"]
 A["Dueño de datos"]
 end
 subgraph Z2["Zona de decisión / validación"]
 B["Pipeline de preparación"]
 P["Política versionada"]
 end
 subgraph Z3["Zona de ejecución o consumo"]
 C["Entrenamiento o inferencia"]
 end
 subgraph Z4["Evidencia segregada"]
 E[("Registro protegido")]
 end
 A -->|"F01: dataset_id, version, digest, purpose, classification"| B
 P -->|"Parámetros y autoridad"| B
 B -->|"F02: dataset_ref, run_id, model_ref, digest"| C
 C -->|"Resultado verificable"| B
 B -->|"F03: decisión o error"| A
 B -->|"F04: evento mínimo"| E
```

Los límites son funcionales; si dos componentes comparten proceso o dominio de confianza, el despliegue debe explicitarlo. No se supone conectividad de red donde existe un procedimiento humano.

## Flujos y detalles de datos

| Flujo | Origen / destino | Interfaz | Campos | Punto de validación |
|---|---|---|---|---|
| F01 | Dueño de datos → Pipeline de preparación | Manifiesto de dataset y lectura autorizada | dataset_id, version, digest, purpose, classification | Pipeline comprueba autorización, integridad, procedencia, minimización y esquema |
| F02 | Pipeline de preparación → Entrenamiento o inferencia | Dataset aprobado y versión de ejecución | dataset_ref, run_id, model_ref, digest | Entrenamiento verifica versión exacta; consumidor limita acceso y monitorea usos |
| F03 | Pipeline de preparación → Dueño de datos | Respuesta o estado del mismo proceso autorizado | correlation_id, decision, reason_code | Origen correlaciona con solicitud; no interpreta error como autorización. |
| F04 | Pipeline de preparación → Registro protegido | Canal de auditoría autorizado | correlation_id, timestamp, actor_ref, decision, policy_version | Colector valida origen, integridad, minimización y retención. |

Clasificación real por campo a establecer por el dueño; referencias a identidad, recursos y decisiones pueden ser confidenciales. No copiar tokens, claves, payloads sensibles o evidencia completa al log. F01 y F02 son representaciones normalizadas del escenario; la serialización real depende del protocolo o herramienta citada.

### Ejemplo F01
```json
{
  "dataset_id": "DS-01",
  "version": "v1",
  "digest": "sha256:example",
  "purpose": "training",
  "classification": "internal"
}
```

### Ejemplo F02
```json
{
  "dataset_ref": "DS-01@v1",
  "run_id": "RUN-01",
  "model_ref": "M-01",
  "digest": "sha256:example"
}
```

## Secuencia de validación

```mermaid
sequenceDiagram
 participant A as Dueño de datos
 participant B as Pipeline de preparación
 participant C as Entrenamiento o inferencia
 participant E as Registro protegido
 A->>B: F01 dataset_id, version, digest, purpose, classification
 B->>B: Verificar datos, autoridad y política
 alt Solicitud autorizada
 B->>C: F02 dataset_ref, run_id, model_ref, digest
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
| Dataset alterado después de aprobación | Detener antes de entrenamiento; investigar |
| Datos o contexto alterados | Pipeline comprueba autorización, integridad, procedencia, minimización y esquema |
| Ejecución fuera de permiso | Entrenamiento verifica versión exacta; consumidor limita acceso y monitorea usos |
| Pérdida de evidencia | Alertar ausencia de F04; distinguir ausencia de eventos de ausencia de actividad. |

## Ingeniería y configuración

El [baseline](Baseline.md) identifica parámetros y su ubicación; el [contrato](contrato.json) permite inspeccionar flujos y datos. Configurar primero en ambiente autorizado, comprobar alcance y dependencias, validar casos positivos y negativos, registrar cambio y plan de recuperación. No usar los valores sintéticos como política corporativa.

```mermaid
flowchart TD
 I["Entrada de configuración versionada"] --> P["Pipeline de preparación"]
 P --> T["Validación previa a promoción"]
 T -->|V01 y V02 correctos| C["Entrenamiento o inferencia"]
 T -->|Falla| R["Corregir, no promover"]
 R --> T
```

## Operación y fallos

```mermaid
flowchart TD
 E["F04 y verificación de resultado"] --> M{"Control efectivo y evidencia disponible"}
 M -->|Sí| N["Operación dentro del alcance"]
 M -->|No| F["Detener antes de entrenamiento; investigar"]
 F --> R["Escalar, corregir y retestar"]
 R --> E
```

Fallo de dependencia: declarar estado degradado; no otorgar autorización ni declarar éxito sin base verificable. La estrategia física de continuidad se acuerda según el impacto del proceso. Responsable operativo, frecuencia y retención deben definirse en la implementación.

## Preguntas regentes

- ¿Cuál es la fuente autoritativa de dataset_id, version, digest, purpose, classification y qué componente tiene autoridad de decisión?
- ¿Cómo prueba el destino la integridad, el permiso y el alcance de dataset_ref, run_id, model_ref, digest?
- ¿Qué valor y qué autoridad justifican dataset_acl, version_pin, retention?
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
