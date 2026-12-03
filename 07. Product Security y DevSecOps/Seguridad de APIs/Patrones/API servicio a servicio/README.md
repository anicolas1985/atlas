# API servicio a servicio con OAuth 2.0 client_credentials y mTLS

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Un servicio llama a la API de otro sin un usuario de por medio; no prescribe proveedor de identidad ni PKI.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Llamadas entre servicios con identidad propia (flujo `client_credentials`), tokens JWT y, cuando hay mTLS, tokens ligados al certificado |
| Fuera de alcance | Servicios que actúan en nombre de un usuario (token exchange), mallas de servicios, webhooks y APIs públicas con usuarios |

## Aplicabilidad

**Úsalo cuando:** el consumidor es un servicio o proceso sin usuario interactivo, con identidad propia, que llama a una API protegida por un Authorization Server.

**No lo uses (o adáptalo) cuando:** el servicio actúa en nombre de un usuario (hace falta propagar su identidad), la API es pública para usuarios finales o la infraestructura no permite gestionar certificados ni secretos.

## El recorrido de una petición

<!-- atlas:diagrama -->
**El problema.** El servicio de facturación llama al servicio de inventario. No hay un usuario que se autentique: la identidad es la del propio servicio. Si su credencial se filtra, un atacante opera como ese servicio, con todos sus permisos, sin segundo factor y sin que nadie lo note. Las fallas típicas son la credencial olvidada en un repositorio, un token robado y reutilizado desde otro lugar, y permisos mucho mayores que los necesarios.

**La idea.** Tres decisiones lo contienen. La credencial vive en un almacén de secretos y rota; el token está atado al certificado del servicio y dura minutos; y cada servicio tiene solo los scopes que necesita, que verifica el recurso y no solo el emisor.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Credencial protegida"]
  direction TB
  sp1[" "]:::sep
  c1_1["Credencial en almacén de secretos"]:::ctl
  c1_2["Rotación periódica"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · El cliente se autentica"]
  direction TB
  sp2[" "]:::sep
  c2_1["Autenticación fuerte (clave privada o mTLS)"]:::ctl
  c2_2["Scopes mínimos por cliente"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Token acotado"]
  direction TB
  sp3[" "]:::sep
  c3_1["Vigencia corta"]:::ctl
  c3_2["Audiencia por recurso"]:::ctl
  c3_3["Ligado al certificado"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
 end
 subgraph S4["4 · El Gateway valida"]
  direction TB
  sp4[" "]:::sep
  c4_1["mTLS, firma y algoritmo"]:::ctl
  c4_2["Cuota por cliente"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 subgraph S5["5 · El recurso autoriza y registra"]
  direction TB
  sp5[" "]:::sep
  c5_1["Autorización por scope"]:::ctl
  c5_2["Evento con client_id, sin secretos"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/config.yaml" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v07" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Amenazas cubiertas (OWASP API Security 2023)"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Autenticación rota (API2)"]:::amen
  g1_2["Configuración insegura (API8)"]:::amen
  g1_3["Consumo de recursos sin límite (API4)"]:::amen
  g1_4["Pérdida de trazabilidad"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos"]
  direction TB
  gsp2[" "]:::sep
  g2_1["RFC 6749 · OAuth 2.0"]:::fund
  g2_2["RFC 8705 · mTLS y tokens ligados"]:::fund
  g2_3["RFC 9700 · seguridad de OAuth"]:::fund
  g2_4["OWASP API Security 2023"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Credencial protegida** — _¿Dónde vive la credencial del servicio y quién puede leerla?_<br>Si falla: la credencial filtrada permite operar como el servicio sin segundo factor.
- **2 · El cliente se autentica** — _¿Cómo demuestra el servicio quién es ante el emisor?_<br>Si falla: cualquiera con un secreto compartido filtrado se hace pasar por el servicio.
- **3 · Token acotado** — _¿El token sirve solo para quien lo pidió, para este recurso y por poco tiempo?_<br>Si falla: un token robado sirve desde otro lugar, para otros recursos o por mucho tiempo.
- **4 · El Gateway valida** — _¿La llamada trae un token válido y el certificado asociado?_<br>Si falla: responde 401 y no consulta al recurso.
- **5 · El recurso autoriza y registra** — _¿Este servicio puede hacer esta operación y queda registrado?_<br>Si falla: responde 403 y registra la decisión.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Credencial protegida | Credencial en almacén de secretos | [Validacion.md#v08](Validacion.md#v08) |
|  | Rotación periódica | [config.yaml](config.yaml) |
| 2 · El cliente se autentica | Autenticación fuerte (clave privada o mTLS) | [Validacion.md#v05](Validacion.md#v05) |
|  | Scopes mínimos por cliente | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Token acotado | Vigencia corta | [Validacion.md#v03](Validacion.md#v03) |
|  | Audiencia por recurso | [Validacion.md#v03](Validacion.md#v03) |
|  | Ligado al certificado | [Validacion.md#v04](Validacion.md#v04) |
| 4 · El Gateway valida | mTLS, firma y algoritmo | [Validacion.md#v03](Validacion.md#v03) |
|  | Cuota por cliente | [Validacion.md#v06](Validacion.md#v06) |
| 5 · El recurso autoriza y registra | Autorización por scope | [Validacion.md#v02](Validacion.md#v02) |
|  | Evento con client_id, sin secretos | [Validacion.md#v07](Validacion.md#v07) |

**Amenazas cubiertas (OWASP API Security 2023):** [Autenticación rota (API2)](Validacion.md#v05) · [Configuración insegura (API8)](Validacion.md#v04) · [Consumo de recursos sin límite (API4)](Validacion.md#v06) · [Pérdida de trazabilidad](Validacion.md#v07)

**Fundamentos:** [RFC 6749 · OAuth 2.0](README.md#estándares-y-fundamentos-técnicos) · [RFC 8705 · mTLS y tokens ligados](README.md#estándares-y-fundamentos-técnicos) · [RFC 9700 · seguridad de OAuth](README.md#estándares-y-fundamentos-técnicos) · [OWASP API Security 2023](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Arquitectura

El mismo recorrido, visto por zonas de confianza. Un servicio cliente nunca es de confianza plena: su identidad se demuestra en cada llamada.

<!-- atlas:arquitectura -->
**1. Cómo el servicio obtiene su credencial y su token**

El servicio lee su credencial del almacén (F01), se autentica ante el Authorization Server (F02) y recibe un token corto ligado a su certificado (F03). El Gateway comprueba la firma con las claves públicas del JWKS (F05).

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph SEC["Gestión de secretos<br/>&nbsp;"]
  SM[("🗝️ Almacén de secretos")]
 end
 subgraph CLI["Servicio cliente<br/>&nbsp;"]
  CL(["🤖 Servicio cliente<br/>identidad propia"])
 end
 subgraph IAM["Identidad<br/>&nbsp;"]
  AS["🔑 Authorization Server"]
  J[/"📜 JWKS<br/>claves públicas"/]
 end
 subgraph EDGE["Borde<br/>&nbsp;"]
  G["🚪 Gateway<br/>mTLS · token · cuota"]
 end
 SM -->|"F01 · credencial del cliente 🔒"| CL
 CL -->|"F02 · client_credentials + autenticación 🔒"| AS
 AS -->|"F03 · token ligado al certificado 🔒"| CL
 G -.->|"F05 · claves públicas"| J
 style SEC fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style CLI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style IAM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style EDGE fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Almacén de secretos → Servicio cliente | Lectura de secreto o clave privada por canal autenticado | client_id y clave privada (o certificado de cliente) | 🔒 secreto | Solo el servicio cliente lee su credencial; la lectura se registra y la credencial rota. |
| F02 | Servicio cliente → Authorization Server | HTTPS/mTLS · OAuth 2.0 client_credentials (RFC 6749, 4.4) | grant_type=client_credentials, scope, client_assertion (JWT firmado) o certificado mTLS | 🔒 credencial del cliente | El AS autentica al cliente (private_key_jwt o mTLS) y entrega solo los scopes registrados para él. |
| F03 | Authorization Server → Servicio cliente | HTTPS · JSON | access_token, token_type, expires_in, scope | 🔒 token confidencial | El cliente protege el token; el token queda ligado al certificado del cliente. |
| F05 | Gateway → JWKS | HTTPS · GET del JWKS | kid, alg y claves públicas | ✅ integridad crítica | JWKS preconfigurado; rechazar kid desconocido; verificar algoritmo. |

**2. La llamada servicio a servicio**

El cliente presenta el token y su certificado (F04); el Gateway valida y reenvía la identidad del servicio (F06). El recurso autoriza por scope y audiencia: no basta con que el token sea válido.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph CLI["Servicio cliente<br/>&nbsp;"]
  CL(["🤖 Servicio cliente<br/>identidad propia"])
 end
 subgraph EDGE["Borde<br/>&nbsp;"]
  G["🚪 Gateway<br/>mTLS · token · cuota"]
 end
 subgraph APP["Zona de aplicación<br/>&nbsp;"]
  R["⚙️ Servicio recurso<br/>autoriza por scope y audiencia"]
 end
 CL -->|"F04 · llamada con token + mTLS 🔒"| G
 G -->|"F06 · identidad del servicio 🔒"| R
 style CLI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style EDGE fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style APP fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F04 | Servicio cliente → Gateway | HTTPS mTLS · GET/POST | Authorization: Bearer, certificado de cliente, recurso solicitado | 🔒 token confidencial | El Gateway valida mTLS, token, audiencia, scope y cuota por client_id. |
| F06 | Gateway → Servicio recurso | HTTPS autenticado entre servicios | client_id (sub), scope, audiencia, request_id | 🔒 identidad | El recurso autoriza por scope y audiencia; no confía en cabeceras enviadas por el cliente. |

**3. Qué queda registrado**

Gateway y recurso registran quién llamó, qué decisión se tomó y por qué, sin token ni certificado privado (F07).

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph EDGE["Borde<br/>&nbsp;"]
  G["🚪 Gateway<br/>mTLS · token · cuota"]
 end
 subgraph APP["Zona de aplicación<br/>&nbsp;"]
  R["⚙️ Servicio recurso<br/>autoriza por scope y audiencia"]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("📈 Colector y SIEM")]
 end
 G -.->|"F07 · evento sin token"| L
 R -.->|"F07 · decisión sin payload"| L
 style EDGE fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style APP fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#d97706,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Gateway → Colector y SIEM | Canal de telemetría autenticado | timestamp (UTC), request_id, client_id, route, status, decision, reason_code, policy_version | evento sin secretos | Nunca token, assertion ni clave privada; verificar cobertura e integridad. |
| F07 | Servicio recurso → Colector y SIEM | Canal de telemetría autenticado | Los mismos campos, emitidos por el servicio recurso | evento sin secretos | Igual que el evento del Gateway. |

_Zonas: 🟦 Identidad · 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

```mermaid
sequenceDiagram
 participant SM as Almacén de secretos
 participant C as Servicio cliente
 participant AS as Authorization Server
 participant G as Gateway
 participant R as Servicio recurso
 participant L as SIEM
 C->>SM: F01 leer su credencial
 C->>AS: F02 client_credentials + autenticación del cliente
 AS-->>C: F03 access_token (ligado al certificado)
 C->>G: F04 llamada con token + certificado mTLS
 G->>G: Validar mTLS, firma, aud, scope, cuota
 alt Token o certificado inválido
 G-->>C: 401
 else Válido
 G->>R: F06 identidad del servicio (client_id, scope)
 R->>R: Autorizar por scope y audiencia
 alt Scope insuficiente
 R-->>G: 403
 else Autorizado
 R-->>G: 200
 end
 G-->>C: Respuesta
 end
 G->>L: F07 request_id, client_id, decisión
```

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | I · Divulgación de información | Credencial en el repositorio, en la imagen o en una variable de entorno | Almacén de secretos con acceso por identidad de la carga y rotación | Almacenamiento de la credencial; Rotación de la credencial | [V08](Validacion.md#v08) | guía manual, no ejecutado |
| F02 | S · Suplantación | Un servicio se hace pasar por otro cliente | Autenticación fuerte de cliente, sin secreto compartido | Autenticación del cliente | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | El cliente pide más scopes de los registrados | Scopes por cliente en lista del AS | Scopes por cliente | [V02](Validacion.md#v02) | escrito, no ejecutado |
| F03 | I · Divulgación de información | Robo del token y uso desde otro servicio | Token ligado al certificado y vigencia corta | Ligadura del token al certificado; Vigencia del access token | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | S · Suplantación | Token usado sin el certificado al que está ligado | Comparar la ligadura del token con el certificado de la conexión | Ligadura del token al certificado | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | D · Denegación de servicio | Un cliente con errores o comprometido agota la capacidad | Cuota por client_id | Cuota por cliente | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F05 | S · Suplantación | Token firmado con un algoritmo o clave no permitidos | Lista de algoritmos y firma verificada contra el JWKS | Algoritmos permitidos | [V03](Validacion.md#v03) | escrito, no ejecutado |
| F06 | E · Elevación de privilegios | El servicio cliente accede a operaciones fuera de su scope | Autorización por scope en el servicio recurso | Scopes por cliente; Audiencia del token | [V02](Validacion.md#v02) | escrito, no ejecutado |
| F06 | S · Suplantación | Un token emitido para otro recurso es aceptado | Audiencia por recurso verificada en cada llamada | Audiencia del token | [V03](Validacion.md#v03) | escrito, no ejecutado |
| F07 | R · Repudio | Llamadas de un servicio sin atribución | client_id en cada evento | Datos excluidos de la telemetría | [V07](Validacion.md#v07) | guía manual, no ejecutado |
| F07 | R · Repudio | Decisiones de autorización sin rastro | Evento del recurso con la decisión, sin payload | Datos excluidos de la telemetría | [V07](Validacion.md#v07) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Almacén de secretos → Servicio cliente | Lectura de secreto o clave privada por canal autenticado | client_id y clave privada (o certificado de cliente) | 🔒 secreto | Solo el servicio cliente lee su credencial; la lectura se registra y la credencial rota. |
| F02 | Servicio cliente → Authorization Server | HTTPS/mTLS · OAuth 2.0 client_credentials (RFC 6749, 4.4) | grant_type=client_credentials, scope, client_assertion (JWT firmado) o certificado mTLS | 🔒 credencial del cliente | El AS autentica al cliente (private_key_jwt o mTLS) y entrega solo los scopes registrados para él. |
| F03 | Authorization Server → Servicio cliente | HTTPS · JSON | access_token, token_type, expires_in, scope | 🔒 token confidencial | El cliente protege el token; el token queda ligado al certificado del cliente. |
| F04 | Servicio cliente → Gateway | HTTPS mTLS · GET/POST | Authorization: Bearer, certificado de cliente, recurso solicitado | 🔒 token confidencial | El Gateway valida mTLS, token, audiencia, scope y cuota por client_id. |
| F05 | Gateway → JWKS | HTTPS · GET del JWKS | kid, alg y claves públicas | ✅ integridad crítica | JWKS preconfigurado; rechazar kid desconocido; verificar algoritmo. |
| F06 | Gateway → Servicio recurso | HTTPS autenticado entre servicios | client_id (sub), scope, audiencia, request_id | 🔒 identidad | El recurso autoriza por scope y audiencia; no confía en cabeceras enviadas por el cliente. |
| F07 | Gateway → Colector y SIEM | Canal de telemetría autenticado | timestamp (UTC), request_id, client_id, route, status, decision, reason_code, policy_version | evento sin secretos | Nunca token, assertion ni clave privada; verificar cobertura e integridad. |
| F07 | Servicio recurso → Colector y SIEM | Canal de telemetría autenticado | Los mismos campos, emitidos por el servicio recurso | evento sin secretos | Igual que el evento del Gateway. |
<!-- /atlas:interfaces -->

Ejemplo sintético de solicitud de token (los valores son ficticios):

```http
POST /oauth/token HTTP/1.1
Host: id.example.invalid
Content-Type: application/x-www-form-urlencoded

grant_type=client_credentials&scope=inventario.leer&client_assertion_type=urn:ietf:params:oauth:client-assertion-type:jwt-bearer&client_assertion=<jwt-firmado-redacted>
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Flujo OAuth del servicio | `client_credentials` | Authorization Server | [IETF RFC 6749](https://www.rfc-editor.org/rfc/rfc6749.html) · sección 4.4 | sugerido | identificada, sin contrastar con la cláusula | V10 |
| Autenticación del cliente | `private_key_jwt` | Authorization Server | [IETF RFC 8705](https://www.rfc-editor.org/rfc/rfc8705.html) · autenticación de cliente con mTLS (sin contrastar la sección); OpenID Connect Core 1.0 · sección 9, autenticación del cliente (sin contrastar) | sugerido | identificada, sin contrastar con la cláusula | V05 |
| Almacenamiento de la credencial | `almacén de secretos` | Servicio cliente | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Rotación de la credencial | `90 días` | Servicio cliente | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Scopes por cliente | `lista explícita por client_id` | Authorization Server | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6 Least Privilege (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Vigencia del access token | `300 s` | Authorization Server | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V03 |
| Audiencia del token | `una por recurso` | Gateway | [IETF RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html) · mejores prácticas de OAuth (sin contrastar la sección) | sugerido | identificada, sin contrastar con la cláusula | V03 |
| Ligadura del token al certificado | `mTLS (cnf)` | Gateway | [IETF RFC 8705](https://www.rfc-editor.org/rfc/rfc8705.html) · tokens de acceso ligados a certificado (sin contrastar la sección) | sugerido | identificada, sin contrastar con la cláusula | V04 |
| Algoritmos permitidos | `ES256` | Gateway | [IETF RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.html) · sección 3.1 | sugerido | identificada, sin contrastar con la cláusula | V03 |
| Cuota por cliente | `600 por minuto` | Gateway | [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/) · API4:2023 Unrestricted Resource Consumption; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Tolerancia de reloj | `30 s` | Gateway | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Datos excluidos de la telemetría | `token, assertion y clave privada` | Telemetría y SIEM | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Flujo OAuth del servicio | `client_credentials` | client_credentials solo para servicios sin usuario; nunca para clientes que actúan por un usuario | Usar este flujo con un usuario ignora su identidad y su consentimiento. | Los servicios que actúan por un usuario necesitan otro flujo (token exchange), fuera de este patrón. | V10 |
| Autenticación del cliente | `private_key_jwt` | autenticación fuerte: private_key_jwt o mTLS; evitar el secreto compartido (client_secret_basic o client_secret_post) | Un secreto compartido filtrado equivale a la identidad del servicio. | Hay que gestionar claves o certificados por servicio. | V05 |
| Almacenamiento de la credencial | `almacén de secretos` | almacén de secretos con acceso por la identidad de la carga; nunca en repositorio, imagen ni variable de entorno en claro | La credencial en un repositorio o imagen la ve cualquiera con acceso a ellos. | Más dependencia del almacén: si cae, el servicio no obtiene su credencial (usar caché acotada). | V08 |
| Rotación de la credencial | `90 días` | periódica y automática; el período lo fija el riesgo y el requisito aplicable (criterio de ingeniería) | Una credencial filtrada sigue válida durante mucho tiempo. | La rotación frecuente y manual causa caídas; exige automatización. | V09 |
| Scopes por cliente | `lista explícita por client_id` | mínimo privilegio: solo los scopes que el servicio necesita, en una lista del AS | Un servicio comprometido accede a todo lo que permite un scope amplio. | Cada cambio de funcionalidad exige actualizar el registro de scopes. | V02 |
| Vigencia del access token | `300 s` | corta, del orden de minutos; no hay un valor normativo único | Un token robado sirve durante más tiempo. | Más solicitudes al AS y más dependencia de su disponibilidad. | V03 |
| Audiencia del token | `una por recurso` | audiencia específica de cada recurso, verificada en cada llamada | Un token sirve en servicios para los que no se emitió (confused deputy). | Más emisiones de token si el servicio llama a muchos recursos. | V03 |
| Ligadura del token al certificado | `mTLS (cnf)` | tokens ligados al certificado del cliente cuando hay mTLS; alternativa: DPoP (RFC 9449) | Un token robado se usa desde cualquier lugar. | Requiere una PKI de servicios y rotación de certificados. | V04 |
| Algoritmos permitidos | `ES256` | lista explícita de algoritmos asimétricos; nunca none ni HS* con clave pública | Aceptar none o confundir algoritmos permite falsificar tokens. | Cambiar de algoritmo exige coordinar el AS y el Gateway. | V03 |
| Cuota por cliente | `600 por minuto` | por client_id, según la capacidad del recurso y la criticidad; la existencia de cuota es el requisito (API4:2023), el valor es de cada API | Un servicio con errores o comprometido agota al recurso. | Bloquea ráfagas legítimas de procesos batch. | V06 |
| Tolerancia de reloj | `30 s` | pocos segundos, solo lo necesario para el desfase real entre relojes (criterio de ingeniería) | Abre una ventana en la que se acepta un token ya vencido. | Desfases de reloj producen 401 intermitentes a servicios legítimos. | V10 |
| Datos excluidos de la telemetría | `token, assertion y clave privada` | nunca registrar token, client_assertion ni clave privada | Quien lea el SIEM obtiene credenciales utilizables. | Menos contexto forense: se compensa con request_id y client_id. | V07 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Servicio cliente | [Configuración de la credencial](config.yaml) | [Credencial fuera del almacén](Validacion.md#v08)<br>[Rotación y revocación](Validacion.md#v09) |
| Authorization Server | [Configuración del flujo y de los clientes](config.yaml) | [Autenticación débil o cliente no registrado](Validacion.md#v05) |
| Gateway | [Configuración del gateway](config.yaml) | [Token inválido](Validacion.md#v03)<br>[Token sin ligadura al certificado](Validacion.md#v04)<br>[Cuota por cliente](Validacion.md#v06) |
| Servicio recurso | [Autorización por scope y audiencia](config.yaml) | [Scope insuficiente](Validacion.md#v02)<br>[Servicio autorizado](Validacion.md#v01) |
| Telemetría y SIEM | [Campos y exclusiones de eventos](config.yaml) | [Telemetría sin secretos](Validacion.md#v07) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado: pasa; se comprobó que falla si se relaja un valor. |
| [`pruebas/lab/test_casos.py`](pruebas/lab/test_casos.py) | Ejecuta los casos con peticiones de [`casos.json`](casos.json) contra un endpoint de laboratorio autorizado (variables `LAB_*`). | Escrito, **no ejecutado** contra ningún entorno. |
| [`pruebas/postman/`](pruebas/postman/coleccion.postman_collection.json) | Colección de Postman generada desde `casos.json`, con entorno de ejemplo de variables **vacías**. | Escrita, **no ejecutada** contra ningún entorno real. |

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
LAB_BASE_URL=... python3 -m pytest pruebas/lab -v   # solo laboratorio autorizado
```

## Operación y escenarios de fallo

- Credencial caducada o rotada mal: el servicio cliente no obtiene token y falla cerrado; vigilar la edad de la credencial antes de que venza.
- AS no disponible: los tokens vigentes siguen sirviendo hasta que venzan; después, las llamadas fallan. Definir caché acotada de credenciales y alertas.
- Cliente comprometido: revocar el cliente en el AS y rotar su credencial; el impacto dura hasta el vencimiento del token (minutos).
- Cuota: 429 con `Retry-After`; dimensionar por capacidad del recurso y no por conveniencia del cliente.

## Riesgo residual y límites

- **Revocación:** un JWT autocontenido no se revoca antes de vencer; la mitigación es la vigencia corta y, con mTLS, la ligadura al certificado.
- **Cobertura de OWASP API Security 2023:** cubre API2 (autenticación) y parte de API4 y API8 para servicios. No cubre autorización por función (API5), flujos de negocio (API6), SSRF (API7) ni consumo de terceros (API10); son patrones hermanos.
- **Dependencia de PKI y de un almacén de secretos:** si fallan, el servicio no se autentica. La disponibilidad queda ligada a ellos.
- **Supuestos:** el Authorization Server es confiable, los relojes están sincronizados y los servicios corren con identidad de carga propia.
- **Valores:** los números son hipótesis de laboratorio; las cláusulas de OWASP API y NIST SP 800-53 están contrastadas con su fuente y las demás referencias no; ninguna prueba se ejecutó contra un entorno real.

## Adopción

1. Inventariar los servicios que se llaman entre sí y sus permisos reales.
2. Registrar cada servicio como cliente en el Authorization Server, con autenticación fuerte (clave privada o mTLS) y scopes mínimos.
3. Mover las credenciales a un almacén de secretos, con rotación automática y registro de lecturas.
4. Habilitar mTLS en el Gateway y emitir tokens ligados al certificado.
5. Convertir la parametría del laboratorio en política propia, aprobada por un responsable competente.
6. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado, guardar la evidencia y revisar con seguridad de la información.

## Estándares y fundamentos técnicos

- [IETF RFC 6749](https://www.rfc-editor.org/rfc/rfc6749.html), sección 4.4 (client credentials). Cláusula identificada, sin contrastar.
- [IETF RFC 8705](https://www.rfc-editor.org/rfc/rfc8705.html): autenticación de cliente con mTLS y tokens de acceso ligados a certificado. Sin contrastar la cláusula.
- [IETF RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html): mejores prácticas de seguridad de OAuth 2.0. Sin contrastar la cláusula.
- OpenID Connect Core 1.0, sección 9: autenticación del cliente (`private_key_jwt`). Sin contrastar la cláusula.
- [OWASP API Security 2023, API2](https://owasp.org/API-Security/editions/2023/en/0xa2-broken-authentication/) y [API8](https://owasp.org/API-Security/editions/2023/en/0xa8-security-misconfiguration/).
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-6 (mínimo privilegio), IA-5 (gestión de autenticadores), SC-8. Controles contrastados con el catálogo OSCAL de NIST (Rev. 5.2.0).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
