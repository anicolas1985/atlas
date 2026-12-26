# Evaluación basada en resultados observables

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. El nivel de madurez de una capacidad se asigna con evidencia de diseño, implantación y resultado operativo, por un evaluador independiente con una rúbrica versionada y una muestra que no elige el evaluado; el nivel no supera lo que demuestra la capa más débil, lo aprueba un revisor distinto, vence y solo se reevalúa con evidencia nueva. Lo que no se demuestra se declara no demostrado.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-23, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Rúbrica versionada, evaluador independiente, evidencias por capa, muestra declarada y brechas registradas |
| Alcance ampliado (versión 0.2) | Integridad y capa de cada evidencia, evidencia sensible por referencia, independencia del evaluador, muestra que elige el evaluador y no cambia, nivel limitado por la capa más débil, autenticación del declarante y del revisor, revisor distinto del evaluador, impugnación solo con evidencia nueva, nivel con evidencia citada, brechas con dueño y plazo, vigencia del nivel, aprobación de las versiones de la rúbrica, respuesta mínima, nueve campos del evento y registro sin ediciones |
| Fuera de alcance | Mejoras técnicas específicas de cada capacidad |
| Fuera de alcance ampliado (versión 0.2) | El contenido de la rúbrica y los niveles de un modelo de madurez concreto (CMMI, C2M2, SAMM u otro), el cálculo de métricas de cobertura y su denominador, el plan de cierre de las brechas, la política de decisiones delegadas y el sistema real de evaluación, evidencias, directorio y comité |

## Aplicabilidad

**Úsalo cuando:** las evaluaciones de madurez se basan en lo que se dice que se hace, no en evidencia de que realmente se hace.

**No lo uses (o adáptalo) cuando:** no existe una capacidad ni registros que evaluar.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** El dueño de una capacidad afirma que la gestión de vulnerabilidades está en nivel cuatro y presenta un diagrama de proceso. Nadie verifica si se corrige algo. Cuando una auditoría externa pide muestras, no hay evidencia de que el proceso opere.

**La idea.** El dueño presenta su afirmación con evidencias separadas por capa y con su huella. Un evaluador independiente del equipo, con una rúbrica versionada que solo publica el comité y una muestra que elige él mismo, no sube el nivel por encima de lo que demuestra la capa más débil, y lo que no se pueda demostrar se registra como brecha con dueño y plazo y no como cumplido. Un revisor distinto aprueba el nivel; el dueño solo consigue una reevaluación con evidencia nueva, el nivel vence y cada decisión deja un evento con su aprobador que nadie edita.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El dueño declara y aporta evidencia**

El dueño afirma un nivel y entrega evidencia separada en diseño, implantación y resultado operativo; la evidencia se guarda con su huella y la sensible por referencia.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph DUE["Dueño de la capacidad<br/>&nbsp;"]
  A["👤 Dueño de capacidad<br/>afirma y aporta evidencia"]
 end
 subgraph EVA["Evaluación independiente<br/>&nbsp;"]
  B["🛡 Evaluador independiente<br/>rúbrica, muestra, evidencias"]
  EV[("📎 Evidencias protegidas<br/>diseño · implantación · operación")]
 end
 A -->|"F05 · subir evidencias"| EV
 A -->|"F01 · autoevaluación"| B
 style DUE fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style EVA fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Dueño de capacidad → Evidencias protegidas | Carga de evidencia | evidence_ref, capa, período | 🔒 interno | Se separan diseño, implantación y resultado; la evidencia lleva su huella y la sensible se guarda por referencia. |
| F01 | Dueño de capacidad → Evaluador independiente | Cuestionario y evidencias protegidas | capability_id, claim, evidence_ref, period | 🔒 interno | El evaluador distingue diseño, implantación y resultado operativo. |

**2. El evaluador independiente califica**

Con una rúbrica versionada que solo publica el comité y una muestra que elige el evaluador, este distingue lo demostrado de lo afirmado y no sube el nivel por encima de lo que demuestra la capa más débil.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph DUE["Dueño de la capacidad<br/>&nbsp;"]
  A["👤 Dueño de capacidad<br/>afirma y aporta evidencia"]
 end
 subgraph EVA["Evaluación independiente<br/>&nbsp;"]
  B["🛡 Evaluador independiente<br/>rúbrica, muestra, evidencias"]
  RUB[/"📐 Rúbrica versionada"/]
  MUE{{"🎯 Muestra y período declarados"}}
  GOB["👥 Comité de madurez<br/>aprueba las versiones de la rúbrica"]
 end
 B -->|"F06 · aplicar rúbrica de la versión"| RUB
 B -->|"F07 · fijar muestra y período"| MUE
 GOB -->|"F09 · publicar una versión de la rúbrica"| RUB
 B -->|"F03 · resultado"| A
 style DUE fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style EVA fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Evaluador independiente → Rúbrica versionada | Lectura de rúbrica | rubric_version, criterios | 🔒 interno | Se rechaza una evaluación sin versión |
| F07 | Evaluador independiente → Muestra y período declarados | Definición de muestra | alcance, período, criterio | 🔒 interno | La muestra se declara antes de evaluar y no cambia una vez iniciada la evaluación. |
| F09 | Comité de madurez → Rúbrica versionada | Alta de versión de rúbrica | rubric_version, contenido, emisor_ref | 🔒 interno | Solo el comité publica una versión, y una versión publicada no se reescribe. |
| F03 | Evaluador independiente → Dueño de capacidad | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Las brechas quedan registradas**

Lo no demostrado se registra como brecha con dueño y plazo; no se asume cumplido. Cada decisión deja un evento que nadie edita.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph EVA["Evaluación independiente<br/>&nbsp;"]
  B["🛡 Evaluador independiente<br/>rúbrica, muestra, evidencias"]
 end
 subgraph REG["Resultados<br/>&nbsp;"]
  C[("⚙ Registro de brechas<br/>brechas con dueño")]
  L[("🗄 Registro protegido")]
 end
 B -->|"F02 · calificación"| C
 B -.->|"F04 · decisión y correlación"| L
 style EVA fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style REG fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Evaluador independiente → Registro de brechas | Ficha de madurez | assessment_id, level, gap_ref, evidence_refs, rubric_version | 🔒 interno | El revisor confirma la evidencia y la rúbrica versionada. |
| F04 | Evaluador independiente → Registro protegido | Canal de auditoría aprobado | timestamp, correlation_id, subject_ref, decisión, reason_code, policy_version, operation, object_ref, approver_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |

**4. Se aprueba el nivel, se impugna y vence**

Un revisor distinto del evaluador aprueba el nivel; el dueño solo consigue una reevaluación con evidencia nueva, y el nivel aprobado vence y vuelve a evaluarse.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph DUE["Dueño de la capacidad<br/>&nbsp;"]
  A["👤 Dueño de capacidad<br/>afirma y aporta evidencia"]
 end
 subgraph EVA["Evaluación independiente<br/>&nbsp;"]
  REV["✅ Revisor y aprobador del nivel<br/>distinto del evaluador"]
 end
 subgraph REG["Resultados<br/>&nbsp;"]
  C[("⚙ Registro de brechas<br/>brechas con dueño")]
  VIG{{"⏱ Vigencia del nivel"}}
 end
 REV -->|"F08 · aprobar el nivel"| C
 A -->|"F10 · impugnar el resultado"| REV
 C -->|"F11 · programar la reevaluación"| VIG
 style DUE fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style EVA fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style REG fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Revisor y aprobador del nivel → Registro de brechas | Aprobación del nivel | assessment_id, revisor_ref, decisión | 🔒 interno | El revisor entra con una sesión, es distinto del evaluador y no integra el equipo de la capacidad. |
| F10 | Dueño de capacidad → Revisor y aprobador del nivel | Solicitud de reevaluación | assessment_id, evidence_ref nueva, nivel pedido | 🔒 interno | La impugnación se acepta solo con evidencia nueva y abre una reevaluación; no cambia el nivel. |
| F11 | Registro de brechas → Vigencia del nivel | Evento programado | assessment_id, vigencia | 🔒 interno | Todo nivel aprobado tiene una vigencia; vencida, el nivel deja de figurar como aprobado. |

_Zonas: 🟥 Zona no confiable · 🟨 Gobierno y decisión · 🟪 Datos. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F11 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Dueño de capacidad<br/>afirma y aporta evidencia
 participant n_B as 🛡 Evaluador independiente<br/>rúbrica, muestra, evidencias
 participant n_EV as 📎 Evidencias protegidas<br/>diseño · implantación · operación
 participant n_RUB as 📐 Rúbrica versionada
 participant n_MUE as 🎯 Muestra y período declarados
 participant n_REV as ✅ Revisor y aprobador del nivel<br/>distinto del evaluador
 participant n_GOB as 👥 Comité de madurez<br/>aprueba las versiones de la rúbrica
 participant n_C as ⚙ Registro de brechas<br/>brechas con dueño
 participant n_L as 🗄 Registro protegido
 participant n_VIG as ⏱ Vigencia del nivel
 rect rgb(224,242,254)
 Note over n_A,n_EV: 1. El dueño declara y aporta evidencia
 n_A->>n_EV: F05 · subir evidencias
 n_A->>n_B: F01 · autoevaluación
 end
 rect rgb(236,253,245)
 Note over n_A,n_GOB: 2. El evaluador independiente califica
 n_B->>n_RUB: F06 · aplicar rúbrica de la versión
 n_B->>n_MUE: F07 · fijar muestra y período
 n_GOB->>n_RUB: F09 · publicar una versión de la rúbrica
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Las brechas quedan registradas
 n_B->>n_C: F02 · calificación
 n_B-->>n_L: F04 · decisión y correlación
 end
 rect rgb(245,243,255)
 Note over n_A,n_VIG: 4. Se aprueba el nivel, se impugna y vence
 n_REV->>n_C: F08 · aprobar el nivel
 n_A->>n_REV: F10 · impugnar el resultado
 n_C->>n_VIG: F11 · programar la reevaluación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una evaluación

El dueño de la capacidad sube su evidencia al almacén, separada en diseño, implantación y operación, con el período al que corresponde; el almacén guarda la huella y rechaza reemplazar una evidencia ya subida con otro contenido, y la evidencia sensible queda por referencia (F05). Después envía su autoevaluación con una sesión autenticada (F01). El evaluador, que no integra el equipo de la capacidad, aplica una versión registrada de la rúbrica (F06), elige y fija la muestra antes de empezar (F07) y califica: el nivel no pasa de lo que demuestra la capa más débil, lo no demostrado queda como brecha con dueño y plazo y la ficha cita la evidencia y la rúbrica (F02). Solo el comité publica una versión de la rúbrica y una versión publicada no se reescribe (F09).

Un revisor distinto del evaluador y del equipo de la capacidad aprueba el nivel con una sesión autenticada (F08). El dueño recibe el identificador, la decisión y un código de motivo (F03); si discrepa, solo consigue una reevaluación si aporta evidencia nueva (F10). El nivel aprobado vence y vuelve a evaluarse (F11). Cada decisión deja un evento con su aprobador, sin credenciales ni tokens, que el registro no admite editar (F04).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Afirmar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Evidencia no presentada = no demostrado"]:::ctl
  c1_2["Declarante autenticado"]:::ctl
  c1_3["Integridad de la evidencia"]:::ctl
  c1_4["Evidencia separada por capa"]:::ctl
  c1_5["Evidencia sensible por referencia"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3 ~~~ c1_4 ~~~ c1_5
 end
 subgraph S2["2 · Verificar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Muestra declarada"]:::ctl
  c2_2["Muestra fuera del control del evaluado"]:::ctl
  c2_3["Independencia del evaluador"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3
 end
 subgraph S3["3 · Calificar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Rúbrica versionada"]:::ctl
  c3_2["Aprobación de cambios de rúbrica"]:::ctl
  c3_3["Nivel limitado por la evidencia más débil"]:::ctl
  c3_4["Nivel con evidencia citada"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3 ~~~ c3_4
 end
 subgraph S4["4 · Registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Brecha con dueño y plazo"]:::ctl
  c4_2["Datos excluidos del registro"]:::ctl
  c4_3["Campos del evento de decisión"]:::ctl
  c4_4["Registro de decisiones sin edición"]:::ctl
  c4_5["Respuesta mínima al evaluado"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3 ~~~ c4_4 ~~~ c4_5
 end
 subgraph S5["5 · Aprobar y reevaluar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Revisor distinto del evaluador"]:::ctl
  c5_2["Aprobador autenticado"]:::ctl
  c5_3["Cambio de nivel solo con evidencia nueva"]:::ctl
  c5_4["Vigencia del nivel"]:::ctl
  sp5 ~~~ c5_1 ~~~ c5_2 ~~~ c5_3 ~~~ c5_4
 end
 S1 --> S2 --> S3 --> S4 --> S5
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S5 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c1_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c1_5 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v21" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v17" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c3_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v20" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v18" "Abrir en el repositorio" _blank
 click c4_5 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v19" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c5_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v16" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Solo hay un diagrama y se declara cumplimiento"]:::amen
  g1_2["Muestra elegida para favorecer"]:::amen
  g1_3["Se cambia la rúbrica para obtener un mejor resultado"]:::amen
  g1_4["El mismo equipo se califica a sí mismo"]:::amen
  g1_5["Se reemplaza o se retoca una evidencia después de subirla"]:::amen
  g1_6["La evidencia no declara su capa"]:::amen
  g1_7["El nivel supera lo que demuestra la evidencia más débil"]:::amen
  g1_8["El dueño propone la muestra que le conviene"]:::amen
  g1_9["Alguien afirma un nivel en nombre de otro dueño"]:::amen
  g1_10["Quien calificó aprueba su propio resultado"]:::amen
  g1_11["Alguien se hace pasar por el revisor"]:::amen
  g1_12["El nivel se negocia por presión y no por evidencia"]:::amen
  g1_13["El nivel no cita su evidencia ni su rúbrica"]:::amen
  g1_14["La brecha queda sin dueño ni plazo"]:::amen
  g1_15["Un nivel vencido sigue publicado como actual"]:::amen
  g1_16["Alguien que no es el comité cambia la rúbrica"]:::amen
  g1_17["Se edita o se borra un nivel emitido"]:::amen
  g1_18["La respuesta revela la muestra o el criterio"]:::amen
  g1_19["No se sabe quién aprobó un nivel ni por qué"]:::amen
  g1_20["El almacén guarda copias de evidencia sensible"]:::amen
  g1_21["El registro guarda credenciales o tokens"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14 ~~~ g1_15 ~~~ g1_16 ~~~ g1_17 ~~~ g1_18 ~~~ g1_19 ~~~ g1_20 ~~~ g1_21
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-55 v1 y CSF 2.0 con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CA-2"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · CA-2(1)"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · PM-6"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CA-5"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · SI-7"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · IA-2"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · AU-9"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · AU-10"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_14["NIST SP 800-55 v1 · tipos de medida, muestreo y calidad de datos"]:::fund
  g2_15["NIST CSF 2.0 · GV.OV-03 e ID.IM-01"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14 ~~~ g2_15
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v15" "Abrir en el repositorio" _blank
 click g1_15 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v16" "Abrir en el repositorio" _blank
 click g1_16 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v17" "Abrir en el repositorio" _blank
 click g1_17 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v18" "Abrir en el repositorio" _blank
 click g1_18 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v19" "Abrir en el repositorio" _blank
 click g1_19 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v20" "Abrir en el repositorio" _blank
 click g1_20 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v21" "Abrir en el repositorio" _blank
 click g1_21 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_15 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Afirmar** — _¿Qué se dice que se hace?_<br>Si falla: declaraciones sin base.
- **2 · Verificar** — _¿Hay evidencia de operación?_<br>Si falla: solo diagramas.
- **3 · Calificar** — _¿Con qué rúbrica?_<br>Si falla: resultados no comparables.
- **4 · Registrar** — _¿Qué brecha queda?_<br>Si falla: brechas sin dueño.
- **5 · Aprobar y reevaluar** — _¿Quién aprueba y hasta cuándo vale?_<br>Si falla: niveles que se aprueban solos o no vencen.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Afirmar | Evidencia no presentada = no demostrado | [Validacion.md#v03](Validacion.md#v03) |
|  | Declarante autenticado | [Validacion.md#v10](Validacion.md#v10) |
|  | Integridad de la evidencia | [Validacion.md#v05](Validacion.md#v05) |
|  | Evidencia separada por capa | [Validacion.md#v06](Validacion.md#v06) |
|  | Evidencia sensible por referencia | [Validacion.md#v21](Validacion.md#v21) |
| 2 · Verificar | Muestra declarada | [Validacion.md#v02](Validacion.md#v02) |
|  | Muestra fuera del control del evaluado | [Validacion.md#v09](Validacion.md#v09) |
|  | Independencia del evaluador | [Validacion.md#v08](Validacion.md#v08) |
| 3 · Calificar | Rúbrica versionada | [Validacion.md#v01](Validacion.md#v01) |
|  | Aprobación de cambios de rúbrica | [Validacion.md#v17](Validacion.md#v17) |
|  | Nivel limitado por la evidencia más débil | [Validacion.md#v07](Validacion.md#v07) |
|  | Nivel con evidencia citada | [Validacion.md#v14](Validacion.md#v14) |
| 4 · Registrar | Brecha con dueño y plazo | [Validacion.md#v15](Validacion.md#v15) |
|  | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
|  | Campos del evento de decisión | [Validacion.md#v20](Validacion.md#v20) |
|  | Registro de decisiones sin edición | [Validacion.md#v18](Validacion.md#v18) |
|  | Respuesta mínima al evaluado | [Validacion.md#v19](Validacion.md#v19) |
| 5 · Aprobar y reevaluar | Revisor distinto del evaluador | [Validacion.md#v11](Validacion.md#v11) |
|  | Aprobador autenticado | [Validacion.md#v12](Validacion.md#v12) |
|  | Cambio de nivel solo con evidencia nueva | [Validacion.md#v13](Validacion.md#v13) |
|  | Vigencia del nivel | [Validacion.md#v16](Validacion.md#v16) |

**Riesgos cubiertos:** [Solo hay un diagrama y se declara cumplimiento](Validacion.md#v03) · [Muestra elegida para favorecer](Validacion.md#v02) · [Se cambia la rúbrica para obtener un mejor resultado](Validacion.md#v01) · [El mismo equipo se califica a sí mismo](Validacion.md#v08) · [Se reemplaza o se retoca una evidencia después de subirla](Validacion.md#v05) · [La evidencia no declara su capa](Validacion.md#v06) · [El nivel supera lo que demuestra la evidencia más débil](Validacion.md#v07) · [El dueño propone la muestra que le conviene](Validacion.md#v09) · [Alguien afirma un nivel en nombre de otro dueño](Validacion.md#v10) · [Quien calificó aprueba su propio resultado](Validacion.md#v11) · [Alguien se hace pasar por el revisor](Validacion.md#v12) · [El nivel se negocia por presión y no por evidencia](Validacion.md#v13) · [El nivel no cita su evidencia ni su rúbrica](Validacion.md#v14) · [La brecha queda sin dueño ni plazo](Validacion.md#v15) · [Un nivel vencido sigue publicado como actual](Validacion.md#v16) · [Alguien que no es el comité cambia la rúbrica](Validacion.md#v17) · [Se edita o se borra un nivel emitido](Validacion.md#v18) · [La respuesta revela la muestra o el criterio](Validacion.md#v19) · [No se sabe quién aprobó un nivel ni por qué](Validacion.md#v20) · [El almacén guarda copias de evidencia sensible](Validacion.md#v21) · [El registro guarda credenciales o tokens](Validacion.md#v04)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-55 v1 y CSF 2.0 con su texto):** [NIST SP 800-53 Rev.5 · CA-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-2(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PM-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-55 v1 · tipos de medida, muestreo y calidad de datos](README.md#estándares-y-fundamentos-técnicos) · [NIST CSF 2.0 · GV.OV-03 e ID.IM-01](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | T · Manipulación | Se reemplaza o se retoca una evidencia después de subirla | Huella al subir y rechazo del reemplazo | Integridad de la evidencia | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F05 | T · Manipulación | La capa o el período de la evidencia se declaran a conveniencia, o no se declaran | Capa obligatoria | Evidencia separada por capa | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F05 | I · Divulgación de información | La evidencia contiene credenciales o datos personales y el almacén guarda una copia | El almacén guarda la referencia y la huella | Evidencia sensible por referencia | [V21](Validacion.md#v21) | escrito en parte, no ejecutado |
| F01 | R · Repudio | Solo hay un diagrama y se declara cumplimiento | Evidencia de operación obligatoria | Evidencia no presentada = no demostrado | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Muestra elegida para favorecer | Muestra declarada | Muestra declarada | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | El dueño propone los sistemas que mejor operan y deja fuera los débiles | La muestra la elige el evaluador | Muestra fuera del control del evaluado | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Alguien afirma un nivel en nombre del dueño de otra capacidad | Sesión autenticada del declarante | Declarante autenticado | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F07 | T · Manipulación | La muestra se cambia a mitad de la evaluación, después de ver resultados parciales | Muestra fija desde que empieza la evaluación | Muestra declarada | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F09 | E · Elevación de privilegios | Alguien que no es el comité publica o modifica la rúbrica | Solo el comité de madurez publica versiones | Aprobación de cambios de rúbrica | [V17](Validacion.md#v17) | escrito en parte, no ejecutado |
| F09 | T · Manipulación | La rúbrica cambia sin cambiar de versión y las evaluaciones dejan de ser comparables | Una versión publicada no se reescribe | Aprobación de cambios de rúbrica | [V17](Validacion.md#v17) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | Se cambia la rúbrica para obtener un mejor resultado | Rúbrica versionada | Rúbrica versionada | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | El mismo equipo se califica a sí mismo | Evaluador independiente del equipo del dueño | Independencia del evaluador | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | El nivel asignado supera lo que demuestra la capa de evidencia más débil | El nivel no pasa de lo que demuestra la capa más débil | Nivel limitado por la evidencia más débil | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F02 | R · Repudio | El nivel no cita qué evidencia ni qué rúbrica lo sostienen y no se puede reconstruir | La ficha cita la evidencia y la versión de la rúbrica | Nivel con evidencia citada | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F02 | R · Repudio | La brecha queda sin dueño ni plazo y nadie la cierra | Dueño y plazo obligatorios por brecha | Brecha con dueño y plazo | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F08 | E · Elevación de privilegios | Quien calificó, o alguien del equipo evaluado, aprueba el nivel | El revisor es distinto del evaluador y del equipo del dueño | Revisor distinto del evaluador | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F08 | S · Suplantación | Alguien se hace pasar por el revisor y aprueba un nivel | Sesión autenticada del revisor | Aprobador autenticado | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F10 | T · Manipulación | El nivel se negocia por presión del dueño y no por evidencia | Solo evidencia nueva abre una reevaluación | Cambio de nivel solo con evidencia nueva | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F10 | R · Repudio | No queda registrado quién pidió el cambio de nivel ni por qué | Evento correlacionado por cada impugnación | Campos del evento de decisión | [V20](Validacion.md#v20) | escrito en parte, no ejecutado |
| F11 | E · Elevación de privilegios | Un nivel vencido sigue publicado como actual y se usa para decidir | Al vencer, el nivel pasa a reevaluación | Vigencia del nivel | [V16](Validacion.md#v16) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación, qué muestra se revisó o qué criterio decidió | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al evaluado | [V19](Validacion.md#v19) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó, quién la aprobó y por qué | Evento correlacionado por decisión, con los nueve campos y el aprobador | Campos del evento de decisión | [V20](Validacion.md#v20) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | T · Manipulación | Se edita o se borra un nivel después de emitido | El registro solo admite anexar eventos | Registro de decisiones sin edición | [V18](Validacion.md#v18) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio.** Se analizan diez de los once flujos. Son administrativos F02 (asignar el nivel de madurez y sus brechas), F08 (aprobar el nivel), F09 (publicar una versión de la rúbrica), F10 (impugnar el resultado) y F11 (programar la reevaluación). Cruzan el límite de confianza del dueño de la capacidad, que se modela como zona no confiable porque afirma lo que le conviene, F05 (donde el dueño sube la evidencia), F01 y F03. F07 fija la muestra, de la que depende lo que se revisa. F04 es el registro de decisiones, con identidades. F06 va como `sin_stride`.

**Etiquetas STRIDE.** Las filas de F05 sobre el reemplazo de la evidencia y sobre la capa declarada a conveniencia son manipulación: cambian lo que la evaluación toma por demostrado. La de F01 sobre la muestra que propone el dueño es manipulación; la de suplantación (S) trata de quien afirma un nivel en nombre de otro. La de F02 sobre el equipo que se califica a sí mismo es elevación de privilegios (quien no debe, califica), y la de F08 sobre el evaluador que aprueba su resultado también. La de F11 sobre el nivel vencido que sigue publicado es elevación de privilegios: un resultado sobrevive a su fecha. Las dos de F09 son elevación de privilegios (quien no es el comité publica) y manipulación (la rúbrica cambia sin cambiar de versión). Las filas de F02, F04 y F10 sobre lo que no se puede reconstruir son repudio. La de F03 y la de F05 sobre la evidencia sensible copiada son divulgación.

**Filas reasignadas y nuevas.** La fila de F02 «El mismo equipo se califica a sí mismo» citaba «Rúbrica versionada» (V01), que no sostiene la independencia: ahora cita «Independencia del evaluador» (V08). La de F03 y la primera de F04 citaban «Datos excluidos del registro» (V04) para una respuesta con detalle y para la falta de evidencia de la decisión: ahora citan «Respuesta mínima al evaluado» (V19) y «Campos del evento de decisión» (V20); V04 conserva las credenciales y los tokens. «Se cambia la rúbrica para obtener un mejor resultado» pasó de F02 a estar también en F09, donde se publica la rúbrica; en F02 se conserva. La fila de F01 sobre la muestra elegida para favorecer y la de «Solo hay un diagrama» se conservan con V02 y V03. Son nuevas las demás filas de F05, F01, F07, F09, F02, F08, F10, F11 y F04.

### Flujos sin análisis STRIDE

**F06 (Evaluador independiente → Rúbrica versionada, «aplicar rúbrica de la versión»).** La lectura viaja entre dos componentes de la misma zona («Evaluación independiente»): no cruza un límite de confianza, no lleva secretos ni datos sensibles y no es una operación administrativa. Lo que importa de esta lectura, que la evaluación indique una versión registrada, se prueba donde llega la evaluación, en F01 (V01), y quién cambia la rúbrica se analiza en F09 (V17). **Riesgo residual:** una versión publicada con un error de contenido se aplica tal cual hasta que el comité publique otra; ningún caso prueba la calidad real de los criterios de la rúbrica.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Dueño de capacidad → Evidencias protegidas | Carga de evidencia | evidence_ref, capa, período | 🔒 interno | Se separan diseño, implantación y resultado; la evidencia lleva su huella y la sensible se guarda por referencia. |
| F01 | Dueño de capacidad → Evaluador independiente | Cuestionario y evidencias protegidas | capability_id, claim, evidence_ref, period | 🔒 interno | El evaluador distingue diseño, implantación y resultado operativo. |
| F06 | Evaluador independiente → Rúbrica versionada | Lectura de rúbrica | rubric_version, criterios | 🔒 interno | Se rechaza una evaluación sin versión |
| F07 | Evaluador independiente → Muestra y período declarados | Definición de muestra | alcance, período, criterio | 🔒 interno | La muestra se declara antes de evaluar y no cambia una vez iniciada la evaluación. |
| F09 | Comité de madurez → Rúbrica versionada | Alta de versión de rúbrica | rubric_version, contenido, emisor_ref | 🔒 interno | Solo el comité publica una versión, y una versión publicada no se reescribe. |
| F02 | Evaluador independiente → Registro de brechas | Ficha de madurez | assessment_id, level, gap_ref, evidence_refs, rubric_version | 🔒 interno | El revisor confirma la evidencia y la rúbrica versionada. |
| F08 | Revisor y aprobador del nivel → Registro de brechas | Aprobación del nivel | assessment_id, revisor_ref, decisión | 🔒 interno | El revisor entra con una sesión, es distinto del evaluador y no integra el equipo de la capacidad. |
| F10 | Dueño de capacidad → Revisor y aprobador del nivel | Solicitud de reevaluación | assessment_id, evidence_ref nueva, nivel pedido | 🔒 interno | La impugnación se acepta solo con evidencia nueva y abre una reevaluación; no cambia el nivel. |
| F11 | Registro de brechas → Vigencia del nivel | Evento programado | assessment_id, vigencia | 🔒 interno | Todo nivel aprobado tiene una vigencia; vencida, el nivel deja de figurar como aprobado. |
| F03 | Evaluador independiente → Dueño de capacidad | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Evaluador independiente → Registro protegido | Canal de auditoría aprobado | timestamp, correlation_id, subject_ref, decisión, reason_code, policy_version, operation, object_ref, approver_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"capability_id": "CAP-01", "claim": "nivel 3", "evidence_ref": "EV-01", "capa": "operación", "period": "2030-Q1", "assessment_id": "AS-01", "level": 2, "rubric_version": "R-1", "evidence_refs": ["EV-01"], "gap_ref": "GAP-01", "gap_owner": "<rol>", "gap_due_days": 90}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos (365 días de vigencia de un nivel aprobado y su tope de 730 en las pruebas) son hipótesis de laboratorio, no política corporativa. Los niveles del ejemplo (diseñado, implantado, operativo) son los del simulador y no los de un modelo de madurez publicado.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Rúbrica versionada | `versionada` | Evaluador independiente | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-2: el plan de evaluación describe el alcance, los procedimientos y los roles, y lo revisa y aprueba el oficial autorizador o su representante antes de evaluar. Cobertura parcial: no habla de versionar los criterios (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-55 v1](https://csrc.nist.gov/pubs/sp/800/55/v1/final) · apartado 3.2: las mediciones deben ser consistentes entre evaluadores y entornos y repetibles bajo condiciones idénticas, lo que permite comparar en el tiempo. Cobertura parcial: no habla de una rúbrica versionada (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Muestra declarada | `declarada` | Evaluador independiente | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-2: el plan de evaluación incluye el alcance (controles, procedimientos, entorno, equipo y roles) y se aprueba antes de evaluar. Cobertura parcial: no menciona muestras (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-55 v1](https://csrc.nist.gov/pubs/sp/800/55/v1/final) · apartado 2.1: el muestreo se usa cuando no hay observación continua; el aleatorio da a cada elemento la misma probabilidad y el estratificado puede dar resultados sesgados. Cobertura parcial: no dice cuándo debe declararse la muestra (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Evidencia no presentada = no demostrado | `no demostrado` | Registro de brechas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-2: evaluar hasta qué punto los controles están implementados correctamente, operan como se pretende y producen el resultado deseado. Cobertura parcial: no dice cómo calificar lo que no tiene evidencia (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-5: documentar las acciones de corrección previstas para las debilidades o deficiencias que deja la evaluación de los controles. Cobertura parcial: trata de lo que se hace después de la evaluación (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué evento ocurrió, cuándo, dónde, su fuente, su resultado y la identidad asociada; la guía pide considerar los riesgos de privacidad de lo que se registra. Cobertura parcial: no dice qué excluir (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Integridad de la evidencia | `huella al subir, sin reemplazo` | Evidencias protegidas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7: emplear herramientas de verificación de integridad para detectar cambios no autorizados en la información y definir qué hacer al detectarlos. Cobertura parcial: trata de software, firmware e información del sistema y no de la evidencia de una evaluación (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-55 v1](https://csrc.nist.gov/pubs/sp/800/55/v1/final) · apartado 3.1.4: tener un proceso de validación que revise la integridad, la exactitud y la estructura de los datos antes de analizarlos. Cobertura parcial: habla de los datos de las mediciones (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Evidencia separada por capa | `diseño, implantación y operación` | Evidencias protegidas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-2: evaluar si los controles están implementados correctamente, operan como se pretende y producen el resultado deseado: tres preguntas que el patrón lee como diseño, implantación y operación. Cobertura parcial: el control no pide separar la evidencia por capa (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-55 v1](https://csrc.nist.gov/pubs/sp/800/55/v1/final) · apartado 3.3: las medidas de implementación muestran el avance de los controles y las de eficacia evalúan qué tan bien funcionan y si logran los resultados buscados. Cobertura parcial: no habla de niveles de madurez (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-6: desarrollar, monitorear e informar medidas de desempeño; la guía las define como métricas basadas en resultados que miden la eficacia o la eficiencia de los programas y los controles. Cobertura parcial: no habla de evidencia por capa (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Nivel limitado por la evidencia más débil | `máximo lo que demuestra la capa más débil` | Evaluador independiente | [NIST SP 800-55 v1](https://csrc.nist.gov/pubs/sp/800/55/v1/final) · apartado 3.3.1: las medidas de implementación son un registro de lo que existe y no se retiran; una vez completas, el programa amplía el énfasis a la eficacia, la eficiencia y el impacto. Cobertura parcial: describe un avance por tipos de medida y no un tope para un nivel (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-2: evaluar si los controles operan como se pretende y producen el resultado deseado, no solo si están implementados. Cobertura parcial: no fija un tope por capa (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Independencia del evaluador | `independiente del equipo del dueño` | Evaluador independiente | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-2(1): emplear evaluadores o equipos independientes; la guía define la imparcialidad como no tener conflictos de interés reales ni percibidos, no evaluar el propio trabajo y no actuar como gerente ni como defensor de la organización evaluada, y deja al oficial autorizador decidir el nivel de independencia. Cobertura parcial: trata de sistemas y no de capacidades (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-2: seleccionar el evaluador o el equipo adecuado; la guía pide que los resultados se obtengan con el nivel adecuado de independencia del evaluador (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Muestra fuera del control del evaluado | `la elige el evaluador` | Evaluador independiente | [NIST SP 800-55 v1](https://csrc.nist.gov/pubs/sp/800/55/v1/final) · apartado 2.1: el muestreo aleatorio da a cada elemento la misma probabilidad de elegirse para obtener una representación sin sesgo, y el estratificado puede dar resultados sesgados. Cobertura parcial: no dice quién elige la muestra (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-2(1): la imparcialidad exige no tener conflictos de interés respecto de la gestión del sistema evaluado ni de la determinación de la eficacia del control. Cobertura parcial: no menciona la elección de la muestra (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Declarante autenticado | `obligatorio` | Evaluador independiente | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-2: identificar y autenticar de forma única a los usuarios de la organización y asociar esa identificación con los procesos que actúan en su nombre. Cobertura parcial: el control trata del acceso a sistemas; la sesión del declarante es la aplicación del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-10: aportar evidencia irrefutable de que una persona realizó una acción; la guía incluye crear información entre las acciones que cubre. Cobertura parcial: no menciona las afirmaciones de madurez (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Revisor distinto del evaluador | `distinto del evaluador y del equipo del dueño` | Revisor y aprobador del nivel | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: dividir las funciones entre personas o roles distintos para reducir el riesgo de abuso de privilegios sin colusión. Cobertura parcial: el control trata del acceso a sistemas y no de la aprobación de resultados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-2(1): la guía excluye que los evaluadores evalúen su propio trabajo. Cobertura parcial: trata del evaluador y no de quien aprueba su resultado (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Aprobador autenticado | `obligatorio` | Revisor y aprobador del nivel | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-2: identificar y autenticar de forma única a los usuarios de la organización y asociar esa identificación con los procesos que actúan en su nombre. Cobertura parcial: el control trata del acceso a sistemas; la sesión del revisor es la aplicación del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema. Cobertura parcial: no menciona la aprobación de niveles (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
| Cambio de nivel solo con evidencia nueva | `solo con evidencia nueva` | Revisor y aprobador del nivel | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-2(1): la guía pide que los evaluadores no se coloquen en posición de defensa de la organización evaluada y que sean libres de conflictos de interés en la determinación de la eficacia. Cobertura parcial: no habla de las impugnaciones del dueño (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-55 v1](https://csrc.nist.gov/pubs/sp/800/55/v1/final) · apartado 3.2: la consistencia exige que las mediciones sean independientes de las personas que las realizan y repetibles bajo condiciones idénticas. Cobertura parcial: no trata de la negociación de un resultado (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
| Nivel con evidencia citada | `evidencia y rúbrica citadas` | Registro de brechas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-2: producir un informe de evaluación con los resultados; la guía pide detalle suficiente para determinar su exactitud e integridad. Cobertura parcial: no fija qué datos lleva cada ficha (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-55 v1](https://csrc.nist.gov/pubs/sp/800/55/v1/final) · apartado 3.1.1: la documentación de una medida incluye la evidencia de implementación que sirve para calcularla y validarla, y una referencia temporal de cuándo se tomó. Cobertura parcial: trata de medidas y no de niveles de madurez (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V14 |
| Brecha con dueño y plazo | `dueño y plazo` | Registro de brechas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-5: desarrollar un plan de acciones y hitos que documente las acciones previstas para corregir las debilidades que deja la evaluación y actualizarlo con los hallazgos de las evaluaciones. Cobertura parcial: el texto leído no exige dueño ni plazo por brecha (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST CSF 2.0](https://www.nist.gov/cyberframework) · ID.IM-01: se identifican mejoras a partir de las evaluaciones. Cobertura parcial: no dice quién responde por cada mejora (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V15 |
| Vigencia del nivel | `365 días como máximo` | Registro de brechas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-2: la guía pide que los resultados sean actuales y relevantes para determinar la eficacia del control, y permite reutilizarlos mientras sigan siendo válidos. Cobertura parcial: no fija un plazo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-55 v1](https://csrc.nist.gov/pubs/sp/800/55/v1/final) · apartado 3.1.1: la referencia temporal de una medida permite identificar datos vencidos o inválidos. Cobertura parcial: no fija un plazo (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST CSF 2.0](https://www.nist.gov/cyberframework) · GV.OV-03: se evalúa y revisa el desempeño de la gestión de riesgos de ciberseguridad de la organización para hacer los ajustes necesarios. Cobertura parcial: no fija una frecuencia (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V16 |
| Aprobación de cambios de rúbrica | `solo el comité; versión inmutable` | Comité de madurez | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-2: el plan de evaluación, con su alcance y sus procedimientos, lo revisa y aprueba el oficial autorizador o su representante antes de evaluar. Cobertura parcial: no trata de aprobar los criterios de una rúbrica (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-55 v1](https://csrc.nist.gov/pubs/sp/800/55/v1/final) · apartado 3.2: las mediciones deben ser repetibles bajo condiciones idénticas y dar resultados consistentes entre evaluadores. Cobertura parcial: no dice quién aprueba los criterios (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V17 |
| Registro de decisiones sin edición | `solo anexar` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría y las herramientas de registro del acceso, la modificación y el borrado no autorizados. Cobertura parcial: el control no fija que el registro sea solo de anexar (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-10: aportar evidencia irrefutable de que una persona realizó una acción; la guía incluye aprobar información. Cobertura parcial: no dice cómo conservar la decisión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V18 |
| Respuesta mínima al evaluado | `solo código de motivo` | Evaluador independiente | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para corregir, sin revelar información que se pueda explotar, y mostrarlos solo a quien corresponde. Cobertura parcial: el control trata de los errores del sistema y no de un proceso de evaluación (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V19 |
| Campos del evento de decisión | `nueve campos con aprobador` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué evento ocurrió, cuándo, dónde, su fuente, su resultado y la identidad asociada (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría de los eventos definidos con el contenido que define AU-3 (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-10: aportar evidencia irrefutable de que una persona realizó una acción; la guía incluye aprobar información entre las acciones que cubre. Cobertura parcial: el control habla de mecanismos como las firmas digitales y no fija estos campos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V20 |
| Evidencia sensible por referencia | `por referencia, sin copia` | Evidencias protegidas | [NIST SP 800-55 v1](https://csrc.nist.gov/pubs/sp/800/55/v1/final) · apartado 3.1.3: los repositorios de datos de seguridad contienen datos operativos y de vulnerabilidades sensibles y se protegen según las leyes, regulaciones, políticas y procedimientos aplicables; los datos que se recogen para las medidas deben ser lo menos intrusivos posible. Cobertura parcial: no habla de evidencia de evaluaciones (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema. Cobertura parcial: no dice si se copia o se consulta en su sitio (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V21 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov de SP 800-53 no se leyó. De NIST SP 800-55 Volumen 1 (diciembre de 2024) se leyó el PDF completo en nvlpubs.nist.gov, y del Volumen 2 el PDF final (diciembre de 2024); del CSF 2.0 (NIST CSWP 29) el texto de las categorías GV.OV, GV.RR e ID.IM y el apartado de los Tiers. De OWASP SAMM solo se leyó la página de evaluación de owaspsamm.org (breve, sin el modelo completo) y no se usa como fundamento de ningún parámetro. Esos hosts no figuran en `sources.json` y las cláusulas lo dicen. Las citas dicen qué texto se leyó: el vocabulario de NIST (oficial autorizador, sistema) es de otro dominio y se aplicó por analogía a la evaluación de una capacidad. CMMI, C2M2 e ISO/IEC 27001 y 27004 no se leyeron.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Rúbrica versionada | CA-2 pide un plan de evaluación aprobado antes de evaluar y SP 800-55 v1 pide mediciones consistentes y repetibles. Ninguna habla de versionar los criterios de la rúbrica |
| Muestra declarada | CA-2 incluye el alcance en el plan de evaluación y SP 800-55 v1 describe el muestreo aleatorio, estratificado y sistemático. Ninguna fija cuándo se declara la muestra ni que no cambie |
| Evidencia no presentada = no demostrado | **Hipótesis.** CA-2 pide evaluar si el control opera y produce el resultado, y CA-5 trata lo que se hace con las debilidades. Ninguna dice que la evidencia ausente se califique como no demostrada |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe contener un registro y menciona los riesgos de privacidad del registro, no qué excluir |
| Integridad de la evidencia | **Hipótesis.** SI-7 trata de la integridad de software e información del sistema y SP 800-55 v1 pide validar la integridad de los datos antes de analizarlos. Que cada evidencia lleve una huella y no se reemplace es diseño del patrón |
| Evidencia separada por capa | **Parcial.** CA-2 pide evaluar si el control está implementado correctamente, opera como se pretende y produce el resultado; SP 800-55 v1 separa las medidas de implementación de las de eficacia, y PM-6 define las medidas basadas en resultados. Leer esas tres preguntas como diseño, implantación y operación es la lectura del patrón |
| Nivel limitado por la evidencia más débil | **Hipótesis.** SP 800-55 v1 describe un avance de la implementación a la eficacia y CA-2 pide evaluar si el control opera; ninguna fija un tope del nivel por capa. SP 800-55 v2 aclara que no es un modelo de madurez y que es agnóstico ante cualquiera |
| Independencia del evaluador | CA-2(1) pide evaluadores independientes y define la imparcialidad; CA-2 pide el nivel adecuado de independencia. Discrepancia: CA-2(1) deja al oficial autorizador decidir el nivel de independencia y admite que en organizaciones pequeñas lo logre una revisión independiente de los resultados; el patrón fija un evaluador ajeno al equipo y no cubre esa alternativa |
| Muestra fuera del control del evaluado | **Hipótesis.** SP 800-55 v1 trata el muestreo y su sesgo, y CA-2(1) la ausencia de conflictos de interés; ninguna dice quién elige la muestra |
| Declarante autenticado | **Parcial.** IA-2 pide identificar y autenticar a los usuarios y AU-10 incluye crear información entre las acciones que no se pueden repudiar; el control es sobre el acceso a sistemas y la sesión del declarante es la aplicación del patrón |
| Revisor distinto del evaluador | **Hipótesis.** AC-5 trata de la separación de funciones en el acceso a sistemas y CA-2(1) de que el evaluador no evalúe su propio trabajo. Ninguna enuncia que quien aprueba un nivel sea distinto de quien lo calificó |
| Aprobador autenticado | **Parcial.** IA-2 y AC-3 tratan de identificar al usuario y de hacer cumplir las autorizaciones de acceso; la sesión del revisor es la aplicación del patrón |
| Cambio de nivel solo con evidencia nueva | **Hipótesis.** CA-2(1) pide no colocarse en posición de defensa de la organización evaluada y SP 800-55 v1 pide mediciones independientes de quien las hace. Ninguna trata de las impugnaciones |
| Nivel con evidencia citada | CA-2 pide un informe con detalle suficiente para determinar su exactitud y SP 800-55 v1 incluye en la documentación de una medida la evidencia que la sostiene y la referencia temporal. Qué campos lleva la ficha es del patrón |
| Brecha con dueño y plazo | **Parcial.** CA-5 pide un plan de acciones y hitos para corregir las debilidades que deja la evaluación y CSF ID.IM-01 identificar mejoras a partir de las evaluaciones. El texto leído de CA-5 no exige dueño ni plazo por brecha |
| Vigencia del nivel | **Hipótesis (valor).** CA-2 pide resultados actuales y reutilizables mientras sean válidos, SP 800-55 v1 fija una referencia temporal para identificar datos vencidos y CSF GV.OV-03 pide revisar el desempeño. Ninguna fija un plazo; los 365 días y el tope de 730 son del laboratorio |
| Aprobación de cambios de rúbrica | **Hipótesis.** CA-2 pide aprobar el plan de evaluación y SP 800-55 v1 pide repetibilidad; ninguna dice quién aprueba los criterios ni que una versión publicada sea inmutable |
| Registro de decisiones sin edición | **Hipótesis.** AU-9 pide proteger la información de auditoría de la modificación y el borrado no autorizados y AU-10 incluye aprobar información; que el registro sea solo de anexar es una elección del patrón |
| Respuesta mínima al evaluado | **Hipótesis.** SI-11 pide mensajes de error sin información explotable; no habla de procesos de evaluación ni de que el dueño ajuste lo que presenta |
| Campos del evento de decisión | **Hipótesis (valor).** AU-3 y AU-12 dicen qué debe contener un registro y que se genere, y AU-10 incluye aprobar información entre las acciones que no se pueden repudiar; los nueve campos y qué decisiones auditar son criterio del patrón |
| Evidencia sensible por referencia | **Hipótesis.** SP 800-55 v1 pide proteger los repositorios de datos por su sensibilidad y recoger lo menos intrusivo posible, y AC-3 hacer cumplir las autorizaciones de acceso. Que el almacén guarde la referencia y no una copia es diseño del patrón |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Rúbrica versionada | `versionada` | la rúbrica tiene versión, toda evaluación indica con cuál se hizo y esa versión existe en el registro | Resultados que no se pueden comparar en el tiempo y una rúbrica que se ajusta a la medida de la evaluación. | Cambiar la rúbrica a menudo rompe las comparaciones; se compensa con versiones espaciadas y una tabla de equivalencias. | V01 |
| Muestra declarada | `declarada` | la evaluación declara qué muestra y qué período revisó antes de empezar, y la muestra no cambia una vez iniciada | Una muestra sesgada o cambiada a mitad de la evaluación oculta los problemas. | Muestras grandes aumentan el costo de la evaluación y una muestra fija no permite ampliar si aparece un hallazgo; se amplía con una evaluación nueva. | V02 |
| Evidencia no presentada = no demostrado | `no demostrado` | lo que no tiene evidencia se califica como no demostrado, no como cumplido, y se registra como brecha | Se infla la madurez con afirmaciones y la auditoría externa encuentra lo que la evaluación interna no vio. | Ser estricto puede desmotivar; se compensa con plazos para aportar evidencia. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido de sesión | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Integridad de la evidencia | `huella al subir, sin reemplazo` | cada evidencia se guarda con su huella al subirla, y una evidencia ya subida no se reemplaza con otro contenido: la corrección es una evidencia nueva | Se reemplaza o se retoca una evidencia después de subirla y la evaluación se apoya en algo que ya no es lo que se presentó. | Impedir reemplazos obliga a subir una evidencia nueva por cada corrección y aumenta el volumen. | V05 |
| Evidencia separada por capa | `diseño, implantación y operación` | cada evidencia declara si es de diseño, de implantación o de operación, y el período al que corresponde | Un diagrama o una política se presentan como si demostraran que el control opera. | Exigir las tres capas para toda capacidad nueva la deja siempre sin nivel; una capacidad nueva se califica solo en diseño. | V06 |
| Nivel limitado por la evidencia más débil | `máximo lo que demuestra la capa más débil` | el nivel asignado no supera lo que demuestra la capa de evidencia más débil: sin evidencia de operación el nivel máximo es implantado, y sin implantación, diseñado | Se asigna un nivel operativo a una capacidad de la que solo hay un diagrama. | El tope castiga a las capacidades cuya operación es difícil de evidenciar; se compensa con plazos y con evidencia por muestreo. | V07 |
| Independencia del evaluador | `independiente del equipo del dueño` | quien evalúa no integra el equipo de la capacidad evaluada, ni la desarrolla, la opera ni la gestiona | El mismo equipo se califica a sí mismo y el nivel refleja lo que quiere, no lo que demuestra. | Un evaluador externo a la capacidad conoce menos su contexto; se compensa con una entrevista con el dueño antes de calificar. | V08 |
| Muestra fuera del control del evaluado | `la elige el evaluador` | la muestra la elige el evaluador, con un criterio que el dueño no controla (aleatorio o estratificado), y el dueño no propone qué se revisa | El dueño propone los sistemas que mejor operan y deja fuera los débiles. | Una muestra elegida sin conocer la capacidad puede no incluir sus piezas críticas; se compensa con una lista de elementos críticos que el dueño declara y el evaluador debe incluir. | V09 |
| Declarante autenticado | `obligatorio` | una autoevaluación solo se recibe con una sesión autenticada del dueño de la capacidad; el declarante sale de la sesión y no de lo que diga la petición | Alguien afirma un nivel en nombre del dueño de otra capacidad, o el dueño niega después haberlo afirmado. | Sesiones muy cortas o con autenticación pesada llevan a enviar la autoevaluación por correo, fuera del registro. | V10 |
| Revisor distinto del evaluador | `distinto del evaluador y del equipo del dueño` | el nivel lo aprueba un revisor distinto del evaluador que lo calificó y que no integra el equipo de la capacidad | Quien calificó aprueba su propio resultado y nadie contrasta la evidencia con la rúbrica. | Un segundo revisor encarece y alarga la evaluación; se compensa con revisar una muestra de las calificaciones de menor riesgo. | V11 |
| Aprobador autenticado | `obligatorio` | el nivel solo se aprueba con una sesión autenticada del revisor; quién es el revisor sale de la sesión y no de lo que diga la petición | Alguien se hace pasar por el revisor y aprueba un nivel. | Sesiones muy cortas llevan a aprobar por correo, fuera del registro. | V12 |
| Cambio de nivel solo con evidencia nueva | `solo con evidencia nueva` | el dueño puede impugnar un nivel solo con evidencia nueva; el nivel no cambia en la impugnación sino en una reevaluación | El dueño negocia el nivel por presión y no por evidencia, y el resultado depende de quién insiste más. | Exigir evidencia nueva alarga el desacuerdo cuando el evaluador se equivocó; se compensa con una segunda revisión por un revisor distinto. | V13 |
| Nivel con evidencia citada | `evidencia y rúbrica citadas` | cada nivel lleva las referencias de la evidencia que lo sostiene y la versión de la rúbrica con la que se calificó | No se puede reconstruir por qué una capacidad tiene un nivel ni repetir la evaluación. | Citar cada evidencia alarga la ficha; se compensa con referencias y no copias. | V14 |
| Brecha con dueño y plazo | `dueño y plazo` | toda brecha se registra con un dueño y un plazo; una brecha sin dueño o sin plazo se rechaza | Las brechas quedan como una lista que nadie cierra. | Plazos muy cortos se incumplen y se renuevan por inercia; se compensa con revisar los plazos vencidos. | V15 |
| Vigencia del nivel | `365 días como máximo` | un nivel aprobado vence a los 365 días como máximo (tope de las pruebas: 730) y la capacidad vuelve a evaluarse | Un nivel antiguo se sigue mostrando como actual aunque la capacidad haya cambiado. | Plazos muy cortos saturan a los evaluadores; se compensa con evaluar primero lo que cambió. | V16 |
| Aprobación de cambios de rúbrica | `solo el comité; versión inmutable` | solo el comité de madurez publica una versión de la rúbrica y una versión publicada no se reescribe: un cambio es una versión nueva | Alguien cambia la rúbrica, sin cambiar la versión, para obtener un mejor resultado. | Aprobar cada cambio retrasa las correcciones de una rúbrica con un error; se compensa con versiones menores y un plazo de aprobación. | V17 |
| Registro de decisiones sin edición | `solo anexar` | el registro solo admite anexar eventos; corregir un resultado es un evento nuevo que enlaza al anterior | Se edita o se borra un nivel después de emitido y desaparece quién lo aprobó. | Un registro rígido dificulta corregir un error de captura; se compensa con un evento de corrección. | V18 |
| Respuesta mínima al evaluado | `solo código de motivo` | el dueño recibe el identificador, la decisión y un código de motivo; el detalle (qué muestra, qué criterio) queda en el registro | El rechazo revela qué se revisa y el dueño prepara solo eso. | Una respuesta mínima dificulta al dueño saber qué corregir; se compensa con la ficha de brechas, que sí lo dice. | V19 |
| Campos del evento de decisión | `nueve campos con aprobador` | cada decisión (evaluar, aprobar, impugnar, publicar una rúbrica) deja sello de tiempo, correlación, sujeto, decisión, motivo, versión de política, operación, objeto y aprobador | No se puede demostrar quién calificó o aprobó un nivel, cuándo ni por qué. | Más campos aumentan el volumen del registro y el riesgo de guardar datos sensibles. | V20 |
| Evidencia sensible por referencia | `por referencia, sin copia` | la evidencia sensible se revisa en su sitio y el almacén guarda la referencia y la huella, no una copia del contenido | El almacén de evidencias se convierte en una copia de credenciales, datos personales o configuraciones. | Revisar en su sitio exige acceso del evaluador al sistema evaluado; se compensa con accesos temporales de solo lectura. | V21 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Evaluador independiente | [Parámetros del componente](config.yaml) | [Rúbrica versionada](Validacion.md#v01)<br>[Muestra declarada](Validacion.md#v02)<br>[Nivel limitado por la evidencia más débil](Validacion.md#v07)<br>[Independencia del evaluador](Validacion.md#v08)<br>[Muestra fuera del control del evaluado](Validacion.md#v09)<br>[Declarante autenticado](Validacion.md#v10)<br>[Respuesta mínima al evaluado](Validacion.md#v19) |
| Evidencias protegidas | [Parámetros del componente](config.yaml) | [Integridad de la evidencia](Validacion.md#v05)<br>[Evidencia separada por capa](Validacion.md#v06)<br>[Evidencia sensible por referencia](Validacion.md#v21) |
| Registro de brechas | [Parámetros del componente](config.yaml) | [Evidencia no presentada = no demostrado](Validacion.md#v03)<br>[Nivel con evidencia citada](Validacion.md#v14)<br>[Brecha con dueño y plazo](Validacion.md#v15)<br>[Vigencia del nivel](Validacion.md#v16) |
| Revisor y aprobador del nivel | [Parámetros del componente](config.yaml) | [Revisor distinto del evaluador](Validacion.md#v11)<br>[Aprobador autenticado](Validacion.md#v12)<br>[Cambio de nivel solo con evidencia nueva](Validacion.md#v13) |
| Comité de madurez | [Parámetros del componente](config.yaml) | [Aprobación de cambios de rúbrica](Validacion.md#v17) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Registro de decisiones sin edición](Validacion.md#v18)<br>[Campos del evento de decisión](Validacion.md#v20) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_madurez_simulada.py`](pruebas/test_madurez_simulada.py) | Criterio de V01 a V21 contra un registro de evaluación de madurez simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), y contra variantes defectuosas de `config.yaml`. Las capacidades, las evidencias, las rúbricas, las personas y los días son diccionarios y números en memoria con nombres sintéticos; no hay sistema de evaluación, almacén de evidencias, directorio, comité ni persona reales. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1
```

## Operación y escenarios de fallo

- Evidencia sensible: se revisa en su sitio y el almacén guarda la referencia y la huella, sin copiar.
- Desacuerdo con el dueño: segunda revisión por un revisor distinto, y solo con evidencia nueva.
- Capacidad nueva: se califica solo diseño; sin evidencia de operación el nivel no pasa de implantado.
- Evidencia que debe corregirse: se sube una evidencia nueva; la anterior no se reemplaza.
- Evaluador no disponible: se asigna otro ajeno al equipo; si no lo hay, una revisión independiente de los resultados antes de aprobarlos (la alternativa que admite CA-2(1) para organizaciones pequeñas) y se declara en el registro.
- Nivel vencido: vuelve a evaluación y no se usa para decidir hasta que se reevalúe.
- Error en la rúbrica: el comité publica una versión nueva y las evaluaciones hechas con la anterior se marcan, no se reescriben.
- Registro con un error de captura: se corrige con un evento nuevo que enlaza al anterior; el original no se edita.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; SP 800-55 v1 y v2 y el CSF 2.0 con su texto, en un host que no figura en `sources.json`. OSA se leyó en tarjetas locales y no tiene un patrón equivalente. CMMI, C2M2 e ISO/IEC 27001 y 27004 no se leyeron. OWASP API Security no aplica a este patrón, que no es una API.
- **Aplicabilidad:** CA-2 y CA-2(1) describen la evaluación de controles de un sistema de agencias federales de Estados Unidos; para la madurez de una capacidad son contexto y no requisito. SP 800-55 v2 dice que no es un modelo de madurez. Las citas dicen qué texto se leyó; no afirman que el patrón cumpla esas publicaciones.
- **Rúbrica:** el patrón no define los niveles ni los criterios; los tres niveles del simulador (diseñado, implantado, operativo) son de laboratorio y no equivalen a los de CMMI, C2M2 ni SAMM.
- **Independencia:** CA-2(1) deja al oficial autorizador decidir el nivel de independencia y admite una revisión independiente de los resultados en organizaciones pequeñas. El patrón pide un evaluador ajeno al equipo y un revisor distinto.
- **Valores:** los 365 días de vigencia, su tope de 730 y todos los valores de `config.yaml` son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo y no toca ningún sistema de evaluación ni almacén de evidencias.
- **Lo que presenta el dueño:** el patrón no puede comprobar desde dentro que la evidencia demuestre de verdad lo que dice ni que una muestra sea representativa; V06, V07 y V09 prueban que el control exista, y revisar la evidencia y la muestra sigue siendo manual.
- **Solapamientos:** la aprobación de un nivel (F08, V11, V12) y la delegación de la facultad de aprobar se parecen a «Decisión delegada y registro de autoridad» (patrón 4 del dominio); la respuesta mínima (V19), los campos del evento (V20), el registro sin ediciones (V18) y la autenticación del aprobador (V12) se repiten con «Tratamiento y aceptación de riesgo residual» (patrón 1, V15 a V18); la vigencia del nivel (V16) se parece a la expiración de una aceptación de ese patrón (V03, V10); y la definición de qué se mide y de su denominador es de «Cobertura de telemetría con denominador verificable» (patrón 3). El registro de aplicabilidad y evidencia de cumplimiento regulatorio (patrón 6) y la revisión de diseño mediante ADR (patrón 5) pueden aportar evidencia a esta evaluación, y este patrón no las define.
- **Dependencias:** el sistema de gestión de identidades, los sistemas que producen la evidencia y el comité son de otros dominios y solo se registran; el plan de cierre de las brechas y las políticas de `01. Gobierno y Riesgo/Políticas/` no se modifican.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.
- **OSA:** SP-018 y SP-043 se leyeron; ver «Estándares y fundamentos técnicos».
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Versionar la rúbrica y designar al comité que publica sus versiones.
2. Designar evaluadores independientes del equipo de cada capacidad y revisores distintos de los evaluadores.
3. Definir plantillas de evidencia por capa, con su período, y un almacén que guarde la huella y no copie lo sensible.
4. Fijar quién elige la muestra y cuándo queda fija, la vigencia de un nivel aprobado y cómo se impugna un resultado con evidencia nueva.
5. Registrar cada brecha con un dueño y un plazo.
6. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CA-2, CA-2(1), PM-6, CA-5, SI-7, IA-2, AC-3, AC-5, AU-3, AU-9, AU-10, AU-12 y SI-11. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov no se leyó. CA-7 y PM-31 (monitoreo continuo) se leyeron y no se usan: tratan de monitorear métricas y no de evaluar la madurez de una capacidad.
- [NIST SP 800-55 v1](https://csrc.nist.gov/pubs/sp/800/55/v1/final): se leyó el PDF en nvlpubs.nist.gov (host no registrado en `sources.json`) en el muestreo (2.1), la documentación de las medidas (3.1.1), la gestión y la calidad de los datos (3.1.3 y 3.1.4), las características de las mediciones (3.2) y los tipos de medida (3.3).
- [NIST SP 800-55 v2](https://csrc.nist.gov/pubs/sp/800/55/v2/final): se leyó el PDF final en nvlpubs.nist.gov (host no registrado) en el alcance. Dice que trata de la madurez del programa de medición pero que no es un modelo de madurez y es agnóstico ante cualquiera; el patrón no define los niveles de un modelo de madurez.
- [NIST CSF 2.0](https://www.nist.gov/cyberframework): se leyó el texto de GV.OV-01 a GV.OV-03 e ID.IM-01 a ID.IM-04 y el apartado 3.2 sobre los Tiers en el PDF de NIST CSWP 29 (nvlpubs.nist.gov, host no registrado). Los Tiers caracterizan el rigor de las prácticas de gobierno y gestión del riesgo de la organización y no son un modelo de madurez de capacidades; el patrón no los usa.
- [OWASP SAMM](https://owaspsamm.org/assessment/): se leyó la página de evaluación en owaspsamm.org (host no registrado). Describe una autoevaluación con preguntas y criterios de calidad por actividad; es un modelo de aseguramiento de software. No se usa como fundamento de ningún parámetro y no se leyó el modelo completo.
- [OSA SP-018 Information Security Management System](../../../../osa/patterns/sp-018.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-018/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)) y [OSA SP-043 Security Metrics and Measurement](../../../../osa/patterns/sp-043.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-043/), misma licencia): se leyeron las tarjetas locales. No hay un patrón de OSA equivalente. SP-018 lista CA-02 y CA-05 como controles críticos y su amenaza T-IS-004 (degradación de los controles implantados, que pierden eficacia sin que nadie lo vea) se parece a la brecha entre un nivel afirmado y lo que opera; SP-043 trae T-43-001 (optimizar la métrica en vez del resultado), T-43-006 (manipulación de las fuentes de datos de las métricas) y T-43-009 (elegir comparaciones favorables), que este patrón cubre en parte con la evidencia por capa, la huella de la evidencia y la muestra que elige el evaluador. Estas tarjetas no traen CA-2(1), AC-5, SI-7 ni AU-10.
- Los demás valores (vigencia, los nueve campos del evento y el tope por capa) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
