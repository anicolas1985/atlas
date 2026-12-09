# Autorización por objeto y tenant

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Cada acceso a un objeto se decide con la pertenencia real del usuario al tenant, no con el identificador que envía el cliente; no prescribe un motor de políticas.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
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

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Tenant confiable"]
  direction TB
  sp1[" "]:::sep
  c1_1["Tenant tomado de contexto verificado"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Decidir por objeto"]
  direction TB
  sp2[" "]:::sep
  c2_1["Decisión por objeto y acción"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Filtrar en datos"]
  direction TB
  sp3[" "]:::sep
  c3_1["Filtro por tenant en el repositorio"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Revocar y registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Invalidación de caché al revocar"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/Validacion.md#v05" "Abrir en el repositorio" _blank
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
  g1_3["Caché con permisos revocados"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["OWASP API1:2023 Broken Object Level Authorization"]:::fund
  g2_2["NIST SP 800-53 · AC-3, AU-3"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Tenant confiable** — _¿De dónde sale el tenant?_<br>Si falla: el cliente elige su tenant.
- **2 · Decidir por objeto** — _¿Este usuario puede hacer esto sobre este objeto?_<br>Si falla: BOLA.
- **3 · Filtrar en datos** — _¿El repositorio también limita?_<br>Si falla: un olvido lo expone todo.
- **4 · Revocar y registrar** — _¿Los cambios surten efecto y quedan registrados?_<br>Si falla: permisos revocados que siguen vigentes.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Tenant confiable | Tenant tomado de contexto verificado | [Validacion.md#v02](Validacion.md#v02) |
| 2 · Decidir por objeto | Decisión por objeto y acción | [Validacion.md#v01](Validacion.md#v01) |
| 3 · Filtrar en datos | Filtro por tenant en el repositorio | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Revocar y registrar | Invalidación de caché al revocar | [Validacion.md#v04](Validacion.md#v04) |
|  | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Acceso a objetos de otro tenant (BOLA)](Validacion.md#v01) · [Tenant elegido por el cliente](Validacion.md#v02) · [Caché con permisos revocados](Validacion.md#v04)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [OWASP API1:2023 Broken Object Level Authorization](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 · AC-3, AU-3](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Un usuario accede a un objeto de otro tenant cambiando el identificador (BOLA) | Decidir por objeto con la pertenencia real | Decisión por objeto y acción | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | S · Suplantación | El tenant viene en el cuerpo o en un encabezado que controla el cliente | Tomar el tenant del contexto autenticado | Tenant tomado de contexto verificado | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | I · Divulgación de información | Un olvido en el backend expone objetos de otros tenants | Filtro por tenant también en el repositorio | Filtro por tenant en el repositorio | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Un permiso revocado sigue funcionando por caché | Invalidar la caché al revocar | Invalidación de caché al revocar | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar quién accedió a qué objeto de qué tenant | Evento correlacionado por decisión | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
<!-- /atlas:stride -->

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
| Decisión por objeto y acción | `denegar por defecto` | Backend con PDP | [OWASP API Security Top 10 2023](https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/) · API1:2023 Broken Object Level Authorization; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: cumplimiento de acceso | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Tenant tomado de contexto verificado | `contexto autenticado` | Backend con PDP | [OWASP API Security Top 10 2023](https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/) · API1:2023 Broken Object Level Authorization | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Filtro por tenant en el repositorio | `obligatorio` | Repositorio de objetos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: cumplimiento de acceso | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Invalidación de caché al revocar | `inmediata o con vencimiento corto` | Backend con PDP | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Decisión por objeto y acción | `denegar por defecto` | evaluar cada acceso por objeto y acción con la pertenencia real; denegar si no hay regla que permita | Un acceso sin decisión por objeto permite leer los de otros (BOLA). | Evaluar por objeto agrega latencia y reglas por mantener; se compensa con caché invalidable. | V01 |
| Tenant tomado de contexto verificado | `contexto autenticado` | el tenant sale del token o la sesión verificada, nunca del cuerpo, la ruta o un encabezado que controla el cliente | El cliente elige su tenant y lee cualquiera. | Contextos multi-tenant legítimos (administradores) requieren un mecanismo explícito y auditado. | V02 |
| Filtro por tenant en el repositorio | `obligatorio` | toda consulta lleva el filtro por tenant; el rol de base de datos no puede leer sin él | Un olvido en una sola consulta expone todo. | Ralentiza la administración y los informes transversales; se acotan con un rol aparte. | V03 |
| Invalidación de caché al revocar | `inmediata o con vencimiento corto` | al revocar un permiso se invalida la caché de decisiones; el vencimiento máximo está acotado | Un permiso revocado sigue funcionando. | Invalidar con demasiada frecuencia sube la carga sobre el motor de decisiones. | V04 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Backend con PDP | [Decisión, tenant y caché](config.yaml) | [Decisión por objeto y acción](Validacion.md#v01)<br>[Tenant tomado de contexto verificado](Validacion.md#v02)<br>[Invalidación de caché al revocar](Validacion.md#v04) |
| Repositorio de objetos | [Filtro por tenant y rol](config.yaml) | [Filtro por tenant en el repositorio](Validacion.md#v03) |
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

- Motor de decisiones caído: denegar por defecto; no se concede por falta de respuesta.
- Contexto sin tenant: se rechaza; nunca se asume un tenant por defecto.
- Acceso transversal de soporte: rol explícito, con aprobación y registro.
- Registro no disponible: continuar con registro local y reconciliar.

## Riesgo residual y límites

- **Cobertura:** la decisión por objeto debe aplicarse en cada ruta; una ruta olvidada es la brecha típica.
- **Marcos:** OWASP API1:2023 y NIST SP 800-53 contrastados con su texto (OWASP) y con OSCAL 5.2.0 (NIST).
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Inventariar las rutas que reciben identificadores de objetos.
2. Centralizar la decisión de acceso por objeto.
3. Añadir el filtro por tenant en el repositorio y limitar el rol.
4. Definir el acceso transversal de soporte.
5. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [OWASP API1:2023 Broken Object Level Authorization](https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/): contrastado con su texto.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-3 y AU-3. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
