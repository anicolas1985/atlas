# NetworkPolicy default-deny y RBAC por namespace

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Aísla el tráfico entre pods y limita lo que cada identidad puede hacer en cada namespace de Kubernetes; no prescribe una distribución ni un CNI concretos.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Aislamiento de red entre namespaces con NetworkPolicy de denegación por defecto y permisos de API acotados con RBAC por namespace |
| Fuera de alcance | Seguridad de la imagen, políticas de admisión de pods, secretos del clúster y seguridad del nodo |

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
| F01 | Pod de origen → Aplicación de red (CNI) | Conexión de red | origen, destino, puerto | 🔒 dato de aplicación | Se deniega lo no declarado |
| F05 | Aplicación de red (CNI) → Reglas permitidas explícitas | Evaluación de política | selectores, puertos | 🔒 interno | Denegar por defecto |
| F02 | Aplicación de red (CNI) → Pod destino | Conexión permitida | origen, puerto | 🔒 dato de aplicación | Solo si hay una regla |

**2. Control: RBAC por namespace**

El usuario o servicio llama a la API; los permisos valen solo en su namespace.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CTL["Plano de control<br/>&nbsp;"]
  U(["🧑‍💻 Usuario o cuenta de servicio"])
  API["🔑 API del clúster<br/>autenticación y RBAC"]
  RB[/"📜 Roles por namespace"/]
 end
 U -->|"F03 · petición de API 🔒"| API
 API -->|"F06 · evaluar permisos"| RB
 style CTL fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F03 | Usuario o cuenta de servicio → API del clúster | Petición autenticada | identidad, verbo, recurso | 🔒 identidad | RBAC por namespace |
| F06 | API del clúster → Roles por namespace | Evaluación RBAC | rol, namespace | 🔒 interno | Sin rol no hay acceso |

**3. Se audita**

Toda decisión de la API deja un evento de auditoría.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CTL["Plano de control<br/>&nbsp;"]
  API["🔑 API del clúster<br/>autenticación y RBAC"]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("📈 Registro de auditoría")]
 end
 API -.->|"F04 · evento de auditoría"| L
 style CTL fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F04 | API del clúster → Registro de auditoría | Evento | identidad, verbo, resultado | evento sin secretos | Se registra también la denegación |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación · 🟦 Identidad · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F06 se detallan en «Detalle de interfaces y datos»._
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
 Note over n_U,n_RB: 2. Control: RBAC por namespace
 n_U->>n_API: F03 · petición de API 🔒
 n_API->>n_RB: F06 · evaluar permisos
 end
 rect rgb(255,244,229)
 Note over n_API,n_L: 3. Se audita
 n_API-->>n_L: F04 · evento de auditoría
 end
```
<!-- /atlas:secuencia -->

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
  sp1 ~~~ c1_1 ~~~ c1_2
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
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Sin comodines ni tokens innecesarios"]
  direction TB
  sp4[" "]:::sep
  c4_1["Sin comodines"]:::ctl
  c4_2["Sin token por defecto"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 subgraph S5["5 · Auditar la API"]
  direction TB
  sp5[" "]:::sep
  c5_1["Auditoría de la API sin secretos"]:::ctl
  sp5 ~~~ c5_1
 end
 S1 --> S2 --> S3 --> S4 --> S5
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S5 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v08" "Abrir en el repositorio" _blank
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
  g1_3["Permisos excesivos de API"]:::amen
  g1_4["Token de cuenta de servicio expuesto"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (por tema, sin contrastar)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["Kubernetes · NetworkPolicy"]:::fund
  g2_2["Kubernetes · buenas prácticas de RBAC"]:::fund
  g2_3["CIS Kubernetes Benchmark"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Partir de «nada habla con nada»** — _¿Qué pasa si un pod nuevo intenta conectar a otro?_<br>Si falla: un pod comprometido llega a todo.
- **2 · Abrir solo lo necesario** — _¿Cada conexión permitida tiene una regla con nombre?_<br>Si falla: las reglas amplias reabren el acceso.
- **3 · Permisos de API por namespace** — _¿Qué puede hacer esta identidad y dónde?_<br>Si falla: una cuenta con permisos de clúster lee todos los secretos.
- **4 · Sin comodines ni tokens innecesarios** — _¿Los verbos son concretos y los tokens solo existen si hacen falta?_<br>Si falla: permisos y tokens de sobra.
- **5 · Auditar la API** — _¿Quedan registradas las acciones sin secretos?_<br>Si falla: no se puede reconstruir qué pasó.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Partir de «nada habla con nada» | Denegación por defecto de entrada | [Validacion.md#v01](Validacion.md#v01) |
|  | Denegación por defecto de salida | [Validacion.md#v02](Validacion.md#v02) |
| 2 · Abrir solo lo necesario | Reglas explícitas | [Validacion.md#v03](Validacion.md#v03) |
|  | Aplicación por el CNI | [Validacion.md#v07](Validacion.md#v07) |
| 3 · Permisos de API por namespace | Ámbito de RBAC por namespace | [Validacion.md#v04](Validacion.md#v04) |
|  | Sin administrador de clúster para cargas | [Validacion.md#v04](Validacion.md#v04) |
| 4 · Sin comodines ni tokens innecesarios | Sin comodines | [Validacion.md#v05](Validacion.md#v05) |
|  | Sin token por defecto | [Validacion.md#v06](Validacion.md#v06) |
| 5 · Auditar la API | Auditoría de la API sin secretos | [Validacion.md#v08](Validacion.md#v08) |

**Amenazas cubiertas:** [Movimiento lateral entre pods](Validacion.md#v01) · [Exfiltración desde un pod](Validacion.md#v02) · [Permisos excesivos de API](Validacion.md#v04) · [Token de cuenta de servicio expuesto](Validacion.md#v06)

**Fundamentos (por tema, sin contrastar):** [Kubernetes · NetworkPolicy](README.md#estándares-y-fundamentos-técnicos) · [Kubernetes · buenas prácticas de RBAC](README.md#estándares-y-fundamentos-técnicos) · [CIS Kubernetes Benchmark](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Movimiento lateral desde un pod comprometido hacia otro namespace | Denegación por defecto de entrada entre namespaces | Denegación por defecto de entrada; Entre namespaces: denegar | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | I · Divulgación de información | Un pod comprometido envía datos a Internet o a otro namespace | Denegación por defecto de salida con DNS explícito | Denegación por defecto de salida | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Regla demasiado amplia que reabre el acceso | Reglas explícitas con nombre, origen y puerto | Reglas explícitas | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | S · Suplantación | La política no se aplica porque el CNI no la soporta | Verificar que el CNI aplica NetworkPolicy | Aplicación por el CNI | [V07](Validacion.md#v07) | guía manual, no ejecutado |
| F03 | E · Elevación de privilegios | Cuenta de servicio con permisos de administrador del clúster | Roles por namespace, sin administrador de clúster para cargas | Ámbito de RBAC; Administrador de clúster para cargas | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F03 | E · Elevación de privilegios | Comodines en verbos o recursos | Verbos y recursos concretos | Comodines en RBAC | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F03 | S · Suplantación | Token de cuenta de servicio montado sin necesidad | No montar el token por defecto | Token de cuenta de servicio por defecto | [V06](Validacion.md#v06) | guía manual, no ejecutado |
| F04 | R · Repudio | Acciones en la API sin atribución | Auditoría de la API activada | Auditoría de la API; Datos excluidos de la auditoría | [V08](Validacion.md#v08) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Pod de origen → Aplicación de red (CNI) | Conexión de red | origen, destino, puerto | 🔒 dato de aplicación | Se deniega lo no declarado |
| F05 | Aplicación de red (CNI) → Reglas permitidas explícitas | Evaluación de política | selectores, puertos | 🔒 interno | Denegar por defecto |
| F02 | Aplicación de red (CNI) → Pod destino | Conexión permitida | origen, puerto | 🔒 dato de aplicación | Solo si hay una regla |
| F03 | Usuario o cuenta de servicio → API del clúster | Petición autenticada | identidad, verbo, recurso | 🔒 identidad | RBAC por namespace |
| F06 | API del clúster → Roles por namespace | Evaluación RBAC | rol, namespace | 🔒 interno | Sin rol no hay acceso |
| F04 | API del clúster → Registro de auditoría | Evento | identidad, verbo, resultado | evento sin secretos | Se registra también la denegación |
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
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Aplicación por el CNI | `verificada` | Plano de red (CNI) | [Kubernetes · NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/) · requisito de un CNI que la aplique (versión sin contrastar) | sugerido | identificada, sin contrastar con la cláusula | V07 |
| Denegación por defecto de entrada | `activa` | Plano de red (CNI) | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7 Boundary Protection (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Denegación por defecto de salida | `activa, con DNS explícito` | Plano de red (CNI) | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V02 |
| Entre namespaces: denegar | `denegar` | Plano de red (CNI) | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V01 |
| Reglas explícitas | `con nombre, origen y puerto` | Plano de red (CNI) | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V03 |
| Ámbito de RBAC | `por namespace` | RBAC | [Kubernetes · buenas prácticas de RBAC](https://kubernetes.io/docs/concepts/security/rbac-good-practices/) · mínimo privilegio (versión sin contrastar); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6 Least Privilege (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | identificada, sin contrastar con la cláusula | V04 |
| Administrador de clúster para cargas | `prohibido` | RBAC | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V04 |
| Comodines en RBAC | `prohibidos` | RBAC | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Token de cuenta de servicio por defecto | `no montado` | RBAC | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Revisión de enlaces de rol | `cada 90 días` | RBAC | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Auditoría de la API | `activada` | Auditoría de la API | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Datos excluidos de la auditoría | `valores de secretos y tokens` | Auditoría de la API | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
<!-- /atlas:parametros -->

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
| Administrador de clúster para cargas | `prohibido` | ninguna carga de trabajo usa cluster-admin | Un pod comprometido controla el clúster. | Algunos operadores legítimos necesitan permisos amplios; documentarlos como excepción. | V04 |
| Comodines en RBAC | `prohibidos` | verbos y recursos concretos; sin «*» | Se otorgan permisos futuros no previstos. | Mantener listas explícitas exige revisar al agregar recursos. | V05 |
| Token de cuenta de servicio por defecto | `no montado` | no montar el token en pods que no llaman a la API | Un pod comprometido usa el token para llamar a la API. | Hay que activar el montaje a propósito donde se necesite. | V06 |
| Revisión de enlaces de rol | `cada 90 días` | revisión periódica; el período es criterio de ingeniería (hipótesis) | Los permisos se acumulan sin que nadie los revise. | Revisiones muy frecuentes se vuelven rutina sin análisis. | V09 |
| Auditoría de la API | `activada` | registrar las acciones con usuario, namespace, verbo y recurso | No se puede reconstruir quién hizo qué. | Volumen de registros y costo de almacenamiento. | V08 |
| Datos excluidos de la auditoría | `valores de secretos y tokens` | nunca registrar valores de secretos ni tokens | El registro expone secretos del clúster. | Menos detalle forense: se compensa con usuario, verbo y recurso. | V08 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Plano de red (CNI) | [NetworkPolicy de cada namespace](config.yaml) | [Conexión entre namespaces](Validacion.md#v01)<br>[Salida a Internet](Validacion.md#v02)<br>[Regla demasiado amplia](Validacion.md#v03)<br>[El CNI aplica la política](Validacion.md#v07) |
| RBAC | [Roles y enlaces por namespace](config.yaml) | [Administrador de clúster](Validacion.md#v04)<br>[Comodines](Validacion.md#v05)<br>[Token por defecto](Validacion.md#v06) |
| Auditoría de la API | [Campos y exclusiones](config.yaml) | [Auditoría sin secretos](Validacion.md#v08) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado: pasa; se comprobó que falla si se relaja un valor. |


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Cambio de una aplicación que necesita hablar con otra: se agrega una regla explícita con revisión; no se relaja la denegación por defecto.
- CNI sin soporte de NetworkPolicy: las políticas se aceptan pero no se aplican; comprobar el soporte del CNI antes de confiar en ellas.
- Permisos excesivos descubiertos: se reducen por namespace y verbo; revisar los enlaces de rol periódicamente.
- Pérdida del registro de auditoría de la API: sin él no se puede reconstruir quién hizo qué.

## Riesgo residual y límites

- **Dependencia del CNI:** una NetworkPolicy solo actúa si el CNI la aplica; es una condición del patrón, no algo que el patrón garantice.
- **Alcance:** cubre red entre pods y RBAC; no cubre imágenes, admisión de pods, secretos ni el nodo.
- **Tráfico de nodo y de plano de control:** puede quedar fuera de la política; documentar excepciones.
- **Valores:** hipótesis de laboratorio; referencias sin contrastar; ninguna prueba se ejecutó contra un clúster real.
- **Supuestos:** los namespaces corresponden a límites de confianza reales y la API del clúster tiene auditoría activada.

## Adopción

1. Verificar que el CNI aplica NetworkPolicy en un clúster de pruebas.
2. Mapear qué aplicaciones se hablan (observación del tráfico) antes de bloquear.
3. Aplicar denegación por defecto de entrada y salida en un namespace piloto y abrir lo necesario, incluida la resolución DNS.
4. Revisar los roles: eliminar comodines y administrador de clúster para cargas de trabajo.
5. Extender namespace por namespace.
6. Ejecutar los casos de `Validacion.md` en un clúster de laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [Kubernetes · NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/): comportamiento y requisitos del CNI. A contrastar con la versión vigente.
- [Kubernetes · buenas prácticas de RBAC](https://kubernetes.io/docs/concepts/security/rbac-good-practices/): mínimo privilegio, evitar comodines. A contrastar con la versión vigente.
- CIS Kubernetes Benchmark: controles de RBAC y de red. Número de control sin contrastar.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-3, AC-6 y SC-7. Controles contrastados con el catálogo OSCAL de NIST (Rev. 5.2.0).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
