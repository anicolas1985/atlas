# Federación OIDC por emisor y cliente

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Una aplicación acepta identidades de un emisor externo solo si el emisor, el cliente y la respuesta se validan por completo y la cuenta se vincula por emisor y sujeto; no prescribe un proveedor de identidad.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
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
 end
 subgraph RPZ["Relying Party<br/>&nbsp;"]
  B["🛡️ Relying Party<br/>emisor, cliente, token"]
 end
 A -->|"F01 · código de autorización con PKCE 🔒"| B
 B -->|"F07 · canje de código + code_verifier 🔒"| TOK
 B -.->|"F08 · obtener claves de firma"| JW
 style USU fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style IDP fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style RPZ fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Usuario en cliente OIDC → Relying Party | HTTPS, flujo de código con PKCE | code, state, nonce, code_verifier | 🔒 interno; el código es de un solo uso | La aplicación verifica el state, canjea el código con el verificador PKCE y valida firma, emisor, audiencia, expiración y nonce del token de identidad. |
| F07 | Relying Party → Endpoint de token | Token request | code, code_verifier, client_id | 🔒 confidencial | El código es de un solo uso y expira |
| F08 | Relying Party → JWKS | Descubrimiento | kid, JWKS | 🔒 interno | Se acepta solo el emisor configurado |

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
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · sesión local vinculada 🔒"| C
 B -->|"F03 · resultado"| A
 B -.->|"F04 · decisión y correlación"| L
 style USU fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style RPZ fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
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

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟩 Aplicación. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F08 se detallan en «Detalle de interfaces y datos»._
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
 end
 rect rgb(255,244,229)
 Note over n_A,n_L: 3. Se abre la sesión local
 n_B->>n_C: F02 · sesión local vinculada 🔒
 n_B->>n_A: F03 · resultado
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
 subgraph S1["1 · Aceptar solo emisores conocidos"]
  direction TB
  sp1[" "]:::sep
  c1_1["Lista explícita de emisores"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Proteger el código"]
  direction TB
  sp2[" "]:::sep
  c2_1["Dirección de retorno exacta"]:::ctl
  c2_2["PKCE con S256"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Validar el token"]
  direction TB
  sp3[" "]:::sep
  c3_1["Validación del token de identidad"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Vincular y registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Vínculo por emisor y sujeto"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/Validacion.md#v06" "Abrir en el repositorio" _blank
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
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 · IA-13, IA-8, IA-4, AU-3"]:::fund
  g2_2["OWASP API2:2023 Broken Authentication"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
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
| 2 · Proteger el código | Dirección de retorno exacta | [Validacion.md#v02](Validacion.md#v02) |
|  | PKCE con S256 | [Validacion.md#v03](Validacion.md#v03) |
| 3 · Validar el token | Validación del token de identidad | [Validacion.md#v04](Validacion.md#v04) |
| 4 · Vincular y registrar | Vínculo por emisor y sujeto | [Validacion.md#v05](Validacion.md#v05) |
|  | Datos excluidos del registro | [Validacion.md#v06](Validacion.md#v06) |

**Riesgos cubiertos:** [Emisor falso](Validacion.md#v01) · [Código interceptado](Validacion.md#v03) · [Token ajeno o vencido](Validacion.md#v04) · [Toma de cuenta por correo](Validacion.md#v05)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 · IA-13, IA-8, IA-4, AU-3](README.md#estándares-y-fundamentos-técnicos) · [OWASP API2:2023 Broken Authentication](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | S · Suplantación | Un emisor controlado por el atacante emite un token válido | Lista explícita de emisores permitidos | Lista explícita de emisores | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | T · Manipulación | Redirección a una dirección manipulada para robar el código | Coincidencia exacta de la dirección de retorno | Dirección de retorno exacta | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F01 | S · Suplantación | Código interceptado y canjeado por un tercero | PKCE con S256 | PKCE con S256 | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Toma de cuenta por coincidencia de correo entre emisores | Vincular por emisor y sujeto, no por correo | Vínculo por emisor y sujeto | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V06](Validacion.md#v06) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar con qué emisor y sujeto se abrió cada sesión | Evento correlacionado por decisión | Datos excluidos del registro | [V06](Validacion.md#v06) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V06](Validacion.md#v06) | guía manual, no ejecutado |
<!-- /atlas:stride -->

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
| Lista explícita de emisores | `solo emisores aprobados` | Relying Party | [OWASP API Security Top 10 2023](https://owasp.org/API-Security/editions/2023/en/0xa2-broken-authentication/) · API2:2023 Broken Authentication | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Dirección de retorno exacta | `coincidencia exacta` | Relying Party | [OWASP API Security Top 10 2023](https://owasp.org/API-Security/editions/2023/en/0xa2-broken-authentication/) · API2:2023 Broken Authentication | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| PKCE con S256 | `obligatorio` | Relying Party | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-13: proveedores de identidad y servidores de autorización | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Validación del token de identidad | `firma, emisor, audiencia, expiración y nonce` | Relying Party | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-8: identificación y autenticación (usuarios no organizacionales) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Vínculo por emisor y sujeto | `par emisor y sujeto` | Sesión local | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-4: gestión de identificadores | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
<!-- /atlas:parametros -->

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
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Relying Party | [Emisores, retorno, PKCE y validación](config.yaml) | [Lista explícita de emisores](Validacion.md#v01)<br>[Dirección de retorno exacta](Validacion.md#v02)<br>[PKCE con S256](Validacion.md#v03)<br>[Validación del token de identidad](Validacion.md#v04) |
| Sesión local | [Vínculo de cuenta](config.yaml) | [Vínculo por emisor y sujeto](Validacion.md#v05) |
| Registro protegido | [Campos y exclusiones](config.yaml) | [Datos excluidos del registro](Validacion.md#v06) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado: pasa; se comprobó que falla si se relaja un valor. |


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Emisor no disponible: no se acepta el inicio de sesión; no hay degradación a una verificación más débil.
- Rotación de claves del emisor: obtener las claves publicadas con caché acotada y reintento controlado.
- Emisor comprometido: retirar de la lista y revocar las sesiones vinculadas.
- Registro no disponible: continuar con registro local y reconciliar.

## Riesgo residual y límites

- **Confianza en el emisor:** la aplicación confía en que el emisor autentica bien a las personas.
- **Marcos:** NIST SP 800-53 contrastado con OSCAL 5.2.0; OWASP API2:2023 se citó por tema (autenticación rota), no por una cláusula específica de OIDC.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Inventariar emisores y clientes federados.
2. Registrar direcciones de retorno exactas.
3. Activar PKCE con S256 y validar todos los campos del token.
4. Migrar el vínculo de cuentas a emisor y sujeto.
5. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IA-13, IA-8, IA-4 y AU-3. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [OWASP API2:2023 Broken Authentication](https://owasp.org/API-Security/editions/2023/en/0xa2-broken-authentication/): contrastado con su texto; trata la autenticación débil en general.

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
