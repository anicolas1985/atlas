# API servicio a servicio con OAuth 2.0 client_credentials y mTLS

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Un servicio llama a la API de otro sin un usuario de por medio; no prescribe proveedor de identidad ni PKI.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-31, la CA de clientes entra como ancla del mTLS y cada fila STRIDE cita el caso que la observa; sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Revisión independiente de citas: aprobada el 2026-12-22 (tanda 1 de la ola 1, [informe](../../../../.atlas/decisiones/evidencia/ola-07/revisiones/2026-12-22-014226-review.md)); revisión humana pendiente |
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
  c4_3["Clave JWKS preconfigurada y caché acotada"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3
 end
 subgraph S5["5 · El recurso autoriza y registra"]
  direction TB
  sp5[" "]:::sep
  c5_1["Autorización por scope"]:::ctl
  c5_2["Evento con client_id, sin secretos"]:::ctl
  c5_3["Denegar por defecto"]:::ctl
  c5_4["Identidad solo desde el Gateway"]:::ctl
  sp5 ~~~ c5_1 ~~~ c5_2 ~~~ c5_3 ~~~ c5_4
 end
 S1 --> S2 --> S3 --> S4 --> S5
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S5 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/config.yaml" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c5_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v11" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Amenazas cubiertas (OWASP API Security 2023 y trazabilidad)"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Autenticación rota (API2)"]:::amen
  g1_2["Token robado y reutilizado desde otro servicio"]:::amen
  g1_3["Consumo de recursos sin límite (API4)"]:::amen
  g1_4["Pérdida de trazabilidad"]:::amen
  g1_5["Una clave que no es del emisor, o ya retirada, valida un token"]:::amen
  g1_6["Una cabecera de identidad forjada, o una conexión que evita al Gateway, se acepta"]:::amen
  g1_7["Una ruta sin regla de autorización se permite"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7
 end
 subgraph G2["Fundamentos"]
  direction TB
  gsp2[" "]:::sep
  g2_1["RFC 6749 · OAuth 2.0"]:::fund
  g2_2["RFC 8705 · mTLS y tokens ligados"]:::fund
  g2_3["RFC 9700 · seguridad de OAuth"]:::fund
  g2_4["OWASP API Security 2023"]:::fund
  g2_5["RFC 8725 · JWT"]:::fund
  g2_6["OpenID Connect Core · autenticación de cliente"]:::fund
  g2_7["NIST SP 800-53 · AC-3, AC-6 e IA-5"]:::fund
  g2_8["OWASP Cheat Sheet Series · Secrets Management y Logging"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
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
|  | Clave JWKS preconfigurada y caché acotada | [Validacion.md#v13](Validacion.md#v13) |
| 5 · El recurso autoriza y registra | Autorización por scope | [Validacion.md#v02](Validacion.md#v02) |
|  | Evento con client_id, sin secretos | [Validacion.md#v07](Validacion.md#v07) |
|  | Denegar por defecto | [Validacion.md#v12](Validacion.md#v12) |
|  | Identidad solo desde el Gateway | [Validacion.md#v11](Validacion.md#v11) |

**Amenazas cubiertas (OWASP API Security 2023 y trazabilidad):** [Autenticación rota (API2)](Validacion.md#v05) · [Token robado y reutilizado desde otro servicio](Validacion.md#v04) · [Consumo de recursos sin límite (API4)](Validacion.md#v06) · [Pérdida de trazabilidad](Validacion.md#v07) · [Una clave que no es del emisor, o ya retirada, valida un token](Validacion.md#v13) · [Una cabecera de identidad forjada, o una conexión que evita al Gateway, se acepta](Validacion.md#v11) · [Una ruta sin regla de autorización se permite](Validacion.md#v12)

**Fundamentos:** [RFC 6749 · OAuth 2.0](README.md#estándares-y-fundamentos-técnicos) · [RFC 8705 · mTLS y tokens ligados](README.md#estándares-y-fundamentos-técnicos) · [RFC 9700 · seguridad de OAuth](README.md#estándares-y-fundamentos-técnicos) · [OWASP API Security 2023](README.md#estándares-y-fundamentos-técnicos) · [RFC 8725 · JWT](README.md#estándares-y-fundamentos-técnicos) · [OpenID Connect Core · autenticación de cliente](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 · AC-3, AC-6 e IA-5](README.md#estándares-y-fundamentos-técnicos) · [OWASP Cheat Sheet Series · Secrets Management y Logging](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Arquitectura

El mismo recorrido, visto por zonas de confianza. Un servicio cliente nunca es de confianza plena: su identidad se demuestra en cada llamada.

<!-- atlas:arquitectura -->
**1. Cómo el servicio obtiene su credencial y su token**

El servicio lee su credencial del almacén (F01), se autentica ante el Authorization Server (F02) y recibe un token corto ligado a su certificado (F03). El Gateway comprueba la firma con las claves públicas del JWKS (F05).

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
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
  CA[/"🏛️ CA de clientes<br/>ancla de confianza"/]
 end
 subgraph EDGE["Borde<br/>&nbsp;"]
  G["🚪 Gateway<br/>mTLS · token · cuota"]
 end
 SM -->|"F01 · credencial del cliente 🔒"| CL
 CL -->|"F02 · client_credentials + autenticación 🔒"| AS
 AS -->|"F03 · token ligado al certificado 🔒"| CL
 G -.->|"F05 · claves públicas"| J
 CA -.->|"F08 · ancla de confianza"| G
 style SEC fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style CLI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style IAM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style EDGE fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#0891b2,stroke-width:1.6px
 linkStyle 4 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Almacén de secretos → Servicio cliente | Lectura de secreto o clave privada por canal autenticado | client_id y clave privada (o certificado de cliente) | 🔒 secreto | Solo el servicio cliente lee su credencial; la lectura se registra y la credencial rota. |
| F02 | Servicio cliente → Authorization Server | HTTPS/mTLS · OAuth 2.0 client_credentials (RFC 6749, 4.4) | grant_type=client_credentials, scope, client_assertion (JWT firmado) o certificado mTLS | 🔒 credencial del cliente | El AS autentica al cliente (private_key_jwt o mTLS) y entrega solo los scopes registrados para él. |
| F03 | Authorization Server → Servicio cliente | HTTPS · JSON | access_token, token_type, expires_in, scope | 🔒 token confidencial | El cliente protege el token; el token queda ligado al certificado del cliente. |
| F05 | Gateway → JWKS | HTTPS · GET del JWKS | kid, alg y claves públicas | ✅ integridad crítica | JWKS preconfigurado; rechazar kid desconocido; verificar algoritmo. |
| F08 | CA de clientes → Gateway | Trust store del Gateway, configurado fuera de banda | certificado de la CA de clientes | interno | El Gateway solo completa mTLS con un certificado de cliente emitido por esa CA. |

**2. La llamada servicio a servicio**

El cliente presenta el token y su certificado (F04); el Gateway valida y reenvía la identidad del servicio (F06). El recurso autoriza por scope y audiencia: no basta con que el token sea válido.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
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
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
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

_Zonas: 🟦 Identidad · 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F08 se detallan en «Detalle de interfaces y datos»._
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
| F01 | I · Divulgación de información | Credencial en el repositorio, en la imagen o en una variable de entorno | Almacén de secretos con acceso por identidad de la carga | Almacenamiento de la credencial | [V08](Validacion.md#v08) | guía manual, no ejecutado |
| F01 | I · Divulgación de información | Una credencial rotada o revocada sigue abriendo el almacén | Rotación de la credencial y rechazo de la anterior | Rotación de la credencial | [V09](Validacion.md#v09) | guía manual, no ejecutado |
| F02 | S · Suplantación | Un servicio se hace pasar por otro cliente | Autenticación fuerte de cliente, sin secreto compartido | Autenticación del cliente | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | El cliente pide más scopes de los registrados | Scopes por cliente en lista del AS | Scopes por cliente | [V02](Validacion.md#v02) | escrito, no ejecutado |
| F03 | I · Divulgación de información | Un token robado se usa desde otro servicio | Token ligado al certificado del cliente | Ligadura del token al certificado | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | Un token robado sigue vigente demasiado tiempo | Vigencia corta del access token | Vigencia del access token | [V03](Validacion.md#v03) | escrito, no ejecutado |
| F04 | S · Suplantación | Token usado sin el certificado al que está ligado | Comparar la ligadura del token con el certificado de la conexión | Ligadura del token al certificado | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | D · Denegación de servicio | Un cliente con errores o comprometido agota la capacidad | Cuota por client_id | Cuota por cliente | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F05 | S · Suplantación | Token firmado con un algoritmo o clave no permitidos | Lista de algoritmos y firma verificada contra el JWKS | Algoritmos permitidos | [V03](Validacion.md#v03) | escrito, no ejecutado |
| F05 | S · Suplantación | El Gateway acepta una clave que no pertenece al emisor, o una ya retirada, para validar un token | JWKS preconfigurado, kid desconocido rechazado y caché acotada | Clave JWKS desconocida; Caché del JWKS | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F06 | E · Elevación de privilegios | El servicio cliente accede a operaciones fuera de su scope | Autorización por scope en el servicio recurso | Scopes por cliente | [V02](Validacion.md#v02) | escrito, no ejecutado |
| F06 | S · Suplantación | Un token emitido para otro recurso es aceptado | Audiencia por recurso verificada en cada llamada | Audiencia del token | [V03](Validacion.md#v03) | escrito, no ejecutado |
| F06 | S · Suplantación | El recurso acepta una cabecera de identidad forjada o una conexión que evita al Gateway | Identidad solo del token validado o del canal autenticado con el Gateway | Identidad propagada solo por el Gateway | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F06 | E · Elevación de privilegios | Una ruta o acción sin regla de autorización se permite | Decisión por defecto: denegar | Decisión por defecto | [V12](Validacion.md#v12) | escrito, no ejecutado |
| F07 | R · Repudio | El evento del gateway lleva el token o la client_assertion | Excluir credenciales del evento | Datos excluidos de la telemetría | [V07](Validacion.md#v07) | guía manual, no ejecutado |
| F07 | R · Repudio | Una llamada queda registrada sin el servicio que la hizo | client_id en cada evento | Atribución del cliente | [V07](Validacion.md#v07) | guía manual, no ejecutado |
| F07 | R · Repudio | El evento del recurso lleva el token o el payload de la decisión | Evento con la decisión y sin credenciales | Datos excluidos de la telemetría | [V07](Validacion.md#v07) | guía manual, no ejecutado |
| F07 | R · Repudio | La decisión queda registrada sin el servicio que llamó | client_id también en el evento del recurso | Atribución del cliente | [V07](Validacion.md#v07) | guía manual, no ejecutado |
| F08 | S · Suplantación | Un certificado emitido por otra CA se presenta como un servicio cliente (T-IS-003) | CA de clientes preconfigurada; cualquier otra se rechaza en el handshake | CA de clientes | [V14](Validacion.md#v14) | guía manual, no ejecutado |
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
| F08 | CA de clientes → Gateway | Trust store del Gateway, configurado fuera de banda | certificado de la CA de clientes | interno | El Gateway solo completa mTLS con un certificado de cliente emitido por esa CA. |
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
| Flujo OAuth del servicio | `client_credentials` | Authorization Server | [IETF RFC 6749](https://www.rfc-editor.org/rfc/rfc6749.html) · §4.4: «The client credentials grant type MUST only be used by confidential clients.»; el flujo sirve para pedir acceso a recursos bajo el control del cliente o acordados antes con el servidor de autorización; excluirlo para clientes que actúan por un usuario es lectura del patrón, no texto del RFC; contrastada con el texto del RFC | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Autenticación del cliente | `private_key_jwt` | Authorization Server | [IETF RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html) · §2.5: el servidor de autorización SHOULD exigir autenticación de cliente cuando sea viable y «It is RECOMMENDED to use asymmetric cryptography for client authentication», con mTLS (RFC 8705) o JWT firmado (private_key_jwt); el RFC no prohíbe el secreto compartido, que el patrón excluye; contrastada con el texto del RFC; [IETF RFC 8705](https://www.rfc-editor.org/rfc/rfc8705.html) · §2: con mTLS el servidor de autorización MUST hacer cumplir el vínculo entre cliente y certificado y, si falta el certificado o no coincide, responde invalid_client (RFC 6749 §5.2); contrastada con el texto del RFC; [OpenID Connect Core 1.0](https://openid.net/specs/openid-connect-core-1_0.html) · §9, private_key_jwt: «Clients that have registered a public key sign a JWT using that key.»; la assertion lleva iss y sub con el client_id, un aud que identifica al servidor de autorización y exp, y su jti MUST usarse una sola vez salvo reuso negociado entre las partes; contrastada con el texto de la especificación; [IETF RFC 6749](https://www.rfc-editor.org/rfc/rfc6749.html) · §10.1: «The authorization server is encouraged to consider stronger client authentication means than a client password.»; contrastada con el texto del RFC | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Almacenamiento de la credencial | `almacén de secretos` | Servicio cliente | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5(7) No Embedded Unencrypted Static Authenticators: «Ensure that unencrypted static authenticators are not embedded in applications or other forms of static storage.»; IA-5 pide también proteger el contenido del autenticador contra divulgación y modificación no autorizadas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · Secrets Management Cheat Sheet, §2.7 «Secret Lifecycle»: «Avoid passing secrets through environment variables where feasible, as environment variables risk exposure through process listing, child-process inheritance, crash dumps, and application diagnostic logs.»; la hoja dice «where feasible» y el patrón excluye la variable de entorno en claro; que el almacén sea un secret manager es criterio del patrón (la hoja, §2.2, recomienda centralizar el almacenamiento); contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Rotación de la credencial | `90 días` | Servicio cliente | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5 Authenticator Management: «Changing or refreshing authenticators» con la periodicidad que defina la organización; el control no fija un plazo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · Secrets Management Cheat Sheet, §2.7 «Secret Lifecycle»: «Regularly rotate machine credentials and API keys through automated workflows to limit the validity window of compromised secrets.»; los 90 días son criterio del patrón y no figuran en la hoja; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Scopes por cliente | `lista explícita por client_id` | Authorization Server | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6 Least Privilege: «Employ the principle of least privilege, allowing only authorized accesses for users (or processes acting on behalf of users) that are necessary to accomplish assigned organizational tasks.» (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [IETF RFC 6749](https://www.rfc-editor.org/rfc/rfc6749.html) · §10.3: «The client SHOULD request access tokens with the minimal scope necessary.» y el servidor de autorización SHOULD tener en cuenta la identidad del cliente al decidir qué scope otorga y MAY emitir un token con menos derechos que los pedidos; contrastada con el texto del RFC; [IETF RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html) · §2.3: «The privileges associated with an access token SHOULD be restricted to the minimum required for the particular application or use case.»; contrastada con el texto del RFC | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Vigencia del access token | `300 s` | Authorization Server | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V03 |
| Audiencia del token | `una por recurso` | Gateway | [IETF RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html) · §2.3: «access tokens SHOULD be audience-restricted to a specific resource server or, if that is not feasible, to a small set of resource servers» y «If it was not, the resource server MUST refuse to serve the respective request.»; el patrón exige una audiencia por recurso; contrastada con el texto del RFC; [IETF RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.html) · §3.9: si el mismo emisor emite JWT para más de una parte, el JWT MUST llevar aud y el receptor MUST validarla y rechazar si falta o no corresponde; el patrón la exige siempre; contrastada con el texto del RFC | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Ligadura del token al certificado | `mTLS (cnf)` | Gateway | [IETF RFC 8705](https://www.rfc-editor.org/rfc/rfc8705.html) · §3: el recurso protegido MUST obtener el certificado de cliente de la capa TLS y verificar que coincide con el asociado al token; si no coincide, MUST rechazar con 401 e invalid_token; §3.1: en un JWT el hash del certificado SHOULD representarse con el miembro cnf x5t#S256; contrastada con el texto del RFC; [IETF RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html) · §2.2.1: «Authorization and resource servers SHOULD use mechanisms for sender-constraining access tokens, such as mutual TLS for OAuth 2.0 [RFC8705] or OAuth 2.0 Demonstrating Proof of Possession (DPoP) [RFC9449]»; el RFC lo recomienda (SHOULD) y el patrón lo exige: decisión abierta del programa; contrastada con el texto del RFC | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Algoritmos permitidos | `ES256` | Gateway | [IETF RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.html) · §2.1 (ataques: el algoritmo cambiado a none y RS256 cambiado a HS256), §3.1 («Libraries MUST enable the caller to specify a supported set of algorithms and MUST NOT use any other algorithms when performing cryptographic operations.», y cada clave se usa con un solo algoritmo) y §3.2 (solo algoritmos vigentes; none solo si otro medio protege el JWT de extremo a extremo); el patrón excluye none y los HS* con clave pública; contrastada con el texto del RFC | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Cuota por cliente | `600 por minuto` | Gateway | [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/) · API4:2023 Unrestricted Resource Consumption; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Tolerancia de reloj | `30 s` | Gateway | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Datos excluidos de la telemetría | `token, assertion y clave privada` | Telemetría y SIEM | [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · Logging Cheat Sheet, «Data to exclude»: «The following should usually not be recorded directly in the logs, but instead should be removed, masked, sanitized, hashed, or encrypted», con access tokens, authentication passwords y encryption keys and other primary secrets entre los datos listados; client_assertion y la clave privada no figuran de forma literal y se infieren de esas categorías; la hoja dice «usually» y el patrón exige nunca; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Decisión por defecto | `denegar` | Servicio recurso | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3 Access Enforcement: «Enforce approved authorizations for logical access to information and system resources in accordance with applicable access control policies.»; el control no dice «denegar por defecto» de forma literal. SC-24 Fail in Known State: fallar a un estado conocido que define la organización; que ese estado sea denegar es elección del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
| Clave JWKS desconocida | `JWKS preconfigurado; kid desconocido se rechaza` | Gateway | [IETF RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.html) · §3.10 (el valor de kid se valida antes de buscar la clave, y seguir a ciegas un jku o x5u arbitrario puede causar SSRF: SHOULD proteger contra ello, por ejemplo con una lista de ubicaciones permitidas y sin enviar cookies; la lista es un ejemplo del RFC), §3.8 (las claves MUST pertenecer al emisor) y §3.3 (el JWT MUST rechazarse si falla alguna operación criptográfica); contrastada con el texto del RFC | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V13 |
| Caché del JWKS | `300 s` | Gateway | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
| Identidad propagada solo por el Gateway | `solo por el canal autenticado del Gateway` | Servicio recurso | [IETF RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html) · §4.13: «A reverse proxy MUST therefore sanitize any inbound requests to ensure the authenticity and integrity of all header values relevant for the security of the application servers.» y el enlace entre el proxy y el servidor de aplicación MUST protegerse contra escucha, inyección y repetición de mensajes; que el Gateway del patrón haga de reverse proxy es lectura del patrón; contrastada con el texto del RFC; [IETF RFC 8705](https://www.rfc-editor.org/rfc/rfc8705.html) · §6.5: cómo se comunican de forma segura los metadatos del certificado entre el intermediario y el servidor de aplicación queda fuera del alcance del RFC; contrastada con el texto del RFC | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
| CA de clientes | `preconfigurada` | Gateway | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V14 |
| Atribución del cliente | `client_id en el evento` | Telemetría y SIEM | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
<!-- /atlas:parametros -->

### Parámetros sin fundamento normativo

Tres valores siguen como hipótesis de laboratorio porque ninguna de las fuentes leídas fija un valor ni un criterio para ellos. Lo decide el dueño del patrón.

| Parámetro | Valor | Qué se buscó sin éxito |
|---|---|---|
| Vigencia del access token | `300 s` | RFC 9700 solo menciona una «short lifetime» de los access tokens al hablar de refresh tokens (§4.14) y no fija una duración; RFC 6749, RFC 8705 y RFC 8725 no la tratan para este flujo |
| Caché del JWKS | `300 s` | Ninguna cláusula leída de RFC 8725, 9700 o 8705 trata la caché de claves |
| Tolerancia de reloj | `30 s` | Ninguno de los RFC leídos la menciona |

Los tres son decisiones abiertas del programa ([ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md)) y el patrón los deja como están. El resto de los valores numéricos (`600 por minuto`, `90 días`) tiene fundamento para que el control exista, y el número es criterio.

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
| Decisión por defecto | `denegar` | una ruta o acción sin regla de autorización se deniega; ninguna se permite por omisión | Una ruta nueva queda abierta a cualquier servicio con un token válido hasta que alguien escriba su regla. | Cada ruta nueva exige su regla antes de ponerse en marcha, y un olvido produce 403 en un servicio legítimo. | V12 |
| Clave JWKS desconocida | `JWKS preconfigurado; kid desconocido se rechaza` | las claves salen de un JWKS preconfigurado del emisor; un token con un kid que no está allí se rechaza sin descargar claves de una URL tomada del token | Un token con un kid o un jku manipulados hace que el Gateway use una clave del atacante. | Una rotación de claves sin aviso rechaza tokens legítimos hasta que el Gateway refresque su JWKS. | V13 |
| Caché del JWKS | `300 s` | acotada: lo bastante corta para que una clave retirada deje de valer pronto y lo bastante larga para no depender del emisor en cada llamada; el valor lo fija el dueño | Una clave retirada o comprometida sigue validando tokens mientras dure la caché. | Más consultas al emisor y más dependencia de su disponibilidad. | V13 |
| Identidad propagada solo por el Gateway | `solo por el canal autenticado del Gateway` | el servicio recurso toma la identidad del servicio solo del token validado o del canal autenticado con el Gateway; ignora cualquier cabecera de identidad enviada por el llamador y no acepta conexiones que eviten al Gateway | Un llamador que evita al Gateway o forja una cabecera se hace pasar por otro servicio. | Exige autenticar el enlace Gateway a recurso (mTLS interno o equivalente), con su gestión de certificados. | V11 |
| CA de clientes | `preconfigurada` | el Gateway confía solo en la CA que emite los certificados de los servicios cliente; el nombre de la CA lo fija quien opera la PKI | Cualquier certificado que otra CA haya emitido completa el mTLS y el servicio queda suplantado (T-IS-003). | Rotar la CA obliga a reemitir los certificados de todos los clientes antes de retirar la anterior. | V14 |
| Atribución del cliente | `client_id en el evento` | cada evento del gateway y del recurso lleva el client_id del servicio, nunca la credencial | Una llamada anómala no se puede atribuir a un servicio. La detección en sí es del dominio 11. | Más campos por evento. client_id no es un secreto, pero identifica al servicio. | V07 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Servicio cliente | [Configuración de la credencial](config.yaml) | [Credencial fuera del almacén](Validacion.md#v08)<br>[Rotación y revocación](Validacion.md#v09) |
| Authorization Server | [Configuración del flujo y de los clientes](config.yaml) | [Autenticación débil o cliente no registrado](Validacion.md#v05) |
| Gateway | [Configuración del gateway](config.yaml) | [Token inválido](Validacion.md#v03)<br>[Token sin ligadura al certificado](Validacion.md#v04)<br>[Cuota por cliente](Validacion.md#v06)<br>[Clave JWKS desconocida y caché](Validacion.md#v13) |
| Servicio recurso | [Autorización por scope y audiencia](config.yaml) | [Scope insuficiente](Validacion.md#v02)<br>[Servicio autorizado](Validacion.md#v01)<br>[Ruta sin regla de autorización](Validacion.md#v12)<br>[Identidad forjada en una cabecera](Validacion.md#v11) |
| Telemetría y SIEM | [Campos y exclusiones de eventos](config.yaml) | [Telemetría sin secretos](Validacion.md#v07) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado sin conexión el 2026-12-22: 39 verificaciones pasan. En una copia con siete valores relajados (`grant_type`, `client_authentication`, `access_token_ttl_seconds`, `token_binding`, `allowed_algorithms`, `mtls_required` y `default_decision`), siete reglas fallan. Relajar `gateway.audience` no hace fallar ninguna regla: la audiencia tiene caso (V03) pero no regla de política. |
| [`pruebas/lab/test_casos.py`](pruebas/lab/test_casos.py) | Ejecuta los casos con peticiones de [`casos.json`](casos.json) (V01 a V03, V06, V11, V12 y V13) contra un endpoint de laboratorio autorizado (variables `LAB_*`). Sin variables, se omiten. | Escrito, **no ejecutado** contra ningún entorno real. Con un servidor simulado no versionado, 7 casos pasan si el servidor es conforme y 3 (V11, V12 y V13) fallan si confía en la cabecera de identidad, permite la ruta sin regla y acepta el kid desconocido. |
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

- **Token ligado al remitente:** RFC 9700 §2.2.1 recomienda (SHOULD) restringir el access token a su emisor de la solicitud, con mTLS (RFC 8705) o DPoP (RFC 9449, que el RFC 9700 nombra y no se leyó). El patrón lo exige con mTLS. Que se exija o quede como opción es decisión abierta del programa ([ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md)).
- **Revocación:** un JWT autocontenido no se revoca antes de vencer; la mitigación es la vigencia corta y, con mTLS, la ligadura al certificado.
- **Fuerza bruta contra la credencial del servicio (T-IS-008 de OSA):** el bloqueo por intentos fallidos (AC-07) pertenece al Authorization Server y queda fuera de este patrón.
- **Inyección a lo largo de la cadena (T-IS-005):** la validación de la entrada es el patrón «Validación en servidor y consultas parametrizadas». Este no la redefine.
- **Escucha en el enlace Gateway a recurso (T-IS-002, en ese tramo):** el patrón exige mTLS entre el cliente y el Gateway, y no define cómo se autentica el tramo siguiente. Sigue en el dominio 04.
- **Detección de la anomalía (T-IS-010):** el evento lleva `client_id` y no lleva secretos. Detectar que esa serie es anómala es del dominio 11, no de este patrón.
- **Reutilización de una `client_assertion`:** V05 observa al cliente no registrado o mal autenticado. No observa que la misma assertion se canjee dos veces. Queda como hueco, no como caso cubierto.
- **Enlace Gateway a recurso:** el patrón exige que el recurso tome la identidad solo del token validado o del canal autenticado con el Gateway, y no define cómo se autentica ese enlace (mTLS interno, malla u otro). Es la parte que depende del dominio de identidad de workload (04); no se editó.
- **Cobertura de OWASP API Security 2023:** cubre API2 (autenticación) y API4 (consumo de recursos). Toca API8 solo en cuanto el Gateway exige mTLS; no hay un parámetro de TLS propio y V04 verifica la ligadura, no la versión de TLS. No cubre autorización por función (API5), flujos de negocio (API6), SSRF (API7) ni consumo de terceros (API10); son patrones hermanos.
- **Dependencia de PKI y de un almacén de secretos:** si fallan, el servicio no se autentica. La disponibilidad queda ligada a ellos.
- **Supuestos:** el Authorization Server es confiable, los relojes están sincronizados y los servicios corren con identidad de carga propia.
- **Uso del OWASP Cheat Sheet Series como fuente:** decisión abierta del programa. Lo usan «Almacenamiento de la credencial», «Rotación de la credencial» y «Datos excluidos de la telemetría»; sin su aprobación, los dos primeros quedan apoyados solo en NIST IA-5.
- **Valores:** los números son hipótesis de laboratorio; las cláusulas de RFC, OIDC, NIST SP 800-53 y OWASP se contrastaron con su fuente el 2026-12-22 (ver «Estándares y fundamentos técnicos»). Una revisión independiente de las citas fue aprobada el 2026-12-22 ([informe](../../../../.atlas/decisiones/evidencia/ola-07/revisiones/2026-12-22-014226-review.md)); la revisión humana sigue pendiente. Ninguna prueba se ejecutó contra un entorno real.

## Adopción

1. Inventariar los servicios que se llaman entre sí y sus permisos reales.
2. Registrar cada servicio como cliente en el Authorization Server, con autenticación fuerte (clave privada o mTLS) y scopes mínimos.
3. Mover las credenciales a un almacén de secretos, con rotación automática y registro de lecturas.
4. Habilitar mTLS en el Gateway y emitir tokens ligados al certificado.
5. Convertir la parametría del laboratorio en política propia, aprobada por un responsable competente.
6. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado, guardar la evidencia y revisar con seguridad de la información.

## Estándares y fundamentos técnicos

- [IETF RFC 6749](https://www.rfc-editor.org/rfc/rfc6749.html): §4.4 (client credentials, solo clientes confidenciales), §10.1 (autenticación de cliente más fuerte que una contraseña) y §10.3 (scope mínimo). Texto leído.
- [IETF RFC 8705](https://www.rfc-editor.org/rfc/rfc8705.html): §2 (autenticación de cliente con mTLS), §3 y §3.1 (tokens ligados a certificado) y §6.5 (terminación de TLS). Texto leído.
- [IETF RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html): §2.2.1 (token ligado al remitente, SHOULD), §2.3 (privilegio mínimo y audiencia), §2.5 (autenticación de cliente) y §4.13 (reverse proxy). Texto leído.
- [IETF RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.html): §2.1, §3.1, §3.2, §3.3, §3.8, §3.9 y §3.10. Texto leído.
- [OpenID Connect Core 1.0](https://openid.net/specs/openid-connect-core-1_0.html), §9: autenticación de cliente (`private_key_jwt`). Texto leído.
- [OWASP API Security 2023, API2](https://owasp.org/API-Security/editions/2023/en/0xa2-broken-authentication/) y [API8](https://owasp.org/API-Security/editions/2023/en/0xa8-security-misconfiguration/); API4 para la cuota por cliente.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-3, AC-6, IA-5 (con IA-5(7)) y SC-24. Texto contrastado con el catálogo OSCAL 5.2.0. AC-3 y SC-24 no dicen «denegar por defecto» de forma literal.
- [OWASP Cheat Sheet Series, Secrets Management](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) y [Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): almacenamiento y rotación de credenciales; datos que no deben registrarse.
- [OSA SP-005 SOA Internal Service Usage](../../../../osa/patterns/sp-005.md): T-IS-001 (movimiento lateral) con el almacén, V08 y V09; T-IS-003 (suplantación) con F02, V05 y con la CA de clientes, F08 y V14; T-IS-004 (confianza heredada) con F06, V02, V11 y V12; T-IS-006 (denegación entre servicios) con F04 y V06; T-IS-007 (repetición del token) con V04; T-IS-009 (flujo no autorizado) con V02 y V03. Fuera de este patrón: T-IS-002 en el tramo Gateway-recurso, T-IS-005, T-IS-008 y la detección de T-IS-010 (ver «Riesgo residual y límites»). [OSA SP-030 API Security](../../../../osa/patterns/sp-030.md): solo T-API-011 (robo y repetición del token). El resto de SP-030 pertenece a los patrones hermanos. OSA no trata la caché del JWKS ni el kid desconocido; siguen como criterio de este patrón.

Mapeos orientativos; no equivalencia normativa. Current/Target/GAP corporativos no establecidos.
