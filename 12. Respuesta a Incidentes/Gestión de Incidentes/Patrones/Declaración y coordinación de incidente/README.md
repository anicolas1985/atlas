# Declaración y coordinación de incidente

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Un incidente se declara con criterios de severidad, tiene un coordinador con autoridad y todas las decisiones quedan en un registro.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-27, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Matriz de severidad, autoridad de acciones, registro de decisiones, coordinación entre equipos y notificaciones por jurisdicción |
| Alcance ampliado (versión 0.2) | Escalamiento autenticado y con evidencia, matriz de severidad, declaración por criterios, mando único, reclasificación registrada y aprobada, registro de decisiones, coordinación con proveedores con datos mínimos y acuerdo, plazos de notificación por jurisdicción contados desde la constancia y notificación por el rol designado con aprobación |
| Fuera de alcance | Detección y análisis técnico detallado |
| Fuera de alcance ampliado (versión 0.2) | La detección y el formato real de los tickets del SOC (dominio 11); los acuerdos y contratos con proveedores y su gestión (dominio 03); la determinación de qué régimen legal aplica a la organización y del instante de constancia, que decide el área legal; el contenido de las notificaciones y de las comunicaciones públicas; la gestión de la crisis y los mensajes a los medios (patrón Comité de crisis y comunicaciones alternativas); la contención, la erradicación, la evidencia y el análisis forense; los ejercicios de respuesta |

## Aplicabilidad

**Úsalo cuando:** los incidentes se atienden de manera improvisada, sin claridad de severidad, autoridad ni registro de decisiones.

**No lo uses (o adáptalo) cuando:** la organización es pequeña y un solo equipo atiende todo con registro propio.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un incidente grave se atiende por el chat. No hay una severidad acordada, tres personas dan órdenes contradictorias y nadie registra qué se decidió. Dos días después, Legal descubre que debía notificarse a un regulador en un plazo que ya venció.

**La idea.** El SOC escala con evidencia y el coordinador declara el incidente según criterios, con una severidad que sale de una matriz aprobada y un solo responsable con autoridad. Las tareas se asignan por equipo, a los proveedores solo se les comparte lo mínimo y con un acuerdo, y cada decisión y cada cambio de severidad se registra. Los plazos de notificación cuentan desde que la organización tuvo constancia y notifica el rol designado con aprobación de la dirección.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El SOC escala con evidencia**

Incluye alerta, evidencia inicial y activos afectados; solo escala quien está identificado como parte del SOC.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORI["SOC<br/>&nbsp;"]
  A["🔭 SOC<br/>escala con evidencia"]
 end
 subgraph COO["Coordinador de incidentes<br/>&nbsp;"]
  B["🛡 Coordinador de incidentes"]
 end
 A -->|"F01 · escalamiento del SOC 🔒"| B
 B -->|"F03 · resultado"| A
 style ORI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style COO fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | SOC → Coordinador de incidentes | Ticket de escalamiento autenticado | case_id, asset_id, severity, evidence_ref, impact | 🔒 confidencial | El coordinador confirma alcance, severidad y autoridad de acciones, y preserva la evidencia. |
| F03 | Coordinador de incidentes → SOC | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se declara y se clasifica**

El coordinador asigna severidad y un solo responsable; la declaración y cada reclasificación quedan registradas.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph COO["Coordinador de incidentes<br/>&nbsp;"]
  B["🛡 Coordinador de incidentes"]
  SEV{{"🌡 Clasificación de severidad"}}
  AUT[/"📜 Autoridad y roles"/]
 end
 B -->|"F05 · clasificar y declarar"| SEV
 B -->|"F06 · asignar autoridad y roles"| AUT
 style COO fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Coordinador de incidentes → Clasificación de severidad | Clasificación y declaración | incident_id, impact, scope, severity, criteria_ref | 🔒 interno | La severidad sale de la matriz, la declaración cumple los criterios y todo cambio queda registrado. |
| F06 | Coordinador de incidentes → Autoridad y roles | Asignación | incident_id, role, person_ref | 🔒 interno | Un solo mando por incidente. |

**3. Se coordinan equipos y terceros**

Las tareas se asignan con responsable y plazo; a los proveedores solo se les comparte lo mínimo y con un acuerdo.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph COO["Coordinador de incidentes<br/>&nbsp;"]
  B["🛡 Coordinador de incidentes"]
 end
 subgraph EQU["Equipos y gobierno<br/>&nbsp;"]
  C["🧑‍💻 Equipos técnicos<br/>y gobierno"]
 end
 subgraph TER["Proveedores y terceros<br/>&nbsp;"]
  TRC["🤝 Proveedor de respuesta<br/>y terceros"]
 end
 subgraph OPS["Evidencia protegida<br/>&nbsp;"]
  L["🗄 Registro del incidente"]
 end
 B -->|"F02 · registro y tareas"| C
 B -->|"F07 · coordinación con proveedores 🔒"| TRC
 B -.->|"F04 · decisión y correlación"| L
 style COO fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style EQU fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style TER fill:#f5f5f4,stroke:#78716c,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Coordinador de incidentes → Equipos técnicos | Registro de incidente y tarea | incident_id, owner, action, decision_ref | 🔒 interno | El equipo acepta la tarea y confirma el resultado; las notificaciones legales las hace el rol competente. |
| F07 | Coordinador de incidentes → Proveedor de respuesta | Intercambio con un proveedor o tercero | incident_id, agreement_ref, shared_fields | 🔒 confidencial | Solo se comparten los campos mínimos y con un acuerdo de intercambio vigente. |
| F04 | Coordinador de incidentes → Registro del incidente | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

**4. Se notifica a tiempo**

Los plazos cuentan desde la constancia; notifica el rol designado con aprobación de la dirección.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph COO["Coordinador de incidentes<br/>&nbsp;"]
  B["🛡 Coordinador de incidentes"]
  PLZ[("⏱ Plazos desde la constancia")]
 end
 subgraph AUN["Autoridades y afectados<br/>&nbsp;"]
  REG["🏛 Autoridad competente<br/>y afectados"]
 end
 B -->|"F09 · calcular plazos de notificación"| PLZ
 B -->|"F08 · notificación a la autoridad 🔒"| REG
 style COO fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style AUN fill:#f5f5f4,stroke:#78716c,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F09 | Coordinador de incidentes → Plazos desde la constancia | Cálculo de plazos | incident_id, awareness_at, regime, due_at, owner | 🔒 interno | Los plazos cuentan desde la constancia, cada uno con su responsable. |
| F08 | Coordinador de incidentes → Autoridad competente | Notificación aprobada | incident_id, regime, notifier, approved_by, sent_at | 🔒 confidencial | La hace el rol designado, con aprobación de la dirección y dentro del plazo, o con los motivos de la demora. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟩 Aplicación · 🟫 Terceros · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F09 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 🔭 SOC<br/>escala con evidencia
 participant n_B as 🛡 Coordinador de incidentes
 participant n_SEV as 🌡 Clasificación de severidad
 participant n_AUT as 📜 Autoridad y roles
 participant n_PLZ as ⏱ Plazos desde la constancia
 participant n_C as 🧑‍💻 Equipos técnicos<br/>y gobierno
 participant n_TRC as 🤝 Proveedor de respuesta<br/>y terceros
 participant n_REG as 🏛 Autoridad competente<br/>y afectados
 participant n_L as 🗄 Registro del incidente
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. El SOC escala con evidencia
 n_A->>n_B: F01 · escalamiento del SOC 🔒
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_AUT: 2. Se declara y se clasifica
 n_B->>n_SEV: F05 · clasificar y declarar
 n_B->>n_AUT: F06 · asignar autoridad y roles
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se coordinan equipos y terceros
 n_B->>n_C: F02 · registro y tareas
 n_B->>n_TRC: F07 · coordinación con proveedores 🔒
 n_B-->>n_L: F04 · decisión y correlación
 end
 rect rgb(245,243,255)
 Note over n_B,n_REG: 4. Se notifica a tiempo
 n_B->>n_PLZ: F09 · calcular plazos de notificación
 n_B->>n_REG: F08 · notificación a la autoridad 🔒
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una declaración

El SOC escala con una prueba de identidad y una referencia de evidencia (F01). El coordinador clasifica con la matriz de impacto y alcance, y declara el incidente solo si el evento cumple los criterios, con quién y con qué criterio (F05). El instante del escalamiento queda como la constancia. Un solo responsable da las órdenes y transfiere el mando (F06), y cualquier cambio de severidad exige un motivo y su aprobación y queda en un historial (F05). Los plazos de cada régimen y su responsable se calculan desde la constancia y no desde la declaración (F09). Las tareas se asignan a los equipos y cada decisión se registra antes de ejecutarse (F02). A los proveedores se les comparten solo los campos mínimos y con un acuerdo vigente (F07). La notificación a la autoridad la hace el rol designado, con la aprobación de la dirección, y si es tardía lleva los motivos de la demora (F08). El origen recibe solo la decisión y un código de motivo (F03), y el registro guarda cada decisión sin credenciales ni tokens (F04).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Clasificar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Escalamiento autenticado y con evidencia"]:::ctl
  c1_2["Matriz de severidad aprobada"]:::ctl
  c1_3["Declaración por criterios de incidente"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3
 end
 subgraph S2["2 · Decidir"]
  direction TB
  sp2[" "]:::sep
  c2_1["Mando único por incidente"]:::ctl
  c2_2["Reclasificación registrada y aprobada"]:::ctl
  c2_3["Datos mínimos a terceros con acuerdo"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3
 end
 subgraph S3["3 · Notificar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Notificación según jurisdicción"]:::ctl
  c3_2["Plazo de notificación desde la constancia"]:::ctl
  c3_3["Notificación por el rol designado con aprobación"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
 end
 subgraph S4["4 · Registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Registro de decisiones obligatorio"]:::ctl
  c4_2["Datos excluidos del registro"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Severidad inconsistente y respuesta tardía"]:::amen
  g1_2["Acciones sin autoridad definida"]:::amen
  g1_3["Un escalamiento falso o alterado dispara o frena una declaración"]:::amen
  g1_4["Se declara un incidente sin criterio, o no se declara uno que lo cumple"]:::amen
  g1_5["Se baja la severidad sin motivo para evitar escalar o notificar"]:::amen
  g1_6["No consta quién cambió la severidad ni por qué"]:::amen
  g1_7["Dos personas dan órdenes contradictorias o alguien asume el mando sin designación"]:::amen
  g1_8["El plazo se cuenta desde la declaración, ya está vencido y nadie lo ve"]:::amen
  g1_9["Decisiones sin registro"]:::amen
  g1_10["Una notificación legal fuera de plazo"]:::amen
  g1_11["Se comparte con un tercero más de lo necesario o sin acuerdo"]:::amen
  g1_12["No consta qué se compartió ni con qué base"]:::amen
  g1_13["Se notifica sin que el rol designado y la dirección lo hayan aprobado"]:::amen
  g1_14["La notificación incluye más datos de los exigidos"]:::amen
  g1_15["No se puede demostrar si se notificó dentro del plazo o por qué se demoró"]:::amen
  g1_16["La respuesta revela por qué falló la validación"]:::amen
  g1_17["No se puede demostrar qué decisión se tomó y por qué"]:::amen
  g1_18["El registro guarda credenciales o tokens"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14 ~~~ g1_15 ~~~ g1_16 ~~~ g1_17 ~~~ g1_18
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-61 Rev.3, NIS2 y RGPD con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AU-9"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · IA-2"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · IR-4"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · IR-5"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · IR-6"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · IR-8"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_15 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_16 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_17 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_18 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Clasificar** — _¿Qué severidad?_<br>Si falla: clasificaciones dispares.
- **2 · Decidir** — _¿Quién autoriza?_<br>Si falla: órdenes contradictorias.
- **3 · Notificar** — _¿A quién y cuándo?_<br>Si falla: plazos vencidos.
- **4 · Registrar** — _¿Qué pasó?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Clasificar | Escalamiento autenticado y con evidencia | [Validacion.md#v07](Validacion.md#v07) |
|  | Matriz de severidad aprobada | [Validacion.md#v01](Validacion.md#v01) |
|  | Declaración por criterios de incidente | [Validacion.md#v06](Validacion.md#v06) |
| 2 · Decidir | Mando único por incidente | [Validacion.md#v05](Validacion.md#v05) |
|  | Reclasificación registrada y aprobada | [Validacion.md#v09](Validacion.md#v09) |
|  | Datos mínimos a terceros con acuerdo | [Validacion.md#v10](Validacion.md#v10) |
| 3 · Notificar | Notificación según jurisdicción | [Validacion.md#v03](Validacion.md#v03) |
|  | Plazo de notificación desde la constancia | [Validacion.md#v08](Validacion.md#v08) |
|  | Notificación por el rol designado con aprobación | [Validacion.md#v11](Validacion.md#v11) |
| 4 · Registrar | Registro de decisiones obligatorio | [Validacion.md#v02](Validacion.md#v02) |
|  | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Severidad inconsistente y respuesta tardía](Validacion.md#v01) · [Acciones sin autoridad definida](Validacion.md#v01) · [Un escalamiento falso o alterado dispara o frena una declaración](Validacion.md#v07) · [Se declara un incidente sin criterio, o no se declara uno que lo cumple](Validacion.md#v06) · [Se baja la severidad sin motivo para evitar escalar o notificar](Validacion.md#v09) · [No consta quién cambió la severidad ni por qué](Validacion.md#v09) · [Dos personas dan órdenes contradictorias o alguien asume el mando sin designación](Validacion.md#v05) · [El plazo se cuenta desde la declaración, ya está vencido y nadie lo ve](Validacion.md#v08) · [Decisiones sin registro](Validacion.md#v02) · [Una notificación legal fuera de plazo](Validacion.md#v03) · [Se comparte con un tercero más de lo necesario o sin acuerdo](Validacion.md#v10) · [No consta qué se compartió ni con qué base](Validacion.md#v10) · [Se notifica sin que el rol designado y la dirección lo hayan aprobado](Validacion.md#v11) · [La notificación incluye más datos de los exigidos](Validacion.md#v11) · [No se puede demostrar si se notificó dentro del plazo o por qué se demoró](Validacion.md#v08) · [La respuesta revela por qué falló la validación](Validacion.md#v04) · [No se puede demostrar qué decisión se tomó y por qué](Validacion.md#v04) · [El registro guarda credenciales o tokens](Validacion.md#v04)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-61 Rev.3, NIS2 y RGPD con su texto):** [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-8](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | D · Denegación de servicio | Severidad inconsistente y respuesta tardía | Matriz de severidad aprobada | Matriz de severidad aprobada | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Acciones sin autoridad definida | Matriz de severidad y mando único | Matriz de severidad aprobada; Mando único por incidente | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Un escalamiento falso o alterado dispara o frena una declaración | Escalamiento autenticado y con evidencia | Escalamiento autenticado y con evidencia | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F05 | T · Manipulación | Se declara un incidente sin criterio, o no se declara uno que lo cumple | Declaración por criterios de incidente | Declaración por criterios de incidente | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F05 | T · Manipulación | Se baja la severidad sin motivo para evitar escalar o notificar | Motivo y aprobación del responsable | Reclasificación registrada y aprobada | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F05 | R · Repudio | No consta quién cambió la severidad ni por qué | Historial de reclasificaciones | Reclasificación registrada y aprobada | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F06 | E · Elevación de privilegios | Dos personas dan órdenes contradictorias o alguien asume el mando sin designación | Un solo responsable por incidente que da las órdenes y transfiere el mando | Mando único por incidente | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F09 | T · Manipulación | El plazo se cuenta desde la declaración, ya está vencido y nadie lo ve | Plazos desde la constancia | Plazo de notificación desde la constancia | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F02 | R · Repudio | Decisiones sin registro | Registro de decisiones obligatorio | Registro de decisiones obligatorio | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | Una notificación legal fuera de plazo | Notificación según jurisdicción | Notificación según jurisdicción | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F07 | I · Divulgación de información | Se comparte con un tercero más de lo necesario o sin acuerdo | Datos mínimos y acuerdo vigente | Datos mínimos a terceros con acuerdo | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F07 | R · Repudio | No consta qué se compartió ni con qué base | Registro de los campos compartidos y del acuerdo | Datos mínimos a terceros con acuerdo | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F08 | E · Elevación de privilegios | Se notifica sin que el rol designado y la dirección lo hayan aprobado | Notificación por el rol designado con aprobación | Notificación por el rol designado con aprobación | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F08 | I · Divulgación de información | La notificación incluye más datos de los exigidos | Contenido aprobado antes de la salida | Notificación por el rol designado con aprobación | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F08 | R · Repudio | No se puede demostrar si se notificó dentro del plazo o por qué se demoró | Hora de la notificación y motivo de la demora | Plazo de notificación desde la constancia | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Etiquetas STRIDE.** Un escalamiento falso o alterado (F01) es suplantación. Declarar sin criterio o no declarar (F05), bajar la severidad sin motivo (F05) y contar el plazo desde la declaración (F09) son manipulación. Dar órdenes sin autoridad definida (F01), dos mandos que se contradicen (F06) y notificar sin el rol designado ni la aprobación (F08) son elevación de privilegios. La severidad inconsistente y la respuesta tardía (F01) y la notificación legal fuera de plazo (F02) son denegación de servicio. Compartir de más con un tercero (F07), incluir más datos de los exigidos en una notificación (F08), la respuesta con detalle (F03) y el registro con credenciales (F04) son divulgación. Decisiones sin registro (F02), no saber quién cambió la severidad (F05), qué se compartió (F07), si se notificó a tiempo (F08) y qué se decidió (F04) son repudio.

**Qué es nuevo y qué se conservó.** Se conservaron los flujos F01 a F06, las siete filas STRIDE (la de «Acciones sin autoridad definida» ahora cita también el parámetro «Mando único por incidente»), los casos V01 a V04 con sus ids, los cuatro parámetros, las cuatro etapas por nombre, las tres vistas (más una cuarta, «not») y los nombres de las zonas y los nodos. Los flujos F05 y F06, que no tenían análisis STRIDE ni razón, ahora lo tienen. F01 pasó de interno a confidencial porque lleva la referencia de la evidencia. Cambios de cita: «Matriz de severidad aprobada» conserva IR-4, que ahora cita su cuarta parte (rigor comparable), y reemplaza IR-5, que pasa a «Registro de decisiones obligatorio», por RS.MA y RS.MA-03; «Notificación según jurisdicción» conserva IR-6 y agrega NIS2, el RGPD y RS.CO-02. Son nuevos los flujos F07 a F09, las zonas «Proveedores y terceros» y «Autoridades y afectados», los nodos «Plazos desde la constancia», «Proveedor de respuesta y terceros» y «Autoridad competente y afectados», siete parámetros (V05 a V11) y sus filas.

Los nueve flujos tienen al menos una fila STRIDE; ninguno declara `sin_stride`.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | SOC → Coordinador de incidentes | Ticket de escalamiento autenticado | case_id, asset_id, severity, evidence_ref, impact | 🔒 confidencial | El coordinador confirma alcance, severidad y autoridad de acciones, y preserva la evidencia. |
| F05 | Coordinador de incidentes → Clasificación de severidad | Clasificación y declaración | incident_id, impact, scope, severity, criteria_ref | 🔒 interno | La severidad sale de la matriz, la declaración cumple los criterios y todo cambio queda registrado. |
| F06 | Coordinador de incidentes → Autoridad y roles | Asignación | incident_id, role, person_ref | 🔒 interno | Un solo mando por incidente. |
| F09 | Coordinador de incidentes → Plazos desde la constancia | Cálculo de plazos | incident_id, awareness_at, regime, due_at, owner | 🔒 interno | Los plazos cuentan desde la constancia, cada uno con su responsable. |
| F02 | Coordinador de incidentes → Equipos técnicos | Registro de incidente y tarea | incident_id, owner, action, decision_ref | 🔒 interno | El equipo acepta la tarea y confirma el resultado; las notificaciones legales las hace el rol competente. |
| F07 | Coordinador de incidentes → Proveedor de respuesta | Intercambio con un proveedor o tercero | incident_id, agreement_ref, shared_fields | 🔒 confidencial | Solo se comparten los campos mínimos y con un acuerdo de intercambio vigente. |
| F08 | Coordinador de incidentes → Autoridad competente | Notificación aprobada | incident_id, regime, notifier, approved_by, sent_at | 🔒 confidencial | La hace el rol designado, con aprobación de la dirección y dentro del plazo, o con los motivos de la demora. |
| F03 | Coordinador de incidentes → SOC | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Coordinador de incidentes → Registro del incidente | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"incident_id": "INC-01", "owner": "synthetic-team", "action": "synthetic-task", "decision_ref": "D-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Matriz de severidad aprobada | `aprobada` | Coordinador de incidentes | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: el manejo de incidentes se coordina con la planificación de contingencia y se asegura de que su rigor, intensidad, alcance y resultados sean comparables y predecibles en toda la organización (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MA (N2): ejemplos de factores para evaluar el riesgo son la criticidad del activo, el impacto funcional y el impacto en los datos del incidente, la etapa de la actividad observada, la caracterización del actor y la recuperabilidad (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MA-03 (R1 y R2): categorizar los incidentes por tipo y priorizar la rapidez de la respuesta según su alcance, su impacto probable, su urgencia y la disponibilidad de recursos (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Registro de decisiones obligatorio | `requerido` | Coordinador de incidentes | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-5: rastrear y documentar los incidentes; la guía dice que los registros incluyen el estado del incidente y la información necesaria para el análisis forense (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MA (R3): llevar el estado de cada incidente con un resumen, los indicadores de compromiso, el estado y el plazo previsto de cada acción asignada y los pasos siguientes (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Notificación según jurisdicción | `por jurisdicción` | Equipos técnicos y gobierno | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-6: exigir que el personal reporte los incidentes sospechosos a la capacidad de respuesta dentro de un plazo definido y reportar la información a las partes definidas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [Directiva (UE) 2022/2555 (NIS2)](https://eur-lex.europa.eu/eli/dir/2022/2555/oj) · art. 23, apartado 4: la alerta temprana al CSIRT o a la autoridad competente se presenta sin demora indebida y en cualquier caso en 24 horas desde que se tuvo constancia del incidente significativo, la notificación del incidente en 72 horas y el informe final a más tardar un mes después de la notificación (contrastada con el texto en español de la Directiva (UE) 2022/2555, leído el 2026-12-27 de la copia local descargada de EUR-Lex en una ola previa; fuente no registrada en sources.json); [Reglamento (UE) 2016/679 (RGPD)](https://eur-lex.europa.eu/eli/reg/2016/679/oj) · art. 33(1): el responsable notifica a la autoridad de control la violación de datos personales sin dilación indebida y, de ser posible, a más tardar 72 horas después de tener constancia, salvo que sea improbable que suponga un riesgo para los derechos y libertades de las personas (contrastada con el texto en inglés del artículo reproducido en gdpr-info.eu, leído el 2026-12-27; EUR-Lex no fue legible desde el entorno y gdpr-info.eu es una reproducción no oficial; fuente no registrada en sources.json); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.CO-02 (R3): hacer las notificaciones conforme a las leyes y reglamentos vigentes según los sectores, las ubicaciones geográficas, la ubicación de los clientes y las demás características de la organización (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría y las herramientas de registro contra el acceso, la modificación y el borrado no autorizados, y alertar si se detectan (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.AN-06 (R1 y N2): proteger la confidencialidad y la integridad de los registros de la respuesta y dejar el acceso solo a personal autorizado, porque pueden contener información sensible (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Mando único por incidente | `un responsable por incidente` | Coordinador de incidentes | [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MA-01 (C1): conviene considerar designar un responsable (incident lead) para cada incidente (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · GV.RR-02 (R2): designar a las personas o partes la autoridad necesaria para cumplir sus responsabilidades de respuesta a incidentes (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-8: el plan de respuesta a incidentes designa de forma explícita la responsabilidad de la respuesta y trata el intercambio de información de incidentes (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Declaración por criterios de incidente | `por criterios` | Coordinador de incidentes | [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · DE.AE-08 (R1): aplicar los criterios de incidente a las características conocidas y supuestas de la actividad analizada, y considerar los falsos positivos conocidos para decidir si se declara un incidente (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MA-02 (R1): revisar de forma preliminar un reporte nuevo para verificar que ocurrió un incidente y estimar su gravedad y la urgencia de la respuesta (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-8: el plan de respuesta a incidentes describe la estructura de la capacidad de respuesta, define los incidentes reportables, trata el intercambio de información y designa de forma explícita la responsabilidad de la respuesta (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Escalamiento autenticado y con evidencia | `autenticado y con evidencia` | SOC | [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · DE.AE-06 (R1): generar alertas y entregarlas a las herramientas y al personal de ciberseguridad y de respuesta a incidentes, como el SOC y los equipos de respuesta (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.AN-07 (R1): reunir y conservar la evidencia de un incidente según los procedimientos de preservación de evidencia y las políticas de retención de la organización (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-2: identificar y autenticar de forma única a los usuarios de la organización y asociar esa identificación con los procesos que actúan en su nombre (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Plazo de notificación desde la constancia | `desde que se tuvo constancia` | Coordinador de incidentes | [Directiva (UE) 2022/2555 (NIS2)](https://eur-lex.europa.eu/eli/dir/2022/2555/oj) · art. 23, apartado 4: los plazos de 24 y 72 horas corren desde que se tuvo constancia del incidente significativo (contrastada con el texto en español de la Directiva (UE) 2022/2555, leído el 2026-12-27 de la copia local descargada de EUR-Lex en una ola previa; fuente no registrada en sources.json); [Reglamento (UE) 2016/679 (RGPD)](https://eur-lex.europa.eu/eli/reg/2016/679/oj) · art. 33(1): las 72 horas corren desde que el responsable tuvo constancia de la violación; si la notificación no se hace en ese plazo, debe ir acompañada de los motivos de la demora (contrastada con el texto en inglés del artículo reproducido en gdpr-info.eu, leído el 2026-12-27; EUR-Lex no fue legible desde el entorno y gdpr-info.eu es una reproducción no oficial; fuente no registrada en sources.json); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.CO-02 (R2): seguir los procedimientos de coordinación establecidos, que incluyen qué se reporta a quién y cuándo, por ejemplo la notificación inicial y las actualizaciones periódicas (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Reclasificación registrada y aprobada | `con motivo y aprobación del responsable` | Coordinador de incidentes | [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MA-04 (R1): llevar y validar el estado de todos los incidentes en curso para identificar los que necesitan más recursos o un cambio de estrategia, e iniciar los cambios necesarios con rapidez (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MA (N1): la gestión de incidentes supervisa las respuestas a todos los incidentes y cambia prioridades y recursos según haga falta (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-5: rastrear y documentar los incidentes; la guía dice que los registros incluyen el estado del incidente y la información necesaria para el análisis forense (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Datos mínimos a terceros con acuerdo | `datos mínimos y acuerdo vigente` | Equipos técnicos y gobierno | [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MA-01 (R2): si corresponde, contactar al proveedor de servicios de respuesta a incidentes de la organización para pedir ayuda (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.CO-03 (R1): compartir información con las partes interesadas de forma segura y acorde con los planes de respuesta y con los acuerdos de intercambio de información, incluidos los contratos con proveedores (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RC.CO-03 (R3): seguir las reglas y los protocolos que definen los contratos para el intercambio de información de incidentes entre la organización y sus proveedores (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Notificación por el rol designado con aprobación | `rol designado y aprobación` | Equipos técnicos y gobierno | [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.CO-02 (R5): avisar a las fuerzas del orden y a los organismos reguladores según los criterios del plan de respuesta y con la aprobación de la dirección, por medio de personas designadas, de forma coherente con la ley y las políticas de la organización (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-6: exigir que el personal reporte los incidentes sospechosos a la capacidad de respuesta dentro de un plazo definido y reportar la información a las partes definidas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [Reglamento (UE) 2016/679 (RGPD)](https://eur-lex.europa.eu/eli/reg/2016/679/oj) · art. 34(1): cuando es probable que la violación de datos personales suponga un alto riesgo para los derechos y libertades de las personas, el responsable la comunica al interesado sin dilación indebida (contrastada con el texto en inglés del artículo reproducido en gdpr-info.eu, leído el 2026-12-27; EUR-Lex no fue legible desde el entorno y gdpr-info.eu es una reproducción no oficial; fuente no registrada en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

El catálogo OSCAL 5.2.0 (copia local) se leyó el 2026-12-27 para AU-3, AU-9, IA-2, IR-4, IR-5, IR-6 e IR-8. Se extrajo el texto del PDF de NIST SP 800-61 Rev. 3 (abril de 2025) y se leyeron los pasajes citados; las descripciones de las subcategorías de CSF 2.0 (DE.AE-06, DE.AE-08, GV.RR-02, RS.MA, RS.CO, RC.CO, RS.AN) se tomaron de la tabla de ese documento y no de la publicación de CSF 2.0. NIS2 se leyó en español en una copia local de la Directiva (UE) 2022/2555 descargada de EUR-Lex en una ola previa. EUR-Lex no devolvió el texto del RGPD desde el entorno: los artículos 33 y 34 se leyeron en inglés en gdpr-info.eu, una reproducción no oficial, y eso se declara en cada cita. Ni NIS2 ni el RGPD están registrados en `sources.json`. No se leyeron ENISA, CISA, ISO/IEC 27035 (de pago) ni la publicación original de CSF 2.0. Convención de lectura: SP 800-61 Rev. 3 enuncia recomendaciones («should»), que aquí se escriben «conviene» o «debería»; NIS2 y el RGPD usan el imperativo («velarán», «notificarán»).

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Matriz de severidad aprobada | IR-4 pide que el rigor y los resultados del manejo sean comparables y predecibles; RS.MA N2 da factores de evaluación del riesgo y RS.MA-03 pide categorizar y priorizar. **Parcial:** ninguna da una matriz con niveles; es del patrón |
| Registro de decisiones obligatorio | IR-5 pide rastrear y documentar los incidentes, AU-3 dice qué contiene un registro y RS.MA R3 pide llevar el estado, las acciones y los pasos siguientes. **Parcial:** que ninguna acción se ejecute sin su decisión registrada es del patrón |
| Notificación según jurisdicción | IR-6 pide reportar a las partes definidas; NIS2 art. 23(4) fija 24 horas para la alerta temprana, 72 para la notificación y un mes para el informe final; el RGPD art. 33(1) fija 72 horas para la autoridad de control; RS.CO-02 R3 pide cumplir las leyes de notificación vigentes. **Parcial:** si NIS2 o el RGPD aplican a una organización y qué régimen le toca lo decide el área legal; los plazos de la prueba son sintéticos |
| Datos excluidos del registro | AU-3 dice qué contiene un registro, AU-9 pide protegerlo y RS.AN-06 pide proteger los registros de respuesta. **Parcial:** ninguna enumera las exclusiones |
| Mando único por incidente | RS.MA-01 C1 propone considerar designar un responsable por incidente, GV.RR-02 R2 pide designar la autoridad necesaria e IR-8 pide designar de forma explícita la responsabilidad. **Parcial:** RS.MA-01 C1 solo propone considerarlo; hacerlo regla y limitar las órdenes a ese responsable es del patrón |
| Declaración por criterios de incidente | DE.AE-08 R1 pide aplicar los criterios de incidente y considerar los falsos positivos; RS.MA-02 R1 pide una revisión preliminar que verifique el incidente y estime la gravedad; IR-8 pide definir los incidentes reportables. **Parcial:** ninguna da los criterios ni la vía por excepción; son del patrón |
| Escalamiento autenticado y con evidencia | DE.AE-06 R1 pide entregar las alertas al personal y a las herramientas de respuesta, RS.AN-07 R1 pide conservar la evidencia según los procedimientos e IA-2 pide autenticar de forma única a los usuarios. **Parcial:** ninguna fija el formato del escalamiento ni su autenticación; es del patrón y del dominio 11 |
| Plazo de notificación desde la constancia | NIS2 art. 23(4) y el RGPD art. 33(1) cuentan los plazos desde que se tuvo constancia; el RGPD pide acompañar de los motivos de la demora una notificación fuera de plazo; RS.CO-02 R2 pide seguir los procedimientos sobre qué se reporta a quién y cuándo. **Parcial:** ninguna dice cómo registrar ese instante ni que el sistema lo use; si equivale al escalamiento del SOC lo decide el área legal |
| Reclasificación registrada y aprobada | RS.MA-04 R1 pide llevar y validar el estado de los incidentes y cambiar la estrategia cuando haga falta, RS.MA N1 habla de cambiar prioridades y recursos e IR-5 pide documentar. **Parcial:** exigir motivo y aprobación del responsable para cambiar la severidad es del patrón |
| Datos mínimos a terceros con acuerdo | RS.MA-01 R2 prevé contactar al proveedor de respuesta, RS.CO-03 R1 pide compartir de forma segura y acorde con los acuerdos de intercambio y RC.CO-03 R3 pide seguir las reglas de los contratos con proveedores. **Parcial:** la lista de campos mínimos es del patrón |
| Notificación por el rol designado con aprobación | RS.CO-02 R5 pide avisar a las autoridades según los criterios del plan, con aprobación de la dirección y por medio de personas designadas; IR-6 pide reportar a las partes definidas; el RGPD art. 34(1) pide comunicar la violación al interesado cuando hay un alto riesgo probable. **Parcial:** qué rol notifica a quién lo define la organización con su área legal |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Matriz de severidad aprobada | `aprobada` | la severidad se asigna con una matriz aprobada de impacto y alcance | Dos analistas clasifican distinto el mismo incidente y la respuesta llega tarde o se exagera. | Una matriz rígida puede no cubrir un caso atípico; se compensa con una excepción registrada. **Parcial:** SP 800-61 Rev. 3 da factores de evaluación y pide priorizar, no una matriz con niveles; la matriz y sus niveles son del patrón. | V01 |
| Registro de decisiones obligatorio | `requerido` | cada decisión se registra con quién, cuándo y por qué | Decisiones sin rastro; nadie puede reconstruir qué se hizo ni por qué. | El registro demora las acciones urgentes; se compensa con plantillas breves. **Parcial:** IR-5 y RS.MA piden rastrear y documentar el incidente; que ninguna acción se ejecute sin su decisión registrada es del patrón. | V02 |
| Notificación según jurisdicción | `por jurisdicción` | las notificaciones externas siguen los plazos y destinatarios de cada jurisdicción | Una notificación legal vence sin que nadie lo note. | Mantener la tabla de jurisdicciones cuesta y exige revisión legal. **Parcial:** NIS2 y el RGPD fijan plazos para las entidades y los casos a los que se aplican; si una organización está sujeta y qué régimen le corresponde lo decide el área legal. Los plazos de la prueba son sintéticos y no sustituyen esa decisión. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. Ninguna fuente enumera las exclusiones. | V04 |
| Mando único por incidente | `un responsable por incidente` | cada incidente tiene un solo responsable con autoridad, y solo él da órdenes o transfiere el mando | Tres personas dan órdenes contradictorias y nadie responde por el resultado. | Un solo mando puede ser un cuello de botella si no está disponible; se compensa con un traspaso registrado. **Parcial:** RS.MA-01 C1 pide considerar designar un responsable; hacerlo una regla y limitar las órdenes a él es del patrón. | V05 |
| Declaración por criterios de incidente | `por criterios` | un incidente se declara cuando el evento cumple los criterios definidos y se registra quién y con qué criterio lo declaró | Se declaran incidentes que no lo son, o no se declara uno real y la respuesta no arranca. | Criterios estrictos retrasan la declaración de un incidente nuevo; se compensa con una vía de declaración por excepción registrada. **Parcial:** DE.AE-08 pide aplicar criterios definidos pero no los da; los criterios y la vía por excepción son del patrón. | V06 |
| Escalamiento autenticado y con evidencia | `autenticado y con evidencia` | solo escala quien está identificado como parte del SOC, y cada escalamiento trae su evidencia | Un escalamiento falso dispara o frena una declaración, o llega sin evidencia y no se puede verificar. | Exigir la evidencia demora el primer aviso; se compensa con un aviso inicial mínimo y la evidencia en el siguiente paso. **Parcial:** DE.AE-06 y RS.AN-07 tratan de entregar alertas y conservar evidencia; ninguna fuente leída fija el formato del escalamiento ni su autenticación. Es del patrón y del dominio 11. | V07 |
| Plazo de notificación desde la constancia | `desde que se tuvo constancia` | el plazo se cuenta desde que la organización tuvo constancia, no desde que se declaró el incidente, y una notificación tardía lleva los motivos de la demora | El plazo se cuenta desde la declaración, ya está vencido sin que nadie lo vea, y se notifica tarde sin motivo. | Contar desde la constancia adelanta los plazos y presiona al equipo; se compensa con avisos antes del vencimiento. **Parcial:** las normas hablan de tener constancia; cómo se registra ese instante, y que el sistema lo use para calcular los plazos, es del patrón. Si el instante de constancia coincide con la escalación del SOC lo decide el área legal. | V08 |
| Reclasificación registrada y aprobada | `con motivo y aprobación del responsable` | cambiar la severidad exige un motivo y la aprobación del responsable del incidente, y queda en el historial | Se baja la severidad sin motivo para evitar escalar o notificar, o se cambia sin dejar rastro. | Exigir aprobación enlentece un cambio urgente; se compensa con un aprobador suplente. **Parcial:** RS.MA-04 pide seguir el estado y cambiar la estrategia; exigir motivo y aprobación del responsable para cambiar la severidad es del patrón. | V09 |
| Datos mínimos a terceros con acuerdo | `datos mínimos y acuerdo vigente` | a un proveedor o tercero solo se le comparte lo mínimo necesario y con un acuerdo de intercambio vigente | Se comparte con un tercero más de lo necesario o sin contrato, y la información se filtra. | Exigir el acuerdo antes de compartir demora la ayuda externa en una emergencia; se compensa con acuerdos previos con los proveedores de respuesta. **Parcial:** las fuentes piden respetar los acuerdos y los contratos; la lista de campos mínimos es del patrón y depende del dominio 03. | V10 |
| Notificación por el rol designado con aprobación | `rol designado y aprobación` | una notificación a una autoridad o a los afectados la hace el rol designado y con la aprobación de la dirección | Notifica quien no corresponde, sin aprobación y con datos de más, o no notifica nadie porque nadie se siente responsable. | La aprobación demora la notificación; se compensa con un aprobador suplente y con plazos que avisan antes. **Parcial:** RS.CO-02 R5 pide personas designadas y aprobación de la dirección; qué rol notifica a quién lo define la organización con su área legal. | V11 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Coordinador de incidentes | [Parámetros del componente](config.yaml) | [Matriz de severidad aprobada](Validacion.md#v01)<br>[Registro de decisiones obligatorio](Validacion.md#v02)<br>[Mando único por incidente](Validacion.md#v05)<br>[Declaración por criterios de incidente](Validacion.md#v06)<br>[Plazo de notificación desde la constancia](Validacion.md#v08)<br>[Reclasificación registrada y aprobada](Validacion.md#v09) |
| Equipos técnicos y gobierno | [Parámetros del componente](config.yaml) | [Notificación según jurisdicción](Validacion.md#v03)<br>[Datos mínimos a terceros con acuerdo](Validacion.md#v10)<br>[Notificación por el rol designado con aprobación](Validacion.md#v11) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04) |
| SOC | [Parámetros del componente](config.yaml) | [Escalamiento autenticado y con evidencia](Validacion.md#v07) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_coordinacion_simulada.py`](pruebas/test_coordinacion_simulada.py) | Criterio de V01 a V11 contra un coordinador de incidentes simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), con escalamientos, incidentes, plazos, acuerdos y notificaciones sintéticos en memoria y un reloj de horas fijado por la prueba, y contra variantes defectuosas de `config.yaml`. No hay SOC, proveedor, autoridad ni afectado reales: ninguna prueba notifica a nadie ni comparte nada con un tercero. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1 y datos en memoria
```

## Operación y escenarios de fallo

- Canal primario no disponible: canal alternativo.
- Autoridad ausente: suplente definido; el traspaso del mando queda registrado.
- Incidente que cambia de severidad: reclasificar con motivo y aprobación, y registrar.
- Plazo por vencer: el responsable del régimen recibe un aviso antes; si vence, la notificación lleva los motivos de la demora.
- Duda sobre si hay constancia o sobre qué régimen aplica: se consulta al área legal y se registra la decisión.
- Escalamiento sin evidencia: se pide la evidencia al SOC; si es urgente, se declara por la vía de excepción registrada.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0, SP 800-61 Rev. 3 y NIS2 con su texto y el RGPD con una reproducción no oficial (ver «Qué respalda cada cita y qué falta»). OWASP no aplica: el patrón no es una API. ENISA, CISA e ISO/IEC 27035 no se leyeron. NIS2 y el RGPD son fuentes no registradas en `sources.json`.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables. Los plazos de 24, 72 horas y un mes de la prueba son sintéticos y se tomaron de los artículos citados.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real. El simulador comprueba que `config.yaml` active las reglas del patrón, no que un coordinador real las cumpla. Quedan manuales la matriz real (V01), el registro real del incidente (V02), qué régimen aplica a la organización (V03), el registro real (V04), la designación real del responsable (V05), los criterios reales de incidente (V06), la autenticación real del SOC (V07), cuándo hubo constancia en un caso real (V08), el historial real (V09), la lista real de campos mínimos y los acuerdos (V10) y el rol notificador y la aprobación real (V11).
- **No modelado:** el informe final y los informes intermedios de NIS2, el contenido de las notificaciones, la comunicación a los afectados, los incidentes que involucran a los propios responsables y las obligaciones de otras jurisdicciones.
- **Dependencia con el dominio 11:** el formato del ticket y la autenticación del SOC. Solo se registra.
- **Dependencia con el dominio 03:** los acuerdos de intercambio con proveedores y los contratos. Solo se registra.
- **Relación con otros patrones del dominio 12:** Comité de crisis y comunicaciones alternativas decide cuándo un incidente pasa a ser una crisis y cómo se comunica; este patrón declara el incidente y lleva la coordinación y las notificaciones. Aislamiento reversible y verificación ejecuta las acciones de contención que este patrón autoriza.
- **Citas:** no tuvieron revisión independiente.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.

## Adopción

1. Aprobar la matriz y los criterios de incidente.
2. Definir los roles, el responsable por incidente y los suplentes.
3. Acordar con el área legal qué régimen aplica, cuándo hay constancia y quién notifica.
4. Acordar con el SOC el formato del escalamiento y su autenticación.
5. Acordar con los proveedores los campos mínimos y el acuerdo de intercambio.
6. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AU-3, AU-9, IA-2, IR-4, IR-5, IR-6 e IR-8. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-27; la página de csrc.nist.gov no se leyó.
- [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final): DE.AE-06, DE.AE-08, GV.RR-02, RS.MA, RS.MA-01 a RS.MA-04, RS.CO-02, RS.CO-03, RC.CO-03, RS.AN-06 y RS.AN-07. Se leyeron los pasajes citados del PDF el 2026-12-27.
- [Directiva (UE) 2022/2555 (NIS2)](https://eur-lex.europa.eu/eli/dir/2022/2555/oj) (fuente no registrada en sources.json): artículo 23 (se citó el apartado 4), leído en español en una copia local descargada de EUR-Lex.
- [Reglamento (UE) 2016/679 (RGPD)](https://eur-lex.europa.eu/eli/reg/2016/679/oj) (fuente no registrada en sources.json): artículos 33(1) y 34(1), leídos en inglés en gdpr-info.eu, una reproducción no oficial, porque EUR-Lex no fue legible desde el entorno.
- [OSA SP-036 Incident Response](../../../../osa/patterns/sp-036.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-036/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta local. Es el equivalente más cercano: trata de la respuesta a incidentes de punta a punta. Trae T-IR-002 (una brecha que exige notificar dentro de plazos definidos; IR-06, IR-04, AU-06, PM-14) y marca IR-04, IR-05, IR-06 e IR-08 como controles críticos. Coincide con este patrón en IR-4, IR-5, IR-6 e IR-8.
- Los demás valores (el mando único, la declaración por criterios, el escalamiento autenticado, la reclasificación aprobada, los datos mínimos y la notificación por el rol designado) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
