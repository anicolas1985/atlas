# NetworkPolicy default-deny y RBAC por namespace

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Aísla el tráfico entre pods y limita lo que cada identidad puede hacer en cada namespace de Kubernetes; no prescribe una distribución ni un CNI concretos.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-23, citas de Kubernetes (NetworkPolicy, buenas prácticas y referencia de RBAC, auditoría, cuentas de servicio) leídas en kubernetes.io y de NIST SP 800-53 (catálogo OSCAL 5.2.0) contrastadas por un agente (ola 4, tanda 1); sin revisión humana ni revisión independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Aislamiento de red entre namespaces con NetworkPolicy de denegación por defecto y permisos de API acotados con RBAC por namespace |
| Cobertura de la ola 4 | Además del alcance: la cobertura de la denegación en namespaces nuevos, permisos de API acotados con RBAC por namespace (sin comodines, sin cluster-admin para cargas, sin list de secretos, sin verbos de escalada ni grupos privilegiados), quién cambia políticas, roles y etiquetas de namespace, token de cuenta de servicio, auditoría de la API y registro de conexiones descartadas |
| Fuera de alcance | Seguridad de la imagen, políticas de admisión y Pod Security Standards, contenido de los secretos y su rotación, seguridad del nodo y del kubelet, identidad de las cuentas de servicio (04) y el CNI concreto (06 Redes) |

## Aplicabilidad

**Úsalo cuando:** varios equipos o aplicaciones comparten un clúster y un pod comprometido no debe poder hablar con cualquier otro ni un usuario administrar recursos ajenos.

**No lo uses (o adáptalo) cuando:** el clúster es de un único equipo y aplicación sin datos sensibles (aun así conviene un mínimo), o el CNI instalado no aplica NetworkPolicy (la política se ignora en silencio).

## El problema y la idea

<!-- atlas:relato -->
**El problema.** En un clúster compartido, un pod del equipo de marketing es comprometido. Por defecto, todos los pods se hablan entre sí: el atacante llega a la base de datos de pagos. Además, la cuenta de servicio con la que corría tenía permisos de administrador del clúster, y desde ahí lee los secretos de todos los namespaces.

**La idea.** Cada namespace parte de «nada habla con nada» y se abren solo las conexiones necesarias, con nombre. Los permisos de API se dan por namespace y por verbo concreto, sin comodines ni administrador de clúster para cargas de trabajo.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Red: se niega por defecto**

El pod de origen intenta conectarse; el CNI solo permite lo declarado.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph NSA["Namespace de origen<br/>&nbsp;"]
  A(["📦 Pod de origen<br/>otro namespace"])
 end
 subgraph RED["Plano de red<br/>&nbsp;"]
  CNI["🛡️ Aplicación de red (CNI)<br/>NetworkPolicy default-deny"]
  POL[/"📜 Reglas permitidas explícitas"/]
 end
 subgraph NSB["Namespace protegido<br/>&nbsp;"]
  B["⚙️ Pod destino"]
 end
 A -->|"F01 · conexión hacia el pod destino"| CNI
 CNI -->|"F05 · consultar reglas permitidas"| POL
 CNI -->|"F02 · conexión permitida"| B
 style NSA fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style RED fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style NSB fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Pod de origen → Aplicación de red (CNI) | Conexión de red | origen, destino, puerto | 🔒 dato de aplicación | Se deniega lo no declarado: cada namespace parte con una política que selecciona todos los pods y no permite nada. |
| F05 | Aplicación de red (CNI) → Reglas permitidas explícitas | Evaluación de política | selectores, puertos | 🔒 interno | Denegar por defecto |
| F02 | Aplicación de red (CNI) → Pod destino | Conexión permitida | origen, puerto | 🔒 dato de aplicación | Solo si hay una regla |

**2. Control: RBAC por namespace**

El usuario o servicio llama a la API; los permisos valen solo en su namespace.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph NSB["Namespace protegido<br/>&nbsp;"]
  B["⚙️ Pod destino"]
 end
 subgraph CTL["Plano de control<br/>&nbsp;"]
  U(["🧑‍💻 Usuario o cuenta de servicio"])
  API["🔑 API del clúster<br/>autenticación y RBAC"]
  RB[/"📜 Roles por namespace"/]
 end
 U -->|"F03 · petición de API 🔒"| API
 API -->|"F06 · evaluar permisos"| RB
 B -->|"F08 · petición de la carga con su cuenta de servicio 🔒"| API
 style NSB fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style CTL fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F03 | Usuario o cuenta de servicio → API del clúster | Petición autenticada | identidad, verbo, recurso | 🔒 identidad | RBAC por namespace: sin rol no hay acceso; un enlace de clúster solo para administración de plataforma. |
| F06 | API del clúster → Roles por namespace | Evaluación RBAC | rol, namespace | 🔒 interno | Sin rol no hay acceso; los enlaces se revisan y se retiran los que ya no corresponden. |
| F08 | Pod destino → API del clúster | Petición con token de cuenta de servicio | token, verbo, recurso | 🔒 identidad | El token solo existe en pods que llaman a la API; la cuenta de servicio tiene un rol del namespace. |

**3. Se audita**

Toda decisión de la API deja un evento de auditoría.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph RED["Plano de red<br/>&nbsp;"]
  CNI["🛡️ Aplicación de red (CNI)<br/>NetworkPolicy default-deny"]
 end
 subgraph CTL["Plano de control<br/>&nbsp;"]
  API["🔑 API del clúster<br/>autenticación y RBAC"]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("📈 Registro de auditoría")]
 end
 API -.->|"F04 · evento de auditoría"| L
 CNI -.->|"F09 · evento de conexión descartada"| L
 style RED fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style CTL fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#d97706,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F04 | API del clúster → Registro de auditoría | Evento | identidad, verbo, resultado | evento sin secretos | Se registra también la denegación |
| F09 | Aplicación de red (CNI) → Registro de auditoría | Evento de red | origen, destino, puerto, decisión | evento sin secretos | Se registra la conexión descartada, sin el contenido de la conexión. |

**4. Administración: quién cambia las políticas**

La administración de plataforma cambia NetworkPolicy, roles, enlaces y etiquetas; nadie más.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CTL["Plano de control<br/>&nbsp;"]
  ADM(["🧑💻 Administrador de plataforma"])
  API["🔑 API del clúster<br/>autenticación y RBAC"]
 end
 ADM -->|"F07 · crear o cambiar políticas, roles y etiquetas 🔒"| API
 style CTL fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Administrador de plataforma → API del clúster | Petición administrativa | identidad, verbo, recurso, namespace | 🔒 identidad | Solo la administración de plataforma cambia NetworkPolicy, roles, enlaces y etiquetas de namespace; el API impide crear roles con más permisos que los propios salvo con escalate. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación · 🟦 Identidad · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F09 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 actor n_A as 📦 Pod de origen<br/>otro namespace
 participant n_CNI as 🛡️ Aplicación de red (CNI)<br/>NetworkPolicy default-deny
 participant n_POL as 📜 Reglas permitidas explícitas
 participant n_B as ⚙️ Pod destino
 actor n_U as 🧑‍💻 Usuario o cuenta de servicio
 actor n_ADM as 🧑💻 Administrador de plataforma
 participant n_API as 🔑 API del clúster<br/>autenticación y RBAC
 participant n_RB as 📜 Roles por namespace
 participant n_L as 📈 Registro de auditoría
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Red: se niega por defecto
 n_A->>n_CNI: F01 · conexión hacia el pod destino
 n_CNI->>n_POL: F05 · consultar reglas permitidas
 n_CNI->>n_B: F02 · conexión permitida
 end
 rect rgb(236,253,245)
 Note over n_B,n_RB: 2. Control: RBAC por namespace
 n_U->>n_API: F03 · petición de API 🔒
 n_API->>n_RB: F06 · evaluar permisos
 n_B->>n_API: F08 · petición de la carga con su cuenta de servicio 🔒
 end
 rect rgb(255,244,229)
 Note over n_CNI,n_L: 3. Se audita
 n_API-->>n_L: F04 · evento de auditoría
 n_CNI-->>n_L: F09 · evento de conexión descartada
 end
 rect rgb(245,243,255)
 Note over n_ADM,n_API: 4. Administración: quién cambia las políticas
 n_ADM->>n_API: F07 · crear o cambiar políticas, roles y etiquetas 🔒
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una petición

Un pod de `marketing` se compromete. Intenta conectar con la base de datos de `pagos` (F01): el namespace destino parte de «nada habla con nada», el CNI consulta las reglas permitidas (F05) y, como la única regla con nombre admite solo al pod `api` del propio namespace por el puerto 5432, descarta la conexión; ese descarte deja un evento con origen, destino, puerto y decisión, sin el contenido (F09). El mismo pod intenta enviar datos a Internet: la salida también se niega y solo queda abierta la resolución DNS hacia el DNS del clúster. El pod `api` de `pagos`, en cambio, sí llega a la base de datos (F02). Si alguien creara un namespace nuevo, su política de denegación se crea con él, porque sin ninguna política Kubernetes permite todo el tráfico.

El atacante busca entonces la API. El pod comprometido no tiene montado el token de cuenta de servicio porque no lo necesita (F08); el pod `api` sí lo tiene, y su cuenta solo puede leer por nombre el secreto que su rol nombra, en su namespace, sin `list` ni `watch` (F03 y F06). Una petición sin credenciales no recibe nada y nadie pertenece a `system:masters` (F03). Un usuario del equipo no puede borrar la política de denegación ni crear enlaces de rol, ni dar a un rol más permisos de los que tiene, ni suplantar a otra cuenta, ni cambiar las etiquetas de su namespace para entrar por una regla que las lee; esas acciones son de la administración de plataforma (F07), y las reglas seleccionan el namespace por la etiqueta inmutable con su nombre. Cada petición, también la denegada, queda en la auditoría con usuario, namespace, verbo, recurso y decisión, sin valores de secretos ni tokens (F04). Cada tres meses se revisan los enlaces y se retiran los de usuarios ya dados de baja (F06).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Partir de «nada habla con nada»"]
  direction TB
  sp1[" "]:::sep
  c1_1["Denegación por defecto de entrada"]:::ctl
  c1_2["Denegación por defecto de salida"]:::ctl
  c1_3["Cobertura por namespace"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3
 end
 subgraph S2["2 · Abrir solo lo necesario"]
  direction TB
  sp2[" "]:::sep
  c2_1["Reglas explícitas"]:::ctl
  c2_2["Aplicación por el CNI"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Permisos de API por namespace"]
  direction TB
  sp3[" "]:::sep
  c3_1["Ámbito de RBAC por namespace"]:::ctl
  c3_2["Sin administrador de clúster para cargas"]:::ctl
  c3_3["Revisión de enlaces de rol"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
 end
 subgraph S4["4 · Sin comodines ni permisos de más"]
  direction TB
  sp4[" "]:::sep
  c4_1["Sin comodines"]:::ctl
  c4_2["Sin token por defecto"]:::ctl
  c4_3["Sin list ni watch de secretos"]:::ctl
  c4_4["Sin acceso anónimo ni system:masters"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3 ~~~ c4_4
 end
 subgraph S5["5 · Solo la plataforma cambia las reglas"]
  direction TB
  sp5[" "]:::sep
  c5_1["Cambios solo por administración de plataforma"]:::ctl
  c5_2["Sin escalate, bind ni impersonate"]:::ctl
  c5_3["Etiqueta inmutable del namespace"]:::ctl
  sp5 ~~~ c5_1 ~~~ c5_2 ~~~ c5_3
 end
 subgraph S6["6 · Auditar la API y las conexiones"]
  direction TB
  sp6[" "]:::sep
  c6_1["Auditoría de la API"]:::ctl
  c6_2["Sin valores de secretos en la auditoría"]:::ctl
  c6_3["Registro de conexiones descartadas"]:::ctl
  sp6 ~~~ c6_1 ~~~ c6_2 ~~~ c6_3
 end
 S1 --> S2 --> S3 --> S4 --> S5 --> S6
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S5 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S6 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v16" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c6_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c6_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c6_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v17" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Amenazas cubiertas"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Movimiento lateral entre pods"]:::amen
  g1_2["Exfiltración desde un pod"]:::amen
  g1_3["Namespace nuevo sin política"]:::amen
  g1_4["Permisos excesivos de API"]:::amen
  g1_5["Token de cuenta de servicio expuesto"]:::amen
  g1_6["Lectura de todos los secretos con list"]:::amen
  g1_7["Elevación con escalate, bind o impersonate"]:::amen
  g1_8["Etiquetas de namespace que abren acceso"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8
 end
 subgraph G2["Fundamentos (Kubernetes y NIST contrastados con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SC-7"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SC-7(5)"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AC-6(1)"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · AC-6(5)"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · AC-6(7)"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_10["Kubernetes · NetworkPolicy"]:::fund
  g2_11["Kubernetes · buenas prácticas de RBAC"]:::fund
  g2_12["Kubernetes · referencia de RBAC"]:::fund
  g2_13["Kubernetes · auditoría"]:::fund
  g2_14["Kubernetes · cuentas de servicio"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v16" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Partir de «nada habla con nada»** — _¿Qué pasa si un pod nuevo intenta conectar a otro, también en un namespace recién creado?_<br>Si falla: un pod comprometido llega a todo.
- **2 · Abrir solo lo necesario** — _¿Cada conexión permitida tiene una regla con nombre y el CNI la aplica?_<br>Si falla: las reglas amplias reabren el acceso.
- **3 · Permisos de API por namespace** — _¿Qué puede hacer esta identidad y dónde?_<br>Si falla: una cuenta con permisos de clúster lee todos los secretos.
- **4 · Sin comodines ni permisos de más** — _¿Los verbos son concretos, los secretos no se listan y los tokens solo existen si hacen falta?_<br>Si falla: permisos y tokens de sobra.
- **5 · Solo la plataforma cambia las reglas** — _¿Quién puede cambiar políticas, roles y etiquetas de namespace?_<br>Si falla: un equipo debilita la denegación o se concede más permisos.
- **6 · Auditar la API y las conexiones** — _¿Quedan registradas las acciones y los bloqueos sin secretos?_<br>Si falla: no se puede reconstruir qué pasó.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Partir de «nada habla con nada» | Denegación por defecto de entrada | [Validacion.md#v01](Validacion.md#v01) |
|  | Denegación por defecto de salida | [Validacion.md#v02](Validacion.md#v02) |
|  | Cobertura por namespace | [Validacion.md#v16](Validacion.md#v16) |
| 2 · Abrir solo lo necesario | Reglas explícitas | [Validacion.md#v03](Validacion.md#v03) |
|  | Aplicación por el CNI | [Validacion.md#v07](Validacion.md#v07) |
| 3 · Permisos de API por namespace | Ámbito de RBAC por namespace | [Validacion.md#v04](Validacion.md#v04) |
|  | Sin administrador de clúster para cargas | [Validacion.md#v04](Validacion.md#v04) |
|  | Revisión de enlaces de rol | [Validacion.md#v09](Validacion.md#v09) |
| 4 · Sin comodines ni permisos de más | Sin comodines | [Validacion.md#v05](Validacion.md#v05) |
|  | Sin token por defecto | [Validacion.md#v06](Validacion.md#v06) |
|  | Sin list ni watch de secretos | [Validacion.md#v13](Validacion.md#v13) |
|  | Sin acceso anónimo ni system:masters | [Validacion.md#v14](Validacion.md#v14) |
| 5 · Solo la plataforma cambia las reglas | Cambios solo por administración de plataforma | [Validacion.md#v10](Validacion.md#v10) |
|  | Sin escalate, bind ni impersonate | [Validacion.md#v11](Validacion.md#v11) |
|  | Etiqueta inmutable del namespace | [Validacion.md#v12](Validacion.md#v12) |
| 6 · Auditar la API y las conexiones | Auditoría de la API | [Validacion.md#v08](Validacion.md#v08) |
|  | Sin valores de secretos en la auditoría | [Validacion.md#v15](Validacion.md#v15) |
|  | Registro de conexiones descartadas | [Validacion.md#v17](Validacion.md#v17) |

**Amenazas cubiertas:** [Movimiento lateral entre pods](Validacion.md#v01) · [Exfiltración desde un pod](Validacion.md#v02) · [Namespace nuevo sin política](Validacion.md#v16) · [Permisos excesivos de API](Validacion.md#v04) · [Token de cuenta de servicio expuesto](Validacion.md#v06) · [Lectura de todos los secretos con list](Validacion.md#v13) · [Elevación con escalate, bind o impersonate](Validacion.md#v11) · [Etiquetas de namespace que abren acceso](Validacion.md#v12)

**Fundamentos (Kubernetes y NIST contrastados con su texto):** [NIST SP 800-53 Rev.5 · SC-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-7(5)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6(5)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6(7)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [Kubernetes · NetworkPolicy](README.md#estándares-y-fundamentos-técnicos) · [Kubernetes · buenas prácticas de RBAC](README.md#estándares-y-fundamentos-técnicos) · [Kubernetes · referencia de RBAC](README.md#estándares-y-fundamentos-técnicos) · [Kubernetes · auditoría](README.md#estándares-y-fundamentos-técnicos) · [Kubernetes · cuentas de servicio](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Movimiento lateral desde un pod comprometido hacia otro namespace | Denegación por defecto de entrada en el namespace destino; entre namespaces solo con regla explícita | Denegación por defecto de entrada; Entre namespaces: denegar | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | I · Divulgación de información | Un pod comprometido envía datos a Internet o a otro namespace | Denegación por defecto de salida con DNS explícito | Denegación por defecto de salida | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Un namespace sin NetworkPolicy deja pasar todo el tráfico: sin políticas, todo se permite | Cada namespace de carga recibe su política de denegación al crearse | Cobertura de denegación por namespace | [V16](Validacion.md#v16) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Regla demasiado amplia que reabre el acceso (una política que permite todo anula la denegación porque las políticas se suman) | Reglas explícitas con nombre, origen y puerto | Reglas explícitas | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | La política no se aplica porque el CNI no la soporta y el pod alcanza lo que debía estar bloqueado | Verificar que el CNI aplica NetworkPolicy | Aplicación por el CNI | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F03 | E · Elevación de privilegios | Comodines en verbos o recursos: dan también los recursos que se creen después | Verbos y recursos concretos | Comodines en RBAC | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F03 | E · Elevación de privilegios | Un rol con get, list o watch sobre Secrets revela el contenido de todos los secretos del namespace | Roles de carga sin list ni watch sobre Secrets | Lectura de secretos por la API | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F03 | E · Elevación de privilegios | Un enlace al grupo system:unauthenticated o la pertenencia a system:masters da acceso sin pasar por RBAC | Sin enlaces a system:unauthenticated y sin miembros en system:masters | Grupos privilegiados del sistema | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F06 | E · Elevación de privilegios | Enlaces de rol obsoletos: quien cree una cuenta con el nombre de un usuario ya borrado hereda sus permisos | Revisión periódica de enlaces con evidencia y retiro de los huérfanos | Revisión de enlaces de rol | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F04 | R · Repudio | Acciones en la API sin atribución (sin política de auditoría no se registra nada) | Auditoría de la API activada con usuario, namespace, verbo, recurso y decisión, también para las denegaciones | Auditoría de la API | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro de auditoría expone valores de secretos o tokens | Nivel Metadata para Secrets y exclusión de valores de secretos y tokens | Datos excluidos de la auditoría | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F07 | T · Manipulación | Se borra o debilita una NetworkPolicy de denegación o se agrega un enlace de rol sin revisión | Solo la administración de plataforma modifica NetworkPolicy, roles y enlaces | Quién modifica NetworkPolicy y RBAC | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | Quien tiene escalate, bind o impersonate crea roles o enlaces con permisos que no tiene, o actúa como otra cuenta | Sin escalate, bind ni impersonate fuera de la administración de plataforma | Verbos de escalada de privilegios | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F07 | T · Manipulación | Quien puede modificar las etiquetas de un namespace abre acceso por NetworkPolicy no previsto | Reglas con la etiqueta inmutable del nombre del namespace y sin patch de namespaces para roles de namespace | Etiquetas de namespace en las reglas | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F08 | S · Suplantación | Token de cuenta de servicio montado sin necesidad: un pod comprometido lo usa para llamar a la API | No montar el token por defecto | Token de cuenta de servicio por defecto | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F08 | E · Elevación de privilegios | Cuenta de servicio con permisos de administrador del clúster o con un enlace de clúster | Roles por namespace, sin administrador de clúster para cargas | Ámbito de RBAC; Administrador de clúster para cargas | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F09 | R · Repudio | Una conexión descartada no deja rastro: la API de NetworkPolicy no registra eventos de red y depende del CNI | Registro de conexiones del CNI hacia la observabilidad | Registro de conexiones del CNI | [V17](Validacion.md#v17) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) por flujo.** Ocho flujos llevan análisis STRIDE y uno se declara «sin análisis». F01 cruza del namespace de origen, no confiable, al plano de red; F02 decide qué llega al pod destino; F03, F07 y F08 son peticiones de identidad a la API (F07 es administrativa y F08 sale de una carga con su token); F06 evalúa enlaces de rol, es decir, identidad; F04 lleva los eventos de auditoría, que pueden contener secretos, y F09 lleva el rastro de las conexiones hacia la observabilidad.

**Filas que comparten parámetro y filas reasignadas.** «Ámbito de RBAC» y «Administrador de clúster para cargas» (V04) respaldaban la fila de F03; pasaron a F08, porque quien tiene un enlace de clúster es la cuenta de servicio de la carga y la petición sale del pod. Por la misma razón, la fila del token (V06) pasó de F03 a F08. «Reglas explícitas» (V03) y «Aplicación por el CNI» (V07) siguen en F02; la fila de V07 pasó de la categoría S (suplantación) a E (elevación), porque el riesgo es que el pod alcance lo que debía estar bloqueado, no que alguien suplante una identidad. V09 no tenía ninguna fila STRIDE y ahora respalda F06. «Datos excluidos de la auditoría» pasó de V08 a V15 y V08 solo prueba la atribución; V08 ya no cita ese parámetro. V10 a V17 son casos nuevos de amenazas que la fuente describe: V10 a V12 en F07, V13 y V14 en F03, V15 en F04, V16 en F01 y V17 en F09.

### Flujos sin análisis STRIDE

| Flujo | Razón | Riesgo residual |
|---|---|---|
| F05 · Aplicación de red (CNI) → Reglas permitidas explícitas | Ambos extremos están en el plano de red y el flujo no lleva identidades, secretos ni datos de aplicación, solo selectores y puertos. Las políticas se suman y el orden de evaluación no cambia el resultado, así que no hay una decisión de privilegio en este paso. | Que una regla sea demasiado amplia se analiza en F02 (V03) y que el CNI no aplique la política, en F02 (V07). Una política nueva puede tardar en aplicarse, y un pod que arranque antes puede quedar sin protección un tiempo (la página de NetworkPolicy lo describe); no se modela ni se prueba. |

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Pod de origen → Aplicación de red (CNI) | Conexión de red | origen, destino, puerto | 🔒 dato de aplicación | Se deniega lo no declarado: cada namespace parte con una política que selecciona todos los pods y no permite nada. |
| F05 | Aplicación de red (CNI) → Reglas permitidas explícitas | Evaluación de política | selectores, puertos | 🔒 interno | Denegar por defecto |
| F02 | Aplicación de red (CNI) → Pod destino | Conexión permitida | origen, puerto | 🔒 dato de aplicación | Solo si hay una regla |
| F03 | Usuario o cuenta de servicio → API del clúster | Petición autenticada | identidad, verbo, recurso | 🔒 identidad | RBAC por namespace: sin rol no hay acceso; un enlace de clúster solo para administración de plataforma. |
| F06 | API del clúster → Roles por namespace | Evaluación RBAC | rol, namespace | 🔒 interno | Sin rol no hay acceso; los enlaces se revisan y se retiran los que ya no corresponden. |
| F04 | API del clúster → Registro de auditoría | Evento | identidad, verbo, resultado | evento sin secretos | Se registra también la denegación |
| F07 | Administrador de plataforma → API del clúster | Petición administrativa | identidad, verbo, recurso, namespace | 🔒 identidad | Solo la administración de plataforma cambia NetworkPolicy, roles, enlaces y etiquetas de namespace; el API impide crear roles con más permisos que los propios salvo con escalate. |
| F08 | Pod destino → API del clúster | Petición con token de cuenta de servicio | token, verbo, recurso | 🔒 identidad | El token solo existe en pods que llaman a la API; la cuenta de servicio tiene un rol del namespace. |
| F09 | Aplicación de red (CNI) → Registro de auditoría | Evento de red | origen, destino, puerto, decisión | evento sin secretos | Se registra la conexión descartada, sin el contenido de la conexión. |
<!-- /atlas:interfaces -->

Ejemplo sintético de política de red de denegación por defecto (los valores son ficticios):

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-all
  namespace: pagos
spec:
  podSelector: {}
  policyTypes: [Ingress, Egress]
---
# Permiso mínimo para el DNS del clúster (la denegación de salida también bloquea el DNS)
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-dns
  namespace: pagos
spec:
  podSelector: {}
  policyTypes: [Egress]
  egress:
  - to:
    - namespaceSelector:
        matchLabels:
          kubernetes.io/metadata.name: kube-system
      podSelector:
        matchLabels:
          k8s-app: kube-dns
    ports:
    - {protocol: UDP, port: 53}
---
# Regla con nombre: un solo elemento from con namespaceSelector y podSelector juntos
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-api-to-db
  namespace: pagos
spec:
  podSelector:
    matchLabels: {role: db}
  policyTypes: [Ingress]
  ingress:
  - from:
    - namespaceSelector:
        matchLabels:
          kubernetes.io/metadata.name: pagos
      podSelector:
        matchLabels: {role: api}
    ports:
    - {protocol: TCP, port: 5432}
```

En una regla `from`, un `namespaceSelector` y un `podSelector` dentro del mismo elemento seleccionan pods concretos en namespaces concretos; en dos elementos separados admiten cualquier pod de esos namespaces y además los pods locales con esa etiqueta (V03).

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Aplicación por el CNI | `verificada` | Plano de red (CNI) | [Kubernetes · NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/) · Las políticas de red las implementa el complemento de red; hay que usar una solución de red que soporte NetworkPolicy, y crear el recurso sin un controlador que lo implemente no tiene ningún efecto (contrastada con la fuente, leída en kubernetes.io el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Denegación por defecto de entrada | `activa` | Plano de red (CNI) | [Kubernetes · NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/) · Un pod queda aislado para la entrada cuando alguna NetworkPolicy lo selecciona e incluye Ingress; una política con podSelector vacío y sin reglas de entrada aísla todos los pods del namespace. Si no hay políticas en un namespace, se permite todo el tráfico (contrastada con la fuente, leída en kubernetes.io el 2026-12-23); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7(5): denegar el tráfico de red por defecto y permitirlo por excepción; la guía lo aplica al tráfico de entrada y de salida (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7: monitorear y controlar las comunicaciones en las interfaces administradas externas y en las internas clave del sistema. Cobertura parcial: no habla de pods ni de namespaces (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Denegación por defecto de salida | `activa, con DNS explícito` | Plano de red (CNI) | [Kubernetes · NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/) · Una política con podSelector vacío y policyTypes Egress sin reglas niega toda la salida del namespace; esa denegación también bloquea el DNS, y quien lo necesite debe agregar otra política que permita la salida al DNS del clúster (contrastada con la fuente, leída en kubernetes.io el 2026-12-23); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7(5): denegar el tráfico de red por defecto y permitirlo por excepción; la guía lo aplica al tráfico de entrada y de salida (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Entre namespaces: denegar | `denegar` | Plano de red (CNI) | [Kubernetes · NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/) · Para que una conexión entre dos pods sea posible, la salida del pod de origen y la entrada del pod de destino deben permitirla; un namespaceSelector en una regla permite todos los pods de los namespaces que selecciona. Cobertura parcial: la fuente no fija un valor por defecto entre namespaces, que aquí sale de la denegación de entrada del namespace destino (contrastada con la fuente, leída en kubernetes.io el 2026-12-23); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7(5): denegar el tráfico de red por defecto y permitirlo por excepción (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Reglas explícitas | `con nombre, origen y puerto` | Plano de red (CNI) | [Kubernetes · NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/) · Las políticas no entran en conflicto, se suman, y el orden de evaluación no cambia el resultado: una política que permite todo anula la denegación de las demás. Un elemento from con namespaceSelector y podSelector juntos selecciona pods concretos en namespaces concretos; si van como dos elementos, se permite cualquier pod de esos namespaces y además los pods locales con esa etiqueta. Cobertura parcial: el nombre y el dueño de cada regla son criterio del patrón (contrastada con la fuente, leída en kubernetes.io el 2026-12-23); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7(5): permitir el tráfico por excepción (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Ámbito de RBAC | `por namespace` | RBAC | [Kubernetes · buenas prácticas de RBAC](https://kubernetes.io/docs/concepts/security/rbac-good-practices/) · Asignar los permisos en el nivel de namespace cuando sea posible, usando RoleBinding y no ClusterRoleBinding para dar derechos solo dentro de un namespace (contrastada con la fuente, leída en kubernetes.io el 2026-12-23); [Kubernetes · referencia de RBAC](https://kubernetes.io/docs/reference/access-authn-authz/rbac/) · Un Role fija permisos dentro de un namespace concreto, un ClusterRole no pertenece a ningún namespace, y los permisos son solo aditivos (no hay reglas de denegación) (contrastada con la fuente, leída en kubernetes.io el 2026-12-23); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el principio de mínimo privilegio, permitiendo solo los accesos autorizados que las tareas necesitan, también para los procesos que actúan por los usuarios (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Administrador de clúster para cargas | `prohibido` | RBAC | [Kubernetes · buenas prácticas de RBAC](https://kubernetes.io/docs/concepts/security/rbac-good-practices/) · Los administradores no deberían usar cuentas cluster-admin salvo donde haga falta, y a los pods no se les deberían asignar cuentas de servicio con permisos poderosos. Cobertura parcial: la primera frase habla de administradores; la prohibición total para cargas es criterio del patrón (contrastada con la fuente, leída en kubernetes.io el 2026-12-23); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6(5): restringir las cuentas privilegiadas del sistema a las personas o roles que defina la organización. Cobertura parcial: no habla de cargas de trabajo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Comodines en RBAC | `prohibidos` | RBAC | [Kubernetes · buenas prácticas de RBAC](https://kubernetes.io/docs/concepts/security/rbac-good-practices/) · Evitar los permisos con comodín cuando se pueda, en especial sobre todos los recursos: dan derechos sobre los tipos de objeto que existen y sobre los que se creen después (contrastada con la fuente, leída en kubernetes.io el 2026-12-23); [Kubernetes · referencia de RBAC](https://kubernetes.io/docs/reference/access-authn-authz/rbac/) · Un comodín en recursos o verbos puede otorgar acceso excesivo a recursos sensibles: si se agrega un tipo de recurso, un subrecurso o un verbo nuevo, la entrada con comodín lo concede sola. Pide mínimo privilegio con recursos y verbos concretos (contrastada con la fuente, leída en kubernetes.io el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Token de cuenta de servicio por defecto | `no montado` | RBAC | [Kubernetes · buenas prácticas de RBAC](https://kubernetes.io/docs/concepts/security/rbac-good-practices/) · Evitar el montaje automático por defecto de los tokens de cuenta de servicio con automountServiceAccountToken en false; el valor del pod sobrescribe el de la cuenta de servicio y las cargas que lo necesiten pueden seguir montándolo (contrastada con la fuente, leída en kubernetes.io el 2026-12-23); [Kubernetes · cuentas de servicio](https://kubernetes.io/docs/tasks/configure-pod-container/configure-service-account/) · Un pod que no especifica cuenta de servicio recibe la cuenta default del namespace y sus credenciales de API se montan solas; se puede evitar con automountServiceAccountToken en false en la cuenta de servicio o en el pod, y si ambos lo fijan manda el del pod (contrastada con la fuente, leída en kubernetes.io el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Revisión de enlaces de rol | `cada 90 días` | RBAC | [Kubernetes · buenas prácticas de RBAC](https://kubernetes.io/docs/concepts/security/rbac-good-practices/) · Es vital revisar periódicamente la configuración de RBAC para encontrar entradas redundantes y escaladas de privilegio posibles; quien cree una cuenta con el nombre de un usuario borrado hereda sus derechos. Cobertura parcial: la fuente no fija una periodicidad (contrastada con la fuente, leída en kubernetes.io el 2026-12-23); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6(7): revisar los privilegios asignados con la periodicidad que defina la organización para validar que siguen haciendo falta, y reasignarlos o retirarlos si hace falta. Cobertura parcial: los 90 días son un valor de laboratorio (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Auditoría de la API | `activada` | Auditoría de la API | [Kubernetes · auditoría](https://kubernetes.io/docs/tasks/debug/debug-cluster/audit/) · La auditoría de Kubernetes deja un registro cronológico de las acciones de usuarios, aplicaciones y plano de control; si no se pasa un archivo de política al kube-apiserver no se registra ningún evento. El nivel Metadata registra usuario, hora, recurso y verbo, entre otros datos (contrastada con la fuente, leída en kubernetes.io el 2026-12-23); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: asegurar que los registros de auditoría establezcan qué ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría para los tipos de evento definidos, con el contenido que fija AU-3 (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Datos excluidos de la auditoría | `valores de secretos y tokens` | Auditoría de la API | [Kubernetes · auditoría](https://kubernetes.io/docs/tasks/debug/debug-cluster/audit/) · Los niveles Request y RequestResponse incluyen el cuerpo de la petición y de la respuesta, y el nivel Metadata no; la política de ejemplo registra los cambios de secrets y configmaps solo con nivel Metadata. Cobertura parcial: la fuente no dice que se deban excluir los valores, es criterio del patrón (contrastada con la fuente, leída en kubernetes.io el 2026-12-23); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: asegurar que los registros de auditoría establezcan qué ocurrió, cuándo, dónde, la fuente, el resultado y la identidad. Cobertura parcial: dice qué debe contener un registro, no qué excluir (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V15 |
| Cobertura de denegación por namespace | `todos los namespaces de carga` | Plano de red (CNI) | [Kubernetes · NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/) · Si no hay políticas en un namespace, se permite todo el tráfico de entrada y de salida de sus pods; la API de NetworkPolicy no ofrece políticas por defecto que se apliquen a todos los namespaces (algunas distribuciones y proyectos de terceros sí) (contrastada con la fuente, leída en kubernetes.io el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V16 |
| Quién modifica NetworkPolicy y RBAC | `solo administración de plataforma` | RBAC | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6(1): autorizar el acceso a las funciones de seguridad y a la información relevante para la seguridad solo al personal o roles que defina la organización; la guía incluye configurar las autorizaciones de acceso (permisos y privilegios). Cobertura parcial: no habla de NetworkPolicy (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [Kubernetes · buenas prácticas de RBAC](https://kubernetes.io/docs/concepts/security/rbac-good-practices/) · Quien puede crear cargas en un namespace obtiene implícitamente acceso a otros recursos de ese namespace, y los límites dentro de un namespace deben considerarse débiles. Cobertura parcial: no dice quién debe poder editar NetworkPolicy ni roles (contrastada con la fuente, leída en kubernetes.io el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Verbos de escalada de privilegios | `no concedidos fuera de la administración de plataforma` | RBAC | [Kubernetes · buenas prácticas de RBAC](https://kubernetes.io/docs/concepts/security/rbac-good-practices/) · Los verbos escalate y bind permiten saltarse las protecciones del RBAC contra la escalada, y impersonate permite obtener los derechos de otros usuarios; hay que tener cuidado al concederlos (contrastada con la fuente, leída en kubernetes.io el 2026-12-23); [Kubernetes · referencia de RBAC](https://kubernetes.io/docs/reference/access-authn-authz/rbac/) · Solo se puede crear o actualizar un rol si ya se tienen todos los permisos que contiene o si se tiene el permiso explícito del verbo escalate sobre roles o clusterroles; la protección se aplica en la API aunque no se use el autorizador RBAC (contrastada con la fuente, leída en kubernetes.io el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
| Etiquetas de namespace en las reglas | `etiqueta inmutable del nombre y sin patch de namespaces` | Plano de red (CNI) | [Kubernetes · buenas prácticas de RBAC](https://kubernetes.io/docs/concepts/security/rbac-good-practices/) · Quien puede hacer patch de objetos Namespace puede cambiar sus etiquetas; donde se usa NetworkPolicy, puede poner etiquetas que den acceso indirecto a servicios que la administración no quería permitir (contrastada con la fuente, leída en kubernetes.io el 2026-12-23); [Kubernetes · NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/) · No se puede indicar el nombre de un namespace directamente en una NetworkPolicy, solo seleccionarlo por etiquetas; el plano de control pone en todos los namespaces la etiqueta inmutable kubernetes.io/metadata.name con el nombre, que sirve para apuntar a un namespace concreto (contrastada con la fuente, leída en kubernetes.io el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
| Lectura de secretos por la API | `get por nombre; sin list ni watch` | RBAC | [Kubernetes · buenas prácticas de RBAC](https://kubernetes.io/docs/concepts/security/rbac-good-practices/) · Permitir get sobre Secrets deja leer su contenido, y list y watch también lo revelan: una respuesta de list incluye el contenido de todos los Secrets (contrastada con la fuente, leída en kubernetes.io el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V13 |
| Grupos privilegiados del sistema | `sin enlaces a system:unauthenticated ni miembros en system:masters` | RBAC | [Kubernetes · buenas prácticas de RBAC](https://kubernetes.io/docs/concepts/security/rbac-good-practices/) · Revisar los enlaces del grupo system:unauthenticated y retirarlos cuando se pueda, porque dan acceso a cualquiera que alcance el servidor de la API por red. Evitar agregar usuarios a system:masters: sus miembros saltan todas las comprobaciones de RBAC, tienen acceso de superusuario y ese acceso no se revoca quitando enlaces (contrastada con la fuente, leída en kubernetes.io el 2026-12-23); [Kubernetes · referencia de RBAC](https://kubernetes.io/docs/reference/access-authn-authz/rbac/) · El enlace de ClusterRole cluster-admin al grupo system:masters da acceso de superusuario sobre cualquier recurso. Cobertura parcial: la referencia describe los grupos y roles por defecto, no pide retirarlos (contrastada con la fuente, leída en kubernetes.io el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V14 |
| Registro de conexiones del CNI | `activo, si el CNI lo ofrece` | Plano de red (CNI) | [Kubernetes · NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/) · La API de NetworkPolicy no incluye la capacidad de registrar eventos de seguridad de red, como las conexiones bloqueadas o aceptadas. Cobertura parcial: la fuente solo establece la ausencia en la API; que el CNI lo ofrezca depende de cada complemento (contrastada con la fuente, leída en kubernetes.io el 2026-12-23); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría para los tipos de evento definidos, con el contenido que fija AU-3. Cobertura parcial: que una conexión descartada sea un tipo de evento a registrar es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V17 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Las páginas de Kubernetes se leyeron completas en kubernetes.io el 2026-12-23: NetworkPolicy, buenas prácticas de RBAC, referencia de RBAC, auditoría y configuración de cuentas de servicio (esta última solo en las secciones de montaje del token y de la cuenta por defecto). Los controles NIST se contrastaron con el catálogo OSCAL 5.2.0. Donde la fuente dice «cuando sea posible» o «no deberían», el parámetro lo endurece y la tabla lo anota.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Aplicación por el CNI | La página de NetworkPolicy dice que las políticas las implementa el complemento de red y que crear el recurso sin un controlador que lo implemente no tiene efecto. Falta qué CNI lo cumple: es de 06 Redes |
| Denegación por defecto de entrada | La página muestra la política con `podSelector` vacío que aísla todos los pods y avisa de que sin políticas se permite todo; SC-7(5) pide denegar por defecto y permitir por excepción, en entrada y salida. SC-7 solo en parte (no habla de pods) |
| Denegación por defecto de salida | La misma página: la denegación de salida bloquea también el DNS y hay que abrirlo con otra política. SC-7(5) |
| Entre namespaces: denegar | **Parcial.** Para que una conexión exista deben permitirla la salida del origen y la entrada del destino; un `namespaceSelector` solo abre todos los pods de esos namespaces. La fuente no fija un valor «entre namespaces»: sale de la denegación de entrada del destino |
| Reglas explícitas | **Parcial.** Las políticas se suman, una que permite todo anula la denegación y el elemento `from` con los dos selectores juntos difiere del de dos elementos. El nombre y el dueño de cada regla son criterio del patrón |
| Ámbito de RBAC | Las buenas prácticas piden asignar permisos por namespace con RoleBinding y no ClusterRoleBinding; la referencia dice que un Role vale en un namespace y que los permisos solo se suman. AC-6 (mínimo privilegio) y AC-3 |
| Administrador de clúster para cargas | **Parcial.** La fuente pide no usar cuentas cluster-admin salvo donde haga falta y no dar a los pods cuentas con permisos poderosos, con «idealmente»; AC-6(5) restringe las cuentas privilegiadas a roles definidos. La prohibición total para cargas es criterio del patrón |
| Comodines en RBAC | Las buenas prácticas piden evitar comodines cuando se pueda y la referencia avisa de que un comodín concede recursos y verbos futuros. El patrón los prohíbe salvo excepción documentada, más estricto que «cuando sea posible» |
| Token de cuenta de servicio por defecto | Las buenas prácticas piden evitar el montaje automático con `automountServiceAccountToken: false`; la página de cuentas de servicio dice que el valor del pod manda sobre el de la cuenta |
| Revisión de enlaces de rol | **Hipótesis (valor).** **Parcial.** La fuente pide revisar periódicamente RBAC y advierte que una cuenta con el nombre de un usuario borrado hereda sus derechos; AC-6(7) pide revisar los privilegios con la periodicidad que defina la organización. Los 90 días son hipótesis de laboratorio |
| Auditoría de la API | La página de auditoría dice que sin archivo de política no se registra ningún evento y describe el nivel Metadata; AU-3 y AU-12 dicen qué debe contener un registro |
| Datos excluidos de la auditoría | **Parcial.** Request y RequestResponse incluyen cuerpos y Metadata no, y el ejemplo de la página audita Secrets con Metadata. «Nunca registrar valores» es criterio del patrón; AU-3 dice qué incluir, no qué excluir |
| Cobertura de denegación por namespace | La página dice que sin políticas en un namespace se permite todo y que la API no tiene políticas por defecto para todos los namespaces. Que una plantilla o automatización cree la política con el namespace es criterio del patrón |
| Quién modifica NetworkPolicy y RBAC | **Parcial.** AC-6(1) pide autorizar las funciones de seguridad (incluida la configuración de permisos) solo a roles definidos; las buenas prácticas dicen que los límites dentro de un namespace son débiles. Ninguna fuente nombra NetworkPolicy |
| Verbos de escalada de privilegios | Las buenas prácticas describen `escalate`, `bind` e `impersonate`; la referencia dice que solo se puede crear un rol con permisos que ya se tienen o con `escalate`, aunque no se use el autorizador RBAC |
| Etiquetas de namespace en las reglas | Las buenas prácticas avisan de que `patch` sobre Namespace permite cambiar etiquetas que abren acceso por NetworkPolicy; la página de NetworkPolicy dice que no se puede nombrar un namespace en una política y que `kubernetes.io/metadata.name` es una etiqueta inmutable puesta por el plano de control |
| Lectura de secretos por la API | Las buenas prácticas dicen que `list` y `watch` sobre Secrets revelan su contenido igual que `get` |
| Grupos privilegiados del sistema | Las buenas prácticas piden revisar y retirar los enlaces de `system:unauthenticated` y evitar `system:masters`, que salta RBAC y no se revoca quitando enlaces. La referencia lo describe; no pide retirarlo |
| Registro de conexiones del CNI | **Parcial.** La página dice que la API de NetworkPolicy no puede registrar eventos de red; que el CNI lo ofrezca y que sea un tipo de evento a registrar (AU-12) es criterio del patrón |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Aplicación por el CNI | `verificada` | comprobar que el CNI instalado aplica NetworkPolicy antes de confiar en ella | La política se acepta pero no se aplica, con una falsa sensación de seguridad. | Puede obligar a cambiar de CNI. | V07 |
| Denegación por defecto de entrada | `activa` | cada namespace parte con una política que niega toda entrada | Todo pod habla con todo pod. | Aplicaciones existentes fallan hasta abrir sus reglas; observar antes de bloquear. | V01 |
| Denegación por defecto de salida | `activa, con DNS explícito` | negar la salida por defecto y permitir DNS y los destinos necesarios | Un pod comprometido envía datos a cualquier destino. | Olvidar DNS rompe la resolución de nombres de toda la aplicación. | V02 |
| Entre namespaces: denegar | `denegar` | ninguna conexión entre namespaces sin regla explícita | Un namespace comprometido alcanza a todos. | Más reglas que mantener para servicios compartidos. | V01 |
| Reglas explícitas | `con nombre, origen y puerto` | cada regla indica quién habla con quién y por qué puerto, con un dueño | Reglas amplias reabren el acceso. | Muchas reglas pequeñas son difíciles de mantener. | V03 |
| Ámbito de RBAC | `por namespace` | roles y enlaces por namespace; los permisos de clúster, solo para administración de plataforma | Una cuenta comprometida opera sobre todo el clúster. | Más roles que administrar. | V04 |
| Administrador de clúster para cargas | `prohibido` | ninguna carga de trabajo usa cluster-admin | Un pod comprometido controla el clúster. | Algunos operadores legítimos necesitan permisos amplios: documentarlos como excepción, sin enlaces de clúster para el resto de las cargas. | V04 |
| Comodines en RBAC | `prohibidos` | verbos y recursos concretos; sin «*». La fuente pide evitar el comodín cuando se pueda; el patrón lo prohíbe y admite una excepción documentada | Se otorgan permisos futuros no previstos. | Mantener listas explícitas exige revisar al agregar recursos. | V05 |
| Token de cuenta de servicio por defecto | `no montado` | no montar el token en pods que no llaman a la API | Un pod comprometido usa el token para llamar a la API. | Hay que activar el montaje a propósito donde se necesite. | V06 |
| Revisión de enlaces de rol | `cada 90 días` | revisión periódica con evidencia, retirando los enlaces huérfanos; el período de 90 días es hipótesis de laboratorio (la fuente no fija uno) | Los permisos se acumulan sin que nadie los revise. | Revisiones muy frecuentes se vuelven rutina sin análisis. | V09 |
| Auditoría de la API | `activada` | política de auditoría activa en el kube-apiserver; registrar usuario, namespace, verbo, recurso y decisión, también de las denegaciones | No se puede reconstruir quién hizo qué. | Volumen de registros y costo de almacenamiento. | V08 |
| Datos excluidos de la auditoría | `valores de secretos y tokens` | nunca registrar valores de secretos ni tokens | El registro expone secretos del clúster. | Menos detalle forense: se compensa con usuario, verbo y recurso. | V15 |
| Cobertura de denegación por namespace | `todos los namespaces de carga` | cada namespace de carga recibe su política de denegación al crearse (plantilla o automatización), y se comprueba en una lista | Un namespace nuevo queda abierto hasta que alguien recuerde crear la política. | Hay que mantener la plantilla; un namespace de infraestructura puede necesitar otra política. | V16 |
| Quién modifica NetworkPolicy y RBAC | `solo administración de plataforma` | los roles de los equipos de aplicación no incluyen create, update, patch ni delete sobre networkpolicies, roles ni enlaces; los cambios pasan por la administración de plataforma con revisión | Un equipo borra la política de denegación de su namespace para destrabar una conexión y nadie lo nota. | Los equipos dependen de la administración de plataforma para abrir una regla; el cuello de botella empuja a pedir permisos amplios. | V10 |
| Verbos de escalada de privilegios | `no concedidos fuera de la administración de plataforma` | ningún rol de equipo ni de carga incluye escalate, bind ni impersonate | Un usuario con un rol de edición se concede cluster-admin o actúa como otra cuenta. | Los operadores que gestionan roles deben pedir una excepción documentada. | V11 |
| Etiquetas de namespace en las reglas | `etiqueta inmutable del nombre y sin patch de namespaces` | las reglas usan kubernetes.io/metadata.name y ningún rol de namespace tiene patch sobre namespaces | Quien etiqueta su propio namespace con el valor que una regla espera se abre el acceso a otro namespace. | Menos flexibilidad: agrupar varios namespaces con una etiqueta propia exige proteger ese etiquetado. | V12 |
| Lectura de secretos por la API | `get por nombre; sin list ni watch` | los roles de carga leen solo los secretos que nombran (get con resourceNames) y no tienen list ni watch sobre Secrets | Una cuenta comprometida lista todos los secretos del namespace con un solo comando. | Hay que nombrar cada secreto en el rol y actualizar el rol al agregar uno. | V13 |
| Grupos privilegiados del sistema | `sin enlaces a system:unauthenticated ni miembros en system:masters` | revisar y retirar los enlaces a system:unauthenticated que no sean los del sistema y no incluir personas ni cargas en system:masters | Una petición sin credenciales lee recursos, o una cuenta del grupo system:masters no se puede limitar con RBAC. | Algunos enlaces por defecto de la plataforma son necesarios: no se modifican los de prefijo system:. | V14 |
| Registro de conexiones del CNI | `activo, si el CNI lo ofrece` | habilitar el registro de conexiones descartadas del CNI elegido, con origen, destino, puerto y decisión, sin contenido de la conexión | Un bloqueo o una conexión inesperada no deja rastro para la investigación y V01 y V02 no tienen evidencia. | Volumen de registros alto en clústeres con mucho tráfico denegado. | V17 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Plano de red (CNI) | [NetworkPolicy de cada namespace](config.yaml) | [Conexión entre namespaces](Validacion.md#v01)<br>[Salida a Internet](Validacion.md#v02)<br>[Regla demasiado amplia](Validacion.md#v03)<br>[El CNI aplica la política](Validacion.md#v07)<br>[Namespace nuevo sin política](Validacion.md#v16)<br>[Etiquetas de namespace](Validacion.md#v12)<br>[Registro de conexiones del CNI](Validacion.md#v17) |
| RBAC | [Roles y enlaces por namespace](config.yaml) | [Administrador de clúster](Validacion.md#v04)<br>[Comodines](Validacion.md#v05)<br>[Token por defecto](Validacion.md#v06)<br>[Quién cambia las políticas y los roles](Validacion.md#v10)<br>[Verbos de escalada](Validacion.md#v11)<br>[Lectura de secretos](Validacion.md#v13)<br>[Grupos privilegiados del sistema](Validacion.md#v14)<br>[Revisión de enlaces de rol](Validacion.md#v09) |
| Auditoría de la API | [Campos y exclusiones](config.yaml) | [Auditoría sin secretos](Validacion.md#v08)<br>[Valores de secretos fuera de la auditoría](Validacion.md#v15) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado. El script define las verificaciones de las reglas, de parámetro a caso y de coherencia; se prevé que cada copia con un valor relajado, una por regla, haga fallar una regla. |
| [`pruebas/test_k8s_simulado.py`](pruebas/test_k8s_simulado.py) | Escrito a mano, no generado. Levanta un CNI y un API del clúster simulados en 127.0.0.1 que leen `config.yaml`: el CNI implementa en pocas líneas la semántica de NetworkPolicy que describe kubernetes.io y el API un RBAC aditivo con escalada de roles, etiqueta inmutable, auditoría con niveles y token por cuenta de servicio. Namespaces, pods, usuarios, tokens y el secreto son inventados y el reloj es un número de días que la prueba mueve. Comprueba por HTTP el criterio de V01 a V17; cada prueba exige que las variantes defectuosas (denegación apagada, cobertura manual, regla que permite todo, comodín, cluster-admin, enlace de clúster, token montado, escalate, patch de namespaces, list de secretos, enlace anónimo, system:masters, auditoría apagada o con campos de menos, exclusión de secretos quitada, nivel RequestResponse, registro de conexiones apagado) incumplan el criterio del caso. | Propuesto, sintético, no ejecutado. Es un modelo de comportamiento, no un kube-apiserver ni un CNI. |

Casos que siguen en parte manuales contra un entorno real (modo «Parcial»): el CNI real y su registro de flujos (V01, V02, V07, V16 y V17), el kube-apiserver real con su política y backend de auditoría (V08 y V15), el kubelet que monta el token (V06), los enlaces y roles reales y su revisión (V04, V05, V09, V13 y V14) y los permisos reales de los equipos (V10, V11 y V12). No se ejecutó nada contra un clúster.


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_k8s_simulado.py -v   # offline, simulador en 127.0.0.1

```

## Operación y escenarios de fallo

- Cambio de una aplicación que necesita hablar con otra: se agrega una regla explícita con revisión; no se relaja la denegación por defecto.
- CNI sin soporte de NetworkPolicy: las políticas se aceptan pero no se aplican; comprobar el soporte del CNI antes de confiar en ellas.
- Permisos excesivos descubiertos: se reducen por namespace y verbo; revisar los enlaces de rol periódicamente.
- Pérdida del registro de auditoría de la API: sin él no se puede reconstruir quién hizo qué.
- Namespace nuevo: se crea con su política de denegación; un namespace sin ninguna política permite todo el tráfico.
- Cambio de política o de rol pedido por un equipo: lo hace la administración de plataforma con revisión; el equipo no recibe `create`, `update`, `patch` ni `delete` sobre políticas, roles ni enlaces.
- Conexión bloqueada sin rastro: si el CNI no registra los descartes, V01 y V02 quedan sin evidencia; se anota la brecha o se cambia de CNI.

## Riesgo residual y límites

- **Dependencia del CNI (06 Redes):** una NetworkPolicy solo actúa si el CNI la aplica; es una condición del patrón, no algo que el patrón garantice. Qué CNI la aplica, con qué protocolos y si registra los descartes se decide en 06.
- **Identidad de las cuentas de servicio (04):** cómo se emite, rota y federa la identidad de las cuentas de servicio y los tokens de vigencia limitada no se modela aquí; el patrón solo decide si el token se monta y qué permisos tiene la cuenta.
- **Alcance:** cubre red entre pods y RBAC; no cubre imágenes, admisión de pods, secretos del clúster ni el nodo. Quien puede crear pods en un namespace obtiene acceso implícito a otros recursos de ese namespace y puede usar cualquier cuenta de servicio de él, y los privilegios de un pod se limitan con los Pod Security Standards (Baseline o Restricted) y su admisión; eso no se modela ni se prueba.
- **Límites de NetworkPolicy que la página documenta:** el tráfico hacia y desde el nodo siempre se permite y un pod no puede bloquear el acceso a sí mismo; el comportamiento para pods con `hostNetwork` queda indefinido; para protocolos distintos de TCP, UDP y SCTP, como ICMP, queda indefinido; cuando cambia el conjunto de políticas de una conexión ya establecida, que se cierre o no depende de la implementación; un pod que arranca antes de que el complemento procese la política puede iniciar sin protección; la API no puede forzar tráfico por una puerta común, ni TLS, ni registrar eventos de red, ni aplicar políticas por defecto a todos los namespaces. Ninguno de estos límites se prueba.
- **DNS permitido:** la salida al DNS del clúster queda abierta por diseño; el patrón no inspecciona ni limita lo que se envía por DNS. OSA SP-017 lista la salida de datos por túneles de DNS (T-NZ-007), que este patrón no modela.
- **Comparación con el RBAC de Kubernetes:** los permisos solo se suman, no hay reglas de denegación; el patrón no puede compensar un permiso concedido con una denegación.
- **Otros privilegios de escalada que las buenas prácticas listan** y que el patrón no parametriza: crear PersistentVolumes con `hostPath`, el subrecurso `nodes/proxy`, las solicitudes de certificados, `serviceaccounts/token`, los webhooks de admisión y la denegación de servicio por creación de objetos. Solo se parametrizan `escalate`, `bind`, `impersonate`, la lectura de secretos, `patch` de namespaces y los grupos del sistema.
- **Integridad del registro de auditoría:** el patrón fija campos y exclusiones, pero no que el registro sea de solo agregado ni que no se pierdan eventos (la página describe que, en modo por lotes, un desborde descarta eventos); no se cita AU-9 ni se inventa una amenaza sobre eso.
- **Valores:** 90 días es una hipótesis de laboratorio; ninguna prueba se ejecutó contra un clúster real y el simulador es un modelo.
- **Supuestos:** los namespaces corresponden a límites de confianza reales y la API del clúster tiene auditoría activada. Los límites dentro de un namespace se consideran débiles.
- **CIS Kubernetes Benchmark:** no se leyó; no respalda ningún parámetro.
- **OSA:** SP-017 (Secure Network Zone Module), SP-037 (Privileged User Management) y SP-011 (Cloud Computing) se leyeron; las correspondencias están en «Estándares y fundamentos técnicos» y son parciales.
- **Parámetros compartidos con otros patrones:** «Auditoría de la API» y «Datos excluidos de la auditoría» se parecen a los de otros patrones; aquí cada uno tiene su amenaza, su flujo y su caso.
- **`Baseline.md` y `contrato.json`:** son el material original; `contrato.json` numera sus flujos y pruebas con otro criterio que `arquitectura.json` y `casos.json`. No se alinearon para no romper sus enlaces e IDs.

## Adopción

1. Verificar que el CNI aplica NetworkPolicy y registra los descartes en un clúster de pruebas.
2. Mapear qué aplicaciones se hablan (observación del tráfico) antes de bloquear.
3. Aplicar denegación por defecto de entrada y salida en un namespace piloto y abrir lo necesario, con el DNS y reglas con nombre que lleven `namespaceSelector` y `podSelector` juntos; seleccionar el namespace por `kubernetes.io/metadata.name`.
4. Crear la política de denegación como parte de la plantilla de cada namespace nuevo.
5. Revisar los roles: eliminar comodines, administrador de clúster para cargas, `list` y `watch` sobre Secrets y los verbos `escalate`, `bind` e `impersonate`; retirar los enlaces a `system:unauthenticated` que no sean del sistema.
6. Reservar a la administración de plataforma los cambios de NetworkPolicy, roles, enlaces y etiquetas de namespace.
7. Desactivar el montaje por defecto del token y activarlo solo en los pods que llaman a la API.
8. Activar la auditoría de la API con nivel Metadata para Secrets y definir los ocho campos del evento.
9. Extender namespace por namespace y fijar la revisión de enlaces.
10. Ejecutar los casos de `Validacion.md` en un clúster de laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [Kubernetes · NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/): requisito de un CNI que la aplique, aislamiento por pod, políticas por defecto de denegación, selectores, protocolos y límites. Leída completa el 2026-12-23.
- [Kubernetes · buenas prácticas de RBAC](https://kubernetes.io/docs/concepts/security/rbac-good-practices/): mínimo privilegio, comodines, cluster-admin, system:masters, system:unauthenticated, montaje del token, revisión periódica y privilegios de escalada. Leída completa el 2026-12-23.
- [Kubernetes · referencia de RBAC](https://kubernetes.io/docs/reference/access-authn-authz/rbac/): Role y ClusterRole, enlaces, comodines, prevención de la escalada y roles por defecto. Leída el 2026-12-23 (las secciones usadas por los parámetros).
- [Kubernetes · auditoría](https://kubernetes.io/docs/tasks/debug/debug-cluster/audit/): política, niveles y backends. Leída completa el 2026-12-23.
- [Kubernetes · cuentas de servicio](https://kubernetes.io/docs/tasks/configure-pod-container/configure-service-account/): cuenta por defecto y exclusión del montaje de credenciales. Leída en la parte del montaje el 2026-12-23.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-7, SC-7(5), AC-3, AC-6, AC-6(1), AC-6(5), AC-6(7), AU-3 y AU-12. Texto y guía contrastados con el catálogo OSCAL 5.2.0.
- [OSA SP-017 Secure Network Zone Module](../../../../osa/patterns/sp-017.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-017/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)), [OSA SP-037 Privileged User Management](../../../../osa/patterns/sp-037.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-037/)) y [OSA SP-011 Cloud Computing Pattern](../../../../osa/patterns/sp-011.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-011/)): las tarjetas listan amenazas con sus controles NIST, sin cláusulas. Correspondencia: T-NZ-001 (movimiento lateral en una red plana; SC-07, AC-04, SC-32, SI-04) y T-CC-006 (aislamiento entre inquilinos; SC-02, SC-03, SC-04, SA-09) con «Denegación por defecto de entrada» (V01), «Entre namespaces: denegar» (V01) y «Cobertura de denegación por namespace» (V16); T-NZ-003 (salida de datos por falta de control de salida; AC-04, SC-07, AU-02, SI-04) con «Denegación por defecto de salida» (V02); T-NZ-006 (reglas de cortafuegos que crean caminos no previstos; CM-03, CM-06, AC-04, CA-07) con «Reglas explícitas» (V03) y «Etiquetas de namespace en las reglas» (V12); T-PUM-003 (escalada por roles mal configurados; AC-06, CA-02, CM-02, AC-02) con «Ámbito de RBAC» (V04), «Comodines en RBAC» (V05), «Verbos de escalada de privilegios» (V11) y «Quién modifica NetworkPolicy y RBAC» (V10); T-PUM-004 (compromiso de cuentas de servicio; IA-05, CM-02, SA-04, AC-02) con «Token de cuenta de servicio por defecto» (V06) y «Administrador de clúster para cargas» (V04); T-PUM-011 (cuentas privilegiadas huérfanas; AC-02, PS-04, PS-05, IA-04) con «Revisión de enlaces de rol» (V09); y T-PUM-005 (abuso de privilegios por administradores; AC-12, AU-03, AU-12, AU-06) con «Auditoría de la API» (V08). Todas en parte. Ninguna de las amenazas leídas corresponde a «Lectura de secretos por la API» (V13), «Grupos privilegiados del sistema» (V14), «Datos excluidos de la auditoría» (V15) ni «Registro de conexiones del CNI» (V17). T-NZ-007 (salida de datos por DNS) y T-CC-005 (cadena de suministro de imágenes) no se modelan. Correspondencias orientativas.
- CIS Kubernetes Benchmark: no se leyó; ningún parámetro lo cita.
- Los demás valores (los 90 días de la revisión) son criterio de ingeniería sin cláusula citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a las páginas de Kubernetes y a los controles de NIST citados en este apartado se leyeron el 2026-12-23. Current/Target/GAP corporativos no establecidos.
