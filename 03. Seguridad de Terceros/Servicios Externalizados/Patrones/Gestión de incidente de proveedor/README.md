# Gestión de incidente de proveedor

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. El proveedor es un tercero fuera del límite de confianza y su aviso de incidente es un mensaje entrante no confiable: se recibe por un canal contractual autenticado con una firma vigente, se deduplica por proveedor y evento sin rebajar la severidad, se marca si llega fuera del plazo del contrato, se escala con un plazo de acuse y tiene un contacto alternativo verificado.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-23, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Canal contractual autenticado, deduplicación por evento, plazos de SLA, contacto alternativo y correlación con el SOC |
| Alcance ampliado (versión 0.2) | Firma del aviso y su antigüedad máxima, plazo contractual de aviso del proveedor, plazo de acuse y escalamiento del ticket, verificación, revisión y alta del contacto alternativo, severidad de los avisos repetidos, respuesta mínima al proveedor, ocho campos del evento y acceso al detalle del aviso |
| Fuera de alcance | Respuesta a incidentes internos |
| Fuera de alcance ampliado (versión 0.2) | La declaración y la coordinación del incidente (dominio 12), la notificación a autoridades y clientes, las cláusulas del contrato y el aviso de cambio de subencargados (patrón «Requisitos de seguridad en contratación» y dominio 13) y los sistemas reales de tickets, de firmas y de telefonía |

## Aplicabilidad

**Úsalo cuando:** un proveedor tiene un incidente que puede afectar a la organización, y la notificación puede llegar tarde, duplicada o no llegar.

**No lo uses (o adáptalo) cuando:** el servicio no tiene impacto sobre datos ni procesos.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un proveedor SaaS sufre una brecha. Avisa por correo a una persona que ya no trabaja en la organización. El mismo aviso llega tres veces por distintos canales y nadie lo asocia. Pasan cinco días hasta que alguien nota el impacto.

**La idea.** El proveedor, un tercero fuera del límite de confianza, notifica por un webhook firmado o por el canal del contrato. El gestor comprueba el canal, la firma y su antigüedad, asocia los avisos repetidos por proveedor y evento sin rebajar la severidad, y marca el aviso que llega fuera del plazo del contrato. Escala al SOC con un plazo de acuse y sube al dueño de negocio si nadie lo acusa; si el canal primario no responde, acepta un contacto alternativo registrado, vigente y confirmado por devolución de llamada. Al proveedor le responde lo mínimo y cada decisión deja un evento sin credenciales ni tokens.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El proveedor notifica**

La notificación llega por el canal del contrato con firma y se autentica; si el canal primario falla se usa el contacto alternativo, verificado.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph PRV["Proveedor SaaS (tercero)<br/>&nbsp;"]
  A["👤 Proveedor SaaS<br/>notifica el evento"]
  ALT[/"☎ Contacto alternativo del proveedor"/]
 end
 subgraph GES["Gestor del servicio<br/>&nbsp;"]
  B["🛡 Gestor del servicio<br/>autenticidad, duplicado, plazo"]
  AUT{{"🔐 Canal contractual autenticado"}}
 end
 A -->|"F05 · webhook o canal contractual firmado 🔒"| AUT
 ALT -.->|"F07 · aviso por contacto alternativo 🔒"| B
 style PRV fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style GES fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Proveedor SaaS → Canal contractual autenticado | Notificación autenticada | event_id, vendor_id, severity, detected_at, firma | 🔒 confidencial | Se verifica la firma con la clave registrada del proveedor y su antigüedad; sin firma válida y reciente se rechaza. |
| F07 | Contacto alternativo del proveedor → Gestor del servicio | Canal alternativo | contacto_ref, event_id, severity, confirmación | 🔒 confidencial | Se acepta de un contacto registrado, vigente y confirmado por devolución de llamada. |

**2. El gestor valida y deduplica**

Comprueba proveedor, canal, firma, plazo contractual y duplicados, asocia avisos repetidos al mismo evento y responde al proveedor lo mínimo.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph PRV["Proveedor SaaS (tercero)<br/>&nbsp;"]
  A["👤 Proveedor SaaS<br/>notifica el evento"]
 end
 subgraph GES["Gestor del servicio<br/>&nbsp;"]
  B["🛡 Gestor del servicio<br/>autenticidad, duplicado, plazo"]
  AUT{{"🔐 Canal contractual autenticado"}}
  DED{{"🔁 Deduplicación por proveedor y event_id"}}
 end
 AUT -->|"F01 · notificación del proveedor 🔒"| B
 B -->|"F06 · asociar avisos repetidos"| DED
 B -->|"F03 · resultado"| A
 B -->|"F09 · pedido de ampliación"| A
 style PRV fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style GES fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Canal contractual autenticado → Gestor del servicio | Webhook HTTPS autenticado o canal contractual | event_id, vendor_id, service_id, severity, detected_at, received_at | 🔒 confidencial | El gestor comprueba proveedor, canal, duplicado y plazo contractual; lo que llega por otro canal queda como no verificado. |
| F06 | Gestor del servicio → Deduplicación por proveedor y event_id | Proceso interno | vendor_id, event_id, severity | 🔒 interno | El mismo evento del mismo proveedor no genera incidentes nuevos y una repetición no rebaja la severidad. |
| F03 | Gestor del servicio → Proveedor SaaS | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F09 | Gestor del servicio → Proveedor SaaS | Pedido por el canal contractual | correlation_id, decisión, reason_code | 🔒 interno | El pedido pide lo que falta con un código y no cuenta lo que la organización ya sabe. |

**3. Se escala con plazo contractual**

El SOC acusa y correlaciona y el dueño de negocio valida el impacto; si nadie acusa a tiempo, sube.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph GES["Gestor del servicio<br/>&nbsp;"]
  B["🛡 Gestor del servicio<br/>autenticidad, duplicado, plazo"]
 end
 subgraph RES["Respuesta<br/>&nbsp;"]
  C[("⚙ SOC y dueño de negocio<br/>correlación y plazo")]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄 Registro protegido")]
 end
 B -->|"F02 · escalamiento 🔒"| C
 C -->|"F08 · acuse y validación de impacto"| B
 B -.->|"F04 · decisión y correlación"| L
 style GES fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style RES fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Gestor del servicio → SOC y dueño de negocio | Ticket de escalamiento | incident_id, event_ref, severity, owner, due_at | 🔒 confidencial | El SOC correlaciona y el dueño valida el impacto; el ticket lleva un plazo de acuse y el detalle lo leen solo ellos. |
| F08 | SOC y dueño de negocio → Gestor del servicio | Acuse del ticket | incident_id, actor_ref, ack_at | 🔒 interno | El acuse lleva a quien lo da y cuándo; sin responsable no se acepta. |
| F04 | Gestor del servicio → Registro protegido | Canal de auditoría aprobado | timestamp, correlation_id, subject_ref, decisión, reason_code, policy_version, operation, object_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |

**4. Se mantienen los contactos**

El dueño del servicio da de alta y revisa los contactos alternativos del proveedor.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph GES["Gestor del servicio<br/>&nbsp;"]
  CON[("📇 Registro de contactos del proveedor")]
 end
 subgraph RES["Respuesta<br/>&nbsp;"]
  C[("⚙ SOC y dueño de negocio<br/>correlación y plazo")]
 end
 C -->|"F10 · alta y revisión de contactos"| CON
 style GES fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style RES fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F10 | SOC y dueño de negocio → Registro de contactos del proveedor | Alta del contacto alternativo | contacto_ref, vendor_id, actor_ref, revisado_dia | 🔒 interno | Solo el dueño del servicio da de alta o cambia un contacto, y cada contacto se revisa dentro del plazo. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟨 Gobierno y decisión · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Proveedor SaaS<br/>notifica el evento
 participant n_ALT as ☎ Contacto alternativo del proveedor
 participant n_B as 🛡 Gestor del servicio<br/>autenticidad, duplicado, plazo
 participant n_AUT as 🔐 Canal contractual autenticado
 participant n_DED as 🔁 Deduplicación por proveedor y event_id
 participant n_CON as 📇 Registro de contactos del proveedor
 participant n_C as ⚙ SOC y dueño de negocio<br/>correlación y plazo
 participant n_L as 🗄 Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_AUT: 1. El proveedor notifica
 n_A->>n_AUT: F05 · webhook o canal contractual firmado 🔒
 n_ALT-->>n_B: F07 · aviso por contacto alternativo 🔒
 end
 rect rgb(236,253,245)
 Note over n_A,n_DED: 2. El gestor valida y deduplica
 n_AUT->>n_B: F01 · notificación del proveedor 🔒
 n_B->>n_DED: F06 · asociar avisos repetidos
 n_B->>n_A: F03 · resultado
 n_B->>n_A: F09 · pedido de ampliación
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se escala con plazo contractual
 n_B->>n_C: F02 · escalamiento 🔒
 n_C->>n_B: F08 · acuse y validación de impacto
 n_B-->>n_L: F04 · decisión y correlación
 end
 rect rgb(245,243,255)
 Note over n_CON,n_C: 4. Se mantienen los contactos
 n_C->>n_CON: F10 · alta y revisión de contactos
 end
```
<!-- /atlas:secuencia -->

## El recorrido de un aviso

El proveedor firma el aviso y lo envía por el canal del contrato (F05). El gestor comprueba el canal, la firma y su antigüedad. Lo que llega por otro canal queda como no verificado y no abre un incidente; se confirma por el contacto registrado (F01). El gestor guarda cuándo detectó el proveedor el incidente y cuándo llegó el aviso: si superó el plazo del contrato, el aviso se acepta, se marca y se escala igual. Los avisos repetidos del mismo proveedor y evento se asocian a un incidente, y una repetición con menor severidad no baja la del incidente (F06). El proveedor recibe un identificador, la decisión y un código de motivo (F03); si falta información, la pide con otro código y sin contar lo que la organización sabe (F09).

El aviso abre un ticket con plazo de acuse para el SOC y el dueño de negocio, y solo ellos leen el detalle (F02). Quien acusa deja su nombre y la hora (F08); si nadie acusa a tiempo, el ticket sube al dueño de negocio. Si el canal primario falla, el aviso llega por un contacto alternativo (F07): se acepta de un contacto registrado, revisado dentro de 90 días y confirmado con una devolución de llamada al dato registrado. El dueño del servicio da de alta y revisa esos contactos (F10). Cada decisión deja un evento sin credenciales ni tokens (F04).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Recibir"]
  direction TB
  sp1[" "]:::sep
  c1_1["Canal de notificación contractual"]:::ctl
  c1_2["Firma del aviso"]:::ctl
  c1_3["Antigüedad máxima de la firma"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3
 end
 subgraph S2["2 · Deduplicar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Clave de deduplicación"]:::ctl
  c2_2["Severidad en avisos repetidos"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Escalar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Plazo contractual de aviso del proveedor"]:::ctl
  c3_2["Plazo de escalamiento al SOC"]:::ctl
  c3_3["Acceso al detalle del aviso"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
 end
 subgraph S4["4 · Contacto alternativo"]
  direction TB
  sp4[" "]:::sep
  c4_1["Contacto alternativo obligatorio"]:::ctl
  c4_2["Verificación del contacto alternativo"]:::ctl
  c4_3["Revisión del contacto alternativo"]:::ctl
  c4_4["Alta de contactos alternativos"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3 ~~~ c4_4
 end
 subgraph S5["5 · Registrar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Respuesta mínima al proveedor"]:::ctl
  c5_2["Campos del registro del aviso"]:::ctl
  c5_3["Datos excluidos del registro"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un tercero falsifica una notificación del proveedor"]:::amen
  g1_2["Se reenvía un aviso firmado antiguo"]:::amen
  g1_3["La misma notificación llega varias veces"]:::amen
  g1_4["Un aviso repetido rebaja la severidad"]:::amen
  g1_5["El canal primario del proveedor no responde"]:::amen
  g1_6["Alguien se hace pasar por el contacto alternativo"]:::amen
  g1_7["No se sabe cuándo se avisó"]:::amen
  g1_8["El aviso queda sin atender"]:::amen
  g1_9["Un rol sin necesidad lee el detalle del aviso"]:::amen
  g1_10["El registro guarda credenciales o tokens"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-161, CSF 2.0, DORA, NIS2, EBA y OSA con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SR-8"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · IR-6(3)"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · IR-4"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · IR-4(10)"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · IR-5"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · IR-8"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · IA-9"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · SC-8"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · SA-9"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_14["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_15["NIST SP 800-161 Rev.1 · guía C-SCRM de IR-6(3), IR-5, IA-9, AU-3"]:::fund
  g2_16["NIST CSF 2.0 · GV.SC-08 y RS.MA"]:::fund
  g2_17["DORA · artículos 17, 18 y 30"]:::fund
  g2_18["NIS2 · artículo 23"]:::fund
  g2_19["EBA GL/2019/02 · apartado 75"]:::fund
  g2_20["OSA SP-042 y SP-036"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14 ~~~ g2_15 ~~~ g2_16 ~~~ g2_17 ~~~ g2_18 ~~~ g2_19 ~~~ g2_20
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_15 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_16 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_17 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_18 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_19 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_20 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Recibir** — _¿Es auténtico y reciente?_<br>Si falla: avisos falsos o repetidos.
- **2 · Deduplicar** — _¿Ya lo teníamos y con qué severidad?_<br>Si falla: duplicación o severidad rebajada.
- **3 · Escalar** — _¿Cuánto tiempo hay y quién lo ve?_<br>Si falla: plazos perdidos o detalle expuesto.
- **4 · Contacto alternativo** — _¿Hay otro camino verificado?_<br>Si falla: sin canal o con un contacto falso.
- **5 · Registrar** — _¿Cuándo avisaron y qué se decidió?_<br>Si falla: sin trazabilidad o con secretos en el registro.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Recibir | Canal de notificación contractual | [Validacion.md#v01](Validacion.md#v01) |
|  | Firma del aviso | [Validacion.md#v05](Validacion.md#v05) |
|  | Antigüedad máxima de la firma | [Validacion.md#v06](Validacion.md#v06) |
| 2 · Deduplicar | Clave de deduplicación | [Validacion.md#v02](Validacion.md#v02) |
|  | Severidad en avisos repetidos | [Validacion.md#v14](Validacion.md#v14) |
| 3 · Escalar | Plazo contractual de aviso del proveedor | [Validacion.md#v07](Validacion.md#v07) |
|  | Plazo de escalamiento al SOC | [Validacion.md#v08](Validacion.md#v08) |
|  | Acceso al detalle del aviso | [Validacion.md#v13](Validacion.md#v13) |
| 4 · Contacto alternativo | Contacto alternativo obligatorio | [Validacion.md#v03](Validacion.md#v03) |
|  | Verificación del contacto alternativo | [Validacion.md#v09](Validacion.md#v09) |
|  | Revisión del contacto alternativo | [Validacion.md#v10](Validacion.md#v10) |
|  | Alta de contactos alternativos | [Validacion.md#v15](Validacion.md#v15) |
| 5 · Registrar | Respuesta mínima al proveedor | [Validacion.md#v11](Validacion.md#v11) |
|  | Campos del registro del aviso | [Validacion.md#v12](Validacion.md#v12) |
|  | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Un tercero falsifica una notificación del proveedor](Validacion.md#v01) · [Se reenvía un aviso firmado antiguo](Validacion.md#v06) · [La misma notificación llega varias veces](Validacion.md#v02) · [Un aviso repetido rebaja la severidad](Validacion.md#v14) · [El canal primario del proveedor no responde](Validacion.md#v03) · [Alguien se hace pasar por el contacto alternativo](Validacion.md#v09) · [No se sabe cuándo se avisó](Validacion.md#v07) · [El aviso queda sin atender](Validacion.md#v08) · [Un rol sin necesidad lee el detalle del aviso](Validacion.md#v13) · [El registro guarda credenciales o tokens](Validacion.md#v04)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-161, CSF 2.0, DORA, NIS2, EBA y OSA con su texto):** [NIST SP 800-53 Rev.5 · SR-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-6(3)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-4(10)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-161 Rev.1 · guía C-SCRM de IR-6(3), IR-5, IA-9, AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST CSF 2.0 · GV.SC-08 y RS.MA](README.md#estándares-y-fundamentos-técnicos) · [DORA · artículos 17, 18 y 30](README.md#estándares-y-fundamentos-técnicos) · [NIS2 · artículo 23](README.md#estándares-y-fundamentos-técnicos) · [EBA GL/2019/02 · apartado 75](README.md#estándares-y-fundamentos-técnicos) · [OSA SP-042 y SP-036](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | S · Suplantación | Alguien se hace pasar por el proveedor con una firma que no es la registrada | Verificar la firma con la clave registrada del proveedor | Firma del aviso | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F05 | S · Suplantación | Se reenvía un aviso firmado antiguo como si fuera nuevo | Aceptar la firma solo dentro de una ventana corta | Antigüedad máxima de la firma | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Un tercero falsifica una notificación del proveedor | Canal contractual autenticado; lo que llega por otro canal se trata como no verificado | Canal de notificación contractual | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | D · Denegación de servicio | La misma notificación llega varias veces | Deduplicación por proveedor y event_id | Clave de deduplicación | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | R · Repudio | El proveedor afirma que avisó a tiempo y no hay registro de cuándo detectó el incidente ni de cuándo se recibió el aviso | Registrar cuándo se detectó y cuándo se recibió, y marcar el aviso fuera de plazo sin descartarlo | Plazo contractual de aviso del proveedor | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F06 | D · Denegación de servicio | El event_id de un proveedor coincide con el de otro y su aviso se descarta como repetido | La clave incluye al proveedor | Clave de deduplicación | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F06 | T · Manipulación | Un aviso repetido con una severidad menor rebaja el incidente | Se conserva la severidad mayor; la rebaja la decide el SOC | Severidad en avisos repetidos | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F07 | S · Suplantación | Alguien se hace pasar por el contacto alternativo del proveedor | Contacto registrado y confirmado por devolución de llamada al dato registrado | Verificación del contacto alternativo | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F07 | D · Denegación de servicio | El canal primario del proveedor no responde y no hay otro camino | Contacto alternativo registrado antes de habilitar el servicio | Contacto alternativo obligatorio | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | El aviso queda sin atender y vence el plazo sin que nadie lo note | Plazo de acuse en el ticket; vencido, sube al dueño de negocio | Plazo de escalamiento al SOC | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F02 | I · Divulgación de información | Un rol sin necesidad lee el detalle del aviso del proveedor | Detalle solo para el SOC y el dueño del servicio | Acceso al detalle del aviso | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F08 | R · Repudio | Nadie acusa el ticket y no se sabe quién tomó el aviso ni cuándo | Acuse con responsable y hora | Plazo de escalamiento al SOC | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela al proveedor por qué falló la validación o qué sabe la organización | Respuesta mínima; el motivo detallado queda solo en el registro | Respuesta mínima al proveedor | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F09 | I · Divulgación de información | El pedido de ampliación revela al proveedor qué sabe la organización del incidente o de sus sistemas | Pedido mínimo con identificador y código de motivo | Respuesta mínima al proveedor | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó sobre un aviso y por qué | Evento correlacionado por decisión, con los ocho campos | Campos del registro del aviso | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F10 | S · Suplantación | Un contacto desactualizado se acepta como si siguiera siendo del proveedor | Revisión periódica; un contacto vencido no se da por verificado | Revisión del contacto alternativo | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F10 | E · Elevación de privilegios | Quien no es dueño del servicio da de alta o cambia el contacto alternativo | Alta solo por el dueño del servicio, con registro de quién lo hizo | Alta de contactos alternativos | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio.** Se analizan los diez flujos. Cruzan el límite de confianza del proveedor, un tercero fuera del control de la organización, F05, F01, F07, F03 y F09. Llevan el detalle de un incidente del proveedor, que es confidencial, F05, F01, F07 y F02. Tocan la identidad o la decisión de personas F07, F08 y F10, y F10 es administrativo. F04 es el registro. F06 va dentro de la zona del gestor y se analiza porque es donde un aviso entrante se asocia a otro o se descarta como repetido y donde se decide la severidad. Ningún flujo va como `sin_stride`.

**Etiquetas STRIDE.** Las dos filas de F05 sobre la firma ajena y sobre el aviso firmado antiguo se etiquetan como suplantación: se presenta como del proveedor un mensaje que no es el original o que ya no es reciente. La fila de F06 sobre la severidad se etiqueta como manipulación: el contenido de un aviso repetido cambia el estado de un incidente. La fila de F10 sobre el contacto desactualizado se etiqueta como suplantación: se acepta como del proveedor a quien ya no lo es.

**Filas reasignadas y nuevas.** La fila de F02 «El canal primario del proveedor no responde» (V03) pasó a F07, el flujo del contacto alternativo, que es donde el canal primario ya falló; en F02 queda el aviso sin atender (V08). La fila de F02 «No se sabe cuándo se avisó» citaba «Clave de deduplicación» (V02), que no la sostiene: pasó a F01 como repudio sobre el plazo del proveedor y cita «Plazo contractual de aviso del proveedor» (V07). La fila de F03 citaba «Datos excluidos del registro» (V04) para una respuesta con detalle y ahora cita «Respuesta mínima al proveedor» (V11). La fila de F04 «No se puede demostrar qué decisión se tomó» citaba V04 y ahora cita «Campos del registro del aviso» (V12); V04 conserva las credenciales y los tokens. Las filas de F01 sobre la falsificación (V01) y los avisos repetidos (V02) se conservan. Son nuevas las filas de F05, F06, F07 sobre la identidad, F02 sobre el detalle, F08, F09 y F10.

### Flujos sin análisis STRIDE

Ninguno: los diez flujos tienen filas STRIDE. **Riesgo residual del modelo:** F06 y F08 dependen de decisiones del SOC (rebajar una severidad, acusar a tiempo) que ningún caso prueba con personas reales, y F07 depende de que la devolución de llamada se haga de verdad al dato registrado.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Proveedor SaaS → Canal contractual autenticado | Notificación autenticada | event_id, vendor_id, severity, detected_at, firma | 🔒 confidencial | Se verifica la firma con la clave registrada del proveedor y su antigüedad; sin firma válida y reciente se rechaza. |
| F01 | Canal contractual autenticado → Gestor del servicio | Webhook HTTPS autenticado o canal contractual | event_id, vendor_id, service_id, severity, detected_at, received_at | 🔒 confidencial | El gestor comprueba proveedor, canal, duplicado y plazo contractual; lo que llega por otro canal queda como no verificado. |
| F06 | Gestor del servicio → Deduplicación por proveedor y event_id | Proceso interno | vendor_id, event_id, severity | 🔒 interno | El mismo evento del mismo proveedor no genera incidentes nuevos y una repetición no rebaja la severidad. |
| F07 | Contacto alternativo del proveedor → Gestor del servicio | Canal alternativo | contacto_ref, event_id, severity, confirmación | 🔒 confidencial | Se acepta de un contacto registrado, vigente y confirmado por devolución de llamada. |
| F02 | Gestor del servicio → SOC y dueño de negocio | Ticket de escalamiento | incident_id, event_ref, severity, owner, due_at | 🔒 confidencial | El SOC correlaciona y el dueño valida el impacto; el ticket lleva un plazo de acuse y el detalle lo leen solo ellos. |
| F08 | SOC y dueño de negocio → Gestor del servicio | Acuse del ticket | incident_id, actor_ref, ack_at | 🔒 interno | El acuse lleva a quien lo da y cuándo; sin responsable no se acepta. |
| F03 | Gestor del servicio → Proveedor SaaS | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F09 | Gestor del servicio → Proveedor SaaS | Pedido por el canal contractual | correlation_id, decisión, reason_code | 🔒 interno | El pedido pide lo que falta con un código y no cuenta lo que la organización ya sabe. |
| F04 | Gestor del servicio → Registro protegido | Canal de auditoría aprobado | timestamp, correlation_id, subject_ref, decisión, reason_code, policy_version, operation, object_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F10 | SOC y dueño de negocio → Registro de contactos del proveedor | Alta del contacto alternativo | contacto_ref, vendor_id, actor_ref, revisado_dia | 🔒 interno | Solo el dueño del servicio da de alta o cambia un contacto, y cada contacto se revisa dentro del plazo. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"event_id": "EV-01", "vendor_id": "V-01", "service_id": "S-01", "severity": "alta", "detected_at": "2030-01-01T00:00:00Z", "received_at": "2030-01-01T10:00:00Z", "incident_id": "INC-01", "owner": "<rol>", "due_at": "2030-01-01T11:00:00Z", "contact_ref": "C-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos (300 segundos de antigüedad máxima de la firma, 24 horas de plazo de aviso del proveedor, 60 minutos de escalamiento al SOC, 90 días de revisión de un contacto y los topes de 900 segundos, 72 horas, 240 minutos y 180 días que usan las pruebas) son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Canal de notificación contractual | `contractual autenticado` | Gestor del servicio | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-8: establecer acuerdos y procedimientos con las entidades de la cadena de suministro para la notificación; la guía dice que la notificación temprana de compromisos reales o posibles es esencial para responder. Cobertura parcial: no dice por qué canal llega el aviso ni cómo se autentica (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-161 Rev.1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) · IR-6(3) (guía C-SCRM): las comunicaciones de información de incidentes entre la organización y los proveedores, y a la inversa, requieren protección; la organización debería asegurar que los datos del reporte estén protegidos en la transmisión y los reciban solo personas aprobadas. Cobertura parcial: no fija el canal (contrastada con el texto del PDF de SP 800-161 Rev. 1 Upd. 1, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [NIST CSF 2.0](https://www.nist.gov/cyberframework) · GV.SC-08: los proveedores y otros terceros relevantes se incluyen en la planificación, la respuesta y la recuperación ante incidentes. Cobertura parcial: no trata del canal (contrastada con el texto de NIST CSWP 29, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [DORA (Reglamento (UE) 2022/2554)](https://eur-lex.europa.eu/eli/reg/2022/2554/oj) · Artículo 30, apartado 3, letra b: para servicios que sustentan funciones esenciales o importantes, el contrato incluye plazos de notificación y obligaciones de información del proveedor a la entidad. Cobertura parcial: no trata de la autenticación del canal (contrastada con el texto en español, leído el 2026-12-23 en EUR-Lex; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json; aplica a entidades financieras) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Clave de deduplicación | `vendor_id y event_id` | Gestor del servicio | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-5: rastrear y documentar los incidentes; la guía dice que la información de incidentes puede venir de varias fuentes, entre ellas los socios de la cadena de suministro. Cobertura parcial: no habla de deduplicar ni de la clave (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: contar con una capacidad de tratamiento de incidentes coherente con el plan de respuesta, con rigor y alcance comparables y predecibles en la organización. Cobertura parcial: no habla de avisos repetidos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST CSF 2.0](https://www.nist.gov/cyberframework) · RS.MA-02: los reportes de incidentes se clasifican y se validan. Cobertura parcial: no trata de la deduplicación ni de qué clave identifica un evento (contrastada con el texto de NIST CSWP 29, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V02 |
| Contacto alternativo obligatorio | `requerido` | Registro de contactos | [NIST SP 800-161 Rev.1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) · IR-6(3) (guía C-SCRM): cualquier escalamiento o excepción de este reporte debería definirse con claridad en el acuerdo. Cobertura parcial: no exige un contacto alternativo (contrastada con el texto del PDF de SP 800-161 Rev. 1 Upd. 1, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-8: establecer acuerdos y procedimientos de notificación con las entidades de la cadena de suministro. Cobertura parcial: no pide un segundo canal (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OSA SP-042 Third Party Risk Management](https://www.opensecurityarchitecture.org/patterns/sp-042/) · T-42-007, notificación tardía de incidentes: el proveedor sufre un incidente y retrasa el aviso más allá de los plazos regulatorios (IR-06, IR-08, SA-09). Cobertura parcial: no menciona un contacto alternativo (contrastada con la tarjeta local osa/patterns/sp-042.md, licencia CC BY-SA 4.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros de auditoría establecen qué tipo de evento ocurrió, cuándo, dónde, su origen, su resultado y la identidad de los sujetos u objetos asociados; la guía pide considerar los riesgos de privacidad que puede revelar el registro. Cobertura parcial: dice qué debe contener un registro, no qué excluir (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-161 Rev.1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) · AU-3 (guía C-SCRM): los registros de un evento de la cadena de suministro deberían manejarse de forma segura, preservando la integridad de los hallazgos y la confidencialidad de la información del registro y de sus fuentes (contrastada con el texto del PDF de SP 800-161 Rev. 1 Upd. 1, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Firma del aviso | `verificada con la clave registrada del proveedor` | Gestor del servicio | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-9: identificar y autenticar de forma única a dispositivos, usuarios u otros servicios antes de establecer comunicaciones; la guía menciona las firmas electrónicas como forma de indicar el origen de los servicios. Cobertura parcial: no habla de avisos de incidentes ni de claves de proveedores (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-8: proteger la confidencialidad o la integridad de la información transmitida, según se defina. Cobertura parcial: no dice cómo se prueba el origen de un aviso (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-161 Rev.1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) · IA-9 (guía C-SCRM): la organización debería asegurar que la identificación y la autenticación se definan y gestionen para el acceso a servicios a lo largo de la cadena de suministro y saber qué servicios compra y a quién (contrastada con el texto del PDF de SP 800-161 Rev. 1 Upd. 1, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Antigüedad máxima de la firma | `300 segundos; tope 900` | Gestor del servicio | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-8: proteger la confidencialidad o la integridad de la información transmitida. Cobertura parcial: no habla de repetición de mensajes ni de ventanas de aceptación; los 300 segundos y el tope de 900 son del laboratorio (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Plazo contractual de aviso del proveedor | `24 horas; tope 72` | Gestor del servicio | [DORA (Reglamento (UE) 2022/2554)](https://eur-lex.europa.eu/eli/reg/2022/2554/oj) · Artículo 30, apartado 3, letra b: para servicios que sustentan funciones esenciales o importantes, el contrato incluye plazos de notificación del proveedor a la entidad. Cobertura parcial: obliga a pactar plazos, no fija su duración; las 24 horas y el tope de 72 son del laboratorio (contrastada con el texto en español, leído el 2026-12-23 en EUR-Lex; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json; aplica a entidades financieras); [EBA GL/2019/02 (externalización)](https://www.eba.europa.eu/regulation-and-policy/internal-governance/guidelines-on-outsourcing-arrangements) · Apartado 75, letra j: el acuerdo de externalización de funciones críticas o importantes debería fijar como mínimo las obligaciones de información del proveedor, incluida la comunicación de cualquier hecho que pueda afectar de forma material su capacidad de prestar la función según los niveles de servicio. Cobertura parcial: no fija un plazo (contrastada con el texto del informe final en PDF, leído el 2026-12-23; fuente no registrada: eba.europa.eu no figura en sources.json; aplica a entidades de crédito y de pago); [NIS2 (Directiva (UE) 2022/2555)](https://eur-lex.europa.eu/eli/dir/2022/2555/oj) · Artículo 23, apartado 4, letras a y b: la entidad envía una alerta temprana en 24 horas y una notificación del incidente en 72 horas desde que tuvo constancia del incidente significativo. Cobertura parcial: es la obligación de la entidad ante su CSIRT, no del proveedor ante la entidad; el aviso tardío del proveedor consume ese plazo (contrastada con el texto en español, leído el 2026-12-23 en EUR-Lex; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json; aplica a entidades esenciales e importantes); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-8: la guía dice que la notificación temprana de compromisos es esencial para responder. Cobertura parcial: no fija un plazo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-9: definir y documentar la supervisión de la organización y los roles y responsabilidades de usuario respecto de los servicios externos, y monitorear de forma continua el cumplimiento de los controles por el proveedor. Cobertura parcial: no habla de plazos de aviso (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Plazo de escalamiento al SOC | `60 minutos; tope 240` | SOC y dueño de negocio | [NIST CSF 2.0](https://www.nist.gov/cyberframework) · RS.MA-04: los incidentes se escalan o se elevan según se necesite; RS.MA-02: los reportes se clasifican y se validan. Cobertura parcial: no fija un plazo; los 60 minutos y el tope de 240 son del laboratorio (contrastada con el texto de NIST CSWP 29, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [DORA (Reglamento (UE) 2022/2554)](https://eur-lex.europa.eu/eli/reg/2022/2554/oj) · Artículo 17, apartado 3, letras c y d: el proceso de gestión de incidentes asigna funciones y responsabilidades según el tipo de incidente y prevé los procedimientos internos de traslado a la instancia superior. Cobertura parcial: no fija plazos de escalamiento (contrastada con el texto en español, leído el 2026-12-23 en EUR-Lex; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json; aplica a entidades financieras); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: tratamiento de incidentes con rigor, alcance y resultados comparables y predecibles en la organización. Cobertura parcial: no habla de plazos de escalamiento (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4(10): coordinar las actividades de tratamiento de incidentes que involucran eventos de la cadena de suministro con otras organizaciones de la cadena. Cobertura parcial: no fija plazos ni dice cuándo sube un ticket (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Verificación del contacto alternativo | `devolución de llamada a un contacto registrado` | Registro de contactos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-9: identificar y autenticar de forma única a dispositivos, usuarios u otros servicios antes de establecer comunicaciones. Cobertura parcial: no habla de contactos por teléfono ni de la devolución de llamada; esa verificación es la decisión de diseño del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-161 Rev.1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) · IR-6(3) (guía C-SCRM): los datos del reporte deberían recibirse solo por personas aprobadas. Cobertura parcial: trata de quién recibe, no de verificar a quien avisa (contrastada con el texto del PDF de SP 800-161 Rev. 1 Upd. 1, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Revisión del contacto alternativo | `cada 90 días; tope 180` | Registro de contactos | [NIST CSF 2.0](https://www.nist.gov/cyberframework) · GV.SC-08: los proveedores y otros terceros relevantes se incluyen en la planificación, la respuesta y la recuperación ante incidentes. Cobertura parcial: no fija cada cuánto se revisan los contactos; los 90 días y el tope de 180 son del laboratorio (contrastada con el texto de NIST CSWP 29, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-8: el plan de respuesta debe tratar el intercambio de información de incidentes; la guía dice que se considere la coordinación con proveedores de servicios externos. Cobertura parcial: no habla de revisar contactos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Respuesta mínima al proveedor | `correlation_id, decisión y reason_code` | Gestor del servicio | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-6(3): proporcionar la información del incidente al proveedor del producto o servicio y a otras organizaciones de la cadena de suministro relacionadas con el incidente; la guía dice que la organización determina qué información compartir. Cobertura parcial: trata de qué se comparte con el proveedor, no de limitar la respuesta a un aviso (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para corregir sin revelar información que se pueda explotar, y revelarlos solo a quien se defina. Cobertura parcial: no habla de avisos de incidentes; el canal de respuesta mínimo es una decisión de diseño (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-161 Rev.1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) · IR-6(3) (guía C-SCRM): la información del incidente que la organización envía a los proveedores debería revisarse y aprobarse antes de enviarse, según los acuerdos con ellos (contrastada con el texto del PDF de SP 800-161 Rev. 1 Upd. 1, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Campos del registro del aviso | `ocho campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué evento ocurrió, cuándo, dónde, su origen, su resultado y la identidad de los sujetos u objetos asociados. Cobertura parcial: los ocho campos son un criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría para los tipos de evento definidos, con el contenido que define AU-3. Cobertura parcial: no dice qué decisiones del gestor de incidentes se auditan (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [DORA (Reglamento (UE) 2022/2554)](https://eur-lex.europa.eu/eli/reg/2022/2554/oj) · Artículo 17, apartado 2: las entidades financieras registran todos los incidentes relacionados con las TIC y las ciberamenazas importantes. Cobertura parcial: no fija los campos del registro (contrastada con el texto en español, leído el 2026-12-23 en EUR-Lex; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json; aplica a entidades financieras); [NIST CSF 2.0](https://www.nist.gov/cyberframework) · RS.AN-06 y RS.AN-07: se registran las acciones de una investigación y se recogen los datos y metadatos del incidente, preservando su integridad y su procedencia. Cobertura parcial: no fija campos (contrastada con el texto de NIST CSWP 29, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Acceso al detalle del aviso | `solo SOC y dueño del servicio` | SOC y dueño de negocio | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el mínimo privilegio: solo los accesos autorizados que las personas necesitan para sus tareas. Cobertura parcial: el control es sobre los sistemas de la organización; aplicarlo al detalle de un aviso de un proveedor es la lectura del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema. Cobertura parcial: no habla de avisos de proveedores (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-161 Rev.1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) · IR-6(3) (guía C-SCRM): los datos del reporte de incidentes deberían protegerse en la transmisión y recibirlos solo personas aprobadas (contrastada con el texto del PDF de SP 800-161 Rev. 1 Upd. 1, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V13 |
| Severidad en avisos repetidos | `se conserva la mayor` | Gestor del servicio | [NIST CSF 2.0](https://www.nist.gov/cyberframework) · RS.MA-03: los incidentes se categorizan y se priorizan; RS.AN-08: se estima y se valida la magnitud de un incidente. Cobertura parcial: no dicen qué pasa si un aviso repetido trae otra severidad (contrastada con el texto de NIST CSWP 29, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [DORA (Reglamento (UE) 2022/2554)](https://eur-lex.europa.eu/eli/reg/2022/2554/oj) · Artículo 18, apartado 1: las entidades clasifican los incidentes relacionados con las TIC y determinan su repercusión con criterios que incluyen el número de clientes afectados, la duración, la extensión geográfica y las pérdidas de datos. Cobertura parcial: no trata de reclasificar por avisos repetidos (contrastada con el texto en español, leído el 2026-12-23 en EUR-Lex; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json; aplica a entidades financieras) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V14 |
| Alta de contactos alternativos | `solo el dueño del servicio` | Registro de contactos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el mínimo privilegio: solo los accesos autorizados que las personas necesitan para sus tareas. Cobertura parcial: no dice quién edita un registro de contactos; el dueño del servicio es la decisión del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema. Cobertura parcial: no habla del registro de contactos de un proveedor (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V15 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov de SP 800-53 no se leyó. De NIST SP 800-161 Rev. 1 Upd. 1 se leyó el PDF en nvlpubs.nist.gov (la página de csrc.nist.gov solo trae la ficha) en la guía C-SCRM de IR-4, IR-5, IR-6, IR-8, IA-9, SC-8, AU-3 y SR-8, y del CSF 2.0 (NIST CSWP 29, también en nvlpubs.nist.gov) el texto de GV.SC y de RS; nvlpubs.nist.gov no figura en `sources.json`, y las cláusulas lo dicen. DORA (artículos 17, 18, 19 y 30) y NIS2 (artículos 21 y 23) se leyeron en español en EUR-Lex, y las directrices de la EBA sobre externalización (EBA/GL/2019/02, apartados 74 a 78) en el PDF del informe final; esos enlaces tampoco están en `sources.json`. DORA y las directrices de la EBA aplican a entidades financieras y NIS2 a entidades esenciales e importantes: no son un requisito general. De CSA solo se leyó la página pública del CCM, que nombra el dominio de gestión de incidentes (SEF); no se leyó el texto de sus controles ni el CAIQ. Se contrastó con las tarjetas locales de OSA SP-042 y SP-036. ISO/IEC 27036 no se leyó.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Canal de notificación contractual | **Parcial.** SR-8 pide acuerdos y procedimientos de notificación, la guía C-SCRM de IR-6(3) pide proteger las comunicaciones de incidentes con los proveedores y que las reciban solo personas aprobadas, CSF GV.SC-08 incluye a los proveedores en la respuesta y DORA 30(3)(b) pide pactar plazos de notificación. Ninguna fija el canal ni dice que lo que llega por otro canal se trate como no verificado: esa parte es el diseño del patrón |
| Clave de deduplicación | **Hipótesis.** IR-5 pide rastrear y documentar incidentes, IR-4 un tratamiento comparable y CSF RS.MA-02 clasificar y validar los reportes. Ninguna habla de deduplicar ni de una clave que incluya al proveedor |
| Contacto alternativo obligatorio | **Hipótesis.** La guía C-SCRM de IR-6(3) pide definir en el acuerdo el escalamiento o la excepción del reporte, y OSA T-42-007 describe el aviso tardío; ninguna exige un contacto alternativo |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe contener un registro y menciona los riesgos de privacidad, y su guía C-SCRM pide preservar la confidencialidad del registro; ninguna dice qué excluir |
| Firma del aviso | **Parcial.** IA-9 pide identificar y autenticar a los servicios antes de comunicarse y su guía menciona las firmas electrónicas; SC-8 protege la integridad de lo transmitido. Ninguna trata de avisos de incidentes ni de claves registradas de un proveedor |
| Antigüedad máxima de la firma | **Hipótesis (valor).** SC-8 protege la integridad de la información transmitida y no habla de repetición de mensajes. Los 300 segundos y el tope de 900 son del laboratorio |
| Plazo contractual de aviso del proveedor | **Hipótesis (valor).** DORA 30(3)(b) y EBA 75(j) piden pactar plazos y obligaciones de información del proveedor, y SA-9 pide supervisar su cumplimiento; ninguna fija un plazo. NIS2 23(4) fija 24 y 72 horas para la entidad desde que tiene constancia del incidente, no para el proveedor; las 24 horas y el tope de 72 son del laboratorio |
| Plazo de escalamiento al SOC | **Hipótesis (valor).** CSF RS.MA-04 pide escalar según se necesite, IR-4(10) coordinar con la cadena y DORA 17(3)(c) y (d) asignar funciones y prever el traslado a la instancia superior; ninguna fija un plazo. Los 60 minutos y el tope de 240 son del laboratorio |
| Verificación del contacto alternativo | **Hipótesis.** IA-9 pide autenticar antes de comunicarse y la guía C-SCRM de IR-6(3) que reciban solo personas aprobadas; ninguna habla de contactos por teléfono ni de la devolución de llamada |
| Revisión del contacto alternativo | **Hipótesis (valor).** CSF GV.SC-08 y la guía de IR-8 piden incluir y coordinar a los proveedores; ninguna dice cada cuánto revisar un contacto. Los 90 días y el tope de 180 son del laboratorio |
| Respuesta mínima al proveedor | **Hipótesis.** SI-11 pide mensajes de error sin información explotable e IR-6(3) y su guía C-SCRM piden decidir y aprobar qué se envía al proveedor; ninguna habla de la respuesta a un aviso |
| Campos del registro del aviso | **Hipótesis (valor).** AU-3 y AU-12 dicen qué debe contener un registro y que se genere, DORA 17(2) pide registrar los incidentes y CSF RS.AN-06 y RS.AN-07 preservar la integridad y la procedencia de los registros; los ocho campos y qué decisiones auditar son criterio del patrón |
| Acceso al detalle del aviso | **Parcial.** AC-6 y AC-3 piden mínimo privilegio y hacer cumplir las autorizaciones, y la guía C-SCRM de IR-6(3) que reciban los reportes solo personas aprobadas; aplicarlos al detalle del aviso de un proveedor es la lectura del patrón |
| Severidad en avisos repetidos | **Hipótesis.** CSF RS.MA-03 y RS.AN-08 piden categorizar y validar la magnitud y DORA 18(1) fija criterios de clasificación; ninguna dice qué pasa con una severidad menor en un aviso repetido |
| Alta de contactos alternativos | **Hipótesis.** AC-6 y AC-3 piden mínimo privilegio y hacer cumplir las autorizaciones; ninguna dice quién edita un registro de contactos de un proveedor |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Canal de notificación contractual | `contractual autenticado` | el aviso llega por el canal definido en el contrato y autenticado; el que llega por otro canal no se descarta, se trata como no verificado y se confirma por el contacto registrado | Avisos falsificados aceptados como ciertos o avisos reales descartados por llegar por otro canal. | Un canal único es frágil; varios complican la autenticación. | V01 |
| Clave de deduplicación | `vendor_id y event_id` | los avisos del mismo evento de un mismo proveedor se asocian a un solo incidente; la clave incluye al proveedor para que el evento de uno no oculte el de otro | Incidentes duplicados, o un aviso legítimo descartado como repetido porque otro proveedor usó el mismo event_id. | Una clave demasiado estricta puede perder la relación entre avisos distintos del mismo origen. | V02 |
| Contacto alternativo obligatorio | `requerido` | existe un contacto alternativo del proveedor registrado antes de habilitar el servicio; sin él, el servicio no queda listo para recibir avisos | El canal primario falla y no hay forma de recibir avisos. | Mantener contactos vigentes requiere revisión periódica. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido de sesión ni el detalle del aviso del proveedor | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias al aviso original. | V04 |
| Firma del aviso | `verificada con la clave registrada del proveedor` | todo aviso lleva una firma verificada con la clave registrada del proveedor; sin firma válida se rechaza y no crea un incidente | Cualquiera que conozca el formato del aviso puede abrir o cerrar incidentes en nombre del proveedor. | La rotación de la clave del proveedor sin aviso previo deja los avisos reales sin aceptar hasta registrar la nueva. | V05 |
| Antigüedad máxima de la firma | `300 segundos; tope 900` | un aviso firmado solo se acepta dentro de una ventana corta desde la marca de tiempo de la firma; uno más antiguo se rechaza | Un aviso firmado capturado se reenvía más tarde y reabre o altera incidentes. | Una ventana muy corta rechaza avisos reales por diferencias de reloj entre el proveedor y el gestor. | V06 |
| Plazo contractual de aviso del proveedor | `24 horas; tope 72` | el contrato fija un plazo máximo para que el proveedor avise desde que detecta el incidente; el gestor registra cuándo se detectó y cuándo se recibió, y marca el aviso que llega fuera de plazo sin descartarlo | El proveedor avisa cuando ya pasaron los plazos de la organización y nadie lo advierte ni lo reclama. | Un plazo muy corto el proveedor no puede cumplir; se incumple siempre y la marca pierde valor. | V07 |
| Plazo de escalamiento al SOC | `60 minutos; tope 240` | cada aviso confirmado abre un ticket con plazo de acuse; si nadie lo acusa en ese plazo, sube al dueño de negocio | El aviso queda sin atender y nadie nota que venció el plazo. | Un plazo muy corto genera escalamientos por cada aviso y cansa al equipo. | V08 |
| Verificación del contacto alternativo | `devolución de llamada a un contacto registrado` | un aviso por el contacto alternativo solo se acepta de un contacto registrado, vigente y confirmado por una devolución de llamada al dato registrado | Quien se haga pasar por el contacto alternativo del proveedor abre o cierra incidentes sin firma. | La devolución de llamada añade demora cuando el incidente es urgente. | V09 |
| Revisión del contacto alternativo | `cada 90 días; tope 180` | cada contacto alternativo se revisa con el proveedor dentro del plazo; uno sin revisar no se da por verificado | El contacto es una persona que ya no trabaja en el proveedor y el aviso llega a nadie o a quien no debe. | Revisar todos los contactos con frecuencia es un trabajo continuo que se descuida. | V10 |
| Respuesta mínima al proveedor | `correlation_id, decisión y reason_code` | la respuesta y los pedidos al proveedor llevan solo identificador de correlación, decisión y código de motivo; el detalle interno queda en el registro | El proveedor, que es un tercero fuera del límite de confianza, aprende cómo valida el gestor o qué sabe la organización del incidente. | Un proveedor legítimo que recibe un rechazo sin detalle tarda más en corregir su aviso. | V11 |
| Campos del registro del aviso | `ocho campos` | cada decisión sobre un aviso deja un evento con marca de tiempo, correlación, sujeto, decisión, motivo, versión de política, operación y objeto | No se puede demostrar cuándo llegó un aviso, qué se decidió ni por qué. | Más campos significan más datos del proveedor y del incidente en el registro. | V12 |
| Acceso al detalle del aviso | `solo SOC y dueño del servicio` | el detalle del aviso lo leen solo el SOC y el dueño del servicio; otro rol recibe un rechazo | El detalle de una brecha del proveedor circula entre roles sin necesidad, con riesgo de filtración. | Un rol de soporte o de legal que necesita el dato debe pedirlo, lo que añade demora. | V13 |
| Severidad en avisos repetidos | `se conserva la mayor` | un aviso repetido puede subir la severidad del incidente; una rebaja la decide el SOC y no se aplica solo por llegar en un aviso del proveedor | Un aviso repetido con menos severidad rebaja el incidente y se atiende con menos urgencia de la debida. | Si solo sube, un aviso exagerado mantiene alta la severidad hasta que el SOC la rebaje. | V14 |
| Alta de contactos alternativos | `solo el dueño del servicio` | solo el dueño del servicio da de alta o cambia un contacto alternativo, y el cambio queda registrado con quien lo hizo | Quien cambie un contacto redirige los avisos del proveedor o acepta como verificado a un tercero. | Si el dueño no está disponible, el alta de un contacto urgente se demora. | V15 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Gestor del servicio | [Parámetros del componente](config.yaml) | [Canal de notificación contractual](Validacion.md#v01)<br>[Clave de deduplicación](Validacion.md#v02)<br>[Firma del aviso](Validacion.md#v05)<br>[Antigüedad máxima de la firma](Validacion.md#v06)<br>[Plazo contractual de aviso del proveedor](Validacion.md#v07)<br>[Respuesta mínima al proveedor](Validacion.md#v11)<br>[Severidad en avisos repetidos](Validacion.md#v14) |
| Registro de contactos | [Parámetros del componente](config.yaml) | [Contacto alternativo obligatorio](Validacion.md#v03)<br>[Verificación del contacto alternativo](Validacion.md#v09)<br>[Revisión del contacto alternativo](Validacion.md#v10)<br>[Alta de contactos alternativos](Validacion.md#v15) |
| SOC y dueño de negocio | [Parámetros del componente](config.yaml) | [Plazo de escalamiento al SOC](Validacion.md#v08)<br>[Acceso al detalle del aviso](Validacion.md#v13) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del registro del aviso](Validacion.md#v12) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_incidente_proveedor_simulado.py`](pruebas/test_incidente_proveedor_simulado.py) | Criterio de V01 a V15 contra un gestor de incidentes de proveedor simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), y contra variantes defectuosas de `config.yaml`. Los proveedores, los avisos, las firmas, los contactos y los minutos son diccionarios y números en memoria con nombres sintéticos; no hay proveedor, SaaS, webhook, teléfono ni persona reales, y ninguna prueba contacta a un proveedor. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1
```

## Operación y escenarios de fallo

- Proveedor que no notifica: se detecta por otras fuentes; si el incidente se conoce por otro medio, se abre el ticket y se reclama el aviso por el contacto alternativo.
- Aviso por un canal no registrado: queda como no verificado y se confirma por el contacto registrado; no se descarta ni abre un incidente.
- Aviso fuera del plazo del contrato: se acepta, se marca y se escala; la marca es la evidencia para reclamar al proveedor.
- Aviso con firma inválida o antigua: se rechaza con un código y el SOC revisa si hay intentos repetidos.
- Contacto alternativo desactualizado: se revisa dentro del plazo; uno vencido no se da por verificado hasta revisarlo con el proveedor.
- Ticket sin acuse en el plazo: sube al dueño de negocio.
- Notificación incompleta: se pide ampliación por el canal contractual con un código de motivo.
- Aviso repetido con menor severidad: la severidad no baja y la rebaja queda pendiente para el SOC.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; SP 800-161, el CSF 2.0, DORA, NIS2 y las directrices de la EBA con su texto (leído en hosts que no figuran en `sources.json`); CSA solo con su página pública y OSA con las tarjetas locales. ISO/IEC 27036 no se leyó. OWASP API Security no aplica a este patrón, que no es una API.
- **Aplicabilidad:** DORA y las directrices de la EBA aplican a entidades financieras y NIS2 a entidades esenciales e importantes; fuera de ellas son contexto, no requisito. Las citas dicen qué texto se leyó; no afirman que el patrón cumpla esas normas. Los plazos de notificación de DORA y de NIS2 son obligaciones de la entidad ante su autoridad y corren desde que tiene constancia del incidente: un aviso tardío del proveedor los consume, pero este patrón no modela la notificación a la autoridad.
- **Valores:** los 300 segundos de la firma, las 24 horas de aviso del proveedor, los 60 minutos de escalamiento, los 90 días de revisión de contactos, sus topes y todos los valores de `config.yaml` son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo y no toca ningún proveedor.
- **Lo que declara el proveedor:** el patrón no puede comprobar desde dentro la hora de detección que declara el proveedor ni que su clave no esté comprometida; V05, V06 y V07 prueban que el control exista, y contrastar con el proveedor sigue siendo manual.
- **Dependencias:** la declaración y la coordinación del incidente pertenecen al dominio 12 (patrón «Declaración y coordinación de incidente») y solo se registran; el aviso de cambio de subencargados y las cláusulas del contrato son de otros patrones de este dominio; el riesgo de concentración es del dominio 13.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.
- **OSA:** SP-042 y SP-036 se leyeron; ver «Estándares y fundamentos técnicos».
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Definir en el contrato el canal, la firma y el plazo máximo para que el proveedor avise desde que detecta el incidente.
2. Registrar la clave del proveedor y al menos un contacto alternativo, con su dueño en la organización.
3. Fijar el plazo de acuse del ticket, quién acusa y a quién sube si nadie lo hace.
4. Definir la respuesta mínima al proveedor y los ocho campos del evento, sin credenciales ni tokens.
5. Revisar los contactos dentro del plazo y ensayar la devolución de llamada con el proveedor.
6. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SR-8, IR-6(3), IR-4, IR-4(10), IR-5, IR-8, IA-9, SC-8, SA-9, SI-11, AU-3, AU-12, AC-6 y AC-3. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov no se leyó. IR-6 (base) se leyó y se retiró de los parámetros: trata de que el personal reporte incidentes sospechosos a la capacidad de respuesta de la organización y de reportar a las autoridades, no del aviso de un proveedor; antes se citaba para el canal y para el contacto alternativo. SR-8 pide establecer acuerdos y procedimientos de notificación con las entidades de la cadena; no dice por qué canal ni exige un contacto alternativo.
- [NIST SP 800-161 Rev. 1 Upd. 1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final): se leyó el PDF en nvlpubs.nist.gov (host no registrado en `sources.json`) en la guía C-SCRM de IR-4(10), IR-5, IR-6(3), IR-8, IA-9, SC-8, AU-3 y SR-8. La guía de SR-8 pide exigir a los proveedores acuerdos de notificación con entidades de su propia cadena; trata del segundo nivel de la cadena y no se usa para el canal.
- [NIST CSF 2.0](https://www.nist.gov/cyberframework): se leyó el texto de GV.SC-08, RS.MA-01 a RS.MA-05, RS.AN-03, RS.AN-06 a RS.AN-08 y RS.CO-02 y RS.CO-03 en el PDF de NIST CSWP 29 (nvlpubs.nist.gov, host no registrado).
- [DORA, Reglamento (UE) 2022/2554](https://eur-lex.europa.eu/eli/reg/2022/2554/oj): artículos 17, 18, 19 y 30, leídos en español en EUR-Lex (fuente no registrada). El artículo 19(5) permite externalizar la notificación a un proveedor, y la entidad sigue siendo plenamente responsable. Aplica a entidades financieras.
- [NIS2, Directiva (UE) 2022/2555](https://eur-lex.europa.eu/eli/dir/2022/2555/oj): artículo 21, apartado 2 (letras b y d), y artículo 23, apartados 1, 3 y 4, leídos en español en EUR-Lex (fuente no registrada). Aplica a entidades esenciales e importantes.
- [EBA GL/2019/02 sobre externalización](https://www.eba.europa.eu/regulation-and-policy/internal-governance/guidelines-on-outsourcing-arrangements): apartados 74 a 78 (fase contractual), leídos en el PDF del informe final (fuente no registrada). El 75(j) trata de las obligaciones de información del proveedor; el 78(e), del aviso de la subexternalización, queda fuera de este patrón. Aplica a entidades de crédito y de pago.
- [CSA CCM y STAR](https://cloudsecurityalliance.org/research/cloud-controls-matrix): se leyó la página pública del CCM, que nombra el dominio SEF (gestión de incidentes de seguridad); no se leyó el texto de sus controles ni el CAIQ. `cloudsecurityalliance.org` sí figura en `sources.json`.
- [OSA SP-042 Third Party Risk Management](../../../../osa/patterns/sp-042.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-042/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)) y [OSA SP-036 Incident Response](../../../../osa/patterns/sp-036.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-036/), misma licencia): se leyeron las tarjetas locales. Correspondencia: T-42-007 de SP-042 (notificación tardía de incidentes del proveedor; IR-06, IR-08, SA-09) con «Plazo contractual de aviso del proveedor» (V07); no menciona un contacto alternativo; T-IR-007 de SP-036 (compromiso de la cadena de suministro; IR-04, SI-07, SR-10, IR-06) y T-IR-010 (fallo de comunicación en la crisis; IR-06, IR-07) con la respuesta mínima y el escalamiento (V08 y V11), sin cubrirlos. SP-042 trae T-42-009 (cambio de subencargado sin aviso), que queda fuera de este patrón. OSA no trae SR-08, IA-09, SC-08, SI-11 ni AU-12 en ninguna de las dos tarjetas, así que la firma del aviso, la ventana de antigüedad, la respuesta mínima y el acuerdo de notificación no tienen contraparte en OSA. SP-036 trata de la respuesta a incidentes propios, que este patrón deja fuera de alcance.
- Los demás valores (plazos, ventanas, severidad en repeticiones y campos del evento) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
