# Intervención proporcional con revisión humana

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Las señales sobre el comportamiento de una persona nunca disparan sanciones automáticas: un analista las corrobora, un revisor distinto decide una respuesta proporcional de una lista cerrada y la persona puede impugnarla.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-23, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Aviso y finalidad declarada, acceso por necesidad, referencia seudónima, corroboración humana, revisor independiente, lista cerrada de respuestas, impugnación por la persona, medida cautelar técnica acotada, sin sanciones automáticas y retención limitada |
| Fuera de alcance | Medidas disciplinarias y asuntos de relaciones laborales, la detección de señales (herramientas de monitoreo), la base jurídica del tratamiento y la evaluación de impacto sobre la protección de datos |

## Aplicabilidad

**Úsalo cuando:** se necesita responder a señales de riesgo asociadas a personas sin vigilar en exceso ni inferir intenciones sin sustento.

**No lo uses (o adáptalo) cuando:** no hay un marco legal o un acuerdo que autorice el tratamiento de esas señales, o cuando lo que se busca es decidir una medida disciplinaria: ese proceso es formal, lo conduce Recursos Humanos con asesoría jurídica y este patrón solo le entrega un expediente corroborado.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un sistema marca automáticamente como sospechosa a una empleada porque descargó muchos archivos antes de irse de vacaciones, y bloquea su cuenta. Era su trabajo normal. Su reputación queda afectada y la organización enfrenta un reclamo por tratamiento indebido de datos.

**La idea.** Una señal llega por un canal restringido, con aviso previo, finalidad, contexto y una referencia seudónima de la persona. Un analista autorizado la corrobora sin inferencias sin sustento y abre un expediente. Un revisor distinto verifica autoridad y proporcionalidad, y la respuesta sale de una lista cerrada: conversar, capacitar o nada, nunca una sanción automática. La persona puede impugnar, un riesgo inminente solo admite una medida técnica y breve, y el expediente se elimina al cumplirse su finalidad o su máximo.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Llega una señal con su finalidad**

La señal entra por un formulario restringido con finalidad, contexto y una referencia seudónima de la persona; sin finalidad o sin aviso previo no se procesa.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CAN["Canal de reporte<br/>&nbsp;"]
  A["👤 Canal de reporte<br/>llega la señal"]
 end
 subgraph ANA["Análisis restringido<br/>&nbsp;"]
  B["🛡 Analista autorizado<br/>finalidad, contexto, corroboración"]
  FIN[/"🎯 Finalidad y contexto declarados"/]
 end
 A -->|"F05 · declarar finalidad y contexto"| FIN
 A -->|"F01 · recepción de la señal 🔒"| B
 style CAN fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style ANA fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Canal de reporte → Finalidad y contexto declarados | Formulario restringido | purpose, contexto | 🔒 interno | Se rechaza una señal sin finalidad y sin aviso previo del tratamiento |
| F01 | Canal de reporte → Analista autorizado | Formulario restringido | signal_id, subject_ref, context, purpose | 🔒 confidencial | El analista verifica finalidad y contexto, evita inferencias no sustentadas y recibe solo una referencia seudónima de la persona. |

**2. Un analista autorizado la corrobora**

Antes de abrir un expediente, una persona corrobora; una señal ambigua se archiva y ninguna sanción es automática.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CAN["Canal de reporte<br/>&nbsp;"]
  A["👤 Canal de reporte<br/>llega la señal"]
 end
 subgraph ANA["Análisis restringido<br/>&nbsp;"]
  B["🛡 Analista autorizado<br/>finalidad, contexto, corroboración"]
  COR{{"🔍 Corroboración humana"}}
 end
 B -->|"F06 · corroborar sin inferencias 🔒"| COR
 B -->|"F03 · resultado"| A
 style CAN fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style ANA fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Analista autorizado → Corroboración humana | Revisión humana | signal_id, evidencias | 🔒 confidencial | Una señal ambigua se archiva o pide más contexto; un analista con conflicto de interés se reasigna. |
| F03 | Analista autorizado → Canal de reporte | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Una autoridad decide una respuesta proporcional**

Un revisor distinto del analista verifica autoridad y proporcionalidad; la respuesta sale de una lista cerrada y el expediente se conserva solo lo necesario.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ANA["Análisis restringido<br/>&nbsp;"]
  B["🛡 Analista autorizado<br/>finalidad, contexto, corroboración"]
 end
 subgraph INT["Intervención<br/>&nbsp;"]
  C[("⚙ Responsable de intervención<br/>intervención proporcional")]
  L[("🗄 Registro protegido")]
  RET{{"⏳ Retención por finalidad"}}
 end
 B -->|"F02 · intervención 🔒"| C
 C -->|"F07 · fijar retención"| RET
 B -.->|"F04 · decisión y correlación 🔒"| L
 style ANA fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style INT fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Analista autorizado → Responsable de intervención | Expediente de intervención | signal_id, action, reviewer, retention_class | 🔒 confidencial | El responsable verifica autoridad y proporcionalidad de la acción. |
| F07 | Responsable de intervención → Retención por finalidad | Evento programado | retention_class | 🔒 interno | El expediente se elimina al vencer su finalidad o su máximo |
| F04 | Analista autorizado → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, subject_ref, decisión, approver_ref, versión de política | 🔒 confidencial | El registro valida identidad, integridad y minimización. |

**4. La persona puede impugnar y el riesgo inminente tiene un camino acotado**

La persona señalada puede pedir una revisión por alguien distinto; ante un riesgo inminente solo cabe una medida técnica, temporal y con revisión posterior.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph PER["Persona señalada<br/>&nbsp;"]
  P["👤 Persona señalada<br/>conoce el tratamiento y puede impugnar"]
 end
 subgraph ANA["Análisis restringido<br/>&nbsp;"]
  B["🛡 Analista autorizado<br/>finalidad, contexto, corroboración"]
 end
 subgraph INT["Intervención<br/>&nbsp;"]
  C[("⚙ Responsable de intervención<br/>intervención proporcional")]
  CAU{{"🛑 Medida cautelar técnica"}}
 end
 P -->|"F08 · impugnar la decisión 🔒"| C
 B -->|"F09 · escalar riesgo inminente 🔒"| CAU
 style PER fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style ANA fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style INT fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Persona señalada → Responsable de intervención | Solicitud de revisión | signal_id, persona_ref, motivo | 🔒 confidencial | Solo la persona señalada impugna, dentro del plazo, y la revisa alguien distinto de quien decidió. |
| F09 | Analista autorizado → Medida cautelar técnica | Solicitud de medida cautelar | signal_id, medida, horas | 🔒 confidencial | La medida es técnica, dura hasta el máximo y exige una revisión humana posterior. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟨 Gobierno y decisión · 🟪 Datos. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F09 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Canal de reporte<br/>llega la señal
 participant n_P as 👤 Persona señalada<br/>conoce el tratamiento y puede impugnar
 participant n_B as 🛡 Analista autorizado<br/>finalidad, contexto, corroboración
 participant n_FIN as 🎯 Finalidad y contexto declarados
 participant n_COR as 🔍 Corroboración humana
 participant n_C as ⚙ Responsable de intervención<br/>intervención proporcional
 participant n_L as 🗄 Registro protegido
 participant n_RET as ⏳ Retención por finalidad
 participant n_CAU as 🛑 Medida cautelar técnica
 rect rgb(224,242,254)
 Note over n_A,n_FIN: 1. Llega una señal con su finalidad
 n_A->>n_FIN: F05 · declarar finalidad y contexto
 n_A->>n_B: F01 · recepción de la señal 🔒
 end
 rect rgb(236,253,245)
 Note over n_A,n_COR: 2. Un analista autorizado la corrobora
 n_B->>n_COR: F06 · corroborar sin inferencias 🔒
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_RET: 3. Una autoridad decide una respuesta proporcional
 n_B->>n_C: F02 · intervención 🔒
 n_C->>n_RET: F07 · fijar retención
 n_B-->>n_L: F04 · decisión y correlación 🔒
 end
 rect rgb(245,243,255)
 Note over n_P,n_CAU: 4. La persona puede impugnar y el riesgo inminente tiene un camino acotado
 n_P->>n_C: F08 · impugnar la decisión 🔒
 n_B->>n_CAU: F09 · escalar riesgo inminente 🔒
 end
```
<!-- /atlas:secuencia -->

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Recibir"]
  direction TB
  sp1[" "]:::sep
  c1_1["Aviso previo del tratamiento"]:::ctl
  c1_2["Finalidad declarada obligatoria"]:::ctl
  c1_3["Acceso por necesidad"]:::ctl
  c1_4["Referencia seudónima de la persona"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3 ~~~ c1_4
 end
 subgraph S2["2 · Corroborar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Corroboración humana antes de actuar"]:::ctl
  c2_2["Revisor independiente del analista"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Decidir"]
  direction TB
  sp3[" "]:::sep
  c3_1["Sanciones automáticas deshabilitadas"]:::ctl
  c3_2["Respuestas permitidas en lista cerrada"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Cerrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Retención definida por finalidad"]:::ctl
  c4_2["Retención máxima en días"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 subgraph S5["5 · Revisar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Impugnación por la persona señalada"]:::ctl
  c5_2["Medida cautelar acotada"]:::ctl
  sp5 ~~~ c5_1 ~~~ c5_2
 end
 subgraph S6["6 · Registrar"]
  direction TB
  sp6[" "]:::sep
  c6_1["Respuesta mínima al origen"]:::ctl
  c6_2["Campos del evento de decisión"]:::ctl
  c6_3["Datos excluidos del registro"]:::ctl
  sp6 ~~~ c6_1 ~~~ c6_2 ~~~ c6_3
 end
 S1 --> S2 --> S3 --> S4 --> S5 --> S6
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S5 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S6 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c1_4 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c6_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c6_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c6_3 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Se recibe una señal ambigua y se trata como cierta"]:::amen
  g1_2["Acceso amplio a señales sobre personas"]:::amen
  g1_3["Una sanción se aplica de forma automática"]:::amen
  g1_4["Se conserva información de la persona sin límite"]:::amen
  g1_5["La misma persona corrobora y decide la intervención"]:::amen
  g1_6["Se aplica una respuesta desproporcionada o disciplinaria que este patrón no decide"]:::amen
  g1_7["La persona no puede dar su versión ni cuestionar la decisión"]:::amen
  g1_8["Se invoca un riesgo inminente para saltar la corroboración y castigar"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; RGPD con una transcripción no oficial de su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · PS-8"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · PM-12"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · CA-2(1)"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · SI-12"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · SI-12(1)"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · SI-12(3)"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · PT-3"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · PT-5"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_14["NIST SP 800-53 Rev.5 · IR-4(6)"]:::fund
  g2_15["RGPD · art. 22"]:::fund
  g2_16["RGPD · art. 5"]:::fund
  g2_17["RGPD · art. 88"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14 ~~~ g2_15 ~~~ g2_16 ~~~ g2_17
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_15 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_16 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_17 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Recibir** — _¿Con qué finalidad y con qué aviso?_<br>Si falla: vigilancia sin objeto ni transparencia.
- **2 · Corroborar** — _¿Hay sustento y quién lo mira?_<br>Si falla: inferencias erradas o un analista con conflicto.
- **3 · Decidir** — _¿Qué respuesta, de cuál lista?_<br>Si falla: respuestas desproporcionadas o automáticas.
- **4 · Cerrar** — _¿Cuánto se guarda?_<br>Si falla: acumulación de datos sobre una persona.
- **5 · Revisar** — _¿Puede la persona dar su versión y qué pasa ante un riesgo inminente?_<br>Si falla: decisión firme sin revisión o cautelar usada para castigar.
- **6 · Registrar** — _¿Qué se decidió y qué se devuelve?_<br>Si falla: sin evidencia, con secretos o con el nombre de la persona.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Recibir | Aviso previo del tratamiento | [Validacion.md#v15](Validacion.md#v15) |
|  | Finalidad declarada obligatoria | [Validacion.md#v05](Validacion.md#v05) |
|  | Acceso por necesidad | [Validacion.md#v02](Validacion.md#v02) |
|  | Referencia seudónima de la persona | [Validacion.md#v09](Validacion.md#v09) |
| 2 · Corroborar | Corroboración humana antes de actuar | [Validacion.md#v06](Validacion.md#v06) |
|  | Revisor independiente del analista | [Validacion.md#v07](Validacion.md#v07) |
| 3 · Decidir | Sanciones automáticas deshabilitadas | [Validacion.md#v01](Validacion.md#v01) |
|  | Respuestas permitidas en lista cerrada | [Validacion.md#v08](Validacion.md#v08) |
| 4 · Cerrar | Retención definida por finalidad | [Validacion.md#v03](Validacion.md#v03) |
|  | Retención máxima en días | [Validacion.md#v10](Validacion.md#v10) |
| 5 · Revisar | Impugnación por la persona señalada | [Validacion.md#v13](Validacion.md#v13) |
|  | Medida cautelar acotada | [Validacion.md#v14](Validacion.md#v14) |
| 6 · Registrar | Respuesta mínima al origen | [Validacion.md#v11](Validacion.md#v11) |
|  | Campos del evento de decisión | [Validacion.md#v12](Validacion.md#v12) |
|  | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Se recibe una señal ambigua y se trata como cierta](Validacion.md#v06) · [Acceso amplio a señales sobre personas](Validacion.md#v02) · [Una sanción se aplica de forma automática](Validacion.md#v01) · [Se conserva información de la persona sin límite](Validacion.md#v03) · [La misma persona corrobora y decide la intervención](Validacion.md#v07) · [Se aplica una respuesta desproporcionada o disciplinaria que este patrón no decide](Validacion.md#v08) · [La persona no puede dar su versión ni cuestionar la decisión](Validacion.md#v13) · [Se invoca un riesgo inminente para saltar la corroboración y castigar](Validacion.md#v14)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; RGPD con una transcripción no oficial de su texto):** [NIST SP 800-53 Rev.5 · PS-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PM-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-2(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-12(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-12(3)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PT-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PT-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-4(6)](README.md#estándares-y-fundamentos-técnicos) · [RGPD · art. 22](README.md#estándares-y-fundamentos-técnicos) · [RGPD · art. 5](README.md#estándares-y-fundamentos-técnicos) · [RGPD · art. 88](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | T · Manipulación | Una señal sin finalidad, o con una finalidad genérica, habilita vigilancia sin objeto | Se rechaza la señal sin finalidad declarada | Finalidad declarada obligatoria | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F05 | R · Repudio | No se puede demostrar que se informó del tratamiento a las personas alcanzadas | El tratamiento solo empieza con un aviso publicado | Aviso previo del tratamiento | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F01 | I · Divulgación de información | Acceso amplio a señales sobre personas | Acceso por necesidad | Acceso por necesidad | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | I · Divulgación de información | La señal expone el nombre de la persona a quien no lo necesita | La señal lleva una referencia seudónima, no el nombre | Referencia seudónima de la persona | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F06 | T · Manipulación | Una señal ambigua se trata como cierta y abre un expediente sobre una persona | Corroboración humana antes de actuar; la señal ambigua se archiva o pide más contexto | Corroboración humana antes de actuar | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F06 | E · Elevación de privilegios | Un analista con conflicto de interés corrobora sobre una persona cercana | El analista con conflicto se reasigna | Revisor independiente del analista | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Una sanción se aplica de forma automática | Sanciones automáticas deshabilitadas | Sanciones automáticas deshabilitadas | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Se aplica una respuesta desproporcionada o disciplinaria que este patrón no decide | Solo se admiten las respuestas de una lista cerrada | Respuestas permitidas en lista cerrada | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | La misma persona corrobora y decide la intervención | El revisor es distinto del analista | Revisor independiente del analista | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F07 | I · Divulgación de información | Se conserva información de la persona sin límite | Retención por finalidad | Retención definida por finalidad | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F07 | I · Divulgación de información | El expediente de una finalidad abierta se conserva más allá de un máximo | Máximo de días de retención | Retención máxima en días | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela quién es la persona señalada o por qué se la señaló | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al origen | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó, quién la revisó y por qué | Evento correlacionado por decisión, con el revisor | Campos del evento de decisión | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda el nombre de la persona | El registro guarda la referencia seudónima | Referencia seudónima de la persona | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F08 | S · Suplantación | Otra persona se hace pasar por la persona señalada para impugnar o ver su expediente | Solo la persona señalada impugna su decisión | Impugnación por la persona señalada | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F08 | R · Repudio | La persona no puede dar su versión ni cuestionar la decisión | Canal de impugnación con plazo y revisión por una persona distinta | Impugnación por la persona señalada | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F08 | R · Repudio | Quien corrobora decide y no hay una segunda mirada. | Revisor independiente del analista | Revisor independiente del analista | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F09 | E · Elevación de privilegios | Se invoca un riesgo inminente para saltar la corroboración y castigar | Medida solo técnica, temporal y con revisión humana posterior | Medida cautelar acotada | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio.** Se analizan los flujos que cruzan un límite de confianza (del canal de reporte al análisis, de la persona señalada al responsable de intervención y de la respuesta hacia el canal de origen), los que tocan la identidad de la persona señalada (F01, F08), los que llevan datos personales de empleados (F01, F06, F02, F04, F08, F09), los administrativos sobre esos datos (la retención, F07) y las decisiones humanas sobre una persona aunque ocurran dentro de una misma zona (F06 y F02). Ese último caso se incluye de forma explícita para que dos flujos de una misma zona no se traten distinto sin razón.

**Etiquetas STRIDE.** STRIDE no tiene una categoría de privacidad. La fila de F05 «No se puede demostrar que se informó del tratamiento a las personas alcanzadas» se etiqueta como repudio porque lo que falta es la prueba de que se informó. Las de F07 sobre conservación se etiquetan como divulgación porque la información de una persona se mantiene expuesta más tiempo del necesario; la versión anterior la etiquetaba como repudio. Las filas de F06 (conflicto de interés) y de F02 (corroborar y decidir la misma persona) se etiquetan como elevación de privilegios por el abuso de autoridad. La de F09 usa la misma categoría porque invocar un riesgo inminente le da a una medida un alcance que la corroboración no autorizó.

**Filas reasignadas y nuevas.** El valor de «Corroboración humana antes de actuar» pasó de «obligatoria» a «obligatoria, con al menos dos evidencias»: el umbral de dos evidencias, que vivía fijo en el simulador, ahora es `humanrisk.min_evidence` en `config.yaml` y lo vigila `politica.json` (V06). La fila de F01 «Se recibe una señal ambigua y se trata como cierta» citaba «Sanciones automáticas deshabilitadas» (V01); se movió a F06, que es donde se corrobora, y ahora la sostiene «Corroboración humana antes de actuar» (V06), y V01 queda con la sanción automática de F02. La fila de F02 «Se conserva información de la persona sin límite» (V03) se movió a F07, que es donde se fija la retención. Las filas de F03 y F04 citaban «Datos excluidos del registro» (V04) para tres amenazas distintas: la respuesta con detalle pasó a «Respuesta mínima al origen» (V11) y la falta de rastro de la decisión a «Campos del evento de decisión» (V12); V04 queda con las credenciales y los tokens. Son nuevas las filas de F05 (finalidad y aviso), F01 (referencia seudónima), F06 (conflicto de interés), F02 (respuesta desproporcionada y revisor), F07 (máximo de retención), F04 (nombre de la persona en el registro), F08 (suplantación e impugnación) y F09 (medida cautelar).

### Flujos sin análisis STRIDE

Ninguno. F05, F06 y F07 estaban sin análisis en la versión anterior y ahora lo tienen: F05 cruza del canal no confiable al análisis y fija la finalidad y el aviso del tratamiento; F06 es una decisión humana sobre una persona y se analiza por eso, no por cruzar un límite (igual que F02); F07 es una operación administrativa sobre datos personales. F08 y F09 son nuevos: F08 cruza del lado de la persona señalada hacia el responsable y F09 es el camino que puede saltarse la corroboración.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Canal de reporte → Finalidad y contexto declarados | Formulario restringido | purpose, contexto | 🔒 interno | Se rechaza una señal sin finalidad y sin aviso previo del tratamiento |
| F01 | Canal de reporte → Analista autorizado | Formulario restringido | signal_id, subject_ref, context, purpose | 🔒 confidencial | El analista verifica finalidad y contexto, evita inferencias no sustentadas y recibe solo una referencia seudónima de la persona. |
| F06 | Analista autorizado → Corroboración humana | Revisión humana | signal_id, evidencias | 🔒 confidencial | Una señal ambigua se archiva o pide más contexto; un analista con conflicto de interés se reasigna. |
| F02 | Analista autorizado → Responsable de intervención | Expediente de intervención | signal_id, action, reviewer, retention_class | 🔒 confidencial | El responsable verifica autoridad y proporcionalidad de la acción. |
| F07 | Responsable de intervención → Retención por finalidad | Evento programado | retention_class | 🔒 interno | El expediente se elimina al vencer su finalidad o su máximo |
| F03 | Analista autorizado → Canal de reporte | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Analista autorizado → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, subject_ref, decisión, approver_ref, versión de política | 🔒 confidencial | El registro valida identidad, integridad y minimización. |
| F08 | Persona señalada → Responsable de intervención | Solicitud de revisión | signal_id, persona_ref, motivo | 🔒 confidencial | Solo la persona señalada impugna, dentro del plazo, y la revisa alguien distinto de quien decidió. |
| F09 | Analista autorizado → Medida cautelar técnica | Solicitud de medida cautelar | signal_id, medida, horas | 🔒 confidencial | La medida es técnica, dura hasta el máximo y exige una revisión humana posterior. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"signal_id": "SG-01", "subject_ref": "p-3fa91c2e", "context": "<redacted>", "purpose": "prevención", "action": "conversación", "reviewer": "<rol>", "retention_class": "corta"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos (180 días de retención con tope de 365, 10 días de impugnación con tope de 30, 24 horas de medida cautelar con tope de 72, y el mínimo de dos evidencias, `humanrisk.min_evidence`) son hipótesis de laboratorio, no política corporativa. Los topes de 365 días, 30 días y 72 horas son los que exigen las pruebas V10, V13 y V14.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Sanciones automáticas deshabilitadas | `deshabilitadas` | Responsable de intervención | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PS-8: emplear un proceso formal de sanciones para quienes incumplen las políticas y procedimientos de seguridad y privacidad; la guía dice que las sanciones reflejan las leyes aplicables y que se consulta a la asesoría jurídica. Cobertura parcial: pide un proceso formal, no prohíbe sancionar de forma automática; esa prohibición es decisión del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [RGPD (Reglamento (UE) 2016/679)](https://gdpr-info.eu/art-22-gdpr/) · art. 22(1): la persona tiene derecho a no ser objeto de una decisión basada únicamente en un tratamiento automatizado, incluida la elaboración de perfiles, que produzca efectos jurídicos o la afecte significativamente de modo similar. Cobertura parcial: el artículo admite excepciones (contrato, ley, consentimiento explícito) y se aplica a decisiones con esos efectos; si una sanción los tiene depende del derecho laboral aplicable (contrastada con el texto del artículo en una transcripción no oficial, leída el 2026-12-23; fuente no registrada: gdpr-info.eu no figura en sources.json y EUR-Lex no devolvió contenido legible) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Acceso por necesidad | `por necesidad` | Analista autorizado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: emplear el principio de mínimo privilegio, permitiendo solo los accesos autorizados que los usuarios necesitan para sus tareas asignadas. Cobertura parcial: el control es sobre sistemas; qué roles leen las señales sobre personas es decisión del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-12: implementar un programa de amenazas internas con un equipo multidisciplinario de manejo de incidentes; la guía advierte que usar registros de recursos humanos puede generar preocupaciones significativas de privacidad y que un equipo legal asegura que el monitoreo cumpla las leyes. Cobertura parcial: no trata de quién decide una respuesta sobre una persona (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Retención definida por finalidad | `según finalidad` | Analista autorizado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12: gestionar y retener la información de acuerdo con las leyes, normas y requisitos operativos aplicables. Cobertura parcial: no fija plazos; deja a la organización qué se retiene y por cuánto (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12(3): usar técnicas para eliminar, destruir o borrar la información al terminar su período de retención; la guía recomienda eliminar la información que ya no se necesita para reducir riesgos de seguridad y de privacidad (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [RGPD (Reglamento (UE) 2016/679)](https://gdpr-info.eu/art-5-gdpr/) · art. 5(1)(e): los datos personales se conservan en una forma que permita identificar a las personas por no más tiempo del necesario para los fines del tratamiento («limitación del plazo de conservación»). Cobertura parcial: no fija un plazo (contrastada con el texto del artículo en una transcripción no oficial, leída el 2026-12-23; fuente no registrada: gdpr-info.eu no figura en sources.json y EUR-Lex no devolvió contenido legible) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros de auditoría establecen qué evento ocurrió, cuándo, dónde, su origen, su resultado y la identidad de los sujetos u objetos asociados; la guía pide considerar cómo los registros pueden revelar información de las personas. Cobertura parcial: dice qué debe contener un registro, no qué excluir (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Finalidad declarada obligatoria | `obligatoria` | Canal de reporte | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PT-3: identificar y documentar los fines del tratamiento de información personal y restringir el tratamiento a lo que sea compatible con esos fines. Cobertura parcial: no dice que cada señal lleve su finalidad (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [RGPD (Reglamento (UE) 2016/679)](https://gdpr-info.eu/art-5-gdpr/) · art. 5(1)(b): los datos personales se recogen con fines determinados, explícitos y legítimos y no se tratan de manera incompatible con ellos («limitación de la finalidad»). Cobertura parcial: es un principio del tratamiento, no un campo del formulario (contrastada con el texto del artículo en una transcripción no oficial, leída el 2026-12-23; fuente no registrada: gdpr-info.eu no figura en sources.json y EUR-Lex no devolvió contenido legible) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Corroboración humana antes de actuar | `obligatoria, con al menos dos evidencias` | Analista autorizado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-12: implementar un programa de amenazas internas con un equipo multidisciplinario de manejo de incidentes; la guía advierte que usar registros de recursos humanos puede generar preocupaciones significativas de privacidad y que un equipo legal asegura que el monitoreo cumpla las leyes. Cobertura parcial: no trata de quién decide una respuesta sobre una persona (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Revisor independiente del analista | `persona distinta del analista` | Responsable de intervención | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: dividir las funciones entre distintas personas o roles para reducir el riesgo de abuso de privilegios sin colusión. Cobertura parcial: trata de las autorizaciones de acceso al sistema, no de quién decide una respuesta sobre una persona (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-2(1): emplear evaluadores independientes; la guía define la imparcialidad como la ausencia de conflictos de interés reales o percibidos y pide que los evaluadores no evalúen su propio trabajo. Cobertura parcial: trata de evaluaciones de controles, no de decisiones sobre personas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Respuestas permitidas en lista cerrada | `ninguna, conversación o capacitación` | Responsable de intervención | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PS-8: emplear un proceso formal de sanciones para quienes incumplen las políticas y procedimientos de seguridad y privacidad; la guía dice que las sanciones reflejan las leyes aplicables y que se consulta a la asesoría jurídica. Cobertura parcial: pide un proceso formal, no prohíbe sancionar de forma automática; esa prohibición es decisión del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Referencia seudónima de la persona | `referencia seudónima` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12(1): limitar la información personal tratada en su ciclo de vida a los elementos que defina la organización; la guía dice que limitar su uso cuando no hace falta operativamente reduce el riesgo de privacidad. Cobertura parcial: no habla de seudonimización; la referencia seudónima es la aplicación del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [RGPD (Reglamento (UE) 2016/679)](https://gdpr-info.eu/art-5-gdpr/) · art. 5(1)(c): los datos personales son adecuados, pertinentes y limitados a lo necesario para los fines del tratamiento («minimización de datos»). Cobertura parcial: no menciona la seudonimización (contrastada con el texto del artículo en una transcripción no oficial, leída el 2026-12-23; fuente no registrada: gdpr-info.eu no figura en sources.json y EUR-Lex no devolvió contenido legible) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Retención máxima en días | `180 días` | Responsable de intervención | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12: gestionar y retener la información de acuerdo con las leyes, normas y requisitos operativos aplicables. Cobertura parcial: no fija plazos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Respuesta mínima al origen | `correlation_id, decisión y reason_code` | Analista autorizado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para corregir sin revelar información que se pueda explotar, y revelarlos solo a quien se defina; la guía incluye la información personal entre lo explotable. Cobertura parcial: no habla de canales de señales sobre personas; el canal de respuesta mínimo es decisión de diseño (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Campos del evento de decisión | `ocho campos y el revisor` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué evento ocurrió, cuándo, dónde, su origen, su resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría para los tipos de evento definidos, con el contenido que fija AU-3. Cobertura parcial: qué decisiones se auditan y los campos exactos son criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Impugnación por la persona señalada | `disponible` | Responsable de intervención | [RGPD (Reglamento (UE) 2016/679)](https://gdpr-info.eu/art-22-gdpr/) · art. 22(3): en los casos de excepción de los apartados 2(a) y 2(c), el responsable aplica medidas adecuadas que incluyen, como mínimo, el derecho a obtener intervención humana, a expresar su punto de vista y a impugnar la decisión. Cobertura parcial: aplica a decisiones basadas únicamente en tratamiento automatizado; este patrón no decide de forma automatizada y ofrece la misma garantía como práctica propia; los plazos son del laboratorio (contrastada con el texto del artículo en una transcripción no oficial, leída el 2026-12-23; fuente no registrada: gdpr-info.eu no figura en sources.json y EUR-Lex no devolvió contenido legible) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V13 |
| Medida cautelar acotada | `solo técnica, hasta 24 horas` | Responsable de intervención | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4(6): implementar una capacidad de manejo de incidentes que involucren amenazas internas; la guía dice que un enfoque explícito aporta respuestas apropiadas y oportunas. Cobertura parcial: no limita el tipo ni la duración de una medida; la restricción es decisión del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V14 |
| Aviso previo del tratamiento | `obligatorio` | Canal de reporte | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PT-5: dar a las personas un aviso del tratamiento de su información personal que sea claro, en lenguaje sencillo, e identifique la autoridad y los fines del tratamiento. Cobertura parcial: es un control sobre el aviso, no sobre este canal (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [RGPD (Reglamento (UE) 2016/679)](https://gdpr-info.eu/art-88-gdpr/) · art. 88(2): las normas de los Estados miembros sobre el tratamiento de datos de empleados incluyen medidas adecuadas y específicas para salvaguardar la dignidad humana, los intereses legítimos y los derechos fundamentales, con atención a la transparencia y a los sistemas de supervisión en el lugar de trabajo. Cobertura parcial: remite al derecho de cada Estado miembro y no fija el contenido del aviso (contrastada con el texto del artículo en una transcripción no oficial, leída el 2026-12-23; fuente no registrada: gdpr-info.eu no figura en sources.json y EUR-Lex no devolvió contenido legible) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V15 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; no se leyó la página de csrc.nist.gov de SP 800-53. Los artículos 5, 22, 35 y 88 del RGPD se leyeron en una transcripción no oficial de su texto (gdpr-info.eu): EUR-Lex no devolvió contenido legible a `web_fetch` ni a `curl` (respuesta vacía). `gdpr-info.eu` no figura en `sources.json`, así que cada cláusula del RGPD lo dice. La página de CISA sobre mitigación de amenazas internas respondió 403 y no se leyó. La cita anterior del patrón a PS-4 (terminación de personal) para la retención no sostenía el valor: PS-4 trata de deshabilitar el acceso y recuperar los activos al terminar un empleo, no de cuánto se conserva un expediente; se retiró y la retención queda con SI-12, SI-12(3) y el art. 5(1)(e). La cita anterior a PS-8 y PM-12 se conserva con su cobertura parcial: ninguno de los dos controles dice que una sanción no pueda ser automática.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Sanciones automáticas deshabilitadas | **Parcial.** PS-8 pide un proceso formal de sanciones que refleje las leyes aplicables y consulte a la asesoría jurídica; PM-12 advierte del riesgo de privacidad de usar registros de recursos humanos. El art. 22(1) del RGPD da el derecho a no ser objeto de una decisión basada únicamente en un tratamiento automatizado con efectos jurídicos o similares, con excepciones. Ninguno exige que la sanción no sea automática: es la lectura del patrón |
| Acceso por necesidad | **Parcial.** AC-6 pide solo los accesos necesarios para las tareas asignadas; PM-12 pide un equipo multidisciplinario. Qué roles leen una señal sobre una persona es decisión del patrón |
| Retención definida por finalidad | **Parcial.** SI-12 remite a las leyes y requisitos aplicables, SI-12(3) pide eliminar al terminar la retención y el art. 5(1)(e) limita la conservación al tiempo necesario. Ninguno fija un plazo |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe contener un registro y su guía pide considerar cómo los registros revelan información de las personas; no dice qué excluir |
| Finalidad declarada obligatoria | **Parcial.** PT-3 pide identificar y documentar los fines y restringir el tratamiento a lo compatible; el art. 5(1)(b) establece la limitación de la finalidad. Que cada señal lleve su finalidad es la aplicación del patrón |
| Corroboración humana antes de actuar | **Hipótesis.** PM-12 pone a un equipo multidisciplinario en el manejo de amenazas internas y advierte del riesgo de usar registros de recursos humanos; ningún control leído pide corroborar una señal con dos evidencias. El umbral de dos evidencias es del laboratorio |
| Revisor independiente del analista | **Hipótesis.** AC-5 separa funciones del sistema y CA-2(1) pide evaluadores sin conflicto de interés; los dos tratan de sistemas y controles, no de decisiones sobre personas |
| Respuestas permitidas en lista cerrada | **Hipótesis.** PS-8 remite las sanciones a un proceso formal; ninguna fuente leída define una lista de respuestas proporcionales. La lista (ninguna, conversación o capacitación) es del patrón |
| Referencia seudónima de la persona | **Parcial.** SI-12(1) limita los elementos de información personal tratados y el art. 5(1)(c) pide minimización; ninguno habla de seudonimización. La referencia seudónima sigue siendo un dato personal |
| Retención máxima en días | **Hipótesis (valor).** SI-12 deja los plazos a la organización. Los 180 días y el tope de 365 son del laboratorio |
| Respuesta mínima al origen | **Hipótesis.** SI-11 pide mensajes de error sin información explotable e incluye la información personal entre lo explotable; no habla de canales de señales sobre personas |
| Campos del evento de decisión | **Hipótesis (valor).** AU-3 y AU-12 dicen qué debe contener un registro y que se genere; los ocho campos y el revisor son criterio del patrón |
| Impugnación por la persona señalada | **Parcial.** El art. 22(3) garantiza, en los casos de excepción de las letras (a) y (c) del apartado 2, el derecho a obtener intervención humana, expresar el punto de vista e impugnar la decisión; aplica a decisiones basadas únicamente en tratamiento automatizado y este patrón no decide así. Ofrece la misma garantía como práctica propia. Los 10 días y el tope de 30 son del laboratorio |
| Medida cautelar acotada | **Hipótesis (valor).** IR-4(6) pide una capacidad de manejo de incidentes con amenazas internas; no limita el tipo ni la duración de una medida. Las 24 horas, el tope de 72 y la restricción a medidas técnicas son del patrón |
| Aviso previo del tratamiento | **Parcial.** PT-5 pide un aviso claro que identifique la autoridad y los fines; el art. 88(2) pide transparencia y atención a los sistemas de supervisión en el trabajo y remite al derecho de cada Estado miembro. El contenido del aviso lo define el dueño con Legal |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Sanciones automáticas deshabilitadas | `deshabilitadas` | ninguna señal produce una sanción ni otra acción sin revisión humana | Decisiones injustas basadas en señales ambiguas. | Eliminar la automatización retrasa la respuesta ante un riesgo real; se compensa con la medida cautelar técnica acotada. | V01 |
| Acceso por necesidad | `por necesidad` | solo roles definidos acceden a las señales y a los expedientes | Información sobre personas visible a muchos. | Un acceso muy estrecho concentra el riesgo en pocas personas. | V02 |
| Retención definida por finalidad | `según finalidad` | los expedientes se conservan solo mientras sirven a su finalidad y se eliminan al cerrarse | Se acumula información sensible sobre personas. | Retener poco limita el análisis de patrones. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Finalidad declarada obligatoria | `obligatoria` | ninguna señal sobre una persona se procesa sin una finalidad declarada | Se vigila sin objeto y cualquier señal sirve para cualquier uso. | Una finalidad rígida frena una señal que no encaja; se compensa con una lista de finalidades revisable. | V05 |
| Corroboración humana antes de actuar | `obligatoria, con al menos dos evidencias` | una persona corrobora cada señal con al menos dos evidencias independientes antes de abrir un expediente; la señal ambigua se archiva o pide más contexto | Una señal ambigua abre un expediente y la persona queda marcada sin sustento. | Exigir más evidencias deja pasar señales reales; se compensa con el pedido de más contexto y con la medida cautelar técnica. | V06 |
| Revisor independiente del analista | `persona distinta del analista` | quien corrobora no decide la intervención ni la revisa; un analista con conflicto de interés se reasigna | Quien corrobora decide y no hay una segunda mirada. | Una célula pequeña no siempre tiene otra persona con acceso; se compensa con un revisor de otra área. | V07 |
| Respuestas permitidas en lista cerrada | `ninguna, conversación o capacitación` | la respuesta sale de una lista cerrada (ninguna, conversación o capacitación); la medida disciplinaria no la decide este patrón | Se aplica una respuesta desproporcionada o una medida disciplinaria sin el proceso formal. | Una lista corta impide matizar; se compensa con derivar el caso al proceso formal fuera de este patrón. | V08 |
| Referencia seudónima de la persona | `referencia seudónima` | señales, eventos y registros llevan una referencia seudónima; el nombre solo lo resuelve quien necesita actuar | El nombre de la persona circula en señales y registros y se filtra. | Resolver el nombre agrega un paso; se compensa con un acceso rápido para el responsable. | V09 |
| Retención máxima en días | `180 días` | un expediente abierto se elimina como máximo a los 180 días (tope del laboratorio de 1 a 365) | Un expediente sin cerrar se conserva indefinidamente. | Un máximo corto elimina un caso que sigue en curso; se compensa con una renovación motivada. | V10 |
| Respuesta mínima al origen | `correlation_id, decisión y reason_code` | la respuesta trae solo el identificador de correlación, la decisión y el código de motivo | La respuesta le dice a quien reporta quién es la persona señalada o por qué. | Menos detalle para quien reportó; se compensa con el identificador y el registro. | V11 |
| Campos del evento de decisión | `ocho campos y el revisor` | cada decisión deja sello de tiempo, correlación, referencia seudónima, decisión, motivo, versión de política, operación y objeto; la revisada, además, el revisor | No se puede reconstruir quién decidió ni por qué. | Más campos son más datos sobre personas; se compensa con la referencia seudónima. | V12 |
| Impugnación por la persona señalada | `disponible` | la persona señalada puede impugnar dentro de 10 días (tope del laboratorio de 1 a 30) y la revisa alguien distinto de quien decidió | La persona no puede dar su versión y una decisión errónea queda firme. | Un plazo largo mantiene la incertidumbre sobre la persona y el equipo. | V13 |
| Medida cautelar acotada | `solo técnica, hasta 24 horas` | ante un riesgo inminente solo cabe una medida técnica (por ejemplo suspender un acceso) hasta 24 horas (tope del laboratorio de 1 a 72), con revisión humana posterior | El riesgo inminente se usa para castigar sin corroborar. | Sin medida cautelar un riesgo real avanza mientras se corrobora. | V14 |
| Aviso previo del tratamiento | `obligatorio` | el tratamiento de señales sobre personas empieza solo con un aviso publicado y comprensible, revisado con Recursos Humanos y Legal | Las personas no saben que sus señales se tratan y la organización no puede demostrar transparencia. | Un aviso detallado revela qué se vigila; se compensa con describir finalidades y no umbrales. | V15 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Responsable de intervención | [Parámetros del componente](config.yaml) | [Sanciones automáticas deshabilitadas](Validacion.md#v01)<br>[Revisor independiente del analista](Validacion.md#v07)<br>[Respuestas permitidas en lista cerrada](Validacion.md#v08)<br>[Retención máxima en días](Validacion.md#v10)<br>[Impugnación por la persona señalada](Validacion.md#v13)<br>[Medida cautelar acotada](Validacion.md#v14) |
| Analista autorizado | [Parámetros del componente](config.yaml) | [Acceso por necesidad](Validacion.md#v02)<br>[Retención definida por finalidad](Validacion.md#v03)<br>[Corroboración humana antes de actuar](Validacion.md#v06)<br>[Respuesta mínima al origen](Validacion.md#v11) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Referencia seudónima de la persona](Validacion.md#v09)<br>[Campos del evento de decisión](Validacion.md#v12) |
| Canal de reporte | [Parámetros del componente](config.yaml) | [Finalidad declarada obligatoria](Validacion.md#v05)<br>[Aviso previo del tratamiento](Validacion.md#v15) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_intervencion_simulado.py`](pruebas/test_intervencion_simulado.py) | Criterio de V01 a V15 contra un canal de señales y expedientes simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), y contra variantes defectuosas de `config.yaml`. Las señales, los roles, los nombres y los días son diccionarios y números en memoria con nombres sintéticos; no hay sistema de detección, directorio, correo, mensajería ni personas reales. | Propuesto, sintético, no ejecutado contra un entorno real. |


```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1
```

## Operación y escenarios de fallo

- Señal ambigua: se archiva o se pide más contexto; no abre un expediente.
- Conflicto de interés del analista: se reasigna a otra persona antes de corroborar.
- Quien corroboró intenta decidir: se rechaza; decide un revisor distinto.
- Medida disciplinaria solicitada: se rechaza y el caso se deriva al proceso formal de Recursos Humanos, fuera de este patrón.
- Señal de riesgo inminente: se escala a seguridad con una medida técnica, de hasta 24 horas, y una revisión humana posterior; si la revisión no confirma el riesgo, la medida se levanta.
- Persona que impugna: otra persona la revisa dentro del plazo; quien no es la persona señalada recibe un rechazo.
- Aviso sin publicar o señal sin finalidad: no se procesa.
- Expediente cerrado o vencido: se elimina en la purga; si la purga falla, se reintenta y el fallo queda en el registro.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; los artículos 5, 22, 35 y 88 del RGPD con una transcripción no oficial (gdpr-info.eu, fuente no registrada en `sources.json`) porque EUR-Lex no fue legible. CISA no se pudo leer (403). No se leyeron NIST SP 800-50 Rev. 1 ni SP 800-181 Rev. 1 para este patrón, ni las directrices del Comité Europeo de Protección de Datos sobre decisiones automatizadas y sobre supervisión de empleados. CIS Controls v8.1, la referencia de `contrato.json`, solo tiene página pública sin el texto de los safeguards. OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** los 180 días de retención con tope de 365, los 10 días de impugnación con tope de 30, las 24 horas de medida cautelar con tope de 72, las dos evidencias de corroboración y todos los valores de `config.yaml` son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo y no toca ningún sistema ni a ninguna persona.
- **Base jurídica:** el patrón no define la base de licitud del tratamiento ni las reglas laborales locales (el art. 88 remite al derecho de cada Estado miembro y a los convenios colectivos), ni la participación de los representantes de los trabajadores. Se necesita a Legal y a Recursos Humanos antes de usarlo.
- **Evaluación de impacto:** el art. 35 del RGPD exige una evaluación de impacto cuando una evaluación sistemática de aspectos personales basada en tratamiento automatizado produce decisiones con efectos significativos sobre la persona. Si este tratamiento la requiere lo decide el dueño con el delegado de protección de datos; el patrón no la hace.
- **Artículo 22:** el patrón no toma decisiones basadas únicamente en tratamiento automatizado, por lo que la garantía del art. 22(3) no le aplica en rigor. La impugnación se ofrece como práctica propia, no como cumplimiento de ese artículo.
- **Seudonimia:** la referencia seudónima sigue siendo un dato personal. Dónde se guarda la correspondencia con la persona y quién puede resolverla no se define aquí.
- **Retención del registro de eventos:** el patrón define la retención del expediente, no la del registro protegido de eventos, que también guarda una referencia a la persona y necesita su propio plazo.
- **Corroboración:** qué cuenta como una evidencia, y por qué dos, es criterio del analista y del dueño; el simulador solo cuenta evidencias.
- **Revisor independiente:** en un equipo pequeño puede no haber otra persona con acceso; el patrón propone un revisor de otra área sin modelarlo.
- **Medidas disciplinarias:** quedan fuera; el patrón entrega un expediente corroborado y el proceso formal lo conduce Recursos Humanos con asesoría jurídica.
- **Otros dominios:** las herramientas que generan las señales (monitoreo, prevención de fuga de datos) son del dominio 11 (operaciones de seguridad) y no se modelan; la identidad real del analista, del revisor y de la persona señalada es del dominio 04; el gobierno del riesgo humano y la decisión delegada son del dominio 01.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`; `contrato.json` conserva su fuente (CIS Controls v8.1) sin cláusulas leídas.
- **OSA:** SP-014 y SP-037 se leyeron en sus líneas de amenazas y controles; ver «Estándares y fundamentos técnicos».
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Definir las finalidades y el aviso del tratamiento con Recursos Humanos y Legal, y decidir si hace falta una evaluación de impacto.
2. Aprobar los roles con acceso y los revisores, y cómo se declara un conflicto de interés.
3. Definir la lista cerrada de respuestas, el proceso formal al que se derivan las medidas disciplinarias y qué evidencias bastan para corroborar.
4. Definir el canal de impugnación, su plazo y quién revisa.
5. Definir la medida cautelar técnica permitida, su duración máxima y la revisión posterior.
6. Definir la referencia seudónima, quién la resuelve, la retención del expediente y la del registro de eventos.
7. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado, sin datos de personas reales, y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): PS-8, PM-12, AC-6, AC-5, CA-2(1), SI-12, SI-12(1), SI-12(3), AU-3, AU-12, PT-3, PT-5, SI-11 e IR-4(6). Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov no se leyó. PS-4 (terminación de personal) se leyó y se retiró de los parámetros: trata de deshabilitar el acceso y recuperar los activos al terminar un empleo, no de la retención.
- [RGPD, art. 5](https://gdpr-info.eu/art-5-gdpr/), [art. 22](https://gdpr-info.eu/art-22-gdpr/), [art. 35](https://gdpr-info.eu/art-35-gdpr/) y [art. 88](https://gdpr-info.eu/art-88-gdpr/) (Reglamento (UE) 2016/679): se leyó el texto de los cuatro artículos en una transcripción no oficial el 2026-12-23. Fuente no registrada: gdpr-info.eu no figura en `sources.json`. EUR-Lex no devolvió contenido legible. El art. 35 se lee como contexto del riesgo residual y no respalda ningún parámetro.
- [OSA SP-014 Awareness and Training Pattern](../../../../osa/patterns/sp-014.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-014/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyeron la ficha y las líneas de amenazas y controles de la tarjeta local. Correspondencia: T-AT-002 (amenaza interna, maliciosa o negligente; PS-02, PS-03, PS-06, PS-08, AT-02) con «Sanciones automáticas deshabilitadas» (V01) y «Respuestas permitidas en lista cerrada» (V08) en PS-08. SP-014 no trae PM-12, AC-06, SI-12 ni PT-3, así que la finalidad, la retención, la seudonimia y el aviso no tienen contraparte en esa tarjeta.
- [OSA SP-037 Privileged User Management](../../../../osa/patterns/sp-037.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-037/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la línea de T-PUM-005 (amenaza interna de administradores privilegiados; AC-12, AU-03, AU-12, AU-06, PM-12, AC-05). Correspondencia con «Campos del evento de decisión» (V12; AU-3 y AU-12), «Revisor independiente del analista» (V07; AC-5) y PM-12. Esa tarjeta trata de administradores, no de señales sobre empleados ni de la impugnación por la persona, que no tienen contraparte en OSA.
- Los demás valores (plazos, topes, umbral de evidencias y campos del evento) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo los cuatro artículos del RGPD en gdpr-info.eu y el catálogo OSCAL local. Current/Target/GAP corporativos no establecidos.
