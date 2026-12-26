# Priorización por exposición y explotación

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Las vulnerabilidades se priorizan por exposición, explotación conocida y criticidad del activo, y no se cierran sin una nueva verificación.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-26, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Coincidencia de versión, exposición, estado de explotación, plazos por riesgo, excepciones con vencimiento y retest |
| Alcance ampliado (versión 0.2) | Explotación conocida como plazo de emergencia, EPSS como entrada con umbral, frescura del dato de explotación, activo sin inventario o sin criticidad como peor caso, ticket con dueño y plazo, retest por un verificador distinto del dueño, respuesta mínima y nueve campos del evento |
| Fuera de alcance | Aplicación de los parches (otro patrón) y pruebas de penetración |
| Fuera de alcance ampliado (versión 0.2) | El escáner, el inventario, el sistema de tickets y las consultas a los catálogos de explotación reales (este patrón no consulta ningún feed); la elección de CVSS, SSVC u otro modelo de puntaje; el despliegue de parches y la mitigación de emergencia (capacidad de gestión de parches y de cambios) |

## Aplicabilidad

**Úsalo cuando:** los escáneres entregan miles de hallazgos y se pierde tiempo en los de menor riesgo mientras los críticos esperan.

**No lo uses (o adáptalo) cuando:** hay pocos activos y una revisión manual con evidencia.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** El escáner reporta cuatro mil hallazgos y el equipo los atiende por severidad técnica. Una vulnerabilidad de severidad media, con exploit público y expuesta a Internet, espera semanas; otra crítica, en un servidor aislado sin datos, consume la atención. Un hallazgo se marcó «cerrado» sin reescaneo y sigue abierto.

**La idea.** El motor combina la severidad con la exposición real del activo, si hay explotación conocida (con la fecha del dato) y la criticidad; lo que falta se trata como peor caso. El analista verifica que la versión coincida y que los controles no la neutralicen. Los plazos dependen del riesgo; una excepción tiene dueño y vencimiento; y un hallazgo se cierra solo tras un retest de alguien distinto del dueño.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Llegan los hallazgos**

Vulnerabilidades por activo, con severidad base y coincidencia de versión validada.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ESC["Escáner e inventario<br/>&nbsp;"]
  A["👤 Escáner e inventario<br/>datos de hallazgos"]
 end
 subgraph RIE["Motor de riesgo contextual<br/>&nbsp;"]
  B["🛡 Motor de riesgo contextual<br/>exposición, explotación, criticidad"]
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
| F01 | Escáner e inventario → Motor de riesgo contextual | Exportación autenticada de hallazgos | asset_id, cve, exposure, exploit_status, criticality, version_match | 🔒 interno | El analista verifica la coincidencia de versión, la exposición, el exploit y los controles; no cierra por severidad sola. |
| F03 | Motor de riesgo contextual → Escáner e inventario | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se enriquecen con contexto**

Exposición a internet, criticidad del activo y datos de explotación con su fecha.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ESC["Escáner e inventario<br/>&nbsp;"]
  EPS[("📈 Probabilidad de explotación<br/>EPSS · KEV")]
 end
 subgraph RIE["Motor de riesgo contextual<br/>&nbsp;"]
  B["🛡 Motor de riesgo contextual<br/>exposición, explotación, criticidad"]
  EXP[("🌐 Exposición a internet")]
  CRI[("🏷 Criticidad del activo")]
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
| F05 | Probabilidad de explotación → Motor de riesgo contextual | Consulta de inteligencia | cve, EPSS, KEV, fecha del dato | 🔒 interno | Una vulnerabilidad explotada sube de prioridad; el dato lleva su fecha y se valida su antigüedad. |
| F06 | Motor de riesgo contextual → Exposición a internet | Consulta de exposición | asset_id, puertos, en_inventario | 🔒 interno | La exposición eleva la prioridad; un activo fuera del inventario se trata como expuesto. |
| F07 | Motor de riesgo contextual → Criticidad del activo | Consulta de criticidad | asset_id, criticidad, dueño | 🔒 interno | Sin dueño ni criticidad, se asigna la máxima. |

**3. Se prioriza y se asigna**

Cada hallazgo recibe prioridad, dueño y plazo; el backlog sigue el SLA y se cierra con un retest independiente.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph RIE["Motor de riesgo contextual<br/>&nbsp;"]
  B["🛡 Motor de riesgo contextual<br/>exposición, explotación, criticidad"]
 end
 subgraph BAC["Backlog de remediación<br/>&nbsp;"]
  C[("⚙ Backlog de remediación<br/>dueño, plazo y retest")]
  SLA{{"⏱ SLA por prioridad"}}
 end
 subgraph DUZ["Dueño y verificación<br/>&nbsp;"]
  DUE["🔧 Dueño del activo<br/>corrige"]
  VER["🔎 Verificador<br/>retest"]
 end
 subgraph REG["Registro<br/>&nbsp;"]
  L[("🗄 Registro protegido")]
 end
 B -->|"F02 · ticket y retest"| C
 C -->|"F09 · asignar al dueño"| DUE
 VER -->|"F10 · resultado del retest"| C
 C -->|"F08 · plazo según prioridad"| SLA
 B -.->|"F04 · decisión y correlación"| L
 style RIE fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style BAC fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style DUZ fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style REG fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
 linkStyle 4 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Motor de riesgo contextual → Backlog de remediación | Ticket y retest | finding_id, priority, owner, due_days, retest_status | 🔒 interno | El dueño corrige y el verificador confirma la versión y la exposición. |
| F09 | Backlog de remediación → Dueño del activo | Asignación de ticket | finding_id, owner, due_days | 🔒 interno | El ticket no se crea sin dueño ni plazo. |
| F10 | Verificador → Backlog de remediación | Resultado de verificación | finding_id, verifier_ref, retest_result | 🔒 interno | El backlog compara al verificador con el dueño antes de cerrar. |
| F08 | Backlog de remediación → SLA por prioridad | Evento programado | prioridad, vencimiento | 🔒 interno | El plazo es obligatorio |
| F04 | Motor de riesgo contextual → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, finding_id, priority, asset_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟨 Gobierno y decisión · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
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
 participant n_B as 🛡 Motor de riesgo contextual<br/>exposición, explotación, criticidad
 participant n_EXP as 🌐 Exposición a internet
 participant n_CRI as 🏷 Criticidad del activo
 participant n_C as ⚙ Backlog de remediación<br/>dueño, plazo y retest
 participant n_SLA as ⏱ SLA por prioridad
 participant n_DUE as 🔧 Dueño del activo<br/>corrige
 participant n_VER as 🔎 Verificador<br/>retest
 participant n_L as 🗄 Registro protegido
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
 n_C->>n_DUE: F09 · asignar al dueño
 n_VER->>n_C: F10 · resultado del retest
 n_C->>n_SLA: F08 · plazo según prioridad
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de un hallazgo

El escáner entrega un hallazgo con su severidad base (F01). El analista valida que la versión coincida y que ningún control lo neutralice; sin esa validación el motor no prioriza (F01). El motor consulta la exposición del activo y su criticidad; si el activo no está en el inventario lo trata como expuesto, y si no tiene criticidad ni dueño le asigna la máxima (F06, F07). Consulta el dato de explotación con su fecha: una vulnerabilidad con explotación conocida recibe la prioridad más alta y un plazo de emergencia aunque su severidad sea baja, un EPSS de 0,10 o más sube un nivel como entrada, y un dato de más de 2 días deja la prioridad provisional (F05). El backlog crea el ticket con dueño y plazo (F02, F09) y programa el vencimiento (F08). Una excepción lleva dueño, motivo, controles compensatorios y fecha, y al vencer el hallazgo vuelve a su prioridad (F02). El cierre exige un retest, confirmado por un verificador distinto del dueño (F10). El origen recibe la decisión y un código de motivo (F03), y cada decisión deja un evento de nueve campos sin el detalle técnico (F04).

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
  c1_2["Explotación conocida fija el plazo de emergencia"]:::ctl
  c1_3["Probabilidad de explotación (EPSS) como entrada"]:::ctl
  c1_4["Frescura de los datos de explotación"]:::ctl
  c1_5["Coincidencia de versión validada"]:::ctl
  c1_6["Activo sin inventario se trata como expuesto"]:::ctl
  c1_7["Sin dueño ni criticidad: criticidad máxima"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3 ~~~ c1_4 ~~~ c1_5 ~~~ c1_6 ~~~ c1_7
 end
 subgraph S2["2 · Excepcionar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Excepciones autorizadas con vencimiento"]:::ctl
  c2_2["Hallazgo con dueño y plazo"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Cerrar de verdad"]
  direction TB
  sp3[" "]:::sep
  c3_1["Cierre solo con retest"]:::ctl
  c3_2["Retest por quien no corrigió"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Respuesta mínima al origen"]:::ctl
  c4_2["Campos del evento de priorización"]:::ctl
  c4_3["Datos excluidos del registro"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c1_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c1_5 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c1_6 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c1_7 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Los críticos esperan detrás de los demás"]:::amen
  g1_2["Un falso positivo o una coincidencia errónea de versión recibe prioridad"]:::amen
  g1_3["Una vulnerabilidad con explotación conocida queda con plazo normal"]:::amen
  g1_4["Un EPSS bajo o alto se toma como riesgo completo y reemplaza la evidencia o el contexto"]:::amen
  g1_5["Se prioriza con un dato de explotación vencido"]:::amen
  g1_6["Un activo fuera del inventario no tiene dato de exposición y queda con prioridad baja"]:::amen
  g1_7["Un activo sin criticidad ni dueño queda con prioridad baja por falta de datos"]:::amen
  g1_8["Un hallazgo se cierra sin comprobar"]:::amen
  g1_9["Una excepción permanente deja la vulnerabilidad abierta"]:::amen
  g1_10["Un hallazgo sin dueño nadie lo corrige y nadie responde"]:::amen
  g1_11["El dueño confirma su propia corrección"]:::amen
  g1_12["La respuesta revela por qué falló la validación"]:::amen
  g1_13["No se puede reconstruir por qué un hallazgo tuvo esa prioridad"]:::amen
  g1_14["El registro guarda credenciales o tokens"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-40 Rev.4, SP 800-61 Rev.3, SP 800-92 y SP 800-115, CISA KEV y FIRST EPSS con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · RA-5"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · RA-3"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SI-2"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CA-5"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · RA-7"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · CM-8"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · RA-2"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Contextualizar** — _¿Está expuesto y explotado, y con qué dato?_<br>Si falla: atender por severidad ciega.
- **2 · Excepcionar** — _¿Con qué compensación y hasta cuándo?_<br>Si falla: riesgo aceptado sin fecha.
- **3 · Cerrar de verdad** — _¿Se volvió a verificar, y quién?_<br>Si falla: cierres falsos.
- **4 · Registrar** — _¿Quién corrigió qué?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Contextualizar | Plazos por riesgo | [Validacion.md#v01](Validacion.md#v01) |
|  | Explotación conocida fija el plazo de emergencia | [Validacion.md#v05](Validacion.md#v05) |
|  | Probabilidad de explotación (EPSS) como entrada | [Validacion.md#v06](Validacion.md#v06) |
|  | Frescura de los datos de explotación | [Validacion.md#v07](Validacion.md#v07) |
|  | Coincidencia de versión validada | [Validacion.md#v08](Validacion.md#v08) |
|  | Activo sin inventario se trata como expuesto | [Validacion.md#v09](Validacion.md#v09) |
|  | Sin dueño ni criticidad: criticidad máxima | [Validacion.md#v10](Validacion.md#v10) |
| 2 · Excepcionar | Excepciones autorizadas con vencimiento | [Validacion.md#v02](Validacion.md#v02) |
|  | Hallazgo con dueño y plazo | [Validacion.md#v11](Validacion.md#v11) |
| 3 · Cerrar de verdad | Cierre solo con retest | [Validacion.md#v03](Validacion.md#v03) |
|  | Retest por quien no corrigió | [Validacion.md#v12](Validacion.md#v12) |
| 4 · Registrar | Respuesta mínima al origen | [Validacion.md#v13](Validacion.md#v13) |
|  | Campos del evento de priorización | [Validacion.md#v14](Validacion.md#v14) |
|  | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Los críticos esperan detrás de los demás](Validacion.md#v01) · [Un falso positivo o una coincidencia errónea de versión recibe prioridad](Validacion.md#v08) · [Una vulnerabilidad con explotación conocida queda con plazo normal](Validacion.md#v05) · [Un EPSS bajo o alto se toma como riesgo completo y reemplaza la evidencia o el contexto](Validacion.md#v06) · [Se prioriza con un dato de explotación vencido](Validacion.md#v07) · [Un activo fuera del inventario no tiene dato de exposición y queda con prioridad baja](Validacion.md#v09) · [Un activo sin criticidad ni dueño queda con prioridad baja por falta de datos](Validacion.md#v10) · [Un hallazgo se cierra sin comprobar](Validacion.md#v03) · [Una excepción permanente deja la vulnerabilidad abierta](Validacion.md#v02) · [Un hallazgo sin dueño nadie lo corrige y nadie responde](Validacion.md#v11) · [El dueño confirma su propia corrección](Validacion.md#v12) · [La respuesta revela por qué falló la validación](Validacion.md#v13) · [No se puede reconstruir por qué un hallazgo tuvo esa prioridad](Validacion.md#v14) · [El registro guarda credenciales o tokens](Validacion.md#v04)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-40 Rev.4, SP 800-61 Rev.3, SP 800-92 y SP 800-115, CISA KEV y FIRST EPSS con su texto):** [NIST SP 800-53 Rev.5 · RA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · RA-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · RA-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · RA-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | D · Denegación de servicio | Los críticos esperan detrás de los demás | Plazos por riesgo | Plazos por riesgo | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Un falso positivo o una coincidencia errónea de versión recibe prioridad | Coincidencia de versión validada antes de priorizar | Coincidencia de versión validada | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F05 | T · Manipulación | Una vulnerabilidad con explotación conocida queda con plazo normal | Explotación conocida: prioridad y plazo de emergencia | Explotación conocida fija el plazo de emergencia | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F05 | T · Manipulación | Un EPSS bajo o alto se toma como riesgo completo y reemplaza la evidencia o el contexto | EPSS solo como entrada, con umbral | Probabilidad de explotación (EPSS) como entrada | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F05 | T · Manipulación | Se prioriza con un dato de explotación vencido | Dato con fecha; si pasa de 2 días, prioridad provisional | Frescura de los datos de explotación | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F06 | T · Manipulación | Un activo fuera del inventario no tiene dato de exposición y queda con prioridad baja | Se trata como expuesto hasta clasificarlo | Activo sin inventario se trata como expuesto | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F07 | T · Manipulación | Un activo sin criticidad ni dueño queda con prioridad baja por falta de datos | Criticidad máxima hasta asignarla | Sin dueño ni criticidad: criticidad máxima | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F02 | R · Repudio | Un hallazgo se cierra sin comprobar | Cierre solo con retest | Cierre solo con retest | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Una excepción permanente deja la vulnerabilidad abierta | Excepción con dueño, motivo, compensación y vencimiento | Excepciones autorizadas con vencimiento | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F09 | R · Repudio | Un hallazgo sin dueño nadie lo corrige y nadie responde | Ticket con dueño y plazo obligatorios | Hallazgo con dueño y plazo | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F10 | E · Elevación de privilegios | El dueño confirma su propia corrección | Verificador distinto del dueño | Retest por quien no corrigió | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al origen | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede reconstruir por qué un hallazgo tuvo esa prioridad | Evento correlacionado con hallazgo, prioridad y activo | Campos del evento de priorización | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Etiquetas STRIDE.** Los hallazgos que esperan detrás de otros (F01) son denegación de servicio en el sentido de que la atención se agota en lo que no importa. Las prioridades que salen mal por un falso positivo (F01), por un dato de explotación ausente, mal usado o vencido (F05), por un activo sin inventario (F06) o sin criticidad (F07) son manipulación del resultado de priorización, sea por un dato malo o por falta de dato. El hallazgo cerrado sin comprobar (F02), el hallazgo sin dueño (F09) y la decisión que no se puede reconstruir (F04) son repudio; la excepción permanente (F02) y el dueño que confirma su propia corrección (F10) son elevación de privilegios; la respuesta con detalle (F03) y el registro con secretos (F04) son divulgación.

**Filas reasignadas y nuevas.** La fila de F01 «Un falso positivo o una coincidencia errónea de versión» citaba «Plazos por riesgo» (V01), que prueba otra cosa: ahora cita «Coincidencia de versión validada» (V08). La de F03 citaba «Datos excluidos del registro» (V04) para una respuesta con detalle: ahora cita «Respuesta mínima al origen» (V13). La de F04 sobre la decisión citaba lo mismo para la falta de evidencia: ahora cita «Campos del evento de priorización» (V14). Se conservan las demás filas (F01 con V01, F02 con V02 y V03, F04 con V04). Son nuevas las demás filas, los flujos F09 y F10 y los nodos «Inventario de activos», «Dueño del activo» y «Verificador».

### Flujos sin análisis STRIDE

Uno, con razón declarada ([ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) y [ADR-010](../../../../.atlas/decisiones/ADR-010-lectura-de-flujos-sin-stride.md)):

- **F08 (plazo según prioridad):** evento programado interno; el plazo sale de la prioridad ya calculada. No cruza el límite de confianza ni lleva secretos. Riesgo residual: un plazo que vence sin acción, que cubren la excepción con vencimiento (V02) y el cierre con retest (V03) en F02.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Escáner e inventario → Motor de riesgo contextual | Exportación autenticada de hallazgos | asset_id, cve, exposure, exploit_status, criticality, version_match | 🔒 interno | El analista verifica la coincidencia de versión, la exposición, el exploit y los controles; no cierra por severidad sola. |
| F05 | Probabilidad de explotación → Motor de riesgo contextual | Consulta de inteligencia | cve, EPSS, KEV, fecha del dato | 🔒 interno | Una vulnerabilidad explotada sube de prioridad; el dato lleva su fecha y se valida su antigüedad. |
| F06 | Motor de riesgo contextual → Exposición a internet | Consulta de exposición | asset_id, puertos, en_inventario | 🔒 interno | La exposición eleva la prioridad; un activo fuera del inventario se trata como expuesto. |
| F07 | Motor de riesgo contextual → Criticidad del activo | Consulta de criticidad | asset_id, criticidad, dueño | 🔒 interno | Sin dueño ni criticidad, se asigna la máxima. |
| F02 | Motor de riesgo contextual → Backlog de remediación | Ticket y retest | finding_id, priority, owner, due_days, retest_status | 🔒 interno | El dueño corrige y el verificador confirma la versión y la exposición. |
| F09 | Backlog de remediación → Dueño del activo | Asignación de ticket | finding_id, owner, due_days | 🔒 interno | El ticket no se crea sin dueño ni plazo. |
| F10 | Verificador → Backlog de remediación | Resultado de verificación | finding_id, verifier_ref, retest_result | 🔒 interno | El backlog compara al verificador con el dueño antes de cerrar. |
| F08 | Backlog de remediación → SLA por prioridad | Evento programado | prioridad, vencimiento | 🔒 interno | El plazo es obligatorio |
| F03 | Motor de riesgo contextual → Escáner e inventario | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Motor de riesgo contextual → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, finding_id, priority, asset_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |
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
| Plazos por riesgo | `según exposición y explotación` | Motor de riesgo contextual | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-5: monitorear y analizar vulnerabilidades, y remediar las legítimas dentro del plazo definido y de acuerdo con una evaluación de riesgo de la organización (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-3: evaluar el riesgo identificando amenazas y vulnerabilidades y determinando la probabilidad y la magnitud del daño (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-2: identificar, informar y corregir fallos del sistema, probar las actualizaciones antes de instalarlas e instalar las relevantes para la seguridad dentro del plazo definido tras su publicación (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-40 Rev.4](https://csrc.nist.gov/pubs/sp/800/40/r4/final) · §3.3: definir escenarios de respuesta (parcheo de rutina, parcheo de emergencia, mitigación de emergencia, activos que no se pueden parchear); §3.6: la importancia relativa de una vulnerabilidad se estima con el puntaje CVSS, la inteligencia sobre explotación y otras métricas (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Excepciones autorizadas con vencimiento | `autorizada y con fecha` | Motor de riesgo contextual | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-5: elaborar un plan de acción e hitos que documente las acciones de remediación previstas para corregir debilidades y reducir o eliminar vulnerabilidades conocidas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-7: responder a los hallazgos de evaluaciones, monitoreo y auditorías de acuerdo con la tolerancia al riesgo; la respuesta incluye mitigar, aceptar con justificación, transferir o evitar (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-40 Rev.4](https://csrc.nist.gov/pubs/sp/800/40/r4/final) · §3.5.5: seguir y monitorear de cerca todas las excepciones a los planes de mantenimiento y revisarlas con regularidad para saber si el plan ya puede aplicarse (contrastada con el texto del documento, leído el 2026-12-26); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · ID.RA-07: los cambios y las excepciones se gestionan, se evalúan por su impacto en el riesgo, se registran y se les da seguimiento (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Cierre solo con retest | `requerido` | Backlog de remediación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-5: monitorear y analizar vulnerabilidades, y remediar las legítimas dentro del plazo definido y de acuerdo con una evaluación de riesgo de la organización (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-2: identificar, informar y corregir fallos del sistema, probar las actualizaciones antes de instalarlas e instalar las relevantes para la seguridad dentro del plazo definido tras su publicación (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-40 Rev.4](https://csrc.nist.gov/pubs/sp/800/40/r4/final) · §2.3.3: la instalación de un parche se puede verificar para comprobar que se instaló y surtió efecto; §2.3.4: monitorear que el parche siga instalado, por ejemplo ante una desinstalación o una restauración desde una copia (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales, tokens, contenido de sesión y valores sensibles` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final) · §5.1.3: evitar registrar datos sensibles innecesarios, como contraseñas; cuando sea posible, configurar el registro para no guardarlos (contrastada con el texto del documento, leído el 2026-12-26); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.AN-06 (N2): los registros de respuesta a incidentes pueden contener información sensible, como datos sobre vulnerabilidades explotadas (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Explotación conocida fija el plazo de emergencia | `emergencia, hasta 7 días` | Motor de riesgo contextual | [CISA, catálogo KEV (preguntas frecuentes)](https://www.cisa.gov/known-exploited-vulnerabilities) · el catálogo incluye una vulnerabilidad con un CVE asignado, evidencia confiable de explotación activa y una acción de remediación clara; CISA recomienda usarlo como entrada del marco de priorización de cada organización (contrastada con el texto del documento, leído el 2026-12-26); [NIST SP 800-40 Rev.4](https://csrc.nist.gov/pubs/sp/800/40/r4/final) · §3.5: el catálogo KEV lista vulnerabilidades particularmente importantes de mitigar; la BOD 22-01 exige a las agencias federales remediar las nuevas en dos semanas, y otras organizaciones pueden adoptarlo de forma voluntaria; §3.5.2: el parcheo de emergencia sigue el mismo método que el de rutina, con un calendario muy acelerado (contrastada con el texto del documento, leído el 2026-12-26); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-5: monitorear y analizar vulnerabilidades, y remediar las legítimas dentro del plazo definido y de acuerdo con una evaluación de riesgo de la organización (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Probabilidad de explotación (EPSS) como entrada | `umbral 0,10 como entrada, nunca como riesgo` | Motor de riesgo contextual | [FIRST, EPSS (preguntas frecuentes)](https://www.first.org/epss/faq) · EPSS estima la probabilidad de que se observe explotación en los próximos 30 días; no es un puntaje de riesgo completo, no mide el daño ni el contexto de la organización; no hay un umbral universal, y 0,10 es una cifra citada con frecuencia que no tiene autoridad especial de EPSS; si hay evidencia directa de explotación, esa evidencia prevalece sobre EPSS (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Frescura de los datos de explotación | `hasta 2 días` | Motor de riesgo contextual | [FIRST, EPSS (preguntas frecuentes)](https://www.first.org/epss/faq) · los puntajes de EPSS se actualizan a diario y producen un valor entre 0 y 1 para cada CVE publicado (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Coincidencia de versión validada | `validada antes de priorizar` | Motor de riesgo contextual | [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · §4.3: los escáneres de vulnerabilidades pueden tener una tasa alta de falsos positivos, y el nivel de riesgo que asignan puede no reflejar el riesgo real de la organización; quien evalúa debe determinar el nivel de riesgo de cada vulnerabilidad y no aceptar sin más el del escáner (contrastada con el texto del documento, leído el 2026-12-26); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · ID.RA-01: las vulnerabilidades de los activos se identifican, se validan y se registran (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Activo sin inventario se trata como expuesto | `expuesto hasta clasificarlo` | Motor de riesgo contextual | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-8: mantener un inventario de componentes que refleje con exactitud el sistema, incluya todos sus componentes y no duplique el conteo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-40 Rev.4](https://csrc.nist.gov/pubs/sp/800/40/r4/final) · §3.2: mantener inventarios actualizados de software y activos, apoyándose en la automatización para descubrir activos nuevos; un inventario completo puede ser imposible, y el objetivo realista es uno casi completo (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Sin dueño ni criticidad: criticidad máxima | `criticidad máxima` | Motor de riesgo contextual | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-2: categorizar el sistema y la información que procesa, documentar el resultado con su justificación y hacer que lo apruebe quien corresponde (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-8: mantener un inventario de componentes que refleje con exactitud el sistema, incluya todos sus componentes y no duplique el conteo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Hallazgo con dueño y plazo | `dueño y plazo obligatorios` | Backlog de remediación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-5: elaborar un plan de acción e hitos que documente las acciones de remediación previstas para corregir debilidades y reducir o eliminar vulnerabilidades conocidas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · ID.RA-06: las respuestas al riesgo se eligen, se priorizan, se planifican, se les da seguimiento y se comunican (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
| Retest por quien no corrigió | `otra persona o el escáner` | Backlog de remediación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: dividir funciones entre personas o roles distintos para reducir el riesgo de abuso de privilegios sin colusión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Respuesta mínima al origen | `código de motivo` | Motor de riesgo contextual | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para corregir, sin revelar información que pueda explotarse, y mostrarlos solo a quien corresponda (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V13 |
| Campos del evento de priorización | `nueve campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría con el contenido definido en AU-3 para los tipos de evento definidos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V14 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

El catálogo OSCAL 5.2.0 (copia local) se leyó el 2026-12-26 para RA-5, RA-3, SI-2, CA-5, RA-7, CM-8, RA-2, AC-5, SI-11, AU-3 y AU-12. Se extrajo el texto de los PDF de NIST SP 800-40 Rev. 4, SP 800-61 Rev. 3, SP 800-92 y SP 800-115 y se leyeron los pasajes citados. Se leyeron las páginas de preguntas frecuentes del catálogo KEV de CISA (cisa.gov) y de EPSS (first.org), y la página de SSVC de CISA. `cisa.gov` y `first.org` son **fuentes no registradas** en `sources.json`: las citas a ellas cuentan como no registradas. Las citas dicen qué texto se leyó y qué no cubre.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Plazos por riesgo | RA-5 pide remediar dentro de un plazo y según el riesgo; SI-2 pide instalar las actualizaciones en un plazo definido; SP 800-40 Rev. 4 §3.3 define escenarios de rutina y de emergencia y §3.6 dice que la importancia relativa se estima con CVSS e inteligencia sobre explotación. **Parcial:** ninguna fuente fija los días de cada prioridad (7, 30 y 90 son del laboratorio) |
| Excepciones autorizadas con vencimiento | CA-5, RA-7, SP 800-40 Rev. 4 §3.5.5 e ID.RA-07 piden seguir, revisar y registrar las excepciones. **Parcial:** ninguna dice que toda excepción lleve fecha límite ni qué controles compensatorios bastan |
| Cierre solo con retest | SP 800-40 Rev. 4 §2.3.3 y §2.3.4 tratan de verificar el despliegue del parche y de monitorear que siga instalado. **Parcial:** no hablan de un retest del hallazgo |
| Datos excluidos del registro | AU-3 dice qué debe contener un registro; SP 800-92 §5.1.3 pide evitar datos sensibles innecesarios; RS.AN-06 (N2) advierte que los registros pueden contener datos sobre vulnerabilidades explotadas. **Parcial:** ninguna enumera credenciales, tokens y contenido de sesión |
| Explotación conocida fija el plazo de emergencia | El catálogo KEV exige un CVE, evidencia confiable de explotación activa y una remediación clara, y CISA recomienda usarlo como entrada; SP 800-40 Rev. 4 §3.5 cuenta que la BOD 22-01 exige dos semanas a las agencias federales. **Hipótesis (valor):** el plazo de 7 días es del laboratorio. La página de CISA remite hoy a la BOD 26-04 (10 de junio de 2026), que no se leyó |
| Probabilidad de explotación (EPSS) como entrada | La documentación de EPSS dice que estima la probabilidad en 30 días, que no es un riesgo completo, que no hay un umbral universal y que 0,10 es una cifra frecuente sin autoridad; y que la evidencia directa de explotación prevalece. **Hipótesis (valor):** el umbral de 0,10 y subir un nivel son del laboratorio |
| Frescura de los datos de explotación | La documentación de EPSS dice que los puntajes se actualizan a diario. **Hipótesis:** el máximo de 2 días y la marca de provisional son del laboratorio |
| Coincidencia de versión validada | SP 800-115 §4.3 advierte de falsos positivos y de que el nivel del escáner puede no reflejar el riesgo real; ID.RA-01 pide validar las vulnerabilidades. **Parcial:** no hablan de la coincidencia de versión en concreto |
| Activo sin inventario se trata como expuesto | CM-8 y SP 800-40 Rev. 4 §3.2 piden un inventario lo más completo posible. **Hipótesis:** ninguna dice cómo tratar un activo fuera del inventario |
| Sin dueño ni criticidad: criticidad máxima | RA-2 y CM-8 tratan de categorizar y de inventariar. **Hipótesis:** ninguna dice qué hacer ante un activo sin criticidad |
| Hallazgo con dueño y plazo | CA-5 pide un plan con acciones e hitos; ID.RA-06 pide planificar y dar seguimiento a las respuestas al riesgo. **Parcial:** el ticket con dueño y plazo obligatorios es la forma del patrón |
| Retest por quien no corrigió | AC-5 pide dividir funciones entre personas o roles. **Hipótesis:** AC-5 no trata del retest |
| Respuesta mínima al origen | SI-11 pide mensajes de error sin información explotable. **Parcial:** no trata de motores de priorización |
| Campos del evento de priorización | AU-3 y AU-12 dicen qué debe contener un registro. **Hipótesis (valor):** los nueve campos son criterio del patrón |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Plazos por riesgo | `según exposición y explotación` | plazos más cortos para lo expuesto o con explotación conocida; la severidad base sola no fija el plazo | Los críticos esperan detrás de los demás y lo explotado queda abierto semanas. | Más prioridades por mantener; un equipo pequeño necesita pocos niveles. Los días de cada prioridad (7, 30 y 90) son del laboratorio. | V01 |
| Excepciones autorizadas con vencimiento | `autorizada y con fecha` | toda excepción tiene dueño, motivo, controles compensatorios y fecha límite; al vencer, el hallazgo se prioriza de nuevo | Una excepción permanente deja la vulnerabilidad abierta sin que nadie la revise. | Renovar excepciones consume tiempo del dueño; se compensa con una revisión por lotes. Qué controles compensatorios bastan lo decide el dueño del riesgo. | V02 |
| Cierre solo con retest | `requerido` | un hallazgo se cierra solo tras un nuevo escaneo o prueba que confirme la corrección | Un hallazgo se marca cerrado sin comprobar y sigue abierto. | Cada cierre espera un reescaneo; los activos que no se escanean seguido tardan en cerrarse. Ninguna fuente exige un retest por hallazgo: SP 800-40 trata de verificar el despliegue del parche. | V03 |
| Datos excluidos del registro | `credenciales, tokens, contenido de sesión y valores sensibles` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens, contenido de sesión ni el detalle técnico de la vulnerabilidad | El registro se convierte en una lista de vulnerabilidades explotables y de secretos. | Menos detalle para investigar; se compensa con referencias al hallazgo. | V04 |
| Explotación conocida fija el plazo de emergencia | `emergencia, hasta 7 días` | una vulnerabilidad con explotación conocida recibe la prioridad más alta y un plazo de emergencia, aunque su severidad base sea baja | Lo que ya explotan los atacantes espera detrás de lo que solo es grave en teoría. | Una lista de explotadas puede ser larga y desbordar la capacidad de parcheo; el plazo de 7 días es del laboratorio y es más estricto que los 14 días de la BOD 22-01 federal. | V05 |
| Probabilidad de explotación (EPSS) como entrada | `umbral 0,10 como entrada, nunca como riesgo` | un EPSS de 0,10 o más sube la prioridad un nivel como entrada; no reemplaza la explotación conocida ni la exposición ni la criticidad | Un EPSS bajo se usa para ignorar una vulnerabilidad expuesta o explotada, o uno alto se toma como riesgo completo. | Un umbral bajo sube demasiados hallazgos y satura la capacidad; EPSS deja ese umbral a cada organización. | V06 |
| Frescura de los datos de explotación | `hasta 2 días` | con datos de explotación de más de 2 días la prioridad se marca provisional y sube un nivel hasta renovar el dato | Se prioriza con un dato de explotación vencido y se subestima lo que cambió ayer. | Una fuente caída marca todo como provisional. El máximo de 2 días es del laboratorio; EPSS solo dice que actualiza a diario. | V07 |
| Coincidencia de versión validada | `validada antes de priorizar` | el analista valida la coincidencia de versión y los controles que la neutralizan antes de asignar la prioridad | Un falso positivo recibe plazo de emergencia y quita tiempo a lo real. | La validación manual no escala a miles de hallazgos; se hace por muestra o solo para lo que sube de prioridad. | V08 |
| Activo sin inventario se trata como expuesto | `expuesto hasta clasificarlo` | un activo que no está en el inventario se trata como expuesto a internet hasta que se clasifique | Un activo desconocido queda con prioridad baja y es justo el que nadie parchea. | Los activos nuevos suben de prioridad hasta clasificarlos; el equipo debe poder clasificar rápido. Ninguna fuente dice cómo tratar un activo fuera del inventario. | V09 |
| Sin dueño ni criticidad: criticidad máxima | `criticidad máxima` | un activo sin criticidad ni dueño recibe la criticidad máxima hasta que se asigne | Un activo sin criticidad queda con prioridad baja por falta de datos. | Sube la carga de trabajo hasta clasificar; incentiva al dueño a clasificar. RA-2 trata de categorizar sistemas, no activos sueltos. | V10 |
| Hallazgo con dueño y plazo | `dueño y plazo obligatorios` | todo hallazgo tiene un dueño y un plazo en el backlog; sin ellos no se crea el ticket | Un hallazgo sin dueño nadie lo corrige y nadie responde por él. | Asignar dueño a activos compartidos exige un acuerdo previo; mientras tanto, el ticket espera. | V11 |
| Retest por quien no corrigió | `otra persona o el escáner` | el cierre lo confirma un verificador distinto del dueño que corrigió, o el escáner | El dueño confirma su propia corrección y un error pasa sin control. | Un equipo pequeño puede no tener otro verificador; el reescaneo automático lo reemplaza. AC-5 trata la separación de funciones en general, no del retest. | V12 |
| Respuesta mínima al origen | `código de motivo` | el origen recibe la decisión y un código de motivo; el detalle va al registro | La respuesta enseña qué regla o qué dato de explotación se usó y cómo evitarlos. | Menos información para quien pide el hallazgo; el analista consulta el registro. | V13 |
| Campos del evento de priorización | `nueve campos` | cada decisión deja un evento con sello de tiempo, correlación, sujeto, decisión, motivo, versión de política, hallazgo, prioridad y referencia del activo | Sin esos campos no se reconstruye por qué un hallazgo tuvo esa prioridad. | Más campos exigen más cuidado para no registrar detalle técnico. AU-3 no fija nueve campos. | V14 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Motor de riesgo contextual | [Parámetros del componente](config.yaml) | [Plazos por riesgo](Validacion.md#v01)<br>[Excepciones autorizadas con vencimiento](Validacion.md#v02)<br>[Explotación conocida fija el plazo de emergencia](Validacion.md#v05)<br>[Probabilidad de explotación (EPSS) como entrada](Validacion.md#v06)<br>[Frescura de los datos de explotación](Validacion.md#v07)<br>[Coincidencia de versión validada](Validacion.md#v08)<br>[Activo sin inventario se trata como expuesto](Validacion.md#v09)<br>[Sin dueño ni criticidad: criticidad máxima](Validacion.md#v10)<br>[Respuesta mínima al origen](Validacion.md#v13) |
| Backlog de remediación | [Parámetros del componente](config.yaml) | [Cierre solo con retest](Validacion.md#v03)<br>[Hallazgo con dueño y plazo](Validacion.md#v11)<br>[Retest por quien no corrigió](Validacion.md#v12) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del evento de priorización](Validacion.md#v14) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_priorizacion_simulada.py`](pruebas/test_priorizacion_simulada.py) | Criterio de V01 a V14 contra un motor de priorización y un backlog simulados en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), con hallazgos, marcas de explotación y activos sintéticos en memoria, y contra variantes defectuosas de `config.yaml`. No hay escáner, inventario, catálogo KEV ni EPSS reales: ninguna prueba consulta un feed, escanea ni actúa sobre un sistema. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1 y datos en memoria
```

## Operación y escenarios de fallo

- Activo sin inventario: se trata como expuesto hasta clasificarlo.
- Parche no disponible: control compensatorio con fecha de revisión (excepción con vencimiento).
- Explotación activa: plazo de emergencia.
- Feed de explotación caído: la prioridad queda provisional y sube un nivel; no se asume que no hay explotación.
- Escáner con muchos falsos positivos: la validación de la versión se hace primero sobre lo que sube de prioridad.
- Verificador no disponible: el hallazgo sigue abierto; no cierra el dueño.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; SP 800-40 Rev. 4, SP 800-61 Rev. 3, SP 800-92 y SP 800-115 con su PDF; CISA KEV y FIRST EPSS con su página (hosts **no registrados** en `sources.json`; se propone registrarlos, ver la nota). OWASP API Security no aplica a este patrón, que no es una API.
- **Modelo de puntaje:** el patrón no adopta CVSS, SSVC ni EPSS como único criterio. La página de SSVC de CISA describe cuatro decisiones (Track, Track*, Attend, Act) a partir de cinco valores (estado de explotación, impacto técnico, automatizable, prevalencia en la misión y bienestar público); no se modeló. La elección es del dueño.
- **Valores:** los de `config.yaml` (7, 30 y 90 días, umbral de 0,10, dato de hasta 2 días) son hipótesis de laboratorio. El de 7 días para lo explotado es más estricto que los 14 días de la BOD 22-01 federal, que es la que cuenta SP 800-40 Rev. 4. Los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real, y ninguna consulta KEV ni EPSS se hace: los datos de explotación son marcas sintéticas. Quedan manuales el escáner y el inventario reales (V01, V09), la aprobación real de excepciones (V02), el reescaneo real (V03), el registro real (V04, V14), la consulta a los catálogos (V05, V06, V07), la validación de la versión contra el activo (V08), la clasificación real de criticidad (V10), el sistema de tickets (V11), que el verificador sea otra persona (V12) y los mensajes reales (V13).
- **Dependencia con gestión de parches y cambios:** el patrón entrega la prioridad y el plazo; el despliegue del parche y la mitigación de emergencia son de otro patrón. Solo se registra.
- **Dependencia con Attack Surface Management (mismo dominio) y con el inventario (dominio 02):** la exposición a internet y el inventario de activos los alimentan esas capacidades. Solo se registra.
- **Citas:** no tuvieron revisión independiente.
- **Categorías STRIDE de proceso:** varias filas (F02, F05, F06, F07) describen datos faltantes, decisiones de proceso o excepciones sin plazo, no manipulación en sentido estricto; se mantienen con la etiqueta T o E porque cada una tiene mitigación, parámetro y caso, y se declaran aquí como riesgos de proceso (revisión v1, punto 8).
- **Integridad del registro:** el patrón no modela un registro de solo anexar ni la autenticidad del origen de KEV y EPSS (no consulta ningún feed real). Es una decisión de alcance: el almacén del registro es del patrón de SIEM (dominio 02) y no se encontró en ADR-003 una exigencia para este patrón (revisión v1, punto 5).
- **Fuentes no registradas y BOD 26-04:** `www.cisa.gov` y `www.first.org` siguen sin registrar en `sources.json`, decisión del usuario (ADR-006 punto 3). La BOD 26-04 no se pudo leer (la página de CISA devolvió 403 al intentarlo); los valores de 7 y 14 días siguen como hipótesis de laboratorio y no se atribuyen a ella.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.

## Adopción

1. Validar la coincidencia de versión de los hallazgos que suben de prioridad.
2. Definir plazos por riesgo (exposición, explotación, criticidad) y sus días.
3. Incorporar la explotación conocida como prioridad de emergencia y EPSS como entrada con un umbral propio, y registrar la fecha del dato.
4. Tratar como peor caso los activos sin inventario o sin criticidad.
5. Exigir dueño y plazo en cada ticket, y fecha y compensación en cada excepción.
6. Exigir un retest de un verificador distinto del dueño para cerrar.
7. Guardar una decisión por evento, con los nueve campos y sin detalle técnico.
8. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): RA-5, RA-3, SI-2, CA-5, RA-7, CM-8, RA-2, AC-5, SI-11, AU-3 y AU-12. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-26; la página de csrc.nist.gov no se leyó.
- [NIST SP 800-40 Rev. 4](https://csrc.nist.gov/pubs/sp/800/40/r4/final): §2.3.3, §2.3.4, §3.2, §3.3, §3.5, §3.5.2, §3.5.5 y §3.6. Se leyeron los pasajes citados del PDF el 2026-12-26.
- [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final): ID.RA-01, ID.RA-06, ID.RA-07 y RS.AN-06. Se leyeron los pasajes citados del PDF el 2026-12-26.
- [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final): §5.1.3. Se leyó el pasaje citado del PDF el 2026-12-26; el estado vigente de esta publicación de 2006 no se verificó.
- [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final): §4.3. Se leyó el pasaje citado del PDF el 2026-12-26.
- [CISA, catálogo de vulnerabilidades explotadas conocidas (preguntas frecuentes)](https://www.cisa.gov/known-exploited-vulnerabilities) y [CISA, SSVC](https://www.cisa.gov/stakeholder-specific-vulnerability-categorization-ssvc): se leyeron las páginas el 2026-12-26. **Fuente no registrada** (`cisa.gov`).
- [FIRST, EPSS (preguntas frecuentes)](https://www.first.org/epss/faq): se leyó la página el 2026-12-26. **Fuente no registrada** (`first.org`).
- [OSA SP-038 Vulnerability Management and Patching](../../../../osa/patterns/sp-038.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-038/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta local. Es el patrón de OSA equivalente en tema, pero más amplio (descubrimiento de activos, ciclo de parcheo, métricas). Sus controles críticos RA-05, SI-02, RA-03, CM-08, CM-03 y CA-07 coinciden con los de este patrón (RA-5, SI-2, RA-3, CM-8); no cubre CA-5 ni RA-7. Su amenaza T-VM-001 (explotación de una vulnerabilidad conocida sin parche en un sistema expuesto) y T-VM-009 (activos fuera del alcance de la gestión de vulnerabilidades) coinciden con los casos V01, V05 y V09.
- Los demás valores (7, 30 y 90 días, 0,10, 2 días, los nueve campos) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
