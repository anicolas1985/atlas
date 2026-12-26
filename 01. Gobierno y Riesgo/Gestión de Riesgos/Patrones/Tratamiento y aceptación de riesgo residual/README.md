# Tratamiento y aceptación de riesgo residual

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Un riesgo se evalúa con una escala aprobada y una severidad que sale del inventario, se trata y, si se acepta, lo acepta una autoridad con delegación vigente, distinta de quien lo pidió, con justificación y fecha de expiración; al vencer o ante un cambio relevante vuelve a evaluarse.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-23, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Escala aprobada, evaluación estructurada, tratamiento, autoridad de aceptación y expiración obligatoria |
| Alcance ampliado (versión 0.2) | Una escala por evaluación, dueño del riesgo, severidad según el activo, delegación registrada y vigente, separación entre solicitante y aprobador, aprobador autenticado, justificación, plazo máximo, efecto y aviso previo de la expiración, reevaluación ante cambios, otorgamiento de la delegación, respuesta mínima, nueve campos del evento y registro sin ediciones |
| Fuera de alcance | Cálculo cuantitativo avanzado de riesgo |
| Fuera de alcance ampliado (versión 0.2) | El inventario de activos y su clasificación, el escaneo y la gestión de vulnerabilidades que originan los cambios, el plan de acciones y hitos de la mitigación, el registro corporativo de riesgos y los sistemas reales de aprobación, directorio y comité |

## Aplicabilidad

**Úsalo cuando:** los riesgos se aceptan de hecho por inacción, sin dueño, sin límite de tiempo y con escalas no comparables.

**No lo uses (o adáptalo) cuando:** no hay un proceso de riesgo ni autoridades definidas.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un servicio crítico tiene una vulnerabilidad sin corregir. Nadie la acepta formalmente: simplemente queda en la lista. Dos años después, una auditoría pregunta quién aceptó ese riesgo y hasta cuándo; nadie lo sabe, y la escala usada por cada equipo es distinta.

**La idea.** El dueño del servicio describe el escenario con una escala aprobada y la severidad sale del inventario, no de lo que él declare. El evaluador comprueba activo, fuentes, impacto y controles existentes. Si se decide aceptar el riesgo, lo acepta una autoridad con delegación vigente para esa severidad, distinta de quien lo pidió, con justificación y con una fecha de expiración dentro de un máximo. Al vencer, o ante un cambio relevante, el riesgo vuelve a evaluarse, y cada decisión deja un evento con su aprobador que nadie edita.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se evalúa el riesgo con una escala única**

El dueño describe el escenario sobre un activo del inventario y el evaluador lo mide con la escala aprobada, considerando los controles existentes; la severidad sale del inventario.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SV["Dueño del servicio<br/>&nbsp;"]
  A["👤 Dueño de servicio<br/>describe el escenario"]
 end
 subgraph RIE["Gestión de riesgos<br/>&nbsp;"]
  B["🛡 Evaluación de riesgo<br/>escala, activo, controles"]
  ESC[/"📏 Escala de riesgo aprobada"/]
 end
 subgraph REG["Registro y seguimiento<br/>&nbsp;"]
  AS[("🗂 Inventario de activos<br/>criticidad y dueño")]
 end
 A -->|"F05 · identificar activo y dueño"| AS
 A -->|"F01 · evaluación"| B
 B -->|"F06 · medir con la escala aprobada"| ESC
 style SV fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style RIE fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style REG fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Dueño de servicio → Inventario de activos | Consulta de inventario | asset_id, criticidad, dueño | 🔒 interno | El evaluador comprueba que el activo exista y tenga dueño; la criticidad la fija el inventario y no lo que declare el dueño del servicio. |
| F01 | Dueño de servicio → Evaluación de riesgo | Formulario estructurado | asset_id, scenario, impact, exposure | 🔒 interno | El evaluador comprueba activo, fuentes, impacto y control existente; no suma escalas distintas. |
| F06 | Evaluación de riesgo → Escala de riesgo aprobada | Lectura de escala | impacto, probabilidad, versión de escala | 🔒 interno | Se rechaza una escala no aprobada |

**2. Se trata o se acepta con autoridad**

El riesgo residual se acepta solo por la autoridad que corresponde a su severidad, con delegación vigente, con justificación y siempre con fecha de expiración.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SV["Dueño del servicio<br/>&nbsp;"]
  A["👤 Dueño de servicio<br/>describe el escenario"]
 end
 subgraph RIE["Gestión de riesgos<br/>&nbsp;"]
  B["🛡 Evaluación de riesgo<br/>escala, activo, controles"]
  AU["✅ Autoridad de aceptación<br/>delegada por severidad"]
 end
 subgraph REG["Registro y seguimiento<br/>&nbsp;"]
  C[("⚙ Registro y tratamiento<br/>tratamiento y aceptación")]
 end
 B -->|"F07 · solicitar aceptación"| AU
 B -->|"F02 · tratamiento y aceptación"| C
 B -->|"F03 · resultado"| A
 style SV fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style RIE fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style REG fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Evaluación de riesgo → Autoridad de aceptación | Solicitud de aceptación | risk_id, riesgo residual, tratamiento | 🔒 interno | La autoridad verifica que su delegación cubra esa severidad, esté vigente y que no haya pedido la aceptación ella misma. |
| F02 | Evaluación de riesgo → Registro y tratamiento | Flujo de tratamiento | risk_id, residual_rating, treatment, acceptance_expiry | 🔒 interno | El dueño y la autoridad verifican el riesgo residual, la justificación y la fecha de expiración. |
| F03 | Evaluación de riesgo → Dueño de servicio | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Seguimiento y expiración**

El registro conserva decisión y fecha; al acercarse la expiración se avisa, al vencer o ante un cambio relevante se vuelve a evaluar.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SV["Dueño del servicio<br/>&nbsp;"]
  A["👤 Dueño de servicio<br/>describe el escenario"]
 end
 subgraph RIE["Gestión de riesgos<br/>&nbsp;"]
  B["🛡 Evaluación de riesgo<br/>escala, activo, controles"]
 end
 subgraph REG["Registro y seguimiento<br/>&nbsp;"]
  C[("⚙ Registro y tratamiento<br/>tratamiento y aceptación")]
  L[("🗄 Registro protegido")]
  EXP{{"⏱ Alerta de expiración"}}
 end
 C -->|"F08 · programar expiración"| EXP
 A -->|"F11 · informar un cambio relevante"| C
 B -.->|"F04 · decisión y correlación"| L
 style SV fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style RIE fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style REG fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Registro y tratamiento → Alerta de expiración | Evento programado | risk_id, acceptance_expiry | 🔒 interno | Toda aceptación tiene fecha; sin fecha, el registro la rechaza. Vencida, la aceptación deja de valer. |
| F11 | Dueño de servicio → Registro y tratamiento | Aviso de cambio | risk_id, tipo de cambio, actor_ref | 🔒 interno | Un cambio relevante (criticidad del activo, explotación activa) reabre la aceptación; uno menor no. |
| F04 | Evaluación de riesgo → Registro protegido | Canal de auditoría aprobado | timestamp, correlation_id, subject_ref, decisión, reason_code, policy_version, operation, object_ref, approver_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |

**4. Se delega la autoridad de aceptación**

La función ejecutiva de riesgo otorga las delegaciones con un vencimiento; solo acepta quien tiene una delegación vigente.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph RIE["Gestión de riesgos<br/>&nbsp;"]
  RX["👤 Función ejecutiva de riesgo<br/>otorga las delegaciones"]
 end
 subgraph REG["Registro y seguimiento<br/>&nbsp;"]
  DEL[("📜 Registro de delegaciones<br/>persona, rol y vencimiento")]
 end
 RX -->|"F09 · otorgar una delegación"| DEL
 style RIE fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style REG fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F09 | Función ejecutiva de riesgo → Registro de delegaciones | Alta de delegación | persona, rol, vencimiento, emisor_ref | 🔒 interno | Solo la función ejecutiva de riesgo otorga una delegación, y lleva un vencimiento dentro del máximo. |

_Zonas: 🟥 Zona no confiable · 🟨 Gobierno y decisión · 🟪 Datos. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F11 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Dueño de servicio<br/>describe el escenario
 participant n_B as 🛡 Evaluación de riesgo<br/>escala, activo, controles
 participant n_ESC as 📏 Escala de riesgo aprobada
 participant n_AU as ✅ Autoridad de aceptación<br/>delegada por severidad
 participant n_RX as 👤 Función ejecutiva de riesgo<br/>otorga las delegaciones
 participant n_AS as 🗂 Inventario de activos<br/>criticidad y dueño
 participant n_C as ⚙ Registro y tratamiento<br/>tratamiento y aceptación
 participant n_DEL as 📜 Registro de delegaciones<br/>persona, rol y vencimiento
 participant n_L as 🗄 Registro protegido
 participant n_EXP as ⏱ Alerta de expiración
 rect rgb(224,242,254)
 Note over n_A,n_AS: 1. Se evalúa el riesgo con una escala única
 n_A->>n_AS: F05 · identificar activo y dueño
 n_A->>n_B: F01 · evaluación
 n_B->>n_ESC: F06 · medir con la escala aprobada
 end
 rect rgb(236,253,245)
 Note over n_A,n_C: 2. Se trata o se acepta con autoridad
 n_B->>n_AU: F07 · solicitar aceptación
 n_B->>n_C: F02 · tratamiento y aceptación
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_A,n_EXP: 3. Seguimiento y expiración
 n_C->>n_EXP: F08 · programar expiración
 n_A->>n_C: F11 · informar un cambio relevante
 n_B-->>n_L: F04 · decisión y correlación
 end
 rect rgb(245,243,255)
 Note over n_RX,n_DEL: 4. Se delega la autoridad de aceptación
 n_RX->>n_DEL: F09 · otorgar una delegación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una aceptación

El dueño del servicio describe el escenario sobre un activo del inventario (F05, F01). La evaluación rechaza una escala que nadie aprobó, la que mezcla escalas distintas para impacto y probabilidad y el activo sin dueño; la severidad sale de la criticidad del inventario y no de lo que declare el dueño (F06). Si la decisión es aceptar, la solicitud llega a la autoridad (F07): el aprobador entra con una sesión, su rol sale del registro de delegaciones y no de lo que diga la petición, su delegación debe estar vigente y cubrir esa severidad, y no puede ser quien pidió la aceptación.

El tratamiento registra el riesgo residual, la justificación y la fecha de expiración, que no supera el máximo (F02). El dueño recibe el identificador, la decisión y un código de motivo, sin el umbral que decide qué autoridad aprueba (F03). Al acercarse la fecha sale un aviso (F08); al vencer, o si el dueño informa un cambio relevante como una criticidad mayor (F11), la aceptación deja de valer y el riesgo vuelve a evaluarse. La función ejecutiva de riesgo otorga las delegaciones con un vencimiento (F09). Cada decisión deja un evento con su aprobador, sin credenciales ni tokens, que el registro no admite editar (F04).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Describir"]
  direction TB
  sp1[" "]:::sep
  c1_1["Escala de riesgo aprobada"]:::ctl
  c1_2["Una escala por evaluación"]:::ctl
  c1_3["Dueño del riesgo"]:::ctl
  c1_4["Severidad según el activo"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3 ~~~ c1_4
 end
 subgraph S2["2 · Decidir tratamiento"]
  direction TB
  sp2[" "]:::sep
  c2_1["Autoridad de aceptación delegada"]:::ctl
  c2_2["Delegación registrada y vigente"]:::ctl
  c2_3["Otorgamiento de la delegación"]:::ctl
  c2_4["Aprobador autenticado"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3 ~~~ c2_4
 end
 subgraph S3["3 · Aceptar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Separación entre solicitante y aprobador"]:::ctl
  c3_2["Justificación de la aceptación"]:::ctl
  c3_3["Expiración de la aceptación"]:::ctl
  c3_4["Plazo máximo de la aceptación"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3 ~~~ c3_4
 end
 subgraph S4["4 · Registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Datos excluidos del registro"]:::ctl
  c4_2["Respuesta mínima al dueño del servicio"]:::ctl
  c4_3["Campos del evento de decisión"]:::ctl
  c4_4["Registro de decisiones sin edición"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3 ~~~ c4_4
 end
 subgraph S5["5 · Seguir y reevaluar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Efecto de la expiración"]:::ctl
  c5_2["Aviso previo a la expiración"]:::ctl
  c5_3["Reevaluación ante cambios"]:::ctl
  sp5 ~~~ c5_1 ~~~ c5_2 ~~~ c5_3
 end
 S1 --> S2 --> S3 --> S4 --> S5
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S5 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c1_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v19" "Abrir en el repositorio" _blank
 click c2_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v17" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v16" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v18" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v13" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Escalas distintas que no se pueden comparar"]:::amen
  g1_2["El riesgo no tiene dueño"]:::amen
  g1_3["Un riesgo crítico lo acepta quien no tiene autoridad"]:::amen
  g1_4["Un riesgo aceptado nunca se revisa"]:::amen
  g1_5["Se miden impacto y probabilidad en escalas distintas"]:::amen
  g1_6["El dueño declara una severidad menor que la del activo"]:::amen
  g1_7["Quien pidió la aceptación la aprueba él mismo"]:::amen
  g1_8["La aceptación tiene un plazo tan largo que es permanente"]:::amen
  g1_9["Una aceptación vencida sigue valiendo"]:::amen
  g1_10["El aviso de expiración no sale"]:::amen
  g1_11["No se sabe por qué se aceptó el riesgo"]:::amen
  g1_12["Un cambio relevante no reabre la aceptación"]:::amen
  g1_13["Acepta quien no tiene delegación vigente"]:::amen
  g1_14["La respuesta revela el umbral de autoridad"]:::amen
  g1_15["No se puede demostrar quién aprobó"]:::amen
  g1_16["Alguien se hace pasar por la autoridad"]:::amen
  g1_17["Se edita o se borra una decisión"]:::amen
  g1_18["Alguien se otorga una delegación o no vence"]:::amen
  g1_19["El registro guarda credenciales o tokens"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14 ~~~ g1_15 ~~~ g1_16 ~~~ g1_17 ~~~ g1_18 ~~~ g1_19
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-37, 800-39, 800-30, IR 8286 y CSF 2.0 con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · RA-3"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · PM-9"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · RA-7"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · PM-10"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · PM-29"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · CA-6"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · IA-2"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · AU-9"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · AU-10"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_14["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_15["NIST SP 800-37 Rev. 2 · tareas R-3 y R-4"]:::fund
  g2_16["NIST SP 800-39 · respuesta al riesgo"]:::fund
  g2_17["NIST SP 800-30 Rev. 1 · escalas de evaluación"]:::fund
  g2_18["NIST IR 8286 · registro de riesgos"]:::fund
  g2_19["NIST CSF 2.0 · GV.RM, GV.RR e ID.RA"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14 ~~~ g2_15 ~~~ g2_16 ~~~ g2_17 ~~~ g2_18 ~~~ g2_19
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v15" "Abrir en el repositorio" _blank
 click g1_15 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v16" "Abrir en el repositorio" _blank
 click g1_16 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v17" "Abrir en el repositorio" _blank
 click g1_17 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v18" "Abrir en el repositorio" _blank
 click g1_18 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v19" "Abrir en el repositorio" _blank
 click g1_19 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_15 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_16 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_17 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_18 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_19 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Describir** — _¿Qué escenario y de quién?_<br>Si falla: riesgos mal formulados.
- **2 · Decidir tratamiento** — _¿Mitigar, transferir, aceptar y quién decide?_<br>Si falla: inacción disfrazada.
- **3 · Aceptar** — _¿Quién y hasta cuándo?_<br>Si falla: aceptaciones eternas.
- **4 · Registrar** — _¿Queda rastro?_<br>Si falla: sin trazabilidad.
- **5 · Seguir y reevaluar** — _¿Cuándo vuelve a decidirse?_<br>Si falla: aceptaciones vencidas que siguen valiendo.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Describir | Escala de riesgo aprobada | [Validacion.md#v01](Validacion.md#v01) |
|  | Una escala por evaluación | [Validacion.md#v05](Validacion.md#v05) |
|  | Dueño del riesgo | [Validacion.md#v06](Validacion.md#v06) |
|  | Severidad según el activo | [Validacion.md#v07](Validacion.md#v07) |
| 2 · Decidir tratamiento | Autoridad de aceptación delegada | [Validacion.md#v02](Validacion.md#v02) |
|  | Delegación registrada y vigente | [Validacion.md#v14](Validacion.md#v14) |
|  | Otorgamiento de la delegación | [Validacion.md#v19](Validacion.md#v19) |
|  | Aprobador autenticado | [Validacion.md#v17](Validacion.md#v17) |
| 3 · Aceptar | Separación entre solicitante y aprobador | [Validacion.md#v08](Validacion.md#v08) |
|  | Justificación de la aceptación | [Validacion.md#v12](Validacion.md#v12) |
|  | Expiración de la aceptación | [Validacion.md#v03](Validacion.md#v03) |
|  | Plazo máximo de la aceptación | [Validacion.md#v09](Validacion.md#v09) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
|  | Respuesta mínima al dueño del servicio | [Validacion.md#v15](Validacion.md#v15) |
|  | Campos del evento de decisión | [Validacion.md#v16](Validacion.md#v16) |
|  | Registro de decisiones sin edición | [Validacion.md#v18](Validacion.md#v18) |
| 5 · Seguir y reevaluar | Efecto de la expiración | [Validacion.md#v10](Validacion.md#v10) |
|  | Aviso previo a la expiración | [Validacion.md#v11](Validacion.md#v11) |
|  | Reevaluación ante cambios | [Validacion.md#v13](Validacion.md#v13) |

**Riesgos cubiertos:** [Escalas distintas que no se pueden comparar](Validacion.md#v01) · [El riesgo no tiene dueño](Validacion.md#v06) · [Un riesgo crítico lo acepta quien no tiene autoridad](Validacion.md#v02) · [Un riesgo aceptado nunca se revisa](Validacion.md#v03) · [Se miden impacto y probabilidad en escalas distintas](Validacion.md#v05) · [El dueño declara una severidad menor que la del activo](Validacion.md#v07) · [Quien pidió la aceptación la aprueba él mismo](Validacion.md#v08) · [La aceptación tiene un plazo tan largo que es permanente](Validacion.md#v09) · [Una aceptación vencida sigue valiendo](Validacion.md#v10) · [El aviso de expiración no sale](Validacion.md#v11) · [No se sabe por qué se aceptó el riesgo](Validacion.md#v12) · [Un cambio relevante no reabre la aceptación](Validacion.md#v13) · [Acepta quien no tiene delegación vigente](Validacion.md#v14) · [La respuesta revela el umbral de autoridad](Validacion.md#v15) · [No se puede demostrar quién aprobó](Validacion.md#v16) · [Alguien se hace pasar por la autoridad](Validacion.md#v17) · [Se edita o se borra una decisión](Validacion.md#v18) · [Alguien se otorga una delegación o no vence](Validacion.md#v19) · [El registro guarda credenciales o tokens](Validacion.md#v04)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-37, 800-39, 800-30, IR 8286 y CSF 2.0 con su texto):** [NIST SP 800-53 Rev.5 · RA-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PM-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · RA-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PM-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PM-29](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-37 Rev. 2 · tareas R-3 y R-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-39 · respuesta al riesgo](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-30 Rev. 1 · escalas de evaluación](README.md#estándares-y-fundamentos-técnicos) · [NIST IR 8286 · registro de riesgos](README.md#estándares-y-fundamentos-técnicos) · [NIST CSF 2.0 · GV.RM, GV.RR e ID.RA](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | T · Manipulación | El dueño declara una criticidad o una severidad menor que la del inventario para que lo acepte una autoridad inferior | La severidad sale de la criticidad del activo en el inventario | Severidad según el activo | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F05 | R · Repudio | El activo no tiene dueño y nadie responde por el riesgo | Dueño obligatorio del activo | Dueño del riesgo | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Escalas distintas que no se pueden comparar | Escala aprobada única | Escala de riesgo aprobada | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | El impacto y la probabilidad se miden en escalas distintas y se combinan | Una escala por evaluación | Una escala por evaluación | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F01 | R · Repudio | El riesgo no tiene dueño | Dueño obligatorio del servicio | Dueño del riesgo | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F07 | S · Suplantación | Alguien se hace pasar por la autoridad de aceptación | Sesión autenticada del aprobador; el rol sale del registro de delegaciones | Aprobador autenticado | [V17](Validacion.md#v17) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | Acepta quien no tiene una delegación registrada o la tiene vencida | Delegación registrada y vigente para esa severidad | Delegación registrada y vigente | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | Quien pidió la aceptación la aprueba él mismo | El aprobador es distinto del solicitante y del dueño del riesgo | Separación entre solicitante y aprobador | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Un riesgo crítico lo acepta quien no tiene autoridad | Autoridad de aceptación delegada | Autoridad de aceptación delegada | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F02 | R · Repudio | Un riesgo aceptado nunca se revisa | Expiración obligatoria | Expiración de la aceptación | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | La fecha de expiración es tan lejana que equivale a una aceptación permanente | Plazo máximo de la aceptación | Plazo máximo de la aceptación | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F02 | R · Repudio | No se sabe por qué se aceptó el riesgo | Justificación obligatoria de quien aprueba | Justificación de la aceptación | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F08 | E · Elevación de privilegios | Una aceptación vencida sigue valiendo y el riesgo queda aceptado sin que nadie lo decida | Al vencer, el riesgo vuelve a evaluación | Efecto de la expiración | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F08 | D · Denegación de servicio | El aviso previo no sale y la aceptación vence sin que nadie la revise | Aviso con tiempo antes del vencimiento | Aviso previo a la expiración | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F11 | T · Manipulación | Una aceptación sigue vigente sobre un riesgo que ya no es el que se aceptó | Un cambio relevante reabre la aceptación | Reevaluación ante cambios | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación y qué umbral decide la autoridad | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al dueño del servicio | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó, quién la aprobó y por qué | Evento correlacionado por decisión, con los nueve campos y el aprobador | Campos del evento de decisión | [V16](Validacion.md#v16) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | T · Manipulación | Se edita o se borra la decisión después de tomada | El registro solo admite anexar eventos | Registro de decisiones sin edición | [V18](Validacion.md#v18) | escrito en parte, no ejecutado |
| F09 | E · Elevación de privilegios | Alguien que no es la función ejecutiva se otorga o amplía una delegación | Solo la función ejecutiva de riesgo otorga delegaciones | Otorgamiento de la delegación | [V19](Validacion.md#v19) | escrito en parte, no ejecutado |
| F09 | T · Manipulación | La delegación no tiene vencimiento y queda como un permiso permanente | Vencimiento obligatorio y máximo | Otorgamiento de la delegación | [V19](Validacion.md#v19) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio.** Se analizan nueve de los diez flujos. Son administrativos F07 (solicitar y aprobar la aceptación de un riesgo), F02 (registrar la aceptación y su plazo), F09 (otorgar una delegación de autoridad) y F08 (programar la expiración y el aviso). Cruzan el límite de confianza del dueño del servicio, que se modela como zona no confiable porque declara datos que le convienen, F05, F01, F11 y F03. F04 es el registro de decisiones, con identidades. F06 va como `sin_stride`.

**Etiquetas STRIDE.** La fila de F01 sobre la mezcla de escalas es manipulación: se combinan valores que no son comparables. La de F05 sobre la severidad declarada a la baja es manipulación sobre el dato que decide quién aprueba. La de F08 sobre la aceptación vencida que sigue valiendo es elevación de privilegios: un permiso sobrevive a su fecha. La de F08 sobre el aviso que no sale es denegación, porque la revisión no ocurre. La de F11 sobre el cambio que no reabre la aceptación es manipulación, porque la decisión queda apoyada en un riesgo que ya no es el aceptado. Las dos de F09 son elevación de privilegios (quien no corresponde delega) y manipulación (la delegación no vence).

**Filas reasignadas y nuevas.** La fila de F01 «El riesgo no tiene dueño» citaba «Escala de riesgo aprobada» (V01), que no la sostiene: ahora cita «Dueño del riesgo» (V06). La de F03 y la primera de F04 citaban «Datos excluidos del registro» (V04) para una respuesta con detalle y para la falta de evidencia de la decisión: ahora citan «Respuesta mínima al dueño del servicio» (V15) y «Campos del evento de decisión» (V16); V04 conserva las credenciales y los tokens. Se conservan las filas de F01 sobre las escalas (V01) y de F02 sobre la autoridad (V02) y la expiración (V03). Son nuevas las demás filas de F05, F01, F07, F02, F08, F11, F04 y F09.

### Flujos sin análisis STRIDE

**F06 (Evaluación de riesgo → Escala de riesgo aprobada, «medir con la escala aprobada»).** La lectura viaja entre dos componentes de la misma zona («Gestión de riesgos»): no cruza un límite de confianza, no lleva secretos ni datos sensibles y no es una operación administrativa. Lo que importa de esta lectura, que la evaluación use una escala aprobada y la misma para impacto y probabilidad, se prueba donde llega la evaluación, en F01 (V01 y V05). **Riesgo residual:** una escala aprobada que alguien modifica sin cambiar su versión pasaría la lectura sin un control en este flujo; ningún caso prueba el proceso real de aprobación de la escala.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Dueño de servicio → Inventario de activos | Consulta de inventario | asset_id, criticidad, dueño | 🔒 interno | El evaluador comprueba que el activo exista y tenga dueño; la criticidad la fija el inventario y no lo que declare el dueño del servicio. |
| F01 | Dueño de servicio → Evaluación de riesgo | Formulario estructurado | asset_id, scenario, impact, exposure | 🔒 interno | El evaluador comprueba activo, fuentes, impacto y control existente; no suma escalas distintas. |
| F06 | Evaluación de riesgo → Escala de riesgo aprobada | Lectura de escala | impacto, probabilidad, versión de escala | 🔒 interno | Se rechaza una escala no aprobada |
| F07 | Evaluación de riesgo → Autoridad de aceptación | Solicitud de aceptación | risk_id, riesgo residual, tratamiento | 🔒 interno | La autoridad verifica que su delegación cubra esa severidad, esté vigente y que no haya pedido la aceptación ella misma. |
| F02 | Evaluación de riesgo → Registro y tratamiento | Flujo de tratamiento | risk_id, residual_rating, treatment, acceptance_expiry | 🔒 interno | El dueño y la autoridad verifican el riesgo residual, la justificación y la fecha de expiración. |
| F08 | Registro y tratamiento → Alerta de expiración | Evento programado | risk_id, acceptance_expiry | 🔒 interno | Toda aceptación tiene fecha; sin fecha, el registro la rechaza. Vencida, la aceptación deja de valer. |
| F11 | Dueño de servicio → Registro y tratamiento | Aviso de cambio | risk_id, tipo de cambio, actor_ref | 🔒 interno | Un cambio relevante (criticidad del activo, explotación activa) reabre la aceptación; uno menor no. |
| F03 | Evaluación de riesgo → Dueño de servicio | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Evaluación de riesgo → Registro protegido | Canal de auditoría aprobado | timestamp, correlation_id, subject_ref, decisión, reason_code, policy_version, operation, object_ref, approver_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F09 | Función ejecutiva de riesgo → Registro de delegaciones | Alta de delegación | persona, rol, vencimiento, emisor_ref | 🔒 interno | Solo la función ejecutiva de riesgo otorga una delegación, y lleva un vencimiento dentro del máximo. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"risk_id": "R-01", "asset_id": "A-01", "scenario": "<redacted>", "residual_rating": "alto", "treatment": "aceptar", "justification": "<redacted>", "approver_ref": "<rol>", "acceptance_expiry": "2030-01-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos (180 días de plazo máximo de una aceptación, 30 días de aviso previo, 365 días de vencimiento máximo de una delegación y los topes de 365, 90 y 730 días que usan las pruebas) son hipótesis de laboratorio, no política corporativa. La correspondencia de severidad a rol (crítico, comité de riesgos; alto, dirección; medio, responsable de dominio; bajo, dueño del servicio) también lo es.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Escala de riesgo aprobada | `aprobada` | Evaluación de riesgo | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-9: la guía dice que la estrategia de gestión de riesgos incluye las metodologías aceptables de evaluación de riesgos y un proceso para evaluar el riesgo con respecto a la tolerancia de la organización. Cobertura parcial: no habla de una escala (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST CSF 2.0](https://www.nist.gov/cyberframework) · GV.RM-06: se establece y se comunica un método estandarizado para calcular, documentar, categorizar y priorizar los riesgos de ciberseguridad. Cobertura parcial: no dice que sea una escala única (contrastada con el texto de NIST CSWP 29, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-30 Rev. 1](https://csrc.nist.gov/pubs/sp/800/30/r1/final) · las organizaciones definen, o eligen y adaptan, las escalas de evaluación que usan en sus evaluaciones de riesgo, y pueden usar escalas distintas en circunstancias distintas. Cobertura parcial: no pide una única escala para toda la organización (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Autoridad de aceptación delegada | `según severidad` | Autoridad de aceptación | [NIST CSF 2.0](https://www.nist.gov/cyberframework) · GV.RR-02: se establecen, comunican, entienden y hacen cumplir los roles, las responsabilidades y las autoridades de la gestión de riesgos de ciberseguridad. Cobertura parcial: no dice qué autoridad corresponde a cada severidad (contrastada con el texto de NIST CSWP 29, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-10: designar a las personas que cumplen roles y responsabilidades específicos dentro del proceso de gestión de riesgos; la guía menciona la función ejecutiva de riesgo y los oficiales autorizadores designados. Cobertura parcial: no fija quién acepta cada nivel de riesgo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-37 Rev. 2](https://csrc.nist.gov/pubs/sp/800/37/r2/final) · tarea R-4: la aceptación explícita del riesgo es responsabilidad del oficial autorizador y no se puede delegar a otros funcionarios de la organización. Discrepancia con el patrón: este asigna una autoridad designada por severidad y no delega la decisión de un mismo oficial (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-39](https://csrc.nist.gov/pubs/sp/800/39/final) · la asignación clara de la responsabilidad de aceptar el riesgo es esencial para gestionarlo, sea cual sea el modelo de gobierno (centralizado, descentralizado o híbrido). Cobertura parcial: no fija niveles por severidad (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V02 |
| Expiración de la aceptación | `obligatoria` | Registro y tratamiento | [NIST SP 800-37 Rev. 2](https://csrc.nist.gov/pubs/sp/800/37/r2/final) · la decisión de autorización lleva la fecha de terminación, que fija el oficial autorizador e indica cuándo vence la autorización, o la frecuencia de una autorización continua; la fecha se puede ajustar en cualquier momento. Cobertura parcial: trata de autorizar un sistema y no de cada aceptación de riesgo (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-7: la guía incluye aceptar el riesgo con la justificación o el fundamento adecuados. Cobertura parcial: no dice que la aceptación venza (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-6: actualizar las autorizaciones con la frecuencia que defina la organización. Cobertura parcial: trata de la autorización de sistemas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué evento ocurrió, cuándo, dónde, su fuente, su resultado y la identidad de las personas, los sujetos o los objetos asociados; la guía advierte que el registro puede revelar datos personales. Cobertura parcial: no dice qué excluir (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Una escala por evaluación | `una por evaluación` | Evaluación de riesgo | [NIST SP 800-30 Rev. 1](https://csrc.nist.gov/pubs/sp/800/30/r1/final) · un modelo de riesgo se compone de un conjunto fijo de factores, una escala de evaluación fija para cada factor y un algoritmo fijo para combinarlos; la guía no especifica algoritmos para combinar valores semicuantitativos. Cobertura parcial: describe el modelo, no prohíbe mezclar escalas (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST IR 8286](https://csrc.nist.gov/pubs/ir/8286/final) · el modelo del registro de riesgos se usa de forma consistente e iterativa, y una categorización consistente ayuda a comparar registros. Cobertura parcial: trata del registro y no de las escalas dentro de una evaluación (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Dueño del riesgo | `obligatorio` | Evaluación de riesgo | [NIST IR 8286](https://csrc.nist.gov/pubs/ir/8286/final) · tabla 2: el dueño del riesgo es la parte designada, responsable y que rinde cuentas de que el riesgo se mantenga conforme a los requisitos de la empresa. Cobertura parcial: describe un campo del registro; rechazar una evaluación sin dueño es una regla del patrón (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-39](https://csrc.nist.gov/pubs/sp/800/39/final) · la asignación clara de la responsabilidad de aceptar el riesgo es esencial para gestionarlo. Cobertura parcial: no habla del dueño del activo (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST CSF 2.0](https://www.nist.gov/cyberframework) · GV.RR-02: se establecen, comunican, entienden y hacen cumplir los roles, las responsabilidades y las autoridades de la gestión de riesgos de ciberseguridad. Cobertura parcial: no menciona al dueño de cada riesgo (contrastada con el texto de NIST CSWP 29, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Severidad según el activo | `la del inventario` | Evaluación de riesgo | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-3: determinar la probabilidad y la magnitud del daño por el acceso, el uso, la divulgación, la interrupción, la modificación o la destrucción no autorizados, y documentar los resultados. Cobertura parcial: no dice quién fija la severidad ni de dónde sale (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST CSF 2.0](https://www.nist.gov/cyberframework) · ID.RA-05: las amenazas, las vulnerabilidades, las probabilidades y los impactos se usan para entender el riesgo inherente y orientar la priorización de la respuesta. Cobertura parcial: no trata de quién declara la severidad (contrastada con el texto de NIST CSWP 29, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Separación entre solicitante y aprobador | `obligatoria` | Autoridad de aceptación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: identificar y documentar las funciones que se separan y definir las autorizaciones de acceso que lo apoyen; la guía dice que reduce el riesgo de abuso de privilegios sin colusión. Cobertura parcial: trata de las autorizaciones de acceso a sistemas; aplicarlo a quien pide y a quien acepta un riesgo es la lectura del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-37 Rev. 2](https://csrc.nist.gov/pubs/sp/800/37/r2/final) · tarea R-4: decide el oficial autorizador, y el dueño del sistema no figura entre los roles de apoyo de esa tarea (sí figura en la tarea R-3, de respuesta al riesgo). Cobertura parcial: la separación está implícita en los roles y no se enuncia como regla (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Plazo máximo de la aceptación | `180 días` | Registro y tratamiento | [NIST SP 800-37 Rev. 2](https://csrc.nist.gov/pubs/sp/800/37/r2/final) · el oficial autorizador puede autorizar la operación solo por un periodo corto, por ejemplo el necesario para completar las pruebas, y puede ajustar la fecha de terminación en cualquier momento. Cobertura parcial: no fija un máximo (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-6: actualizar las autorizaciones con la frecuencia que defina la organización. Cobertura parcial: la frecuencia la define la organización y no hay una cifra (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Efecto de la expiración | `vuelve a reevaluación` | Registro y tratamiento | [NIST SP 800-37 Rev. 2](https://csrc.nist.gov/pubs/sp/800/37/r2/final) · la autorización vence en la fecha de terminación y, en una autorización continua, si el riesgo deja de ser aceptable el oficial autorizador indica que hace falta otra respuesta al riesgo o la denegación. Cobertura parcial: trata de la autorización de sistemas (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-7: responder a los hallazgos de las evaluaciones, el monitoreo y las auditorías según la tolerancia al riesgo de la organización. Cobertura parcial: no habla de qué ocurre al vencer una aceptación (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Aviso previo a la expiración | `30 días` | Alerta de expiración | [NIST SP 800-37 Rev. 2](https://csrc.nist.gov/pubs/sp/800/37/r2/final) · en una autorización continua el oficial autorizador revisa la información con la frecuencia definida y decide si el riesgo sigue siendo aceptable. Cobertura parcial: no habla de un aviso previo (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST IR 8286](https://csrc.nist.gov/pubs/ir/8286/final) · la organización monitorea de forma continua el registro de riesgos, incluidos los riesgos aceptados como riesgo residual. Cobertura parcial: no fija un plazo de aviso (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Justificación de la aceptación | `obligatoria` | Registro y tratamiento | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-7: la guía incluye aceptar el riesgo con la justificación o el fundamento adecuados. El control pide responder según la tolerancia al riesgo de la organización (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST CSF 2.0](https://www.nist.gov/cyberframework) · ID.RA-06: las respuestas al riesgo se eligen, se priorizan, se planifican, se siguen y se comunican. Cobertura parcial: no menciona la justificación (contrastada con el texto de NIST CSWP 29, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST IR 8286](https://csrc.nist.gov/pubs/ir/8286/final) · tabla 2: el registro de riesgos incluye el tipo y la descripción de la respuesta al riesgo. Cobertura parcial: no exige una justificación de la aceptación (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
| Reevaluación ante cambios | `obligatoria` | Registro y tratamiento | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-3: actualizar la evaluación de riesgos con la frecuencia que defina la organización o cuando haya cambios significativos en el sistema, su entorno de operación u otras condiciones que puedan afectar a la seguridad o la privacidad (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-37 Rev. 2](https://csrc.nist.gov/pubs/sp/800/37/r2/final) · la decisión de autorización incluye los eventos que pueden desencadenar una revisión de esa decisión. Cobertura parcial: trata de la autorización de sistemas (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST CSF 2.0](https://www.nist.gov/cyberframework) · ID.RA-07: los cambios y las excepciones se gestionan, se evalúan por su impacto en el riesgo, se registran y se siguen. Cobertura parcial: qué cambios son relevantes lo define la organización (contrastada con el texto de NIST CSWP 29, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V13 |
| Delegación registrada y vigente | `registrada y vigente` | Autoridad de aceptación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-10: designar a las personas que cumplen roles y responsabilidades específicos dentro del proceso de gestión de riesgos e integrar los procesos de autorización en el programa de la organización. Cobertura parcial: no habla de registrar ni de vencer la delegación (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-6: asignar un oficial autorizador del sistema y actualizar las autorizaciones con una frecuencia definida. Cobertura parcial: la autorización es de un sistema y no se delega la aceptación (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST CSF 2.0](https://www.nist.gov/cyberframework) · GV.RR-02: se establecen, comunican, entienden y hacen cumplir los roles, las responsabilidades y las autoridades de la gestión de riesgos de ciberseguridad. Cobertura parcial: no dice que la autoridad se registre con fecha (contrastada con el texto de NIST CSWP 29, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V14 |
| Respuesta mínima al dueño del servicio | `solo el código de motivo` | Evaluación de riesgo | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error que den la información necesaria para corregir sin revelar información que se pueda explotar, y mostrarlos solo al personal que defina la organización. Cobertura parcial: trata de errores de sistemas y no de respuestas de un proceso de riesgo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V15 |
| Campos del evento de decisión | `nueve campos con aprobador` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué evento ocurrió, cuándo, dónde, su fuente, su resultado y la identidad asociada (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría de los eventos definidos con el contenido que define AU-3 (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-10: aportar evidencia irrefutable de que una persona realizó una acción; la guía incluye aprobar información entre las acciones que cubre. Cobertura parcial: el control habla de mecanismos como las firmas digitales y no fija estos campos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V16 |
| Aprobador autenticado | `obligatorio` | Autoridad de aceptación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-2: identificar y autenticar de forma única a los usuarios de la organización y asociar esa identificación con los procesos que actúan en su nombre. Cobertura parcial: el control trata del acceso a sistemas; la sesión del aprobador es la aplicación del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema. Cobertura parcial: no menciona las aprobaciones de riesgo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V17 |
| Registro de decisiones sin edición | `solo anexar` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría y las herramientas de registro del acceso, la modificación y el borrado no autorizados. Cobertura parcial: el control no fija que el registro sea solo de anexar (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-10: aportar evidencia irrefutable de que una persona realizó una acción; la guía incluye aprobar información. Cobertura parcial: no dice cómo conservar la decisión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V18 |
| Otorgamiento de la delegación | `función ejecutiva, máximo 365 días` | Registro de delegaciones | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-29: nombrar a un oficial responsable de la gestión de riesgos y establecer una función ejecutiva de riesgo que vea el riesgo de toda la organización (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-10: designar a las personas que cumplen roles y responsabilidades específicos dentro del proceso de gestión de riesgos. Cobertura parcial: no dice quién otorga la delegación ni por cuánto tiempo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V19 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov de SP 800-53 no se leyó. De NIST SP 800-37 Rev. 2, SP 800-39, SP 800-30 Rev. 1 e IR 8286 se leyó el PDF completo en nvlpubs.nist.gov, y del CSF 2.0 (NIST CSWP 29) el texto de las categorías GV.RM, GV.RR, GV.OV e ID.RA; ese host no figura en `sources.json`, y las cláusulas lo dicen. Se contrastó con las tarjetas locales de OSA SP-018 y SP-043 (no hay un patrón de OSA equivalente). ISO/IEC 27001, 27005 y 31000 son normas de pago y no se leyeron. Las citas dicen qué texto se leyó: el vocabulario de NIST (oficial autorizador, autorización de sistemas) es de otro dominio y se aplicó por analogía a la aceptación de un riesgo.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Escala de riesgo aprobada | PM-9 incluye las metodologías aceptables de evaluación, CSF GV.RM-06 pide un método estandarizado y SP 800-30 dice que la organización define o adapta sus escalas. SP 800-30 admite escalas distintas según la misión o el tipo de sistema, así que el patrón no exige una única escala para toda la organización, sino que cada una esté aprobada |
| Autoridad de aceptación delegada | **Hipótesis.** GV.RR-02 y PM-10 piden establecer y designar roles y autoridades, y SP 800-39 pide asignar con claridad la responsabilidad de aceptar el riesgo. SP 800-37 (tarea R-4) dice que la aceptación explícita es del oficial autorizador y no se delega a otros funcionarios: el patrón no delega esa decisión, designa de antemano una autoridad por severidad, y la correspondencia severidad a rol es diseño del patrón |
| Expiración de la aceptación | **Parcial.** SP 800-37 hace que la decisión de autorización lleve una fecha de terminación, o una frecuencia en la autorización continua; RA-7 admite aceptar con justificación y no dice que venza; CA-6 pide actualizar las autorizaciones con una frecuencia. Aplicar esa fecha a cada aceptación de riesgo es la lectura del patrón. CA-5 se leyó y se retiró: trata del plan de acciones y hitos para corregir debilidades, no de la aceptación |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe contener un registro y menciona los riesgos de privacidad del registro, no qué excluir |
| Una escala por evaluación | **Hipótesis.** SP 800-30 define el modelo de riesgo con una escala fija por factor y no prohíbe mezclarlas; IR 8286 pide usar el modelo de forma consistente. Rechazar la mezcla es diseño del patrón |
| Dueño del riesgo | **Parcial.** IR 8286 incluye el dueño del riesgo como campo del registro y SP 800-39 pide asignar la responsabilidad de aceptar; rechazar una evaluación sobre un activo sin dueño es regla del patrón |
| Severidad según el activo | **Hipótesis.** RA-3 y CSF ID.RA-05 piden determinar probabilidad e impacto y usarlos para priorizar; ninguna dice que la severidad salga de la criticidad del inventario y no de lo que declare el dueño |
| Separación entre solicitante y aprobador | **Hipótesis.** AC-5 trata de la separación de funciones en el acceso a sistemas; en SP 800-37 el dueño del sistema apoya la respuesta al riesgo (R-3) y decide el oficial autorizador (R-4). Ninguna enuncia que quien pide una aceptación no la apruebe |
| Plazo máximo de la aceptación | **Hipótesis (valor).** SP 800-37 admite autorizar por un periodo corto, por ejemplo el que dure una prueba, y CA-6 deja la frecuencia a la organización. Ninguna fuente leída fija un máximo; los 180 días y el tope de 365 son del laboratorio |
| Efecto de la expiración | **Hipótesis.** SP 800-37 dice que la autorización vence en su fecha y que, en la continua, un riesgo que deja de ser aceptable exige otra respuesta o la denegación; RA-7 pide responder según la tolerancia. Que el riesgo vuelva a evaluación y se decida de nuevo es el diseño del patrón |
| Aviso previo a la expiración | **Hipótesis (valor).** SP 800-37 menciona la revisión con una frecuencia definida e IR 8286 el monitoreo continuo del registro, incluidos los riesgos aceptados; ninguna fija un aviso previo. Los 30 días y el rango de 1 a 90 son del laboratorio |
| Justificación de la aceptación | RA-7 incluye aceptar el riesgo con la justificación o el fundamento adecuados, CSF ID.RA-06 pide planificar, seguir y comunicar las respuestas e IR 8286 incluye el tipo y la descripción de la respuesta. Respalda que la aceptación lleve una justificación; su contenido es de la organización |
| Reevaluación ante cambios | RA-3 pide actualizar la evaluación ante cambios significativos, SP 800-37 incluye los eventos que desencadenan la revisión de una decisión y CSF ID.RA-07 pide gestionar los cambios y evaluar su impacto en el riesgo. Qué cambios son relevantes (criticidad mayor, explotación activa) los define la organización |
| Delegación registrada y vigente | **Hipótesis.** PM-10 y GV.RR-02 piden designar y comunicar las autoridades y CA-6 actualizarlas con una frecuencia; ninguna pide que cada delegación se registre con un vencimiento ni que una vencida no valga |
| Respuesta mínima al dueño del servicio | **Hipótesis.** SI-11 pide mensajes de error sin información explotable; no habla de procesos de riesgo ni de que el dueño ajuste lo que declara |
| Campos del evento de decisión | **Hipótesis (valor).** AU-3 y AU-12 dicen qué debe contener un registro y que se genere, y AU-10 incluye aprobar información entre las acciones que no se pueden repudiar; los nueve campos y qué decisiones auditar son criterio del patrón |
| Aprobador autenticado | **Parcial.** IA-2 pide identificar y autenticar de forma única a los usuarios y AC-3 hacer cumplir las autorizaciones; el control es sobre el acceso a sistemas y la sesión del aprobador es la aplicación del patrón |
| Registro de decisiones sin edición | **Hipótesis.** AU-9 pide proteger la información de auditoría de la modificación y el borrado no autorizados y AU-10 trata de la evidencia de una aprobación; que el registro sea solo de anexar es una elección del patrón |
| Otorgamiento de la delegación | **Hipótesis (valor).** PM-29 pide nombrar al responsable de la gestión de riesgos y una función ejecutiva de riesgo y PM-10 designar los roles; ninguna dice quién otorga una delegación ni por cuánto. Los 365 días y el tope de 730 son del laboratorio |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Escala de riesgo aprobada | `aprobada` | toda evaluación usa una escala aprobada y con versión; si la organización usa varias (por misión o tipo de sistema), cada una está aprobada | Una escala sin aprobar baja la severidad sin que nadie lo vea y los riesgos de equipos distintos no se pueden comparar. | Una única escala para todo, o una demasiado granular, no sirve a sistemas distintos y se aplica con inconsistencia. | V01 |
| Autoridad de aceptación delegada | `según severidad` | la aceptación de un riesgo requiere la autoridad designada que corresponde a su severidad (de menor a mayor: dueño del servicio, responsable de dominio, dirección y comité de riesgos) | Un riesgo crítico lo acepta quien no puede soportarlo y la organización no lo sabe. | Exigir los niveles altos para todo satura al comité y empuja a los equipos a dejar los riesgos sin decidir. | V02 |
| Expiración de la aceptación | `obligatoria` | todo riesgo aceptado tiene una fecha de expiración tras la cual se vuelve a evaluar | Una aceptación sin fecha es una aceptación eterna: nadie la revisa cuando cambian el activo o las amenazas. | Plazos muy cortos generan revisiones repetitivas que se aprueban por inercia; plazos largos dejan envejecer los riesgos. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido de sesiones | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Una escala por evaluación | `una por evaluación` | el impacto y la probabilidad de una misma evaluación usan la misma escala aprobada; no se suman valores de escalas distintas | Se suman valores de escalas distintas y el resultado no significa nada, pero parece una severidad. | Obligar a convertir entre escalas sin una correspondencia aprobada frena la evaluación. | V05 |
| Dueño del riesgo | `obligatorio` | todo riesgo se evalúa sobre un activo del inventario que tiene un dueño nombrado | Un riesgo sin dueño no tiene quien lo acepte, lo trate ni responda por él cuando vence. | Rechazar evaluaciones por un inventario incompleto frena el trabajo; se compensa con un plazo para completar el dueño. | V06 |
| Severidad según el activo | `la del inventario` | la severidad de una evaluación sale de la criticidad del activo en el inventario, no de lo que declare el dueño; el dueño puede pedir que se revise | El dueño declara una severidad menor y consigue que lo acepte una autoridad inferior. | Una criticidad desactualizada en el inventario sobreestima los riesgos y satura a las autoridades altas. | V07 |
| Separación entre solicitante y aprobador | `obligatoria` | quien pidió la aceptación o es dueño del riesgo no la aprueba; la aprueba otra persona con la autoridad que corresponde | El dueño se aprueba a sí mismo el riesgo que quería aceptar. | En equipos pequeños no hay un segundo aprobador y los riesgos se acumulan sin decidir; se compensa con una autoridad suplente. | V08 |
| Plazo máximo de la aceptación | `180 días` | el plazo de una aceptación no supera el máximo que fije la organización (180 días en el laboratorio; el tope de las pruebas es 365) | Un plazo de años convierte la aceptación en una decisión permanente. | Un máximo muy corto lleva a renovar sin revisar de verdad. | V09 |
| Efecto de la expiración | `vuelve a reevaluación` | al vencer la fecha, la aceptación deja de valer y el riesgo vuelve a evaluación; una nueva aceptación exige una decisión nueva | Una aceptación vencida sigue valiendo y el riesgo queda aceptado sin que nadie lo decida. | Un vencimiento automático sin aviso previo interrumpe servicios que dependen de la excepción. | V10 |
| Aviso previo a la expiración | `30 días` | el aviso sale con tiempo para evaluar de nuevo antes del vencimiento (30 días en el laboratorio; entre 1 y 90 en las pruebas) | El aviso llega tarde o nunca y la aceptación vence sin revisión. | Un aviso con mucha anticipación se ignora o llega por todas las aceptaciones a la vez. | V11 |
| Justificación de la aceptación | `obligatoria` | toda aceptación lleva la justificación de por qué el riesgo residual es tolerable, escrita por quien la aprueba | No se sabe por qué se aceptó un riesgo y la auditoría no puede reconstruir la decisión. | Una justificación larga y formal se copia de una aceptación a otra sin pensarla. | V12 |
| Reevaluación ante cambios | `obligatoria` | un cambio relevante (criticidad del activo, explotación activa) reabre la aceptación, aunque no haya vencido | Una aceptación sigue vigente sobre un riesgo que ya no es el que se aceptó. | Reabrir por cualquier cambio menor produce una avalancha de revisiones y se termina ignorando. | V13 |
| Delegación registrada y vigente | `registrada y vigente` | solo acepta quien tiene una delegación registrada y vigente para esa severidad; una delegación vencida o sin registro no vale | Acepta alguien que cambió de puesto, cuya delegación venció o que nunca la tuvo. | Delegaciones muy cortas obligan a renovar a cada rato y se prorrogan sin revisar. | V14 |
| Respuesta mínima al dueño del servicio | `solo el código de motivo` | el dueño recibe el identificador, la decisión y un código de motivo; el detalle del umbral queda solo en el registro | La respuesta revela qué umbral decide la autoridad y el dueño ajusta lo que declara para quedar por debajo. | Un mensaje demasiado genérico impide corregir una solicitud; se compensa con un código de motivo documentado. | V15 |
| Campos del evento de decisión | `nueve campos con aprobador` | cada decisión deja sello de tiempo, correlación, sujeto, decisión, motivo, versión de política, operación, objeto y aprobador | No se puede demostrar quién aceptó un riesgo, cuándo ni por qué. | Más campos aumentan el volumen del registro y el riesgo de guardar datos sensibles. | V16 |
| Aprobador autenticado | `obligatorio` | la aceptación solo se registra con una sesión autenticada del aprobador; el rol sale del registro de delegaciones y no de lo que diga la petición | Alguien se hace pasar por la autoridad y acepta un riesgo que no podría. | Sesiones muy cortas o con autenticación pesada llevan a aprobar por correo, fuera del registro. | V17 |
| Registro de decisiones sin edición | `solo anexar` | el registro solo admite anexar eventos; corregir una decisión es un evento nuevo que enlaza al anterior | Se edita o se borra una aceptación después de tomada y desaparece quién la aprobó. | Un registro rígido dificulta corregir un error de captura; se compensa con un evento de corrección. | V18 |
| Otorgamiento de la delegación | `función ejecutiva, máximo 365 días` | solo la función ejecutiva de riesgo otorga una delegación, y siempre con un vencimiento (365 días como máximo en el laboratorio) | Alguien se otorga o amplía una delegación, o la delegación no vence y queda como permiso permanente. | Exigir a la función ejecutiva cada alta ralentiza los cambios de personal; se compensa con delegaciones por rol. | V19 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Evaluación de riesgo | [Parámetros del componente](config.yaml) | [Escala de riesgo aprobada](Validacion.md#v01)<br>[Una escala por evaluación](Validacion.md#v05)<br>[Dueño del riesgo](Validacion.md#v06)<br>[Severidad según el activo](Validacion.md#v07)<br>[Respuesta mínima al dueño del servicio](Validacion.md#v15) |
| Registro y tratamiento | [Parámetros del componente](config.yaml) | [Expiración de la aceptación](Validacion.md#v03)<br>[Plazo máximo de la aceptación](Validacion.md#v09)<br>[Efecto de la expiración](Validacion.md#v10)<br>[Justificación de la aceptación](Validacion.md#v12)<br>[Reevaluación ante cambios](Validacion.md#v13) |
| Autoridad de aceptación | [Parámetros del componente](config.yaml) | [Autoridad de aceptación delegada](Validacion.md#v02)<br>[Separación entre solicitante y aprobador](Validacion.md#v08)<br>[Delegación registrada y vigente](Validacion.md#v14)<br>[Aprobador autenticado](Validacion.md#v17) |
| Alerta de expiración | [Parámetros del componente](config.yaml) | [Aviso previo a la expiración](Validacion.md#v11) |
| Registro de delegaciones | [Parámetros del componente](config.yaml) | [Otorgamiento de la delegación](Validacion.md#v19) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del evento de decisión](Validacion.md#v16)<br>[Registro de decisiones sin edición](Validacion.md#v18) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_riesgo_residual_simulado.py`](pruebas/test_riesgo_residual_simulado.py) | Criterio de V01 a V19 contra un registro de riesgo residual simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), y contra variantes defectuosas de `config.yaml`. Los activos, los riesgos, las personas, los roles y los días son diccionarios y números en memoria con nombres sintéticos; no hay registro de riesgos, directorio, comité ni persona reales. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1
```

## Operación y escenarios de fallo

- Riesgo que cambia: un cambio relevante reabre la aceptación y se reevalúa antes de la expiración.
- Autoridad ausente: suplente con delegación registrada y vigente; sin suplente, el riesgo sigue por tratar y se eleva.
- Riesgo sin dueño: se rechaza la evaluación y se escala al comité para asignar uno.
- Aceptación vencida: deja de valer y el riesgo vuelve a evaluación; una nueva aceptación exige una decisión nueva.
- Delegación vencida: el aprobador no puede aceptar hasta que la función ejecutiva la renueve.
- Aviso de expiración que no llega: se detecta porque la aceptación venció y el riesgo vuelve a evaluación igualmente.
- Equipo sin segundo aprobador: se acepta con la autoridad suplente de un nivel superior; el solicitante nunca se aprueba a sí mismo.
- Registro con un error de captura: se corrige con un evento nuevo que enlaza al anterior; el original no se edita.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; SP 800-37, SP 800-39, SP 800-30, IR 8286 y el CSF 2.0 con su texto (leído en un host que no figura en `sources.json`). OSA se leyó en tarjetas locales y no tiene un patrón equivalente. ISO/IEC 27001, 27005 y 31000 no se leyeron. OWASP API Security no aplica a este patrón, que no es una API.
- **Aplicabilidad:** SP 800-37 describe la autorización de sistemas de agencias federales de Estados Unidos; fuera de ellas es contexto y no requisito. Las citas dicen qué texto se leyó; no afirman que el patrón cumpla esas publicaciones.
- **Delegación:** SP 800-37 dice que la aceptación explícita del riesgo es del oficial autorizador y no se delega; el patrón designa de antemano una autoridad por severidad. Si la organización sigue ese modelo, la autoridad de mayor nivel acepta y las demás tratan o escalan.
- **Valores:** los 180 días de plazo, los 30 de aviso, los 365 de delegación, sus topes y todos los valores de `config.yaml` son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo y no toca ningún registro de riesgos ni directorio.
- **Lo que declara el dueño:** el patrón no puede comprobar desde dentro que el inventario clasifique bien el activo ni que el escenario describa el riesgo real; V06 y V07 prueban que el control exista, y revisar el inventario y los escenarios sigue siendo manual.
- **Dependencias:** el inventario de activos y su clasificación, la gestión de vulnerabilidades que genera los cambios, el directorio de identidades y el comité son de otros dominios y solo se registran; el plan de acciones y hitos de la mitigación y la política de aceptación (`01. Gobierno y Riesgo/Políticas/`) no se modifican.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.
- **OSA:** SP-018 y SP-043 se leyeron; ver «Estándares y fundamentos técnicos».
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Aprobar la escala (o las escalas, cada una con su versión) y la regla de que una evaluación usa una sola.
2. Definir autoridades por severidad y registrar cada delegación con su vencimiento, otorgada por la función ejecutiva de riesgo.
3. Fijar el plazo máximo de una aceptación, el aviso previo y los cambios que reabren la aceptación.
4. Exigir dueño, justificación, aprobador autenticado y distinto de quien pidió la aceptación.
5. Definir la respuesta mínima al dueño y los nueve campos del evento, sin credenciales ni tokens, en un registro que solo admita anexar.
6. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): RA-3, PM-9, RA-7, PM-10, PM-29, CA-6, AC-5, AC-3, IA-2, AU-3, AU-9, AU-10, AU-12 y SI-11. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov no se leyó. CA-5 se leyó y se retiró de los parámetros (trata del plan de acciones y hitos para corregir debilidades, no de la aceptación ni de su vencimiento), y PM-28 (marco de riesgo, tolerancia) y CA-7 se leyeron y no se usan.
- [NIST SP 800-37 Rev. 2](https://csrc.nist.gov/pubs/sp/800/37/r2/final): se leyó el PDF en nvlpubs.nist.gov (host no registrado en `sources.json`) en las tareas R-3 (respuesta al riesgo) y R-4 (decisión de autorización), la fecha de terminación y la autorización continua. Dice que la aceptación explícita del riesgo es del oficial autorizador y no se delega; ver «Riesgo residual y límites».
- [NIST SP 800-39](https://csrc.nist.gov/pubs/sp/800/39/final): se leyó el PDF en nvlpubs.nist.gov (host no registrado) en la respuesta al riesgo (aceptación, evitación, mitigación, compartir y transferir), las estrategias de aceptación del anexo H y la asignación de la responsabilidad de aceptar.
- [NIST SP 800-30 Rev. 1](https://csrc.nist.gov/pubs/sp/800/30/r1/final): se leyó el PDF en nvlpubs.nist.gov (host no registrado) en el modelo de riesgo y las escalas de evaluación.
- [NIST IR 8286](https://csrc.nist.gov/pubs/ir/8286/final): se leyó el PDF en nvlpubs.nist.gov (host no registrado) en el registro de riesgos (tabla 2), los tipos de respuesta (tabla 3) y el apartado 3.5.2 sobre el riesgo residual.
- [NIST CSF 2.0](https://www.nist.gov/cyberframework): se leyó el texto de GV.RM-01 a GV.RM-07, GV.RR-01 a GV.RR-04, GV.OV-01 a GV.OV-03 e ID.RA-05 a ID.RA-07 en el PDF de NIST CSWP 29 (nvlpubs.nist.gov, host no registrado).
- [OSA SP-018 Information Security Management System](../../../../osa/patterns/sp-018.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-018/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)) y [OSA SP-043 Security Metrics and Measurement](../../../../osa/patterns/sp-043.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-043/), misma licencia): se leyeron las tarjetas locales. No hay un patrón de OSA equivalente. SP-018 trata de la gestión de seguridad en su conjunto: su amenaza T-IS-001 (decisiones de seguridad sin una evaluación de riesgos estructurada; RA-01, PM-09, PL-01, CA-01) se parece a la falta de una escala aprobada (V01), y su tarjeta lista RA-07 (respuesta al riesgo) sin asociarle ninguna amenaza. SP-043 trae T-43-005 (aceptación inapropiada del riesgo por una mala lectura de las métricas; PM-06, PM-09, PL-02), que este patrón no cubre: acota quién acepta y por cuánto tiempo, no la calidad de la información con que se decide. Estas tarjetas no traen PM-10, CA-6, AC-5, AU-9 ni AU-10; PM-29 figura en SP-018 como control importante sin una amenaza propia sobre la aceptación.
- Los demás valores (plazos, aviso, correspondencia de severidad a rol y campos del evento) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
