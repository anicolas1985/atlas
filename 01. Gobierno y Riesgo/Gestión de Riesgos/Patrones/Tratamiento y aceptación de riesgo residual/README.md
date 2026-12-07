# Tratamiento y aceptación de riesgo residual

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Un riesgo se evalúa con una escala aprobada, se trata y, si se acepta, lo acepta una autoridad delegada con fecha de expiración.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Escala aprobada, evaluación estructurada, tratamiento, autoridad de aceptación y expiración obligatoria |
| Fuera de alcance | Cálculo cuantitativo avanzado de riesgo |

## Aplicabilidad

**Úsalo cuando:** los riesgos se aceptan de hecho por inacción, sin dueño, sin límite de tiempo y con escalas no comparables.

**No lo uses (o adáptalo) cuando:** no hay un proceso de riesgo ni autoridades definidas.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un servicio crítico tiene una vulnerabilidad sin corregir. Nadie la acepta formalmente: simplemente queda en la lista. Dos años después, una auditoría pregunta quién aceptó ese riesgo y hasta cuándo; nadie lo sabe, y la escala usada por cada equipo es distinta.

**La idea.** El dueño del servicio describe el escenario con una escala aprobada. El evaluador comprueba activo, fuentes, impacto y controles existentes. Si se decide aceptar el riesgo, la autoridad delegada lo acepta con una fecha de expiración tras la cual debe revisarse.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se evalúa el riesgo con una escala única**

El dueño describe el escenario sobre un activo del inventario y el evaluador lo mide con la escala aprobada, considerando los controles existentes.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SV["Dueño del servicio<br/>&nbsp;"]
  A["👤 Dueño de servicio<br/>describe el escenario"]
  AS[("🗂️ Inventario de activos<br/>criticidad y dueño")]
 end
 subgraph RIE["Gestión de riesgos<br/>&nbsp;"]
  B["🛡️ Evaluación de riesgo<br/>escala, activo, controles"]
  ESC[/"📏 Escala de riesgo aprobada"/]
 end
 A -->|"F05 · identificar activo y dueño"| AS
 A -->|"F01 · evaluación"| B
 B -->|"F06 · medir con la escala aprobada"| ESC
 style SV fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style RIE fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Dueño de servicio → Inventario de activos | Consulta de inventario | asset_id, criticidad, dueño | 🔒 interno | El evaluador comprueba que el activo exista y tenga dueño |
| F01 | Dueño de servicio → Evaluación de riesgo | Formulario estructurado | asset_id, scenario, impact, exposure | 🔒 interno | El evaluador comprueba activo, fuentes, impacto y control existente; no suma escalas distintas. |
| F06 | Evaluación de riesgo → Escala de riesgo aprobada | Lectura de escala | impacto, probabilidad, versión de escala | 🔒 interno | Se rechaza una escala no aprobada |

**2. Se trata o se acepta con autoridad**

El riesgo residual se acepta solo por la autoridad que corresponde a su severidad y siempre con fecha de expiración.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SV["Dueño del servicio<br/>&nbsp;"]
  A["👤 Dueño de servicio<br/>describe el escenario"]
 end
 subgraph RIE["Gestión de riesgos<br/>&nbsp;"]
  B["🛡️ Evaluación de riesgo<br/>escala, activo, controles"]
  AU["✅ Autoridad de aceptación<br/>delegada por severidad"]
 end
 subgraph REG["Registro y seguimiento<br/>&nbsp;"]
  C[("⚙️ Registro y tratamiento<br/>tratamiento y aceptación")]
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
| F07 | Evaluación de riesgo → Autoridad de aceptación | Solicitud de aceptación | risk_id, riesgo residual, tratamiento | 🔒 interno | La autoridad verifica que su delegación cubra esa severidad |
| F02 | Evaluación de riesgo → Registro y tratamiento | Flujo de tratamiento | risk_id, residual_rating, treatment, acceptance_expiry | 🔒 interno | El dueño y la autoridad verifican el riesgo residual y la fecha de expiración. |
| F03 | Evaluación de riesgo → Dueño de servicio | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Seguimiento y expiración**

El registro conserva decisión y fecha; al acercarse la expiración se vuelve a evaluar.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph RIE["Gestión de riesgos<br/>&nbsp;"]
  B["🛡️ Evaluación de riesgo<br/>escala, activo, controles"]
 end
 subgraph REG["Registro y seguimiento<br/>&nbsp;"]
  C[("⚙️ Registro y tratamiento<br/>tratamiento y aceptación")]
  L[("🗄️ Registro protegido")]
  EXP{{"⏱️ Alerta de expiración"}}
 end
 C -->|"F08 · programar expiración"| EXP
 B -.->|"F04 · decisión y correlación"| L
 style RIE fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style REG fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Registro y tratamiento → Alerta de expiración | Evento programado | risk_id, acceptance_expiry | 🔒 interno | Toda aceptación tiene fecha; sin fecha, el registro la rechaza |
| F04 | Evaluación de riesgo → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟨 Gobierno y decisión · 🟪 Datos. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Dueño de servicio<br/>describe el escenario
 participant n_AS as 🗂️ Inventario de activos<br/>criticidad y dueño
 participant n_B as 🛡️ Evaluación de riesgo<br/>escala, activo, controles
 participant n_ESC as 📏 Escala de riesgo aprobada
 participant n_AU as ✅ Autoridad de aceptación<br/>delegada por severidad
 participant n_C as ⚙️ Registro y tratamiento<br/>tratamiento y aceptación
 participant n_L as 🗄️ Registro protegido
 participant n_EXP as ⏱️ Alerta de expiración
 rect rgb(224,242,254)
 Note over n_A,n_ESC: 1. Se evalúa el riesgo con una escala única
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
 Note over n_B,n_EXP: 3. Seguimiento y expiración
 n_C->>n_EXP: F08 · programar expiración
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
  c1_1["Escala de riesgo aprobada"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Decidir tratamiento"]
  direction TB
  sp2[" "]:::sep
  c2_1["Autoridad de aceptación delegada"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Aceptar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Expiración de la aceptación"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Datos excluidos del registro"]:::ctl
  sp4 ~~~ c4_1
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v04" "Abrir en el repositorio" _blank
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
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · RA-3"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · PM-9"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · RA-7"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CA-5"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Describir** — _¿Qué escenario?_<br>Si falla: riesgos mal formulados.
- **2 · Decidir tratamiento** — _¿Mitigar, transferir, aceptar?_<br>Si falla: inacción disfrazada.
- **3 · Aceptar** — _¿Quién y hasta cuándo?_<br>Si falla: aceptaciones eternas.
- **4 · Registrar** — _¿Queda rastro?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Describir | Escala de riesgo aprobada | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Decidir tratamiento | Autoridad de aceptación delegada | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Aceptar | Expiración de la aceptación | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Escalas distintas que no se pueden comparar](Validacion.md#v01) · [El riesgo no tiene dueño](Validacion.md#v01) · [Un riesgo crítico lo acepta quien no tiene autoridad](Validacion.md#v02) · [Un riesgo aceptado nunca se revisa](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · RA-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PM-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · RA-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-5](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Escalas distintas que no se pueden comparar | Escala aprobada única | Escala de riesgo aprobada | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | R · Repudio | El riesgo no tiene dueño | Dueño obligatorio del servicio | Escala de riesgo aprobada | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Un riesgo crítico lo acepta quien no tiene autoridad | Autoridad de aceptación delegada | Autoridad de aceptación delegada | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | R · Repudio | Un riesgo aceptado nunca se revisa | Expiración obligatoria | Expiración de la aceptación | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Dueño de servicio → Inventario de activos | Consulta de inventario | asset_id, criticidad, dueño | 🔒 interno | El evaluador comprueba que el activo exista y tenga dueño |
| F01 | Dueño de servicio → Evaluación de riesgo | Formulario estructurado | asset_id, scenario, impact, exposure | 🔒 interno | El evaluador comprueba activo, fuentes, impacto y control existente; no suma escalas distintas. |
| F06 | Evaluación de riesgo → Escala de riesgo aprobada | Lectura de escala | impacto, probabilidad, versión de escala | 🔒 interno | Se rechaza una escala no aprobada |
| F07 | Evaluación de riesgo → Autoridad de aceptación | Solicitud de aceptación | risk_id, riesgo residual, tratamiento | 🔒 interno | La autoridad verifica que su delegación cubra esa severidad |
| F02 | Evaluación de riesgo → Registro y tratamiento | Flujo de tratamiento | risk_id, residual_rating, treatment, acceptance_expiry | 🔒 interno | El dueño y la autoridad verifican el riesgo residual y la fecha de expiración. |
| F08 | Registro y tratamiento → Alerta de expiración | Evento programado | risk_id, acceptance_expiry | 🔒 interno | Toda aceptación tiene fecha; sin fecha, el registro la rechaza |
| F03 | Evaluación de riesgo → Dueño de servicio | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Evaluación de riesgo → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"risk_id": "R-01", "asset_id": "A-01", "scenario": "<redacted>", "residual_rating": "alto", "treatment": "aceptar", "acceptance_expiry": "2030-01-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Escala de riesgo aprobada | `aprobada` | Evaluación de riesgo | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-3: Risk Assessment; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-9: Risk Management Strategy | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Autoridad de aceptación delegada | `según severidad` | Registro y tratamiento | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-7: Risk Response; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-9: Risk Management Strategy | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Expiración de la aceptación | `obligatoria` | Registro y tratamiento | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-7: Risk Response; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-5: Plan of Action and Milestones | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Escala de riesgo aprobada | `aprobada` | una única escala aprobada de impacto y probabilidad para toda la organización | Riesgos incomparables. | Una escala demasiado granular se aplica con inconsistencia. | V01 |
| Autoridad de aceptación delegada | `según severidad` | la aceptación de un riesgo requiere la autoridad delegada que corresponde a su severidad | Riesgos críticos aceptados por quien no puede. | Exigir niveles altos para todo satura a la dirección. | V02 |
| Expiración de la aceptación | `obligatoria` | todo riesgo aceptado tiene una fecha de expiración tras la cual se revisa | Aceptaciones eternas sin revisión. | Plazos cortos generan revisiones repetitivas; largos dejan riesgos envejecer. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Evaluación de riesgo | [Parámetros del componente](config.yaml) | [Escala de riesgo aprobada](Validacion.md#v01) |
| Registro y tratamiento | [Parámetros del componente](config.yaml) | [Autoridad de aceptación delegada](Validacion.md#v02)<br>[Expiración de la aceptación](Validacion.md#v03) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado: pasa; se comprobó que falla si se relaja un valor. |


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Riesgo que cambia: reevaluar antes de la expiración.
- Autoridad ausente: suplente delegado.
- Riesgo sin dueño: escalar al comité.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Aprobar la escala.
2. Definir autoridades por severidad.
3. Fijar plazos de expiración.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): RA-3: Risk Assessment. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): PM-9: Risk Management Strategy. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): RA-7: Risk Response. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CA-5: Plan of Action and Milestones. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
