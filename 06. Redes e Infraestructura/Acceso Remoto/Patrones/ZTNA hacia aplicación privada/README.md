# ZTNA hacia aplicación privada

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Un usuario remoto accede solo a las aplicaciones que le fueron asignadas, tras validar identidad y postura, sin ver la red completa.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Autenticación con factor fuerte, postura del dispositivo, asignación por aplicación, túnel por aplicación y reevaluación de la sesión |
| Fuera de alcance | Acceso administrativo privilegiado (otro patrón) y VPN de sitio a sitio |

## Aplicabilidad

**Úsalo cuando:** una VPN da acceso a toda la red interna a quien se conecta y no hay forma de limitarlo por aplicación.

**No lo uses (o adáptalo) cuando:** no hay aplicaciones privadas accesibles de forma remota.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un contratista conecta por VPN desde un portátil infectado. La VPN le asigna una dirección de la red interna y el malware explora toda la red: descubre servidores de archivos y bases de datos que el contratista nunca debió ver.

**La idea.** El broker autentica a la persona con factor fuerte, comprueba la postura del dispositivo y consulta qué aplicaciones tiene asignadas. Abre un túnel solo hacia esa aplicación; el resto de la red no existe para esa sesión. La sesión se reevalúa si cambia el riesgo.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se autentica la persona**

El usuario se autentica con MFA y el dispositivo reporta su postura; ninguna conexión entra a la red.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph USR["Usuario remoto<br/>&nbsp;"]
  A["👤 Usuario remoto<br/>usuario y dispositivo no confiables"]
  IDP["🔑 Proveedor de identidad<br/>MFA"]
 end
 A -.->|"F05 · autenticación con MFA"| IDP
 style USR fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Usuario remoto → Proveedor de identidad | Autenticación fuerte | identidad, MFA | 🔒 interno | Sesión con MFA reciente |

**2. El broker decide por aplicación**

Evalúa identidad, postura y política para esa aplicación y no da acceso a la red completa.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph USR["Usuario remoto<br/>&nbsp;"]
  A["👤 Usuario remoto<br/>usuario y dispositivo no confiables"]
 end
 subgraph ZT["Broker de acceso (ZTNA)<br/>&nbsp;"]
  B["🛡️ Broker de acceso<br/>identidad, postura, asignación"]
  POS[("📊 Postura del dispositivo")]
  POL{{"⚖️ Política por aplicación"}}
 end
 A -->|"F01 · solicitud de acceso"| B
 B -.->|"F06 · postura del dispositivo"| POS
 B -->|"F07 · evaluar acceso a la aplicación"| POL
 B -->|"F03 · resultado"| A
 style USR fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style ZT fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#0891b2,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Usuario remoto → Broker de acceso | HTTPS con factor fuerte y postura | subject, device_ref, requested_resource, auth_context | 🔒 interno | El broker valida autenticación, postura, asignación y ventana. |
| F06 | Broker de acceso → Postura del dispositivo | Atestación | device_id, postura | 🔒 interno | Se descarta postura vencida |
| F07 | Broker de acceso → Política por aplicación | Evaluación de política | usuario, aplicación | 🔒 interno | Denegar por defecto |
| F03 | Broker de acceso → Usuario remoto | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Se enlaza con la aplicación privada**

El conector saliente abre un túnel hacia la aplicación pedida y solo hacia ella.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ZT["Broker de acceso (ZTNA)<br/>&nbsp;"]
  B["🛡️ Broker de acceso<br/>identidad, postura, asignación"]
 end
 subgraph PRI["Red privada<br/>&nbsp;"]
  CON["🔌 Conector saliente"]
  C[("⚙️ Aplicación privada<br/>visible solo por el túnel")]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F08 · autorizar túnel a una aplicación"| CON
 CON -->|"F02 · túnel por aplicación 🔒"| C
 B -.->|"F04 · decisión y correlación"| L
 style ZT fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style PRI fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Broker de acceso → Conector saliente | Instrucción de enlace | aplicación, vigencia | 🔒 interno | El túnel sirve a una sola aplicación |
| F02 | Conector saliente → Aplicación privada | Túnel o proxy por aplicación | session_ref, resource, subject | 🔒 confidencial | La aplicación verifica identidad y permiso; no expone la red completa. |
| F04 | Broker de acceso → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea punteada azul = consulta de identidad · línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Usuario remoto<br/>usuario y dispositivo no confiables
 participant n_IDP as 🔑 Proveedor de identidad<br/>MFA
 participant n_B as 🛡️ Broker de acceso<br/>identidad, postura, asignación
 participant n_POS as 📊 Postura del dispositivo
 participant n_POL as ⚖️ Política por aplicación
 participant n_CON as 🔌 Conector saliente
 participant n_C as ⚙️ Aplicación privada<br/>visible solo por el túnel
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_IDP: 1. Se autentica la persona
 n_A-->>n_IDP: F05 · autenticación con MFA
 end
 rect rgb(236,253,245)
 Note over n_A,n_POL: 2. El broker decide por aplicación
 n_A->>n_B: F01 · solicitud de acceso
 n_B-->>n_POS: F06 · postura del dispositivo
 n_B->>n_POL: F07 · evaluar acceso a la aplicación
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se enlaza con la aplicación privada
 n_B->>n_CON: F08 · autorizar túnel a una aplicación
 n_CON->>n_C: F02 · túnel por aplicación 🔒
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
 subgraph S1["1 · Identificar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Reevaluación de la sesión"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Asignar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Aplicaciones explícitas por persona"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Conectar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Acceso por aplicación, no por red"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Separar y registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Acceso administrativo separado"]:::ctl
  c4_2["Datos excluidos del registro"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v05" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un usuario pide una aplicación que no tiene asignada"]:::amen
  g1_2["Dispositivo comprometido con credenciales válidas"]:::amen
  g1_3["Desde el túnel se llega a otros sistemas de la red"]:::amen
  g1_4["Un administrador usa el mismo camino que un usuario"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-17"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AC-12"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · SC-7"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Identificar** — _¿Quién y desde qué dispositivo?_<br>Si falla: suplantación.
- **2 · Asignar** — _¿A qué aplicaciones?_<br>Si falla: acceso a más de lo necesario.
- **3 · Conectar** — _¿A qué se conecta?_<br>Si falla: movimiento lateral.
- **4 · Separar y registrar** — _¿Administración aparte y con evidencia?_<br>Si falla: privilegios mezclados.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Identificar | Reevaluación de la sesión | [Validacion.md#v02](Validacion.md#v02) |
| 2 · Asignar | Aplicaciones explícitas por persona | [Validacion.md#v01](Validacion.md#v01) |
| 3 · Conectar | Acceso por aplicación, no por red | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Separar y registrar | Acceso administrativo separado | [Validacion.md#v04](Validacion.md#v04) |
|  | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Un usuario pide una aplicación que no tiene asignada](Validacion.md#v01) · [Dispositivo comprometido con credenciales válidas](Validacion.md#v02) · [Desde el túnel se llega a otros sistemas de la red](Validacion.md#v03) · [Un administrador usa el mismo camino que un usuario](Validacion.md#v04)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-17](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Un usuario pide una aplicación que no tiene asignada | Lista explícita de aplicaciones por persona | Aplicaciones explícitas por persona | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | S · Suplantación | Dispositivo comprometido con credenciales válidas | Postura mínima en cada conexión | Reevaluación de la sesión | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Desde el túnel se llega a otros sistemas de la red | Un túnel por aplicación, sin acceso lateral | Acceso por aplicación, no por red | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Un administrador usa el mismo camino que un usuario | Acceso administrativo separado | Acceso administrativo separado | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Usuario remoto → Proveedor de identidad | Autenticación fuerte | identidad, MFA | 🔒 interno | Sesión con MFA reciente |
| F01 | Usuario remoto → Broker de acceso | HTTPS con factor fuerte y postura | subject, device_ref, requested_resource, auth_context | 🔒 interno | El broker valida autenticación, postura, asignación y ventana. |
| F06 | Broker de acceso → Postura del dispositivo | Atestación | device_id, postura | 🔒 interno | Se descarta postura vencida |
| F07 | Broker de acceso → Política por aplicación | Evaluación de política | usuario, aplicación | 🔒 interno | Denegar por defecto |
| F08 | Broker de acceso → Conector saliente | Instrucción de enlace | aplicación, vigencia | 🔒 interno | El túnel sirve a una sola aplicación |
| F02 | Conector saliente → Aplicación privada | Túnel o proxy por aplicación | session_ref, resource, subject | 🔒 confidencial | La aplicación verifica identidad y permiso; no expone la red completa. |
| F03 | Broker de acceso → Usuario remoto | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Broker de acceso → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"subject": "<rol-redacted>", "device_ref": "dev-01", "requested_resource": "app-privada-01", "session_ref": "S-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Aplicaciones explícitas por persona | `lista asignada` | Broker de acceso | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: Access Enforcement; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-17: Remote Access | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Reevaluación de la sesión | `según riesgo` | Broker de acceso | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-12: Session Termination | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Acceso por aplicación, no por red | `túnel por aplicación` | Aplicación privada | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7: Boundary Protection | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Acceso administrativo separado | `separado` | Broker de acceso | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: Least Privilege | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Aplicaciones explícitas por persona | `lista asignada` | cada persona solo tiene las aplicaciones que le fueron asignadas; el resto no se ofrece | Se abre acceso a aplicaciones no necesarias. | Asignaciones muy finas generan trabajo y solicitudes frecuentes. | V01 |
| Reevaluación de la sesión | `según riesgo` | se reevalúa postura e identidad durante la sesión cuando cambia el riesgo o tras un tiempo máximo | Una sesión abierta sigue válida aunque el dispositivo se comprometa. | Reevaluar de forma constante molesta al usuario; se basa en riesgo. | V02 |
| Acceso por aplicación, no por red | `túnel por aplicación` | el túnel solo conecta con la aplicación autorizada, sin direccionamiento a la red interna | Un dispositivo comprometido explora la red. | Aplicaciones que necesitan descubrimiento de red requieren un diseño especial. | V03 |
| Acceso administrativo separado | `separado` | el acceso administrativo usa otro camino con controles reforzados | Un usuario común llega a funciones administrativas. | Mantener dos caminos añade operación. | V04 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Broker de acceso | [Parámetros del componente](config.yaml) | [Aplicaciones explícitas por persona](Validacion.md#v01)<br>[Reevaluación de la sesión](Validacion.md#v02)<br>[Acceso administrativo separado](Validacion.md#v04) |
| Aplicación privada | [Parámetros del componente](config.yaml) | [Acceso por aplicación, no por red](Validacion.md#v03) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v05) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado: pasa; se comprobó que falla si se relaja un valor. |


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Broker no disponible: sin acceso remoto; no se recurre a una VPN amplia.
- Postura no disponible: acceso reducido o denegado según la sensibilidad.
- Cuenta comprometida: revocar la sesión y la asignación de inmediato.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Inventariar aplicaciones privadas.
2. Asignar aplicaciones por persona.
3. Retirar el acceso de red amplio.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-3: Access Enforcement. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-17: Remote Access. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-12: Session Termination. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-7: Boundary Protection. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-6: Least Privilege. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
