# Acceso contextual por recurso (Zero Trust)

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Cada solicitud de acceso se decide por recurso, con la identidad y el contexto del momento, no por pertenecer a una red; no prescribe un producto.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Punto de decisión y de aplicación de acceso por recurso, con identidad, estado del dispositivo y contexto; decisión por solicitud y registro |
| Fuera de alcance | Autenticación primaria, gestión del ciclo de vida de las identidades y segmentación de red interna |

## Aplicabilidad

**Úsalo cuando:** los recursos se acceden desde redes y dispositivos variados y la pertenencia a la red corporativa ya no es una señal suficiente de confianza.

**No lo uses (o adáptalo) cuando:** el recurso es público, o hay un único sistema aislado con pocos usuarios donde la complejidad no se justifica.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Una persona entra a la VPN con un portátil sin actualizar y, desde ahí, alcanza el sistema de nóminas igual que cualquier otro empleado: estar «dentro» dio acceso a todo. Cuando su sesión es robada, el atacante hereda esa confianza.

**La idea.** Ninguna solicitud se confía por dónde viene. Un punto de decisión evalúa, para cada recurso, quién es, desde qué dispositivo, con qué señales de riesgo y qué sensibilidad tiene el recurso, y un punto de aplicación permite o niega. La decisión es corta, se vuelve a evaluar y queda registrada.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Quién es y con qué dispositivo**

La persona se autentica con OIDC, PKCE y MFA; el dispositivo reporta su postura por un canal propio.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph USR["Zona no confiable (cualquier red)<br/>&nbsp;"]
  U(["👤 Persona<br/>sesión y navegador"])
  DV["💻 Dispositivo<br/>agente de postura"]
 end
 subgraph IAM["Identidad<br/>&nbsp;"]
  IDP["🔑 Proveedor de identidad<br/>OIDC · PKCE · MFA"]
 end
 subgraph SIG["Señales de confianza<br/>&nbsp;"]
  MDM[("🧰 MDM / EDR<br/>estado del dispositivo")]
 end
 U -->|"F06 · login OIDC + PKCE + MFA"| IDP
 IDP -->|"F07 · token de acceso corto (JWT) 🔒"| U
 DV -.->|"F08 · postura: parche, cifrado, EDR"| MDM
 style USR fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style IAM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style SIG fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Persona → Proveedor de identidad | Autorización OIDC (código + PKCE) | client_id, code_challenge, state, nonce | 🔒 interno | El proveedor valida credenciales, MFA y redirect URI exacto |
| F07 | Proveedor de identidad → Persona | Respuesta de token | access_token (vida corta), id_token | 🔒 confidencial | El PEP validará firma, emisor, audiencia y expiración |
| F08 | Dispositivo → MDM / EDR | Atestación de dispositivo | device_id, parche, cifrado, EDR activo | 🔒 interno | El MDM firma la atestación y fija su vigencia |

**2. Cada solicitud se decide: PEP, PDP y señales**

El punto de aplicación valida el token y pregunta al punto de decisión, que cruza identidad, postura del dispositivo y riesgo antes de responder.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph USR["Zona no confiable (cualquier red)<br/>&nbsp;"]
  U(["👤 Persona<br/>sesión y navegador"])
 end
 subgraph IAM["Identidad<br/>&nbsp;"]
  JW[/"📜 JWKS<br/>claves públicas"/]
 end
 subgraph SIG["Señales de confianza<br/>&nbsp;"]
  MDM[("🧰 MDM / EDR<br/>estado del dispositivo")]
  S[("📊 Motor de riesgo<br/>comportamiento · geografía")]
 end
 subgraph APL["Plano de control de acceso<br/>&nbsp;"]
  PEP["🚪 Punto de aplicación (PEP)<br/>proxy de acceso"]
  PDP{{"⚖️ Punto de decisión (PDP)<br/>política por recurso"}}
 end
 U -->|"F01 · solicitud de acceso 🔒"| PEP
 PEP -.->|"F09 · validar firma del token"| JW
 PEP -->|"F02 · consulta con identidad y contexto"| PDP
 PDP -.->|"F03 · consultar postura vigente"| MDM
 PDP -.->|"F10 · consultar riesgo de sesión"| S
 PDP -->|"F11 · permitir · denegar · exigir MFA"| PEP
 style USR fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style IAM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style SIG fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 style APL fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#0891b2,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#0891b2,stroke-width:1.6px
 linkStyle 4 stroke:#0891b2,stroke-width:1.6px
 linkStyle 5 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Persona → Punto de aplicación (PEP) | HTTPS · solicitud al recurso | identidad, recurso, acción | 🔒 identidad | Ninguna solicitud es de confianza por su origen de red. |
| F09 | Punto de aplicación (PEP) → JWKS | Obtención de claves públicas | kid, JWKS | 🔒 interno | El PEP guarda en caché con expiración y rechaza kid desconocido |
| F02 | Punto de aplicación (PEP) → Punto de decisión (PDP) | Llamada autenticada interna | sujeto, recurso, acción, antigüedad de autenticación, señales | 🔒 identidad | El punto de decisión no confía en lo que declara el cliente; verifica las señales. |
| F03 | Punto de decisión (PDP) → MDM / EDR | Consulta a fuente de contexto | device_id, postura, antigüedad | 🔒 interno | El PDP descarta atestaciones vencidas |
| F10 | Punto de decisión (PDP) → Motor de riesgo | Consulta de riesgo | subject, ip, geografía, nivel de riesgo | 🔒 interno | El PDP trata la ausencia de señal como riesgo, no como permiso |
| F11 | Punto de decisión (PDP) → Punto de aplicación (PEP) | Decisión firmada | decision, reason_code, vigencia, policy_version | 🔒 interno | El PEP aplica solo decisiones vigentes y no cacheadas más allá de su vigencia |

**3. Acceso mínimo y de corta vida**

Solo se abre el recurso pedido, con sesión corta, y el backend recibe una identidad delegada.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph APL["Plano de control de acceso<br/>&nbsp;"]
  PEP["🚪 Punto de aplicación (PEP)<br/>proxy de acceso"]
 end
 subgraph REC["Recursos protegidos<br/>&nbsp;"]
  R["⚙️ Aplicación de nóminas<br/>sensibilidad alta"]
  DB[("🗄️ Datos")]
 end
 PEP -->|"F04 · acceso al recurso 🔒"| R
 R -->|"F12 · consulta con identidad delegada"| DB
 style APL fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style REC fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F04 | Punto de aplicación (PEP) → Aplicación de nóminas | HTTPS autenticado | solicitud ya decidida y vigencia corta | 🔒 identidad | El recurso solo es alcanzable a través del punto de aplicación. |
| F12 | Aplicación de nóminas → Datos | Consulta autenticada | identidad delegada, consulta parametrizada | 🔒 interno | El backend aplica mínimo privilegio sobre la identidad recibida |

**4. Qué queda registrado**

Toda decisión y su motivo van a una zona de observabilidad separada.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph APL["Plano de control de acceso<br/>&nbsp;"]
  PEP["🚪 Punto de aplicación (PEP)<br/>proxy de acceso"]
  PDP{{"⚖️ Punto de decisión (PDP)<br/>política por recurso"}}
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("📈 SIEM · registro de decisiones")]
 end
 PDP -.->|"F05 · decisión y motivo"| L
 PEP -.->|"F13 · acceso permitido o negado"| L
 style APL fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#d97706,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Punto de decisión (PDP) → SIEM · registro de decisiones | Canal de auditoría autorizado | timestamp (UTC), request_id, sujeto, recurso, acción, decisión, reason_code, policy_version | evento sin secretos | Nunca tokens ni identificadores de dispositivo en claro; verificar cobertura. |
| F13 | Punto de aplicación (PEP) → SIEM · registro de decisiones | Evento de acceso | request_id, sujeto, recurso, resultado | 🔒 interno | Sin tokens ni datos de negocio |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · ⬜ Observabilidad · 🟧 Borde · 🟩 Aplicación. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F13 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 actor n_U as 👤 Persona<br/>sesión y navegador
 participant n_DV as 💻 Dispositivo<br/>agente de postura
 participant n_IDP as 🔑 Proveedor de identidad<br/>OIDC · PKCE · MFA
 participant n_JW as 📜 JWKS<br/>claves públicas
 participant n_MDM as 🧰 MDM / EDR<br/>estado del dispositivo
 participant n_S as 📊 Motor de riesgo<br/>comportamiento · geografía
 participant n_PEP as 🚪 Punto de aplicación (PEP)<br/>proxy de acceso
 participant n_PDP as ⚖️ Punto de decisión (PDP)<br/>política por recurso
 participant n_R as ⚙️ Aplicación de nóminas<br/>sensibilidad alta
 participant n_DB as 🗄️ Datos
 participant n_L as 📈 SIEM · registro de decisiones
 rect rgb(224,242,254)
 Note over n_U,n_MDM: 1. Quién es y con qué dispositivo
 n_U->>n_IDP: F06 · login OIDC + PKCE + MFA
 n_IDP->>n_U: F07 · token de acceso corto (JWT) 🔒
 n_DV-->>n_MDM: F08 · postura: parche, cifrado, EDR
 end
 rect rgb(236,253,245)
 Note over n_U,n_PDP: 2. Cada solicitud se decide: PEP, PDP y señales
 n_U->>n_PEP: F01 · solicitud de acceso 🔒
 n_PEP-->>n_JW: F09 · validar firma del token
 n_PEP->>n_PDP: F02 · consulta con identidad y contexto
 n_PDP-->>n_MDM: F03 · consultar postura vigente
 n_PDP-->>n_S: F10 · consultar riesgo de sesión
 n_PDP->>n_PEP: F11 · permitir · denegar · exigir MFA
 end
 rect rgb(255,244,229)
 Note over n_PEP,n_DB: 3. Acceso mínimo y de corta vida
 n_PEP->>n_R: F04 · acceso al recurso 🔒
 n_R->>n_DB: F12 · consulta con identidad delegada
 end
 rect rgb(245,243,255)
 Note over n_PEP,n_L: 4. Qué queda registrado
 n_PDP-->>n_L: F05 · decisión y motivo
 n_PEP-->>n_L: F13 · acceso permitido o negado
 end
```
<!-- /atlas:secuencia -->

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · No confiar por la red"]
  direction TB
  sp1[" "]:::sep
  c1_1["Decisión por solicitud"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Evaluar el contexto"]
  direction TB
  sp2[" "]:::sep
  c2_1["Dispositivo gestionado para recursos sensibles"]:::ctl
  c2_2["Señal ausente: denegar"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Decidir y aplicar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Acceso directo al recurso"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Vigencia corta"]
  direction TB
  sp4[" "]:::sep
  c4_1["Vigencia de la decisión"]:::ctl
  sp4 ~~~ c4_1
 end
 subgraph S5["5 · Registrar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Registro sin secretos"]:::ctl
  sp5 ~~~ c5_1
 end
 S1 --> S2 --> S3 --> S4 --> S5
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S5 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/Validacion.md#v06" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Amenazas cubiertas"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Sesión robada desde otro dispositivo"]:::amen
  g1_2["Acceso directo al recurso"]:::amen
  g1_3["Señales manipuladas o ausentes"]:::amen
  g1_4["Decisiones antiguas"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (por tema, sin contrastar)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-207 · Zero Trust"]:::fund
  g2_2["NIST SP 800-53 · AC-3"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · No confiar por la red** — _¿Estar en la red da acceso?_<br>Si falla: un portátil sin actualizar accede a todo.
- **2 · Evaluar el contexto** — _¿Quién, desde qué dispositivo, con qué riesgo y para qué recurso?_<br>Si falla: se concede acceso sensible desde un dispositivo no confiable.
- **3 · Decidir y aplicar** — _¿El recurso solo se alcanza por el punto de aplicación?_<br>Si falla: alguien evita el control y llega directo.
- **4 · Vigencia corta** — _¿La decisión se vuelve a evaluar pronto?_<br>Si falla: una decisión antigua permite acceso tras un cambio de riesgo.
- **5 · Registrar** — _¿Cada decisión deja su motivo sin secretos?_<br>Si falla: no se puede explicar un acceso.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · No confiar por la red | Decisión por solicitud | [Validacion.md#v02](Validacion.md#v02) |
| 2 · Evaluar el contexto | Dispositivo gestionado para recursos sensibles | [Validacion.md#v02](Validacion.md#v02) |
|  | Señal ausente: denegar | [Validacion.md#v04](Validacion.md#v04) |
| 3 · Decidir y aplicar | Acceso directo al recurso | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Vigencia corta | Vigencia de la decisión | [Validacion.md#v05](Validacion.md#v05) |
| 5 · Registrar | Registro sin secretos | [Validacion.md#v06](Validacion.md#v06) |

**Amenazas cubiertas:** [Sesión robada desde otro dispositivo](Validacion.md#v02) · [Acceso directo al recurso](Validacion.md#v03) · [Señales manipuladas o ausentes](Validacion.md#v04) · [Decisiones antiguas](Validacion.md#v05)

**Fundamentos (por tema, sin contrastar):** [NIST SP 800-207 · Zero Trust](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 · AC-3](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | S · Suplantación | Sesión robada usada desde otro dispositivo | Decisión por solicitud con contexto del dispositivo | Decisión por solicitud; Dispositivo gestionado para recursos sensibles | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | T · Manipulación | El cliente manipula las señales de contexto | Señales obtenidas de fuentes confiables, no del cliente | Señal ausente: denegar | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F03 | D · Denegación de servicio | Una señal de contexto no disponible bloquea o abre el acceso | Estrategia de fallo por sensibilidad | Señal ausente: denegar; Modo de fallo en recursos sensibles | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | E · Elevación de privilegios | Acceso directo al recurso evitando el punto de aplicación | El recurso solo acepta tráfico del punto de aplicación | Acceso directo al recurso | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F04 | E · Elevación de privilegios | Una decisión antigua sigue permitiendo el acceso | Vigencia corta de la decisión | Vigencia de la decisión | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F05 | R · Repudio | Decisiones de acceso sin rastro | Evento por decisión con motivo | Datos excluidos del registro | [V06](Validacion.md#v06) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Persona → Proveedor de identidad | Autorización OIDC (código + PKCE) | client_id, code_challenge, state, nonce | 🔒 interno | El proveedor valida credenciales, MFA y redirect URI exacto |
| F07 | Proveedor de identidad → Persona | Respuesta de token | access_token (vida corta), id_token | 🔒 confidencial | El PEP validará firma, emisor, audiencia y expiración |
| F08 | Dispositivo → MDM / EDR | Atestación de dispositivo | device_id, parche, cifrado, EDR activo | 🔒 interno | El MDM firma la atestación y fija su vigencia |
| F01 | Persona → Punto de aplicación (PEP) | HTTPS · solicitud al recurso | identidad, recurso, acción | 🔒 identidad | Ninguna solicitud es de confianza por su origen de red. |
| F09 | Punto de aplicación (PEP) → JWKS | Obtención de claves públicas | kid, JWKS | 🔒 interno | El PEP guarda en caché con expiración y rechaza kid desconocido |
| F02 | Punto de aplicación (PEP) → Punto de decisión (PDP) | Llamada autenticada interna | sujeto, recurso, acción, antigüedad de autenticación, señales | 🔒 identidad | El punto de decisión no confía en lo que declara el cliente; verifica las señales. |
| F03 | Punto de decisión (PDP) → MDM / EDR | Consulta a fuente de contexto | device_id, postura, antigüedad | 🔒 interno | El PDP descarta atestaciones vencidas |
| F10 | Punto de decisión (PDP) → Motor de riesgo | Consulta de riesgo | subject, ip, geografía, nivel de riesgo | 🔒 interno | El PDP trata la ausencia de señal como riesgo, no como permiso |
| F11 | Punto de decisión (PDP) → Punto de aplicación (PEP) | Decisión firmada | decision, reason_code, vigencia, policy_version | 🔒 interno | El PEP aplica solo decisiones vigentes y no cacheadas más allá de su vigencia |
| F04 | Punto de aplicación (PEP) → Aplicación de nóminas | HTTPS autenticado | solicitud ya decidida y vigencia corta | 🔒 identidad | El recurso solo es alcanzable a través del punto de aplicación. |
| F12 | Aplicación de nóminas → Datos | Consulta autenticada | identidad delegada, consulta parametrizada | 🔒 interno | El backend aplica mínimo privilegio sobre la identidad recibida |
| F05 | Punto de decisión (PDP) → SIEM · registro de decisiones | Canal de auditoría autorizado | timestamp (UTC), request_id, sujeto, recurso, acción, decisión, reason_code, policy_version | evento sin secretos | Nunca tokens ni identificadores de dispositivo en claro; verificar cobertura. |
| F13 | Punto de aplicación (PEP) → SIEM · registro de decisiones | Evento de acceso | request_id, sujeto, recurso, resultado | 🔒 interno | Sin tokens ni datos de negocio |
<!-- /atlas:interfaces -->

Ejemplo sintético de la consulta al punto de decisión (los valores son ficticios):

```json
{"subject": "usr-001", "resource": "nomina-api", "action": "read", "device_posture": "compliant", "risk": "low", "auth_age_s": 240}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Decisión por solicitud | `activa` | Punto de decisión | [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · decisión por solicitud (sin contrastar la sección) | sugerido | identificada, sin contrastar con la cláusula | V02 |
| Decisión por defecto | `deny` | Punto de decisión | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3 Access Enforcement (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Dispositivo gestionado para recursos sensibles | `requerido` | Punto de decisión | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V02 |
| Señal ausente: denegar | `denegar` | Punto de decisión | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V04 |
| Modo de fallo en recursos sensibles | `cerrado` | Punto de decisión | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V04 |
| Acceso directo al recurso | `prohibido` | Punto de aplicación | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V03 |
| Vigencia de la decisión | `300 s` | Punto de decisión | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Antigüedad máxima de la autenticación | `900 s` | Punto de decisión | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Datos excluidos del registro | `tokens y serie del dispositivo` | Registro de decisiones | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Decisión por solicitud | `activa` | cada solicitud se evalúa; no hay confianza por pertenecer a una red | Estar dentro da acceso a todo. | Más carga y latencia en el punto de decisión. | V02 |
| Decisión por defecto | `deny` | denegar cuando no hay una regla que permita | Recursos nuevos quedan abiertos. | Un recurso nuevo no es accesible hasta definirle la política. | V01 |
| Dispositivo gestionado para recursos sensibles | `requerido` | para recursos sensibles, el dispositivo debe cumplir una postura mínima | Un dispositivo comprometido accede a recursos sensibles. | Excluye a contratistas y dispositivos personales; se necesita un camino alterno. | V02 |
| Señal ausente: denegar | `denegar` | una señal no disponible no se asume buena; se deniega o degrada según sensibilidad | Una falla de la fuente abre el acceso. | Una falla de la fuente bloquea a usuarios legítimos. | V04 |
| Modo de fallo en recursos sensibles | `cerrado` | si el punto de decisión falla, los recursos sensibles se cierran (criterio a resolver por recurso) | Una caída del punto de decisión abre recursos sensibles. | Una caída del punto de decisión detiene la operación. | V04 |
| Acceso directo al recurso | `prohibido` | el recurso solo acepta tráfico del punto de aplicación | Se evita el control y se llega directo. | Más infraestructura para mantener. | V03 |
| Vigencia de la decisión | `300 s` | corta; el valor equilibra carga y rapidez de reacción (hipótesis) | Un cambio de riesgo no se refleja durante la vigencia. | Más consultas al punto de decisión. | V05 |
| Antigüedad máxima de la autenticación | `900 s` | para recursos sensibles, autenticación reciente; el valor lo fija el riesgo (hipótesis) | Una sesión antigua robada accede a recursos sensibles. | Pide autenticarse con más frecuencia. | V07 |
| Datos excluidos del registro | `tokens y serie del dispositivo` | nunca registrar tokens ni identificadores de dispositivo en claro | El registro expone credenciales o identifica dispositivos. | Menos contexto forense: se compensa con el sujeto y el motivo. | V06 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Punto de aplicación | [Aplicación delante del recurso](config.yaml) | [Acceso directo](Validacion.md#v03)<br>[Dispositivo no cumple](Validacion.md#v02) |
| Punto de decisión | [Política de decisión y contexto](config.yaml) | [Señal ausente](Validacion.md#v04)<br>[Vigencia de la decisión](Validacion.md#v05)<br>[Acceso válido](Validacion.md#v01) |
| Registro de decisiones | [Campos y exclusiones](config.yaml) | [Registro sin secretos](Validacion.md#v06) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado: pasa; se comprobó que falla si se relaja un valor. |


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Punto de decisión no disponible: se aplica la estrategia de fallo definida por recurso (cerrar para lo sensible); documentar la decisión.
- Señal de contexto no disponible: no se asume «cumple»; se degrada o se deniega según la sensibilidad.
- Cambio de postura del dispositivo durante la sesión: la vigencia corta obliga a reevaluar.
- Falsos positivos: un canal de excepciones con caducidad, registrado.

## Riesgo residual y límites

- **Calidad de las señales:** la decisión es tan buena como sus señales; un dispositivo comprometido puede declarar un buen estado.
- **Disponibilidad:** el punto de decisión se vuelve crítico; su caída afecta al acceso.
- **Alcance:** no sustituye la autenticación fuerte ni la segmentación de red; es una capa adicional.
- **Valores:** vigencias y umbrales son hipótesis de laboratorio; referencias sin contrastar; ninguna prueba se ejecutó.
- **Supuestos:** hay un inventario de recursos con sensibilidad asignada y una fuente fiable de estado del dispositivo.

## Adopción

1. Inventariar los recursos y asignarles una sensibilidad.
2. Elegir uno o dos recursos de alto valor como piloto.
3. Definir las señales de contexto disponibles y su fiabilidad.
4. Desplegar el punto de aplicación delante del recurso y operar primero en modo observación.
5. Pasar a modo de aplicación recurso por recurso con un canal de excepciones.
6. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final): arquitectura Zero Trust (puntos de decisión y de aplicación, decisión por solicitud). Correspondencia temática, sin contrastar.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-3, AC-2 y AC-17. Controles contrastados con el catálogo OSCAL de NIST (Rev. 5.2.0).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
