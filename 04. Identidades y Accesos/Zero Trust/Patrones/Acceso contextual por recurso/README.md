# Acceso contextual por recurso (Zero Trust)

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución contra entornos reales. Cada solicitud de acceso se decide por recurso, con la identidad y el contexto del momento, no por pertenecer a una red; no prescribe un producto.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-22, citas de NIST SP 800-207, NIST SP 800-53, RFC 8725 y la hoja de Logging de OWASP leídas contra su texto por un agente (ola 2, tanda 1); sin revisión humana ni revisión independiente |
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
| F11 | Punto de decisión (PDP) → Punto de aplicación (PEP) | Decisión del PDP | decision, reason_code, vigencia, policy_version | 🔒 interno | El PEP aplica solo decisiones vigentes y no cacheadas más allá de su vigencia |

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

## El recorrido de una petición

Una persona se autentica y su navegador pide un recurso. El PEP valida el token (firma, emisor, audiencia y vencimiento) y pregunta al PDP. El PDP cruza la identidad con la postura que informa el MDM, el riesgo del motor de riesgo y la sensibilidad del recurso, y responde permitir, denegar o exigir autenticación reciente. Sin regla, sin señal o con la decisión vencida, el resultado es denegar. Si el PEP permite, el recurso solo acepta ese tráfico y consulta los datos con la identidad delegada. PDP y PEP dejan un evento con el mismo `request_id`. Los controles de cada etapa, en el orden en que actúan:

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
  c2_3["Señales de contexto de fuentes autenticadas"]:::ctl
  c2_4["Vigencia máxima de la atestación de postura"]:::ctl
  c2_5["Bloqueo por riesgo alto"]:::ctl
  c2_6["Antigüedad máxima de la autenticación"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3 ~~~ c2_4 ~~~ c2_5 ~~~ c2_6
 end
 subgraph S3["3 · Decidir y aplicar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Validación del token en el PEP"]:::ctl
  c3_2["Decisión por defecto"]:::ctl
  c3_3["Acceso directo al recurso"]:::ctl
  c3_4["Identidad delegada hasta los datos"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3 ~~~ c3_4
 end
 subgraph S4["4 · Vigencia corta"]
  direction TB
  sp4[" "]:::sep
  c4_1["Vigencia de la decisión"]:::ctl
  c4_2["Modo de fallo en recursos sensibles"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 subgraph S5["5 · Registrar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Registro sin secretos"]:::ctl
  c5_2["Campos del evento de decisión"]:::ctl
  sp5 ~~~ c5_1 ~~~ c5_2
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
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c2_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c2_5 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c2_6 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/Validacion.md#v11" "Abrir en el repositorio" _blank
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
  g1_5["Token vencido o de otro destinatario"]:::amen
  g1_6["Atestación de postura vencida"]:::amen
  g1_7["Cuenta robada con riesgo alto"]:::amen
  g1_8["Identidad de servicio demasiado amplia"]:::amen
  g1_9["Sesión antigua"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9
 end
 subgraph G2["Fundamentos (NIST SP 800-207, SP 800-53, RFC 8725 y hoja de Logging contrastados con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-207 · Zero Trust"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_3["RFC 8725 · secciones 3.8 y 3.9"]:::fund
  g2_4["OWASP Logging Cheat Sheet · Data to exclude"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4
 end
 subgraph G3["Fundamentos (NIST SP 800-207, SP 800-53, RFC 8725 y hoja de Logging contrastados con su texto)"]
  direction TB
  gsp3[" "]:::sep
  g3_1["NIST SP 800-207 · Zero Trust"]:::fund
  g3_2["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g3_3["RFC 8725 · secciones 3.8 y 3.9"]:::fund
  g3_4["OWASP Logging Cheat Sheet · Data to exclude"]:::fund
  gsp3 ~~~ g3_1 ~~~ g3_2 ~~~ g3_3 ~~~ g3_4
 end
 G1 ~~~ G2 ~~~ G3
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g3_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g3_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g3_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g3_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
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
|  | Señales de contexto de fuentes autenticadas | [Validacion.md#v10](Validacion.md#v10) |
|  | Vigencia máxima de la atestación de postura | [Validacion.md#v09](Validacion.md#v09) |
|  | Bloqueo por riesgo alto | [Validacion.md#v12](Validacion.md#v12) |
|  | Antigüedad máxima de la autenticación | [Validacion.md#v07](Validacion.md#v07) |
| 3 · Decidir y aplicar | Validación del token en el PEP | [Validacion.md#v08](Validacion.md#v08) |
|  | Decisión por defecto | [Validacion.md#v01](Validacion.md#v01) |
|  | Acceso directo al recurso | [Validacion.md#v03](Validacion.md#v03) |
|  | Identidad delegada hasta los datos | [Validacion.md#v13](Validacion.md#v13) |
| 4 · Vigencia corta | Vigencia de la decisión | [Validacion.md#v05](Validacion.md#v05) |
|  | Modo de fallo en recursos sensibles | [Validacion.md#v04](Validacion.md#v04) |
| 5 · Registrar | Registro sin secretos | [Validacion.md#v06](Validacion.md#v06) |
|  | Campos del evento de decisión | [Validacion.md#v11](Validacion.md#v11) |

**Amenazas cubiertas:** [Sesión robada desde otro dispositivo](Validacion.md#v02) · [Acceso directo al recurso](Validacion.md#v03) · [Señales manipuladas o ausentes](Validacion.md#v04) · [Decisiones antiguas](Validacion.md#v05) · [Token vencido o de otro destinatario](Validacion.md#v08) · [Atestación de postura vencida](Validacion.md#v09) · [Cuenta robada con riesgo alto](Validacion.md#v12) · [Identidad de servicio demasiado amplia](Validacion.md#v13) · [Sesión antigua](Validacion.md#v07)

**Fundamentos (NIST SP 800-207, SP 800-53, RFC 8725 y hoja de Logging contrastados con su texto):** [NIST SP 800-207 · Zero Trust](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [RFC 8725 · secciones 3.8 y 3.9](README.md#estándares-y-fundamentos-técnicos) · [OWASP Logging Cheat Sheet · Data to exclude](README.md#estándares-y-fundamentos-técnicos)

**Fundamentos (NIST SP 800-207, SP 800-53, RFC 8725 y hoja de Logging contrastados con su texto):** [NIST SP 800-207 · Zero Trust](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [RFC 8725 · secciones 3.8 y 3.9](README.md#estándares-y-fundamentos-técnicos) · [OWASP Logging Cheat Sheet · Data to exclude](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F08 | S · Suplantación | Un dispositivo se presenta como gestionado con datos que no se pueden autenticar | La identidad del dispositivo sale de credenciales de la empresa y la atestación la firma el MDM; no se aceptan identificadores sin autenticar | Señales de contexto de fuentes autenticadas | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Sesión robada usada desde otro dispositivo | Decisión por solicitud con contexto del dispositivo | Decisión por solicitud; Dispositivo gestionado para recursos sensibles | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Un token vencido, emitido para otro destinatario o firmado con otra clave se acepta en el PEP | El PEP valida firma, emisor, audiencia y vencimiento antes de consultar al PDP | Validación del token en el PEP | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Un recurso nuevo sin regla definida queda accesible para cualquier solicitud autenticada | Sin regla que permita, el PDP deniega con reason_code default_deny | Decisión por defecto | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F09 | T · Manipulación | El PEP acepta una clave que no pertenece al emisor (kid desconocido o JWKS de otro origen) | Solo se usan las claves publicadas por el emisor configurado; un kid desconocido se rechaza | Validación del token en el PEP | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | El cliente manipula las señales de contexto | Las señales salen de fuentes autenticadas (MDM, motor de riesgo); lo que declara el cliente se ignora | Señales de contexto de fuentes autenticadas | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F02 | S · Suplantación | Una sesión robada y antigua accede a un recurso sensible sin volver a autenticarse | Para recursos sensibles se exige una autenticación más reciente que el máximo | Antigüedad máxima de la autenticación | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F03 | D · Denegación de servicio | Una señal de contexto no disponible bloquea o abre el acceso | Estrategia de fallo por sensibilidad | Señal ausente: denegar; Modo de fallo en recursos sensibles | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F03 | T · Manipulación | Se acepta una atestación de postura vencida o reutilizada | El PDP descarta atestaciones que superan la vigencia máxima | Vigencia máxima de la atestación de postura | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F10 | S · Suplantación | Una cuenta con credenciales robadas opera con un patrón anómalo y sigue accediendo | Se bloquea el acceso cuando el motor de riesgo reporta riesgo alto | Bloqueo por riesgo alto | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F04 | E · Elevación de privilegios | Acceso directo al recurso evitando el punto de aplicación | El recurso solo acepta tráfico del punto de aplicación | Acceso directo al recurso | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F04 | E · Elevación de privilegios | Una decisión antigua sigue permitiendo el acceso | Vigencia corta de la decisión | Vigencia de la decisión | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F12 | E · Elevación de privilegios | La aplicación consulta los datos con una identidad propia más amplia que la de la persona | La consulta lleva la identidad delegada y el backend aplica mínimo privilegio | Identidad delegada hasta los datos | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F05 | R · Repudio | Decisiones de acceso sin rastro o sin los campos para explicarlas | Evento por decisión con los campos mínimos y el motivo | Campos del evento de decisión | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F05 | I · Divulgación de información | Tokens o identificadores de dispositivo quedan en el registro | Campos excluidos del evento | Datos excluidos del registro | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F13 | R · Repudio | El PEP aplica o niega un acceso sin un evento que se pueda correlacionar con la decisión del PDP | El evento del PEP lleva el mismo request_id que el de la decisión | Campos del evento de decisión | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) por flujo.** F01 (persona a PEP), F02 (PEP a PDP), F03 (PDP a MDM), F04 (PEP a recurso), F05 y F13 (PDP y PEP al registro), F08 (dispositivo a MDM), F09 (PEP a JWKS), F10 (PDP a motor de riesgo) y F12 (aplicación a datos) cruzan zonas, tocan identidad o llevan datos sensibles: los diez tienen al menos una fila STRIDE con parámetro y caso. F12 tiene ambos extremos en la zona «Recursos protegidos» y se analiza por llevar datos sensibles e identidad. F06, F07 y F11 quedan declarados en «Flujos sin análisis STRIDE».

**Filas que comparten parámetro.** «Validación del token en el PEP» (V08) respalda dos filas: F01 (token vencido, de otro destinatario o firmado con otra clave) y F09 (clave que no es del emisor), porque ambas se comprueban con el mismo caso. «Señales de contexto de fuentes autenticadas» (V10) respalda F02 (el cliente manipula las señales) y F08 (un dispositivo se presenta como gestionado). «Campos del evento de decisión» (V11) respalda F05 y F13, que son dos eventos de un mismo acceso.

### Flujos sin análisis STRIDE

| Flujo | Razón declarada en `arquitectura.json` | Riesgo residual |
|---|---|---|
| F06 · login OIDC + PKCE + MFA | La autenticación primaria está fuera del alcance y la cubre «Federación OIDC por emisor y cliente» | Un fallo en el login no tiene parámetro ni caso en este patrón |
| F07 · token de acceso corto | La emisión y la vida del token son del proveedor de identidad y de la federación; este patrón valida el token recibido (V08) y no fija su vigencia (decisión abierta de ADR-009) | Robo del token en el navegador; solo se acota con la antigüedad de autenticación (V07) |
| F11 · decisión del PDP al PEP | PDP y PEP están en la misma zona y no cruzan un límite; la reutilización de una decisión vencida se analiza en F04 (V05) | La manipulación de la decisión entre PDP y PEP no tiene parámetro ni caso; «Decisión firmada» queda como descripción de la interfaz sin prueba |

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
| F11 | Punto de decisión (PDP) → Punto de aplicación (PEP) | Decisión del PDP | decision, reason_code, vigencia, policy_version | 🔒 interno | El PEP aplica solo decisiones vigentes y no cacheadas más allá de su vigencia |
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
| Decisión por solicitud | `activa` | Punto de decisión | [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · Sección 2, definición operativa: Zero Trust busca «minimize uncertainty in enforcing accurate, least privilege per-request access decisions»; sección 2.1, principio 3: el acceso se concede por sesión, y la autenticación y autorización a un recurso «will not automatically grant access to a different resource». Cobertura parcial: el texto habla de decisión por solicitud en la definición y por sesión en el principio 3; no fija una frecuencia (contrastada con el texto de la publicación, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Decisión por defecto | `deny` | Punto de decisión | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3 Access Enforcement: aplicar las autorizaciones aprobadas; no dice qué hacer cuando no hay regla (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · Sección 3.3.1: un algoritmo de confianza basado en criterios concede el acceso «only if all the criteria are met»; en otro caso «the request is denied, or access privileges are reduced». Cobertura parcial: describe qué pasa si no se cumplen los criterios, no una denegación por defecto de recursos sin regla (contrastada con el texto de la publicación, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Dispositivo gestionado para recursos sensibles | `requerido` | Punto de decisión | [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · Sección 2.1, principio 5: los activos «not managed by the enterprise may be treated differently (including denial of all connections to enterprise resources)» y los dispositivos personales pueden acceder a algunos recursos pero no a otros; sección 3.4.1, requisito 2: distinguir los activos de la empresa y su postura. Cobertura parcial: admite tratar distinto a los no gestionados, no exige gestión para los recursos sensibles (contrastada con el texto de la publicación, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Señal ausente: denegar | `denegar` | Punto de decisión | [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · Sección 7.3: el conocimiento incompleto «will most often lead to a business process failure where the PE denies requests due to insufficient information». Cobertura parcial: lo describe como consecuencia; el texto no prescribe denegar cuando falta una señal (contrastada con el texto de la publicación, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Modo de fallo en recursos sensibles | `cerrado` | Punto de decisión | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V04 |
| Acceso directo al recurso | `prohibido` | Punto de aplicación | [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · Sección 3.4.1, requisito 4: «Enterprise resources should not be reachable without accessing a PEP»; los recursos aceptan conexiones solo después de autenticar y autorizar al cliente (contrastada con el texto de la publicación, leído el 2026-12-22); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7 Boundary Protection: conectar a redes o sistemas externos solo mediante interfaces gestionadas. Cobertura parcial: habla de interfaces gestionadas en la frontera, no de que un recurso interno rechace el tráfico que no venga del PEP (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Vigencia de la decisión | `300 s` | Punto de decisión | [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · Sección 2.1, principio 6: la autenticación y autorización son dinámicas y hay «continually reevaluating trust in ongoing communication», con reautenticación y reautorización según la política (por ejemplo por tiempo); sección 3.3: el PA puede terminar la conexión «after a time-out». Cobertura parcial: no da un valor; 300 s es hipótesis de laboratorio (contrastada con el texto de la publicación, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Antigüedad máxima de la autenticación | `900 s` | Punto de decisión | [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · Sección 2.1, principio 3: la confianza en quien pide se evalúa antes de conceder el acceso, que puede ser «sometime recently» para la transacción; principio 6: reautenticación por tiempo según la política. Cobertura parcial: no da un valor; 900 s es hipótesis de laboratorio (contrastada con el texto de la publicación, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Datos excluidos del registro | `tokens y serie del dispositivo` | Registro de decisiones | [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · «Data to exclude»: lo que «usually» no debe registrarse directamente y sí quitarse, enmascararse o cifrarse incluye «Access tokens» y «Session identification values». No nombra el número de serie de un dispositivo, que es criterio del patrón (contrastada con el texto de la hoja, leído el 2026-12-22; uso sujeto a ADR-009); [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · Sección 5.5: los datos de monitoreo y de tráfico almacenados se vuelven un objetivo para los atacantes («that data becomes a target for attackers») y deben protegerse. Cobertura parcial: no dice qué campos excluir (contrastada con el texto de la publicación, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Validación del token en el PEP | `firma, emisor, audiencia y vencimiento` | Punto de aplicación | [IETF RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.html) · Sección 3.8: cuando el JWT trae «iss», la aplicación debe validar que las claves usadas pertenecen al emisor y rechazarlo si no; sección 3.9: si el emisor emite para varias aplicaciones, la aplicación debe validar la audiencia y rechazar el JWT cuando falta o no es la suya. Cobertura parcial: el RFC 8725 no trata el vencimiento («exp», RFC 7519, no registrada) (contrastada con el texto del RFC, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Vigencia máxima de la atestación de postura | `600 s` | Punto de decisión | [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · Sección 2.1, principio 5: la empresa evalúa la postura del activo al evaluar la solicitud de un recurso; sección 3.4.1, requisito 2: distinguir la «current security posture» del dispositivo. Cobertura parcial: pide postura actual, sin dar una vigencia; 600 s es hipótesis de laboratorio (contrastada con el texto de la publicación, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Señales de contexto de fuentes autenticadas | `el cliente no declara su contexto` | Punto de decisión | [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · Sección 3.4.1, requisito 2: la postura del dispositivo se determina «by enterprise-issued credentials and not using information that cannot be authenticated information (e.g., network MAC addresses that can be spoofed)» (contrastada con el texto de la publicación, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Campos del evento de decisión | `ocho campos` | Registro de decisiones | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3 Content of Audit Records: tipo de evento, cuándo, dónde, fuente, resultado e identidad de los sujetos u objetos asociados; no nombra «request_id», «reason_code» ni la versión de política (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · Sección 3, componente policy engine: «makes and logs the decision (as approved, or denied)». Cobertura parcial: no lista campos (contrastada con el texto de la publicación, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
| Bloqueo por riesgo alto | `activo` | Punto de decisión | [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · Sección 3.3.1: un algoritmo contextual puede detectar patrones atípicos y «deviations from this behavior could trigger additional authentication checks or resource request denials»; sección 5.3: puede «deny the compromised account or insider threat access to sensitive resources». Cobertura parcial: no define qué es riesgo alto ni exige bloquear (contrastada con el texto de la publicación, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
| Identidad delegada hasta los datos | `requerida` | Punto de aplicación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6 Least Privilege: permitir solo los accesos autorizados que los usuarios, o los procesos que actúan en su nombre, necesitan para sus tareas. Cobertura parcial: no habla de propagar la identidad hasta la base de datos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · Sección 2.1, principio 3: el acceso se concede con «the least privileges needed to complete the task» (contrastada con el texto de la publicación, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V13 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Decisión por solicitud | La definición operativa de SP 800-207 habla de decisiones «per-request» y el principio 3 de acceso por sesión; ninguno fija una frecuencia. El valor `activa` es criterio del patrón |
| Decisión por defecto | AC-3 no dice qué hacer sin regla. SP 800-207 (3.3.1) describe que un algoritmo basado en criterios concede solo si se cumplen todos y, si no, niega o reduce privilegios; no habla de recursos sin regla |
| Dispositivo gestionado para recursos sensibles | El principio 5 admite tratar distinto a los activos no gestionados, hasta negarles todo; no exige gestión para los recursos sensibles |
| Señal ausente: denegar | La sección 7.3 describe que el conocimiento incompleto hace que el PE niegue; es una consecuencia, no una regla |
| Modo de fallo en recursos sensibles | **Hipótesis.** SP 800-207 (5.1 y 5.2) trata la caída del PE o del PA como riesgo de disponibilidad y propone replicar; no dice cerrar o abrir según la sensibilidad |
| Acceso directo al recurso | El requisito 4 de 3.4.1 lo dice casi literal; SC-7 apoya solo en general |
| Vigencia de la decisión | El principio 6 pide reevaluar la confianza y reautenticar según la política, por ejemplo por tiempo; no da un valor. 300 s es hipótesis de laboratorio |
| Antigüedad máxima de la autenticación | El principio 3 habla de autenticación «sometime recently» y el 6 de reautenticación por tiempo; no da un valor. 900 s es hipótesis de laboratorio |
| Datos excluidos del registro | La hoja de Logging nombra tokens y valores de identificación de sesión; no nombra el número de serie del dispositivo. Uso de la hoja sujeto a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md) |
| Validación del token en el PEP | RFC 8725 respalda emisor (3.8) y audiencia (3.9); no trata el vencimiento (`exp` es de RFC 7519, no registrada) |
| Vigencia máxima de la atestación de postura | SP 800-207 pide evaluar la postura actual; no da una vigencia. 600 s es hipótesis de laboratorio |
| Señales de contexto de fuentes autenticadas | El requisito 2 de 3.4.1 lo dice: la postura se determina con credenciales de la empresa y no con datos que no se pueden autenticar |
| Campos del evento de decisión | AU-3 pide tipo, cuándo, dónde, fuente, resultado e identidad; no nombra `request_id`, `reason_code` ni la versión de política |
| Bloqueo por riesgo alto | SP 800-207 (3.3.1 y 5.3) dice que un algoritmo contextual puede disparar autenticación adicional o negar; no define riesgo alto ni exige bloquear |
| Identidad delegada hasta los datos | AC-6 y el principio 3 piden mínimo privilegio; ninguno habla de propagar la identidad hasta la base de datos |

Queda una hipótesis declarada, «Modo de fallo en recursos sensibles». Los demás parámetros tienen una cláusula leída con la cobertura parcial dicha en la cita; los valores numéricos (300 s, 900 s, 600 s) siguen siendo hipótesis de laboratorio.

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Decisión por solicitud | `activa` | cada solicitud se evalúa; no hay confianza por pertenecer a una red | Estar dentro da acceso a todo. | Más carga y latencia en el punto de decisión. | V02 |
| Decisión por defecto | `deny` | denegar cuando no hay una regla que permita | Recursos nuevos quedan abiertos. | Un recurso nuevo no es accesible hasta definirle la política. | V01 |
| Dispositivo gestionado para recursos sensibles | `requerido` | para recursos sensibles, el dispositivo debe cumplir una postura mínima | Un dispositivo comprometido accede a recursos sensibles. | Excluye a contratistas y dispositivos personales; se necesita un camino alterno. | V02 |
| Señal ausente: denegar | `denegar` | una señal no disponible no se asume buena; se deniega o degrada según sensibilidad | Una falla de la fuente abre el acceso. | Una falla de la fuente bloquea a usuarios legítimos. | V04 |
| Modo de fallo en recursos sensibles | `cerrado` | si el punto de decisión falla, los recursos sensibles se cierran (criterio a resolver por recurso); 800-207 (sección 5.2) trata la caída del PE o del PA como riesgo de disponibilidad y propone replicar, sin decir cerrar o abrir | Una caída del punto de decisión abre recursos sensibles. | Una caída del punto de decisión detiene la operación. | V04 |
| Acceso directo al recurso | `prohibido` | el recurso solo acepta tráfico del punto de aplicación | Se evita el control y se llega directo. | Más infraestructura para mantener. | V03 |
| Vigencia de la decisión | `300 s` | corta; el valor equilibra carga y rapidez de reacción (hipótesis) | Un cambio de riesgo no se refleja durante la vigencia. | Más consultas al punto de decisión. | V05 |
| Antigüedad máxima de la autenticación | `900 s` | para recursos sensibles, autenticación reciente; el valor lo fija el riesgo (hipótesis) | Una sesión antigua robada accede a recursos sensibles. | Pide autenticarse con más frecuencia. | V07 |
| Datos excluidos del registro | `tokens y serie del dispositivo` | nunca registrar tokens ni identificadores de dispositivo en claro | El registro expone credenciales o identifica dispositivos. | Menos contexto forense: se compensa con el sujeto y el motivo. | V06 |
| Validación del token en el PEP | `firma, emisor, audiencia y vencimiento` | el PEP rechaza con 401 un token con firma que no corresponde al emisor, emisor o audiencia distintos, vencido o con un kid que no pertenece al emisor | Un token de otro servicio, vencido o firmado con otra clave abre el recurso. | Un error de configuración del emisor o la audiencia rechaza a todos los usuarios; la rotación de claves exige que el PEP renueve las claves a tiempo. | V08 |
| Vigencia máxima de la atestación de postura | `600 s` | corta; una atestación más antigua que el máximo se descarta y cuenta como señal ausente (el valor equilibra carga del MDM y frescura) | Una atestación vieja o reutilizada hace pasar por conforme a un dispositivo que dejó de serlo. | Más consultas al MDM y más denegaciones si el agente del dispositivo reporta con retraso. | V09 |
| Señales de contexto de fuentes autenticadas | `el cliente no declara su contexto` | la postura y el riesgo vienen del MDM y del motor de riesgo; una cabecera o un campo que el cliente declare sobre su postura se ignora | El cliente se declara conforme y de bajo riesgo para pasar la política. | Los dispositivos sin agente ni credencial de la empresa no obtienen acceso a recursos sensibles hasta tener un camino alterno. | V10 |
| Campos del evento de decisión | `ocho campos` | timestamp, request_id, sujeto, recurso, acción, decisión, reason_code y policy_version; el PEP repite el request_id de la decisión | No se puede explicar ni correlacionar un acceso entre el PDP y el PEP. | Más volumen en el registro y más datos del sujeto que proteger. | V11 |
| Bloqueo por riesgo alto | `activo` | un nivel de riesgo alto del motor de riesgo niega el acceso a recursos sensibles (el umbral lo define el dueño del motor) | Una cuenta comprometida con comportamiento anómalo sigue operando. | Falsos positivos bloquean a usuarios legítimos; hace falta un canal de excepciones con caducidad. | V12 |
| Identidad delegada hasta los datos | `requerida` | la aplicación consulta los datos con la identidad de la persona (o un token delegado acotado) y no con una cuenta de servicio que ve todo | Un fallo de la aplicación expone los datos de todas las personas. | Cada consulta exige propagar la identidad y mantener permisos por persona en el backend. | V13 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Punto de aplicación | [Aplicación delante del recurso](config.yaml) | [Acceso directo](Validacion.md#v03)<br>[Dispositivo no cumple](Validacion.md#v02)<br>[Token inválido](Validacion.md#v08)<br>[Identidad delegada](Validacion.md#v13) |
| Punto de decisión | [Política de decisión y contexto](config.yaml) | [Señal ausente](Validacion.md#v04)<br>[Vigencia de la decisión](Validacion.md#v05)<br>[Acceso válido](Validacion.md#v01)<br>[Atestación vencida](Validacion.md#v09)<br>[Señal declarada por el cliente](Validacion.md#v10)<br>[Riesgo alto](Validacion.md#v12)<br>[Autenticación antigua](Validacion.md#v07) |
| Registro de decisiones | [Campos y exclusiones](config.yaml) | [Registro sin secretos](Validacion.md#v06)<br>[Campos del evento](Validacion.md#v11) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado sin conexión el 2026-12-22: 40 verificaciones pasan (21 reglas, 15 de parámetro a caso y 4 de coherencia). En copias con un valor relajado cada vez (`decision.per_request`, `default_decision`, `decision_ttl_seconds`, `fail_mode_sensitive`, `missing_signal`, las cinco comprobaciones de `token`, `require_managed_device_for_sensitive`, `max_auth_age_seconds`, `block_on_high_risk`, `posture_max_age_seconds`, `accept_client_declared_signals`, `sensitivity_assigned`, `direct_access_bypassing_pep`, `delegated_identity_to_data`, `audit.exclude` y `audit.fields` con `access_token` agregado y sin los campos mínimos), una regla falla por cada modificación, veintiuna en total. |
| [`pruebas/test_pdp_pep_simulado.py`](pruebas/test_pdp_pep_simulado.py) | Escrito a mano, no generado. Levanta un PEP, un PDP y un recurso simulados en 127.0.0.1 que leen `config.yaml`, con tokens sintéticos firmados con HMAC y un JWKS simulado, un MDM y un motor de riesgo de diccionario y un reloj que mueve la prueba. Comprueba por HTTP el criterio de V01 a V13; cada prueba exige que las variantes defectuosas (decisión por defecto abierta, confianza por la red, sin dispositivo gestionado, acceso directo, señal ausente abierta, PDP abierto, vigencia sin límite, secretos en el registro, autenticación sin máximo, cinco validaciones del token omitidas, atestación sin vigencia, señales del cliente aceptadas, evento incompleto, riesgo alto sin bloqueo, cuenta de servicio amplia) incumplan el criterio. | Ejecutado sin conexión el 2026-12-22: 14 pruebas pasan (el conjunto conforme cumple y cada defectuoso incumple). No prueba ningún producto ni entorno real. |

Casos que siguen en parte manuales contra un entorno real (modo «Parcial»): la segmentación de red real de V03, la caída real de las fuentes y del PDP de V04, los eventos reales del SIEM de V06 y V11, y la rotación de claves de un emisor real de V08. El simulador no usa JWT reales ni emisor. No se ejecutó nada contra un entorno real.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_pdp_pep_simulado.py -v   # offline, PEP y PDP simulados en 127.0.0.1
```

## Operación y escenarios de fallo

- Punto de decisión no disponible: se aplica la estrategia de fallo definida por recurso (cerrar para lo sensible); documentar la decisión.
- Señal de contexto no disponible: no se asume «cumple»; se degrada o se deniega según la sensibilidad.
- Cambio de postura del dispositivo durante la sesión: la vigencia corta obliga a reevaluar; dentro de la vigencia se reutiliza la decisión anterior (V05).
- Atestación de postura vencida: cuenta como señal ausente y se deniega (V09).
- Token inválido (otra audiencia, vencido, emisor o clave ajenos): el PEP responde 401 sin consultar al PDP (V08).
- Autenticación más antigua que el máximo: el recurso sensible exige una nueva (V07).
- Falsos positivos: un canal de excepciones con caducidad, registrado.

## Riesgo residual y límites

- **Calidad de las señales:** la decisión es tan buena como sus señales; un dispositivo comprometido puede declarar un buen estado ante el MDM, y el patrón solo evita que lo declare el cliente (V10).
- **Disponibilidad:** el PDP se vuelve crítico; su caída afecta al acceso (SP 800-207, 5.2). El patrón cierra los recursos sensibles (V04) y no resuelve la réplica del PDP.
- **Alcance:** no sustituye la autenticación fuerte ni la segmentación de red; es una capa adicional.
- **Flujos sin análisis STRIDE:** F06, F07 y F11 (sección «Flujos sin análisis STRIDE»). La decisión entre PDP y PEP no tiene prueba de integridad.
- **Una hipótesis declarada:** «Modo de fallo en recursos sensibles» no tiene cláusula en las fuentes registradas.
- **Vigencias y umbrales:** 300 s, 900 s y 600 s son hipótesis de laboratorio; la fuente no da valores.
- **Riesgo alto:** el patrón no define qué es riesgo alto ni cómo lo calcula el motor de riesgo.
- **Sensibilidad de los recursos:** `resource.sensitivity_assigned` solo afirma que existe; el patrón no tiene parámetro ni caso sobre quién asigna la sensibilidad. Un recurso sin regla se deniega (V01).
- **Identidad delegada:** el patrón no dice cómo se propaga la identidad hasta la base de datos (token delegado, contexto de sesión).
- **`Baseline.md` y `contrato.json`:** son el material original y no coinciden con `arquitectura.json`: el contrato numera F01 a F04 con otros flujos y el baseline fija `signal_max_age` como «contextual», mientras el laboratorio usa 600 s. No se alinearon para no romper sus enlaces e IDs.
- **Dependencias de dominio:** la identificación y emisión de tokens es de «Federación OIDC por emisor y cliente» (dominio 04); el registro de decisiones y la retención dependen del dominio 10 (observabilidad y detección) y la sensibilidad de los datos, del dominio 05. No se editaron.
- **Valores:** hipótesis de laboratorio; las cláusulas de NIST SP 800-207, NIST SP 800-53 (OSCAL 5.2.0), RFC 8725 y la hoja de Logging de OWASP se contrastaron con su texto el 2026-12-22. La hoja de Logging está sujeta a la decisión abierta [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md). Ninguna prueba se ejecutó contra un entorno real.

## Adopción

1. Inventariar los recursos y asignarles una sensibilidad.
2. Elegir uno o dos recursos de alto valor como piloto.
3. Definir las señales de contexto disponibles y su fiabilidad.
4. Desplegar el punto de aplicación delante del recurso y operar primero en modo observación.
5. Pasar a modo de aplicación recurso por recurso con un canal de excepciones.
6. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final): secciones 2 (definición), 2.1 (principios 2, 3, 5 y 6), 3 (PE, PA y PEP), 3.3 y 3.3.1 (algoritmo de confianza), 3.4.1 (requisitos 2 y 4), 5.1 a 5.3, 5.5 y 7.3. Leída el 2026-12-22. El texto habla de decisión por sesión y por solicitud, no da vigencias ni valores y no dice cerrar o abrir si cae el PDP; cobertura parcial dicha en cada cita.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-3, AC-6, SC-7 y AU-3. Texto y guía contrastados con el catálogo OSCAL 5.2.0. AC-3 no dice qué hacer sin regla; AC-6 no habla de la base de datos; AU-3 no nombra `request_id` ni la versión de política.
- [IETF RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.html): secciones 3.8 (emisor) y 3.9 (audiencia). Leída el 2026-12-22. No trata el vencimiento del token.
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): «Data to exclude». Uso sujeto a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md).
- [OSA SP-029 Zero Trust Architecture](../../../../osa/patterns/sp-029.md): la tarjeta lista amenazas con sus controles NIST, sin cláusulas. Correspondencia: T-ZTA-010 (evasión del punto de aplicación; CA-02, SA-08, SC-07, SI-04) con «Acceso directo al recurso» (V03); T-ZTA-009 (envenenamiento del motor de confianza con señales manipuladas; SI-07, AU-09, CA-07, SC-07) con «Señales de contexto de fuentes autenticadas» (V10); T-ZTA-006 (equipo comprometido que accede a recursos sensibles; CM-02, CM-06, SI-07, CM-08) con «Dispositivo gestionado para recursos sensibles» (V02); T-ZTA-007 (secuestro de sesión y robo de token; AC-12, IA-02, SC-23, SI-04) con «Antigüedad máxima de la autenticación» (V07), en parte; T-ZTA-004 (privilegios excesivos; AC-06, AC-02, CM-05, AU-02) con «Identidad delegada hasta los datos» (V13), en parte; AC-03 respalda «Decisión por defecto» (V01) solo en general. OSA no trata la validación del token, la vigencia de la decisión ni de la atestación ni los campos del evento: «Validación del token en el PEP» (V08), «Vigencia de la decisión» (V05), «Vigencia máxima de la atestación de postura» (V09) y «Campos del evento de decisión» (V11) no tienen respaldo en OSA. Correspondencias orientativas.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
