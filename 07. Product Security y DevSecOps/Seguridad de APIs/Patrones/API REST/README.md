# API REST protegida con OAuth 2.0 y JWT

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Contrato OpenAPI](openapi.yaml) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. API de lectura de recursos por tenant; no prescribe proveedor ni exige WAF para toda API.

[Política propuesta](../../../../01.%20Gobierno%20y%20Riesgo/Pol%C3%ADticas/POL-APP-001.md) · [Lineamiento](../../Lineamiento.md) · [Estándar](../../Estandar.md) · [Trazabilidad y brechas](../../Trazabilidad.md)

| Si estás revisando | Entrá por |
|---|---|
| Diseño | [Aplicabilidad](#aplicabilidad), [arquitectura](#arquitectura) y [riesgo residual](#riesgo-residual-y-límites) |
| Implementación | [Interfaces y datos](#detalle-de-interfaces-y-datos), [contrato](openapi.yaml) y [configuración](config.yaml) |
| Evidencia | [Controles y pruebas](Validacion.md) y [trazabilidad normativa](../../Trazabilidad.md) |

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.4 (borrador) |
| Última revisión | 2026-12-31, cada fila STRIDE cita el caso que observa esa mitigación y el OpenAPI nombra los estados que esos casos afirman; sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | API REST de lectura de recursos por tenant, con OAuth 2.0 (authorization code + PKCE) y JWT |
| Fuera de alcance | Servicio a servicio, GraphQL, gRPC, webhooks, refresh tokens y flujos de negocio sensibles (ver «Riesgo residual y límites») |

## Aplicabilidad

**Úsalo cuando:** la API la consumen clientes interactivos con un token de acceso JWT emitido por un Authorization Server, y hay más de un tenant cuyos datos no deben mezclarse.

**No lo uses (o adáptalo) cuando:** el consumidor es otro servicio sin usuario (requiere otro flujo OAuth), la API es GraphQL o gRPC, o la API es interna sin identidad de usuario. El WAF es opcional: se justifica por el riesgo de exposición de cada API, no por defecto.

## El recorrido de una petición

<!-- atlas:diagrama -->
**El problema.** Un cliente pide `GET /v1/resources/r-123`. Para responder sin riesgo hay que resolver, en orden, cuatro preguntas: quién es, si su credencial vale, si puede ver *ese* objeto de *ese* tenant y si queda rastro de lo que pasó. Cuando una falla aparecen las amenazas de OWASP API Security 2023 que cubre este patrón: acceso a objetos ajenos, autenticación rota, exceso de datos, consumo sin límite, rutas olvidadas. Se suma la pérdida de telemetría, que OWASP 2023 ya no lista como categoría (era API10:2019).

**La idea.** Ninguna capa decide sola. El WAF filtra tráfico pero no conoce permisos; el Gateway valida el token pero no sabe de quién es cada objeto; solo el backend puede decidirlo. Por eso el recorrido tiene cinco etapas y cada una responde una pregunta distinta.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Cliente obtiene el token"]
  direction TB
  sp1[" "]:::sep
  c1_1["Authorization code con PKCE"]:::ctl
  c1_2["Redirect URI exacta"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Borde filtra el tráfico"]
  direction TB
  sp2[" "]:::sep
  c2_1["WAF y protección volumétrica"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Gateway valida el token"]
  direction TB
  sp3[" "]:::sep
  c3_1["Firma, emisor, audiencia y algoritmo"]:::ctl
  c3_2["JWKS preconfigurado"]:::ctl
  c3_3["Cuota por sujeto"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
 end
 subgraph S4["4 · Backend autoriza el objeto"]
  direction TB
  sp4[" "]:::sep
  c4_1["Autorización por objeto y tenant"]:::ctl
  c4_2["Denegar por defecto"]:::ctl
  c4_3["Backend no alcanzable desde internet"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3
 end
 subgraph S5["5 · Datos y evidencia"]
  direction TB
  sp5[" "]:::sep
  c5_1["Consulta parametrizada por tenant"]:::ctl
  c5_2["Respuesta limitada a id y name"]:::ctl
  c5_3["Evento sin token ni payload"]:::ctl
  sp5 ~~~ c5_1 ~~~ c5_2 ~~~ c5_3
 end
 S1 --> S2 --> S3 --> S4 --> S5
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S5 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/config.yaml" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/config.yaml" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/README.md#detalle-de-interfaces-y-datos" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md#v07" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Amenazas cubiertas (OWASP API Security 2023 y telemetría)"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Acceso a objetos ajenos (BOLA)"]:::amen
  g1_2["Autenticación rota"]:::amen
  g1_3["Propiedades de objeto no autorizadas"]:::amen
  g1_4["Consumo de recursos sin límite"]:::amen
  g1_5["Inventario de APIs"]:::amen
  g1_6["Pérdida de telemetría"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6
 end
 subgraph G2["Fundamentos"]
  direction TB
  gsp2[" "]:::sep
  g2_1["RFC 9700 · OAuth"]:::fund
  g2_2["RFC 8725 · JWT"]:::fund
  g2_3["RFC 8705 · token ligado a certificado"]:::fund
  g2_4["OWASP API Security 2023"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Cliente obtiene el token** — _¿Cómo obtiene el cliente una credencial difícil de interceptar o reutilizar?_<br>Si falla: un código o token robado podría usarse desde otro cliente (RFC 9700 describe este riesgo).
- **2 · Borde filtra el tráfico** — _¿Es tráfico legítimo y soportable?_<br>Si falla: el volumen o el tráfico malicioso llega hasta la identidad y el backend. El WAF es opcional en este patrón: depende del riesgo de la API.
- **3 · Gateway valida el token** — _¿El token es auténtico, vigente y emitido para esta API?_<br>Si falla: responde 401 y no consulta al backend (caso V02).
- **4 · Backend autoriza el objeto** — _¿Este usuario puede ver este objeto de este tenant?_<br>Si falla: responde 404 uniforme sin datos (caso V03).
- **5 · Datos y evidencia** — _¿Se devuelve solo lo necesario y queda evidencia sin filtrar secretos?_<br>Si falla: hay sobreexposición de campos o falta cobertura de telemetría (casos V04 y V07).

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Cliente obtiene el token | Authorization code con PKCE | [config.yaml](config.yaml) |
|  | Redirect URI exacta | [config.yaml](config.yaml) |
| 2 · Borde filtra el tráfico | WAF y protección volumétrica | [README.md#detalle-de-interfaces-y-datos](README.md#detalle-de-interfaces-y-datos) |
| 3 · Gateway valida el token | Firma, emisor, audiencia y algoritmo | [Validacion.md#v02](Validacion.md#v02) |
|  | JWKS preconfigurado | [Validacion.md#v08](Validacion.md#v08) |
|  | Cuota por sujeto | [Validacion.md#v05](Validacion.md#v05) |
| 4 · Backend autoriza el objeto | Autorización por objeto y tenant | [Validacion.md#v03](Validacion.md#v03) |
|  | Denegar por defecto | [Validacion.md#v09](Validacion.md#v09) |
|  | Backend no alcanzable desde internet | [Validacion.md#v10](Validacion.md#v10) |
| 5 · Datos y evidencia | Consulta parametrizada por tenant | [Validacion.md#v03](Validacion.md#v03) |
|  | Respuesta limitada a id y name | [Validacion.md#v04](Validacion.md#v04) |
|  | Evento sin token ni payload | [Validacion.md#v07](Validacion.md#v07) |

**Amenazas cubiertas (OWASP API Security 2023 y telemetría):** [Acceso a objetos ajenos (BOLA)](Validacion.md#v03) · [Autenticación rota](Validacion.md#v02) · [Propiedades de objeto no autorizadas](Validacion.md#v04) · [Consumo de recursos sin límite](Validacion.md#v05) · [Inventario de APIs](Validacion.md#v06) · [Pérdida de telemetría](Validacion.md#v07)

**Fundamentos:** [RFC 9700 · OAuth](README.md#estándares-y-fundamentos-técnicos) · [RFC 8725 · JWT](README.md#estándares-y-fundamentos-técnicos) · [RFC 8705 · token ligado a certificado](README.md#estándares-y-fundamentos-técnicos) · [OWASP API Security 2023](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Arquitectura

El mismo recorrido, visto por zonas de confianza.

<!-- atlas:arquitectura -->
**1. El camino de la petición**

Cómo viaja `GET /v1/resources/r-123` desde el cliente hasta el dato y vuelve: cada salto es una capa que puede rechazarla.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph EXT["Zona no confiable<br/>&nbsp;"]
  C(["👤 Cliente"])
 end
 subgraph EDGE["Borde<br/>&nbsp;"]
  W["🛡️ WAF<br/>protección volumétrica"]
  G["🚪 Gateway<br/>token · cuota · esquema"]
 end
 subgraph APP["Zona de aplicación<br/>&nbsp;"]
  B["⚙️ Backend<br/>autorización por objeto"]
  P{{"⚖️ Política de acceso"}}
  DB[("🗄️ Datos por tenant")]
 end
 C -->|"F03 · GET + Bearer 🔒"| W
 W -->|"F04 · TLS 🔒"| G
 G -->|"F06 · TLS autenticado 🔒"| B
 B -->|"F07 · ¿permitido?"| P
 B -->|"F08 · consulta parametrizada"| DB
 DB -->|"F09 · id y name"| B
 style EXT fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style EDGE fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style APP fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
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
| F03 | Cliente → WAF | HTTPS · GET | Authorization: Bearer, resource_id, X-Request-ID si se permite | 🔒 token confidencial | El borde valida el protocolo. El Gateway valida token, ruta, cuota y límites, y genera el identificador confiable. |
| F04 | WAF → Gateway | TLS entre WAF y Gateway | Los mismos campos que F03, reenviados | 🔒 token confidencial | El Gateway valida token, ruta, cuota y límites. |
| F06 | Gateway → Backend | HTTPS autenticado entre servicios | Token o contexto de identidad íntegro y verificable, request_id, resource_id | 🔒 identidad confidencial | El Backend verifica la identidad del intermediario y la autenticidad del contexto; no confía en headers del cliente. |
| F07 | Backend → Política de acceso | Evaluación local o PDP autenticado | subject, tenant, action, resource_id, atributos del recurso | interno | El Backend o el PDP deciden; denegar por defecto; nunca tomar el tenant del cliente sin comprobarlo. |
| F08 | Backend → Datos por tenant | Driver de base de datos por canal cifrado | tenant_id y resource_id, siempre parametrizados | interno | La base limita el rol; filtro por tenant y objeto. |
| F09 | Datos por tenant → Backend | Driver de base de datos por canal cifrado | id y name (datos sintéticos) | dato de negocio mínimo | El Backend aplica la allowlist de respuesta. |

**2. Cómo se obtiene y se comprueba la identidad**

El cliente consigue su token en el Authorization Server (F01–F02). El Gateway no le pregunta al servidor en cada petición: valida la firma con las claves públicas del JWKS (F05).

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph EXT["Zona no confiable<br/>&nbsp;"]
  C(["👤 Cliente"])
 end
 subgraph IAM["Identidad<br/>&nbsp;"]
  AS["🔑 Authorization Server"]
  J[/"📜 JWKS<br/>claves públicas"/]
 end
 subgraph EDGE["Borde<br/>&nbsp;"]
  G["🚪 Gateway<br/>token · cuota · esquema"]
 end
 C -->|"F01 · login OAuth + PKCE 🔒"| AS
 AS -->|"F02 · access token 🔒"| C
 G -.->|"F05 · claves públicas"| J
 style EXT fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style IAM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style EDGE fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Cliente → Authorization Server | HTTPS · OAuth 2.0 authorization code + PKCE S256 (cliente interactivo) | client_id, redirect_uri, code_challenge, state. En el token endpoint: code_verifier | 🔒 code_verifier confidencial, temporal | AS: redirect URI exacta, código y verifier, cliente según su tipo. El cliente valida state. |
| F02 | Authorization Server → Cliente | HTTPS · JSON | access_token, token_type, expires_in | 🔒 token confidencial | El AS emite; el cliente protege el token y verifica la respuesta. |
| F05 | Gateway → JWKS | HTTPS · GET del JWKS | kid, kty, alg y claves públicas | ✅ integridad crítica | URL del JWKS preconfigurada; no aceptar jku arbitrario; verificar tipo y algoritmo. |

**3. Qué queda registrado**

Gateway y Backend envían un evento por cada decisión, sin token ni datos de negocio (F10), a una zona de observabilidad separada.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph EDGE["Borde<br/>&nbsp;"]
  G["🚪 Gateway<br/>token · cuota · esquema"]
 end
 subgraph APP["Zona de aplicación<br/>&nbsp;"]
  B["⚙️ Backend<br/>autorización por objeto"]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("📈 Colector y SIEM")]
 end
 G -.->|"F10 · evento sin token"| L
 B -.->|"F10 · decisión sin payload"| L
 style EDGE fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style APP fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#d97706,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F10 | Gateway → Colector y SIEM | Canal de telemetría autenticado | timestamp (UTC), request_id, route, status, decision, reason_code, policy_version; sujeto pseudonimizado si hace falta | evento sin secretos | Nunca token, code_verifier, datos de negocio ni headers crudos. Verificar cobertura e integridad. |
| F10 | Backend → Colector y SIEM | Canal de telemetría autenticado | Los mismos campos, emitidos por el Backend | evento sin secretos | Igual que el evento del Gateway. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟧 Borde · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

El Gateway no sustituye la autorización del backend. La red impide acceso directo al backend; la identidad del Gateway tampoco sustituye la identidad del usuario. El WAF no conoce por sí solo el permiso sobre un objeto.

## Secuencia de extremo a extremo

```mermaid
sequenceDiagram
 participant C as Cliente
 participant AS as Authorization Server
 participant G as Gateway
 participant J as JWKS
 participant B as Backend
 participant DB as Datos
 participant L as SIEM
 C->>AS: F01 authorization code + PKCE
 AS-->>C: F02 access_token
 C->>G: F03 GET /v1/resources/r-123 + Bearer
 G->>J: F05 JWKS si cache requiere actualización
 J-->>G: Claves públicas
 G->>G: Validar firma, issuer, aud, exp, scope, cuota
 alt Token inválido
 G-->>C: 401
 else Token válido
 G->>B: F06 solicitud por canal autenticado
 B->>B: F07 validar identidad, acción, tenant y objeto
 alt Objeto no autorizado
 B-->>G: 404 según política uniforme
 else Permiso confirmado
 B->>DB: F08 SELECT parametrizado por tenant y resource_id
 DB-->>B: F09 datos mínimos
 B-->>G: 200 Resource
 end
 G-->>C: Respuesta filtrada
 end
 G->>L: F10 request_id, decisión, status
 B->>L: F10 decisión de objeto si procesada
```

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar (un parámetro o caso inexistente rompe la generación).

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | S · Suplantación | Interceptar o redirigir el código de autorización hacia un destino del atacante | PKCE S256 y redirect URI exacta | Método PKCE; Redirect URI | [V24](Validacion.md#v24) | escrito en parte, no ejecutado |
| F02 | I · Divulgación de información | Robo del access token en tránsito por no verificar al par | TLS 1.3 con verificación del certificado del par | TLS preferido y verificación de pares | [V14](Validacion.md#v14) | guía manual, no ejecutado |
| F02 | I · Divulgación de información | Un access token robado sigue siendo válido demasiado tiempo | Vigencia corta del access token, definida por la capacidad de revocar | Vigencia del access token | [V22](Validacion.md#v22) | guía manual, no ejecutado |
| F03 | D · Denegación de servicio | Ráfagas de un solo sujeto que agotan la cuota | Cuota por sujeto | Cuota por sujeto | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F03 | D · Denegación de servicio | Solicitudes lentas que retienen recursos del gateway | Timeout de solicitud acotado | Timeout de solicitud | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F03 | T · Manipulación | Método o ruta no previstos que llegan al backend | Solo rutas del catálogo; el resto da 404 | — | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F03 | D · Denegación de servicio | Cuerpos o páginas enormes que agotan el servicio | Límite de tamaño de cuerpo y de página | Tamaño máximo del cuerpo; Tamaño máximo de página | [V16](Validacion.md#v16) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | Mensajes de error o cabeceras que revelan la implementación | Errores genéricos, métodos limitados y cabeceras de seguridad | Métodos HTTP permitidos; Cabeceras de seguridad; Detalle de errores | [V17](Validacion.md#v17) | escrito en parte, no ejecutado |
| F03 | E · Elevación de privilegios | APIs o versiones olvidadas siguen expuestas | Inventario de APIs y retiro de versiones | Inventario de APIs; Retiro de versiones | [V18](Validacion.md#v18) | escrito en parte, no ejecutado |
| F04 | S · Suplantación | Token falsificado, vencido o emitido para otra API | Lista de algoritmos permitidos e iss y aud verificados | Algoritmos permitidos; Emisor y audiencia | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F04 | S · Suplantación | Se acepta un token ya vencido por un desfase de reloj amplio | Tolerancia de reloj de pocos segundos | Tolerancia de reloj | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F05 | S · Suplantación | Clave pública falsa (jku arbitrario o kid desconocido) | JWKS preconfigurado; rechazar claves no verificables | Clave JWKS desconocida | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F05 | S · Suplantación | Una clave rotada o retirada sigue aceptándose por la caché | Caché del JWKS acotada y rotación observada | Caché del JWKS | [V23](Validacion.md#v23) | guía manual, no ejecutado |
| F06 | S · Suplantación | Llamada directa al backend que evita Gateway, token y cuota | Backend no alcanzable desde internet; canal autenticado | Acceso directo desde internet | [V10](Validacion.md#v10) | guía manual, no ejecutado |
| F07 | E · Elevación de privilegios | Decisión permisiva cuando el PDP falla | Denegar por defecto | Decisión por defecto | [V09](Validacion.md#v09) | guía manual, no ejecutado |
| F07 | E · Elevación de privilegios | Acceso a un objeto de otro tenant (BOLA) | Autorización por objeto con tenant de la identidad verificada | Autorización por objeto; Origen del tenant | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | Inyección al concatenar tenant_id o resource_id en la consulta | Consultas parametrizadas | Consultas parametrizadas | [V21](Validacion.md#v21) | guía manual, no ejecutado |
| F08 | T · Manipulación | La consulta omite el filtro por tenant y devuelve un objeto ajeno | Filtro por tenant obligatorio; el efecto visible es un 404 uniforme | Filtro por tenant | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F08 | E · Elevación de privilegios | El rol de la base puede modificar el esquema o escribir | Rol de solo lectura del recurso | Rol de la base | [V14](Validacion.md#v14) | guía manual, no ejecutado |
| F09 | I · Divulgación de información | Exceso de datos o atributos internos en la respuesta | Allowlist de campos de respuesta | Respuesta permitida | [V04](Validacion.md#v04) | escrito, no ejecutado |
| F10 | R · Repudio | El evento del gateway lleva token, code_verifier o payload | Excluir credenciales y payload de la telemetría | Datos excluidos de la telemetría | [V20](Validacion.md#v20) | guía manual, no ejecutado |
| F10 | R · Repudio | La fuente deja de emitir y la pérdida no se detecta | Alerta de pérdida de cobertura de la telemetría | — | [V07](Validacion.md#v07) | guía manual, no ejecutado |
| F10 | R · Repudio | La retención no coincide con la política y no se puede investigar, o se conserva de más | Retención de eventos igual al plazo definido | Retención de eventos | [V15](Validacion.md#v15) | guía manual, no ejecutado |
| F10 | R · Repudio | El evento del backend lleva el payload de la decisión o credenciales | Evento del backend con la decisión y sin payload | Datos excluidos de la telemetría | [V20](Validacion.md#v20) | guía manual, no ejecutado |
| F10 | R · Repudio | La retención del evento de objeto no coincide con la política | El mismo plazo de retención que el evento del gateway | Retención de eventos | [V15](Validacion.md#v15) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`; los campos de telemetría coinciden con `config.yaml`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Cliente → Authorization Server | HTTPS · OAuth 2.0 authorization code + PKCE S256 (cliente interactivo) | client_id, redirect_uri, code_challenge, state. En el token endpoint: code_verifier | 🔒 code_verifier confidencial, temporal | AS: redirect URI exacta, código y verifier, cliente según su tipo. El cliente valida state. |
| F02 | Authorization Server → Cliente | HTTPS · JSON | access_token, token_type, expires_in | 🔒 token confidencial | El AS emite; el cliente protege el token y verifica la respuesta. |
| F03 | Cliente → WAF | HTTPS · GET | Authorization: Bearer, resource_id, X-Request-ID si se permite | 🔒 token confidencial | El borde valida el protocolo. El Gateway valida token, ruta, cuota y límites, y genera el identificador confiable. |
| F04 | WAF → Gateway | TLS entre WAF y Gateway | Los mismos campos que F03, reenviados | 🔒 token confidencial | El Gateway valida token, ruta, cuota y límites. |
| F05 | Gateway → JWKS | HTTPS · GET del JWKS | kid, kty, alg y claves públicas | ✅ integridad crítica | URL del JWKS preconfigurada; no aceptar jku arbitrario; verificar tipo y algoritmo. |
| F06 | Gateway → Backend | HTTPS autenticado entre servicios | Token o contexto de identidad íntegro y verificable, request_id, resource_id | 🔒 identidad confidencial | El Backend verifica la identidad del intermediario y la autenticidad del contexto; no confía en headers del cliente. |
| F07 | Backend → Política de acceso | Evaluación local o PDP autenticado | subject, tenant, action, resource_id, atributos del recurso | interno | El Backend o el PDP deciden; denegar por defecto; nunca tomar el tenant del cliente sin comprobarlo. |
| F08 | Backend → Datos por tenant | Driver de base de datos por canal cifrado | tenant_id y resource_id, siempre parametrizados | interno | La base limita el rol; filtro por tenant y objeto. |
| F09 | Datos por tenant → Backend | Driver de base de datos por canal cifrado | id y name (datos sintéticos) | dato de negocio mínimo | El Backend aplica la allowlist de respuesta. |
| F10 | Gateway → Colector y SIEM | Canal de telemetría autenticado | timestamp (UTC), request_id, route, status, decision, reason_code, policy_version; sujeto pseudonimizado si hace falta | evento sin secretos | Nunca token, code_verifier, datos de negocio ni headers crudos. Verificar cobertura e integridad. |
| F10 | Backend → Colector y SIEM | Canal de telemetría autenticado | Los mismos campos, emitidos por el Backend | evento sin secretos | Igual que el evento del Gateway. |
<!-- /atlas:interfaces -->

Ejemplo sintético de solicitud:

```http
GET /v1/resources/r-123 HTTP/1.1
Host: api.example.invalid
Authorization: Bearer <access-token-redacted>
Accept: application/json
```

Claims ilustrativos, no token firmado:

```json
{"iss":"https://id.example.invalid","aud":"resource-api","sub":"user-42","tenant_id":"tenant-a","scope":"resources:read","exp":1893456300,"iat":1893456000}
```

El claim tenant_id es propio de este escenario, debe provenir de emisor confiable y corresponder al modelo de autorización. No usar un ID token como access token.

Respuesta:

```json
{"id":"r-123","name":"Recurso de ejemplo"}
```

## Baseline y configuración

[Parámetros ilustrativos](config.yaml). Valores de TTL, cuota y timeout son hipótesis de laboratorio, no recomendaciones universales. RFC 9700 guía OAuth, RFC 8725 guía validación JWT, RFC 8705 es opción para token ligado al certificado; la política de objeto corresponde a OWASP API1:2023 y NIST AC-3/AC-6. TLS 1.3 preferido según compatibilidad; no desactivar verificación de certificados.

```mermaid
flowchart TD
 P["Configuración versionada"] --> A["AS: clientes, redirect, PKCE"]
 P --> G["Gateway: issuer, aud, algoritmo, cuota"]
 P --> B["Backend: tenant, objeto, acción"]
 P --> D["BD: rol y filtro"]
 P --> L["SIEM: minimización"]
 A --> T["Pruebas de integración"]
 G --> T
 B --> T
 D --> T
 L --> T
```

### Parametría fundamentada según marcos

Cada parámetro indica su fundamento. *Carácter*: sugerido, descriptivo u obligatorio por instrumento formal citado. *Revisión*: "identificada" significa que la fuente está citada pero no se contrastó con la cláusula. Un mapeo entre marcos no implica equivalencia. Los valores sin fundamento son hipótesis de laboratorio o criterios a resolver. Las citas se contrastaron el 2026-12-21 con: RFC 9700, RFC 8725 y RFC 8705 (texto en rfc-editor.org); las páginas API1–API4, API8, API9 y el resumen Top 10 de OWASP API Security 2023; el catálogo OSCAL de NIST SP 800-53 Rev. 5.2.0; el PDF de NIST SP 800-52 Rev.2; las hojas Query Parameterization y Logging del OWASP Cheat Sheet Series; y la tarjeta OSA SP-030 (copia local). Cuando una cláusula cubre solo en parte el parámetro, la tabla lo dice.

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Flujo OAuth | `authorization_code` | Authorization Server | [IETF RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html) · §2.1.1 (authorization code con PKCE), §2.1.2 (implicit: SHOULD NOT) y §2.4 (password: MUST NOT); contrastada con el texto del RFC | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
| Método PKCE | `S256` | Authorization Server | [IETF RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html) · §2.1.1 (PKCE obligatorio para clientes públicos y recomendado para confidenciales; S256 es el único método que no expone el verifier), §4.5.3.1 (PKCE frente a la inyección de código) y §4.8.2 (rechazar un code_verifier si no hubo code_challenge); contrastada con el texto del RFC | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V24 |
| Redirect URI | `coincidencia exacta` | Authorization Server | [IETF RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html) · §2.1 y §4.1.3 (el servidor MUST usar coincidencia exacta de cadenas; solo varía el puerto en localhost de apps nativas); contrastada con el texto del RFC | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V24 |
| Vigencia del access token | `300 s` | Authorization Server | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V22 |
| Algoritmos permitidos | `RS256` | Gateway | [IETF RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.html) · §2.1 (amenazas: alg none y cambio de RS256 a HS256), §3.1 (el llamador fija el conjunto de algoritmos y cada clave se usa con uno solo) y §3.2 (solo algoritmos vigentes; none solo si otro medio protege el JWT); contrastada con el texto del RFC; [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa2-broken-authentication/) · API2:2023 Broken Authentication: «Accepts unsigned/weakly signed JWT tokens ({"alg":"none"})» figura entre las condiciones de vulnerabilidad; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Emisor y audiencia | `iss y aud verificados` | Gateway | [IETF RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.html) · §3.8 (validar que las claves pertenecen al emisor, MUST), §3.9 (si el mismo emisor emite JWT para más de una parte, el JWT MUST llevar aud y el receptor MUST validarlo y rechazar si falta o no corresponde; el patrón lo exige siempre) y §3.12 (reglas de validación excluyentes entre tipos de JWT, con aud distinto por uso); contrastada con el texto del RFC; [IETF RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html) · §2.3 (el resource server MUST rechazar un access token que no era para él); contrastada con el texto del RFC | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Clave JWKS desconocida | `rechazar si no es verificable` | Gateway | [IETF RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.html) · §3.10 (no seguir a ciegas jku o x5u arbitrarios por riesgo de SSRF: SHOULD proteger contra ello, por ejemplo con una lista de ubicaciones permitidas y sin enviar cookies; la lista es un ejemplo del RFC), §3.8 (las claves deben pertenecer al emisor) y §3.3 (rechazar el JWT si falla alguna operación criptográfica); contrastada con el texto del RFC | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Caché del JWKS | `300 s` | Gateway | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V23 |
| Tolerancia de reloj | `30 s` | Gateway | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Cuota por sujeto | `60 por minuto` | Gateway | [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/) · API4:2023 Unrestricted Resource Consumption: «Implement a limit on how often a client can interact with the API within a defined timeframe (rate limiting)», ajustado a las necesidades del negocio; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Timeout de solicitud | `2000 ms` | Gateway | [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/) · API4:2023 Unrestricted Resource Consumption: «Execution timeouts» figura entre los límites cuya ausencia o ajuste inadecuado hace vulnerable a la API; el valor no está en la fuente; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
| Tamaño máximo de encabezados | `8192 bytes` | Gateway | [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/) · API4:2023 Unrestricted Resource Consumption: «Define and enforce a maximum size of data on all incoming parameters and payloads»; aplicar el límite a los encabezados es una extensión del patrón; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
| Orígenes CORS permitidos | `lista vacía` | Gateway | [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa8-security-misconfiguration/) · API8:2023 Security Misconfiguration: «A Cross-Origin Resource Sharing (CORS) policy is missing or improperly set» y, para clientes de navegador, «implement a proper Cross-Origin Resource Sharing (CORS) policy»; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V13 |
| Autorización por objeto | `requerida por el patrón` | Backend | [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/) · API1:2023 Broken Object Level Authorization: «check if the logged-in user has access to perform the requested action on the record in every function that uses an input from the client»; comparar el ID de la sesión con el del parámetro no basta; contrastada con el texto fuente de OWASP; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3 Access Enforcement (aplicar las autorizaciones aprobadas); AC-6 Least Privilege (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Origen del tenant | `contexto de identidad verificado` | Backend | [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/) · API1:2023 Broken Object Level Authorization: cobertura parcial: exige validar el permiso del usuario autenticado sobre el objeto pedido y advierte que el ID llega manipulable por el cliente; que el tenant salga solo del contexto de identidad verificado es decisión de diseño del patrón; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Decisión por defecto | `denegar` | Backend | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3 Access Enforcement (aplicar solo autorizaciones aprobadas; el control no dice «denegar por defecto» de forma literal); SC-24 Fail in Known State (fallar a un estado conocido definido por la organización; que sea «denegar» es elección del patrón) (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Respuesta permitida | `solo id y name` | Backend | [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa3-broken-object-property-level-authorization/) · API3:2023 Broken Object Property Level Authorization: «cherry-pick specific object properties», «schema-based response validation» y datos devueltos «to the bare minimum»; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Acceso directo desde internet | `denegado` | Backend | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7 Boundary Protection (conectar con redes externas solo por interfaces gestionadas y separar las subredes de componentes públicos de las redes internas) (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Consultas parametrizadas | `sí` | Base de datos | [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/cheatsheets/Query_Parameterization_Cheat_Sheet.html) · Query Parameterization Cheat Sheet: «SQL Injection is best prevented through the use of parameterized queries», hecha del lado del servidor; contrastada con el texto fuente de OWASP; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-10 Information Input Validation (validar la entrada: cubre el objetivo, no la técnica) (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V21 |
| Filtro por tenant | `requerido por el patrón` | Base de datos | [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/) · API1:2023 Broken Object Level Authorization: «check if the logged-in user has access to perform the requested action on the record in every function that uses an input from the client to access a record in the database»; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Rol de la base | `solo lectura del recurso` | Base de datos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6 Least Privilege (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V14 |
| TLS preferido y verificación de pares | `1.3 con verify_peer activo` | Transporte | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-8 Transmission Confidentiality and Integrity (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-52 Rev.2](https://csrc.nist.gov/pubs/sp/800/52/r2/final) · §3.1 (los servidores federales deben soportar TLS 1.3 desde 2024-01-01; para aplicaciones de ciudadanos y empresas, TLS 1.2 shall y 1.3 should) y §4.5.1 (el cliente debe validar el certificado del servidor y su revocación); contrastada con el texto de la publicación; [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa8-security-misconfiguration/) · API8:2023 Security Misconfiguration: «all API communications ... happen over an encrypted communication channel (TLS), regardless of whether it is an internal or public-facing API»; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V14 |
| Datos excluidos de la telemetría | `token, code_verifier, payload y header Authorization` | Telemetría y SIEM | [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · Logging Cheat Sheet, «Data to exclude»: access tokens, session ids, contraseñas y «encryption keys and other primary secrets» no deben registrarse directamente (se eliminan, enmascaran o se guardan como hash); code_verifier, header Authorization y payload no figuran de forma literal: se infieren de esas categorías; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V20 |
| Retención de eventos | `90 días` | Telemetría y SIEM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-11 Audit Record Retention (conservar los registros durante un período definido por la organización) (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · Logging Cheat Sheet, «Disposal of logs»: no destruir los registros antes del período de retención requerido ni conservarlos más allá de él; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V15 |
| Tamaño máximo del cuerpo | `1 MiB` | Gateway | [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/) · API4:2023 Unrestricted Resource Consumption: «maximum size of data on all incoming parameters and payloads» y «maximum upload file size»; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V16 |
| Tamaño máximo de página | `100 elementos` | Gateway | [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/) · API4:2023 Unrestricted Resource Consumption: «Number of records per page to return in a single request-response» y validación en el servidor del parámetro que controla la cantidad de registros; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V16 |
| Métodos HTTP permitidos | `solo GET` | Gateway | [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa8-security-misconfiguration/) · API8:2023 Security Misconfiguration: «Be specific about which HTTP verbs each API can be accessed by: all other HTTP verbs should be disabled»; responder 405 es elección del patrón; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V17 |
| Cabeceras de seguridad | `HSTS, nosniff y Cache-Control` | Gateway | [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa8-security-misconfiguration/) · API8:2023 Security Misconfiguration: «Security or cache control directives are not sent to clients» y «include applicable Security Headers»; la lista concreta es del patrón; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V17 |
| Detalle de errores | `genérico` | Backend | [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa8-security-misconfiguration/) · API8:2023 Security Misconfiguration: «Error messages include stack traces, or expose other sensitive information»; contrastada con el texto fuente de OWASP; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11 Error Handling (mensajes que informan lo necesario sin revelar información explotable) (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V17 |
| Inventario de APIs | `obligatorio y publicado` | Gobierno de la API | [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa9-improper-inventory-management/) · API9:2023 Improper Inventory Management: «Inventory all API hosts and document important aspects of each one» (entorno, quién accede y versión) y documentación actualizada; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V18 |
| Retiro de versiones | `410 al retirarlas` | Gobierno de la API | [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa9-improper-inventory-management/) · API9:2023 Improper Inventory Management: «There is no retirement plan for each API version» como condición de vulnerabilidad y análisis de riesgo de las versiones antiguas; el estado 410 y la revisión periódica son elección del patrón; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V18 |
<!-- /atlas:parametros -->

### Parámetros sin fundamento normativo

Tres valores siguen como hipótesis de laboratorio porque ninguna de las fuentes leídas fija un valor ni un criterio para ellos. Por eso la tabla dice «criterio a resolver»: lo decide el dueño del patrón según su Authorization Server, su Gateway y su capacidad de revocar.

| Parámetro | Valor | Qué se buscó sin éxito |
|---|---|---|
| Vigencia del access token | `300 s` | RFC 9700 solo trata la vida de los refresh tokens (§4.14); OWASP API2:2023 exige validar `exp`, no fija una duración |
| Caché del JWKS | `300 s` | RFC 8725, RFC 9700 y RFC 8705 no tratan la caché de claves |
| Tolerancia de reloj | `30 s` | Ninguno de los tres RFC leídos la menciona |

El Timeout de solicitud (`2000 ms`), la Retención (`90 días`) y los demás valores numéricos tienen fundamento para que el control exista, y el número sigue siendo criterio (así lo dice su columna «Revisión»).

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Flujo OAuth | `authorization_code` | authorization_code con PKCE; sin implicit (RFC 9700 2.1.2: SHOULD NOT) ni password (2.4: MUST NOT) | Permitir implicit o password expone tokens en el navegador o credenciales al cliente. | Los clientes máquina a máquina necesitan otro flujo (client_credentials): se define aparte, no se fuerza este. | V11 |
| Método PKCE | `S256` | S256; nunca plain ni ausente. RFC 9700 exige PKCE a los clientes públicos y lo recomienda a los confidenciales: el patrón lo exige a todos | Aceptar `plain` o no exigir PKCE permite usar un código de autorización interceptado. | Clientes antiguos sin S256 dejan de funcionar hasta actualizarse. | V24 |
| Redirect URI | `coincidencia exacta` | coincidencia exacta, sin comodines ni prefijos | Comodines o prefijos permiten redirigir el código a un destino del atacante. | Cada entorno o puerto debe registrarse: más fricción operativa. | V24 |
| Vigencia del access token | `300 s` | corta, del orden de minutos; el valor sale de la capacidad de revocar y de la carga (no hay valor normativo único) | Un token robado sirve durante más tiempo. | Más renovaciones: más carga y latencia en el Authorization Server, y mayor impacto si este cae. | V22 |
| Algoritmos permitidos | `RS256` | lista explícita de algoritmos asimétricos; nunca `none` ni HS* con clave pública (RFC 8725 2.1, 3.1 y 3.2). RS256 es elección de este patrón, no mandato del RFC | Aceptar `none` o confundir algoritmos permite falsificar tokens. | Cambiar de algoritmo exige coordinar el Authorization Server y el Gateway. | V02 |
| Emisor y audiencia | `iss y aud verificados` | verificar siempre iss y aud contra valores fijos (RFC 8725 3.8 y 3.9) | Aceptar tokens emitidos para otro servicio (confused deputy). | Un error de configuración del aud rechaza todo el tráfico legítimo. | V02 |
| Clave JWKS desconocida | `rechazar si no es verificable` | rechazar si la clave no se puede verificar; refresco acotado, sin bucles (el acotamiento del refresco es criterio del patrón; RFC 8725 3.10) | Refrescar sin límite o confiar en claves de origen arbitrario permite DoS o aceptar claves hostiles. | Una rotación mal coordinada genera 401 masivos hasta que la caché se actualice. | V08 |
| Caché del JWKS | `300 s` | acotada: lo bastante corta para que una rotación o revocación de claves se propague, y con refresco limitado para no depender del JWKS en cada petición (criterio de ingeniería) | Una clave comprometida o rotada sigue aceptándose hasta que expire la caché. | Más consultas al JWKS: carga y dependencia de su disponibilidad. | V23 |
| Tolerancia de reloj | `30 s` | pocos segundos, solo lo necesario para el desfase real entre relojes (criterio de ingeniería) | Abre una ventana en la que se acepta un token ya vencido. | Desfases de reloj producen 401 intermitentes a clientes legítimos. | V12 |
| Cuota por sujeto | `60 por minuto` | definir por capacidad y costo de negocio; la existencia de cuota es el requisito (API4:2023), el valor es de cada API | Abuso, scraping y costo descontrolado. | Bloquea lotes y picos legítimos con 429. | V05 |
| Timeout de solicitud | `2000 ms` | acotado según el percentil alto de la operación legítima (criterio de ingeniería) | Conexiones lentas agotan recursos del Gateway. | Corta operaciones legítimas lentas. | V12 |
| Tamaño máximo de encabezados | `8192 bytes` | límite explícito y bajo para encabezados y cuerpo, ajustado al uso real (criterio de ingeniería) | Entradas enormes agotan memoria o CPU del Gateway. | Rechaza tokens grandes o cookies legítimas (error 431/400). | V12 |
| Orígenes CORS permitidos | `lista vacía` | sin CORS para clientes que no son navegador; si hay una aplicación web, lista explícita de orígenes, nunca `*` con credenciales | Cualquier sitio puede invocar la API desde el navegador de la víctima. | Una aplicación web legítima queda bloqueada hasta registrar su origen. | V13 |
| Autorización por objeto | `requerida por el patrón` | obligatoria en cada acceso a un objeto (API1:2023) | BOLA: un usuario lee objetos de otros. | Consultar el PDP por objeto agrega latencia y dependencia. | V03 |
| Origen del tenant | `contexto de identidad verificado` | derivado solo de la identidad verificada, nunca de un parámetro del cliente | El cliente elige su tenant y accede a datos ajenos. | Sin costo relevante. | V03 |
| Decisión por defecto | `denegar` | denegar ante ausencia de regla o falla del PDP (criterio del patrón apoyado en AC-3 y SC-24) | Un fallo del PDP concede acceso por defecto. | Si el PDP cae, el servicio queda no disponible salvo un modo de degradación autorizado. | V09 |
| Respuesta permitida | `solo id y name` | allowlist explícita de campos (API3:2023) | Se exponen atributos internos. | Todo campo nuevo requiere cambiar el contrato. | V04 |
| Acceso directo desde internet | `denegado` | denegado; el backend solo es alcanzable desde el Gateway | Se evita el Gateway y con él token, cuota y esquema. | Diagnosticar desde fuera exige un canal de operación aparte. | V10 |
| Consultas parametrizadas | `sí` | siempre; sin concatenar entrada del cliente | Inyección de consultas. | Sin costo relevante. | V21 |
| Filtro por tenant | `requerido por el patrón` | obligatorio en toda consulta, idealmente reforzado en la base | Fuga entre tenants si un desarrollador olvida el filtro. | Las consultas administrativas necesitan otro canal con control propio. | V03 |
| Rol de la base | `solo lectura del recurso` | mínimo privilegio: solo lectura del recurso (AC-6) | Si el backend se compromete, se puede escribir o borrar. | Las operaciones de escritura necesitan otro rol y otra revisión. | V14 |
| TLS preferido y verificación de pares | `1.3 con verify_peer activo` | TLS 1.3 preferido y verificación de certificado activa; SC-8 pide proteger la transmisión pero no fija la versión, y SP 800-52 Rev.2 exige soportar TLS 1.3 solo a sistemas federales de EE. UU. | Aceptar TLS antiguo o desactivar verify_peer permite interceptar o suplantar. | Clientes que no soportan TLS 1.3 quedan fuera o requieren excepción documentada. | V14 |
| Datos excluidos de la telemetría | `token, code_verifier, payload y header Authorization` | nunca registrar token, code_verifier, payload ni header Authorization | Quien lea el SIEM obtiene credenciales utilizables. | Menos contexto forense: se compensa con request_id y hashes. | V20 |
| Retención de eventos | `90 días` | definida por el requisito aplicable (AU-11 deja el período a la organización); 90 días es un valor de laboratorio, no un mínimo normativo | Retención corta: no se puede investigar un incidente tardío ni cumplir un requisito formal. | Retención larga: más costo y más datos personales conservados sin necesidad. | V15 |
| Tamaño máximo del cuerpo | `1 MiB` | límite acorde con el contenido esperado de cada operación; la existencia del límite es el requisito | Cuerpos enormes agotan memoria y ancho de banda. | Rechaza cargas legítimas grandes con 413. | V16 |
| Tamaño máximo de página | `100 elementos` | límite de elementos por respuesta y de costo por operación definido por la capacidad del backend | Una consulta pide miles de registros y degrada el servicio. | Obliga a paginar más veces a clientes legítimos. | V16 |
| Métodos HTTP permitidos | `solo GET` | solo los métodos que cada ruta necesita; el resto responde 405 | Métodos innecesarios abren superficie (por ejemplo TRACE u OPTIONS no previstos). | Una integración que use otro método falla hasta catalogarlo. | V17 |
| Cabeceras de seguridad | `HSTS, nosniff y Cache-Control` | cabeceras de seguridad definidas por la organización en toda respuesta | Respuestas sin protecciones del navegador ni control de caché de datos sensibles. | Algunas cabeceras restrictivas rompen clientes antiguos. | V17 |
| Detalle de errores | `genérico` | los errores no revelan rutas internas, trazas ni versiones; el detalle va al registro | Los mensajes de error orientan a un atacante sobre la implementación. | Menos información al cliente para depurar: se compensa con el request_id. | V17 |
| Inventario de APIs | `obligatorio y publicado` | inventario de APIs, versiones y entornos, con la especificación publicada y actualizada | APIs olvidadas o de pruebas siguen expuestas sin dueño. | Mantener el inventario exige disciplina y una fuente confiable. | V18 |
| Retiro de versiones | `410 al retirarlas` | las versiones retiradas dejan de responder (410) tras un plazo avisado; revisión periódica de las obsoletas | Versiones antiguas con vulnerabilidades conocidas siguen operativas. | Un retiro apresurado rompe a los clientes que no migraron. | V18 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Authorization Server | [Configuración del flujo OAuth](config.yaml) | [Flujo OAuth rechazado](Validacion.md#v11)<br>[Vigencia del access token](Validacion.md#v22)<br>[PKCE y redirect URI](Validacion.md#v24) |
| Gateway | [Configuración del gateway](config.yaml)<br>[Contrato OpenAPI](openapi.yaml) | [Token inválido o algoritmo no permitido](Validacion.md#v02)<br>[Cuota excedida](Validacion.md#v05)<br>[kid desconocido](Validacion.md#v08)<br>[Caché del JWKS](Validacion.md#v23) |
| Backend | [Configuración del backend](config.yaml)<br>[Contrato OpenAPI](openapi.yaml) | [Objeto de otro tenant](Validacion.md#v03)<br>[Servicio de políticas no disponible](Validacion.md#v09)<br>[Acceso directo desde internet](Validacion.md#v10)<br>[Scope insuficiente](Validacion.md#v19) |
| Base de datos | [Configuración de la base](config.yaml) | [Rol de solo lectura y TLS interno](Validacion.md#v14)<br>[Consultas parametrizadas](Validacion.md#v21) |
| Telemetría y SIEM | [Campos y exclusiones de eventos](config.yaml) | [Pérdida de telemetría](Validacion.md#v07)<br>[Exclusiones de telemetría](Validacion.md#v20)<br>[Retención de eventos](Validacion.md#v15) |
<!-- /atlas:ingenieria -->

## Amenazas y validación

### Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica_config.py`](pruebas/test_politica_config.py) | Política como código: `config.yaml` cumple la regla de cada parámetro, cada fila STRIDE cita un caso que cubre sus parámetros, y el OpenAPI declara los estados afirmados sin darle cuerpo al GET. No necesita infraestructura. | Se ejecuta con `pytest` en el repositorio, sin laboratorio. |
| [`pruebas/lab/test_casos.py`](pruebas/lab/test_casos.py) | Partes automatizables de V01–V06, V08, V12, V13, V17, V18, V19 y V24 contra un endpoint y un Authorization Server de laboratorio autorizados. Lo que el caso no puede ver por HTTP queda en el paso manual. | Escrito, **no ejecutado** contra ningún entorno. |

| [`pruebas/postman/`](pruebas/postman/coleccion.postman_collection.json) | Colección generada desde [`casos.json`](casos.json) para las peticiones HTTP de los casos, incluidos V08 (kid desconocido), V18 (`/v0` → 410) y V19 (scope insuficiente). V24 no está en la colección: usa el token endpoint del Authorization Server. El entorno de ejemplo trae las variables **vacías**. | Generada con el patrón. **No ejecutada contra ningún entorno real.** La corrida del 2026-12-21 con `newman` fue contra un servidor simulado no versionado y no cubre las peticiones agregadas después. |

Postman: importar la colección y el entorno, completar las variables solo en una copia local (`*.local.postman_environment.json` está excluido de Git) y no guardar tokens reales en el repositorio. Para V05, ejecutar con el Runner con iteraciones = cuota + 10. Desde la línea de comandos: `newman run coleccion.postman_collection.json -e <entorno local>`.

```bash
python3 -m pytest pruebas/test_politica_config.py -v   # offline
LAB_BASE_URL=... python3 -m pytest pruebas/lab -v       # solo laboratorio autorizado
```


| Amenaza | Mitigación | Prueba |
|---|---|---|
| BOLA (API1:2023) | Backend verifica objeto y tenant; consulta acotada | V03 |
| Broken authentication (API2:2023) | Validación JWT y flujo OAuth | V02 |
| Broken object property authorization (API3:2023) | Allowlist de respuesta | V04 |
| Unrestricted resource consumption (API4:2023) | Cuota por sujeto y timeout de solicitud | V05 y V12 |
| API inventory management (API9:2023) | Inventario publicado y versión retirada en 410 | V18 |
| Ruta no publicada | El gateway no entrega una ruta fuera del catálogo | V06 |
| Pérdida de telemetría | Alerta cuando la fuente deja de emitir | V07 |

[Casos detallados](Validacion.md). No probado.

## Operación y escenarios de fallo

```mermaid
flowchart LR
 E["Evento de Gateway / Backend"] --> S["Correlación SIEM"]
 S --> R{"Rechazos o anomalía de cobertura"}
 R -->|Normal| M["Métricas y tendencia"]
 R -->|Anomalía| T["Triage SOC"]
 T --> A["Acción autorizada y retest"]
 A --> M
```

- JWKS: usar solo claves previamente confiables dentro de política de cache; kid desconocido sin actualización verificable no autoriza acceso. Evitar refresh ilimitado.
- PDP no disponible: denegar operación protegida salvo modo de degradación específicamente autorizado y evaluado.
- BD indisponible: respuesta 503 sin detalles internos. No reintentar operaciones no idempotentes sin protección.
- Cuota: 429, Retry-After cuando proceda; dimensionar por capacidad y costo de negocio.

## Riesgo residual y límites

- **Token al portador:** RFC 9700 §2.2.1 recomienda (SHOULD) restringir el access token a su emisor de la solicitud, por ejemplo con mTLS (RFC 8705). El patrón lo deja como opción, de modo que un token robado sirve hasta que vence.
- **Autenticación en el Authorization Server (T-API-001 de OSA):** la fuerza bruta, el relleno de credenciales y el bloqueo de cuentas (AC-07) pertenecen al Authorization Server y quedan fuera de este patrón.
- **Escritura (T-API-006) y terceros (T-API-008, T-API-013 de OSA):** el patrón es de solo lectura (`allowed_methods: [GET]`), así que no trata mass assignment. Tampoco trata la cadena de suministro de terceros ni las vulnerabilidades de plataforma.
- **`typ` explícito:** RFC 8725 §3.11 recomienda tipar los JWT; el patrón no exige `typ`, y se deja como decisión abierta.
- **Revocación:** la validación local de un JWT autocontenido por sí sola no detecta la revocación anticipada. Cuando el riesgo lo requiera, evaluar introspección, registro de revocación o invalidación centralizada. Revisar disponibilidad, latencia y vigencia del token.
- **Cobertura de OWASP API Security 2023:** este patrón cubre API1, API2, API3, API4 y API9, más la pérdida de telemetría (OWASP 2023 ya no la lista; era API10:2019) y parte de API8 (CORS, métodos, cabeceras y errores; falta endurecimiento de plataforma). **No cubre** API5 (autorización a nivel de función), API6 (flujos de negocio sensibles), API7 (SSRF) ni API10 (consumo inseguro de APIs); son patrones hermanos de la capacidad.
- **Dependencias:** si el PDP o el JWKS fallan, el patrón deniega o rechaza; la disponibilidad del servicio depende de ellos.
- **Supuestos:** el Authorization Server es confiable, la red del backend está cerrada y los relojes están sincronizados.
- **404 uniforme:** evita revelar la existencia de objetos, pero dificulta el diagnóstico de soporte.
- **Valores:** los números son hipótesis de laboratorio; las cláusulas citadas se contrastaron con su fuente (ver «Parametría fundamentada»); ninguna prueba se ejecutó contra un entorno real.

## Adopción

1. Inventariar la API, sus datos y sus consumidores; asignar dueño.
2. Elegir el Authorization Server y registrar los clientes (redirect URI exacta, PKCE S256).
3. Convertir la parametría del laboratorio en política propia: cada valor lo aprueba un responsable competente, con su fundamento contrastado.
4. Implementar Gateway, backend, base y telemetría según las vistas de arquitectura.
5. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia (versión, fecha, ejecutor, artefactos sin secretos).
6. Revisar con seguridad de la información y promover por el control de cambios de ATLAS.

## Estándares y fundamentos técnicos

- [Basado en especificación IETF RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html), secciones 2.1, 2.2.1, 2.3, 2.4, 4.1.3, 4.5.3.1 y 4.8.2.
- [Basado en especificación IETF RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.html), secciones 2.1, 3.1, 3.2, 3.3, 3.8, 3.9, 3.10 y 3.12 (la 3.11 no se aplica, ver «Riesgo residual y límites»).
- [Basado en especificación IETF RFC 8705](https://www.rfc-editor.org/rfc/rfc8705.html), secciones 3 y 3.1, token ligado a certificado como opción.
- [Basado en OWASP API Security 2023](https://api-security.owasp.org/editions/2023/en/0x11-t10/).
- [OSA API Security SP-030](../../../../osa/patterns/sp-030.md), controles críticos AC-03, AC-06, SC-07, SC-08 y SI-10 y amenazas T-API-001 a T-API-013. Correspondencia: T-API-002 (V03), 003 (V03 y V21), 004 (V04), 005 y 012 (V05 y V16), 009 (V02 y V14), 010 (V18), 011 (V02) y 001 (V02, V08, V11 y V24). Fuera de alcance: T-API-006, 007, 008 y 013 (ver «Riesgo residual y límites»).
- [Basado en catálogo NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final).

Mapeos orientativos; no equivalencia normativa. Current/Target/GAP corporativos no establecidos.
