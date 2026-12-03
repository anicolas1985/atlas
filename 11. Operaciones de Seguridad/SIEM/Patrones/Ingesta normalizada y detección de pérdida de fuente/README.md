# Ingesta normalizada y detección de pérdida de fuente

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md)

> **Borrador estructural, generado automáticamente.** Los flujos, parámetros y casos provienen del contrato original del patrón (`contrato.json`) sin análisis experto. Lo marcado «pendiente de análisis» (relato, modelo de amenazas STRIDE, rangos recomendados, riesgos de la parametría y marcos aplicables) **no se ha elaborado** y no debe leerse como análisis. Todos los identificadores, valores y datos son sintéticos; nada fue ejecutado.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Borrador estructural; propuesto, ejemplo sintético, no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Identificador | `PAT-11-INGESTA-NORMALIZADA-Y-DETECCION-DE-PERDIDA-DE-FUENTE` (capacidad `CAP-11-SIEM`) |
| Última revisión | 2026-12-03, generado automáticamente sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |

## Aplicabilidad

Escenario de siem que involucra **Agente de logs**, **Colector y normalizador** y **Motor SIEM**. El control se ubica donde se puede verificar la decisión antes de que llegue al recurso o proceso protegido. Si el escenario no presenta estos límites, adaptar el patrón sin transferir confianza implícita. La alternativa directa sin este punto de control debe justificar mitigaciones equivalentes y pruebas. Current / Target / GAP corporativos no establecidos.

## Arquitectura

Zonas y flujos derivados automáticamente del contrato original. El relato del problema y la idea de diseño están **pendientes de análisis**.

<!-- atlas:arquitectura -->
**1. Los flujos del patrón**

Zonas y flechas derivadas automáticamente del contrato original; revisarlas antes de confiar en los límites de confianza.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph ZIDE["Validación y decisión<br/>&nbsp;"]
  N2["Colector y normalizador"]
  N3["Motor SIEM"]
 end
 subgraph ZOBS["Evidencia segregada<br/>&nbsp;"]
  N1[("Agente de logs")]
 end
 N1 -->|"F01 · Syslog TLS o HTTPS según fuente"| N2
 N2 -->|"F02 · Evento normalizado"| N3
 style ZIDE fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style ZOBS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Agente de logs → Colector y normalizador | Syslog TLS o HTTPS según fuente | event_id, source_id, event_time, action, src_ref | pendiente: la clasifica el dueño del dato | Colector autentica origen, valida esquema y reloj; normalizador conserva referencia original protegida |
| F02 | Colector y normalizador → Motor SIEM | Evento normalizado | event_id, event_type, ingest_time, source_id | pendiente: la clasifica el dueño del dato | SIEM comprueba cobertura, latencia y duplicados; genera alerta por fuente ausente |

**2. Qué queda registrado**

El evento mínimo que cruza hacia el registro protegido.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph ZIDE["Validación y decisión<br/>&nbsp;"]
  N2["Colector y normalizador"]
 end
 subgraph ZOBS["Evidencia segregada<br/>&nbsp;"]
  N1[("Agente de logs")]
  N4[("Registro protegido")]
 end
 N2 -.->|"F03 · response or workflow status through…"| N1
 N2 -.->|"F04 · approved audit channel"| N4
 style ZIDE fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style ZOBS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#d97706,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F03 | Colector y normalizador → Agente de logs | response or workflow status through authenticated channel | correlation_id, decision, reason_code | pendiente: la clasifica el dueño del dato | origin checks correlation and handles failure without retrying unauthorized action |
| F04 | Colector y normalizador → Registro protegido | approved audit channel | correlation_id, timestamp, actor_ref, decision, policy_version | pendiente: la clasifica el dueño del dato | verify identity, integrity, minimization and retention |

_Zonas: 🟦 Identidad · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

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

## Modelo de amenazas

**Pendiente de análisis:** el modelo STRIDE por flujo, con su trazabilidad a parámetros y casos, no se ha elaborado para este patrón. Escenarios de amenaza y defensa que ya traía el contrato original:

| Escenario | Control y resultado |
|---|---|
| Detener envío de fuente de laboratorio | Detectar pérdida dentro del objetivo definido; no inferir ausencia de amenazas |
| Datos o contexto alterados | Colector autentica origen, valida esquema y reloj; normalizador conserva referencia original protegida |
| Ejecución fuera de permiso | SIEM comprueba cobertura, latencia y duplicados; genera alerta por fuente ausente |
| Pérdida de evidencia | Alertar ausencia de F04; distinguir ausencia de eventos de ausencia de actividad. |

## Detalle de interfaces y datos

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Agente de logs → Colector y normalizador | Syslog TLS o HTTPS según fuente | event_id, source_id, event_time, action, src_ref | pendiente: la clasifica el dueño del dato | Colector autentica origen, valida esquema y reloj; normalizador conserva referencia original protegida |
| F02 | Colector y normalizador → Motor SIEM | Evento normalizado | event_id, event_type, ingest_time, source_id | pendiente: la clasifica el dueño del dato | SIEM comprueba cobertura, latencia y duplicados; genera alerta por fuente ausente |
| F03 | Colector y normalizador → Agente de logs | response or workflow status through authenticated channel | correlation_id, decision, reason_code | pendiente: la clasifica el dueño del dato | origin checks correlation and handles failure without retrying unauthorized action |
| F04 | Colector y normalizador → Registro protegido | approved audit channel | correlation_id, timestamp, actor_ref, decision, policy_version | pendiente: la clasifica el dueño del dato | verify identity, integrity, minimization and retention |
<!-- /atlas:interfaces -->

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

## Baseline y configuración

La configuración está en [config.yaml](config.yaml) y refleja los valores propuestos en el contrato original. No hay rango recomendado ni fundamento por parámetro todavía.

### Parametría

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| source_heartbeat | `contextual` | Colector y normalizador | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | — |
| raw_retention | `approved` | Colector y normalizador | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | — |
| token_fields | `excluded` | Colector y normalizador | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | — |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

**Pendiente de análisis:** qué se abre si cada valor queda demasiado laxo y qué se rompe si queda demasiado estricto, y el marco de referencia de cada uno.

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Colector y normalizador | [Configuración propuesta](config.yaml) | [V01 · F01 de ejemplo con datos, autoridad y c…](Validacion.md#v01)<br>[V02 · Detener envío de fuente de laboratorio](Validacion.md#v02)<br>[V03 · Indisponibilidad simulada de dependenci…](Validacion.md#v03) |
| Motor SIEM | [Configuración propuesta](config.yaml) | [V01 · F01 de ejemplo con datos, autoridad y c…](Validacion.md#v01)<br>[V02 · Detener envío de fuente de laboratorio](Validacion.md#v02)<br>[V03 · Indisponibilidad simulada de dependenci…](Validacion.md#v03) |
<!-- /atlas:ingenieria -->

### Integración y responsabilidades

- **Origen:** Colector autentica origen, valida esquema y reloj; normalizador conserva referencia original protegida
- **Destino:** SIEM comprueba cobertura, latencia y duplicados; genera alerta por fuente ausente
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Detectar pérdida dentro del objetivo definido; no inferir ausencia de amenazas
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Verifica que `config.yaml` mantenga el valor propuesto de cada parámetro y la coherencia entre parámetros, casos y flujos. No es una regla recomendada. | Ejecutado: pasa; los controles de rango y de riesgo se omiten hasta completar el análisis. |

```bash
python3 -m pytest pruebas/test_politica.py -v
```

## Operación y escenarios de fallo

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

## Riesgo residual y límites

- **Borrador:** sin análisis experto de amenazas, rangos ni riesgos de la parametría; no usar para decidir.
- **Valores:** los parámetros son los del contrato original, criterio a resolver por el dueño; ninguna prueba se ejecutó.
- **Referencias:** las listadas abajo son las del contrato original; no están contrastadas con su texto fuente.

## Estándares y fundamentos técnicos

- [Basado en catálogo NIST SP 800-53 Rev. 5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final).
- [NIST SP 800-53 Rev. 5, controles de la capacidad](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final), mapeo candidato en la ficha de ingeniería.
- [Modelo transversal ATLAS](../../../../.atlas/feature-01/README.md).
- [Fuentes y autoridad](../../../../.atlas/feature-01/Fuentes.md).

El escenario es una reconstrucción de referencia; las fuentes no se presentan como validación de esta implementación ni como equivalencia normativa.
