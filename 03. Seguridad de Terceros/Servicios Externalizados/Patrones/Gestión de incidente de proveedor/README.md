# Gestión de incidente de proveedor

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Un incidente en un proveedor se recibe por un canal contractual autenticado, se deduplica, se escala con plazos del contrato y tiene un contacto alternativo.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Canal contractual autenticado, deduplicación por evento, plazos de SLA, contacto alternativo y correlación con el SOC |
| Fuera de alcance | Respuesta a incidentes internos |

## Aplicabilidad

**Úsalo cuando:** un proveedor tiene un incidente que puede afectar a la organización, y la notificación puede llegar tarde, duplicada o no llegar.

**No lo uses (o adáptalo) cuando:** el servicio no tiene impacto sobre datos ni procesos.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un proveedor SaaS sufre una brecha. Avisa por correo a una persona que ya no trabaja en la organización. El mismo aviso llega tres veces por distintos canales y nadie lo asocia. Pasan cinco días hasta que alguien nota el impacto.

**La idea.** El proveedor notifica por un webhook autenticado o por el canal del contrato. El gestor comprueba el proveedor, la integridad, los duplicados y el SLA. Se escala al SOC y al dueño de negocio, con el plazo que fija el contrato; si el canal primario no responde, se usa un contacto alternativo.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El proveedor notifica**

La notificación llega por el canal del contrato y se autentica; si el canal primario falla se usa el alternativo.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph PRV["Proveedor SaaS (tercero)<br/>&nbsp;"]
  A["👤 Proveedor SaaS<br/>notifica el evento"]
 end
 subgraph GES["Gestor del servicio<br/>&nbsp;"]
  B["🛡️ Gestor del servicio<br/>autenticidad, duplicado, SLA"]
  AUT{{"🔐 Canal contractual autenticado"}}
 end
 subgraph RES["Respuesta<br/>&nbsp;"]
  ALT[/"☎️ Contacto alternativo"/]
 end
 A -->|"F05 · webhook o canal contractual 🔒"| AUT
 ALT -.->|"F07 · aviso por contacto alternativo"| B
 style PRV fill:#f5f5f4,stroke:#78716c,stroke-width:1.5px,color:#1f2937
 style GES fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style RES fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Proveedor SaaS → Canal contractual autenticado | Notificación autenticada | event_id, vendor_id, firma | 🔒 confidencial | Se rechaza una firma inválida |
| F07 | Contacto alternativo → Gestor del servicio | Canal alternativo | contacto, evento | 🔒 interno | Se usa solo si el canal primario no responde |

**2. El gestor valida y deduplica**

Comprueba proveedor, integridad y SLA, y asocia avisos repetidos al mismo evento.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph PRV["Proveedor SaaS (tercero)<br/>&nbsp;"]
  A["👤 Proveedor SaaS<br/>notifica el evento"]
 end
 subgraph GES["Gestor del servicio<br/>&nbsp;"]
  B["🛡️ Gestor del servicio<br/>autenticidad, duplicado, SLA"]
  AUT{{"🔐 Canal contractual autenticado"}}
  DED{{"🔁 Deduplicación por event_id"}}
 end
 AUT -->|"F01 · notificación del proveedor 🔒"| B
 B -->|"F06 · asociar avisos repetidos"| DED
 B -->|"F03 · resultado"| A
 style PRV fill:#f5f5f4,stroke:#78716c,stroke-width:1.5px,color:#1f2937
 style GES fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Canal contractual autenticado → Gestor del servicio | Webhook HTTPS autenticado o canal contractual | event_id, vendor_id, service_id, severity, occurred_at | 🔒 confidencial | El gestor comprueba proveedor, integridad, duplicado y SLA. |
| F06 | Gestor del servicio → Deduplicación por event_id | Proceso interno | event_id | 🔒 interno | El mismo evento no genera incidentes nuevos |
| F03 | Gestor del servicio → Proveedor SaaS | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Se escala con plazo contractual**

El SOC correlaciona y el dueño de negocio valida el impacto; el plazo lo fija el contrato.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph GES["Gestor del servicio<br/>&nbsp;"]
  B["🛡️ Gestor del servicio<br/>autenticidad, duplicado, SLA"]
 end
 subgraph RES["Respuesta<br/>&nbsp;"]
  C[("⚙️ SOC y dueño de negocio<br/>correlación y plazo")]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · escalamiento"| C
 B -.->|"F04 · decisión y correlación"| L
 style GES fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style RES fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Gestor del servicio → SOC y dueño de negocio | Ticket de escalamiento | incident_id, event_ref, owner, due_at | 🔒 interno | El SOC correlaciona y el dueño valida el impacto; el plazo depende del contrato. |
| F04 | Gestor del servicio → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟫 Terceros · 🟧 Borde · 🟨 Gobierno y decisión · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Proveedor SaaS<br/>notifica el evento
 participant n_B as 🛡️ Gestor del servicio<br/>autenticidad, duplicado, SLA
 participant n_AUT as 🔐 Canal contractual autenticado
 participant n_DED as 🔁 Deduplicación por event_id
 participant n_C as ⚙️ SOC y dueño de negocio<br/>correlación y plazo
 participant n_ALT as ☎️ Contacto alternativo
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_ALT: 1. El proveedor notifica
 n_A->>n_AUT: F05 · webhook o canal contractual 🔒
 n_ALT-->>n_B: F07 · aviso por contacto alternativo
 end
 rect rgb(236,253,245)
 Note over n_A,n_DED: 2. El gestor valida y deduplica
 n_AUT->>n_B: F01 · notificación del proveedor 🔒
 n_B->>n_DED: F06 · asociar avisos repetidos
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se escala con plazo contractual
 n_B->>n_C: F02 · escalamiento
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
  c1_1["Canal de notificación contractual"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Deduplicar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Clave de deduplicación"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Escalar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Contacto alternativo obligatorio"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un tercero falsifica una notificación del proveedor"]:::amen
  g1_2["La misma notificación llega varias veces"]:::amen
  g1_3["El canal primario del proveedor no responde"]:::amen
  g1_4["No se sabe cuándo se avisó"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SR-8"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · IR-6"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · IR-4"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · IR-5"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Recibir** — _¿Es auténtico?_<br>Si falla: avisos falsos.
- **2 · Deduplicar** — _¿Ya lo teníamos?_<br>Si falla: duplicación.
- **3 · Escalar** — _¿Cuánto tiempo hay?_<br>Si falla: plazos perdidos.
- **4 · Registrar** — _¿Cuándo avisaron?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Recibir | Canal de notificación contractual | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Deduplicar | Clave de deduplicación | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Escalar | Contacto alternativo obligatorio | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Un tercero falsifica una notificación del proveedor](Validacion.md#v01) · [La misma notificación llega varias veces](Validacion.md#v02) · [El canal primario del proveedor no responde](Validacion.md#v03) · [No se sabe cuándo se avisó](Validacion.md#v02)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SR-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-5](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | S · Suplantación | Un tercero falsifica una notificación del proveedor | Canal contractual autenticado | Canal de notificación contractual | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | D · Denegación de servicio | La misma notificación llega varias veces | Deduplicación por event_id | Clave de deduplicación | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | El canal primario del proveedor no responde | Contacto alternativo | Contacto alternativo obligatorio | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | R · Repudio | No se sabe cuándo se avisó | Registro con tiempos | Clave de deduplicación | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Proveedor SaaS → Canal contractual autenticado | Notificación autenticada | event_id, vendor_id, firma | 🔒 confidencial | Se rechaza una firma inválida |
| F01 | Canal contractual autenticado → Gestor del servicio | Webhook HTTPS autenticado o canal contractual | event_id, vendor_id, service_id, severity, occurred_at | 🔒 confidencial | El gestor comprueba proveedor, integridad, duplicado y SLA. |
| F06 | Gestor del servicio → Deduplicación por event_id | Proceso interno | event_id | 🔒 interno | El mismo evento no genera incidentes nuevos |
| F07 | Contacto alternativo → Gestor del servicio | Canal alternativo | contacto, evento | 🔒 interno | Se usa solo si el canal primario no responde |
| F02 | Gestor del servicio → SOC y dueño de negocio | Ticket de escalamiento | incident_id, event_ref, owner, due_at | 🔒 interno | El SOC correlaciona y el dueño valida el impacto; el plazo depende del contrato. |
| F03 | Gestor del servicio → Proveedor SaaS | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Gestor del servicio → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"event_id": "EV-01", "vendor_id": "V-01", "service_id": "S-01", "severity": "alta", "occurred_at": "2030-01-01T00:00:00Z", "incident_id": "INC-01", "owner": "<rol>", "due_at": "2030-01-02T00:00:00Z"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Canal de notificación contractual | `contractual autenticado` | Gestor del servicio | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-8: Notification Agreements; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-6: Incident Reporting | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Clave de deduplicación | `event_id` | Gestor del servicio | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: Incident Handling; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-5: Incident Monitoring | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Contacto alternativo obligatorio | `requerido` | Gestor del servicio | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-6: Incident Reporting; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-8: Notification Agreements | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Canal de notificación contractual | `contractual autenticado` | la notificación llega por el canal definido en el contrato y autenticado | Avisos falsificados o perdidos. | Un canal único es frágil; varios complican la autenticación. | V01 |
| Clave de deduplicación | `event_id` | los avisos del mismo evento se asocian y no se tratan como incidentes distintos | Incidentes duplicados o eventos que se pierden en el ruido. | Una clave demasiado estricta puede perder avisos distintos del mismo origen. | V02 |
| Contacto alternativo obligatorio | `requerido` | existe un contacto alternativo del proveedor si falla el canal primario | El canal primario falla y no hay forma de recibir avisos. | Mantener contactos vigentes requiere revisión periódica. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Gestor del servicio | [Parámetros del componente](config.yaml) | [Canal de notificación contractual](Validacion.md#v01)<br>[Clave de deduplicación](Validacion.md#v02)<br>[Contacto alternativo obligatorio](Validacion.md#v03) |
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

- Proveedor que no notifica: se detecta por otras fuentes.
- Contacto desactualizado: revisión periódica.
- Notificación incompleta: se pide ampliación por el canal contractual.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Definir el canal y los plazos en el contrato.
2. Mantener los contactos alternativos.
3. Ensayar con el proveedor.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SR-8: Notification Agreements. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IR-6: Incident Reporting. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IR-4: Incident Handling. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IR-5: Incident Monitoring. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
