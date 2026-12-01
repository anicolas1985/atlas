# API REST protegida con OAuth 2.0 y JWT

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Contrato OpenAPI](openapi.yaml) · [Configuración](config.yaml) · [Pruebas](Validacion.md)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. API de lectura de recursos por tenant; no prescribe proveedor ni exige WAF para toda API.

## Arquitectura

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

### Vista por etapas y controles

<!-- atlas:diagrama -->
```mermaid
flowchart TB
 subgraph S1["Etapa 1 · Cliente obtiene el token"]
  direction TB
  E1["1 · Cliente obtiene el token"]
  E1 --> c1_1["Authorization code con PKCE"]
  E1 --> c1_2["Redirect URI exacta"]
 end
 subgraph S2["Etapa 2 · Borde filtra el tráfico"]
  direction TB
  E2["2 · Borde filtra el tráfico"]
  E2 --> c2_1["WAF y protección volumétrica"]
 end
 subgraph S3["Etapa 3 · Gateway valida el token"]
  direction TB
  E3["3 · Gateway valida el token"]
  E3 --> c3_1["Firma, emisor, audiencia y algoritmo"]
  E3 --> c3_2["JWKS preconfigurado"]
  E3 --> c3_3["Cuota por sujeto"]
 end
 subgraph S4["Etapa 4 · Backend autoriza el objeto"]
  direction TB
  E4["4 · Backend autoriza el objeto"]
  E4 --> c4_1["Autorización por objeto y tenant"]
  E4 --> c4_2["Denegar por defecto"]
  E4 --> c4_3["Backend no alcanzable desde internet"]
 end
 subgraph S5["Etapa 5 · Datos y evidencia"]
  direction TB
  E5["5 · Datos y evidencia"]
  E5 --> c5_1["Consulta parametrizada por tenant"]
  E5 --> c5_2["Respuesta limitada a id y name"]
  E5 --> c5_3["Evento sin token ni payload"]
 end
 E1 --> E2 --> E3 --> E4 --> E5
 subgraph G1["Amenazas cubiertas (OWASP API Security 2023)"]
  direction LR
  g1_1["Acceso a objetos ajenos (BOLA)"]
  g1_2["Autenticación rota"]
  g1_3["Propiedades de objeto no autorizadas"]
  g1_4["Consumo de recursos sin límite"]
  g1_5["Inventario de APIs"]
  g1_6["Pérdida de telemetría"]
  g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6
 end
 subgraph G2["Fundamentos"]
  direction LR
  g2_1["RFC 9700 · OAuth"]
  g2_2["RFC 8725 · JWT"]
  g2_3["RFC 8705 · token ligado a certificado"]
  g2_4["OWASP API Security 2023"]
  g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4
 end
 E5 ~~~ G1 ~~~ G2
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
<!-- /atlas:diagrama -->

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
```mermaid
flowchart LR
 subgraph K1["Authorization Server"]
  direction LR
  C1["Authorization Server"]
  C1 --> a1_1["Configuración del flujo OAuth"]
 end
 subgraph K2["Gateway"]
  direction LR
  C2["Gateway"]
  C2 --> a2_1["Configuración del gateway"]
  C2 --> a2_2["Contrato OpenAPI"]
  C2 -. "se verifica con" .-> t2_1["Token inválido o algoritmo no permitido"]
  C2 -. "se verifica con" .-> t2_2["Cuota excedida"]
  C2 -. "se verifica con" .-> t2_3["Clave desconocida con JWKS caído"]
 end
 subgraph K3["Backend"]
  direction LR
  C3["Backend"]
  C3 --> a3_1["Configuración del backend"]
  C3 --> a3_2["Contrato OpenAPI"]
  C3 -. "se verifica con" .-> t3_1["Objeto de otro tenant"]
  C3 -. "se verifica con" .-> t3_2["Servicio de políticas no disponible"]
  C3 -. "se verifica con" .-> t3_3["Acceso directo desde internet"]
 end
 subgraph K4["Base de datos"]
  direction LR
  C4["Base de datos"]
  C4 --> a4_1["Configuración de la base"]
 end
 subgraph K5["Telemetría y SIEM"]
  direction LR
  C5["Telemetría y SIEM"]
  C5 --> a5_1["Campos y exclusiones de eventos"]
  C5 -. "se verifica con" .-> t5_1["Pérdida de telemetría"]
 end
 K1 ~~~ K2 ~~~ K3 ~~~ K4 ~~~ K5
 click a1_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/config.yaml" "Abrir en el repositorio" _blank
 click a2_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/config.yaml" "Abrir en el repositorio" _blank
 click a2_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/openapi.yaml" "Abrir en el repositorio" _blank
 click t2_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md" "Abrir en el repositorio" _blank
 click t2_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md" "Abrir en el repositorio" _blank
 click t2_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md" "Abrir en el repositorio" _blank
 click a3_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/config.yaml" "Abrir en el repositorio" _blank
 click a3_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/openapi.yaml" "Abrir en el repositorio" _blank
 click t3_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md" "Abrir en el repositorio" _blank
 click t3_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md" "Abrir en el repositorio" _blank
 click t3_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md" "Abrir en el repositorio" _blank
 click a4_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/config.yaml" "Abrir en el repositorio" _blank
 click a5_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/config.yaml" "Abrir en el repositorio" _blank
 click t5_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/Validacion.md" "Abrir en el repositorio" _blank
```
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
