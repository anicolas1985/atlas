# Autorización por función y flujos sensibles de negocio

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución contra entornos reales. Decide quién puede llamar a cada ruta y método, y protege los flujos de negocio sensibles; no prescribe un motor de políticas.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-31, el gateway administrativo, el catálogo y el vencimiento de la aprobación quedan en la arquitectura; sin revisión humana |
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
  c3_2["Rol del cuerpo ignorado"]:::ctl
  c3_3["Roles del contexto verificado"]:::ctl
  c3_4["Caché de decisiones"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3 ~~~ c3_4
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
  c5_3["Campos del evento"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c3_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/Validacion.md#v12" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Amenazas cubiertas (OWASP API Security 2023)"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Autorización por función rota (API5)"]:::amen
  g1_2["Función administrativa fuera del prefijo"]:::amen
  g1_3["Flujos de negocio sensibles (API6)"]:::amen
  g1_4["Fuga por la telemetría"]:::amen
  g1_5["Pérdida de trazabilidad"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5
 end
 subgraph G2["Fundamentos (OWASP, NIST y RFC 9470 contrastados con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["OWASP API Security 2023 · API3, API5, API6 y API9"]:::fund
  g2_2["RFC 9470 · autenticación reciente (max_age, auth_time)"]:::fund
  g2_3["NIST SP 800-53 · AC-3, AC-5, AC-6, IA-11, AU-3"]:::fund
  g2_4["OWASP · hoja de Logging"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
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
| 2 · Rutas administrativas aparte | Prefijo o gateway propio | [Validacion.md#v13](Validacion.md#v13) |
| 3 · Decisión de autorización | Denegación por defecto | [Validacion.md#v01](Validacion.md#v01) |
|  | Rol del cuerpo ignorado | [Validacion.md#v02](Validacion.md#v02) |
|  | Roles del contexto verificado | [Validacion.md#v11](Validacion.md#v11) |
|  | Caché de decisiones | [Validacion.md#v10](Validacion.md#v10) |
| 4 · Operación sensible | Autenticación reciente | [Validacion.md#v05](Validacion.md#v05) |
|  | Aprobación dual | [Validacion.md#v06](Validacion.md#v06) |
| 5 · Flujo de negocio y registro | Límite del flujo sensible | [Validacion.md#v07](Validacion.md#v07) |
|  | Evento sin secretos | [Validacion.md#v09](Validacion.md#v09) |
|  | Campos del evento | [Validacion.md#v12](Validacion.md#v12) |

**Amenazas cubiertas (OWASP API Security 2023):** [Autorización por función rota (API5)](Validacion.md#v01) · [Función administrativa fuera del prefijo](Validacion.md#v13) · [Flujos de negocio sensibles (API6)](Validacion.md#v07) · [Fuga por la telemetría](Validacion.md#v09) · [Pérdida de trazabilidad](Validacion.md#v12)

**Fundamentos (OWASP, NIST y RFC 9470 contrastados con su texto):** [OWASP API Security 2023 · API3, API5, API6 y API9](README.md#estándares-y-fundamentos-técnicos) · [RFC 9470 · autenticación reciente (max_age, auth_time)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 · AC-3, AC-5, AC-6, IA-11, AU-3](README.md#estándares-y-fundamentos-técnicos) · [OWASP · hoja de Logging](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Arquitectura

El mismo recorrido, por zonas de confianza. El catálogo de rutas y la decisión de autorización viven en el servidor, no en el cliente.

<!-- atlas:arquitectura -->
**1. Una petición y su decisión**

El catálogo vigente entra al gateway (F08). El gateway general solo acepta rutas y métodos de ese catálogo (F01) y consulta la decisión (F02). Lo administrativo entra por su propio gateway (F07). Solo si se permite llega al servicio con contexto verificado (F03).

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph USR["Usuarios<br/>&nbsp;"]
  U(["👤 Usuario o cliente"])
 end
 subgraph EDGE["Borde<br/>&nbsp;"]
  G["🚪 Gateway<br/>catálogo de rutas y límites"]
  AG["🚪 Gateway administrativo<br/>solo /v1/admin"]
  CAT[/"📒 Catálogo de rutas"/]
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
 U -->|"F07 · función administrativa 🔒"| AG
 CAT -->|"F08 · catálogo vigente"| G
 style USR fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style EDGE fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style IAM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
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
| F01 | Usuario o cliente → Gateway | HTTPS · REST | método, ruta, token, cuerpo | 🔒 token confidencial | El Gateway verifica la ruta en el catálogo y rechaza métodos no catalogados. |
| F02 | Gateway → Servicio de autorización | Llamada autenticada interna | sujeto, roles verificados, ruta, método, contexto | 🔒 identidad | Los roles salen del token verificado; si no hay decisión, se deniega. |
| F03 | Gateway → Servicio de aplicación | HTTPS autenticado interno | sujeto, rol, request_id y cuerpo validado | 🔒 identidad | El servicio no confía en cabeceras de identidad enviadas por el cliente. |
| F06 | Gateway → Gateway | Contador interno por usuario | contador diario por flujo sensible | ✅ integridad | Contar por usuario y flujo y bloquear al superar el límite. |
| F07 | Usuario o cliente → Gateway administrativo | HTTPS · solo el prefijo administrativo | ruta, método y token | interno | Las funciones administrativas no se publican en el gateway general. |
| F08 | Catálogo de rutas → Gateway | Publicación del catálogo hacia el gateway | rutas y métodos permitidos | interno | El gateway solo acepta lo que el catálogo lista. Una ruta retirada deja de estar. |

**2. Operaciones sensibles**

Las operaciones críticas exigen autenticación reciente y una segunda aprobación (F05). Esa aprobación vence (F09): pasada la hora, no alcanza para ejecutar.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph IAM["Autorización<br/>&nbsp;"]
  P["⚖️ Servicio de autorización<br/>roles y permisos"]
  AP{{"✅ Aprobación dual"}}
 end
 subgraph APP["Zona de aplicación<br/>&nbsp;"]
  A["⚙️ Servicio de aplicación"]
 end
 P -->|"F05 · operación sensible 🔒"| AP
 AP -->|"F09 · aprobación vigente"| A
 style IAM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style APP fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Servicio de autorización → Aprobación dual | Flujo de aprobación interno | operación, solicitante, antigüedad de la autenticación, aprobador | 🔒 identidad | Autenticación reciente y aprobación de otra persona antes de ejecutar. |
| F09 | Aprobación dual → Servicio de aplicación | Decisión de la segunda aprobación, con vencimiento | aprobador, sujeto, operación y vencimiento | interno | Una aprobación más vieja que el plazo no autoriza la operación. |

**3. Qué queda registrado**

Cada decisión, permitida o denegada, deja un evento con sujeto y motivo, sin token ni cuerpo (F04).

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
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

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F09 se detallan en «Detalle de interfaces y datos»._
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
| F01 | T · Manipulación | Uso de un método no previsto (DELETE en una ruta de lectura) | Rechazar métodos no catalogados con 405 | Catálogo de rutas | [V04](Validacion.md#v04) | escrito, no ejecutado |
| F02 | E · Elevación de privilegios | El usuario se asigna un rol en el cuerpo de la petición | Ignorar los roles del cuerpo | Rol del cuerpo ignorado | [V02](Validacion.md#v02) | escrito, no ejecutado |
| F02 | E · Elevación de privilegios | Sin regla definida, la ruta queda abierta | Denegación por defecto | Decisión por defecto | [V01](Validacion.md#v01) | escrito, no ejecutado |
| F02 | E · Elevación de privilegios | Un permiso retirado sigue vigente por la caché de la decisión | Vigencia acotada de la decisión | Caché de decisiones | [V10](Validacion.md#v10) | guía manual, no ejecutado |
| F03 | S · Suplantación | Cabecera de identidad o de rol inyectada por el cliente | Identidad solo desde el Gateway y cabeceras externas descartadas | Origen de los roles | [V11](Validacion.md#v11) | escrito, no ejecutado |
| F04 | R · Repudio | Decisiones sin atribución | Evento con sujeto y motivo en cada decisión | Campos del evento de decisión | [V12](Validacion.md#v12) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El evento guarda el token o el cuerpo de la petición | Excluir token, cabecera de autorización y cuerpo | Datos excluidos de la telemetría | [V09](Validacion.md#v09) | guía manual, no ejecutado |
| F05 | E · Elevación de privilegios | Sesión robada o abandonada ejecuta una operación crítica | Autenticación reciente (step-up) medida con auth_time | Antigüedad de la autenticación | [V05](Validacion.md#v05) | escrito, no ejecutado |
| F05 | R · Repudio | Un solo actor aprueba y ejecuta | Separación de funciones: quien solicita no aprueba | Aprobación dual | [V06](Validacion.md#v06) | guía manual, no ejecutado |
| F06 | D · Denegación de servicio | Abuso automatizado de un flujo de negocio legítimo | Límite diario por usuario y flujo sensible | Límite del flujo sensible | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | Una función administrativa fuera del prefijo queda al alcance de un usuario común | Separar la superficie administrativa y exigir el rol en cada función | Rutas administrativas separadas | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F08 | E · Elevación de privilegios | Acceso a rutas administrativas o de depuración olvidadas, o no documentadas | Catálogo explícito de rutas y métodos | Catálogo de rutas | [V03](Validacion.md#v03) | escrito, no ejecutado |
| F09 | E · Elevación de privilegios | Una aprobación vencida igual ejecuta la operación sensible | Plazo de aprobación; vencido, hay que pedirla de nuevo | Plazo de aprobación | [V14](Validacion.md#v14) | guía manual, no ejecutado |
<!-- /atlas:stride -->

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) por flujo.** F01 (usuario a gateway), F02 (gateway a servicio de autorización), F03 (gateway a aplicación) y F04 (gateway a telemetría) cruzan límites de zona. F05 (servicio de autorización a aprobación dual) tiene ambos extremos en la zona «Autorización» y se analiza por un criterio distinto del cruce: toca identidad y es administrativo (operaciones críticas y quién las aprueba). F06 (el gateway contra sí mismo, contador diario del flujo sensible) no cruza límite ni toca identidad o secretos: se mantiene como excepción declarada del patrón porque protege un flujo de negocio sensible (API6). Ningún flujo queda sin análisis STRIDE.

**Filas que comparten parámetro.** F01 tiene dos filas sobre «Catálogo de rutas» con casos distintos (V03 ruta, V04 método) porque cada entrada del catálogo es un par ruta y método; la tercera fila de F01 usa «Rutas administrativas separadas» (V13). F02 tiene tres filas con parámetros y casos distintos: rol del cuerpo (V02), denegación por defecto (V01) y caché (V10). Las dos filas de F05 usan parámetros distintos: autenticación reciente (V05, sesión robada) y aprobación dual (V06, un solo actor).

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
| F07 | Usuario o cliente → Gateway administrativo | HTTPS · solo el prefijo administrativo | ruta, método y token | interno | Las funciones administrativas no se publican en el gateway general. |
| F08 | Catálogo de rutas → Gateway | Publicación del catálogo hacia el gateway | rutas y métodos permitidos | interno | El gateway solo acepta lo que el catálogo lista. Una ruta retirada deja de estar. |
| F09 | Aprobación dual → Servicio de aplicación | Decisión de la segunda aprobación, con vencimiento | aprobador, sujeto, operación y vencimiento | interno | Una aprobación más vieja que el plazo no autoriza la operación. |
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
| Catálogo de rutas | `lista explícita de rutas y métodos` | Gateway | [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa9-improper-inventory-management/) · API9:2023 Improper Inventory Management: «Inventory all API hosts and document important aspects of each one of them»; habla de hosts, entornos y versiones, no de rutas ni métodos. El catálogo de rutas y métodos como lista de permitidos es criterio del patrón (contrastada con el texto fuente de OWASP, leído el 2026-12-22); [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa5-broken-function-level-authorization/) · API5:2023 Broken Function Level Authorization: «Is the API Vulnerable?» pregunta si un usuario puede ejecutar acciones sensibles «by simply changing the HTTP method (e.g. from GET to DELETE)» o adivinando la URL de una función; no pide un catálogo (contrastada con el texto fuente de OWASP, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Rutas administrativas separadas | `prefijo /v1/admin en gateway propio` | Gateway | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6 Least Privilege pide permitir solo los accesos autorizados necesarios para las tareas asignadas, y su guía incluye aplicar el privilegio mínimo a procesos y cuentas; no habla de rutas, prefijos ni gateways. La separación por prefijo y gateway es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa5-broken-function-level-authorization/) · API5:2023 Broken Function Level Authorization: «Don't assume that an API endpoint is regular or administrative only based on the URL path»: las funciones administrativas aparecen a menudo fuera del prefijo administrativo. El prefijo no sustituye la comprobación de rol de cada función; por eso V13 prueba una función administrativa fuera del prefijo (contrastada con el texto fuente de OWASP, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V13 |
| Decisión por defecto | `deny` | Servicio de autorización | [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa5-broken-function-level-authorization/) · API5:2023 Broken Function Level Authorization: «The enforcement mechanism(s) should deny all access by default, requiring explicit grants to specific roles for access to every function» (contrastada con el texto fuente de OWASP, leído el 2026-12-22); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3 Access Enforcement pide aplicar las autorizaciones aprobadas para el acceso lógico según las políticas de control de acceso; no dice que la decisión por defecto sea denegar (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Origen de los roles | `claims verificados del token` | Servicio de autorización | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Rol del cuerpo ignorado | `no se acepta` | Servicio de autorización | [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa3-broken-object-property-level-authorization/) · API3:2023 Broken Object Property Level Authorization: «How To Prevent»: «If possible, avoid using functions that automatically bind a client's input into code variables, internal objects, or object properties» (Mass Assignment) y «Allow changes only to the object's properties that should be updated by the client». No habla de roles en particular (contrastada con el texto fuente de OWASP, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Caché de decisiones | `60 s` | Servicio de autorización | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Antigüedad de la autenticación | `300 s` | Servicio de autorización | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-11 Re-authentication pide exigir reautenticación en las situaciones que la organización defina; la guía incluye «when the execution of privileged functions occurs» y «after a fixed time period». No da ningún valor (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [IETF RFC 9470](https://www.rfc-editor.org/rfc/rfc9470.html) · sección 3: define el error insufficient_user_authentication y el parámetro max_age del desafío WWW-Authenticate («the allowable elapsed time in seconds since the last active authentication event associated with the access token»); sus ejemplos (figuras 2 y 3) responden 401. Sección 6: el servidor de recursos evalúa los claims auth_time y acr del token, que se fijan al autenticarse y no cambian al renovar el token. El RFC no fija ningún plazo: 300 s es hipótesis de laboratorio (contrastada con el texto del RFC, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Aprobación dual | `activa` | Aprobación dual | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5 Separation of Duties pide identificar y documentar los deberes que requieren separación y definir autorizaciones de acceso que la apoyen; la guía habla de dividir funciones entre personas o roles. No menciona la aprobación de una operación por una segunda persona: esa regla es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Límite del flujo sensible | `5 por usuario y día` | Gateway | [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa6-unrestricted-access-to-sensitive-business-flows/) · API6:2023 Unrestricted Access to Sensitive Business Flows: «How To Prevent»: la planificación tiene dos capas, identificar los flujos de negocio que pueden dañar al negocio si se usan en exceso y elegir los mecanismos de protección; la lista de mecanismos incluye huella de dispositivo, detección de humanos, patrones no humanos, bloqueo de Tor y proteger las APIs de máquinas. No nombra un límite diario por usuario ni da valores: el límite y el 5 son criterio del patrón (contrastada con el texto fuente de OWASP, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Datos excluidos de la telemetría | `token, cuerpo y cabecera de autorización` | Telemetría y SIEM | [OWASP Cheat Sheet Series, Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · «Data to exclude»: «The following should usually not be recorded directly in the logs, but instead should be removed, masked, sanitized, hashed, or encrypted», con access tokens, authentication passwords y encryption keys and other primary secrets entre los datos listados. La hoja no nombra el cuerpo de la petición en general, dice «usually» y el patrón lo exige siempre (contrastada con el texto fuente de OWASP, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Campos del evento de decisión | `marca de tiempo, request_id, sujeto, ruta, método, estado, decisión, motivo y versión de política` | Telemetría y SIEM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3 Content of Audit Records: el registro debe establecer qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de sujetos u objetos asociados. Los campos del patrón cubren cuándo, quién, qué ruta y método, resultado y motivo; request_id y la versión de política son criterio del patrón y AU-3 no los nombra (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
| Plazo de aprobación | `60 min` | Aprobación dual | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V14 |
<!-- /atlas:parametros -->

### Parámetros sin fundamento normativo

| Parámetro | Valor | Qué se buscó y qué falta |
|---|---|---|
| Catálogo de rutas | `lista explícita de rutas y métodos` | API9 pide un inventario de hosts, entornos y versiones; API5 pregunta por usuarios que cambian el método o adivinan funciones. Ninguna pide un catálogo de rutas y métodos como lista de permitidos; los códigos 404 y 405 son criterio del patrón |
| Rutas administrativas separadas | `prefijo /v1/admin en gateway propio` | AC-6 pide privilegio mínimo y no habla de prefijos ni gateways. API5 advierte lo contrario de confiar en el prefijo: no se debe suponer que una función es administrativa por su ruta. El prefijo reduce superficie y no sustituye la comprobación de rol por función (V13) |
| Decisión por defecto | `deny` | API5 lo pide expresamente. AC-3 pide aplicar las autorizaciones aprobadas y no dice qué hacer sin regla |
| Origen de los roles | `claims verificados del token` | **Hipótesis.** No se encontró una cláusula en las fuentes registradas que diga de dónde deben salir los roles ni que se descarten las cabeceras de identidad del cliente. RFC 9068 (perfil de tokens JWT) no está registrada y no se agrega |
| Rol del cuerpo ignorado | `no se acepta` | API3 pide evitar la asignación automática de la entrada del cliente a objetos internos y permitir cambiar solo las propiedades que el cliente debe cambiar. No habla de roles |
| Caché de decisiones | `60 s` | **Hipótesis.** Ninguna fuente leída trata la vigencia de las decisiones de autorización; el valor equilibra latencia y revocación |
| Antigüedad de la autenticación | `300 s` | IA-11 incluye reautenticar al ejecutar funciones privilegiadas y tras un tiempo fijo, sin valor; RFC 9470 define `max_age`, `auth_time` y el desafío 401, sin valor. 300 s es hipótesis de laboratorio |
| Aprobación dual | `activa` | AC-5 respalda separar funciones entre personas o roles. No habla de aprobar una operación; `approval_timeout_minutes: 60` en `config.yaml` no tiene parámetro, caso ni cita |
| Límite del flujo sensible | `5 por usuario y día` | API6 pide identificar flujos y elegir mecanismos; ninguno de los listados es un límite diario por usuario. Un límite por usuario no frena a un atacante con varias cuentas. El 5 es hipótesis de laboratorio |
| Datos excluidos de la telemetría | `token, cuerpo y cabecera de autorización` | La hoja de Logging dice «usually», lista tokens y secretos y no nombra el cuerpo de la petición |
| Campos del evento de decisión | nueve campos | AU-3 pide tipo, cuándo, dónde, fuente, resultado e identidad; `request_id` y la versión de política no están en AU-3 |

Quedan dos hipótesis declaradas, «Origen de los roles» y «Caché de decisiones»; ambas son decisiones de laboratorio que no tienen respaldo en las fuentes registradas. Los demás parámetros tienen una cláusula leída con la cobertura parcial dicha en la cita.

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Catálogo de rutas | `lista explícita de rutas y métodos` | solo las rutas y métodos catalogados; una ruta fuera del catálogo se rechaza con 404 y un método no catalogado con 405 | Una ruta olvidada o de depuración llega a la aplicación sin regla de autorización. | Cada ruta nueva exige actualizar el catálogo antes de publicarla. | V03 |
| Rutas administrativas separadas | `prefijo /v1/admin en gateway propio` | las rutas administrativas se publican solo en el gateway propio y cada función administrativa, esté donde esté, exige su rol | La superficie administrativa queda expuesta junto a la pública. | Un gateway propio duplica la operación; se compensa con una configuración compartida. | V13 |
| Decisión por defecto | `deny` | denegar cuando no hay regla explícita para el rol | Una ruta sin regla queda abierta a cualquier usuario autenticado. | Cada función nueva queda inaccesible hasta que alguien le asigna una regla. | V01 |
| Origen de los roles | `claims verificados del token` | los roles salen del contexto verificado por el gateway; las cabeceras de identidad del cliente se descartan | El cliente se asigna roles o identidad con una cabecera propia. | Cambiar los roles exige emitir un token nuevo; se compensa con la vigencia de la decisión. | V11 |
| Rol del cuerpo ignorado | `no se acepta` | ninguna propiedad de rol o permiso del cuerpo de la petición se aplica al sujeto | El usuario se asigna el rol de administrador con un campo del cuerpo. | Ninguno relevante; solo exige que los roles tengan otra vía de cambio. | V02 |
| Caché de decisiones | `60 s` | corta; el valor equilibra latencia y rapidez de revocación (criterio de ingeniería) | Un permiso retirado sigue funcionando durante toda la vigencia de la caché. | Una vigencia demasiado corta repite la consulta de decisión en cada petición. | V10 |
| Antigüedad de la autenticación | `300 s` | para operaciones críticas, autenticación reciente medida con auth_time (no con la emisión del token); el plazo lo fija el riesgo (criterio de ingeniería) | Una sesión robada o abandonada ejecuta una operación crítica. | Un plazo muy corto obliga a reautenticar en cada operación y empuja a saltarse el control. | V05 |
| Aprobación dual | `activa` | las operaciones críticas requieren que otra persona apruebe; quien solicita no aprueba | Una sola cuenta comprometida o un solo actor ejecuta una operación crítica. | Una operación urgente espera a una segunda persona; el plazo de aprobación (60 minutos en config.yaml) es hipótesis sin fuente. | V06 |
| Límite del flujo sensible | `5 por usuario y día` | identificar los flujos sensibles y proteger cada uno con mecanismos acordes; un límite por usuario es una opción, no la única ni suficiente contra varias cuentas | Un script agota el flujo (stock, cupones, reservas) en minutos. | Un límite bajo bloquea a usuarios legítimos con mucho uso; el valor depende de cada flujo. | V07 |
| Datos excluidos de la telemetría | `token, cuerpo y cabecera de autorización` | nunca registrar token ni cuerpo de la petición | La telemetría guarda secretos o datos del usuario y se convierte en otra fuente de fuga. | Menos detalle para investigar; se compensa con identificadores. | V09 |
| Campos del evento de decisión | `marca de tiempo, request_id, sujeto, ruta, método, estado, decisión, motivo y versión de política` | cada decisión, permitida o denegada, deja un evento con los nueve campos | No se puede atribuir ni reconstruir una decisión de autorización. | Más volumen de telemetría; se acota con retención. | V12 |
| Plazo de aprobación | `60 min` | la segunda aprobación vence; el plazo lo fija el dueño de la operación sensible | Una aprobación vieja se ejecuta cuando el contexto ya cambió. | Una operación legítima vence y hay que pedir la aprobación otra vez. | V14 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Gateway | [Catálogo de rutas y límites](config.yaml) | [Ruta no catalogada](Validacion.md#v03)<br>[Método no permitido](Validacion.md#v04)<br>[Límite del flujo sensible](Validacion.md#v07)<br>[Función administrativa fuera del prefijo](Validacion.md#v13) |
| Servicio de autorización | [Política de roles y permisos](config.yaml) | [Denegación por defecto](Validacion.md#v01)<br>[Rol tomado del cuerpo](Validacion.md#v02)<br>[Autenticación reciente](Validacion.md#v05)<br>[Caché de decisiones](Validacion.md#v10)<br>[Identidad inyectada por cabecera](Validacion.md#v11) |
| Aprobación dual | [Parámetros de aprobación](config.yaml) | [Solicitante no aprueba](Validacion.md#v06) |
| Servicio de aplicación | [Identidad solo desde el Gateway](config.yaml) | [Operación permitida](Validacion.md#v08) |
| Telemetría y SIEM | [Campos y exclusiones](config.yaml) | [Telemetría sin secretos](Validacion.md#v09)<br>[Evento de decisión completo](Validacion.md#v12) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado sin conexión el 2026-12-22: 31 verificaciones pasan. En copias con un valor relajado cada vez (`route_catalog`, `unknown_route_status`, `unknown_method_status`, `admin_separate_gateway`, `discard_client_identity_headers`, `default_decision`, `roles_source`, `accept_role_from_request_body`, `decision_cache_ttl_seconds`, `max_auth_age_seconds`, `require_dual_approval`, `rate_limit_per_user_per_day`, `block_on_exceed`, `telemetry.exclude` y `telemetry.fields` con `request_body` agregado o sin los campos mínimos), una regla falla por cada modificación, dieciséis en total. |
| [`pruebas/test_gateway_simulado.py`](pruebas/test_gateway_simulado.py) | Escrito a mano, no generado. Levanta un gateway y servicio de autorización simulados en 127.0.0.1 que leen `config.yaml`, con tokens de un diccionario y un reloj que mueve la prueba (sin firma ni emisor), y comprueba por HTTP el criterio de V01 a V13 (parte b de V13); cada prueba exige que las variantes defectuosas (rol del cuerpo, cabecera de identidad confiada, sin catálogo, sin control de método, permitir por defecto, sin reautenticación, edad medida con la emisión del token, sin aprobación dual, sin límite, caché sin vencimiento, secretos en la telemetría, evento incompleto, administración decidida por prefijo) incumplan el criterio. | Ejecutado sin conexión el 2026-12-22: 14 pruebas pasan (el conforme cumple y cada defectuoso incumple). No prueba ninguna aplicación real. |
| [`pruebas/lab/test_casos.py`](pruebas/lab/test_casos.py) | Ejecuta los casos con peticiones de [`casos.json`](casos.json) (V01 a V05, V07, V08, V11 y V13) contra un endpoint de laboratorio autorizado (variables `LAB_*`). Sin variables, se omiten. | Escrito, **no ejecutado** contra ningún entorno real. |
| [`pruebas/postman/`](pruebas/postman/coleccion.postman_collection.json) | Colección de Postman generada desde `casos.json`, con entorno de ejemplo de variables **vacías**. | Escrita, **no ejecutada** contra ningún entorno real. |

Casos que siguen manuales contra un entorno real: V06 (aprobación dual con dos personas), V09 y V12 (revisión de la telemetría real), V10 (retiro de un permiso y vencimiento de la caché) y la parte a de V13 (rutas administrativas en dos gateways). V05 y V07 no prueban `acr` ni los plazos con un emisor real. No se ejecutó nada contra un entorno real.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_gateway_simulado.py -v   # offline, gateway simulado en 127.0.0.1
LAB_BASE_URL=... python3 -m pytest pruebas/lab -v   # solo laboratorio autorizado
```

## Operación y escenarios de fallo

- Servicio de autorización no disponible: el Gateway deniega (falla cerrado); las rutas públicas catalogadas siguen respondiendo.
- Cambio de roles: el efecto llega al vencer el token o la caché de decisiones; acotar ambas.
- Límites de negocio demasiado estrictos: bloquean usuarios legítimos; revisar con negocio y registrar el motivo del rechazo.
- Aprobación dual no disponible: la operación queda pendiente, nunca se omite.
- Token renovado con autenticación antigua: la antigüedad se mide con `auth_time`, que no cambia al renovar el token (RFC 9470, sección 6.1), no con su emisión.

## Riesgo residual y límites

- **Cobertura de OWASP API Security 2023:** cubre API5 (autorización por función) y API6 (flujos de negocio sensibles) a nivel de patrón, con apoyo de API3 (asignación masiva) y API9 (inventario). No cubre autorización por objeto (API1) ni SSRF (API7).
- **El catálogo debe mantenerse:** una ruta nueva sin catalogar queda denegada, lo que puede romper funcionalidad; el costo es deliberado.
- **El prefijo administrativo no basta:** API5 advierte que las funciones administrativas aparecen fuera del prefijo; la comprobación de rol por función es la defensa, y el prefijo y el gateway propio solo reducen superficie (V13).
- **Dos hipótesis declaradas:** «Origen de los roles» y «Caché de decisiones» no tienen cláusula en las fuentes registradas.
- **Límites de negocio:** el valor depende de cada flujo; un límite por usuario no frena a un atacante con varias cuentas y API6 propone otros mecanismos (huella de dispositivo, detección de humanos, patrones no humanos) que el patrón no parametriza.
- **Plazo de aprobación:** `approval_timeout_minutes` es hipótesis de laboratorio. El parámetro y el caso son V14; no hay cláusula que fije los 60 minutos.
- **Qué mide el desafío de reautenticación:** el RFC 9470 define el desafío y los claims; cómo el servidor de recursos decide que la autenticación es insuficiente está fuera de su alcance (lo dice la sección 3). El patrón lo decide con `max_auth_age_seconds`.
- **Supuestos:** los roles se asignan en un sistema de identidad confiable y el token no es manipulable.
- **`Baseline.md` y `contrato.json`:** este patrón no los tiene.
- **Dependencia de dominio:** la identidad y la emisión de tokens con `auth_time` y `acr` son del dominio 04 «Identidades y Accesos»; no se editó ese dominio.
- **Valores:** hipótesis de laboratorio; las cláusulas de OWASP API (API3, API5, API6 y API9), NIST SP 800-53 (OSCAL 5.2.0), RFC 9470 y la hoja de Logging de OWASP se contrastaron con su texto el 2026-12-22. La hoja de Logging está sujeta a la decisión abierta [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md). Ninguna prueba se ejecutó contra un entorno real.

## Adopción

1. Inventariar todas las rutas y métodos reales (incluidas las olvidadas) y clasificarlas por privilegio.
2. Separar las rutas administrativas en un prefijo, un host o un gateway propio.
3. Definir roles y permisos por ruta y método, con denegación por defecto.
4. Marcar las operaciones críticas y exigir autenticación reciente y aprobación dual.
5. Medir los flujos de negocio sensibles y fijar límites con el responsable del proceso.
6. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- OWASP API Security 2023: [API3](https://owasp.org/API-Security/editions/2023/en/0xa3-broken-object-property-level-authorization/), [API5](https://owasp.org/API-Security/editions/2023/en/0xa5-broken-function-level-authorization/), [API6](https://owasp.org/API-Security/editions/2023/en/0xa6-unrestricted-access-to-sensitive-business-flows/) y [API9](https://owasp.org/API-Security/editions/2023/en/0xa9-improper-inventory-management/). «Is the API Vulnerable?» y «How To Prevent», leídos el 2026-12-22.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-3, AC-5, AC-6, IA-11 y AU-3. Texto y guía contrastados con el catálogo OSCAL 5.2.0. AC-3 no dice qué hacer sin regla; AC-5 no menciona aprobar operaciones; AC-6 no habla de rutas ni gateways; IA-11 y RFC 9470 no dan valores; AU-3 no nombra `request_id` ni la versión de política. Cobertura parcial dicha en cada cita.
- [IETF RFC 9470](https://www.rfc-editor.org/rfc/rfc9470.html): secciones 3 y 6 (desafío `insufficient_user_authentication`, `max_age`, `auth_time` y `acr`). Leída el 2026-12-22. Las cláusulas de esas dos secciones se contrastaron; el resto del RFC (secciones 4, 5, 7 a 9) no se usa como fundamento.
- [IETF RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html): mejores prácticas de seguridad de OAuth 2.0. No leída y no respalda ningún parámetro de este patrón.
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): «Data to exclude». Uso sujeto a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md).
- [OSA SP-030 API Security](../../../../osa/patterns/sp-030.md): la tarjeta lista amenazas con sus controles NIST, sin cláusulas, y no tiene una amenaza propia de autorización por función. Correspondencia: T-API-006 (asignación masiva y manipulación de parámetros; AC-03, AC-04, AC-06, CM-02, SA-08, SI-04, SI-10) con «Rol del cuerpo ignorado» (V02); T-API-010 (API en la sombra y API zombi; CM-02, CM-03, CM-07, CM-08, RA-05, CA-07) con «Catálogo de rutas» (V03), en parte; T-API-005 (evasión de límites y abuso de la API; AC-07, AC-10, AC-12, AU-02, SC-05, SC-06, SC-07, SI-04) con «Límite del flujo sensible» (V07), en parte; AC-03 y AC-06 aparecen en T-API-002, T-API-004 y T-API-006 y respaldan «Decisión por defecto» (V01) solo en general. OSA no trata la reautenticación (IA-11 no figura en su lista), la aprobación dual, la caché de decisiones ni los campos del evento: «Antigüedad de la autenticación» (V05), «Aprobación dual» (V06), «Caché de decisiones» (V10) y «Campos del evento de decisión» (V12) no tienen respaldo en OSA. Correspondencias orientativas.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
