# Simulación autorizada y reporte seguro

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md)

> **Borrador estructural, generado automáticamente.** Los flujos, parámetros y casos provienen del contrato original del patrón (`contrato.json`) sin análisis experto. Lo marcado «pendiente de análisis» (relato, modelo de amenazas STRIDE, rangos recomendados, riesgos de la parametría y marcos aplicables) **no se ha elaborado** y no debe leerse como análisis. Todos los identificadores, valores y datos son sintéticos; nada fue ejecutado.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Borrador estructural; propuesto, ejemplo sintético, no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Identificador | `PAT-02-SIMULACION-AUTORIZADA-Y-REPORTE-SEGURO` (capacidad `CAP-02-CONCIENTIZACION`) |
| Última revisión | 2026-12-03, generado automáticamente sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |

## Aplicabilidad

Escenario de concientización que involucra **Plataforma de formación**, **Canal de reporte** y **Gestor de aprendizaje**. El control se ubica donde se puede verificar la decisión antes de que llegue al recurso o proceso protegido. Si el escenario no presenta estos límites, adaptar el patrón sin transferir confianza implícita. La alternativa directa sin este punto de control debe justificar mitigaciones equivalentes y pruebas. Current / Target / GAP corporativos no establecidos.

## Arquitectura

Zonas y flujos derivados automáticamente del contrato original. El relato del problema y la idea de diseño están **pendientes de análisis**.

<!-- atlas:arquitectura -->
**1. Los flujos del patrón**

Zonas y flechas derivadas automáticamente del contrato original; revisarlas antes de confiar en los límites de confianza.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph ZBOR["Origen<br/>&nbsp;"]
  N1["Plataforma de formación"]
 end
 subgraph ZIDE["Validación y decisión<br/>&nbsp;"]
  N2["Canal de reporte"]
 end
 N1 -->|"F01 · Correo de ejercicio y reporte inter…"| N2
 N2 -->|"F03 · response or workflow status through…"| N1
 style ZBOR fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style ZIDE fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Plataforma de formación → Canal de reporte | Correo de ejercicio y reporte interno | exercise_id, recipient_ref, template_id, event | pendiente: la clasifica el dueño del dato | Plataforma valida destinatarios autorizados y no pide contraseñas; canal etiqueta ejercicio |
| F03 | Canal de reporte → Plataforma de formación | response or workflow status through authenticated channel | correlation_id, decision, reason_code | pendiente: la clasifica el dueño del dato | origin checks correlation and handles failure without retrying unauthorized action |

**2. Qué queda registrado**

El evento mínimo que cruza hacia el registro protegido.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph ZIDE["Validación y decisión<br/>&nbsp;"]
  N2["Canal de reporte"]
 end
 subgraph ZOBS["Evidencia segregada<br/>&nbsp;"]
  N3[("Gestor de aprendizaje")]
  N4[("Registro protegido")]
 end
 N2 -.->|"F02 · Registro agregado de aprendizaje"| N3
 N2 -.->|"F04 · approved audit channel"| N4
 style ZIDE fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style ZOBS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#d97706,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Canal de reporte → Gestor de aprendizaje | Registro agregado de aprendizaje | exercise_id, reported, elapsed_seconds, cohort | pendiente: la clasifica el dueño del dato | Analista separa identidades de agregados y restringe acceso |
| F04 | Canal de reporte → Registro protegido | approved audit channel | correlation_id, timestamp, actor_ref, decision, policy_version | pendiente: la clasifica el dueño del dato | verify identity, integrity, minimization and retention |

_Zonas: 🟧 Borde · 🟦 Identidad · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

```mermaid
sequenceDiagram
 participant A as Plataforma de formación
 participant B as Canal de reporte
 participant C as Gestor de aprendizaje
 participant E as Registro protegido
 A->>B: F01 exercise_id, recipient_ref, template_id, event
 B->>B: Verificar datos, autoridad y política
 alt Solicitud autorizada
 B->>C: F02 exercise_id, reported, elapsed_seconds, cohort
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
| Persona reporta mensaje simulado | Confirmar recepción y medir reporte sin capturar credenciales |
| Datos o contexto alterados | Plataforma valida destinatarios autorizados y no pide contraseñas; canal etiqueta ejercicio |
| Ejecución fuera de permiso | Analista separa identidades de agregados y restringe acceso |
| Pérdida de evidencia | Alertar ausencia de F04; distinguir ausencia de eventos de ausencia de actividad. |

## Detalle de interfaces y datos

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Plataforma de formación → Canal de reporte | Correo de ejercicio y reporte interno | exercise_id, recipient_ref, template_id, event | pendiente: la clasifica el dueño del dato | Plataforma valida destinatarios autorizados y no pide contraseñas; canal etiqueta ejercicio |
| F02 | Canal de reporte → Gestor de aprendizaje | Registro agregado de aprendizaje | exercise_id, reported, elapsed_seconds, cohort | pendiente: la clasifica el dueño del dato | Analista separa identidades de agregados y restringe acceso |
| F03 | Canal de reporte → Plataforma de formación | response or workflow status through authenticated channel | correlation_id, decision, reason_code | pendiente: la clasifica el dueño del dato | origin checks correlation and handles failure without retrying unauthorized action |
| F04 | Canal de reporte → Registro protegido | approved audit channel | correlation_id, timestamp, actor_ref, decision, policy_version | pendiente: la clasifica el dueño del dato | verify identity, integrity, minimization and retention |
<!-- /atlas:interfaces -->

### Ejemplo F01
```json
{
  "exercise_id": "X-001",
  "recipient_ref": "p-001",
  "template_id": "t-01",
  "event": "reported"
}
```

### Ejemplo F02
```json
{
  "exercise_id": "X-001",
  "reported": "true",
  "elapsed_seconds": "120",
  "cohort": "team-a"
}
```

## Baseline y configuración

La configuración está en [config.yaml](config.yaml) y refleja los valores propuestos en el contrato original. No hay rango recomendado ni fundamento por parámetro todavía.

### Parametría

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| scope | `approved-cohort` | Canal de reporte | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | — |
| credential_collection | `disabled` | Canal de reporte | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | — |
| retention | `purpose-defined` | Canal de reporte | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | — |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

**Pendiente de análisis:** qué se abre si cada valor queda demasiado laxo y qué se rompe si queda demasiado estricto, y el marco de referencia de cada uno.

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Canal de reporte | [Configuración propuesta](config.yaml) | [V01 · F01 de ejemplo con datos, autoridad y c…](Validacion.md#v01)<br>[V02 · Persona reporta mensaje simulado](Validacion.md#v02)<br>[V03 · Indisponibilidad simulada de dependenci…](Validacion.md#v03) |
| Gestor de aprendizaje | [Configuración propuesta](config.yaml) | [V01 · F01 de ejemplo con datos, autoridad y c…](Validacion.md#v01)<br>[V02 · Persona reporta mensaje simulado](Validacion.md#v02)<br>[V03 · Indisponibilidad simulada de dependenci…](Validacion.md#v03) |
<!-- /atlas:ingenieria -->

### Integración y responsabilidades

- **Origen:** Plataforma valida destinatarios autorizados y no pide contraseñas; canal etiqueta ejercicio
- **Destino:** Analista separa identidades de agregados y restringe acceso
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Confirmar recepción y medir reporte sin capturar credenciales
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
 M -->|No| F["Confirmar recepción y medir reporte sin capturar credenciales"]
 F --> R["Escalar, corregir y retestar"]
 R --> E
```

Fallo de dependencia: declarar estado degradado; no otorgar autorización ni declarar éxito sin base verificable. La estrategia física de continuidad se acuerda según el impacto del proceso. Responsable operativo, frecuencia y retención deben definirse en la implementación.

## Preguntas regentes

- ¿Cuál es la fuente autoritativa de exercise_id, recipient_ref, template_id, event y qué componente tiene autoridad de decisión?
- ¿Cómo prueba el destino la integridad, el permiso y el alcance de exercise_id, reported, elapsed_seconds, cohort?
- ¿Qué valor y qué autoridad justifican scope, credential_collection, retention?
- ¿Cómo reproducir el caso negativo y demostrar que no hubo efecto no autorizado?
- ¿Qué dependencia, excepción o degradación cambia el diseño y requiere ADR?

## Riesgo residual y límites

- **Borrador:** sin análisis experto de amenazas, rangos ni riesgos de la parametría; no usar para decidir.
- **Valores:** los parámetros son los del contrato original, criterio a resolver por el dueño; ninguna prueba se ejecutó.
- **Referencias:** las listadas abajo son las del contrato original; no están contrastadas con su texto fuente.

## Estándares y fundamentos técnicos

- [Basado en marco CIS Controls](https://www.cisecurity.org/controls/v8-1).
- [NIST SP 800-53 Rev. 5, controles de la capacidad](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final), mapeo candidato en la ficha de ingeniería.
- [Modelo transversal ATLAS](../../../../.atlas/feature-01/README.md).
- [Fuentes y autoridad](../../../../.atlas/feature-01/Fuentes.md).

El escenario es una reconstrucción de referencia; las fuentes no se presentan como validación de esta implementación ni como equivalencia normativa.
