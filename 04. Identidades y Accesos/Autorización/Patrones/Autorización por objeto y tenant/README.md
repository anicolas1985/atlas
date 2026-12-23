# Autorización por objeto y tenant

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución contra entornos reales. Cada acceso a un objeto se decide con la pertenencia real del usuario al tenant, no con el identificador que envía el cliente; no prescribe un motor de políticas.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-22, citas de NIST SP 800-53 (catálogo OSCAL 5.2.0), RFC 8725 y las hojas de Multi-Tenant Security, Authorization y Logging de OWASP leídas contra su texto por un agente (ola 2, tanda 3); sin revisión humana ni revisión independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Extracción confiable del tenant, decisión por objeto y acción, filtro en el repositorio, invalidación de caché y registro |
| Fuera de alcance | Autenticación, autorización por función y gestión del ciclo de vida de los tenants |

## Aplicabilidad

**Úsalo cuando:** un servicio multi-tenant recibe identificadores de objetos desde el cliente y debe evitar que un usuario lea o modifique objetos de otro tenant.

**No lo uses (o adáptalo) cuando:** el sistema es de un solo tenant y los objetos no se exponen por identificador, o ya existe un control equivalente aplicado en el repositorio con evidencia.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Una persona de la empresa A consulta `/facturas/1042` y recibe su factura. Cambia el número a `/facturas/1043`: es de la empresa B y la API se la muestra, porque solo verificó que había una sesión válida. Repite con mil números y descarga las facturas de otros clientes.

**La idea.** El tenant sale del contexto autenticado y verificado, nunca del cuerpo de la petición. Antes de tocar un objeto, el backend consulta la pertenencia real del usuario y evalúa la acción; el repositorio además filtra por tenant, de modo que un olvido en una capa no abre todo. Si un permiso se revoca, la caché se invalida.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El servicio presenta su identidad**

La solicitud trae un token con sujeto y tenant firmados por el emisor de identidad.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SRV["Servicio autenticado<br/>&nbsp;"]
  A["👤 Servicio autenticado<br/>el identificador no es confiable"]
  IDP["🔑 Emisor de identidad"]
 end
 subgraph BAC["Backend<br/>&nbsp;"]
  B["🛡️ Backend con PDP<br/>tenant verificado, acción"]
 end
 IDP -->|"F05 · token con sujeto y tenant 🔒"| A
 A -->|"F01 · acción sobre un objeto"| B
 style SRV fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style BAC fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Emisor de identidad → Servicio autenticado | Emisión de token | sub, tenant, scope, exp | 🔒 confidencial | El backend valida firma, emisor, audiencia y expiración |
| F01 | Servicio autenticado → Backend con PDP | Llamada interna o local autenticada | subject, tenant, action, object_id | 🔒 interno | El backend extrae el tenant de un contexto confiable, consulta la pertenencia real y evalúa la acción antes de tocar el objeto. |

**2. El backend decide por objeto**

Antes de leer, el backend pregunta a la política si ese sujeto puede acceder a ese objeto de ese tenant.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph BAC["Backend<br/>&nbsp;"]
  B["🛡️ Backend con PDP<br/>tenant verificado, acción"]
  PDP{{"⚖️ Política de acceso<br/>sujeto · objeto · tenant"}}
 end
 B -->|"F06 · ¿puede este sujeto con este objeto?"| PDP
 style BAC fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Backend con PDP → Política de acceso | Consulta de política | sujeto, acción, object_id, tenant | 🔒 interno | Denegar por defecto ante duda |

**3. Solo se devuelve lo autorizado**

La consulta se limita al tenant y la respuesta no revela la existencia de objetos ajenos.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SRV["Servicio autenticado<br/>&nbsp;"]
  A["👤 Servicio autenticado<br/>el identificador no es confiable"]
 end
 subgraph BAC["Backend<br/>&nbsp;"]
  B["🛡️ Backend con PDP<br/>tenant verificado, acción"]
 end
 subgraph DAT["Datos por tenant<br/>&nbsp;"]
  C[("⚙️ Repositorio de objetos<br/>filtro por tenant")]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · consulta con filtro por tenant 🔒"| C
 B -->|"F03 · resultado"| A
 B -.->|"F04 · decisión y correlación"| L
 style SRV fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style BAC fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style DAT fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Backend con PDP → Repositorio de objetos | Consulta parametrizada | tenant_id, resource_id, decisión | 🔒 confidencial (datos del tenant) | El repositorio limita rol y filtro por tenant; la respuesta excluye lo no autorizado. |
| F03 | Backend con PDP → Servicio autenticado | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Backend con PDP → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟩 Aplicación · 🟪 Datos · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F06 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Servicio autenticado<br/>el identificador no es confiable
 participant n_IDP as 🔑 Emisor de identidad
 participant n_B as 🛡️ Backend con PDP<br/>tenant verificado, acción
 participant n_PDP as ⚖️ Política de acceso<br/>sujeto · objeto · tenant
 participant n_C as ⚙️ Repositorio de objetos<br/>filtro por tenant
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. El servicio presenta su identidad
 n_IDP->>n_A: F05 · token con sujeto y tenant 🔒
 n_A->>n_B: F01 · acción sobre un objeto
 end
 rect rgb(236,253,245)
 Note over n_B,n_PDP: 2. El backend decide por objeto
 n_B->>n_PDP: F06 · ¿puede este sujeto con este objeto?
 end
 rect rgb(255,244,229)
 Note over n_A,n_L: 3. Solo se devuelve lo autorizado
 n_B->>n_C: F02 · consulta con filtro por tenant 🔒
 n_B->>n_A: F03 · resultado
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una petición

El servicio presenta un token. El backend valida su firma, emisor, audiencia y vigencia y solo entonces toma el sujeto y el tenant del token; un tenant enviado por el cliente se ignora. Antes de tocar el objeto pregunta al motor de decisiones si ese sujeto puede hacer esa acción sobre ese objeto de ese tenant; sin regla, o si el motor no responde, deniega. La decisión se guarda en una caché con el tenant en la clave, y revocar un permiso la invalida. El repositorio filtra por tenant por su cuenta y se consulta con un rol que no puede omitir el filtro, de modo que un olvido del backend no abre los datos. Un objeto de otro tenant, uno inexistente y uno sin permiso reciben la misma respuesta; el motivo queda en el registro, sin credenciales ni tokens. Los controles de cada etapa:

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Tenant confiable"]
  direction TB
  sp1[" "]:::sep
  c1_1["Validación del token antes de usar el tenant"]:::ctl
  c1_2["Tenant tomado de contexto verificado"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Decidir por objeto"]
  direction TB
  sp2[" "]:::sep
  c2_1["Decisión por objeto y acción"]:::ctl
  c2_2["Denegación por defecto"]:::ctl
  c2_3["Respuesta que no revela objetos ajenos"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3
 end
 subgraph S3["3 · Filtrar en datos"]
  direction TB
  sp3[" "]:::sep
  c3_1["Filtro por tenant en el repositorio"]:::ctl
  c3_2["Rol del repositorio sin omisión del filtro"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Revocar y registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Invalidación de caché al revocar"]:::ctl
  c4_2["Clave de caché con tenant"]:::ctl
  c4_3["Campos del evento de decisión"]:::ctl
  c4_4["Datos excluidos del registro"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3 ~~~ c4_4
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/Validacion.md#v05" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Acceso a objetos de otro tenant (BOLA)"]:::amen
  g1_2["Tenant elegido por el cliente"]:::amen
  g1_3["Token alterado o ajeno"]:::amen
  g1_4["Consulta sin filtro de tenant"]:::amen
  g1_5["Caché con permisos revocados"]:::amen
  g1_6["Caché compartida entre tenants"]:::amen
  g1_7["Fallo del motor que concede"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7
 end
 subgraph G2["Fundamentos (NIST SP 800-53, RFC 8725 y hojas de OWASP; cláusulas leídas)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["OWASP · Multi-Tenant Security y Authorization Cheat Sheets"]:::fund
  g2_2["OWASP API1:2023 BOLA (marco del riesgo)"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_5["IETF RFC 8725 · 3.3, 3.8, 3.9"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Tenant confiable** — _¿De dónde sale el tenant?_<br>Si falla: el cliente elige su tenant.
- **2 · Decidir por objeto** — _¿Este usuario puede hacer esto sobre este objeto?_<br>Si falla: BOLA.
- **3 · Filtrar en datos** — _¿El repositorio también limita?_<br>Si falla: un olvido lo expone todo.
- **4 · Revocar y registrar** — _¿Los cambios surten efecto y quedan registrados?_<br>Si falla: permisos revocados que siguen vigentes.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Tenant confiable | Validación del token antes de usar el tenant | [Validacion.md#v06](Validacion.md#v06) |
|  | Tenant tomado de contexto verificado | [Validacion.md#v02](Validacion.md#v02) |
| 2 · Decidir por objeto | Decisión por objeto y acción | [Validacion.md#v01](Validacion.md#v01) |
|  | Denegación por defecto | [Validacion.md#v08](Validacion.md#v08) |
|  | Respuesta que no revela objetos ajenos | [Validacion.md#v10](Validacion.md#v10) |
| 3 · Filtrar en datos | Filtro por tenant en el repositorio | [Validacion.md#v03](Validacion.md#v03) |
|  | Rol del repositorio sin omisión del filtro | [Validacion.md#v09](Validacion.md#v09) |
| 4 · Revocar y registrar | Invalidación de caché al revocar | [Validacion.md#v04](Validacion.md#v04) |
|  | Clave de caché con tenant | [Validacion.md#v07](Validacion.md#v07) |
|  | Campos del evento de decisión | [Validacion.md#v11](Validacion.md#v11) |
|  | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Acceso a objetos de otro tenant (BOLA)](Validacion.md#v01) · [Tenant elegido por el cliente](Validacion.md#v02) · [Token alterado o ajeno](Validacion.md#v06) · [Consulta sin filtro de tenant](Validacion.md#v03) · [Caché con permisos revocados](Validacion.md#v04) · [Caché compartida entre tenants](Validacion.md#v07) · [Fallo del motor que concede](Validacion.md#v08)

**Fundamentos (NIST SP 800-53, RFC 8725 y hojas de OWASP; cláusulas leídas):** [OWASP · Multi-Tenant Security y Authorization Cheat Sheets](README.md#estándares-y-fundamentos-técnicos) · [OWASP API1:2023 BOLA (marco del riesgo)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [IETF RFC 8725 · 3.3, 3.8, 3.9](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Un usuario accede a un objeto de otro tenant, o de su tenant sin permiso, cambiando el identificador (BOLA) | Decidir por objeto y acción con la pertenencia real | Decisión por objeto y acción | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | El tenant viene en el cuerpo o en un encabezado que controla el cliente | Tomar el tenant del contexto autenticado | Tenant tomado de contexto verificado | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Un token alterado, vencido o emitido para otro destinatario cambia el tenant o el sujeto | Validar firma, emisor, audiencia y vigencia antes de usar el tenant | Validación del token antes de usar el tenant | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F06 | E · Elevación de privilegios | Un permiso revocado sigue funcionando por la caché de decisiones | Invalidar la caché de decisiones al revocar | Invalidación de caché al revocar | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F06 | I · Divulgación de información | La decisión cacheada para un usuario de un tenant se reutiliza para otro con el mismo identificador | Incluir el tenant en la clave de la caché | Clave de caché con tenant | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F06 | E · Elevación de privilegios | Si el motor de decisiones falla o no hay regla aplicable, se concede el acceso | Denegar por defecto | Denegación por defecto | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F02 | I · Divulgación de información | Un olvido en el backend expone objetos de otros tenants | Filtro por tenant también en el repositorio | Filtro por tenant en el repositorio | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | El rol con que el backend consulta el repositorio puede leer sin el filtro de tenant | Rol de la aplicación sin omisión del filtro y consulta sin tenant rechazada | Rol del repositorio sin omisión del filtro | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela que el objeto existe en otro tenant o por qué falló la decisión | La misma respuesta para un objeto ajeno, uno inexistente y uno sin permiso; motivo detallado solo en el registro | Respuesta que no revela objetos ajenos | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar quién accedió a qué objeto de qué tenant | Evento correlacionado por decisión con el tenant y el objeto | Campos del evento de decisión | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales, tokens y contenido de sesión | Datos excluidos del registro | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) por flujo.** F01 (acción sobre un objeto), F06 (consulta al motor y caché), F02 (consulta al repositorio), F03 (respuesta) y F04 (registro) tienen filas. F05 queda declarado en «Flujos sin análisis STRIDE».

**Cambios respecto de la versión anterior.** F05 y F06 no tenían análisis ni declaración. La fila de «permiso revocado que sigue funcionando por caché» pasó de F02 a F06, porque la caché es de decisiones y está entre el backend y el motor. «Decisión por objeto y acción» ya no lleva «denegar por defecto» en su valor: ese control se separó en «Denegación por defecto» (V08, F06). La fila de F01 sobre un objeto ajeno se amplió a «de otro tenant, o de su tenant sin permiso»: el filtro por tenant solo no basta, y el caso V01 prueba los dos. Hay dos filas de F02 (filtro y rol del repositorio), una más de F01 (token) y dos de F06 (clave de la caché y denegación por defecto).

**Filas que comparten parámetro.** «Datos excluidos del registro» (V05) respalda solo F04 I; antes respaldaba también F03 y F04 R. «Campos del evento de decisión» (V11) respalda F04 R y «Respuesta que no revela objetos ajenos» (V10), F03 I.

### Flujos sin análisis STRIDE

| Flujo | Razón declarada en `arquitectura.json` | Riesgo residual |
|---|---|---|
| F05 · token con sujeto y tenant | Ambos extremos están en la zona «Servicio autenticado»; la emisión del token es del emisor de identidad, fuera del alcance. Su validación y el tenant que lleva se analizan en F01 (V02 y V06) | Un token robado se puede presentar mientras sea válido; el patrón no fija su vigencia (decisión abierta de ADR-009) |

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Emisor de identidad → Servicio autenticado | Emisión de token | sub, tenant, scope, exp | 🔒 confidencial | El backend valida firma, emisor, audiencia y expiración |
| F01 | Servicio autenticado → Backend con PDP | Llamada interna o local autenticada | subject, tenant, action, object_id | 🔒 interno | El backend extrae el tenant de un contexto confiable, consulta la pertenencia real y evalúa la acción antes de tocar el objeto. |
| F06 | Backend con PDP → Política de acceso | Consulta de política | sujeto, acción, object_id, tenant | 🔒 interno | Denegar por defecto ante duda |
| F02 | Backend con PDP → Repositorio de objetos | Consulta parametrizada | tenant_id, resource_id, decisión | 🔒 confidencial (datos del tenant) | El repositorio limita rol y filtro por tenant; la respuesta excluye lo no autorizado. |
| F03 | Backend con PDP → Servicio autenticado | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Backend con PDP → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético de una decisión (valores ficticios):

```json
{"subject": "<rol-redacted>", "tenant": "T-A", "action": "read", "object_id": "obj-1043", "decision": "deny", "reason_code": "tenant-mismatch"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Decisión por objeto y acción | `por objeto y acción, con la pertenencia real` | Backend con PDP | [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) · sección «Ensure Lookup IDs are Not Accessible Even When Guessed or Cannot Be Tampered With»: hacer comprobaciones de control de acceso en cada petición para el objeto o la función específicos, porque tener acceso a un objeto de un tipo no implica tenerlo a todos los de ese tipo (contrastada con la hoja de Authorization de OWASP leída el 2026-12-22); [OWASP Multi-Tenant Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Multi_Tenant_Security_Cheat_Sheet.html) · sección 3 (ejemplo ilustrativo): el filtro por tenant es necesario pero no suficiente; también se comprueba el permiso del llamante sobre el objeto (dueño, rol o lista de acceso). Cobertura parcial: el texto es un comentario de un ejemplo, no una regla (contrastada con la hoja de Multi-Tenant Security de OWASP leída el 2026-12-22); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema. Cobertura parcial: no habla de objetos ni de tenants (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Tenant tomado de contexto verificado | `contexto autenticado, nunca la petición` | Backend con PDP | [OWASP Multi-Tenant Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Multi_Tenant_Security_Cheat_Sheet.html) · sección 1: el tenant del cliente es solo un selector que debe verificarse contra el principal autenticado; el contexto se ata a una identidad verificada por el servidor y a su pertenencia vigente, y los componentes siguientes no lo reemplazan con valores sin verificar; sección «Do's and Don'ts»: derivar el contexto de una identidad verificada y no tratar los identificadores de tenant de encabezados o parámetros como prueba de autorización. Cobertura parcial: la hoja admite un tenant enviado por el cliente si se verifica; este patrón es más estricto y no lo toma de la petición (contrastada con la hoja de Multi-Tenant Security de OWASP leída el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Filtro por tenant en el repositorio | `obligatorio en toda consulta` | Repositorio de objetos | [OWASP Multi-Tenant Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Multi_Tenant_Security_Cheat_Sheet.html) · sección 3: aplicar la autorización en un límite que recorran todos los accesos a datos del tenant y agregar comprobaciones en la capa de datos como defensa en profundidad; sección 2 (filtrado en el ORM): es defensa en profundidad y no un límite de aislamiento completo, y las políticas de la base y los roles restringidos siguen siendo el límite final (contrastada con la hoja de Multi-Tenant Security de OWASP leída el 2026-12-22); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas. Cobertura parcial: no habla de tenants (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Invalidación de caché al revocar | `inmediata o con vencimiento corto (60 s)` | Backend con PDP | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V04 |
| Datos excluidos del registro | `credenciales, tokens y contenido de sesión` | Registro protegido | [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · sección «Data to exclude»: por lo general no deberían registrarse directamente los valores de identificación de sesión, los tokens de acceso ni las contraseñas de autenticación, sino eliminarse, enmascararse, aplicarles hash o cifrarse (contrastada con la hoja de Logging de OWASP leída el 2026-12-22); [OWASP Multi-Tenant Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Multi_Tenant_Security_Cheat_Sheet.html) · sección 8: excluir explícitamente los secretos de los registros y minimizar los datos sensibles del tenant (contrastada con la hoja de Multi-Tenant Security de OWASP leída el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Denegación por defecto | `denegar` | Backend con PDP | [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) · sección «Deny by Default»: la aplicación siempre debe decidir si permite o deniega, aun cuando ninguna regla coincida; debería configurarse para denegar por defecto, y debería poder justificarse por qué se concedió un permiso; sección «Exit Safely when Authorization Checks Fail»: verificar que los fallos de las comprobaciones, por improbables que sean, no dejen el software en un estado que permita saltarse la autorización Cobertura parcial: la hoja no trata el caso de que el motor de decisiones no responda; denegar en ese caso es criterio del patrón, apoyado en la recomendación de salir de forma segura ante fallos de la comprobación (contrastada con la hoja de Authorization de OWASP leída el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Validación del token antes de usar el tenant | `firma, emisor, audiencia y vigencia` | Backend con PDP | [IETF RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.html) · sección 3.3: todas las operaciones criptográficas del JWT deben validarse y el JWT entero debe rechazarse si alguna falla; sección 3.8: cuando el JWT contiene «iss», validar que las claves usadas pertenecen al emisor y rechazarlo si no, y cuando contiene «sub», validar que el sujeto es válido para la aplicación; sección 3.9: si el emisor emite para varias aplicaciones, validar la audiencia y rechazar el JWT cuando falta o no es la del destinatario. Cobertura parcial: el RFC no trata el vencimiento («exp», RFC 7519, no registrada) ni el claim de tenant (contrastada con el texto del RFC, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Clave de caché con tenant | `el tenant forma parte de la clave` | Backend con PDP | [OWASP Multi-Tenant Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Multi_Tenant_Security_Cheat_Sheet.html) · sección 4: incluir el identificador del tenant en toda clave de caché cuyo valor o autorización varíe por tenant, porque guardar datos de un tenant bajo una clave global arriesga fugas entre tenants, sobre todo cuando los identificadores de usuario coinciden entre tenants; autorizar la petición antes de leer un valor protegido de la caché (contrastada con la hoja de Multi-Tenant Security de OWASP leída el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Rol del repositorio sin omisión del filtro | `sin omisión; sin tenant, se rechaza` | Repositorio de objetos | [OWASP Multi-Tenant Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Multi_Tenant_Security_Cheat_Sheet.html) · sección 2: conectar la ruta normal de peticiones con un rol de mínimo privilegio que no omita la seguridad por filas (ni superusuario ni BYPASSRLS), reservando las conexiones privilegiadas para migraciones y trabajos administrativos autorizados; fallar de forma cerrada si falta el contexto de tenant, sin recurrir a una consulta sin alcance (contrastada con la hoja de Multi-Tenant Security de OWASP leída el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Respuesta que no revela objetos ajenos | `la misma respuesta para ajeno, inexistente y sin permiso` | Backend con PDP | [OWASP Multi-Tenant Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Multi_Tenant_Security_Cheat_Sheet.html) · sección 3 (ejemplo ilustrativo): devolver 404 en lugar de 403 para que la respuesta no revele que el objeto existe en otro tenant. Cobertura parcial: es un comentario de un ejemplo, no una regla (contrastada con la hoja de Multi-Tenant Security de OWASP leída el 2026-12-22); [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) · sección «Exit Safely when Authorization Checks Fail»: asegurar que la información sensible, como registros del sistema o salidas de depuración, no se exponga en los mensajes de error (contrastada con la hoja de Authorization de OWASP leída el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Campos del evento de decisión | `identificadores, tenant, objeto, decisión y motivo` | Registro protegido | [OWASP Multi-Tenant Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Multi_Tenant_Security_Cheat_Sheet.html) · sección 8: incluir el contexto de tenant verificado por el servidor en los eventos de seguridad y auditoría del tenant y registrar al actor autenticado cuando exista; vigilar los intentos denegados de acceso entre tenants (contrastada con la hoja de Multi-Tenant Security de OWASP leída el 2026-12-22); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: el registro debe permitir establecer qué ocurrió, cuándo, dónde, la fuente, el resultado y la identidad asociada. Cobertura parcial: no nombra `tenant`, `object_id` ni `reason_code` (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

| Parámetro | Qué se leyó y qué falta |
|---|---|
| Decisión por objeto y acción | Hoja de Authorization de OWASP: comprobar el acceso en cada petición para el objeto específico. La hoja de Multi-Tenant Security (ejemplo de la sección 3) dice en un comentario que el filtro por tenant es necesario pero no suficiente. AC-3 pide hacer cumplir las autorizaciones y no habla de objetos |
| Denegación por defecto | Hoja de Authorization: «Deny by Default» y «Exit Safely when Authorization Checks Fail». La hoja dice «debería» denegar por defecto y poder justificar un permiso concedido; no trata el caso de que el motor de decisiones no responda, y denegar en ese caso es criterio del patrón. Antes este control iba dentro del valor de «Decisión por objeto y acción» con la cita de API1 |
| Tenant tomado de contexto verificado | Hoja de Multi-Tenant Security (sección 1 y «Do's and Don'ts»): el tenant del cliente es un selector que se verifica contra el principal autenticado. La hoja lo admite si se verifica; el patrón es más estricto y no lo toma de la petición |
| Validación del token antes de usar el tenant | RFC 8725, secciones 3.3, 3.8 (las claves del emisor si el JWT trae «iss», el sujeto si trae «sub») y 3.9. No trata el vencimiento ni el claim de tenant. La validación de JWT corresponde al dominio 07 (ver «Estándares y fundamentos técnicos») |
| Filtro por tenant en el repositorio | Hoja de Multi-Tenant Security (secciones 2 y 3): defensa en profundidad en la capa de datos; las políticas de la base y los roles restringidos son el límite final. AC-3 no habla de tenants |
| Rol del repositorio sin omisión del filtro | Hoja de Multi-Tenant Security (sección 2): rol de mínimo privilegio que no omita la seguridad por filas y fallo cerrado si falta el contexto de tenant. Está escrita para PostgreSQL con seguridad por filas |
| Invalidación de caché al revocar | **Hipótesis.** La hoja de Multi-Tenant Security (sección 4) pide elegir el vencimiento y la invalidación según el riesgo de autorización, sin pedir invalidar al revocar ni dar un valor; el vencimiento de 60 s es criterio de laboratorio. Antes figuraba como hipótesis y sigue así |
| Clave de caché con tenant | Hoja de Multi-Tenant Security (sección 4): el tenant en toda clave cuyo valor o autorización varíe por tenant, y autorizar antes de leer un valor protegido |
| Respuesta que no revela objetos ajenos | Hoja de Authorization («Exit Safely»): no exponer información sensible en los mensajes de error. La recomendación de responder 404 en lugar de 403 es un comentario de un ejemplo de la hoja de Multi-Tenant Security, no una regla |
| Datos excluidos del registro | Hoja de Logging («Data to exclude») y sección 8 de Multi-Tenant Security. Antes se citaba AU-3, que dice qué incluir y no qué excluir |
| Campos del evento de decisión | Sección 8 de Multi-Tenant Security (tenant verificado y actor autenticado en los eventos) y AU-3; ninguno nombra `object_id` ni `reason_code` |

Queda una hipótesis declarada: «Invalidación de caché al revocar». OWASP API1:2023 se citaba en dos parámetros y se retiró de la parametría: el texto de API1 («How To Prevent») respalda la comprobación por objeto en cada función que use un identificador del cliente, pero la fuente es de la guía de APIs, propia del dominio 07; se conserva como marco del riesgo en «Estándares y fundamentos técnicos».

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Decisión por objeto y acción | `por objeto y acción, con la pertenencia real` | evaluar cada acceso por objeto y acción con la pertenencia real del sujeto, también dentro de su tenant | Un acceso sin decisión por objeto permite leer los de otros (BOLA). | Evaluar por objeto agrega latencia y reglas por mantener; se compensa con una caché invalidable y con clave por tenant. | V01 |
| Tenant tomado de contexto verificado | `contexto autenticado, nunca la petición` | el tenant sale del token o la sesión verificada, nunca del cuerpo, la ruta o un encabezado que controla el cliente; sin tenant en el contexto se rechaza | El cliente elige su tenant y lee cualquiera. | Contextos multi-tenant legítimos (administradores) requieren un mecanismo explícito y auditado. | V02 |
| Filtro por tenant en el repositorio | `obligatorio en toda consulta` | toda consulta lleva el filtro por tenant; el rol de base de datos no puede leer sin él | Un olvido en una sola consulta expone todo. | Ralentiza la administración y los informes transversales; se acotan con un rol aparte. | V03 |
| Invalidación de caché al revocar | `inmediata o con vencimiento corto (60 s)` | al revocar un permiso se invalida la caché de decisiones; el vencimiento máximo está acotado (60 s en el laboratorio) | Un permiso revocado sigue funcionando. | Invalidar con demasiada frecuencia sube la carga sobre el motor de decisiones. | V04 |
| Datos excluidos del registro | `credenciales, tokens y contenido de sesión` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
| Denegación por defecto | `denegar` | sin regla que permita, o si el motor de decisiones no responde, se deniega | Un fallo del motor o una regla olvidada concede el acceso. | Una caída del motor deja sin servicio a los usuarios legítimos; se compensa con un motor redundante, no con conceder. | V08 |
| Validación del token antes de usar el tenant | `firma, emisor, audiencia y vigencia` | el backend valida firma, emisor, audiencia y vigencia del token y solo entonces toma el sujeto y el tenant | Un token alterado o ajeno cambia el tenant o el sujeto con el que se decide. | Validaciones muy estrictas rechazan tokens legítimos tras un cambio de configuración del emisor. | V06 |
| Clave de caché con tenant | `el tenant forma parte de la clave` | la clave de la caché de decisiones incluye el tenant, el sujeto y el objeto | Una decisión de un tenant se reutiliza para otro con los mismos identificadores. | Menos aciertos de caché y más memoria. | V07 |
| Rol del repositorio sin omisión del filtro | `sin omisión; sin tenant, se rechaza` | el rol con que se atienden las peticiones no puede omitir el filtro por tenant y una consulta sin contexto de tenant se rechaza | Una consulta sin filtro, o un rol con omisión, expone los datos de todos los tenants. | Los informes y las tareas transversales necesitan un rol aparte, autorizado y auditado. | V09 |
| Respuesta que no revela objetos ajenos | `la misma respuesta para ajeno, inexistente y sin permiso` | un objeto de otro tenant, uno inexistente y uno sin permiso reciben la misma respuesta; el motivo detallado va al registro | Quien enumera identificadores aprende qué objetos existen en otros tenants. | Quien usa el servicio de buena fe no distingue un objeto inexistente de uno sin permiso y depende del soporte. | V10 |
| Campos del evento de decisión | `identificadores, tenant, objeto, decisión y motivo` | cada decisión lleva timestamp, correlation_id, subject_ref, decision, reason_code, policy_version, tenant y object_id | No se puede demostrar quién accedió a qué objeto de qué tenant. | Más volumen de registro y más datos de tenants; se acota leyendo el registro con alcance por tenant. | V11 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Backend con PDP | [Decisión, tenant y caché](config.yaml) | [Decisión por objeto y acción](Validacion.md#v01)<br>[Tenant tomado de contexto verificado](Validacion.md#v02)<br>[Invalidación de caché al revocar](Validacion.md#v04)<br>[Validación del token](Validacion.md#v06)<br>[Clave de caché con tenant](Validacion.md#v07)<br>[Denegación por defecto](Validacion.md#v08)<br>[Respuesta que no revela objetos ajenos](Validacion.md#v10) |
| Repositorio de objetos | [Filtro por tenant y rol](config.yaml) | [Filtro por tenant en el repositorio](Validacion.md#v03)<br>[Rol del repositorio sin omisión del filtro](Validacion.md#v09) |
| Registro protegido | [Campos y exclusiones](config.yaml) | [Datos excluidos del registro](Validacion.md#v05)<br>[Campos del evento de decisión](Validacion.md#v11) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado sin conexión el 2026-12-22: 29 verificaciones pasan (14 reglas, 11 de parámetro a caso y 4 de coherencia). Con un valor relajado cada vez en una copia de `config.yaml`, falla una regla por cada modificación: 14 de 14. |
| [`pruebas/test_backend_simulado.py`](pruebas/test_backend_simulado.py) | Escrito a mano, no generado. Levanta un backend con motor de decisiones y un repositorio simulados; el backend escucha en 127.0.0.1 y lee `config.yaml`. El repositorio es un diccionario en memoria que aplica o no el filtro por tenant; el token es un registro con firma HMAC de clave sintética (no es un JWT); la caché de decisiones y el reloj los controla la prueba. Comprueba por HTTP el criterio de V01 a V11; cada prueba exige que las variantes defectuosas (sin decisión por objeto, tenant del cliente, repositorio sin filtro o con rol que lo omite, caché sin invalidar o sin tenant en la clave, token sin validar, concesión por defecto, respuesta que distingue, evento incompleto, registro con secretos) incumplan el criterio. | Ejecutado sin conexión el 2026-12-22: 11 pruebas pasan (el conjunto conforme cumple y cada defectuoso incumple). No prueba una base de datos real ni su seguridad por filas, un motor de políticas ni un JWT. |

Casos que siguen en parte manuales (modo «Parcial»): el filtro y el rol reales de una base (V03 y V09), la validación de un JWT real (V06), el motor de decisiones y su caché reales (V04, V07 y V08) y el registro real (V05 y V11). No se ejecutó nada contra un entorno real.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_backend_simulado.py -v   # offline, backend y repositorio simulados
```

## Operación y escenarios de fallo

- Motor de decisiones caído: denegar por defecto; no se concede por falta de respuesta (V08).
- Contexto sin tenant: se rechaza; nunca se asume un tenant por defecto. Una consulta al repositorio sin contexto de tenant también se rechaza (V09).
- Acceso transversal de soporte: rol explícito, con aprobación y registro.
- Registro no disponible: continuar con registro local y reconciliar.

## Riesgo residual y límites

- **Cobertura:** la decisión por objeto debe aplicarse en cada ruta; una ruta olvidada es la brecha típica. La hoja de Authorization de OWASP pide validar los permisos en cada petición y señala que acertar en la mayoría no basta.
- **Flujo sin análisis STRIDE:** F05 (sección «Flujos sin análisis STRIDE»). La emisión del token es del emisor de identidad.
- **Acceso transversal de soporte:** el patrón lo menciona (rol explícito, aprobación y registro) pero no lo parametriza ni lo prueba; la hoja de Multi-Tenant Security pide que las operaciones entre tenants usen identidades explícitas, de mínimo privilegio y auditadas.
- **Una hipótesis declarada:** «Invalidación de caché al revocar», con un vencimiento de 60 s que es valor de laboratorio.
- **Dependencias de otros dominios (registradas, sin editar):** la validación de tokens y la comprobación por objeto en una API son propias del dominio 07, y el aislamiento de datos por tenant en el almacenamiento, del 08.
- **Marcos:** NIST SP 800-53 (OSCAL 5.2.0), RFC 8725 y las hojas de Multi-Tenant Security, Authorization y Logging de OWASP se contrastaron con su texto el 2026-12-22. Las hojas de OWASP están sujetas a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md). OWASP API1:2023 se leyó pero ya no figura en la parametría. La hoja de Multi-Tenant Security está escrita para PostgreSQL con seguridad por filas; con otro almacén, el mecanismo cambia.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real.
- **`Baseline.md` y `contrato.json`:** son el material original; no se alinearon con `arquitectura.json` para no romper sus enlaces e IDs.

## Adopción

1. Inventariar las rutas que reciben identificadores de objetos.
2. Centralizar la decisión de acceso por objeto.
3. Añadir el filtro por tenant en el repositorio y limitar el rol.
4. Definir el acceso transversal de soporte.
5. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [OWASP Multi-Tenant Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Multi_Tenant_Security_Cheat_Sheet.html), [Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) y [Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): leídas en su texto Markdown de `OWASP/CheatSheetSeries` (rama master). Uso sujeto a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md).
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-3 y AU-3. Texto y guía contrastados con el catálogo OSCAL 5.2.0.
- [IETF RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.html): secciones 3.3, 3.8 y 3.9, leídas en su texto. No trata el vencimiento.
- [OWASP API1:2023 Broken Object Level Authorization](https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/): marco del riesgo, leído en su texto; su «How To Prevent» pide comprobar el acceso del usuario a la acción sobre el registro en cada función que use un identificador del cliente. No se usa como fundamento de un parámetro (ver «Qué respalda cada cita y qué falta»).
- [OSA SP-030 API Security](../../../../osa/patterns/sp-030.md): la tarjeta lista amenazas con sus controles NIST, sin cláusulas. Correspondencia: T-API-002 (BOLA/IDOR; AC-03, AC-04, AC-06, AU-06, SI-04) con el problema que el patrón resuelve y con «Decisión por objeto y acción» (V01), en parte. T-API-004 (exposición excesiva de datos en las respuestas) y T-API-006 (asignación masiva y manipulación de parámetros) quedan fuera: el patrón no filtra propiedades de los objetos. OSA no trata el aislamiento por tenant, la caché de decisiones ni la respuesta que no distingue. Correspondencias orientativas.

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
