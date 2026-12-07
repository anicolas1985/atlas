# Passkeys WebAuthn resistentes a phishing

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. El usuario inicia sesión con una clave criptográfica que nunca sale de su dispositivo y que solo funciona en el sitio legítimo; no prescribe un proveedor de identidad.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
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
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|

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
 end
 B -->|"F05 · emitir challenge"| CHA
 A -->|"F06 · solicitar firma"| SEC
 A -->|"F01 · aserción WebAuthn"| B
 B -->|"F07 · validar firma con clave pública"| CRE
 B -->|"F03 · resultado"| A
 style CLI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style RP fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
 linkStyle 4 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Relying Party → Desafío de un solo uso | Generación de desafío | challenge aleatorio, vigencia | 🔒 interno | El challenge es de un solo uso y expira |
| F06 | Navegador y autenticador → Autenticador | API WebAuthn | challenge, rp_id, origen | 🔒 interno | El navegador solo firma para el RP ID correcto |
| F01 | Navegador y autenticador → Relying Party | HTTPS, aserción WebAuthn | credentialId, clientDataJSON, authenticatorData, signature | 🔒 interno; la clave privada nunca viaja | El servidor valida desafío de un solo uso, origen, hash del rpId, firma y banderas de presencia y verificación de usuario según política. |
| F07 | Relying Party → Credenciales públicas | Verificación | credential_id, firma, contador | 🔒 interno | Se rechaza un contador no creciente |
| F03 | Relying Party → Navegador y autenticador | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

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
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · sesión autenticada 🔒"| C
 B -.->|"F04 · decisión y correlación"| L
 style RP fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style APP fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Relying Party → Sesión de aplicación | Cookie de sesión segura | session_id, auth_method, assurance | 🔒 confidencial (sesión) | La aplicación verifica la sesión y la autorización; nunca recibe la clave privada. |
| F04 | Relying Party → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟩 Aplicación. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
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
 participant n_C as ⚙️ Sesión de aplicación<br/>sesión autenticada
 participant n_L as 🗄️ Registro protegido
 rect rgb(236,253,245)
 Note over n_A,n_CRE: 2. Inicia sesión con un desafío
 n_B->>n_CHA: F05 · emitir challenge
 n_A->>n_SEC: F06 · solicitar firma
 n_A->>n_B: F01 · aserción WebAuthn
 n_B->>n_CRE: F07 · validar firma con clave pública
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se abre la sesión de la aplicación
 n_B->>n_C: F02 · sesión autenticada 🔒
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
 subgraph S1["1 · Desafío"]
  direction TB
  sp1[" "]:::sep
  c1_1["Desafío de un solo uso"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Validar origen"]
  direction TB
  sp2[" "]:::sep
  c2_1["Verificación de origen y rpId"]:::ctl
  c2_2["Verificación de usuario"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Sesión segura"]
  direction TB
  sp3[" "]:::sep
  c3_1["Cookie de sesión segura"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/Validacion.md#v05" "Abrir en el repositorio" _blank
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
  g1_3["Robo de sesión"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 · IA-2, IA-2(8), SC-23, AU-3"]:::fund
  g2_2["OWASP API2:2023 Broken Authentication"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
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
| 2 · Validar origen | Verificación de origen y rpId | [Validacion.md#v02](Validacion.md#v02) |
|  | Verificación de usuario | [Validacion.md#v03](Validacion.md#v03) |
| 3 · Sesión segura | Cookie de sesión segura | [Validacion.md#v04](Validacion.md#v04) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Phishing con retransmisión](Validacion.md#v02) · [Repetición de aserción](Validacion.md#v01) · [Robo de sesión](Validacion.md#v04)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 · IA-2, IA-2(8), SC-23, AU-3](README.md#estándares-y-fundamentos-técnicos) · [OWASP API2:2023 Broken Authentication](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | S · Suplantación | Sitio falso que retransmite el inicio de sesión | Origen y rpId verificados por el servidor | Verificación de origen y rpId | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F01 | T · Manipulación | Reutilización de una aserción capturada | Desafío único, caducable y de un solo uso | Desafío de un solo uso | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | S · Suplantación | Robo o fijación de la cookie de sesión | Cookie Secure, HttpOnly y SameSite; sesión nueva tras autenticar | Cookie de sesión segura | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Sesión sin verificación de usuario cuando la política la exige | Exigir verificación de usuario según el riesgo | Verificación de usuario | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar cómo se autenticó cada sesión | Evento correlacionado por decisión | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Relying Party → Desafío de un solo uso | Generación de desafío | challenge aleatorio, vigencia | 🔒 interno | El challenge es de un solo uso y expira |
| F06 | Navegador y autenticador → Autenticador | API WebAuthn | challenge, rp_id, origen | 🔒 interno | El navegador solo firma para el RP ID correcto |
| F01 | Navegador y autenticador → Relying Party | HTTPS, aserción WebAuthn | credentialId, clientDataJSON, authenticatorData, signature | 🔒 interno; la clave privada nunca viaja | El servidor valida desafío de un solo uso, origen, hash del rpId, firma y banderas de presencia y verificación de usuario según política. |
| F07 | Relying Party → Credenciales públicas | Verificación | credential_id, firma, contador | 🔒 interno | Se rechaza un contador no creciente |
| F02 | Relying Party → Sesión de aplicación | Cookie de sesión segura | session_id, auth_method, assurance | 🔒 confidencial (sesión) | La aplicación verifica la sesión y la autorización; nunca recibe la clave privada. |
| F03 | Relying Party → Navegador y autenticador | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Relying Party → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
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
| Desafío de un solo uso | `único, aleatorio y con vencimiento corto` | Relying Party | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-2(8): acceso a cuentas resistente a repetición | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Verificación de origen y rpId | `estricta` | Relying Party | [OWASP API Security Top 10 2023](https://owasp.org/API-Security/editions/2023/en/0xa2-broken-authentication/) · API2:2023 Broken Authentication | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Verificación de usuario | `requerida según política` | Relying Party | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-2: identificación y autenticación | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Cookie de sesión segura | `Secure, HttpOnly y SameSite; sesión nueva` | Sesión de aplicación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-23: autenticidad de la sesión | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Desafío de un solo uso | `único, aleatorio y con vencimiento corto` | desafío aleatorio de al menos 16 bytes, de un solo uso y con vencimiento de minutos | Una aserción capturada se puede reproducir. | Vencimientos muy cortos fallan con usuarios lentos o con mala conexión. | V01 |
| Verificación de origen y rpId | `estricta` | aceptar solo el origen y el rpId esperados, sin comodines | Un dominio parecido o un subdominio no esperado obtiene una sesión válida. | Un origen demasiado estricto rompe aplicaciones con varios dominios legítimos; se declaran explícitamente. | V02 |
| Verificación de usuario | `requerida según política` | exigir verificación de usuario (biometría o PIN local) para acciones de riesgo; presencia mínima para las demás | Quien tenga el dispositivo desbloqueado accede. | Pedirla siempre degrada la experiencia y empuja al usuario a alternativas más débiles. | V03 |
| Cookie de sesión segura | `Secure, HttpOnly y SameSite; sesión nueva` | cookie con Secure, HttpOnly y SameSite, y un identificador de sesión nuevo tras autenticar | Una cookie robada o fijada da acceso completo. | SameSite estricto rompe flujos entre sitios legítimos; se evalúa por caso. | V04 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Relying Party | [Desafío, origen y verificación](config.yaml) | [Desafío de un solo uso](Validacion.md#v01)<br>[Verificación de origen y rpId](Validacion.md#v02)<br>[Verificación de usuario](Validacion.md#v03) |
| Sesión de aplicación | [Cookie de sesión](config.yaml) | [Cookie de sesión segura](Validacion.md#v04) |
| Registro protegido | [Campos y exclusiones](config.yaml) | [Datos excluidos del registro](Validacion.md#v05) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado: pasa; se comprobó que falla si se relaja un valor. |


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Pérdida del dispositivo: recuperación con un factor de igual fortaleza; sin una vía débil que anule el patrón.
- Autenticador no disponible: alternativa documentada y registrada; no se vuelve a una contraseña sola sin riesgo aceptado.
- Desfase de reloj: tolerancia acotada para el vencimiento del desafío.
- Registro no disponible: continuar con registro local y reconciliar.

## Riesgo residual y límites

- **Recuperación:** una vía de recuperación débil anula la resistencia al phishing; no la cubre este patrón.
- **Marcos:** NIST SP 800-53 contrastado con OSCAL 5.2.0; OWASP API2:2023 se citó por tema (autenticación rota) y no por su lista de controles específica a WebAuthn.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Inventariar los flujos de inicio de sesión y los dispositivos compatibles.
2. Definir qué acciones exigen verificación de usuario.
3. Diseñar la recuperación con la misma fortaleza.
4. Medir tasa de fallos y de uso de alternativas.
5. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IA-2, IA-2(8), SC-23 y AU-3. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [OWASP API2:2023 Broken Authentication](https://owasp.org/API-Security/editions/2023/en/0xa2-broken-authentication/): contrastado con su texto; trata la autenticación débil, no WebAuthn en concreto.

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
