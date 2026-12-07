# Priorización por exposición y explotación

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Las vulnerabilidades se priorizan por exposición, explotación conocida y criticidad del activo, y no se cierran sin una nueva verificación.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Coincidencia de versión, exposición, estado de explotación, plazos por riesgo, excepciones con vencimiento y retest |
| Fuera de alcance | Aplicación de los parches (otro patrón) y pruebas de penetración |

## Aplicabilidad

**Úsalo cuando:** los escáneres entregan miles de hallazgos y se pierde tiempo en los de menor riesgo mientras los críticos esperan.

**No lo uses (o adáptalo) cuando:** hay pocos activos y una revisión manual con evidencia.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** El escáner reporta cuatro mil hallazgos y el equipo los atiende por severidad técnica. Una vulnerabilidad de severidad media, con exploit público y expuesta a Internet, espera semanas; otra crítica, en un servidor aislado sin datos, consume la atención. Un hallazgo se marcó «cerrado» sin reescaneo y sigue abierto.

**La idea.** El motor combina la severidad con la exposición real del activo, si hay explotación conocida y la criticidad. El analista verifica que la versión coincida y que los controles no la neutralicen. Los plazos dependen del riesgo; una excepción tiene dueño y vencimiento; y un hallazgo se cierra solo tras un retest.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Llegan los hallazgos**

Vulnerabilidades por activo, con severidad base.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ESC["Escáner e inventario<br/>&nbsp;"]
  A["👤 Escáner e inventario<br/>datos de hallazgos"]
 end
 subgraph RIE["Motor de riesgo contextual<br/>&nbsp;"]
  B["🛡️ Motor de riesgo contextual<br/>exposición, explotación, criticidad"]
 end
 A -->|"F01 · hallazgos del escáner"| B
 B -->|"F03 · resultado"| A
 style ESC fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style RIE fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Escáner e inventario → Motor de riesgo contextual | Exportación autenticada de hallazgos | asset_id, cve, exposure, exploit_status, criticality | 🔒 interno | El analista verifica la coincidencia de versión, la exposición, el exploit y los controles; no cierra por severidad sola. |
| F03 | Motor de riesgo contextual → Escáner e inventario | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se enriquecen con contexto**

Exposición a internet, criticidad del activo y probabilidad de explotación.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ESC["Escáner e inventario<br/>&nbsp;"]
  EPS[("📈 Probabilidad de explotación<br/>EPSS · KEV")]
 end
 subgraph RIE["Motor de riesgo contextual<br/>&nbsp;"]
  B["🛡️ Motor de riesgo contextual<br/>exposición, explotación, criticidad"]
  EXP[("🌐 Exposición a internet")]
  CRI[("🏷️ Criticidad del activo")]
 end
 EPS -.->|"F05 · explotación conocida"| B
 B -->|"F06 · ¿expuesto a internet?"| EXP
 B -->|"F07 · criticidad del activo"| CRI
 style ESC fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style RIE fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#0891b2,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Probabilidad de explotación → Motor de riesgo contextual | Consulta de inteligencia | cve, EPSS, KEV | 🔒 interno | Una vulnerabilidad explotada sube de prioridad |
| F06 | Motor de riesgo contextual → Exposición a internet | Consulta de exposición | asset_id, puertos | 🔒 interno | La exposición eleva la prioridad |
| F07 | Motor de riesgo contextual → Criticidad del activo | Consulta de criticidad | asset_id | 🔒 interno | Sin dueño ni criticidad, se asigna la máxima |

**3. Se prioriza y se asigna**

Cada hallazgo recibe prioridad y plazo; el backlog sigue el SLA.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph RIE["Motor de riesgo contextual<br/>&nbsp;"]
  B["🛡️ Motor de riesgo contextual<br/>exposición, explotación, criticidad"]
 end
 subgraph BAC["Backlog de remediación<br/>&nbsp;"]
  C[("⚙️ Backlog de remediación<br/>dueño, plazo y retest")]
  SLA{{"⏱️ SLA por prioridad"}}
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · ticket y retest"| C
 C -->|"F08 · plazo según prioridad"| SLA
 B -.->|"F04 · decisión y correlación"| L
 style RIE fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style BAC fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Motor de riesgo contextual → Backlog de remediación | Ticket y retest | finding_id, priority, owner, retest_status | 🔒 interno | El dueño corrige y el verificador confirma la versión y la exposición. |
| F08 | Backlog de remediación → SLA por prioridad | Evento programado | prioridad, vencimiento | 🔒 interno | El plazo es obligatorio |
| F04 | Motor de riesgo contextual → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟨 Gobierno y decisión. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Escáner e inventario<br/>datos de hallazgos
 participant n_EPS as 📈 Probabilidad de explotación<br/>EPSS · KEV
 participant n_B as 🛡️ Motor de riesgo contextual<br/>exposición, explotación, criticidad
 participant n_EXP as 🌐 Exposición a internet
 participant n_CRI as 🏷️ Criticidad del activo
 participant n_C as ⚙️ Backlog de remediación<br/>dueño, plazo y retest
 participant n_SLA as ⏱️ SLA por prioridad
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Llegan los hallazgos
 n_A->>n_B: F01 · hallazgos del escáner
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_EPS,n_CRI: 2. Se enriquecen con contexto
 n_EPS-->>n_B: F05 · explotación conocida
 n_B->>n_EXP: F06 · ¿expuesto a internet?
 n_B->>n_CRI: F07 · criticidad del activo
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se prioriza y se asigna
 n_B->>n_C: F02 · ticket y retest
 n_C->>n_SLA: F08 · plazo según prioridad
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
 subgraph S1["1 · Contextualizar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Plazos por riesgo"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Excepcionar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Excepciones autorizadas con vencimiento"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Cerrar de verdad"]
  direction TB
  sp3[" "]:::sep
  c3_1["Cierre solo con retest"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Los críticos esperan detrás de los demás"]:::amen
  g1_2["Un falso positivo o una coincidencia errónea de versión"]:::amen
  g1_3["Un hallazgo se cierra sin comprobar"]:::amen
  g1_4["Una excepción permanente deja la vulnerabilidad abierta"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · RA-5"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · RA-3"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CA-5"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · SI-2"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Contextualizar** — _¿Está expuesto y explotado?_<br>Si falla: atender por severidad ciega.
- **2 · Excepcionar** — _¿Con qué compensación y hasta cuándo?_<br>Si falla: riesgo aceptado sin fecha.
- **3 · Cerrar de verdad** — _¿Se volvió a verificar?_<br>Si falla: cierres falsos.
- **4 · Registrar** — _¿Quién corrigió qué?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Contextualizar | Plazos por riesgo | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Excepcionar | Excepciones autorizadas con vencimiento | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Cerrar de verdad | Cierre solo con retest | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Los críticos esperan detrás de los demás](Validacion.md#v01) · [Un falso positivo o una coincidencia errónea de versión](Validacion.md#v01) · [Un hallazgo se cierra sin comprobar](Validacion.md#v03) · [Una excepción permanente deja la vulnerabilidad abierta](Validacion.md#v02)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · RA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · RA-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-2](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | D · Denegación de servicio | Los críticos esperan detrás de los demás | Priorizar por exposición y explotación | Plazos por riesgo | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | T · Manipulación | Un falso positivo o una coincidencia errónea de versión | Verificar versión y controles | Plazos por riesgo | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | R · Repudio | Un hallazgo se cierra sin comprobar | Cierre solo tras retest | Cierre solo con retest | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Una excepción permanente deja la vulnerabilidad abierta | Excepción con dueño y vencimiento | Excepciones autorizadas con vencimiento | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Escáner e inventario → Motor de riesgo contextual | Exportación autenticada de hallazgos | asset_id, cve, exposure, exploit_status, criticality | 🔒 interno | El analista verifica la coincidencia de versión, la exposición, el exploit y los controles; no cierra por severidad sola. |
| F05 | Probabilidad de explotación → Motor de riesgo contextual | Consulta de inteligencia | cve, EPSS, KEV | 🔒 interno | Una vulnerabilidad explotada sube de prioridad |
| F06 | Motor de riesgo contextual → Exposición a internet | Consulta de exposición | asset_id, puertos | 🔒 interno | La exposición eleva la prioridad |
| F07 | Motor de riesgo contextual → Criticidad del activo | Consulta de criticidad | asset_id | 🔒 interno | Sin dueño ni criticidad, se asigna la máxima |
| F02 | Motor de riesgo contextual → Backlog de remediación | Ticket y retest | finding_id, priority, owner, retest_status | 🔒 interno | El dueño corrige y el verificador confirma la versión y la exposición. |
| F08 | Backlog de remediación → SLA por prioridad | Evento programado | prioridad, vencimiento | 🔒 interno | El plazo es obligatorio |
| F03 | Motor de riesgo contextual → Escáner e inventario | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Motor de riesgo contextual → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"asset_id": "A-01", "cve": "CVE-LAB-0001", "exposure": "internet", "exploit_status": "public", "priority": "P1", "retest_status": "pending"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Plazos por riesgo | `según exposición y explotación` | Motor de riesgo contextual | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-5: Vulnerability Monitoring and Scanning; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-3: Risk Assessment | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Excepciones autorizadas con vencimiento | `autorizada y con fecha` | Motor de riesgo contextual | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-5: Plan of Action and Milestones | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Cierre solo con retest | `requerido` | Backlog de remediación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-5: Vulnerability Monitoring and Scanning; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-2: Flaw Remediation | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Plazos por riesgo | `según exposición y explotación` | plazos más cortos para lo expuesto o con explotación conocida | Lo más peligroso espera como lo trivial. | Plazos muy cortos sin capacidad se incumplen. | V01 |
| Excepciones autorizadas con vencimiento | `autorizada y con fecha` | toda excepción tiene dueño, motivo, controles compensatorios y fecha límite | Vulnerabilidades aceptadas para siempre. | Plazos breves obligan a renovar sin revisar. | V02 |
| Cierre solo con retest | `requerido` | un hallazgo se cierra solo tras un nuevo escaneo o prueba que confirme la corrección | Hallazgos cerrados que siguen abiertos. | El retest añade tiempo y carga al escáner. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Motor de riesgo contextual | [Parámetros del componente](config.yaml) | [Plazos por riesgo](Validacion.md#v01)<br>[Excepciones autorizadas con vencimiento](Validacion.md#v02) |
| Backlog de remediación | [Parámetros del componente](config.yaml) | [Cierre solo con retest](Validacion.md#v03) |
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

- Activo sin inventario: se trata como expuesto hasta clasificarlo.
- Parche no disponible: control compensatorio con fecha de revisión.
- Explotación activa: plazo de emergencia.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Enriquecer hallazgos con exposición.
2. Definir plazos por riesgo.
3. Exigir retest para cerrar.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): RA-5: Vulnerability Monitoring and Scanning. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): RA-3: Risk Assessment. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CA-5: Plan of Action and Milestones. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-2: Flaw Remediation. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
