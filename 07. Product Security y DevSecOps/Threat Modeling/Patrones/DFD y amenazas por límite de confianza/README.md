# DFD y amenazas por límite de confianza

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Cada flujo que cruza un límite de confianza se analiza por amenazas y cada amenaza queda ligada a un control y a una prueba.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-22, citas leídas contra la fuente por un agente y revisión independiente de las citas aprobada; sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Revisión independiente de citas por agente: aprobada el 2026-12-22 (tanda 2 de la ola 1, [informe](../../../../.atlas/decisiones/evidencia/ola-07/revisiones/2026-12-22-015935-review.md)); revisión humana pendiente |
| Alcance | Modelo de flujos, análisis por límite de confianza, vínculo de amenaza con control y prueba y revisión ante cambios |
| Fuera de alcance | Ejecución de las pruebas y gestión de riesgos corporativos |

## Aplicabilidad

**Úsalo cuando:** los modelos de amenazas se hacen una vez, quedan desactualizados y no se relacionan con controles ni pruebas.

**No lo uses (o adáptalo) cuando:** el sistema es trivial y no cruza límites de confianza.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** El equipo hizo un modelo de amenazas hace dos años. Después se quitó una mitigación pero la amenaza correspondiente sigue marcada como «cubierta». En un incidente se descubre que el modelo mentía: nadie lo había revisado desde entonces.

**La idea.** El equipo mantiene un diagrama de flujos versionado con los límites de confianza. Cada flujo se analiza con un método (STRIDE u otro razonado), y cada amenaza se vincula a un control y a una prueba. Cuando cambia un límite o se retira un control, el modelo se revisa.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se dibuja el DFD**

El equipo identifica procesos, datos y límites de confianza.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph EQ["Equipo de diseño<br/>&nbsp;"]
  A["👤 Equipo de diseño<br/>describe el sistema"]
  DFD[/"🧭 DFD con límites de confianza"/]
 end
 subgraph REV["Revisión de amenazas<br/>&nbsp;"]
  B["🛡️ Revisión de amenazas<br/>método, supuestos"]
 end
 A -->|"F05 · dibujar el DFD"| DFD
 DFD -->|"F01 · modelo de flujos"| B
 style EQ fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style REV fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Equipo de diseño → DFD con límites de confianza | Entrega de diseño | procesos, almacenes, flujos | 🔒 interno | Todo flujo que cruza un límite se identifica |
| F01 | DFD con límites de confianza → Revisión de amenazas | Modelo versionado de activos y flujos | flow_id, source, target, data, boundary | 🔒 interno | El revisor comprueba emisor, datos, protocolo, destino y abuso, y registra supuestos. |

**2. Se analizan las amenazas por flujo**

La revisión aplica STRIDE a cada flujo que cruza un límite.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph EQ["Equipo de diseño<br/>&nbsp;"]
  A["👤 Equipo de diseño<br/>describe el sistema"]
 end
 subgraph REV["Revisión de amenazas<br/>&nbsp;"]
  B["🛡️ Revisión de amenazas<br/>método, supuestos"]
  STR[/"🧱 Análisis STRIDE por flujo"/]
 end
 B -->|"F06 · amenazas por flujo"| STR
 B -->|"F03 · resultado"| A
 style EQ fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style REV fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Revisión de amenazas → Análisis STRIDE por flujo | Análisis | flujo, categoría STRIDE | 🔒 interno | Cada flujo cruzando un límite se analiza |
| F03 | Revisión de amenazas → Equipo de diseño | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Las mitigaciones se registran**

Cada amenaza tiene mitigación, dueño y entrada en el backlog.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph REV["Revisión de amenazas<br/>&nbsp;"]
  B["🛡️ Revisión de amenazas<br/>método, supuestos"]
 end
 subgraph MIT["Registro de mitigaciones<br/>&nbsp;"]
  C[("⚙️ Registro de mitigaciones<br/>control y prueba")]
  BAK[("📋 Backlog de controles")]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · amenaza y control"| C
 C -->|"F07 · crear tareas de mitigación"| BAK
 B -.->|"F04 · decisión y correlación"| L
 style REV fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style MIT fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Revisión de amenazas → Registro de mitigaciones | Registro de amenaza y prueba | threat_id, flow_ref, control, test_ref | 🔒 interno | El dueño vincula el control con una prueba y el riesgo residual. |
| F07 | Registro de mitigaciones → Backlog de controles | Alta de tarea | amenaza, dueño, plazo | 🔒 interno | Cada mitigación tiene dueño |
| F04 | Revisión de amenazas → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟨 Gobierno y decisión · 🟪 Datos · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F07 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Equipo de diseño<br/>describe el sistema
 participant n_DFD as 🧭 DFD con límites de confianza
 participant n_B as 🛡️ Revisión de amenazas<br/>método, supuestos
 participant n_STR as 🧱 Análisis STRIDE por flujo
 participant n_C as ⚙️ Registro de mitigaciones<br/>control y prueba
 participant n_BAK as 📋 Backlog de controles
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se dibuja el DFD
 n_A->>n_DFD: F05 · dibujar el DFD
 n_DFD->>n_B: F01 · modelo de flujos
 end
 rect rgb(236,253,245)
 Note over n_A,n_STR: 2. Se analizan las amenazas por flujo
 n_B->>n_STR: F06 · amenazas por flujo
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Las mitigaciones se registran
 n_B->>n_C: F02 · amenaza y control
 n_C->>n_BAK: F07 · crear tareas de mitigación
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Describir"]
  direction TB
  sp1[" "]:::sep
  c1_1["Método de análisis"]:::ctl
  c1_2["DFD con límites de confianza"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Analizar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Cobertura de flujos relevantes"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Mantener"]
  direction TB
  sp3[" "]:::sep
  c3_1["Revisión ante cambios"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Datos excluidos del registro"]:::ctl
  c4_2["Dueño y plazo de cada mitigación"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/Validacion.md#v06" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Amenazas no analizadas por falta de método"]:::amen
  g1_2["El modelo se desactualiza"]:::amen
  g1_3["Una amenaza marcada como cubierta sin control ni prueba"]:::amen
  g1_4["Se elimina una mitigación pero la amenaza sigue «cubierta»"]:::amen
  g1_5["El DFD omite un flujo que cruza un límite o dibuja un límite donde no existe, y el análisis parte de un modelo incorrecto"]:::amen
  g1_6["Una mitigación aprobada no tiene dueño ni plazo y nadie responde por ella; el modelo la muestra como cubierta"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SA-8"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · CM-4"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · RA-3"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · SA-11(2)"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · PL-8"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · CA-5"]:::fund
  g2_7["OWASP Threat Modeling Cheat Sheet"]:::fund
  g2_8["OWASP Logging Cheat Sheet"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Describir** — _¿Qué flujos y límites hay?_<br>Si falla: lo no descrito no se analiza.
- **2 · Analizar** — _¿Con qué método?_<br>Si falla: huecos.
- **3 · Mantener** — _¿Sigue siendo cierto?_<br>Si falla: modelo desactualizado.
- **4 · Registrar** — _¿Quién decidió qué?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Describir | Método de análisis | [Validacion.md#v01](Validacion.md#v01) |
|  | DFD con límites de confianza | [Validacion.md#v05](Validacion.md#v05) |
| 2 · Analizar | Cobertura de flujos relevantes | [Validacion.md#v03](Validacion.md#v03) |
| 3 · Mantener | Revisión ante cambios | [Validacion.md#v02](Validacion.md#v02) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
|  | Dueño y plazo de cada mitigación | [Validacion.md#v06](Validacion.md#v06) |

**Riesgos cubiertos:** [Amenazas no analizadas por falta de método](Validacion.md#v01) · [El modelo se desactualiza](Validacion.md#v02) · [Una amenaza marcada como cubierta sin control ni prueba](Validacion.md#v03) · [Se elimina una mitigación pero la amenaza sigue «cubierta»](Validacion.md#v02) · [El DFD omite un flujo que cruza un límite o dibuja un límite donde no existe, y el análisis parte de un modelo incorrecto](Validacion.md#v05) · [Una mitigación aprobada no tiene dueño ni plazo y nadie responde por ella; el modelo la muestra como cubierta](Validacion.md#v06)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SA-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · RA-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-11(2)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PL-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-5](README.md#estándares-y-fundamentos-técnicos) · [OWASP Threat Modeling Cheat Sheet](README.md#estándares-y-fundamentos-técnicos) · [OWASP Logging Cheat Sheet](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | R · Repudio | Amenazas no analizadas por falta de método | Método declarado | Método de análisis | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | T · Manipulación | El modelo se desactualiza | Revisión ante cambios de límite | Revisión ante cambios | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F01 | T · Manipulación | El DFD omite un flujo que cruza un límite o dibuja un límite donde no existe, y el análisis parte de un modelo incorrecto | DFD versionado con flujos y límites, comparado con el sistema en cada revisión | DFD con límites de confianza | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F02 | R · Repudio | Una amenaza marcada como cubierta sin control ni prueba | Cada amenaza con control y prueba | Cobertura de flujos relevantes | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Se elimina una mitigación pero la amenaza sigue «cubierta» | Revisión al retirar un control | Revisión ante cambios | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F07 | R · Repudio | Una mitigación aprobada no tiene dueño ni plazo y nadie responde por ella; el modelo la muestra como cubierta | Cada mitigación se registra con dueño y plazo | Dueño y plazo de cada mitigación | [V06](Validacion.md#v06) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

### Flujos sin análisis STRIDE

Dos flujos no tienen fila STRIDE a propósito (decisión [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md)). Quedan como riesgo residual visible y `medir_profundidad.py` los sigue contando como brecha.

| Flujo | Razón |
|---|---|
| F05 · dibujar el DFD | Ocurre dentro de la zona del equipo de diseño: no cruza un límite de confianza, no transporta identidad ni secretos y no es administrativo. Que el DFD omita un flujo o dibuje mal un límite se analiza en F01 (V05). |
| F06 · amenazas por flujo | Ocurre dentro de la zona de revisión: no cruza un límite de confianza, no transporta identidad ni secretos y no es administrativo. Que un flujo quede sin análisis se analiza en F01 (V01), y que una amenaza quede sin control ni prueba, en F02 (V03). |

La misma razón consta en el campo `sin_stride` de cada flujo en [`arquitectura.json`](arquitectura.json). El riesgo residual es que el análisis de F06 se aplique de forma superficial: el patrón comprueba que exista un método y que cada amenaza tenga control y prueba, no la calidad de las amenazas que se identificaron.

La fila de F03 («la respuesta revela por qué falló la validación») es el texto de la plantilla común que comparten 79 patrones de la biblioteca; no se modificó y su relación con un modelo de amenazas es débil.

**Criterio de ADR-003 de las filas nuevas.**

| Flujo | Criterio | Razón |
|---|---|---|
| F01 · modelo de flujos | Cruza un límite de confianza | Va de la zona del equipo de diseño (no confiable para el modelo) a la de revisión. La fila nueva trata el DFD que llega a la revisión. |
| F07 · crear tareas de mitigación | Administrativo (lectura del patrón) | Ambos extremos están en la zona del registro de mitigaciones, así que el diagrama no muestra un límite. Asignar dueño y plazo a cada mitigación es una acción administrativa del modelo y define si una amenaza se cierra. |

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Equipo de diseño → DFD con límites de confianza | Entrega de diseño | procesos, almacenes, flujos | 🔒 interno | Todo flujo que cruza un límite se identifica |
| F01 | DFD con límites de confianza → Revisión de amenazas | Modelo versionado de activos y flujos | flow_id, source, target, data, boundary | 🔒 interno | El revisor comprueba emisor, datos, protocolo, destino y abuso, y registra supuestos. |
| F06 | Revisión de amenazas → Análisis STRIDE por flujo | Análisis | flujo, categoría STRIDE | 🔒 interno | Cada flujo cruzando un límite se analiza |
| F02 | Revisión de amenazas → Registro de mitigaciones | Registro de amenaza y prueba | threat_id, flow_ref, control, test_ref | 🔒 interno | El dueño vincula el control con una prueba y el riesgo residual. |
| F07 | Registro de mitigaciones → Backlog de controles | Alta de tarea | amenaza, dueño, plazo | 🔒 interno | Cada mitigación tiene dueño |
| F03 | Revisión de amenazas → Equipo de diseño | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Revisión de amenazas → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"flow_id": "F-01", "source": "cliente", "target": "api", "boundary": "internet", "threat_id": "T-01", "control": "C-01", "test_ref": "V-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Método de análisis | `STRIDE o razonado` | Revisión de amenazas | [OWASP Cheat Sheet Series, Threat Modeling](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html) · «Start with STRIDE for a technical design, and select another technique when the scope requires a different view.» y «State why each technique fits the scope and record any concerns it does not address.»; contrastada con el texto fuente de OWASP; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-8 Security and Privacy Engineering Principles, guía: entre los principios menciona «performing threat modeling to identify use cases, threat agents, attack vectors and patterns, design patterns, and compensating controls needed to mitigate risk»; el control no pide un método concreto (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-11(2) Threat Modeling and Vulnerability Analyses: pide que el desarrollador realice el modelado de amenazas durante el desarrollo con las herramientas y métodos que se definan; no nombra STRIDE (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Revisión ante cambios | `al cambiar un límite o un control` | Revisión de amenazas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-4 Impact Analyses: «Analyze changes to the system to determine potential security and privacy impacts prior to change implementation.» (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-3 Risk Assessment: la evaluación de riesgos se actualiza «or when there are significant changes to the system, its environment of operation, or other conditions that may impact the security or privacy state of the system» (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Cheat Sheet Series, Threat Modeling](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html) · «A threat model is something that should be maintained, updated and refined alongside the system.»; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Cobertura de flujos relevantes | `todos los materiales` | Registro de mitigaciones | [OWASP Cheat Sheet Series, Threat Modeling](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html) · «Each threat identified earlier must have a response.» y, en la revisión, «Can the agreed upon mitigations be tested?»; el criterio de qué flujos son relevantes (los que cruzan un límite o mueven datos sensibles) es del patrón; contrastada con el texto fuente de OWASP; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-3 Risk Assessment: la evaluación incluye «Identifying threats to and vulnerabilities in the system»; el control no trata flujos ni límites de confianza, de modo que la cobertura es parcial (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [OWASP Cheat Sheet Series, Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · «Data to exclude»: «The following should usually not be recorded directly in the logs, but instead should be removed, masked, sanitized, hashed, or encrypted», con access tokens, authentication passwords y encryption keys and other primary secrets entre los datos listados; la hoja dice «usually» y el patrón lo exige siempre; contrastada con el texto fuente de OWASP; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3 Content of Audit Records: define qué debe contener un registro de auditoría; no trata la exclusión de credenciales (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| DFD con límites de confianza | `versionado, con flujos y límites` | Revisión de amenazas | [OWASP Cheat Sheet Series, Threat Modeling](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html) · «it is important that the solution provides a clear view of trust boundaries, data flows, data stores, processes, and the external entities which may interact with the system» y «save them in a form the team can update»; en la revisión, «Does the DFD (or comparable) accurately reflect the system?»; contrastada con el texto fuente de OWASP; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-8, guía: entre los principios, «delineating physical and logical security boundaries» (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PL-8 Security and Privacy Architectures, guía: las arquitecturas incluyen «information being exchanged across the interfaces, and the protection mechanisms associated with each interface» (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Dueño y plazo de cada mitigación | `dueño y plazo` | Registro de mitigaciones | [OWASP Cheat Sheet Series, Threat Modeling](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html) · «Document each threat's response and turn agreed mitigations into actionable security requirements. Record how the team will implement each mitigation and why it accepts any remaining risk.» y, al transferir un riesgo, «document who owns the remaining controls and residual risk»; contrastada con el texto fuente de OWASP. La hoja no pide un plazo: ese es criterio del patrón; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-5 Plan of Action and Milestones: pide documentar las acciones de remediación planificadas y sus hitos; no menciona dueños (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
<!-- /atlas:parametros -->

### Parámetros sin fundamento normativo

Ninguna fuente leída respalda por completo estos valores; los fija el dueño del patrón. Las citas respaldan el objetivo, no la forma exacta.

| Parámetro | Valor | Qué se buscó y qué falta |
|---|---|---|
| Método de análisis | `STRIDE o razonado` | La hoja de Threat Modeling recomienda empezar por STRIDE para un diseño técnico y justificar cualquier otra técnica; SA-8 y SA-11(2) piden modelar amenazas sin fijar método. La regla «STRIDE o uno razonado y justificado» es criterio del patrón |
| Revisión ante cambios | `al cambiar un límite o un control` | CM-4 y RA-3 piden analizar cambios y actualizar la evaluación ante cambios significativos; ninguna nombra los límites de confianza ni retirar un control como disparador |
| Cobertura de flujos relevantes | `todos los materiales` | La hoja pide una respuesta para cada amenaza identificada. El criterio de «materiales» (cruzan un límite o mueven datos sensibles) es del patrón y coincide con el de ADR-003 |
| Dueño y plazo de cada mitigación | `dueño y plazo` | La hoja pide documentar quién es dueño de los controles y del riesgo residual al transferir un riesgo; CA-5 pide hitos. Ninguna fija un plazo por mitigación |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Método de análisis | `STRIDE o razonado` | usar un método declarado (por ejemplo STRIDE) o uno razonado y justificado para el contexto | Análisis arbitrario que deja huecos. | Un método rígido produce listas largas sin priorizar. | V01 |
| Revisión ante cambios | `al cambiar un límite o un control` | el modelo se revisa cuando cambia un límite de confianza o se retira un control | El modelo dice una cosa y el sistema otra. | Revisar cada cambio satura; se limita a lo que altera límites o controles. | V02 |
| Cobertura de flujos relevantes | `todos los materiales` | todo flujo que cruza un límite de confianza o mueve datos sensibles tiene análisis, control y prueba | Flujos importantes sin ninguna mitigación. | Exigir cobertura total a flujos menores crea ruido. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| DFD con límites de confianza | `versionado, con flujos y límites` | el DFD está versionado junto al sistema, muestra procesos, almacenes, actores externos, flujos y límites de confianza, y la revisión lo compara con el sistema real | Un flujo que cruza un límite falta en el DFD o un límite está mal dibujado, y el análisis parte de un modelo incorrecto. | Mantener el DFD al día con cada cambio cuesta tiempo; se acota a los cambios de límites y de flujos. | V05 |
| Dueño y plazo de cada mitigación | `dueño y plazo` | toda mitigación aprobada se registra en el backlog con un dueño y un plazo; una mitigación sin ellos no se cuenta como vigente | Una mitigación aprobada nadie la implementa, y el modelo la muestra como cubierta. | Exigir dueño y plazo a todo hallazgo menor frena el registro; se resuelve con una regla de severidad que fija el dueño del modelo. | V06 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Revisión de amenazas | [Parámetros del componente](config.yaml) | [Método de análisis](Validacion.md#v01)<br>[Revisión ante cambios](Validacion.md#v02)<br>[DFD con límites de confianza](Validacion.md#v05) |
| Registro de mitigaciones | [Parámetros del componente](config.yaml) | [Cobertura de flujos relevantes](Validacion.md#v03)<br>[Dueño y plazo de cada mitigación](Validacion.md#v06) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado sin conexión el 2026-12-22: 18 verificaciones pasan. En una copia con siete valores relajados (`method`, `review_on`, `coverage`, `dfd`, `mitigation_owner_required`, `mitigation_due_required` y `audit.exclude`), siete fallan. |


Los seis casos de [Validacion.md](Validacion.md) son guías manuales con un sistema sintético de laboratorio. Ninguno se escribió como prueba automática: comparar un DFD con un sistema real, o ver si una revisión detecta un flujo, depende del formato del DFD y del proceso de revisión del equipo, que el patrón no define. No se ejecutó nada contra un entorno real.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Cambio urgente sin tiempo de análisis: se revisa después con fecha comprometida.
- Supuesto que deja de cumplirse: reabrir el análisis.
- Amenaza aceptada: la acepta quien asume el riesgo, con fecha de revisión.

## Riesgo residual y límites

- **Calidad del análisis:** el patrón verifica que cada flujo relevante tenga método, amenaza, control y prueba; no mide si las amenazas identificadas son las correctas. Eso depende de quienes participan; la hoja de Threat Modeling pide que la revisión incluya a todas las partes interesadas.
- **Flujos F05 y F06 sin STRIDE:** declarados arriba con su razón; no se analizan amenazas sobre el propio proceso de modelado más allá de F01, F02 y F07.
- **Otras técnicas:** el patrón admite STRIDE o un método razonado; no desarrolla árboles de ataque, casos de abuso, LINDDUN ni PASTA, que la hoja menciona para otros alcances.
- **Aceptación de riesgo:** «Operación» dice que la acepta quien asume el riesgo, con fecha de revisión. El patrón no tiene un parámetro propio para eso; la hoja pide registrar por qué se acepta el riesgo restante.
- **Uso del OWASP Cheat Sheet Series como fuente:** decisión abierta del programa ([ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md)). Lo usan los seis parámetros. Sin su aprobación, «Método de análisis», «Revisión ante cambios», «Cobertura de flujos relevantes», «DFD con límites de confianza» y «Dueño y plazo de cada mitigación» quedan apoyados solo en SA-8, SA-11(2), CM-4, RA-3, PL-8 y CA-5, que cubren el objetivo de forma parcial; «Datos excluidos del registro» queda apoyado solo en AU-3, que no cubre la exclusión.
- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y las hojas de OWASP con su texto el 2026-12-22. OWASP API Security no aplica a este patrón, que no es una API. Una revisión independiente de las citas fue aprobada el 2026-12-22 ([informe](../../../../.atlas/decisiones/evidencia/ola-07/revisiones/2026-12-22-015935-review.md)); la revisión humana sigue pendiente.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real.

## Adopción

1. Dibujar los flujos y límites.
2. Elegir el método.
3. Ligar amenazas a controles y pruebas.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SA-8, SA-11(2), CM-4, RA-3, PL-8, CA-5 y AU-3. Texto y guía contrastados con el catálogo OSCAL 5.2.0. Ningún control nombra STRIDE ni los límites de confianza como disparador; la cobertura es parcial y está dicha en cada cita.
- [OWASP Cheat Sheet Series, Threat Modeling](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html): modelado del sistema con DFD, elección de técnica, respuesta a cada amenaza y revisión. Leída el 2026-12-22.
- [OWASP Cheat Sheet Series, Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): datos que no deben registrarse.
- [OSA SP-012 Secure Software Development Lifecycle](../../../../osa/patterns/sp-012.md): incluye el modelado de amenazas en el diseño; controles críticos SA-08 y SA-11 y controles importantes CM-04, PL-08 y RA-03. Correspondencia: SA-08 con «Método de análisis» (V01), CM-04 y RA-03 con «Revisión ante cambios» (V02) y «Cobertura de flujos relevantes» (V03), PL-08 con «DFD con límites de confianza» (V05). OSA no trata el DFD con límites de confianza ni el dueño y plazo de cada mitigación como parámetros; esos dos no tienen respaldo en OSA. Los controles SA-11 y SA-15 de OSA no se usan como parámetros. SP-028 (pipelines) no aplica a este patrón.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
