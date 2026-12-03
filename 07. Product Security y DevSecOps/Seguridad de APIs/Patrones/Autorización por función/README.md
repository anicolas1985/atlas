# Autorización por función y flujos sensibles de negocio

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Decide quién puede llamar a cada ruta y método, y protege los flujos de negocio sensibles; no prescribe un motor de políticas.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Autorización por ruta y método, separación de rutas administrativas, reautenticación para operaciones sensibles y límites a flujos de negocio |
| Fuera de alcance | Autorización por objeto o por propietario del dato, autenticación primaria y autorización servicio a servicio |

## Aplicabilidad

**Úsalo cuando:** la API expone operaciones con distinto nivel de privilegio (consulta, modificación, administración) o flujos de negocio que un abuso automatizado puede explotar.

**No lo uses (o adáptalo) cuando:** la API tiene una única función pública sin privilegios, o la decisión depende solo de la propiedad de cada objeto (otro patrón).

## El recorrido de una petición

<!-- atlas:diagrama -->
**El problema.** Un usuario común descubre que `DELETE /v1/admin/usuarios/42` responde 200: la ruta existe, el token es válido y nadie verificó que su rol permita administrar. En otro caso, un script llama miles de veces al flujo de canje de cupones. Autenticar no es autorizar, y una operación legítima usada sin freno también es un incidente.

**La idea.** La decisión se toma en el servidor, ruta por ruta y método por método, con denegación por defecto y roles tomados del contexto verificado, nunca del cuerpo de la petición. Las operaciones críticas exigen autenticación reciente y aprobación adicional, y los flujos sensibles tienen un límite de negocio.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Catálogo de rutas"]
  direction TB
  sp1[" "]:::sep
  c1_1["Catálogo explícito"]:::ctl
  c1_2["Método permitido"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Rutas administrativas aparte"]
  direction TB
  sp2[" "]:::sep
  c2_1["Prefijo o gateway propio"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Decisión de autorización"]
  direction TB
  sp3[" "]:::sep
  c3_1["Denegación por defecto"]:::ctl
  c3_2["Roles del contexto verificado"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Operación sensible"]
  direction TB
  sp4[" "]:::sep
  c4_1["Autenticación reciente"]:::ctl
  c4_2["Aprobación dual"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 subgraph S5["5 · Flujo de negocio y registro"]
  direction TB
  sp5[" "]:::sep
  c5_1["Límite del flujo sensible"]:::ctl
  c5_2["Evento sin secretos"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/Validacion.md#v09" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Amenazas cubiertas (OWASP API Security 2023)"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Autorización por función rota (API5)"]:::amen
  g1_2["Flujos de negocio sensibles (API6)"]:::amen
  g1_3["Pérdida de trazabilidad"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3
 end
 subgraph G2["Fundamentos"]
  direction TB
  gsp2[" "]:::sep
  g2_1["OWASP API Security 2023"]:::fund
  g2_2["RFC 9470 · step-up"]:::fund
  g2_3["NIST SP 800-53 · AC-3, AC-5, AC-6"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Catálogo de rutas** — _¿Esta ruta y este método existen y están permitidos en el catálogo?_<br>Si falla: responde 404 o 405 y no llega a la aplicación.
- **2 · Rutas administrativas aparte** — _¿Las rutas de administración están separadas de las públicas?_<br>Si falla: una ruta administrativa expuesta es un acceso de máximo privilegio.
- **3 · Decisión de autorización** — _¿El rol verificado puede hacer esta operación?_<br>Si falla: responde 403 y registra la decisión.
- **4 · Operación sensible** — _¿La operación es crítica y exige algo más?_<br>Si falla: responde 401 para reautenticar o queda pendiente de aprobación.
- **5 · Flujo de negocio y registro** — _¿El uso es el esperable y queda registrado?_<br>Si falla: responde 429 y registra el motivo.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Catálogo de rutas | Catálogo explícito | [Validacion.md#v03](Validacion.md#v03) |
|  | Método permitido | [Validacion.md#v04](Validacion.md#v04) |
| 2 · Rutas administrativas aparte | Prefijo o gateway propio | [Validacion.md#v03](Validacion.md#v03) |
| 3 · Decisión de autorización | Denegación por defecto | [Validacion.md#v01](Validacion.md#v01) |
|  | Roles del contexto verificado | [Validacion.md#v02](Validacion.md#v02) |
| 4 · Operación sensible | Autenticación reciente | [Validacion.md#v05](Validacion.md#v05) |
|  | Aprobación dual | [Validacion.md#v06](Validacion.md#v06) |
| 5 · Flujo de negocio y registro | Límite del flujo sensible | [Validacion.md#v07](Validacion.md#v07) |
|  | Evento sin secretos | [Validacion.md#v09](Validacion.md#v09) |

**Amenazas cubiertas (OWASP API Security 2023):** [Autorización por función rota (API5)](Validacion.md#v01) · [Flujos de negocio sensibles (API6)](Validacion.md#v07) · [Pérdida de trazabilidad](Validacion.md#v09)

**Fundamentos:** [OWASP API Security 2023](README.md#estándares-y-fundamentos-técnicos) · [RFC 9470 · step-up](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 · AC-3, AC-5, AC-6](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Arquitectura

El mismo recorrido, por zonas de confianza. El catálogo de rutas y la decisión de autorización viven en el servidor, no en el cliente.

<!-- atlas:arquitectura -->
**1. Una petición y su decisión**

El Gateway comprueba que la ruta y el método están en el catálogo (F01) y consulta la decisión (F02). Solo si se permite llega al servicio con contexto verificado (F03).

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph USR["Usuarios<br/>&nbsp;"]
  U(["👤 Usuario o cliente"])
 end
 subgraph EDGE["Borde<br/>&nbsp;"]
  G["🚪 Gateway<br/>catálogo de rutas y límites"]
 end
 subgraph IAM["Autorización<br/>&nbsp;"]
  P["⚖️ Servicio de autorización<br/>roles y permisos"]
 end
 subgraph APP["Zona de aplicación<br/>&nbsp;"]
  A["⚙️ Servicio de aplicación"]
 end
 U -->|"F01 · petición con token 🔒"| G
 G -->|"F02 · consulta de decisión 🔒"| P
 G -->|"F03 · petición con contexto verificado 🔒"| A
 G -->|"F06 · límite de negocio"| G
 style USR fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style EDGE fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style IAM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style APP fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Usuario o cliente → Gateway | HTTPS · REST | método, ruta, token, cuerpo | 🔒 token confidencial | El Gateway verifica la ruta en el catálogo y rechaza métodos no catalogados. |
| F02 | Gateway → Servicio de autorización | Llamada autenticada interna | sujeto, roles verificados, ruta, método, contexto | 🔒 identidad | Los roles salen del token verificado; si no hay decisión, se deniega. |
| F03 | Gateway → Servicio de aplicación | HTTPS autenticado interno | sujeto, rol, request_id y cuerpo validado | 🔒 identidad | El servicio no confía en cabeceras de identidad enviadas por el cliente. |
| F06 | Gateway → Gateway | Contador interno por usuario | contador diario por flujo sensible | ✅ integridad | Contar por usuario y flujo y bloquear al superar el límite. |

**2. Operaciones sensibles**

Las operaciones críticas exigen autenticación reciente y una segunda aprobación antes de ejecutarse (F05).

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph IAM["Autorización<br/>&nbsp;"]
  P["⚖️ Servicio de autorización<br/>roles y permisos"]
  AP{{"✅ Aprobación dual"}}
 end
 P -->|"F05 · operación sensible 🔒"| AP
 style IAM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Servicio de autorización → Aprobación dual | Flujo de aprobación interno | operación, solicitante, antigüedad de la autenticación, aprobador | 🔒 identidad | Autenticación reciente y aprobación de otra persona antes de ejecutar. |

**3. Qué queda registrado**

Cada decisión, permitida o denegada, deja un evento con sujeto y motivo, sin token ni cuerpo (F04).

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph EDGE["Borde<br/>&nbsp;"]
  G["🚪 Gateway<br/>catálogo de rutas y límites"]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("📈 Colector y SIEM")]
 end
 G -.->|"F04 · evento sin payload"| L
 style EDGE fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F04 | Gateway → Colector y SIEM | Canal de telemetría autenticado | timestamp (UTC), request_id, sujeto, ruta, método, estado, decisión, reason_code, policy_version | evento sin secretos | Nunca token ni cuerpo; verificar cobertura e integridad. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

```mermaid
sequenceDiagram
 participant U as Usuario
 participant G as Gateway
 participant P as Servicio de autorización
 participant A as Servicio de aplicación
 participant L as SIEM
 U->>G: F01 petición con token
 G->>G: Validar token y catálogo de rutas
 alt Ruta o método no catalogado
 G-->>U: 404 o 405
 else Catalogado
 G->>P: F02 consulta de decisión
 alt Rol insuficiente
 P-->>G: deny
 G-->>U: 403
 else Operación sensible
 P-->>G: requiere autenticación reciente
 G-->>U: 401 step-up
 else Permitido
 P-->>G: allow
 G->>A: F03 petición con contexto verificado
 A-->>U: 200
 end
 end
 G->>L: F04 request_id, sujeto, decisión
```

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Acceso a rutas administrativas olvidadas o no documentadas | Catálogo explícito de rutas y métodos y separación del prefijo administrativo | Catálogo de rutas; Rutas administrativas separadas | [V03](Validacion.md#v03) | escrito, no ejecutado |
| F01 | T · Manipulación | Uso de un método no previsto (DELETE en una ruta de lectura) | Rechazar métodos no catalogados con 405 | Catálogo de rutas | [V04](Validacion.md#v04) | escrito, no ejecutado |
| F02 | E · Elevación de privilegios | El usuario se asigna un rol en el cuerpo de la petición | Roles solo del contexto verificado, nunca del cuerpo | Origen de los roles | [V02](Validacion.md#v02) | escrito, no ejecutado |
| F02 | E · Elevación de privilegios | Sin regla definida, la ruta queda abierta | Denegación por defecto | Decisión por defecto | [V01](Validacion.md#v01) | escrito, no ejecutado |
| F03 | S · Suplantación | Cabecera de identidad inyectada por el cliente | Identidad solo desde el Gateway, cabeceras externas descartadas | Origen de los roles | [V02](Validacion.md#v02) | escrito, no ejecutado |
| F04 | R · Repudio | Decisiones sin atribución | Evento con sujeto y motivo en cada decisión | Datos excluidos de la telemetría | [V09](Validacion.md#v09) | guía manual, no ejecutado |
| F05 | E · Elevación de privilegios | Sesión robada ejecuta una operación crítica | Autenticación reciente (step-up) y aprobación dual | Antigüedad de la autenticación; Aprobación dual | [V05](Validacion.md#v05) | escrito, no ejecutado |
| F05 | R · Repudio | Un solo actor aprueba y ejecuta | Separación de funciones: quien solicita no aprueba | Aprobación dual | [V06](Validacion.md#v06) | guía manual, no ejecutado |
| F06 | D · Denegación de servicio | Abuso automatizado de un flujo de negocio legítimo | Límite diario por usuario y flujo sensible | Límite del flujo sensible | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Usuario o cliente → Gateway | HTTPS · REST | método, ruta, token, cuerpo | 🔒 token confidencial | El Gateway verifica la ruta en el catálogo y rechaza métodos no catalogados. |
| F02 | Gateway → Servicio de autorización | Llamada autenticada interna | sujeto, roles verificados, ruta, método, contexto | 🔒 identidad | Los roles salen del token verificado; si no hay decisión, se deniega. |
| F03 | Gateway → Servicio de aplicación | HTTPS autenticado interno | sujeto, rol, request_id y cuerpo validado | 🔒 identidad | El servicio no confía en cabeceras de identidad enviadas por el cliente. |
| F04 | Gateway → Colector y SIEM | Canal de telemetría autenticado | timestamp (UTC), request_id, sujeto, ruta, método, estado, decisión, reason_code, policy_version | evento sin secretos | Nunca token ni cuerpo; verificar cobertura e integridad. |
| F05 | Servicio de autorización → Aprobación dual | Flujo de aprobación interno | operación, solicitante, antigüedad de la autenticación, aprobador | 🔒 identidad | Autenticación reciente y aprobación de otra persona antes de ejecutar. |
| F06 | Gateway → Gateway | Contador interno por usuario | contador diario por flujo sensible | ✅ integridad | Contar por usuario y flujo y bloquear al superar el límite. |
<!-- /atlas:interfaces -->

Ejemplo sintético de operación administrativa (los valores son ficticios):

```http
DELETE /v1/admin/usuarios/42 HTTP/1.1
Host: api.example.invalid
Authorization: Bearer <token-redacted>
X-Request-Id: 7f3c2a10
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Catálogo de rutas | `lista explícita` | Gateway | [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa5-broken-function-level-authorization/) · API5:2023 Broken Function Level Authorization; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Rutas administrativas separadas | `prefijo /v1/admin en gateway propio` | Gateway | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5 Separation of Duties; AC-6 Least Privilege (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Decisión por defecto | `deny` | Servicio de autorización | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3 Access Enforcement (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Origen de los roles | `claims verificados del token` | Servicio de autorización | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V02 |
| Caché de decisiones | `60 s` | Servicio de autorización | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Antigüedad de la autenticación | `300 s` | Servicio de autorización | [IETF RFC 9470](https://www.rfc-editor.org/rfc/rfc9470.html) · step-up, claims acr y max_age (sin contrastar) | sugerido | identificada, sin contrastar con la cláusula | V05 |
| Aprobación dual | `activa` | Aprobación dual | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5 Separation of Duties (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Límite del flujo sensible | `5 por usuario y día` | Gateway | [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa6-unrestricted-access-to-sensitive-business-flows/) · API6:2023 Unrestricted Access to Sensitive Business Flows; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Datos excluidos de la telemetría | `token, cuerpo y cabecera de autorización` | Telemetría y SIEM | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Catálogo de rutas | `lista explícita` | solo las rutas y métodos catalogados; lo no catalogado se rechaza (404 o 405) | Rutas olvidadas o de depuración quedan expuestas. | Una ruta nueva sin catalogar falla hasta registrarse. | V03 |
| Rutas administrativas separadas | `prefijo /v1/admin en gateway propio` | las funciones administrativas no comparten superficie con las públicas | Una regla mal escrita expone administración a todos. | Más infraestructura y despliegues que mantener. | V03 |
| Decisión por defecto | `deny` | denegar cuando no hay regla explícita | Una ruta sin regla queda abierta. | Funcionalidad nueva falla hasta definirla. | V01 |
| Origen de los roles | `claims verificados del token` | los roles salen del contexto verificado; nunca del cuerpo ni de cabeceras del cliente | El usuario se asigna el rol que quiera. | Los cambios de rol llegan al renovar el token. | V02 |
| Caché de decisiones | `60 s` | corta; el valor equilibra latencia y rapidez de revocación (criterio de ingeniería) | Un permiso retirado sigue vigente durante la caché. | Más consultas al servicio de autorización. | V10 |
| Antigüedad de la autenticación | `300 s` | para operaciones críticas, autenticación reciente; el valor lo fija el riesgo (criterio de ingeniería) | Una sesión robada ejecuta operaciones críticas. | Pide autenticarse con más frecuencia y molesta al usuario. | V05 |
| Aprobación dual | `activa` | las operaciones críticas requieren que otra persona apruebe; quien solicita no aprueba | Un solo actor comprometido ejecuta una operación crítica. | Demora operativa si no hay aprobadores disponibles. | V06 |
| Límite del flujo sensible | `5 por usuario y día` | límite por flujo según el negocio; la existencia del límite es el requisito (API6:2023), el valor es de cada flujo | Abuso automatizado de canjes, compras o registros. | Bloquea a usuarios legítimos intensivos. | V07 |
| Datos excluidos de la telemetría | `token, cuerpo y cabecera de autorización` | nunca registrar token ni cuerpo de la petición | El SIEM guarda datos personales y credenciales. | Menos contexto forense: se compensa con request_id y decisión. | V09 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Gateway | [Catálogo de rutas y límites](config.yaml) | [Ruta no catalogada](Validacion.md#v03)<br>[Método no permitido](Validacion.md#v04)<br>[Límite del flujo sensible](Validacion.md#v07) |
| Servicio de autorización | [Política de roles y permisos](config.yaml) | [Denegación por defecto](Validacion.md#v01)<br>[Rol tomado del cuerpo](Validacion.md#v02)<br>[Autenticación reciente](Validacion.md#v05) |
| Aprobación dual | [Parámetros de aprobación](config.yaml) | [Solicitante no aprueba](Validacion.md#v06) |
| Servicio de aplicación | [Identidad solo desde el Gateway](config.yaml) | [Operación permitida](Validacion.md#v08) |
| Telemetría y SIEM | [Campos y exclusiones](config.yaml) | [Telemetría sin secretos](Validacion.md#v09) |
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

- Servicio de autorización no disponible: el Gateway deniega (falla cerrado); las rutas públicas catalogadas siguen respondiendo.
- Cambio de roles: el efecto llega al vencer el token o la caché de decisiones; acotar ambas.
- Límites de negocio demasiado estrictos: bloquean usuarios legítimos; revisar con negocio y registrar el motivo del rechazo.
- Aprobación dual no disponible: la operación queda pendiente, nunca se omite.

## Riesgo residual y límites

- **Cobertura de OWASP API Security 2023:** cubre API5 (autorización por función) y API6 (flujos de negocio sensibles) a nivel de patrón. No cubre autorización por objeto (API1) ni SSRF (API7).
- **El catálogo debe mantenerse:** una ruta nueva sin catalogar queda denegada, lo que puede romper funcionalidad; el costo es deliberado.
- **Límites de negocio:** el valor depende de cada flujo; el ejemplo es una hipótesis.
- **Supuestos:** los roles se asignan en un sistema de identidad confiable y el token no es manipulable.
- **Valores:** hipótesis de laboratorio; cláusulas de OWASP API y NIST SP 800-53 contrastadas, las demás referencias sin contrastar; ninguna prueba se ejecutó contra un entorno real.

## Adopción

1. Inventariar todas las rutas y métodos reales (incluidas las olvidadas) y clasificarlas por privilegio.
2. Separar las rutas administrativas en un prefijo, un host o un gateway propio.
3. Definir roles y permisos por ruta y método, con denegación por defecto.
4. Marcar las operaciones críticas y exigir autenticación reciente y aprobación dual.
5. Medir los flujos de negocio sensibles y fijar límites con el responsable del proceso.
6. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [OWASP API Security 2023, API5](https://owasp.org/API-Security/editions/2023/en/0xa5-broken-function-level-authorization/) y [API6](https://owasp.org/API-Security/editions/2023/en/0xa6-unrestricted-access-to-sensitive-business-flows/).
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-3 (aplicación del acceso), AC-6 (mínimo privilegio), AC-5 (separación de funciones), IA-11 (reautenticación). Controles contrastados con el catálogo OSCAL de NIST (Rev. 5.2.0).
- [IETF RFC 9470](https://www.rfc-editor.org/rfc/rfc9470.html): step-up de autenticación en OAuth (claims acr y max_age). Cláusula identificada, sin contrastar.
- [IETF RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html): mejores prácticas de seguridad de OAuth 2.0. Sin contrastar la cláusula.

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
