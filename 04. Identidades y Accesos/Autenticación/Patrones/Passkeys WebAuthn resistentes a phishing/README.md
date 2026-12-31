# Passkeys WebAuthn resistentes a phishing

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución contra entornos reales. El usuario inicia sesión con una clave criptográfica que nunca sale de su dispositivo y que solo funciona en el sitio legítimo; no prescribe un proveedor de identidad.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-22, citas de W3C WebAuthn Level 3, NIST SP 800-53 (catálogo OSCAL 5.2.0) y las hojas de Session Management, Logging y Authentication de OWASP leídas contra su texto por un agente (ola 2, tanda 3); sin revisión humana ni revisión independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Desafío de autenticación, validación de la aserción WebAuthn, creación de sesión segura y registro |
| Fuera de alcance | Registro y recuperación de credenciales (alta de passkeys), federación y autorización |

## Aplicabilidad

**Úsalo cuando:** las contraseñas y los códigos de un solo uso se roban con phishing y se quiere un factor que no se pueda entregar a un sitio falso.

**No lo uses (o adáptalo) cuando:** los usuarios no cuentan con dispositivos compatibles y no hay alternativa de igual fortaleza; documentar el factor alternativo y su riesgo.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un empleado recibe un correo que imita el portal de la empresa. Escribe su contraseña y el código de su aplicación en el sitio falso, que los reenvía al portal real en tiempo real. El atacante entra con una sesión válida y el segundo factor, aunque «fuerte», no sirvió de nada.

**La idea.** El navegador firma un desafío único con una clave privada que nunca sale del autenticador y que está ligada al dominio legítimo. Un sitio falso, con otro dominio, no puede obtener esa firma. El servidor valida desafío, origen y firma antes de abrir una sesión con cookie segura.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El usuario registra una passkey**

El autenticador crea un par de claves ligado al RP ID; el servidor guarda solo la clave pública.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CLI["Dispositivo del usuario<br/>&nbsp;"]
  A["👤 Navegador y autenticador<br/>no confiable"]
 end
 subgraph RP["Relying Party<br/>&nbsp;"]
  B["🛡️ Relying Party<br/>desafío, origen, firma"]
 end
 A -->|"F08 · alta de la clave pública"| B
 style CLI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style RP fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Navegador y autenticador → Relying Party | HTTPS, registro WebAuthn | credentialId, attestationObject, clientDataJSON | 🔒 interno; la clave privada nunca viaja | El servidor guarda solo la clave pública, ligada al usuario y al RP ID. |

**2. Inicia sesión con un desafío**

El servidor emite un challenge de un solo uso; el autenticador firma con el origen verificado.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CLI["Dispositivo del usuario<br/>&nbsp;"]
  A["👤 Navegador y autenticador<br/>no confiable"]
  SEC(["🔒 Autenticador<br/>clave privada local"])
 end
 subgraph RP["Relying Party<br/>&nbsp;"]
  B["🛡️ Relying Party<br/>desafío, origen, firma"]
  CHA{{"🎲 Desafío de un solo uso<br/>challenge"}}
  CRE[("🗝️ Credenciales públicas<br/>por usuario y RP ID")]
  POL[/"📜 Política del autenticador"/]
 end
 B -->|"F05 · emitir challenge"| CHA
 A -->|"F06 · solicitar firma"| SEC
 A -->|"F01 · aserción WebAuthn"| B
 B -->|"F07 · validar firma con clave pública"| CRE
 B -->|"F03 · resultado"| A
 B -->|"F09 · ¿autenticador aceptado?"| POL
 style CLI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style RP fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
 linkStyle 4 stroke:#2563eb,stroke-width:1.6px
 linkStyle 5 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Relying Party → Desafío de un solo uso | Generación de desafío | challenge aleatorio, vigencia | 🔒 interno | El challenge es de un solo uso y expira |
| F06 | Navegador y autenticador → Autenticador | API WebAuthn | challenge, rp_id, origen | 🔒 interno | El navegador solo firma para el RP ID correcto |
| F01 | Navegador y autenticador → Relying Party | HTTPS, aserción WebAuthn | credentialId, clientDataJSON, authenticatorData, signature | 🔒 interno; la clave privada nunca viaja | El servidor valida desafío de un solo uso, origen, hash del rpId, firma y banderas de presencia y verificación de usuario según política. |
| F07 | Relying Party → Credenciales públicas | Verificación | credential_id, firma, contador | 🔒 interno | Si el contador guardado o el recibido es distinto de cero y el recibido no es mayor, se trata como señal de un autenticador clonado: se rechaza y se registra. |
| F03 | Relying Party → Navegador y autenticador | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F09 | Relying Party → Política del autenticador | Política local del relying party | tipo de autenticador y métodos de fallback | interno | No hay fallback a contraseña ni a OTP por SMS. |

**3. Se abre la sesión de la aplicación**

Verificada la firma, el origen y el contador, se emite una sesión corta.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph RP["Relying Party<br/>&nbsp;"]
  B["🛡️ Relying Party<br/>desafío, origen, firma"]
 end
 subgraph APP["Aplicación<br/>&nbsp;"]
  C[("⚙️ Sesión de aplicación<br/>sesión autenticada")]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · sesión autenticada 🔒"| C
 B -.->|"F04 · decisión y correlación"| L
 style RP fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style APP fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Relying Party → Sesión de aplicación | Cookie de sesión segura | session_id, auth_method, assurance | 🔒 confidencial (sesión) | La aplicación verifica la sesión y la autorización; nunca recibe la clave privada. |
| F04 | Relying Party → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F09 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Navegador y autenticador<br/>no confiable
 actor n_SEC as 🔒 Autenticador<br/>clave privada local
 participant n_B as 🛡️ Relying Party<br/>desafío, origen, firma
 participant n_CHA as 🎲 Desafío de un solo uso<br/>challenge
 participant n_CRE as 🗝️ Credenciales públicas<br/>por usuario y RP ID
 participant n_POL as 📜 Política del autenticador
 participant n_C as ⚙️ Sesión de aplicación<br/>sesión autenticada
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. El usuario registra una passkey
 n_A->>n_B: F08 · alta de la clave pública
 end
 rect rgb(236,253,245)
 Note over n_A,n_POL: 2. Inicia sesión con un desafío
 n_B->>n_CHA: F05 · emitir challenge
 n_A->>n_SEC: F06 · solicitar firma
 n_A->>n_B: F01 · aserción WebAuthn
 n_B->>n_CRE: F07 · validar firma con clave pública
 n_B->>n_A: F03 · resultado
 n_B->>n_POL: F09 · ¿autenticador aceptado?
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se abre la sesión de la aplicación
 n_B->>n_C: F02 · sesión autenticada 🔒
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de un inicio de sesión

La Relying Party emite un desafío aleatorio de al menos 16 bytes, que guarda y que vence a los 300 segundos. El navegador pide al autenticador que firme ese desafío para el origen y el RP ID de la página; la clave privada nunca sale del autenticador. La Relying Party recibe la aserción y comprueba que el desafío sea el emitido y no se haya usado, que el origen y el hash del RP ID sean los esperados, que la firma sea válida con la clave pública guardada, que la presencia de usuario esté activa y, si la acción lo exige, también la verificación de usuario. Si el contador de firmas no crece, rechaza y registra. Solo entonces abre una sesión con un identificador nuevo en una cookie con Secure, HttpOnly y SameSite. Cada decisión queda en el registro sin tokens, identificadores de sesión ni credenciales, y cualquier rechazo recibe el mismo mensaje. Los controles de cada etapa:

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Desafío"]
  direction TB
  sp1[" "]:::sep
  c1_1["Desafío de un solo uso"]:::ctl
  c1_2["Longitud mínima del desafío"]:::ctl
  c1_3["Vigencia del desafío"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3
 end
 subgraph S2["2 · Validar origen"]
  direction TB
  sp2[" "]:::sep
  c2_1["Verificación de origen y rpId"]:::ctl
  c2_2["Verificación de usuario"]:::ctl
  c2_3["Tratamiento del contador de firmas"]:::ctl
  c2_4["Respuesta de error genérica"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3 ~~~ c2_4
 end
 subgraph S3["3 · Sesión segura"]
  direction TB
  sp3[" "]:::sep
  c3_1["Cookie de sesión segura"]:::ctl
  c3_2["Sesión nueva al autenticar"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Campos del evento de decisión"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c2_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/Validacion.md#v05" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Phishing con retransmisión"]:::amen
  g1_2["Repetición de aserción"]:::amen
  g1_3["Desafío predecible o sin vencimiento"]:::amen
  g1_4["Autenticador clonado"]:::amen
  g1_5["Robo de sesión"]:::amen
  g1_6["Fijación de sesión"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6
 end
 subgraph G2["Fundamentos (WebAuthn L3, NIST SP 800-53 y hojas de OWASP, cláusulas leídas)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["W3C WebAuthn Level 3 · 6.1.1, 7.2, 13.4.3, 13.4.9, 15.1"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · IA-2(8)"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SC-23"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_5["OWASP · Session Management, Logging y Authentication"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Desafío** — _¿El desafío es único y vence?_<br>Si falla: repetición de aserciones.
- **2 · Validar origen** — _¿La firma corresponde al sitio legítimo?_<br>Si falla: phishing con retransmisión.
- **3 · Sesión segura** — _¿La sesión se protege?_<br>Si falla: robo o fijación de la sesión.
- **4 · Registrar** — _¿Queda evidencia sin secretos?_<br>Si falla: no se puede investigar.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Desafío | Desafío de un solo uso | [Validacion.md#v01](Validacion.md#v01) |
|  | Longitud mínima del desafío | [Validacion.md#v06](Validacion.md#v06) |
|  | Vigencia del desafío | [Validacion.md#v07](Validacion.md#v07) |
| 2 · Validar origen | Verificación de origen y rpId | [Validacion.md#v02](Validacion.md#v02) |
|  | Verificación de usuario | [Validacion.md#v03](Validacion.md#v03) |
|  | Tratamiento del contador de firmas | [Validacion.md#v08](Validacion.md#v08) |
|  | Respuesta de error genérica | [Validacion.md#v11](Validacion.md#v11) |
| 3 · Sesión segura | Cookie de sesión segura | [Validacion.md#v04](Validacion.md#v04) |
|  | Sesión nueva al autenticar | [Validacion.md#v09](Validacion.md#v09) |
| 4 · Registrar | Campos del evento de decisión | [Validacion.md#v10](Validacion.md#v10) |
|  | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Phishing con retransmisión](Validacion.md#v02) · [Repetición de aserción](Validacion.md#v01) · [Desafío predecible o sin vencimiento](Validacion.md#v06) · [Autenticador clonado](Validacion.md#v08) · [Robo de sesión](Validacion.md#v04) · [Fijación de sesión](Validacion.md#v09)

**Fundamentos (WebAuthn L3, NIST SP 800-53 y hojas de OWASP, cláusulas leídas):** [W3C WebAuthn Level 3 · 6.1.1, 7.2, 13.4.3, 13.4.9, 15.1](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-2(8)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-23](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [OWASP · Session Management, Logging y Authentication](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | T · Manipulación | Un desafío corto o predecible permite adivinarlo o precalcular aserciones | Generar el desafío en el servidor con al menos 16 bytes aleatorios | Longitud mínima del desafío | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F05 | T · Manipulación | Un desafío que no vence permite capturar una aserción y usarla mucho después | Vencimiento acotado del desafío | Vigencia del desafío | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Sitio falso que retransmite el inicio de sesión | Origen y rpIdHash verificados por el servidor | Verificación de origen y rpId | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Reutilización de una aserción capturada | Desafío único, caducable y de un solo uso | Desafío de un solo uso | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Una aserción sin verificación de usuario se acepta para una acción que la exige | Comprobar la bandera de verificación de usuario cuando la política la exige | Verificación de usuario | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F07 | S · Suplantación | Un autenticador clonado firma con un contador que no crece | Comparar el contador con el último guardado y rechazar y registrar si no crece | Tratamiento del contador de firmas | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F02 | I · Divulgación de información | Robo de la cookie de sesión por un script o por una conexión sin cifrar | Cookie Secure, HttpOnly y SameSite explícito | Cookie de sesión segura | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F02 | S · Suplantación | Fijación de la sesión: el atacante impone un identificador antes de autenticar | Identificador de sesión nuevo tras autenticar | Sesión nueva al autenticar | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta de error genérica | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar cómo se autenticó cada sesión | Evento correlacionado por decisión con los campos mínimos | Campos del evento de decisión | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda tokens, identificadores de sesión o credenciales | Excluir credenciales, tokens y contenido de sesión | Datos excluidos del registro | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F09 | S · Suplantación | Un ataque de degradación obliga a usar una contraseña o un SMS (T-PA-010) | Sin fallback a un factor que se pueda robar por phishing | Sin fallback a contraseña | [V12](Validacion.md#v12) | guía manual, no ejecutado |
<!-- /atlas:stride -->

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) por flujo.** F05 (desafío), F01 (aserción), F07 (contador), F02 (sesión), F03 (resultado) y F04 (registro) llevan identidad o cruzan zonas y tienen filas. F06 y F08 quedan declarados en «Flujos sin análisis STRIDE».

**Cambios respecto de la versión anterior.** La fila de «sesión sin verificación de usuario» pasó de F02 a F01, porque la bandera UV se comprueba al validar la aserción y no al abrir la sesión. La fila de «robo o fijación de la cookie» se separó en dos: robo (categoría I, atributos de la cookie, V04) y fijación (categoría S, identificador nuevo, V09), porque tienen mitigaciones y pruebas distintas. Los flujos F05 (con dos filas: longitud y vigencia del desafío) y F07 (contador) no tenían análisis ni declaración. F08 es nuevo: la vista «1. El usuario registra una passkey» no tenía ningún flujo y se dibujaba vacía.

**Filas que comparten parámetro.** «Datos excluidos del registro» (V05) respalda solo F04 I; antes respaldaba también F03 y F04 R. «Campos del evento de decisión» (V10) respalda F04 R y «Respuesta de error genérica» (V11), F03 I.

### Flujos sin análisis STRIDE

| Flujo | Razón declarada en `arquitectura.json` | Riesgo residual |
|---|---|---|
| F06 · solicitar firma | El navegador y el autenticador están en la misma zona, no confiable y fuera del control de la Relying Party. La ligazón de la firma al RP ID la aplican el cliente y el autenticador; la Relying Party la compensa verificando origen y rpIdHash en F01 (V02) | Un autenticador defectuoso que no haga cumplir el alcance de la credencial; WebAuthn lo menciona como motivo de validar el origen en la Relying Party |
| F08 · alta de la clave pública | El alta de passkeys está fuera del alcance del patrón; el flujo solo muestra qué guarda el servidor | El registro de un autenticador ajeno por un interno o por ingeniería social y la recuperación débil anulan la resistencia al phishing (OSA SP-033, T-PA-009 y T-PA-006); este patrón no los cubre |

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Relying Party → Desafío de un solo uso | Generación de desafío | challenge aleatorio, vigencia | 🔒 interno | El challenge es de un solo uso y expira |
| F06 | Navegador y autenticador → Autenticador | API WebAuthn | challenge, rp_id, origen | 🔒 interno | El navegador solo firma para el RP ID correcto |
| F01 | Navegador y autenticador → Relying Party | HTTPS, aserción WebAuthn | credentialId, clientDataJSON, authenticatorData, signature | 🔒 interno; la clave privada nunca viaja | El servidor valida desafío de un solo uso, origen, hash del rpId, firma y banderas de presencia y verificación de usuario según política. |
| F07 | Relying Party → Credenciales públicas | Verificación | credential_id, firma, contador | 🔒 interno | Si el contador guardado o el recibido es distinto de cero y el recibido no es mayor, se trata como señal de un autenticador clonado: se rechaza y se registra. |
| F02 | Relying Party → Sesión de aplicación | Cookie de sesión segura | session_id, auth_method, assurance | 🔒 confidencial (sesión) | La aplicación verifica la sesión y la autorización; nunca recibe la clave privada. |
| F03 | Relying Party → Navegador y autenticador | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Relying Party → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F08 | Navegador y autenticador → Relying Party | HTTPS, registro WebAuthn | credentialId, attestationObject, clientDataJSON | 🔒 interno; la clave privada nunca viaja | El servidor guarda solo la clave pública, ligada al usuario y al RP ID. |
| F09 | Relying Party → Política del autenticador | Política local del relying party | tipo de autenticador y métodos de fallback | interno | No hay fallback a contraseña ni a OTP por SMS. |
<!-- /atlas:interfaces -->

Ejemplo sintético de una aserción (valores ficticios; la clave privada nunca viaja):

```json
{"credentialId": "cred-01", "clientDataJSON": "<redacted>", "authenticatorData": "<redacted>", "signature": "<redacted>"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Desafío de un solo uso | `generado en el servidor, comparado con el guardado y descartado tras usarse` | Relying Party | [W3C WebAuthn Level 3](https://www.w3.org/TR/webauthn-3/#sctn-cryptographic-challenges) · sección 13.4.3: los desafíos deben generarse de forma aleatoria por la Relying Party en un entorno de confianza, el valor devuelto por el cliente debe coincidir con el generado, y la Relying Party debería guardarlo temporalmente hasta terminar la operación; sección 7.2: verificar que C.challenge sea la codificación base64url del desafío emitido. Cobertura parcial: la especificación no dice «un solo uso»; descartarlo tras usarlo es criterio del patrón (contrastada con el texto de WebAuthn Level 3 leído el 2026-12-23); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-2(8): implementar autenticación resistente a la repetición; la guía incluye entre las técnicas los protocolos con nonces o desafíos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Verificación de origen y rpId | `estricta, sin comodines` | Relying Party | [W3C WebAuthn Level 3](https://www.w3.org/TR/webauthn-3/#sctn-verifying-assertion) · sección 7.2: verificar que C.origin sea un origen esperado por la Relying Party y que rpIdHash sea el SHA-256 del RP ID esperado; sección 13.4.9: la Relying Party debe validar el origen y no debe aceptar valores inesperados, porque podría permitir a un sitio malicioso obtener credenciales válidas; un sitio servido solo en https://example.org debería exigir que el origen sea exactamente ese; la misma sección admite validar por coincidencia exacta de cadenas o por cualquier otro método, con ejemplos como listas de orígenes, orígenes relacionados o aceptar el RP ID y cualquiera de sus subdominios (con los riesgos de 13.4.8). Cobertura parcial: exigir igualdad exacta y rechazar comodines es criterio del patrón, más estricto que la especificación (contrastada con el texto de WebAuthn Level 3 leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Verificación de usuario | `exigida cuando la política lo pide; presencia siempre` | Relying Party | [W3C WebAuthn Level 3](https://www.w3.org/TR/webauthn-3/#sctn-verifying-assertion) · sección 7.2: verificar siempre que la bandera UP esté activa; la verificación de usuario debería exigirse si y solo si pkOptions.userVerification es «required», y entonces verificar la bandera UV; en otro caso se ignora el valor de UV. Cobertura parcial: la especificación no dice qué acciones la exigen; eso es criterio del patrón (contrastada con el texto de WebAuthn Level 3 leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Cookie de sesión segura | `Secure, HttpOnly y SameSite explícito` | Sesión de aplicación | [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) · secciones «Secure Attribute» y «HttpOnly Attribute»: son obligatorios, el primero para que la cookie solo viaje por una conexión cifrada y el segundo para que los scripts no la lean; sección «SameSite Attribute»: la cookie de sesión debe fijar SameSite=Strict (preferido) o SameSite=Lax de forma explícita y no depender del valor por defecto del navegador (contrastada con la hoja de Session Management de OWASP leída el 2026-12-22); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-23: proteger la autenticidad de las sesiones de comunicación; la guía menciona la protección contra el secuestro de sesión. Cobertura parcial: no habla de atributos de cookie (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `tokens, identificadores de sesión y credenciales` | Registro protegido | [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · sección «Data to exclude»: por lo general no deberían registrarse directamente los valores de identificación de sesión, los tokens de acceso ni las contraseñas de autenticación, sino eliminarse, enmascararse, aplicarles hash o cifrarse (los identificadores de sesión pueden sustituirse por un hash si hace falta seguir eventos de una sesión). Cobertura parcial: no nombra las aserciones WebAuthn (contrastada con la hoja de Logging de OWASP leída el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Longitud mínima del desafío | `16 bytes aleatorios o más` | Relying Party | [W3C WebAuthn Level 3](https://www.w3.org/TR/webauthn-3/#sctn-cryptographic-challenges) · sección 13.4.3: los desafíos deben tener entropía suficiente para que adivinarlos sea inviable y, por eso, deberían tener al menos 16 bytes (contrastada con el texto de WebAuthn Level 3 leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Vigencia del desafío | `300 s` | Relying Party | [W3C WebAuthn Level 3](https://www.w3.org/TR/webauthn-3/#sctn-cryptographic-challenges) · sección 13.4.3: los desafíos deberían valer un tiempo parecido al límite superior del rango recomendado para el tiempo de espera de una ceremonia; sección 15.1: el rango recomendado es de 300000 a 600000 ms y el valor por defecto recomendado, 300000 ms. Cobertura parcial: 300 s es el piso del rango y el valor por defecto del tiempo de espera de la ceremonia, no un valor que la especificación fije para la vigencia del desafío; la elección de 300 s es del patrón (13.4.3 apunta a un valor cercano al límite superior, 600 s) (contrastada con el texto de WebAuthn Level 3 leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Tratamiento del contador de firmas | `rechazar y registrar si no crece` | Relying Party | [W3C WebAuthn Level 3](https://www.w3.org/TR/webauthn-3/#sctn-sign-counter) · secciones 6.1.1 y 7.2: si el contador guardado o el recibido es distinto de cero y el recibido no es mayor, puede existir un autenticador clonado, o un fallo, o una condición de carrera; es una señal y no una prueba, y si se rechaza la ceremonia o se actualiza el contador es decisión de la Relying Party según su riesgo. Cobertura parcial: rechazar y registrar es la decisión del patrón, no una exigencia de la especificación (contrastada con el texto de WebAuthn Level 3 leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Sesión nueva al autenticar | `identificador nuevo tras la aserción` | Sesión de aplicación | [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) · sección «Renew the Session ID After Any Privilege Level Change»: la aplicación debe renovar el identificador de sesión tras cualquier cambio de nivel de privilegio, en particular durante la autenticación, y destruir el identificador anterior; es obligatorio para prevenir la fijación de sesión (contrastada con la hoja de Session Management de OWASP leída el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Campos del evento de decisión | `identificadores, decisión, motivo y versión de la política` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: el registro debe permitir establecer qué ocurrió, cuándo, dónde, la fuente, el resultado y la identidad asociada. Cobertura parcial: no nombra `correlation_id`, `reason_code`, la versión de política ni `auth_method`; este último es un campo propio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Respuesta de error genérica | `sin detalle de la validación` | Relying Party | [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html) · sección «Authentication Responses»: en cualquier mecanismo de autenticación la aplicación debe responder con un mensaje de error genérico, ya sea que el identificador o la contraseña sean incorrectos, que la cuenta no exista o que esté bloqueada o deshabilitada, para no crear un factor de discrepancia que permita enumerar usuarios. Cobertura parcial: no menciona aserciones WebAuthn; extender el mensaje único a los rechazos por origen, desafío o contador es criterio del patrón (contrastada con la hoja de Authentication de OWASP leída el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
| Sin fallback a contraseña | `prohibido` | Relying party | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

| Parámetro | Qué se leyó y qué falta |
|---|---|
| Desafío de un solo uso | WebAuthn 13.4.3 pide generar el desafío en un entorno de confianza, que el devuelto coincida con el generado y que la Relying Party lo guarde hasta terminar la operación; IA-2(8) pide resistencia a la repetición con nonces o desafíos. Ninguna dice «un solo uso»: descartarlo tras usarlo es criterio del patrón |
| Longitud mínima del desafío | WebAuthn 13.4.3: «debería» tener al menos 16 bytes |
| Vigencia del desafío | WebAuthn 13.4.3 pide una vigencia parecida al límite superior del rango recomendado de tiempo de espera y 15.1 da el rango (300 a 600 s) y el valor por defecto (300 s). 300 s es el piso del rango y el valor por defecto del tiempo de espera de la ceremonia, no un valor que la especificación fije para la vigencia del desafío; la elección es del patrón |
| Verificación de origen y rpId | WebAuthn 7.2 y 13.4.9, con «debe» para validar el origen y para no aceptar valores inesperados. La sección admite validar por coincidencia exacta «o cualquier otro método» (listas de orígenes, orígenes relacionados, el RP ID y sus subdominios); exigir igualdad exacta y rechazar comodines es criterio del patrón, más estricto que la especificación. Antes se citaba OWASP API2:2023, que trata la autenticación rota en general y no respaldaba el valor |
| Verificación de usuario | WebAuthn 7.2: UP siempre; UV solo si la política la exige. La especificación no dice qué acciones la exigen |
| Tratamiento del contador de firmas | WebAuthn 6.1.1 y 7.2: un contador que no crece es señal y no prueba; rechazar o no es decisión de la Relying Party. Antes el patrón decía que se rechazaba como si fuera exigencia; ahora es decisión declarada del patrón |
| Cookie de sesión segura | Hoja de Session Management de OWASP: Secure y HttpOnly obligatorios, SameSite explícito (Strict preferido o Lax). SC-23 respalda la protección de la sesión en general, no los atributos |
| Sesión nueva al autenticar | Hoja de Session Management de OWASP: renovar el identificador tras cualquier cambio de privilegio, en particular al autenticar |
| Datos excluidos del registro | Hoja de Logging de OWASP: no registrar directamente identificadores de sesión, tokens de acceso ni contraseñas. No nombra las aserciones. Antes se citaba AU-3, que dice qué incluir y no qué excluir |
| Campos del evento de decisión | AU-3 pide qué, cuándo, dónde, fuente, resultado e identidad; no nombra `correlation_id`, `reason_code`, la versión de política ni `auth_method`; este último es un campo propio del patrón |
| Respuesta de error genérica | Hoja de Authentication de OWASP: mensaje genérico ante identificador o contraseña incorrectos, cuenta inexistente o bloqueada. No menciona WebAuthn; extenderlo a los rechazos de aserción es criterio del patrón |

Ningún parámetro quedó como hipótesis sin cláusula, pero varios dependen de una extensión del patrón dicha en la cita. W3C WebAuthn Level 3 está registrada en `sources.json` (inhabilitada, solo para trazabilidad; ver «Estándares y fundamentos técnicos»).

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Desafío de un solo uso | `generado en el servidor, comparado con el guardado y descartado tras usarse` | el desafío se genera en el servidor, se guarda hasta terminar la ceremonia, se compara con el devuelto y se descarta al usarlo o al vencer | Una aserción capturada se puede reproducir. | Guardar el estado del desafío exige almacenamiento compartido entre instancias del servidor. | V01 |
| Verificación de origen y rpId | `estricta, sin comodines` | aceptar solo los orígenes y el RP ID esperados, comparados de forma exacta y sin comodines | Un dominio parecido o un subdominio no esperado obtiene una sesión válida. | Un origen demasiado estricto rompe aplicaciones con varios dominios legítimos; se declaran explícitamente. | V02 |
| Verificación de usuario | `exigida cuando la política lo pide; presencia siempre` | comprobar siempre la presencia de usuario (UP) y exigir la verificación de usuario (UV) en las acciones que la política defina | Quien tenga el dispositivo desbloqueado accede a las acciones que la exigen. | Pedirla siempre degrada la experiencia y empuja al usuario a alternativas más débiles. | V03 |
| Cookie de sesión segura | `Secure, HttpOnly y SameSite explícito` | cookie con Secure, HttpOnly y SameSite explícito (Strict preferido, Lax si hacen falta navegaciones entre sitios) | Una cookie robada da acceso completo mientras la sesión dure. | SameSite estricto rompe flujos entre sitios legítimos; se evalúa por caso. | V04 |
| Datos excluidos del registro | `tokens, identificadores de sesión y credenciales` | el registro lleva identificadores, decisión y motivo; nunca tokens, identificadores de sesión ni credenciales | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
| Longitud mínima del desafío | `16 bytes aleatorios o más` | desafío aleatorio de al menos 16 bytes | Un desafío corto o predecible se adivina y permite preparar aserciones. | Ninguno relevante: el costo de más bytes es mínimo. | V06 |
| Vigencia del desafío | `300 s` | entre 300 y 600 segundos | Una aserción o un desafío capturados siguen sirviendo durante más tiempo. | Vencimientos más cortos que el rango recomendado fallan con usuarios lentos o con mala conexión. | V07 |
| Tratamiento del contador de firmas | `rechazar y registrar si no crece` | rechazar la aserción cuando el contador no crece (si alguno es distinto de cero), registrar el motivo y revisar el caso | Un autenticador clonado sigue autenticando sin que nadie lo note. | Falsos rechazos por condiciones de carrera o autenticadores que no mantienen el contador; la especificación pide evaluar el riesgo propio. | V08 |
| Sesión nueva al autenticar | `identificador nuevo tras la aserción` | emitir un identificador de sesión nuevo al autenticar y destruir el anterior | Un identificador impuesto antes de autenticar pasa a ser una sesión autenticada. | Pérdida de datos de la sesión anónima al renovarla; se migran los necesarios. | V09 |
| Campos del evento de decisión | `identificadores, decisión, motivo y versión de la política` | cada decisión lleva timestamp, correlation_id, subject_ref, decision, reason_code, policy_version y auth_method | No se puede demostrar cómo se autenticó una sesión. | Más volumen de registro; se acota con la exclusión de tokens y credenciales. | V10 |
| Respuesta de error genérica | `sin detalle de la validación` | el cliente recibe un único mensaje de autenticación fallida; el motivo detallado va al registro | La respuesta dice a quien prueba aserciones ajenas qué comprobación falló (origen, desafío, contador, verificación). | Un usuario legítimo no sabe por qué falla y depende del soporte. | V11 |
| Sin fallback a contraseña | `prohibido` | la passkey no convive con un fallback a contraseña, OTP por SMS o pregunta de recuperación | El atacante degrada el flujo y roba el factor que sí se puede pescar (T-PA-010). | Quien pierde el autenticador no entra hasta recuperar la passkey por un canal ya revisado. | V12 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Relying Party | [Desafío, origen y verificación](config.yaml) | [Desafío de un solo uso](Validacion.md#v01)<br>[Verificación de origen y rpId](Validacion.md#v02)<br>[Verificación de usuario](Validacion.md#v03)<br>[Longitud mínima del desafío](Validacion.md#v06)<br>[Vigencia del desafío](Validacion.md#v07)<br>[Tratamiento del contador de firmas](Validacion.md#v08)<br>[Respuesta de error genérica](Validacion.md#v11) |
| Sesión de aplicación | [Cookie de sesión](config.yaml) | [Cookie de sesión segura](Validacion.md#v04)<br>[Sesión nueva al autenticar](Validacion.md#v09) |
| Registro protegido | [Campos y exclusiones](config.yaml) | [Datos excluidos del registro](Validacion.md#v05)<br>[Campos del evento de decisión](Validacion.md#v10) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado sin conexión el 2026-12-22: 31 verificaciones pasan (16 reglas, 11 de parámetro a caso y 4 de coherencia). Con un valor relajado cada vez en una copia de `config.yaml`, falla una regla por cada modificación: 16 de 16. |
| [`pruebas/test_rp_simulada.py`](pruebas/test_rp_simulada.py) | Escrito a mano, no generado. Levanta una Relying Party simulada en 127.0.0.1 que lee `config.yaml`. La aserción es un registro con desafío, origen, hash del RP ID, banderas, contador y una firma HMAC con clave sintética (no es ECDSA ni el formato de WebAuthn); la cookie es la cadena que compone con los atributos de la configuración y el reloj lo mueve la prueba. Comprueba por HTTP el criterio de V01 a V11; cada prueba exige que las variantes defectuosas (desafío reutilizable, origen comodín o sin comprobar, sin verificación de usuario, cookie sin atributos, registro con secretos, desafío corto o sin vencimiento, contador ignorado, sesión conservada, evento incompleto, error con detalle) incumplan el criterio. | Ejecutado sin conexión el 2026-12-22: 11 pruebas pasan (el conjunto conforme cumple y cada defectuoso incumple). No prueba un navegador, un autenticador ni la criptografía de WebAuthn. |

Casos que siguen en parte manuales (modo «Parcial»): la ceremonia con un navegador y un autenticador reales (V01 a V03 y V08), los atributos de la cookie que envía el servidor real (V04 y V09), el generador aleatorio real (V06) y el registro real (V05 y V10). No se ejecutó nada contra un entorno real.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_rp_simulada.py -v   # offline, Relying Party simulada en 127.0.0.1
```

## Operación y escenarios de fallo

- Pérdida del dispositivo: recuperación con un factor de igual fortaleza; sin una vía débil que anule el patrón.
- Autenticador no disponible: alternativa documentada y registrada; no se vuelve a una contraseña sola sin riesgo aceptado.
- Desfase de reloj: tolerancia acotada para el vencimiento del desafío; el desafío vence en el servidor, que no depende del reloj del cliente.
- Contador que no crece: la especificación lo trata como señal y no como prueba, y admite condiciones de carrera o autenticadores sin contador (valor constante en cero); la decisión de rechazar es del patrón (V08) y conviene revisar los rechazos antes de bloquear a un usuario.
- Registro no disponible: continuar con registro local y reconciliar.

## Riesgo residual y límites

- **Recuperación y alta:** una vía de recuperación débil o el registro de un autenticador ajeno anulan la resistencia al phishing; no los cubre este patrón (F08 sin análisis STRIDE).
- **Validación del cliente:** la ligazón de la firma al RP ID la aplican el navegador y el autenticador; la Relying Party solo puede verificar origen y rpIdHash (F06 sin análisis STRIDE).
- **Contador de firmas:** rechazar cuando no crece es decisión del patrón; la especificación lo trata como señal. Los autenticadores que dejan el contador en cero no se detectan por este medio.
- **Sesión posterior:** el patrón fija los atributos de la cookie y el identificador nuevo, pero no la duración ni la caducidad de la sesión, ni la protección contra CSRF.
- **Marcos:** NIST SP 800-53 (OSCAL 5.2.0), W3C WebAuthn Level 3 y tres hojas de OWASP se contrastaron con su texto el 2026-12-22. Las hojas de OWASP están sujetas a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md). W3C WebAuthn no está en `sources.json`. OWASP API Security ya no se cita: el patrón no es una API.
- **Valores:** son hipótesis de laboratorio salvo los que toman el valor de la especificación (16 bytes y 300 s); los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real.
- **`Baseline.md` y `contrato.json`:** son el material original (`contrato.json` cita WebAuthn Level 2 y sus pruebas V01 a V03 son genéricas). No se alinearon para no romper sus enlaces e IDs.

## Adopción

1. Inventariar los flujos de inicio de sesión y los dispositivos compatibles.
2. Definir qué acciones exigen verificación de usuario.
3. Diseñar la recuperación con la misma fortaleza.
4. Medir tasa de fallos y de uso de alternativas.
5. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [W3C WebAuthn Level 3](https://www.w3.org/TR/webauthn-3/): secciones 6.1.1, 7.2, 13.4.3, 13.4.9 y 15.1, leídas en su texto. Respalda el desafío, el origen, las banderas, el contador y la vigencia. Fuente registrada en `sources.json` (inhabilitada, solo para trazabilidad); cláusulas contrastadas con el texto leído el 2026-12-23.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IA-2(8), SC-23 y AU-3. Texto y guía contrastados con el catálogo OSCAL 5.2.0. IA-2 se retiró de la verificación de usuario porque no habla de ella.
- [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html), [Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) y [Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html): leídas en su texto Markdown de `OWASP/CheatSheetSeries` (rama master). Uso sujeto a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md).
- [OSA SP-033 Passkey Authentication](../../../../osa/patterns/sp-033.md): la tarjeta lista amenazas con sus controles NIST, sin cláusulas. Correspondencia: T-PA-001 (phishing hacia un sitio de captura; SC-23, IA-02, SC-08) y T-PA-007 (proxy de phishing en tiempo real; SC-23, SC-08, IA-02) con «Verificación de origen y rpId» (V02), «Desafío de un solo uso» (V01) y la cookie de sesión (V04), en parte; T-PA-003 (clonación de credenciales desde un autenticador comprometido; SI-07, SC-12, AU-06) con «Tratamiento del contador de firmas» (V08), en parte; T-PA-006 (explotación de la recuperación; IA-12, IA-05, CP-02, AU-02) y T-PA-009 (registro de un autenticador ajeno; IA-12, AU-02, AC-03, PM-12) con la recuperación y el alta, que quedan fuera del alcance; T-PA-010 (degradación a un factor phishable; AC-01, CM-06, SA-08, AU-06) tampoco está cubierta. OSA no trata la longitud ni la vigencia del desafío, la sesión nueva, los campos del evento ni el error genérico. Correspondencias orientativas.

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
