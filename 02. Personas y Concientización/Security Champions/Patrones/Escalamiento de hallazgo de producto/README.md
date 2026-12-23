# Escalamiento de hallazgo de producto

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Un champion escala un hallazgo a la arquitectura de seguridad y al dueño del riesgo; no puede cerrar ni aceptar riesgos, la aceptación la concede una autoridad delegada con motivo y vencimiento, y el cierre exige una nueva prueba de otra persona.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-23, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Ruta de escalamiento, validación de evidencia, autoridad de aceptación, backlog con responsable y cierre con retest |
| Fuera de alcance | Gestión de riesgos corporativos, el programa de champions (selección, formación e incentivos) y las herramientas reales de tickets y de gestión de vulnerabilidades |

## Aplicabilidad

**Úsalo cuando:** los equipos de producto detectan problemas de seguridad, pero no tienen una ruta clara ni autoridad para tratarlos.

**No lo uses (o adáptalo) cuando:** no hay células de producto ni champions designados.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un champion detecta una falla en el flujo de pago y, por presión de la fecha de entrega, la marca como aceptada en el ticket. Nadie con autoridad lo vio. Tras el lanzamiento, la falla se explota.

**La idea.** El champion, autenticado, valida la evidencia y escala por un ticket con evidencia redactada a la arquitectura de seguridad y al dueño del riesgo. La arquitectura fija la severidad y responde dentro de un plazo; la aceptación recae en la autoridad delegada, con motivo y vencimiento. El backlog exige responsable, plazo y un criterio de cierre fijado antes de corregir, y se cierra solo con el resultado de un retest ejecutado por otra persona.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El champion valida y escala**

El champion, autenticado, valida la evidencia y abre un ticket con evidencia redactada; la arquitectura fija la severidad y responde dentro de un plazo. El champion no puede cerrar ni aceptar.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CEL["Célula de producto<br/>&nbsp;"]
  A["👤 Champion de célula<br/>detecta y valida"]
  TKT[/"🎫 Ticket autenticado<br/>hallazgo y evidencia redactada"/]
 end
 subgraph SAE["Arquitectura de seguridad<br/>&nbsp;"]
  B["🛡 Arquitectura de seguridad y dueño de riesgo<br/>tratamiento y severidad"]
 end
 A -.->|"F05 · abrir hallazgo con evidencia 🔒"| TKT
 TKT -->|"F01 · escalamiento"| B
 B -->|"F03 · resultado"| A
 style CEL fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style SAE fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#0891b2,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Champion de célula → Ticket autenticado | Alta de ticket | finding_id, evidencia_redactada, alcance, severidad_propuesta | 🔒 interno | El ticket exige la sesión del champion, evidencia sin secretos ni datos reales y producto. |
| F01 | Ticket autenticado → Arquitectura de seguridad y dueño de riesgo | Ticket autenticado | finding_id, product_id, change_ref, risk, severidad_propuesta | 🔒 interno | El champion valida evidencia y alcance; la arquitectura fija la severidad y define el tratamiento sin delegar la aceptación. |
| F03 | Arquitectura de seguridad y dueño de riesgo → Champion de célula | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se decide el tratamiento**

La arquitectura de seguridad define el tratamiento; la aceptación recae en la autoridad delegada, con motivo y vencimiento, y el backlog asigna responsable y plazo.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SAE["Arquitectura de seguridad<br/>&nbsp;"]
  B["🛡 Arquitectura de seguridad y dueño de riesgo<br/>tratamiento y severidad"]
 end
 subgraph AUTZ["Autoridad de aceptación<br/>&nbsp;"]
  AUT{{"✅ Autoridad de aceptación<br/>delegada"}}
  RIE[/"📋 Registro de riesgo aceptado<br/>motivo y vencimiento"/]
 end
 subgraph BAC["Backlog y verificación<br/>&nbsp;"]
  C[("⚙ Backlog de producto<br/>responsable, plazo y cierre")]
 end
 B -.->|"F06 · solicitar aceptación"| AUT
 AUT -->|"F09 · registrar la aceptación"| RIE
 B -->|"F02 · mitigación y decisión"| C
 style SAE fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style AUTZ fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style BAC fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#0891b2,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Arquitectura de seguridad y dueño de riesgo → Autoridad de aceptación | Solicitud de decisión | risk, tratamiento, solicitante_ref | 🔒 interno | Solo la autoridad delegada acepta; el champion y la célula no. |
| F09 | Autoridad de aceptación → Registro de riesgo aceptado | Alta en el registro de riesgo aceptado | finding_id, motivo, vence_dia, approver_ref | 🔒 interno | La aceptación exige motivo y vencimiento; vencida, el riesgo vuelve a estar abierto. |
| F02 | Arquitectura de seguridad y dueño de riesgo → Backlog de producto | Ticket de mitigación y decisión | finding_id, owner, action, vence_dia, decision_ref, criterio_cierre | 🔒 interno | El backlog exige responsable, plazo y criterio de cierre fijado antes de la corrección. |

**3. Se cierra solo con una nueva prueba**

El backlog fija el criterio de cierre antes de corregir y cierra solo con el resultado de un retest ejecutado por otra persona.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SAE["Arquitectura de seguridad<br/>&nbsp;"]
  B["🛡 Arquitectura de seguridad y dueño de riesgo<br/>tratamiento y severidad"]
 end
 subgraph BAC["Backlog y verificación<br/>&nbsp;"]
  C[("⚙ Backlog de producto<br/>responsable, plazo y cierre")]
  TST{{"🧪 Retest independiente"}}
  L[("🗄 Registro protegido")]
 end
 C -->|"F07 · solicitar retest"| TST
 TST -->|"F08 · resultado del retest"| C
 B -.->|"F04 · decisión y correlación"| L
 style SAE fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style BAC fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Backlog de producto → Retest independiente | Orden de prueba | finding_id, criterio de cierre | 🔒 interno | El retest lo ejecuta quien no corrigió. |
| F08 | Retest independiente → Backlog de producto | Resultado de prueba | finding_id, ejecutor_ref, criterio, resultado | 🔒 interno | El backlog solo cierra con un resultado del retest ejecutado por otra persona que la que corrigió. |
| F04 | Arquitectura de seguridad y dueño de riesgo → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, subject_ref, decisión, approver_ref, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟨 Gobierno y decisión · 🟦 Identidad · 🟪 Datos. Flechas: línea punteada azul = consulta de identidad · línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F09 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Champion de célula<br/>detecta y valida
 participant n_TKT as 🎫 Ticket autenticado<br/>hallazgo y evidencia redactada
 participant n_B as 🛡 Arquitectura de seguridad y dueño de riesgo<br/>tratamiento y severidad
 participant n_AUT as ✅ Autoridad de aceptación<br/>delegada
 participant n_RIE as 📋 Registro de riesgo aceptado<br/>motivo y vencimiento
 participant n_C as ⚙ Backlog de producto<br/>responsable, plazo y cierre
 participant n_TST as 🧪 Retest independiente
 participant n_L as 🗄 Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. El champion valida y escala
 n_A-->>n_TKT: F05 · abrir hallazgo con evidencia 🔒
 n_TKT->>n_B: F01 · escalamiento
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_C: 2. Se decide el tratamiento
 n_B-->>n_AUT: F06 · solicitar aceptación
 n_AUT->>n_RIE: F09 · registrar la aceptación
 n_B->>n_C: F02 · mitigación y decisión
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se cierra solo con una nueva prueba
 n_C->>n_TST: F07 · solicitar retest
 n_TST->>n_C: F08 · resultado del retest
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de un hallazgo

El champion abre un ticket con su sesión y con la evidencia redactada, sin secretos ni datos reales (F05). El ticket llega a la arquitectura de seguridad y al dueño del riesgo; el champion propone una severidad, pero la fija la arquitectura, que responde dentro de un plazo y, si no lo hace, se genera una alerta (F01). Si el riesgo no se corrige, la arquitectura pide la aceptación a la autoridad delegada (F06); el champion y la célula no la conceden. La autoridad acepta con motivo y con un vencimiento; vencida la aceptación, el riesgo vuelve a estar abierto (F09).

Si se corrige, el backlog asigna un responsable y un plazo y fija el criterio de cierre antes de la corrección (F02). El backlog pide el retest (F07) y una persona distinta de quien corrigió lo ejecuta (F08); sin un retest aprobado no se cierra. El champion recibe una respuesta mínima (F03) y el detalle de cada decisión queda en el registro, sin credenciales ni tokens (F04).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Validar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Ticket autenticado"]:::ctl
  c1_2["Evidencia sin secretos ni datos reales"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Escalar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Ruta de escalamiento"]:::ctl
  c2_2["Severidad fijada por la arquitectura de seguridad"]:::ctl
  c2_3["Plazo de respuesta a la escalación"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3
 end
 subgraph S3["3 · Decidir"]
  direction TB
  sp3[" "]:::sep
  c3_1["Aceptación por autoridad delegada"]:::ctl
  c3_2["Aceptación con motivo"]:::ctl
  c3_3["Vencimiento de la aceptación"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
 end
 subgraph S4["4 · Corregir"]
  direction TB
  sp4[" "]:::sep
  c4_1["Responsable y plazo del hallazgo"]:::ctl
  c4_2["Criterio de cierre fijado antes de corregir"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 subgraph S5["5 · Verificar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Retest independiente"]:::ctl
  c5_2["Cierre con nueva prueba"]:::ctl
  sp5 ~~~ c5_1 ~~~ c5_2
 end
 subgraph S6["6 · Registrar"]
  direction TB
  sp6[" "]:::sep
  c6_1["Datos excluidos del registro"]:::ctl
  c6_2["Campos del evento de decisión"]:::ctl
  c6_3["Respuesta mínima al origen"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c6_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c6_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c6_3 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/Validacion.md#v14" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["El champion intenta cerrar un riesgo sin autoridad"]:::amen
  g1_2["La aceptación la concede la célula de producto o el champion"]:::amen
  g1_3["Se cierra sin verificar"]:::amen
  g1_4["La evidencia del hallazgo lleva secretos o datos reales"]:::amen
  g1_5["La célula rebaja la severidad para llegar a la fecha"]:::amen
  g1_6["Una aceptación sin vencimiento concede un permiso permanente"]:::amen
  g1_7["El criterio de cierre se cambia después de corregir"]:::amen
  g1_8["Quien corrigió ejecuta el retest y lo da por bueno"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; OWASP Security Champions Guide con el texto de su repositorio)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · RA-7"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · PM-9"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SA-11"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CA-5"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · RA-3"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · RA-5"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · IA-2"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · CA-2(1)"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_12["OWASP Security Champions Guide · Trust your champions"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Validar** — _¿Quién abre el ticket y con qué evidencia?_<br>Si falla: ticket ajeno o con secretos.
- **2 · Escalar** — _¿Llega a quien decide y a tiempo?_<br>Si falla: hallazgo enterrado o rebajado.
- **3 · Decidir** — _¿Quién acepta, por qué y hasta cuándo?_<br>Si falla: riesgo aceptado sin autoridad ni fin.
- **4 · Corregir** — _¿Quién corrige y contra qué criterio?_<br>Si falla: hallazgo sin dueño o con criterio movible.
- **5 · Verificar** — _¿Quién prueba y qué demuestra?_<br>Si falla: cierre sin verificar.
- **6 · Registrar** — _¿Qué se decidió y qué se devuelve?_<br>Si falla: sin evidencia o con secretos.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Validar | Ticket autenticado | [Validacion.md#v06](Validacion.md#v06) |
|  | Evidencia sin secretos ni datos reales | [Validacion.md#v05](Validacion.md#v05) |
| 2 · Escalar | Ruta de escalamiento | [Validacion.md#v01](Validacion.md#v01) |
|  | Severidad fijada por la arquitectura de seguridad | [Validacion.md#v07](Validacion.md#v07) |
|  | Plazo de respuesta a la escalación | [Validacion.md#v08](Validacion.md#v08) |
| 3 · Decidir | Aceptación por autoridad delegada | [Validacion.md#v02](Validacion.md#v02) |
|  | Aceptación con motivo | [Validacion.md#v09](Validacion.md#v09) |
|  | Vencimiento de la aceptación | [Validacion.md#v10](Validacion.md#v10) |
| 4 · Corregir | Responsable y plazo del hallazgo | [Validacion.md#v11](Validacion.md#v11) |
|  | Criterio de cierre fijado antes de corregir | [Validacion.md#v12](Validacion.md#v12) |
| 5 · Verificar | Retest independiente | [Validacion.md#v13](Validacion.md#v13) |
|  | Cierre con nueva prueba | [Validacion.md#v03](Validacion.md#v03) |
| 6 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
|  | Campos del evento de decisión | [Validacion.md#v15](Validacion.md#v15) |
|  | Respuesta mínima al origen | [Validacion.md#v14](Validacion.md#v14) |

**Riesgos cubiertos:** [El champion intenta cerrar un riesgo sin autoridad](Validacion.md#v01) · [La aceptación la concede la célula de producto o el champion](Validacion.md#v02) · [Se cierra sin verificar](Validacion.md#v03) · [La evidencia del hallazgo lleva secretos o datos reales](Validacion.md#v05) · [La célula rebaja la severidad para llegar a la fecha](Validacion.md#v07) · [Una aceptación sin vencimiento concede un permiso permanente](Validacion.md#v10) · [El criterio de cierre se cambia después de corregir](Validacion.md#v12) · [Quien corrigió ejecuta el retest y lo da por bueno](Validacion.md#v13)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; OWASP Security Champions Guide con el texto de su repositorio):** [NIST SP 800-53 Rev.5 · RA-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PM-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · RA-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · RA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-2(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [OWASP Security Champions Guide · Trust your champions](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | S · Suplantación | Alguien abre un ticket haciéndose pasar por el champion | Exigir la sesión autenticada del champion | Ticket autenticado | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F05 | I · Divulgación de información | La evidencia del hallazgo lleva secretos o datos reales de clientes | Rechazar la evidencia sin redactar | Evidencia sin secretos ni datos reales | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | El champion intenta cerrar un riesgo sin autoridad | Ruta de escalamiento obligatoria | Ruta de escalamiento | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | R · Repudio | Un hallazgo queda sin registro | Ticket obligatorio | Ruta de escalamiento | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | El champion o la célula rebajan la severidad para llegar a la fecha | La severidad la fija la arquitectura de seguridad | Severidad fijada por la arquitectura de seguridad | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F01 | D · Denegación de servicio | El hallazgo escalado queda sin respuesta y se vence el plazo sin que nadie lo vea | Plazo de respuesta con alerta al vencer | Plazo de respuesta a la escalación | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F06 | E · Elevación de privilegios | La aceptación la concede la célula de producto o el champion | Aceptación por autoridad delegada | Aceptación por autoridad delegada | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F09 | R · Repudio | Se acepta un riesgo sin motivo y después no se sabe por qué ni quién | Exigir motivo y registrar al aprobador | Aceptación con motivo | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F09 | E · Elevación de privilegios | Una aceptación sin vencimiento concede un permiso permanente | Vencimiento máximo; vencida, el riesgo vuelve a abrirse | Vencimiento de la aceptación | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F02 | R · Repudio | Un hallazgo queda sin responsable ni fecha y nadie responde por él | Exigir responsable y plazo | Responsable y plazo del hallazgo | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | El criterio de cierre se cambia después de corregir para que pase | Fijar el criterio antes de corregir | Criterio de cierre fijado antes de corregir | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F08 | R · Repudio | Se cierra sin verificar | Cierre con retest | Cierre con nueva prueba | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | Quien corrigió ejecuta el retest y lo da por bueno | El retest lo ejecuta una persona distinta | Retest independiente | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al origen | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Campos del evento de decisión | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio.** Se analizan los flujos que cruzan un límite de confianza (de la célula de producto a la arquitectura de seguridad y a la autoridad), los que tocan la identidad del champion o de la autoridad (F05, F06), los que llevan evidencia sensible de una falla (F05) los que son decisiones administrativas sobre el riesgo (F09, F02) y el resultado del retest (F08), porque ese resultado decide el cierre del hallazgo y es donde se verifica que no lo ejecutó quien corrigió.

**Etiquetas STRIDE.** La fila de F01 «El hallazgo escalado queda sin respuesta» se etiqueta como denegación de servicio por el efecto sobre el proceso (el hallazgo no se atiende), no sobre un servicio técnico. La de F09 «Una aceptación sin vencimiento concede un permiso permanente» sigue el criterio de otros patrones de ATLAS para las excepciones sin vencimiento y se etiqueta como elevación.

**Filas reasignadas y nuevas.** La fila de F02 «La aceptación se hace en el equipo de producto» (V02) se movió a F06, que es el flujo donde se pide la aceptación y se decide quién puede darla. La fila de F02 «Se cierra sin verificar» (V03) se movió a F08, que es donde llega el resultado del retest. Las filas de F03 y F04 citaban «Datos excluidos del registro» (V04) para tres amenazas distintas: la respuesta con detalle pasó a «Respuesta mínima al origen» (V14) y la falta de rastro de la decisión a «Campos del evento de decisión» (V15); V04 queda con las credenciales y los tokens. Las filas de F01 (E y R) conservan «Ruta de escalamiento» (V01), cuya cita anterior (PM-15) no sostenía el valor: ver «Qué respalda cada cita y qué falta». Son nuevas las filas de F05 (suplantación y evidencia sensible), F01 (severidad y plazo), F09 (motivo y vencimiento), F02 (responsable y criterio de cierre) y F08 (retest independiente).

### Flujos sin análisis STRIDE

**F07 (Backlog de producto → Retest independiente, «solicitar retest»).** La orden viaja entre dos componentes de la misma zona («Backlog y verificación»): no cruza un límite de confianza, no lleva secretos ni datos sensibles y no es una operación administrativa. Lo que importa de la orden, que el retest repita el criterio de cierre y lo ejecute una persona distinta de quien corrigió, se analiza en F08, que sí lleva STRIDE aunque también sea un flujo dentro de la misma zona: su resultado decide el cierre y trae el ejecutor (V03 y V13). La diferencia es que F08 es la evidencia que autoriza el cierre y F07 solo la pide. **Riesgo residual:** una orden alterada hace probar otra cosa; F08 compara el criterio del resultado con el del ticket, pero no hay un caso sobre la orden misma.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Champion de célula → Ticket autenticado | Alta de ticket | finding_id, evidencia_redactada, alcance, severidad_propuesta | 🔒 interno | El ticket exige la sesión del champion, evidencia sin secretos ni datos reales y producto. |
| F01 | Ticket autenticado → Arquitectura de seguridad y dueño de riesgo | Ticket autenticado | finding_id, product_id, change_ref, risk, severidad_propuesta | 🔒 interno | El champion valida evidencia y alcance; la arquitectura fija la severidad y define el tratamiento sin delegar la aceptación. |
| F06 | Arquitectura de seguridad y dueño de riesgo → Autoridad de aceptación | Solicitud de decisión | risk, tratamiento, solicitante_ref | 🔒 interno | Solo la autoridad delegada acepta; el champion y la célula no. |
| F09 | Autoridad de aceptación → Registro de riesgo aceptado | Alta en el registro de riesgo aceptado | finding_id, motivo, vence_dia, approver_ref | 🔒 interno | La aceptación exige motivo y vencimiento; vencida, el riesgo vuelve a estar abierto. |
| F02 | Arquitectura de seguridad y dueño de riesgo → Backlog de producto | Ticket de mitigación y decisión | finding_id, owner, action, vence_dia, decision_ref, criterio_cierre | 🔒 interno | El backlog exige responsable, plazo y criterio de cierre fijado antes de la corrección. |
| F07 | Backlog de producto → Retest independiente | Orden de prueba | finding_id, criterio de cierre | 🔒 interno | El retest lo ejecuta quien no corrigió. |
| F08 | Retest independiente → Backlog de producto | Resultado de prueba | finding_id, ejecutor_ref, criterio, resultado | 🔒 interno | El backlog solo cierra con un resultado del retest ejecutado por otra persona que la que corrigió. |
| F03 | Arquitectura de seguridad y dueño de riesgo → Champion de célula | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Arquitectura de seguridad y dueño de riesgo → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, subject_ref, decisión, approver_ref, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"finding_id": "H-01", "product_id": "P-01", "change_ref": "C-01", "risk": "media", "severidad_propuesta": "alta", "evidencia_redactada": "EV-01", "owner": "equipo-sintetico", "vence_dia": 30}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos (5 días de respuesta, 90 días de aceptación, 30 días de remediación y sus topes) son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Ruta de escalamiento | `arquitectura de seguridad` | Arquitectura de seguridad | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-7: responder a los hallazgos de evaluaciones, monitoreo y auditorías según la tolerancia al riesgo de la organización. Cobertura parcial: pide que haya respuesta, no que el hallazgo recorra una ruta definida desde la célula de producto (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V01 |
| Aceptación por autoridad delegada | `delegada` | Autoridad de aceptación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-7: las opciones de respuesta al riesgo incluyen mitigar, aceptar con la justificación adecuada, compartir o transferir y evitar, según la tolerancia al riesgo de la organización. Cobertura parcial: no dice quién acepta (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-9: desarrollar una estrategia de gestión de riesgos que incluya la tolerancia al riesgo de la organización; la guía menciona a la persona responsable de la gestión de riesgos de la organización. Cobertura parcial: no habla de delegar la aceptación (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Security Champions Guide](https://owasp.org/www-project-security-champions-guidebook/) · La guía recomienda dar a los champions el mandato de tomar decisiones de seguridad dentro del apetito de riesgo de la organización (principio «Trust your champions») y dejar claro cuál es su rol y su mandato. Discrepancia: el patrón no delega la aceptación en el champion; una organización puede decidir lo contrario para riesgos menores dentro de su apetito, y entonces la autoridad delegada incluiría a ese rol (contrastada con el texto de la página de la guía, leído el 2026-12-23 en el repositorio de OWASP en GitHub; fuente no registrada: owasp.org y github.com no figuran en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Cierre con nueva prueba | `retest obligatorio` | Backlog de producto | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-11: exigir al desarrollador un proceso verificable de remediación de fallas, corregir las fallas identificadas en las pruebas y producir evidencia de la ejecución del plan de evaluación y de sus resultados. Cobertura parcial: habla del desarrollador del sistema, no de un ticket de producto; repetir la misma prueba antes de cerrar es la lectura del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-5: elaborar un plan de acciones e hitos para documentar las acciones de remediación y actualizarlo con los resultados de evaluaciones, auditorías y monitoreo continuo. Cobertura parcial: no exige repetir la prueba para cerrar (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros de auditoría establecen qué evento ocurrió, cuándo, dónde, su origen, su resultado y la identidad de los sujetos u objetos asociados. Cobertura parcial: dice qué debe contener un registro, no qué excluir (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Evidencia sin secretos ni datos reales | `redactada` | Ticket autenticado | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Ticket autenticado | `obligatorio` | Ticket autenticado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-2: identificar y autenticar de forma única a los usuarios de la organización y asociar esa identificación con los procesos que actúan en su nombre. Cobertura parcial: el control es sobre los sistemas de la organización; exigir sesión para abrir un ticket de hallazgo es la aplicación del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Severidad fijada por la arquitectura de seguridad | `arquitectura de seguridad` | Arquitectura de seguridad | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-3: determinar la probabilidad y la magnitud del daño por acceso, uso, divulgación, interrupción, modificación o destrucción no autorizados, y documentar y revisar los resultados. Cobertura parcial: no dice quién fija la severidad de un hallazgo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Plazo de respuesta a la escalación | `5 días` | Arquitectura de seguridad | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-5: remediar las vulnerabilidades legítimas en los plazos que defina la organización, de acuerdo con su evaluación del riesgo. Cobertura parcial: el plazo es de remediación, no de respuesta a una escalación; los 5 días son del laboratorio (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Aceptación con motivo | `obligatoria` | Autoridad de aceptación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-7: aceptar el riesgo con la justificación o el fundamento adecuados. Respalda que la aceptación lleve un motivo; el control no fija el contenido del motivo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Vencimiento de la aceptación | `90 días` | Autoridad de aceptación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-3: revisar los resultados de la evaluación de riesgos con la frecuencia que defina la organización y actualizarla cuando cambie el sistema o su entorno. Cobertura parcial: pide revisar, no que la aceptación venza; los 90 días son del laboratorio (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Responsable y plazo del hallazgo | `obligatorios` | Backlog de producto | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-5: documentar las acciones de remediación planeadas y actualizar el plan con los resultados. Cobertura parcial: habla de acciones e hitos del plan, no de un responsable por hallazgo; los 30 días son del laboratorio (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-5: remediar las vulnerabilidades legítimas en los plazos que defina la organización. Cobertura parcial: el plazo lo define la organización (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Criterio de cierre fijado antes de corregir | `antes de la corrección` | Backlog de producto | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-11: desarrollar y aplicar un plan de evaluación de controles y producir evidencia de su ejecución y de los resultados. Cobertura parcial: no dice cuándo se fija el criterio de cierre (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Retest independiente | `persona distinta de quien corrigió` | Retest independiente | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-2(1): emplear evaluadores independientes para realizar las evaluaciones de controles; la guía define la independencia como la ausencia de conflictos de interés reales o percibidos en el desarrollo, la operación o la gestión del sistema evaluado. Cobertura parcial: trata de evaluaciones de controles de un sistema, no del retest de un hallazgo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
| Respuesta mínima al origen | `correlation_id, decisión y reason_code` | Arquitectura de seguridad | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para corregir sin revelar información que se pueda explotar, y revelarlos solo a quien se defina. Cobertura parcial: no habla de tickets de hallazgos; el canal de respuesta mínimo es decisión de diseño (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V14 |
| Campos del evento de decisión | `nueve campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué evento ocurrió, cuándo, dónde, su origen, su resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría para los tipos de evento definidos, con el contenido que fija AU-3. Cobertura parcial: qué decisiones se auditan y los nueve campos son criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V15 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; no se leyó la página de csrc.nist.gov de SP 800-53. La OWASP Security Champions Guide se leyó en las páginas de sus principios (Manifesto, «Secure management support» y «Trust your champions»), publicadas en el repositorio de OWASP en GitHub; la página principal de owasp.org solo trae una descripción general. Ni `owasp.org` ni `github.com` figuran en `sources.json`, así que la cláusula de la guía lo dice. Las citas anteriores del patrón para «Ruta de escalamiento» (PM-15 y SA-11) no sostenían el valor: PM-15 trata de mantener contacto con grupos y asociaciones de seguridad y SA-11 de las pruebas del desarrollador, ninguna de escalar hallazgos; se retiraron y el parámetro queda como hipótesis con RA-7 como cobertura parcial. SP 800-50 Rev. 1 se revisó por si mencionaba a los champions como figura de un programa y no los trata por ese nombre; no se cita.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Ruta de escalamiento | **Hipótesis.** RA-7 pide responder a los hallazgos según la tolerancia al riesgo, pero no que recorran una ruta definida desde la célula. La guía de OWASP (principio «Secure management support») señala que cuando chocan las prioridades ganan las formalizadas; es contexto, no respalda el valor |
| Aceptación por autoridad delegada | **Parcial.** RA-7 admite aceptar el riesgo con la justificación adecuada y PM-9 pone la tolerancia al riesgo en la estrategia de la organización; ninguno dice quién acepta. La guía de OWASP («Trust your champions») recomienda dar a los champions un mandato claro y la decisión sobre seguridad dentro del apetito de riesgo; el patrón no se lo da para aceptar riesgos, y esa diferencia es una decisión de la organización |
| Cierre con nueva prueba | **Parcial.** SA-11 pide un proceso verificable de remediación y evidencia de los resultados, y CA-5 un plan de acciones e hitos; ninguno exige repetir la prueba que detectó el hallazgo. Es la lectura del patrón |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe contener un registro, no qué excluir |
| Evidencia sin secretos ni datos reales | **Hipótesis.** Ninguna fuente leída trata la evidencia de un ticket de hallazgo; se declara hipótesis sin cláusula |
| Ticket autenticado | **Parcial.** IA-2 pide identificar y autenticar de forma única a los usuarios de la organización; el control es sobre los sistemas, no sobre un ticket de hallazgos |
| Severidad fijada por la arquitectura de seguridad | **Hipótesis.** RA-3 trata de determinar la probabilidad y la magnitud del daño; no dice quién fija la severidad de un hallazgo |
| Plazo de respuesta a la escalación | **Hipótesis (valor).** RA-5 deja los plazos de remediación a la organización según su riesgo; no trata del plazo de respuesta a una escalación. Los 5 días y el tope de 10 son del laboratorio |
| Aceptación con motivo | RA-7 incluye aceptar el riesgo con la justificación o el fundamento adecuados. Respalda que la aceptación lleve motivo; el contenido del motivo es de la organización |
| Vencimiento de la aceptación | **Hipótesis (valor).** RA-3 pide revisar los resultados con la frecuencia que defina la organización; ninguna fuente leída pide que una aceptación venza. Los 90 días y el tope de 180 son del laboratorio |
| Responsable y plazo del hallazgo | **Hipótesis (valor).** CA-5 documenta acciones e hitos y RA-5 deja los plazos a la organización; ninguno habla de un responsable por hallazgo. Los 30 días y el tope de 90 son del laboratorio |
| Criterio de cierre fijado antes de corregir | **Hipótesis.** SA-11 pide un plan de evaluación y evidencia de sus resultados; no dice cuándo se fija el criterio de cierre |
| Retest independiente | **Hipótesis.** CA-2(1) pide evaluadores independientes, sin conflictos de interés en el desarrollo, la operación o la gestión del sistema evaluado; el control trata de evaluaciones de controles de un sistema, no del retest de un hallazgo |
| Respuesta mínima al origen | **Hipótesis.** SI-11 pide mensajes de error sin información explotable, pero no habla de tickets de hallazgos; el canal de respuesta es decisión de diseño |
| Campos del evento de decisión | **Hipótesis (valor).** AU-3 y AU-12 dicen qué debe contener un registro y que se genere; los nueve campos y qué decisiones auditar son criterio del patrón |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Ruta de escalamiento | `arquitectura de seguridad` | los hallazgos se escalan por una ruta definida y registrada; nada se cierra sin haber pasado por ella | El champion cierra o entierra el hallazgo en su célula y nadie con autoridad lo ve. | Una ruta rígida frena los hallazgos menores; se compensa con severidades que no requieren la reunión completa. | V01 |
| Aceptación por autoridad delegada | `delegada` | solo la autoridad delegada acepta riesgos; el champion nunca | El champion o la célula aceptan riesgos por presión de la fecha y nadie con autoridad se entera. | Una autoridad única se vuelve cuello de botella y empuja a la célula a esquivar el proceso. | V02 |
| Cierre con nueva prueba | `retest obligatorio` | un hallazgo se cierra solo tras repetir la prueba que lo detectó, con un resultado que lo confirma | Se cierra un hallazgo que sigue explotable. | Cada cierre exige tiempo del equipo que prueba; se compensa con pruebas automatizadas donde se pueda. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Evidencia sin secretos ni datos reales | `redactada` | la evidencia del ticket se redacta: sin secretos, credenciales ni datos reales de clientes o empleados | El ticket, que lo lee mucha gente, se convierte en una fuga de secretos o de datos personales y expone el detalle de la falla. | Redactar quita contexto y puede dificultar reproducir el hallazgo; se compensa con una referencia a la evidencia completa en un almacén restringido. | V05 |
| Ticket autenticado | `obligatorio` | solo una sesión autenticada del champion abre un ticket de hallazgo | Cualquiera abre o altera un hallazgo y no se sabe quién lo reportó. | Exigir sesión impide reportar de forma anónima un problema delicado; se compensa con un canal aparte para denuncias. | V06 |
| Severidad fijada por la arquitectura de seguridad | `arquitectura de seguridad` | el champion propone la severidad; la fija la arquitectura de seguridad | La célula rebaja la severidad para llegar a la fecha y el hallazgo no recibe la atención que merece. | La arquitectura se satura con severidades que podría fijar la célula; se compensa con una guía de severidad por defecto. | V07 |
| Plazo de respuesta a la escalación | `5 días` | una escalación sin respuesta de la arquitectura a los 5 días genera una alerta; el máximo del laboratorio es de 10 días | Un hallazgo escalado queda sin atender y la célula lo da por perdido. | Un plazo muy corto genera alertas sin sentido en períodos de poca capacidad. | V08 |
| Aceptación con motivo | `obligatoria` | toda aceptación lleva motivo, aprobador y fecha en el registro de riesgo aceptado | Se acepta un riesgo sin que después se sepa por qué ni quién lo aceptó. | Exigir motivo agrega una tarea; se compensa con una plantilla breve. | V09 |
| Vencimiento de la aceptación | `90 días` | toda aceptación vence, como máximo a los 90 días (tope del laboratorio de 1 a 180); vencida, el riesgo vuelve a estar abierto | Una aceptación temporal se vuelve permanente y el riesgo se olvida. | Renovar cada pocos meses carga a la autoridad con revisiones repetidas. | V10 |
| Responsable y plazo del hallazgo | `obligatorios` | cada hallazgo tiene un responsable y un plazo de remediación de hasta 30 días (tope del laboratorio de 1 a 90) | Un hallazgo sin dueño ni fecha queda abierto y nadie responde por él. | Un plazo corto se vence en hallazgos que necesitan un cambio de arquitectura; se compensa con un plazo propio aprobado por la autoridad. | V11 |
| Criterio de cierre fijado antes de corregir | `antes de la corrección` | el criterio de cierre se define antes de corregir y no se cambia después de la corrección | El criterio se ajusta para que la corrección pase y el cierre pierde valor. | Un criterio mal definido al principio obliga a reabrir el ticket; se compensa con una revisión antes de corregir. | V12 |
| Retest independiente | `persona distinta de quien corrigió` | quien ejecuta el retest no es quien corrigió el hallazgo | Quien corrigió da por buena su propia corrección y el cierre no prueba nada. | En células chicas faltan personas; se compensa con retest cruzado entre células. | V13 |
| Respuesta mínima al origen | `correlation_id, decisión y reason_code` | la respuesta trae solo el identificador de correlación, la decisión y el código de motivo | La respuesta explica qué comprobación falló y enseña a esquivarla. | El champion recibe menos pistas; el detalle está en el registro. | V14 |
| Campos del evento de decisión | `nueve campos` | cada decisión deja sello de tiempo, correlación, sujeto, decisión, motivo, versión de política, operación y objeto; la aceptación, además, el aprobador | No se puede reconstruir quién decidió qué ni por qué. | Más campos aumentan el volumen y el riesgo de guardar datos de más. | V15 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Arquitectura de seguridad | [Parámetros del componente](config.yaml) | [Ruta de escalamiento](Validacion.md#v01)<br>[Severidad fijada por la arquitectura de seguridad](Validacion.md#v07)<br>[Plazo de respuesta a la escalación](Validacion.md#v08)<br>[Respuesta mínima al origen](Validacion.md#v14) |
| Autoridad de aceptación | [Parámetros del componente](config.yaml) | [Aceptación por autoridad delegada](Validacion.md#v02)<br>[Aceptación con motivo](Validacion.md#v09)<br>[Vencimiento de la aceptación](Validacion.md#v10) |
| Backlog de producto | [Parámetros del componente](config.yaml) | [Cierre con nueva prueba](Validacion.md#v03)<br>[Responsable y plazo del hallazgo](Validacion.md#v11)<br>[Criterio de cierre fijado antes de corregir](Validacion.md#v12) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del evento de decisión](Validacion.md#v15) |
| Ticket autenticado | [Parámetros del componente](config.yaml) | [Evidencia sin secretos ni datos reales](Validacion.md#v05)<br>[Ticket autenticado](Validacion.md#v06) |
| Retest independiente | [Parámetros del componente](config.yaml) | [Retest independiente](Validacion.md#v13) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_escalamiento_simulado.py`](pruebas/test_escalamiento_simulado.py) | Criterio de V01 a V15 contra un sistema de tickets y escalamiento simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), y contra variantes defectuosas de `config.yaml`. Los tickets, roles y días son diccionarios y números en memoria con nombres sintéticos; no hay sistema de tickets, correo, mensajería ni personas reales. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1
```

## Operación y escenarios de fallo

- Presión de plazo: se escala, no se acepta; si el riesgo se acepta, lo hace la autoridad delegada con motivo y vencimiento.
- Hallazgo sin dueño: la arquitectura lo asigna al responsable del producto con un plazo; sin responsable y plazo el backlog no lo acepta.
- Escalación sin respuesta: a los 5 días se genera una alerta; la persona que la recibe lo lleva a la autoridad.
- Champion rota: se transfiere el contexto y se retira su sesión; los tickets abiertos siguen con la arquitectura.
- Aceptación vencida: el riesgo vuelve a estar abierto y se vuelve a decidir.
- Retest que falla: el hallazgo sigue abierto; el criterio de cierre no se cambia.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; la OWASP Security Champions Guide con el texto de tres páginas de su repositorio en GitHub (fuente no registrada en `sources.json`). CIS Controls v8.1, la referencia de `contrato.json`, solo tiene página pública sin el texto de los safeguards. OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** los 5 días de respuesta, los 90 días de aceptación, los 30 días de remediación, los topes y todos los valores de `config.yaml` son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo y no toca ningún sistema de tickets.
- **Quién acepta:** el patrón no deja que el champion acepte riesgos. La guía de OWASP recomienda darle un mandato de decisión dentro del apetito de riesgo; si la organización decide dárselo para riesgos menores, ese rol pasaría a la autoridad delegada y hay que acotar el apetito.
- **Autoridad delegada:** quién es, con qué límite de riesgo y cómo se registra su delegación no se define aquí; pertenece al dominio de gobierno (patrones de decisión delegada y de tratamiento del riesgo residual, dominio 01).
- **Herramientas:** el sistema de tickets, el backlog y el seguimiento de vulnerabilidades reales son del dominio 11 (operaciones de seguridad) y no se modelan; sus permisos y alertas reales se verifican de forma manual.
- **Severidad:** el patrón no define la escala de severidad ni los criterios de priorización; usa la propuesta del champion y la decisión de la arquitectura como contenedor.
- **Retest:** quién puede ejecutarlo con independencia en una célula pequeña es un problema de capacidad; el patrón propone un retest cruzado entre células sin modelarlo.
- **Otros dominios:** la identidad real del champion y de la autoridad (dominio 04) y las pruebas de producto y el ciclo de desarrollo seguro (dominio 07) quedan fuera.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`; `contrato.json` conserva su fuente (CIS Controls v8.1) sin cláusulas leídas.
- **OSA:** SP-012 se leyó; ver «Estándares y fundamentos técnicos».
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Designar champions y definir qué pueden y qué no pueden hacer (validar y escalar; no cerrar ni aceptar).
2. Definir la ruta de escalamiento, quién fija la severidad y el plazo de respuesta.
3. Designar a la autoridad delegada y definir el motivo y el vencimiento máximo de una aceptación.
4. Integrar el responsable, el plazo, el criterio de cierre previo y el retest independiente al backlog.
5. Definir la respuesta al champion y los nueve campos del evento, sin credenciales ni tokens, y cómo se redacta la evidencia.
6. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): RA-7, PM-9, SA-11, CA-5, RA-3, RA-5, IA-2, CA-2(1), AU-3, AU-12 y SI-11. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov no se leyó. PM-15 (grupos y asociaciones de seguridad) se leyó y se retiró de los parámetros: trata de mantener contacto con comunidades profesionales, no de escalar hallazgos.
- [OWASP Security Champions Guide](https://owasp.org/www-project-security-champions-guidebook/): la página principal de owasp.org se leyó (descripción general); el texto de las páginas «Manifesto» (los diez principios), «Secure management support» y «Trust your champions» se leyó en el repositorio de OWASP en GitHub. Ni owasp.org ni github.com están registrados en `sources.json`. No se leyeron los demás principios, el modelo de madurez ni el Security Champions Playbook.
- [OSA SP-012 Secure Software Development Lifecycle](../../../../osa/patterns/sp-012.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-012/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta local. Correspondencia: T-SDLC-010 (remediación demorada; RA-05, SI-02, SA-11, CM-04) con «Plazo de respuesta a la escalación» (V08), «Responsable y plazo del hallazgo» (V11) y «Cierre con nueva prueba» (V03); T-SDLC-006 (fallas de lógica de negocio que las herramientas no detectan; SA-11, CA-08, SA-08, RA-03) con el tipo de hallazgo que ejemplifica el relato. SP-012 no trae RA-07, PM-09, CA-05 ni IA-02, así que la aceptación por una autoridad delegada, su vencimiento y la autenticación del ticket no tienen contraparte en OSA, y OSA no trata a los champions ni la escalación de hallazgos desde la célula de producto.
- Los demás valores (plazos, vencimientos y campos del evento) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo la página de owasp.org (descripción general), las tres páginas de la guía en GitHub y el catálogo OSCAL local. Current/Target/GAP corporativos no establecidos.

