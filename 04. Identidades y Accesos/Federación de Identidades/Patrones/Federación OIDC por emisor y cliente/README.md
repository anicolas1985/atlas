# Federación OIDC por emisor y cliente

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución contra entornos reales. Una aplicación acepta identidades de un emisor externo solo si el emisor, el cliente y la respuesta se validan por completo y la cuenta se vincula por emisor y sujeto; no prescribe un proveedor de identidad.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-22, citas de OpenID Connect Core, RFC 9700, RFC 6749, RFC 8725, NIST SP 800-53 y la hoja de Logging de OWASP leídas contra su texto por un agente (ola 2, tanda 1); sin revisión humana ni revisión independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Flujo de código con PKCE, validación del token de identidad, vínculo de cuenta y sesión local |
| Fuera de alcance | Registro de clientes en el emisor, autorización posterior y federación SAML |

## Aplicabilidad

**Úsalo cuando:** una aplicación delega el inicio de sesión a un proveedor de identidad externo y debe evitar que otro emisor o una respuesta manipulada se acepten como válidos.

**No lo uses (o adáptalo) cuando:** la aplicación no federa identidades, o el emisor ya impone estos controles con evidencia equivalente.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Una aplicación acepta tokens de «cualquier proveedor OIDC conocido». Un atacante monta su propio emisor, crea una cuenta con el correo de la víctima y obtiene un token firmado y válido. La aplicación vincula las cuentas por correo y le abre la sesión de la víctima.

**La idea.** La aplicación acepta solo emisores de una lista explícita y exige el flujo de código con PKCE, estado y nonce. Valida firma, emisor, audiencia y expiración del token, y vincula la cuenta por la pareja emisor y sujeto, nunca por un correo mutable. La sesión es local y del lado del servidor.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El usuario se autentica en el proveedor**

Flujo de código con PKCE: state y nonce ligan la solicitud a esta sesión.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph USU["Usuario y cliente<br/>&nbsp;"]
  A["👤 Usuario en cliente OIDC<br/>la respuesta no es confiable"]
 end
 subgraph IDP["Proveedor OIDC<br/>&nbsp;"]
  AUT["🔑 Endpoint de autorización"]
 end
 A -->|"F05 · solicitud de autorización (código + PKCE)"| AUT
 AUT -->|"F06 · código de autorización 🔒"| A
 style USU fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style IDP fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Usuario en cliente OIDC → Endpoint de autorización | Authorization request | client_id, redirect_uri, state, nonce, code_challenge | 🔒 interno | El redirect URI debe coincidir exactamente |
| F06 | Endpoint de autorización → Usuario en cliente OIDC | Redirección | code, state | 🔒 confidencial | La RP rechaza un state que no es el suyo |

**2. La Relying Party canjea y valida el token**

Canjea el código por el token y valida firma, emisor, audiencia, nonce y expiración.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph USU["Usuario y cliente<br/>&nbsp;"]
  A["👤 Usuario en cliente OIDC<br/>la respuesta no es confiable"]
 end
 subgraph IDP["Proveedor OIDC<br/>&nbsp;"]
  TOK["🎟️ Endpoint de token"]
  JW[/"📜 JWKS<br/>claves públicas"/]
  REG[/"📒 Registro de clientes"/]
 end
 subgraph RPZ["Relying Party<br/>&nbsp;"]
  B["🛡️ Relying Party<br/>emisor, cliente, token"]
 end
 A -->|"F01 · código de autorización con PKCE 🔒"| B
 B -->|"F07 · canje de código + code_verifier 🔒"| TOK
 B -.->|"F08 · obtener claves de firma"| JW
 B -->|"F09 · redirect registrada"| REG
 style USU fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style IDP fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style RPZ fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#0891b2,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Usuario en cliente OIDC → Relying Party | HTTPS, flujo de código con PKCE | code, state, nonce, code_verifier | 🔒 interno; el código es de un solo uso | La aplicación verifica el state, canjea el código con el verificador PKCE y valida firma, emisor, audiencia, expiración y nonce del token de identidad. |
| F07 | Relying Party → Endpoint de token | Token request | code, code_verifier, client_id | 🔒 confidencial | El código es de un solo uso y expira |
| F08 | Relying Party → JWKS | Descubrimiento | kid, JWKS | 🔒 interno | Se acepta solo el emisor configurado |
| F09 | Relying Party → Registro de clientes | Consulta del cliente registrado | client_id y redirect_uri | interno | La redirect_uri del pedido coincide exactamente con la registrada. |

**3. Se abre la sesión local**

Con los claims validados se crea una sesión local corta.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph USU["Usuario y cliente<br/>&nbsp;"]
  A["👤 Usuario en cliente OIDC<br/>la respuesta no es confiable"]
 end
 subgraph RPZ["Relying Party<br/>&nbsp;"]
  B["🛡️ Relying Party<br/>emisor, cliente, token"]
  C[("⚙️ Sesión local<br/>sesión del servidor")]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · sesión local vinculada 🔒"| C
 B -->|"F03 · resultado"| A
 B -.->|"F04 · decisión y correlación"| L
 style USU fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style RPZ fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Relying Party → Sesión local | Sesión del lado del servidor | subject, issuer, session_ref | 🔒 confidencial (sesión) | La aplicación vincula la cuenta por emisor y sujeto; no usa el correo mutable como única identidad. |
| F03 | Relying Party → Usuario en cliente OIDC | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Relying Party → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F09 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Usuario en cliente OIDC<br/>la respuesta no es confiable
 participant n_AUT as 🔑 Endpoint de autorización
 participant n_TOK as 🎟️ Endpoint de token
 participant n_JW as 📜 JWKS<br/>claves públicas
 participant n_REG as 📒 Registro de clientes
 participant n_B as 🛡️ Relying Party<br/>emisor, cliente, token
 participant n_C as ⚙️ Sesión local<br/>sesión del servidor
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_AUT: 1. El usuario se autentica en el proveedor
 n_A->>n_AUT: F05 · solicitud de autorización (código + PKCE)
 n_AUT->>n_A: F06 · código de autorización 🔒
 end
 rect rgb(236,253,245)
 Note over n_A,n_B: 2. La Relying Party canjea y valida el token
 n_A->>n_B: F01 · código de autorización con PKCE 🔒
 n_B->>n_TOK: F07 · canje de código + code_verifier 🔒
 n_B-->>n_JW: F08 · obtener claves de firma
 n_B->>n_REG: F09 · redirect registrada
 end
 rect rgb(255,244,229)
 Note over n_A,n_L: 3. Se abre la sesión local
 n_B->>n_C: F02 · sesión local vinculada 🔒
 n_B->>n_A: F03 · resultado
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una petición

Una persona pide entrar a la aplicación (la Relying Party, RP) con un emisor externo. La RP solo acepta un emisor de su lista, guarda a qué emisor envió la solicitud, genera state, nonce y un verificador PKCE propios y manda a la persona al emisor con una dirección de retorno exacta. El emisor devuelve un código de un solo uso y vida corta, con su identificador de emisor. La RP comprueba que el state y el emisor de la respuesta son los suyos, canjea el código con el verificador, obtiene las claves solo del JWKS de ese emisor y valida firma, emisor, audiencia (su client_id en ese emisor), vencimiento y nonce. Vincula la cuenta por emisor y sujeto, abre la sesión local y deja un evento sin tokens ni códigos. Ante cualquier fallo, la persona ve el mismo mensaje. Los controles de cada etapa:

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Aceptar solo emisores conocidos"]
  direction TB
  sp1[" "]:::sep
  c1_1["Lista explícita de emisores"]:::ctl
  c1_2["Emisor de la respuesta igual al de la solicitud"]:::ctl
  c1_3["Claves del emisor configurado"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3
 end
 subgraph S2["2 · Proteger el código"]
  direction TB
  sp2[" "]:::sep
  c2_1["Dirección de retorno exacta"]:::ctl
  c2_2["PKCE con S256"]:::ctl
  c2_3["State y nonce ligados a la sesión"]:::ctl
  c2_4["Código de autorización de un solo uso"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3 ~~~ c2_4
 end
 subgraph S3["3 · Validar el token"]
  direction TB
  sp3[" "]:::sep
  c3_1["Validación del token de identidad"]:::ctl
  c3_2["Tolerancia de reloj"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Vincular y registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Vínculo por emisor y sujeto"]:::ctl
  c4_2["Datos excluidos del registro"]:::ctl
  c4_3["Respuesta de error genérica"]:::ctl
  c4_4["Campos del evento de decisión"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3 ~~~ c4_4
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c2_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/Validacion.md#v12" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Emisor falso"]:::amen
  g1_2["Código interceptado"]:::amen
  g1_3["Token ajeno o vencido"]:::amen
  g1_4["Toma de cuenta por correo"]:::amen
  g1_5["Confusión de emisor"]:::amen
  g1_6["CSRF de inicio de sesión"]:::amen
  g1_7["Código reutilizado"]:::amen
  g1_8["Claves de otro origen"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8
 end
 subgraph G2["Fundamentos (OpenID Connect Core, RFC 9700, RFC 6749, RFC 8725, NIST SP 800-53 y hoja de Logging contrastados con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["OpenID Connect Core 1.0 · 3.1.3.7 y 5.7"]:::fund
  g2_2["RFC 9700 · 2.1, 2.1.1 y 4.4"]:::fund
  g2_3["RFC 6749 · 4.1.2"]:::fund
  g2_4["RFC 8725 · 3.8 y 3.10"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_6["OWASP Logging Cheat Sheet · Data to exclude"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Aceptar solo emisores conocidos** — _¿El emisor está en la lista?_<br>Si falla: emisores falsos.
- **2 · Proteger el código** — _¿El código solo lo canjea quien lo pidió?_<br>Si falla: código robado.
- **3 · Validar el token** — _¿Firma, emisor, audiencia, vigencia y nonce?_<br>Si falla: tokens ajenos o repetidos.
- **4 · Vincular y registrar** — _¿La cuenta se vincula por emisor y sujeto?_<br>Si falla: toma de cuenta.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Aceptar solo emisores conocidos | Lista explícita de emisores | [Validacion.md#v01](Validacion.md#v01) |
|  | Emisor de la respuesta igual al de la solicitud | [Validacion.md#v08](Validacion.md#v08) |
|  | Claves del emisor configurado | [Validacion.md#v10](Validacion.md#v10) |
| 2 · Proteger el código | Dirección de retorno exacta | [Validacion.md#v02](Validacion.md#v02) |
|  | PKCE con S256 | [Validacion.md#v03](Validacion.md#v03) |
|  | State y nonce ligados a la sesión | [Validacion.md#v07](Validacion.md#v07) |
|  | Código de autorización de un solo uso | [Validacion.md#v09](Validacion.md#v09) |
| 3 · Validar el token | Validación del token de identidad | [Validacion.md#v04](Validacion.md#v04) |
|  | Tolerancia de reloj | [Validacion.md#v04](Validacion.md#v04) |
| 4 · Vincular y registrar | Vínculo por emisor y sujeto | [Validacion.md#v05](Validacion.md#v05) |
|  | Datos excluidos del registro | [Validacion.md#v06](Validacion.md#v06) |
|  | Respuesta de error genérica | [Validacion.md#v11](Validacion.md#v11) |
|  | Campos del evento de decisión | [Validacion.md#v12](Validacion.md#v12) |

**Riesgos cubiertos:** [Emisor falso](Validacion.md#v01) · [Código interceptado](Validacion.md#v03) · [Token ajeno o vencido](Validacion.md#v04) · [Toma de cuenta por correo](Validacion.md#v05) · [Confusión de emisor](Validacion.md#v08) · [CSRF de inicio de sesión](Validacion.md#v07) · [Código reutilizado](Validacion.md#v09) · [Claves de otro origen](Validacion.md#v10)

**Fundamentos (OpenID Connect Core, RFC 9700, RFC 6749, RFC 8725, NIST SP 800-53 y hoja de Logging contrastados con su texto):** [OpenID Connect Core 1.0 · 3.1.3.7 y 5.7](README.md#estándares-y-fundamentos-técnicos) · [RFC 9700 · 2.1, 2.1.1 y 4.4](README.md#estándares-y-fundamentos-técnicos) · [RFC 6749 · 4.1.2](README.md#estándares-y-fundamentos-técnicos) · [RFC 8725 · 3.8 y 3.10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [OWASP Logging Cheat Sheet · Data to exclude](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | T · Manipulación | La solicitud se altera para quitar el code_challenge o usar un método distinto de S256 y dejar el código sin protección | La RP siempre envía code_challenge con S256 y el emisor exige el verificador al canjear | PKCE con S256 | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F06 | S · Suplantación | Un emisor controlado por el atacante o distinto del de la solicitud devuelve la respuesta y la RP envía el código al token endpoint equivocado (confusión de emisor) | La RP guarda el emisor de cada solicitud y aborta si el emisor de la respuesta no coincide | Emisor de la respuesta igual al de la solicitud | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F06 | T · Manipulación | Una respuesta con un state ajeno o repetido inicia la sesión de otra persona (CSRF de inicio de sesión) | State de un solo uso ligado a la sesión del navegador y nonce ligado a la solicitud | State y nonce ligados a la sesión | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Un emisor controlado por el atacante emite un token válido | Lista explícita de emisores permitidos | Lista explícita de emisores | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Código interceptado y canjeado por un tercero | PKCE con S256 | PKCE con S256 | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Un token de identidad vencido, de otra audiencia, de otro emisor, con otro nonce o con firma ajena se acepta | La RP valida firma, emisor, audiencia del cliente registrado en ese emisor, vencimiento con tolerancia acotada y nonce | Validación del token de identidad; Tolerancia de reloj | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F07 | S · Suplantación | Un código ya canjeado, o capturado y retenido, se canjea de nuevo | El emisor acepta el código una sola vez y con vida corta; la RP no lo reutiliza | Código de autorización de un solo uso | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | Las claves de verificación vienen de un origen distinto del emisor configurado (encabezado jku o kid desconocido) | Las claves salen solo del JWKS del emisor de la lista; no se siguen URL del encabezado del token | Claves del emisor configurado | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Toma de cuenta por coincidencia de correo entre emisores | Vincular por emisor y sujeto, no por correo | Vínculo por emisor y sujeto | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta de error genérica | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar con qué emisor y sujeto se abrió cada sesión | Evento correlacionado por decisión con los campos mínimos | Campos del evento de decisión | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F09 | T · Manipulación | Redirección a una dirección manipulada para robar el código | Coincidencia exacta de la dirección de retorno | Dirección de retorno exacta | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) por flujo.** F05 (persona al endpoint de autorización), F06 (respuesta del emisor), F01 (persona a la RP), F07 (RP al token endpoint), F08 (RP al JWKS) y F03 (respuesta a la persona) cruzan zonas y llevan identidad. F02 (RP a la sesión local) y F04 (RP al registro) tienen ambos extremos en la zona «Relying Party» y se analizan porque tocan identidad (vínculo de cuenta) y datos sensibles (registro). Ningún flujo queda sin análisis STRIDE.

**Filas que comparten parámetro.** «Datos excluidos del registro» (V06) respalda una sola fila (F04 I); la fila F04 R usa ahora «Campos del evento de decisión» (V12) y la fila F03 I, «Respuesta de error genérica» (V11): antes las tres citaban el mismo parámetro. «Validación del token de identidad» (V04) y «Tolerancia de reloj» respaldan la fila F01 añadida. «PKCE con S256» (V03) respalda F01 (código interceptado) y F05 (solicitud degradada); «State y nonce ligados a la sesión» (V07), la fila F06 T.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Usuario en cliente OIDC → Endpoint de autorización | Authorization request | client_id, redirect_uri, state, nonce, code_challenge | 🔒 interno | El redirect URI debe coincidir exactamente |
| F06 | Endpoint de autorización → Usuario en cliente OIDC | Redirección | code, state | 🔒 confidencial | La RP rechaza un state que no es el suyo |
| F01 | Usuario en cliente OIDC → Relying Party | HTTPS, flujo de código con PKCE | code, state, nonce, code_verifier | 🔒 interno; el código es de un solo uso | La aplicación verifica el state, canjea el código con el verificador PKCE y valida firma, emisor, audiencia, expiración y nonce del token de identidad. |
| F07 | Relying Party → Endpoint de token | Token request | code, code_verifier, client_id | 🔒 confidencial | El código es de un solo uso y expira |
| F08 | Relying Party → JWKS | Descubrimiento | kid, JWKS | 🔒 interno | Se acepta solo el emisor configurado |
| F02 | Relying Party → Sesión local | Sesión del lado del servidor | subject, issuer, session_ref | 🔒 confidencial (sesión) | La aplicación vincula la cuenta por emisor y sujeto; no usa el correo mutable como única identidad. |
| F03 | Relying Party → Usuario en cliente OIDC | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Relying Party → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F09 | Relying Party → Registro de clientes | Consulta del cliente registrado | client_id y redirect_uri | interno | La redirect_uri del pedido coincide exactamente con la registrada. |
<!-- /atlas:interfaces -->

Ejemplo sintético de una respuesta de autorización (valores ficticios):

```json
{"code": "<redacted>", "state": "<redacted>", "iss": "https://idp.lab.example", "client_id": "app-lab"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Lista explícita de emisores | `solo emisores aprobados` | Relying Party | [OpenID Connect Core 1.0](https://openid.net/specs/openid-connect-core-1_0.html) · Sección 3.1.3.7, paso 2: el identificador del emisor, normalmente obtenido en el descubrimiento, «MUST exactly match» el claim «iss»; ningún texto de la especificación habla de una lista de emisores (contrastada con el texto de la especificación, leído el 2026-12-22); [IETF RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html) · Sección 4.4.2: cuando un cliente interactúa con dos o más servidores de autorización, «MUST prevent mix-up attacks». La lista explícita es criterio del patrón y no sustituye esa defensa (V08) (contrastada con el texto del RFC, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Dirección de retorno exacta | `coincidencia exacta` | Relying Party | [OpenID Connect Core 1.0](https://openid.net/specs/openid-connect-core-1_0.html) · Sección 3.1.2.1, parámetro redirect_uri: «MUST exactly match one of the Redirection URI values» registrados, con comparación simple de cadenas (RFC 3986, sección 6.2.1) (contrastada con el texto de la especificación, leído el 2026-12-22); [IETF RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html) · Sección 2.1: los servidores de autorización «MUST utilize exact string matching» al comparar las URI de retorno, salvo el puerto en las URI de localhost de aplicaciones nativas (contrastada con el texto del RFC, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| PKCE con S256 | `obligatorio` | Relying Party | [IETF RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html) · Sección 2.1.1: los clientes públicos «MUST use PKCE», para los confidenciales es «RECOMMENDED»; los clientes deben usar métodos que no expongan el verificador y «Currently, S256 is the only such method»; el servidor debe rechazar un verificador sin code_challenge previo (sección 4.8.2). Cobertura parcial: para un cliente confidencial exige menos que «obligatorio»; el valor del patrón es más estricto (contrastada con el texto del RFC, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Validación del token de identidad | `firma, emisor, audiencia, expiración y nonce` | Relying Party | [OpenID Connect Core 1.0](https://openid.net/specs/openid-connect-core-1_0.html) · Sección 3.1.3.7: el cliente valida el emisor («iss»), que «aud» contenga su client_id registrado en ese emisor, la firma con las claves del emisor, que la hora actual sea anterior a «exp» y que el «nonce» coincida con el de la solicitud. Cobertura parcial: el texto admite validar la firma o confiar en TLS cuando el token llega directo del token endpoint; el patrón siempre valida la firma (contrastada con el texto de la especificación, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Vínculo por emisor y sujeto | `par emisor y sujeto` | Sesión local | [OpenID Connect Core 1.0](https://openid.net/specs/openid-connect-core-1_0.html) · Sección 5.7: «sub» e «iss» usados juntos son los únicos claims en los que la RP puede confiar como identificador estable; «email» y otros claims «MUST NOT be used as unique identifiers» (contrastada con el texto de la especificación, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · «Data to exclude»: lo que «usually» no debe registrarse directamente e incluye «Access tokens», «Session identification values» y «Authentication passwords». No nombra el código de autorización (contrastada con el texto de la hoja, leído el 2026-12-22; uso sujeto a ADR-009) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| State y nonce ligados a la sesión | `state de un solo uso y nonce obligatorios` | Relying Party | [IETF RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html) · Sección 2.1: el cliente debe prevenir el CSRF; en flujos OpenID Connect «the nonce parameter provides CSRF protection», y en otro caso se usan tokens CSRF de un solo uso en state «securely bound to the user agent» (contrastada con el texto del RFC, leído el 2026-12-22); [OpenID Connect Core 1.0](https://openid.net/specs/openid-connect-core-1_0.html) · Sección 3.1.3.7: si se envió un nonce, el claim «MUST be present» y se compara con el enviado; la RP «SHOULD» comprobar la repetición. Sección 3.1.2.1: el state «RECOMMENDED» se liga normalmente a una cookie del navegador (contrastada con el texto de la especificación, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Emisor de la respuesta igual al de la solicitud | `issuer_in_response` | Relying Party | [IETF RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html) · Sección 4.4.2: cuando el cliente interactúa con dos o más servidores de autorización «MUST prevent mix-up attacks» y debe guardar, por solicitud, el emisor al que la envió; sección 4.4.2.1: «the client MUST compare the received issuer identifier to the stored issuer identifier. If there is a mismatch, the client MUST abort the interaction». El mecanismo del parámetro iss es RFC 9207, no registrada (contrastada con el texto del RFC, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Código de autorización de un solo uso | `un solo uso y vida máxima de 60 s` | Relying Party | [IETF RFC 6749](https://www.rfc-editor.org/rfc/rfc6749.html) · Sección 4.1.2: el código «MUST expire shortly after it is issued»; «A maximum authorization code lifetime of 10 minutes is RECOMMENDED»; «If an authorization code is used more than once, the authorization server MUST deny the request» y «SHOULD revoke (when possible) all tokens previously issued based on that authorization code» (el RFC lo pide como recomendación, cuando sea posible). Cobertura parcial: el máximo recomendado es 10 minutos; los 60 s son hipótesis de laboratorio (contrastada con el texto del RFC, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Claves del emisor configurado | `solo el JWKS del emisor de la lista` | Relying Party | [OpenID Connect Core 1.0](https://openid.net/specs/openid-connect-core-1_0.html) · Sección 3.1.3.7: «The Client MUST use the keys provided by the Issuer» (contrastada con el texto de la especificación, leído el 2026-12-22); [IETF RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.html) · Sección 3.8: la aplicación debe validar que las claves usadas pertenecen al emisor y rechazar el JWT si no; sección 3.10: seguir a ciegas un «jku» o «x5u» puede causar SSRF y la aplicación «SHOULD» comparar la URL con una lista de ubicaciones permitidas (contrastada con el texto del RFC, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Tolerancia de reloj | `60 s` | Relying Party | [OpenID Connect Core 1.0](https://openid.net/specs/openid-connect-core-1_0.html) · Sección 2, claim «exp»: la hora actual «MUST be before» la de expiración, y se puede admitir «some small leeway, usually no more than a few minutes, to account for clock skew». Cobertura parcial: no da un valor; 60 s es hipótesis de laboratorio sujeta a la decisión abierta de ADR-009 (contrastada con el texto de la especificación, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Respuesta de error genérica | `sin detalle de la validación` | Relying Party | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Campos del evento de decisión | `siete campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3 Content of Audit Records: tipo de evento, cuándo, dónde, fuente, resultado e identidad de los sujetos asociados; no nombra «correlation_id», «reason_code» ni la versión de política (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Lista explícita de emisores | OpenID Connect Core (3.1.3.7) pide que el emisor del token coincida exactamente con el identificador del emisor; ninguna fuente pide una lista de emisores permitidos. La lista es criterio del patrón. Antes se citaba OWASP API2, que trata la autenticación de APIs en general y se retiró |
| Dirección de retorno exacta | OpenID Connect Core (3.1.2.1) y RFC 9700 (2.1) lo piden con «MUST»; lo exige el servidor de autorización, no la RP |
| PKCE con S256 | RFC 9700 (2.1.1) exige PKCE a clientes públicos y lo recomienda a los confidenciales; el patrón lo exige a todos. S256 es el único método que no expone el verificador. Antes se citaba IA-13, que no habla de PKCE |
| Validación del token de identidad | OpenID Connect Core (3.1.3.7) lista emisor, audiencia, firma, vencimiento y nonce; admite confiar en TLS en lugar de la firma si el token llega directo del token endpoint, y el patrón valida siempre. Antes se citaba IA-8, que solo pide identificar y autenticar a usuarios externos |
| Vínculo por emisor y sujeto | OpenID Connect Core (5.7) lo dice casi literal; `email` no debe usarse como identificador. Antes se citaba IA-4, que habla de gestionar identificadores del sistema |
| Datos excluidos del registro | La hoja de Logging nombra tokens, identificadores de sesión y contraseñas; no nombra el código de autorización. Antes se citaba AU-3, que dice qué incluir y no qué excluir. Uso de la hoja sujeto a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md) |
| State y nonce ligados a la sesión | RFC 9700 (2.1) y OpenID Connect Core (3.1.3.7 y 3.1.2.1); el state es RECOMMENDED en la especificación y el patrón lo exige junto con el nonce |
| Emisor de la respuesta igual al de la solicitud | RFC 9700 (4.4.2 y 4.4.2.1). El mecanismo del parámetro `iss` es RFC 9207, que no está registrada y no se agrega |
| Código de autorización de un solo uso | RFC 6749 (4.1.2): un solo uso y vencimiento corto; el máximo recomendado es 10 minutos. Los 60 s son hipótesis de laboratorio |
| Claves del emisor configurado | OpenID Connect Core (3.1.3.7) y RFC 8725 (3.8 y 3.10) |
| Tolerancia de reloj | OpenID Connect Core (claim `exp`): «some small leeway, usually no more than a few minutes». No da un valor; 60 s es hipótesis de laboratorio y la decisión del valor sigue abierta en [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md) |
| Respuesta de error genérica | **Hipótesis.** No se encontró cláusula en las fuentes registradas que diga qué mostrar al usuario; OpenID Connect Core define los códigos de error y no cómo presentarlos |
| Campos del evento de decisión | AU-3 pide tipo, cuándo, dónde, fuente, resultado e identidad; no nombra `correlation_id`, `reason_code` ni la versión de política |

Queda una hipótesis declarada, «Respuesta de error genérica». Los demás parámetros tienen una cláusula leída con la cobertura parcial dicha en la cita.

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Lista explícita de emisores | `solo emisores aprobados` | aceptar tokens únicamente de emisores de una lista explícita y administrada | Cualquier emisor puede fabricar identidades que la aplicación acepta. | Una lista rígida retrasa incorporar socios; se resuelve con un proceso de alta, no con comodines. | V01 |
| Dirección de retorno exacta | `coincidencia exacta` | comparar la dirección de retorno carácter por carácter con las registradas, sin comodines | Una dirección manipulada entrega el código a un atacante. | La coincidencia exacta obliga a registrar cada dirección, lo que añade trabajo al desplegar. | V02 |
| PKCE con S256 | `obligatorio` | exigir PKCE con S256 en el flujo de código | Un código interceptado se canjea por otra persona. | Clientes antiguos sin PKCE dejan de funcionar; se migran o se aíslan. | V03 |
| Validación del token de identidad | `firma, emisor, audiencia, expiración y nonce` | validar todos los campos antes de aceptar; nonce ligado a la sesión que inició el flujo | Un token ajeno, vencido o reutilizado se acepta. | Tolerancias de reloj muy estrechas rechazan tokens válidos; se acotan en segundos. | V04 |
| Vínculo por emisor y sujeto | `par emisor y sujeto` | vincular la cuenta por la pareja emisor y sujeto; el correo es un atributo, no una identidad | Toma de cuenta por correo coincidente entre emisores. | Cambios legítimos de emisor requieren un proceso de migración explícito. | V05 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V06 |
| State y nonce ligados a la sesión | `state de un solo uso y nonce obligatorios` | state generado por solicitud, ligado a la cookie de sesión y válido una sola vez; nonce propio de la solicitud y comparado con el del token | Una respuesta fabricada por un tercero abre la sesión de la víctima en la cuenta del atacante, o un token capturado se repite. | Una respuesta tardía o abierta en otra pestaña o navegador se rechaza y la persona debe reiniciar el inicio de sesión. | V07 |
| Emisor de la respuesta igual al de la solicitud | `issuer_in_response` | la RP guarda el emisor de cada solicitud, ligado al navegador, y aborta si la respuesta trae otro | Un emisor malicioso recibe el código y el verificador de otro emisor honesto y los canjea. | Los emisores deben enviar el identificador del emisor en la respuesta; uno que no lo haga queda fuera hasta usar la defensa de URI de retorno distinta por emisor. | V08 |
| Código de autorización de un solo uso | `un solo uso y vida máxima de 60 s` | el emisor acepta el código una vez y lo deja vencer en segundos; la RP no lo reintenta | Un código filtrado en un registro o en una redirección se canjea más tarde o varias veces. | Una vida demasiado corta falla cuando el servidor de la RP tarda en canjear el código. | V09 |
| Claves del emisor configurado | `solo el JWKS del emisor de la lista` | las claves salen del jwks_uri del emisor configurado; un kid desconocido o una URL del encabezado del token no se siguen | El atacante firma el token con su propia clave y publica el JWKS donde el token le indica. | Una rotación de claves del emisor falla hasta que la RP vuelve a leer el JWKS del emisor. | V10 |
| Tolerancia de reloj | `60 s` | de segundos a pocos minutos; se acota y se mide con un reloj sincronizado | Un token vencido se sigue aceptando durante la tolerancia. | Una tolerancia muy estrecha rechaza tokens válidos cuando los relojes se desvían. | V04 |
| Respuesta de error genérica | `sin detalle de la validación` | el usuario recibe un mensaje único de inicio de sesión fallido; el motivo detallado va solo al registro | La respuesta le dice a un atacante qué comprobación falló (emisor, audiencia, nonce) y le guía el siguiente intento. | Soporte necesita el identificador de correlación para diagnosticar un fallo. | V11 |
| Campos del evento de decisión | `siete campos` | timestamp, correlation_id, subject_ref, decision, reason_code, policy_version e issuer en cada decisión de inicio de sesión | No se puede demostrar con qué emisor y sujeto se abrió una sesión. | Más volumen y más datos del sujeto que proteger. | V12 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Relying Party | [Emisores, retorno, PKCE y validación](config.yaml) | [Lista explícita de emisores](Validacion.md#v01)<br>[Dirección de retorno exacta](Validacion.md#v02)<br>[PKCE con S256](Validacion.md#v03)<br>[Validación del token de identidad](Validacion.md#v04)<br>[State y nonce](Validacion.md#v07)<br>[Confusión de emisor](Validacion.md#v08)<br>[Código de un solo uso](Validacion.md#v09)<br>[Claves del emisor](Validacion.md#v10)<br>[Error genérico](Validacion.md#v11) |
| Sesión local | [Vínculo de cuenta](config.yaml) | [Vínculo por emisor y sujeto](Validacion.md#v05) |
| Registro protegido | [Campos y exclusiones](config.yaml) | [Datos excluidos del registro](Validacion.md#v06)<br>[Campos del evento](Validacion.md#v12) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado sin conexión el 2026-12-22: 36 verificaciones pasan (19 reglas, 13 de parámetro a caso y 4 de coherencia). En copias con un valor relajado cada vez (`oidc.issuer_allowlist`, `wildcard_issuer_allowed`, `redirect_match`, `pkce`, `mixup_defense`, `code_single_use`, `code_max_lifetime_seconds`, `keys_source`, `follow_jku_header`, `generic_error_to_user`, `require_state`, `require_nonce`, `validate` sin un campo, `clock_skew_seconds`, `account_link.key`, `account_link.email_as_identity`, `audit.exclude` y `audit.fields` con `credentials` agregado y sin los campos mínimos), una regla falla por cada modificación, diecinueve en total. |
| [`pruebas/test_rp_simulado.py`](pruebas/test_rp_simulado.py) | Escrito a mano, no generado. Levanta una Relying Party y tres emisores OIDC simulados (uno de la lista, otro de la lista para V05 y V08 y uno controlado por el atacante) en 127.0.0.1 que leen `config.yaml`, con tokens sintéticos firmados con HMAC, un JWKS simulado y un reloj que mueve la prueba. Comprueba por HTTP el criterio de V01 a V12 en 15 pruebas; cada una exige que las variantes defectuosas (emisor comodín, retorno por prefijo, sin PKCE, cinco validaciones del token omitidas, tolerancia de reloj sin límite, correo como identidad, vínculo solo por emisor, secretos en el registro, sin state, sin nonce, sin defensa de confusión de emisor, código reutilizable, código sin vencimiento, jku seguido, error con detalle, evento incompleto) incumplan el criterio. | Ejecutado sin conexión el 2026-12-22: 15 pruebas pasan (el conjunto conforme cumple y cada defectuoso incumple). No prueba ningún emisor ni producto real. |

Casos que siguen en parte manuales contra un entorno real (modo «Parcial»): el comportamiento de un emisor real ante una dirección de retorno distinta, un verificador PKCE incorrecto y un código reutilizado (V02, V03 y V09), la rotación de claves del emisor (V10) y el registro real (V06 y V12). El simulador no usa JWT reales ni descubrimiento. No se ejecutó nada contra un entorno real.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_rp_simulado.py -v   # offline, RP y emisores simulados en 127.0.0.1
```

## Operación y escenarios de fallo

- Emisor no disponible: no se acepta el inicio de sesión; no hay degradación a una verificación más débil.
- Rotación de claves del emisor: obtener las claves publicadas con caché acotada y reintento controlado.
- Emisor comprometido: retirar de la lista y revocar las sesiones vinculadas.
- Registro no disponible: continuar con registro local y reconciliar.
- Respuesta con un emisor distinto del de la solicitud: la RP aborta y no envía el código a ningún emisor (V08).
- Código repetido o vencido: el emisor lo rechaza y la RP no reintenta el canje (V09).
- Fallo de validación: la persona ve un mensaje genérico; el motivo queda solo en el registro (V11).

## Riesgo residual y límites

- **Confianza en el emisor:** la aplicación confía en que el emisor autentica bien a las personas; un emisor de la lista comprometido emite tokens válidos. T-MA-009 de OSA lo llama explotación de la confianza de federación por un socio comprometido.
- **Una hipótesis declarada:** «Respuesta de error genérica» no tiene cláusula en las fuentes registradas.
- **Valores:** 60 s de vida del código y 60 s de tolerancia de reloj son hipótesis de laboratorio; RFC 6749 recomienda un máximo de 10 minutos y OpenID Connect Core habla de «a few minutes». La tolerancia de reloj sigue abierta en [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md).
- **PKCE:** la RFC 9700 exige PKCE solo a clientes públicos; el patrón lo exige a todos como criterio propio.
- **Confusión de emisor:** el patrón usa el identificador del emisor en la respuesta (RFC 9207, no registrada). La defensa de URI de retorno distinta por emisor (RFC 9700, 4.4.2.2) no está parametrizada.
- **Sesión local:** la duración de la sesión, la rotación del identificador de sesión y el cierre de sesión no tienen parámetro ni caso (F02 solo analiza el vínculo de cuenta). Fuente propuesta en las notas.
- **Token ligado al remitente, tokens de acceso y de actualización:** fuera del alcance del patrón.
- **Registro de clientes en el emisor:** fuera de alcance; el simulador asume un client_id registrado por emisor.
- **`Baseline.md` y `contrato.json`:** son el material original; `contrato.json` numera sus flujos F01 a F04 con otro criterio que `arquitectura.json`. No se alinearon para no romper sus enlaces e IDs.
- **Valores de las fuentes:** las cláusulas de OpenID Connect Core, RFC 9700, RFC 6749, RFC 8725, NIST SP 800-53 (OSCAL 5.2.0) y la hoja de Logging de OWASP se contrastaron con su texto el 2026-12-22. La hoja de Logging está sujeta a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md). Ninguna prueba se ejecutó contra un entorno real.

## Adopción

1. Inventariar emisores y clientes federados.
2. Registrar direcciones de retorno exactas.
3. Activar PKCE con S256 y validar todos los campos del token.
4. Migrar el vínculo de cuentas a emisor y sujeto.
5. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [OpenID Connect Core 1.0](https://openid.net/specs/openid-connect-core-1_0.html): secciones 2 (claim `exp`), 3.1.2.1 (`redirect_uri`, `state`, `nonce`), 3.1.3.7 (validación del token de identidad) y 5.7 (estabilidad y unicidad de los claims). Leída el 2026-12-22. No dice cómo mostrar los errores al usuario.
- [IETF RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html): secciones 2.1, 2.1.1, 4.4.2, 4.4.2.1 y 4.8 (comparación exacta de retorno, CSRF, PKCE, confusión de emisor). Leída el 2026-12-22. La sección 4.4 se apoya en RFC 9207, no registrada.
- [IETF RFC 6749](https://www.rfc-editor.org/rfc/rfc6749.html): sección 4.1.2 (código de autorización). Leída el 2026-12-22.
- [IETF RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.html): secciones 3.8 y 3.10. Leída el 2026-12-22.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AU-3. Texto y guía contrastados con el catálogo OSCAL 5.2.0. IA-13, IA-8 e IA-4 se leyeron y se retiraron como fundamento: IA-13 y IA-8 son generales y IA-4 trata los identificadores del sistema, no el vínculo de cuentas federadas.
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): «Data to exclude». Uso sujeto a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md).
- [OSA SP-032 Modern Authentication](../../../../osa/patterns/sp-032.md): la tarjeta lista amenazas con sus controles NIST, sin cláusulas. Correspondencia: T-MA-006 (intercepción del código de autorización, CSRF y repetición; AC-03, SC-23, SC-08, SA-08) con «PKCE con S256» (V03), «State y nonce ligados a la sesión» (V07) y «Código de autorización de un solo uso» (V09), en parte; T-MA-005 (evasión de la firma del JWT o confusión de algoritmo; SC-13, SC-12, SA-08, AU-06) con «Claves del emisor configurado» (V10) y «Validación del token de identidad» (V04), en parte; T-MA-009 (explotación de la confianza de federación por un IdP socio comprometido; IA-08, SA-09, SC-12, AC-03) con «Lista explícita de emisores» (V01) y «Emisor de la respuesta igual al de la solicitud» (V08), en parte; T-MA-007 (compromiso del IdP) queda fuera de este patrón. OSA no trata el vínculo por emisor y sujeto, la tolerancia de reloj, el error genérico ni los campos del evento: «Vínculo por emisor y sujeto» (V05), «Tolerancia de reloj» (V04), «Respuesta de error genérica» (V11) y «Campos del evento de decisión» (V12) no tienen respaldo en OSA. OSA SP-010 menciona T-IM-006 (manipulación y repetición de aserciones de federación), sin cláusulas. Correspondencias orientativas.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
