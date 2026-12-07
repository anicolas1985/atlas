# Intervención proporcional con revisión humana

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Las señales sobre el comportamiento de una persona nunca disparan sanciones automáticas: un analista las corrobora y una autoridad decide una respuesta proporcional.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Finalidad declarada, acceso por necesidad, sin sanciones automáticas, revisión humana y retención limitada |
| Fuera de alcance | Medidas disciplinarias y asuntos de relaciones laborales |

## Aplicabilidad

**Úsalo cuando:** se necesita responder a señales de riesgo asociadas a personas sin vigilar en exceso ni inferir intenciones sin sustento.

**No lo uses (o adáptalo) cuando:** no hay un marco legal o un acuerdo que autorice el tratamiento de esas señales.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un sistema marca automáticamente como sospechosa a una empleada porque descargó muchos archivos antes de irse de vacaciones, y bloquea su cuenta. Era su trabajo normal. Su reputación queda afectada y la organización enfrenta un reclamo por tratamiento indebido de datos.

**La idea.** Una señal llega por un canal restringido con su finalidad y contexto. Un analista autorizado la corrobora sin inferencias sin sustento y abre un expediente. Un responsable verifica autoridad y proporcionalidad; la respuesta puede ser conversar, capacitar o nada, nunca una sanción automática.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Llega una señal con su finalidad**

La señal entra por un formulario restringido con finalidad y contexto; el analista no infiere intenciones sin sustento.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CAN["Canal de reporte<br/>&nbsp;"]
  A["👤 Canal de reporte<br/>llega la señal"]
 end
 subgraph ANA["Análisis restringido<br/>&nbsp;"]
  B["🛡️ Analista autorizado<br/>finalidad, contexto, corroboración"]
  FIN[/"🎯 Finalidad y contexto declarados"/]
 end
 A -->|"F05 · declarar finalidad y contexto"| FIN
 A -->|"F01 · recepción de la señal"| B
 style CAN fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style ANA fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Canal de reporte → Finalidad y contexto declarados | Formulario restringido | purpose, contexto | 🔒 interno | Se rechaza una señal sin finalidad |
| F01 | Canal de reporte → Analista autorizado | Formulario restringido | signal_id, subject_ref, context, purpose | 🔒 interno | El analista verifica finalidad y contexto y evita inferencias no sustentadas. |

**2. Un analista autorizado la corrobora**

Antes de abrir un expediente, una persona corrobora; ninguna sanción es automática.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CAN["Canal de reporte<br/>&nbsp;"]
  A["👤 Canal de reporte<br/>llega la señal"]
 end
 subgraph ANA["Análisis restringido<br/>&nbsp;"]
  B["🛡️ Analista autorizado<br/>finalidad, contexto, corroboración"]
  COR{{"🔍 Corroboración humana"}}
 end
 B -->|"F06 · corroborar sin inferencias"| COR
 B -->|"F03 · resultado"| A
 style CAN fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style ANA fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Analista autorizado → Corroboración humana | Revisión humana | signal_id, evidencias | 🔒 interno | Una señal ambigua se archiva o pide más contexto |
| F03 | Analista autorizado → Canal de reporte | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Una autoridad decide una respuesta proporcional**

El responsable verifica autoridad y proporcionalidad; el expediente se conserva solo lo necesario.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ANA["Análisis restringido<br/>&nbsp;"]
  B["🛡️ Analista autorizado<br/>finalidad, contexto, corroboración"]
 end
 subgraph INT["Intervención<br/>&nbsp;"]
  C[("⚙️ Responsable de intervención<br/>intervención proporcional")]
  L[("🗄️ Registro protegido")]
  RET{{"⏳ Retención por finalidad"}}
 end
 B -->|"F02 · intervención"| C
 C -->|"F07 · fijar retención"| RET
 B -.->|"F04 · decisión y correlación"| L
 style ANA fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style INT fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Analista autorizado → Responsable de intervención | Expediente de intervención | signal_id, action, reviewer, retention_class | 🔒 interno | El responsable verifica autoridad y proporcionalidad de la acción. |
| F07 | Responsable de intervención → Retención por finalidad | Evento programado | retention_class | 🔒 interno | El expediente se elimina al vencer su finalidad |
| F04 | Analista autorizado → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟨 Gobierno y decisión · 🟪 Datos. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Canal de reporte<br/>llega la señal
 participant n_B as 🛡️ Analista autorizado<br/>finalidad, contexto, corroboración
 participant n_FIN as 🎯 Finalidad y contexto declarados
 participant n_COR as 🔍 Corroboración humana
 participant n_C as ⚙️ Responsable de intervención<br/>intervención proporcional
 participant n_L as 🗄️ Registro protegido
 participant n_RET as ⏳ Retención por finalidad
 rect rgb(224,242,254)
 Note over n_A,n_FIN: 1. Llega una señal con su finalidad
 n_A->>n_FIN: F05 · declarar finalidad y contexto
 n_A->>n_B: F01 · recepción de la señal
 end
 rect rgb(236,253,245)
 Note over n_A,n_COR: 2. Un analista autorizado la corrobora
 n_B->>n_COR: F06 · corroborar sin inferencias
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_RET: 3. Una autoridad decide una respuesta proporcional
 n_B->>n_C: F02 · intervención
 n_C->>n_RET: F07 · fijar retención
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
 subgraph S1["1 · Recibir"]
  direction TB
  sp1[" "]:::sep
  c1_1["Acceso por necesidad"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Corroborar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Sanciones automáticas deshabilitadas"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Decidir"]
  direction TB
  sp3[" "]:::sep
  c3_1["Sanciones automáticas deshabilitadas"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Cerrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Retención definida por finalidad"]:::ctl
  sp4 ~~~ c4_1
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/Validacion.md#v03" "Abrir en el repositorio" _blank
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
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · PS-8"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · PM-12"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · SI-12"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · PS-4"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Recibir** — _¿Con qué finalidad?_<br>Si falla: vigilancia sin objeto.
- **2 · Corroborar** — _¿Hay sustento?_<br>Si falla: inferencias erradas.
- **3 · Decidir** — _¿Qué respuesta?_<br>Si falla: respuestas desproporcionadas.
- **4 · Cerrar** — _¿Cuánto se guarda?_<br>Si falla: acumulación de datos.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Recibir | Acceso por necesidad | [Validacion.md#v02](Validacion.md#v02) |
| 2 · Corroborar | Sanciones automáticas deshabilitadas | [Validacion.md#v01](Validacion.md#v01) |
| 3 · Decidir | Sanciones automáticas deshabilitadas | [Validacion.md#v01](Validacion.md#v01) |
| 4 · Cerrar | Retención definida por finalidad | [Validacion.md#v03](Validacion.md#v03) |

**Riesgos cubiertos:** [Se recibe una señal ambigua y se trata como cierta](Validacion.md#v01) · [Acceso amplio a señales sobre personas](Validacion.md#v02) · [Una sanción se aplica de forma automática](Validacion.md#v01) · [Se conserva información de la persona sin límite](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · PS-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PM-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PS-4](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | I · Divulgación de información | Se recibe una señal ambigua y se trata como cierta | Corroboración antes de actuar | Sanciones automáticas deshabilitadas | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | I · Divulgación de información | Acceso amplio a señales sobre personas | Acceso por necesidad | Acceso por necesidad | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Una sanción se aplica de forma automática | Sanciones automáticas deshabilitadas | Sanciones automáticas deshabilitadas | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | R · Repudio | Se conserva información de la persona sin límite | Retención por finalidad | Retención definida por finalidad | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Canal de reporte → Finalidad y contexto declarados | Formulario restringido | purpose, contexto | 🔒 interno | Se rechaza una señal sin finalidad |
| F01 | Canal de reporte → Analista autorizado | Formulario restringido | signal_id, subject_ref, context, purpose | 🔒 interno | El analista verifica finalidad y contexto y evita inferencias no sustentadas. |
| F06 | Analista autorizado → Corroboración humana | Revisión humana | signal_id, evidencias | 🔒 interno | Una señal ambigua se archiva o pide más contexto |
| F02 | Analista autorizado → Responsable de intervención | Expediente de intervención | signal_id, action, reviewer, retention_class | 🔒 interno | El responsable verifica autoridad y proporcionalidad de la acción. |
| F07 | Responsable de intervención → Retención por finalidad | Evento programado | retention_class | 🔒 interno | El expediente se elimina al vencer su finalidad |
| F03 | Analista autorizado → Canal de reporte | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Analista autorizado → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"signal_id": "SG-01", "subject_ref": "<hash>", "context": "<redacted>", "purpose": "prevención", "action": "conversación", "reviewer": "<rol>", "retention_class": "corta"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Sanciones automáticas deshabilitadas | `deshabilitadas` | Responsable de intervención | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PS-8: Personnel Sanctions; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-12: Insider Threat Program | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Acceso por necesidad | `por necesidad` | Analista autorizado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: Least Privilege; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-12: Insider Threat Program | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Retención definida por finalidad | `según finalidad` | Analista autorizado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12: Information Management and Retention; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PS-4: Personnel Termination | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Sanciones automáticas deshabilitadas | `deshabilitadas` | ninguna señal produce una sanción sin revisión humana | Decisiones injustas basadas en señales ambiguas. | Eliminar la automatización retrasa la respuesta ante un riesgo real. | V01 |
| Acceso por necesidad | `por necesidad` | solo roles definidos acceden a las señales y a los expedientes | Información sobre personas visible a muchos. | Un acceso muy estrecho concentra el riesgo en pocas personas. | V02 |
| Retención definida por finalidad | `según finalidad` | los expedientes se conservan solo mientras sirven a su finalidad | Se acumula información sensible sobre personas. | Retener poco limita el análisis de patrones. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Responsable de intervención | [Parámetros del componente](config.yaml) | [Sanciones automáticas deshabilitadas](Validacion.md#v01) |
| Analista autorizado | [Parámetros del componente](config.yaml) | [Acceso por necesidad](Validacion.md#v02)<br>[Retención definida por finalidad](Validacion.md#v03) |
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

- Señal ambigua: se archiva o se pide más contexto.
- Conflicto de interés del analista: se reasigna.
- Señal de riesgo inminente: escalar a seguridad con control.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Definir las finalidades.
2. Aprobar los roles con acceso.
3. Alinear con Recursos Humanos y Legal.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): PS-8: Personnel Sanctions. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): PM-12: Insider Threat Program. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-6: Least Privilege. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-12: Information Management and Retention. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): PS-4: Personnel Termination. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
