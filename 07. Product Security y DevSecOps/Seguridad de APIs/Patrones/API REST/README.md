# API REST protegida con OAuth 2.0 y JWT

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Contrato OpenAPI](openapi.yaml) · [Configuración](config.yaml) · [Pruebas](Validacion.md)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. API de lectura de recursos por tenant; no prescribe proveedor ni exige WAF para toda API.

## El recorrido de una petición

<!-- atlas:diagrama -->
**El problema.** Un cliente pide `GET /v1/resources/r-123`. Para responder sin riesgo hay que resolver, en orden, cuatro preguntas: quién es, si su credencial vale, si puede ver *ese* objeto de *ese* tenant y si queda rastro de lo que pasó. Cuando una falla aparecen las amenazas de OWASP API Security 2023 que cubre este patrón: acceso a objetos ajenos, autenticación rota, exceso de datos, consumo sin límite, rutas olvidadas y pérdida de telemetría.

**La idea.** Ninguna capa decide sola. El WAF filtra tráfico pero no conoce permisos; el Gateway valida el token pero no sabe de quién es cada objeto; solo el backend puede decidirlo. Por eso el recorrido tiene cinco etapas y cada una responde una pregunta distinta.

```mermaid
%%{init: {"flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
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
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#003459
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#003459
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#003459
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#003459
 style S5 fill:#e0f2fe,stroke:#007EA7,color:#003459
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/config.yaml" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/config.yaml" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/README.md#detalle-de-interfaces-y-datos" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/config.yaml" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/config.yaml" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/config.yaml" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Amenazas cubiertas (OWASP API Security 2023)"]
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
 click g1_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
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
| 3 · Gateway valida el token | Firma, emisor, audiencia y algoritmo | [Validacion.md](Validacion.md) |
|  | JWKS preconfigurado | [config.yaml](config.yaml) |
|  | Cuota por sujeto | [Validacion.md](Validacion.md) |
| 4 · Backend autoriza el objeto | Autorización por objeto y tenant | [Validacion.md](Validacion.md) |
|  | Denegar por defecto | [config.yaml](config.yaml) |
|  | Backend no alcanzable desde internet | [Validacion.md](Validacion.md) |
| 5 · Datos y evidencia | Consulta parametrizada por tenant | [config.yaml](config.yaml) |
|  | Respuesta limitada a id y name | [Validacion.md](Validacion.md) |
|  | Evento sin token ni payload | [Validacion.md](Validacion.md) |

**Amenazas cubiertas (OWASP API Security 2023):** [Acceso a objetos ajenos (BOLA)](Validacion.md) · [Autenticación rota](Validacion.md) · [Propiedades de objeto no autorizadas](Validacion.md) · [Consumo de recursos sin límite](Validacion.md) · [Inventario de APIs](Validacion.md) · [Pérdida de telemetría](Validacion.md)

**Fundamentos:** [RFC 9700 · OAuth](README.md#estándares-y-fundamentos-técnicos) · [RFC 8725 · JWT](README.md#estándares-y-fundamentos-técnicos) · [RFC 8705 · token ligado a certificado](README.md#estándares-y-fundamentos-técnicos) · [OWASP API Security 2023](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Arquitectura

El mismo recorrido, visto por zonas de confianza. Los códigos F01–F10 son los flujos que detalla la sección «Detalle de interfaces y datos».

```mermaid
flowchart LR
 subgraph EXT["Zona no confiable"]
 C["Cliente"]
 end
 subgraph IAM["Identidad"]
 AS["Authorization Server"]
 J["JWKS"]
 end
 subgraph EDGE["Borde"]
 W["WAF / protección volumétrica"]
 G["Gateway: token, cuota y esquema"]
 end
 subgraph APP["Zona de aplicación"]
 B["Backend: autorización de objeto"]
 P["Política de acceso"]
 DB[("Datos por tenant")]
 end
 subgraph OPS["Observabilidad segregada"]
 L["Colector y SIEM"]
 end
 C -->|"F01 OAuth PKCE"| AS
 AS -->|"F02 access token"| C
 C -->|"F03 HTTPS GET + Bearer"| W
 W -->|"F04 TLS"| G
 G -->|"F05 HTTPS JWKS"| J
 G -->|"F06 TLS autenticado"| B
 B -->|"F07 sujeto, acción, objeto"| P
 B -->|"F08 consulta parametrizada"| DB
 G -->|"F10 evento sin token"| L
 B -->|"F10 decisión sin payload"| L
```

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

## Detalle de interfaces y datos

| Flujo | Interfaz | Campos y clasificación | Validación |
|---|---|---|---|
| F01 | HTTPS OAuth 2.0 authorization code + PKCE S256 para cliente interactivo | client_id, redirect_uri, code_challenge, state; code_verifier en token endpoint, confidencial temporal | AS: redirect URI exacta, código y verifier, cliente según tipo; cliente valida state |
| F02 | HTTPS JSON | access_token, token_type, expires_in; token confidencial | AS emite; cliente protege token y verifica respuesta |
| F03/F04 | HTTPS GET | Authorization: Bearer, resource_id, X-Request-ID si permitido; token confidencial | Borde valida protocolo; gateway valida token, ruta, cuota y límites; genera identificador confiable |
| F05 | HTTPS GET JWKS | kid, kty, alg, claves públicas; integridad crítica | URL de JWKS preconfigurada; no aceptar jku arbitrario; verificar tipo y algoritmo |
| F06 | HTTPS autenticado entre servicios | token o contexto de identidad íntegro y verificable, request_id, resource_id | Backend verifica identidad del intermediario y autenticidad del contexto; no confiar en headers del cliente |
| F07 | Evaluación local o PDP autenticado | subject, tenant, action, resource_id, atributos de recurso | Backend/PDP decide; deny por defecto; nunca tomar tenant del cliente sin comprobar |
| F08/F09 | Driver de BD por canal cifrado | tenant_id y resource_id parametrizados; devuelve id y name sintéticos | BD limita rol; filtro por tenant y objeto; backend aplica allowlist de respuesta |
| F10 | Canal de telemetría autenticado | timestamp UTC, request_id, route, result, reason_code, policy_version; sujeto pseudonimizado si necesario | No token, code_verifier, datos de negocio ni headers crudos; verificar cobertura e integridad |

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

Cada parámetro indica su fundamento. *Carácter*: sugerido, descriptivo u obligatorio por instrumento formal citado. *Revisión*: "identificada" significa que la fuente está citada pero no se contrastó con la cláusula. Un mapeo entre marcos no implica equivalencia. Los valores sin fundamento son hipótesis de laboratorio o criterios a resolver.

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Flujo OAuth | `authorization_code` | Authorization Server | [IETF RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html) · secciones 2 y 4 (citadas en este README) | sugerido | identificada, sin contrastar con la cláusula | — |
| Método PKCE | `S256` | Authorization Server | [IETF RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html) · secciones 2 y 4 (citadas en este README) | sugerido | identificada, sin contrastar con la cláusula | — |
| Redirect URI | `coincidencia exacta` | Authorization Server | [IETF RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html) · secciones 2 y 4 (citadas en este README) | sugerido | identificada, sin contrastar con la cláusula | — |
| Vigencia del access token | `300 s` | Authorization Server | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V02 |
| Algoritmos permitidos | `RS256` | Gateway | [IETF RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.html) · secciones 3.1, 3.8, 3.9, 3.11 y 3.12 (citadas en este README; correspondencia por parámetro pendiente) | sugerido | identificada, sin contrastar con la cláusula | V02 |
| Emisor y audiencia | `iss y aud verificados` | Gateway | [IETF RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.html) · secciones 3.1, 3.8, 3.9, 3.11 y 3.12 (citadas en este README; correspondencia por parámetro pendiente) | sugerido | identificada, sin contrastar con la cláusula | V02 |
| Clave JWKS desconocida | `rechazar si no es verificable` | Gateway | [IETF RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.html) · secciones 3.1, 3.8, 3.9, 3.11 y 3.12 (citadas en este README; correspondencia por parámetro pendiente) | sugerido | identificada, sin contrastar con la cláusula | V08 |
| Tolerancia de reloj | `30 s` | Gateway | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | — |
| Cuota por sujeto | `60 por minuto` | Gateway | [OWASP API Security 2023](https://api-security.owasp.org/editions/2023/en/0x11-t10/) · API4:2023 (la existencia de cuota; el valor es hipótesis) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Timeout de solicitud | `2000 ms` | Gateway | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | — |
| Autorización por objeto | `obligatoria` | Backend | [OWASP API Security 2023](https://api-security.owasp.org/editions/2023/en/0x11-t10/) · API1:2023; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3, AC-6 (citado en este README) | sugerido | identificada, sin contrastar con la cláusula | V03 |
| Origen del tenant | `contexto de identidad verificado` | Backend | [OWASP API Security 2023](https://api-security.owasp.org/editions/2023/en/0x11-t10/) · API1:2023 | sugerido | identificada, sin contrastar con la cláusula | V03 |
| Decisión por defecto | `denegar` | Backend | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3 (citado en este README) | sugerido | identificada, sin contrastar con la cláusula | V09 |
| Respuesta permitida | `solo id y name` | Backend | [OWASP API Security 2023](https://api-security.owasp.org/editions/2023/en/0x11-t10/) · API3:2023 | sugerido | identificada, sin contrastar con la cláusula | V04 |
| Acceso directo desde internet | `denegado` | Backend | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Consultas parametrizadas | `sí` | Base de datos | [OWASP API Security 2023](https://api-security.owasp.org/editions/2023/en/0x11-t10/) · API1:2023 | sugerido | identificada, sin contrastar con la cláusula | V03 |
| Filtro por tenant | `obligatorio` | Base de datos | [OWASP API Security 2023](https://api-security.owasp.org/editions/2023/en/0x11-t10/) · API1:2023 | sugerido | identificada, sin contrastar con la cláusula | V03 |
| Rol de la base | `solo lectura del recurso` | Base de datos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6 (citado en este README) | sugerido | identificada, sin contrastar con la cláusula | — |
| TLS preferido y verificación de pares | `1.3 con verify_peer activo` | Transporte | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-8 (citado en este README) | sugerido | identificada, sin contrastar con la cláusula | — |
| Datos excluidos de la telemetría | `token, code_verifier, payload y header Authorization` | Telemetría y SIEM | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
<!-- /atlas:parametros -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Authorization Server | [Configuración del flujo OAuth](config.yaml) | — |
| Gateway | [Configuración del gateway](config.yaml)<br>[Contrato OpenAPI](openapi.yaml) | [Token inválido o algoritmo no permitido](Validacion.md)<br>[Cuota excedida](Validacion.md)<br>[Clave desconocida con JWKS caído](Validacion.md) |
| Backend | [Configuración del backend](config.yaml)<br>[Contrato OpenAPI](openapi.yaml) | [Objeto de otro tenant](Validacion.md)<br>[Servicio de políticas no disponible](Validacion.md)<br>[Acceso directo desde internet](Validacion.md) |
| Base de datos | [Configuración de la base](config.yaml) | — |
| Telemetría y SIEM | [Campos y exclusiones de eventos](config.yaml) | [Pérdida de telemetría](Validacion.md) |
<!-- /atlas:ingenieria -->

## Amenazas y validación

| Amenaza | Mitigación | Prueba |
|---|---|---|
| BOLA (API1:2023) | Backend verifica objeto y tenant; consulta acotada | V03 |
| Broken authentication (API2:2023) | Validación JWT y flujo OAuth | V02 |
| Broken object property authorization (API3:2023) | Allowlist de respuesta | V04 |
| Unrestricted resource consumption (API4:2023) | Cuotas y límites de procesamiento | V05 |
| API inventory management (API9:2023) | Catálogo y versionado de rutas | V06 |
| Pérdida de telemetría | Correlación y detección de interrupciones | V07 |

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

## Estándares y fundamentos técnicos

- [Basado en especificación IETF RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html), secciones 2 y 4.
- [Basado en especificación IETF RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.html), secciones 3.1, 3.8, 3.9, 3.11 y 3.12.
- [Basado en especificación IETF RFC 8705](https://www.rfc-editor.org/rfc/rfc8705.html), token ligado a certificado como opción.
- [Basado en OWASP API Security 2023](https://api-security.owasp.org/editions/2023/en/0x11-t10/).
- [OSA API Security](../../../../osa/patterns/sp-030.md), control AC-03, AC-06, SI-10, SC-08 y amenazas de referencia.
- [Basado en catálogo NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final).

Mapeos orientativos; no equivalencia normativa. Current/Target/GAP corporativos no establecidos.
