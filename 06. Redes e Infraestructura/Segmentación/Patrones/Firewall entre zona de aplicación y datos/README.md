# Firewall entre zona de aplicación y datos

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Solo la aplicación puede llegar a la base de datos, por un puerto concreto, y el firewall deniega y registra todo lo demás.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-23, controles NIST SP 800-53 contrastados con el catálogo OSCAL 5.2.0; NIST SP 800-41 Rev.1 y SP 800-207 leídos en su texto; tarjetas OSA SP-016 y SP-017 leídas por un agente (ola 6, tanda 2); sin revisión humana ni revisión independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Regla explícita entre zonas, denegación por defecto, registro de denegaciones y control propio de la base de datos |
| Cobertura de la ola 6 | Además del alcance original: origen validado por interfaz, vigencia y cambio de las reglas con aprobación y rastro, salida desde la zona de datos, IPv6 y túneles, fallo cerrado, campos del evento, respuesta mínima, rol de la aplicación en la base, conexión cifrada a la base y alerta ante denegaciones repetidas |
| Fuera de alcance | Segmentación interna por identidad (patrón «Política este-oeste por identidad de workload»), seguridad de la propia base de datos, versión de TLS y validación del nombre (patrón «TLS 1.3 con validación de nombre»), gestión de credenciales de la aplicación (dominio 04) y endurecimiento del host del firewall |

## Aplicabilidad

**Úsalo cuando:** los usuarios y otros servidores pueden conectarse directamente a la base de datos desde su red.

**No lo uses (o adáptalo) cuando:** no hay separación entre zonas ni datos sensibles.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** La aplicación y la base de datos comparten una red plana: cualquier equipo de usuario puede intentar el puerto de la base, y cada excepción que se agregó con los años sigue ahí. Quien compromete un solo equipo llega a los datos.

**La idea.** Un firewall entre la zona de aplicación y la de datos permite solo un origen, un destino y un puerto, con reglas que se revisan y se cambian con aprobación; todo lo demás se deniega y se registra. La base autentica, limita el rol y exige TLS aunque la red permita la conexión, y la zona de datos no inicia conexiones hacia fuera.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se definen reglas explícitas**

Solo los orígenes, destinos y puertos necesarios; el resto se deniega.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph FW["Firewall de zona<br/>&nbsp;"]
  B["🛡️ Firewall de zona<br/>reglas explícitas"]
  REG[/"📜 Reglas explícitas<br/>origen · destino · puerto"/]
 end
 REG -->|"F05 · reglas vigentes"| B
 style FW fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Reglas explícitas → Firewall de zona | Política de red | reglas, versión | 🔒 interno | Se aplican solo reglas aprobadas y vigentes. |

**2. El firewall decide cada conexión**

Compara la conexión con las reglas y registra lo permitido y lo negado.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph APZ["Zona de aplicación<br/>&nbsp;"]
  A["👤 Aplicación origen<br/>origen permitido"]
 end
 subgraph FW["Firewall de zona<br/>&nbsp;"]
  B["🛡️ Firewall de zona<br/>reglas explícitas"]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 A -->|"F01 · conexión entre zonas"| B
 B -->|"F03 · resultado"| A
 B -->|"F04 · decisión y correlación"| L
 style APZ fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style FW fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Aplicación origen → Firewall de zona | TCP sobre red controlada | src_zone, dst_zone, dst_port, protocol, ip_version, flow_ref | 🔒 interno | El firewall evalúa una regla explícita por origen, destino, puerto, versión de IP y vigencia; deniega lo demás y si no puede cargar las reglas. |
| F03 | Firewall de zona → Aplicación origen | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Firewall de zona → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, regla | 🔒 interno | El registro valida identidad, integridad y minimización. |

**3. La base autentica igualmente**

Aunque el firewall permita la conexión, la base exige credenciales propias.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph FW["Firewall de zona<br/>&nbsp;"]
  B["🛡️ Firewall de zona<br/>reglas explícitas"]
 end
 subgraph DAT["Zona de datos<br/>&nbsp;"]
  C[("⚙️ Base de datos<br/>autentica y limita rol")]
  BAS["🛡️ Autenticación de la base"]
 end
 B -->|"F02 · conexión permitida 🔒"| C
 C -->|"F06 · autenticar la conexión 🔒"| BAS
 style FW fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style DAT fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Firewall de zona → Base de datos | TCP permitido y TLS de aplicación | src, dst, port, decision, transporte, rol | 🔒 confidencial | La base autentica al cliente, limita el rol y exige TLS; permitir red no concede acceso a datos. |
| F06 | Base de datos → Autenticación de la base | Autenticación de base | usuario, método | 🔒 interno | Sin credenciales, se rechaza. |

**4. Las reglas cambian con control**

Un cambio de regla necesita aprobación y deja un evento; una regla sin revisión deja de aplicarse.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph FW["Firewall de zona<br/>&nbsp;"]
  B["🛡️ Firewall de zona<br/>reglas explícitas"]
 end
 subgraph ADM["Administración del firewall<br/>&nbsp;"]
  ADMN["🧑‍💼 Administrador y aprobador<br/>cambia las reglas"]
 end
 ADMN -.->|"F07 · cambio de una regla"| B
 style FW fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style ADM fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Administrador y aprobador → Firewall de zona | Consola de administración del firewall | autor, aprobación, regla, motivo, fecha de revisión | 🔒 interno | Un cambio exige aprobación registrada; una regla sin revisión en el plazo deja de aplicarse. |

**5. La zona de datos no inicia conexiones**

Desde la zona de datos no se inicia ninguna conexión hacia fuera.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph FW["Firewall de zona<br/>&nbsp;"]
  B["🛡️ Firewall de zona<br/>reglas explícitas"]
 end
 subgraph DAT["Zona de datos<br/>&nbsp;"]
  C[("⚙️ Base de datos<br/>autentica y limita rol")]
 end
 C -->|"F08 · intento de conexión saliente de la zona de datos 🔒"| B
 style FW fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style DAT fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Base de datos → Firewall de zona | TCP iniciado desde la zona de datos | src_zone, dst_zone, dst_port, protocol | 🔒 confidencial | La zona de datos no inicia conexiones; solo contesta las que recibe. |

_Zonas: 🟩 Aplicación · 🟧 Borde · 🟪 Datos · ⬜ Observabilidad · 🟨 Gobierno y decisión. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F08 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Aplicación origen<br/>origen permitido
 participant n_B as 🛡️ Firewall de zona<br/>reglas explícitas
 participant n_REG as 📜 Reglas explícitas<br/>origen · destino · puerto
 participant n_C as ⚙️ Base de datos<br/>autentica y limita rol
 participant n_BAS as 🛡️ Autenticación de la base
 participant n_L as 🗄️ Registro protegido
 participant n_ADMN as 🧑‍💼 Administrador y aprobador<br/>cambia las reglas
 rect rgb(224,242,254)
 Note over n_B,n_REG: 1. Se definen reglas explícitas
 n_REG->>n_B: F05 · reglas vigentes
 end
 rect rgb(236,253,245)
 Note over n_A,n_L: 2. El firewall decide cada conexión
 n_A->>n_B: F01 · conexión entre zonas
 n_B->>n_A: F03 · resultado
 n_B->>n_L: F04 · decisión y correlación
 end
 rect rgb(255,244,229)
 Note over n_B,n_BAS: 3. La base autentica igualmente
 n_B->>n_C: F02 · conexión permitida 🔒
 n_C->>n_BAS: F06 · autenticar la conexión 🔒
 end
 rect rgb(245,243,255)
 Note over n_B,n_ADMN: 4. Las reglas cambian con control
 n_ADMN-->>n_B: F07 · cambio de una regla
 end
 rect rgb(241,245,249)
 Note over n_B,n_C: 5. La zona de datos no inicia conexiones
 n_C->>n_B: F08 · intento de conexión saliente de la zona de datos 🔒
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una conexión

La aplicación intenta una conexión hacia la base (F01). El firewall acepta la dirección de origen solo si llega por la interfaz de su zona, descarta IPv6 y túneles mientras no se usen, y compara la conexión con una regla de permiso con origen, destino y puerto concretos y revisada dentro del plazo; lo demás se deniega y se registra, y diez denegaciones seguidas desde un mismo origen generan una alerta. Si no puede cargar las reglas, deniega. Las reglas llegan al motor desde su almacén (F05). La conexión permitida llega a la base (F02), que autentica con credenciales propias (F06), limita el rol de la aplicación y exige TLS, aunque la red haya permitido el paso. La zona de datos no inicia conexiones: un intento de salida se deniega (F08). El origen recibe solo el código, el correlation_id y la decisión (F03). Cada decisión deja un evento con siete campos y sin credenciales, tokens ni contenido de la sesión (F04). Las reglas cambian solo con una aprobación registrada y su autor, y una regla sin revisión en 180 días deja de aplicarse (F07). Todos los valores son hipótesis de laboratorio.

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Definir reglas"]
  direction TB
  sp1[" "]:::sep
  c1_1["Regla explícita app a base"]:::ctl
  c1_2["Vigencia de la regla"]:::ctl
  c1_3["Cambio de regla con aprobación y rastro"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3
 end
 subgraph S2["2 · Decidir cada conexión"]
  direction TB
  sp2[" "]:::sep
  c2_1["Denegación por defecto"]:::ctl
  c2_2["Origen validado por interfaz"]:::ctl
  c2_3["IPv6 y túneles bloqueados mientras no se usen"]:::ctl
  c2_4["Fallo cerrado del firewall"]:::ctl
  c2_5["Salida desde la zona de datos denegada"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3 ~~~ c2_4 ~~~ c2_5
 end
 subgraph S3["3 · La base decide también"]
  direction TB
  sp3[" "]:::sep
  c3_1["Autenticación propia de la base"]:::ctl
  c3_2["Rol de base con privilegio mínimo"]:::ctl
  c3_3["Conexión a la base cifrada"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
 end
 subgraph S4["4 · Registrar y avisar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Registro de denegaciones"]:::ctl
  c4_2["Alerta ante denegaciones repetidas"]:::ctl
  c4_3["Campos del evento del firewall"]:::ctl
  c4_4["Datos excluidos del registro"]:::ctl
  c4_5["Respuesta mínima al origen"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3 ~~~ c4_4 ~~~ c4_5
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c2_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c2_5 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/Validacion.md#v16" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c4_5 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/Validacion.md#v13" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un equipo no autorizado alcanza el puerto de la base"]:::amen
  g1_2["Una regla amplia abre más caminos de los necesarios"]:::amen
  g1_3["Se asume que quien llega a la red puede leer datos"]:::amen
  g1_4["Las reglas obsoletas se acumulan"]:::amen
  g1_5["Un servidor de datos comprometido envía los datos hacia fuera"]:::amen
  g1_6["Un camino por IPv6 evita las reglas"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-41r1 y SP 800-207 con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SC-7"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SC-7(5)"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AC-4"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CM-7"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · IA-5"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · SC-8"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · SC-24"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · SI-4"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_14["NIST SP 800-41 Rev.1 · reglas, IPv6, registro y gestión (4.1.1 a 4.1.3, 5.2.2, 5.2.3 y 5.5)"]:::fund
  g2_15["NIST SP 800-207 · principios de confianza cero (2.1)"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14 ~~~ g2_15
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_15 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Definir reglas** — _¿Qué se permite y quién lo mantiene?_<br>Si falla: reglas amplias, obsoletas o cambiadas sin aprobación.
- **2 · Decidir cada conexión** — _¿Esta conexión tiene regla?_<br>Si falla: equipos no autorizados, direcciones falsas, IPv6 o un firewall que falla abierto.
- **3 · La base decide también** — _¿La base confía en la red?_<br>Si falla: acceso a datos por estar en la red, rol excesivo o tráfico legible.
- **4 · Registrar y avisar** — _¿Qué se negó y qué se dice?_<br>Si falla: sin rastro, sin alerta o con respuestas que enseñan las reglas.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Definir reglas | Regla explícita app a base | [Validacion.md#v02](Validacion.md#v02) |
|  | Vigencia de la regla | [Validacion.md#v07](Validacion.md#v07) |
|  | Cambio de regla con aprobación y rastro | [Validacion.md#v08](Validacion.md#v08) |
| 2 · Decidir cada conexión | Denegación por defecto | [Validacion.md#v01](Validacion.md#v01) |
|  | Origen validado por interfaz | [Validacion.md#v06](Validacion.md#v06) |
|  | IPv6 y túneles bloqueados mientras no se usen | [Validacion.md#v10](Validacion.md#v10) |
|  | Fallo cerrado del firewall | [Validacion.md#v11](Validacion.md#v11) |
|  | Salida desde la zona de datos denegada | [Validacion.md#v09](Validacion.md#v09) |
| 3 · La base decide también | Autenticación propia de la base | [Validacion.md#v03](Validacion.md#v03) |
|  | Rol de base con privilegio mínimo | [Validacion.md#v14](Validacion.md#v14) |
|  | Conexión a la base cifrada | [Validacion.md#v15](Validacion.md#v15) |
| 4 · Registrar y avisar | Registro de denegaciones | [Validacion.md#v04](Validacion.md#v04) |
|  | Alerta ante denegaciones repetidas | [Validacion.md#v16](Validacion.md#v16) |
|  | Campos del evento del firewall | [Validacion.md#v12](Validacion.md#v12) |
|  | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |
|  | Respuesta mínima al origen | [Validacion.md#v13](Validacion.md#v13) |

**Riesgos cubiertos:** [Un equipo no autorizado alcanza el puerto de la base](Validacion.md#v01) · [Una regla amplia abre más caminos de los necesarios](Validacion.md#v02) · [Se asume que quien llega a la red puede leer datos](Validacion.md#v03) · [Las reglas obsoletas se acumulan](Validacion.md#v07) · [Un servidor de datos comprometido envía los datos hacia fuera](Validacion.md#v09) · [Un camino por IPv6 evita las reglas](Validacion.md#v10)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-41r1 y SP 800-207 con su texto):** [NIST SP 800-53 Rev.5 · SC-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-7(5)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-24](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-41 Rev.1 · reglas, IPv6, registro y gestión (4.1.1 a 4.1.3, 5.2.2, 5.2.3 y 5.5)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-207 · principios de confianza cero (2.1)](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Un equipo no autorizado alcanza el puerto de la base | Denegación por defecto | Denegación por defecto | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Una regla amplia abre más caminos de los necesarios | Regla con origen, destino y puerto concretos | Regla explícita app a base | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Un equipo de otra zona usa la dirección de la aplicación | Aceptar el origen solo si llega por su interfaz | Origen validado por interfaz | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Un camino por IPv6 o por un túnel evita las reglas de IPv4 | Bloquear IPv6 y túneles mientras no se usen | IPv6 y túneles bloqueados mientras no se usen | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | El firewall falla abierto o con reglas dañadas y deja pasar todo | Fallo cerrado | Fallo cerrado del firewall | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F01 | R · Repudio | Los intentos denegados no se registran y un reconocimiento pasa inadvertido | Registrar denegaciones y permisos contextuales | Registro de denegaciones | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F01 | R · Repudio | Una ráfaga de denegaciones no genera ninguna alerta | Alerta tras 10 denegaciones desde un mismo origen | Alerta ante denegaciones repetidas | [V16](Validacion.md#v16) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Se asume que quien llega a la red puede leer datos | La base autentica con credenciales propias | Autenticación propia de la base | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | La aplicación se conecta con un rol que puede administrar la base | Rol con privilegio mínimo | Rol de base con privilegio mínimo | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F02 | I · Divulgación de información | Quien llega al segmento lee o altera el tráfico entre la aplicación y la base | TLS obligatorio hacia la base | Conexión a la base cifrada | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F06 | S · Suplantación | La base acepta una conexión sin validar la credencial de la aplicación | La base autentica con credenciales propias | Autenticación propia de la base | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela qué regla negó la conexión y ayuda a mapear la zona de datos | Respuesta mínima; el detalle solo en el registro | Respuesta mínima al origen | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué regla permitió o negó una conexión | Evento correlacionado por decisión con siete campos | Campos del evento del firewall | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales, tokens o contenido de la sesión | Excluir credenciales, tokens y contenido de la sesión | Datos excluidos del registro | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | Alguien agrega o amplía una regla sin aprobación | Cambio con aprobación y rastro | Cambio de regla con aprobación y rastro | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | Las reglas obsoletas se acumulan y abren caminos que nadie recuerda | La regla sin revisión en el plazo se deniega | Vigencia de la regla | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F07 | R · Repudio | Un cambio de regla no deja constancia de quién lo hizo | Evento con la referencia del autor y la regla | Campos del evento del firewall | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F08 | I · Divulgación de información | Un servidor comprometido de la zona de datos envía los datos hacia fuera | Denegar toda conexión iniciada desde la zona de datos | Salida desde la zona de datos denegada | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio por flujo.** Siete de los ocho flujos llevan análisis STRIDE. F01 cruza del origen hacia el firewall y es donde se decide el paso; F02 y F08 llevan datos entre la zona de datos y el firewall (F02 hacia la base, F08 desde ella); F03 y F04 llevan lo que se dice al origen y lo que prueba la decisión; F06 lleva las credenciales de la aplicación a la base y la base decide si las acepta, por lo que lleva una fila de suplantación (V03); F07 es administrativo. F05 se declara sin análisis.

**Excepción de 8 flujos.** El patrón tiene 8 flujos, uno menos que el umbral de 9 de la medición. Los 8 son los caminos reales del patrón y no se agregó ninguno para llegar al umbral: cualquier flujo adicional sería un subflujo del mismo mensaje.

**Etiquetas y filas reasignadas.** La fila de F01 «Reglas amplias y obsoletas» (categoría D) se separó: «Una regla amplia abre más caminos de los necesarios» (E) sigue en F01 con «Regla explícita app a base» (V02) y «Las reglas obsoletas se acumulan» pasó a F07, el flujo administrativo, con «Vigencia de la regla» (V07). La fila de F02 «Los intentos denegados no se registran» (categoría I, con «Registro de denegaciones», V04) pasó a F01, que es donde se decide y se registra la denegación, y su categoría pasó a R (repudio), porque lo que falta es la constancia y no una divulgación. La fila de F03 «La respuesta revela por qué falló la validación» citaba «Datos excluidos del registro» (V05), que trata del registro; ahora la sostiene «Respuesta mínima al origen» (V13). La de F04 «No se puede demostrar qué decisión se tomó y por qué» pasó de V05 a «Campos del evento del firewall» (V12); V05 sigue con la fila de credenciales, tokens y contenido de la sesión. Los IDs F01 a F06 y V01 a V05 se conservaron; F07, F08 y V06 a V16 son nuevos.

### Flujos sin análisis STRIDE

- **F05 (reglas vigentes del almacén al motor del firewall):** ocurre dentro de la zona del firewall, sin cruzar un límite de confianza. El contenido de las reglas y su cambio se analizan en F07. Riesgo residual: quien comprometa el host del firewall puede alterar las reglas en memoria; su endurecimiento está fuera del alcance.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Aplicación origen → Firewall de zona | TCP sobre red controlada | src_zone, dst_zone, dst_port, protocol, ip_version, flow_ref | 🔒 interno | El firewall evalúa una regla explícita por origen, destino, puerto, versión de IP y vigencia; deniega lo demás y si no puede cargar las reglas. |
| F05 | Reglas explícitas → Firewall de zona | Política de red | reglas, versión | 🔒 interno | Se aplican solo reglas aprobadas y vigentes. |
| F02 | Firewall de zona → Base de datos | TCP permitido y TLS de aplicación | src, dst, port, decision, transporte, rol | 🔒 confidencial | La base autentica al cliente, limita el rol y exige TLS; permitir red no concede acceso a datos. |
| F06 | Base de datos → Autenticación de la base | Autenticación de base | usuario, método | 🔒 interno | Sin credenciales, se rechaza. |
| F03 | Firewall de zona → Aplicación origen | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Firewall de zona → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, regla | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F07 | Administrador y aprobador → Firewall de zona | Consola de administración del firewall | autor, aprobación, regla, motivo, fecha de revisión | 🔒 interno | Un cambio exige aprobación registrada; una regla sin revisión en el plazo deja de aplicarse. |
| F08 | Base de datos → Firewall de zona | TCP iniciado desde la zona de datos | src_zone, dst_zone, dst_port, protocol | 🔒 confidencial | La zona de datos no inicia conexiones; solo contesta las que recibe. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"src_zone": "app", "dst_zone": "data", "dst_port": 5432, "protocol": "tcp", "ip_version": 4, "decision": "allow", "rule_id": "R-app-db-5432", "flow_ref": "FL-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Denegación por defecto | `deny` | Firewall de zona | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7(5): denegar el tráfico de comunicaciones por defecto y permitirlo por excepción. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-4: aplicar las autorizaciones aprobadas para controlar el flujo de información dentro del sistema y entre sistemas conectados. Cobertura parcial: no dice cómo se decide ni que se deniegue por defecto. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-41 Rev.1](https://csrc.nist.gov/pubs/sp/800/41/r1/final) · en general, todo el tráfico entrante y saliente que la política del firewall no permite expresamente debería bloquearse, porque la organización no lo necesita (resumen ejecutivo); para el tráfico TCP y UDP entrante deberían usarse políticas de denegación por defecto (sección 4.1.3) (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; el enlace es el de csrc.nist.gov) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Regla explícita app a base | `origen, destino y puerto concretos` | Firewall de zona | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-7: configurar el sistema para que provea solo las capacidades esenciales que defina la organización y prohibir o restringir las funciones, puertos, protocolos y servicios que defina. Cobertura parcial: trata de funcionalidad mínima, no de reglas de firewall. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-41 Rev.1](https://csrc.nist.gov/pubs/sp/800/41/r1/final) · los conjuntos de reglas deberían implementar la política del firewall y ser tan específicos como sea posible respecto del tráfico que controlan (sección 5.2.2) (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; el enlace es el de csrc.nist.gov) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Autenticación propia de la base | `requerida` | Base de datos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5: gestionar los autenticadores del sistema, entre otras cosas verificando la identidad de quien los recibe y cambiando los autenticadores por defecto antes del primer uso. Cobertura parcial: no dice que la base autentique aunque el firewall permita la conexión. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · la ubicación en la red por sí sola no implica confianza, y la autenticación y la autorización a un recurso no conceden acceso automático a otro (sección 2.1, principios 2 y 3) Cobertura parcial: es un modelo de confianza cero, no una guía de firewalls. (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; el enlace es el de csrc.nist.gov) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Registro de denegaciones | `denegaciones y permisos contextuales` | Firewall de zona | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría con el contenido definido en AU-3 para los eventos que el sistema puede auditar. Cobertura parcial: no dice que se registren las denegaciones. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-41 Rev.1](https://csrc.nist.gov/pubs/sp/800/41/r1/final) · decidir qué se registra y cuánto tiempo se guarda debe hacerse caso por caso: unos administradores no quieren registrar todo el tráfico denegado porque los escaneos son muy numerosos y no hay acción que tomar, y otros sí, por si detectan un patrón de ataque (sección 5.2.3) Cobertura parcial: es una decisión del administrador; registrar las denegaciones es criterio del patrón. (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; el enlace es el de csrc.nist.gov) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales, tokens y contenido de la sesión` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros deben establecer qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados. Cobertura parcial: dice qué debe contener un registro, no qué excluir. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Origen validado por interfaz | `la dirección debe llegar por la interfaz de su zona` | Firewall de zona | [NIST SP 800-41 Rev.1](https://csrc.nist.gov/pubs/sp/800/41/r1/final) · el tráfico con direcciones de origen o destino inválidas debería bloquearse siempre, esté donde esté el firewall; el tráfico entrante con una dirección de origen inválida debería bloquearse en el perímetro y suele deberse a malware, suplantación, denegación de servicio o equipos mal configurados (sección 4.1.1) Cobertura parcial: el texto trata del perímetro; aplicarlo entre la zona de aplicación y la de datos es criterio del patrón. (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; el enlace es el de csrc.nist.gov) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Vigencia de la regla | `180 días sin revisión` | Firewall de zona | [NIST SP 800-41 Rev.1](https://csrc.nist.gov/pubs/sp/800/41/r1/final) · los conjuntos de reglas se vuelven más complejos con el tiempo; es importante revisar la política del firewall a intervalos regulares, porque la revisión descubre reglas que ya no hacen falta (sección 5.5) Cobertura parcial: no fija un plazo; los 180 días son un valor de laboratorio. (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; el enlace es el de csrc.nist.gov) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Cambio de regla con aprobación y rastro | `aprobado y registrado` | Firewall de zona | [NIST SP 800-41 Rev.1](https://csrc.nist.gov/pubs/sp/800/41/r1/final) · los cambios en los conjuntos de reglas afectan la seguridad y deberían gestionarse con un proceso formal de gestión de la configuración; como mínimo debería llevarse un registro de todas las decisiones de política y de los cambios, y deberían usarse las restricciones sobre quién puede cambiar las reglas y desde qué direcciones (sección 5.5) (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; el enlace es el de csrc.nist.gov); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: revisar los cambios de configuración propuestos y aprobarlos o rechazarlos con consideración explícita del impacto en la seguridad y la privacidad, y conservar los registros de los cambios. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Salida desde la zona de datos denegada | `deny` | Firewall de zona | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7(5): denegar el tráfico de comunicaciones por defecto y permitirlo por excepción. Cobertura parcial: no distingue la dirección del tráfico. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-41 Rev.1](https://csrc.nist.gov/pubs/sp/800/41/r1/final) · para el tráfico TCP y UDP saliente se suelen usar políticas menos estrictas porque la mayoría de las organizaciones permite a sus usuarios acceder a muchas aplicaciones externas (sección 4.1.3) Cobertura parcial: ese texto describe la práctica habitual para los usuarios; negar toda salida desde la zona de datos es criterio del patrón. (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; el enlace es el de csrc.nist.gov) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| IPv6 y túneles bloqueados mientras no se usen | `bloqueado` | Firewall de zona | [NIST SP 800-41 Rev.1](https://csrc.nist.gov/pubs/sp/800/41/r1/final) · las organizaciones que todavía no usan IPv6 deberían bloquear en sus firewalls todo el tráfico IPv6 nativo y tunelizado; puede desbloquearse de forma selectiva para los probadores autorizados (sección 4.1.2) (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; el enlace es el de csrc.nist.gov) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Fallo cerrado del firewall | `cerrado` | Firewall de zona | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-24: fallar a un estado conocido ante los fallos que defina la organización en los componentes indicados. Cobertura parcial: no dice que el estado conocido deba ser cerrado. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Campos del evento del firewall | `siete campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros deben establecer el tipo de evento, cuándo y dónde ocurrió, la fuente, el resultado y la identidad de los sujetos u objetos asociados. Cobertura parcial: los siete campos concretos son criterio del patrón. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-41 Rev.1](https://csrc.nist.gov/pubs/sp/800/41/r1/final) · un firewall que aplica políticas por identidad de usuario debería reflejarlas en sus registros: no basta registrar la dirección IP de la que se conectó, también hay que registrar la identidad (sección 4.3) Cobertura parcial: trata de políticas por usuario. (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; el enlace es el de csrc.nist.gov) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Respuesta mínima al origen | `sin detalle` | Firewall de zona | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error que den la información necesaria para corregir el fallo sin revelar información que se pueda explotar. Cobertura parcial: no habla de firewalls. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
| Rol de base con privilegio mínimo | `sin privilegios administrativos` | Base de datos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: emplear el principio de mínimo privilegio, permitiendo solo los accesos autorizados que los usuarios (o los procesos que actúan en su nombre) necesitan para sus tareas. Cobertura parcial: no menciona bases de datos. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V14 |
| Conexión a la base cifrada | `TLS obligatorio` | Base de datos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-8: proteger la confidencialidad y la integridad que defina la organización de la información transmitida. Cobertura parcial: no fija el mecanismo. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · toda la comunicación se protege sin importar la ubicación en la red y debería hacerse de la forma más segura disponible, con confidencialidad, integridad y autenticación de la fuente (sección 2.1, principio 2) Cobertura parcial: es un modelo de confianza cero; la versión de TLS y la validación del nombre corresponden al patrón «TLS 1.3 con validación de nombre». (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; el enlace es el de csrc.nist.gov) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V15 |
| Alerta ante denegaciones repetidas | `10 denegaciones desde un mismo origen` | Firewall de zona | [NIST SP 800-41 Rev.1](https://csrc.nist.gov/pubs/sp/800/41/r1/final) · deberían configurarse alertas en tiempo real para avisar a los administradores de los eventos importantes del firewall, como cualquier modificación o desactivación de sus reglas (sección 5.2.3) Cobertura parcial: no menciona las denegaciones repetidas; los 10 intentos son un valor de laboratorio. (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; el enlace es el de csrc.nist.gov); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-4: monitorizar el sistema para detectar ataques e indicadores de posibles ataques y las conexiones no autorizadas locales, de red y remotas. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V16 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; no se leyó la página de csrc.nist.gov de SP 800-53. NIST SP 800-41 Rev.1 (septiembre de 2009) y NIST SP 800-207 (agosto de 2020) se leyeron el 2026-12-23 en sus PDF de `nvlpubs.nist.gov` (fuente no registrada: `sources.json` registra csrc.nist.gov, que es el enlace). De SP 800-41r1: resumen ejecutivo y secciones 4.1.1, 4.1.2, 4.1.3, 4.3, 5.2.2, 5.2.3 y 5.5. De SP 800-207: sección 2.1. Donde la fuente dice «should», «must» o «may», la cláusula lo conserva («debería», «debe», «puede»); donde la fuente afirma un hecho («All communication is secured»), la cláusula lo escribe como afirmación. Los parámetros con valor o mecanismo propio del patrón llevan la etiqueta «hipótesis».

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Denegación por defecto | SC-7(5), AC-4, el resumen ejecutivo y 4.1.3 de SP 800-41r1. 4.1.3 pide denegar por defecto el tráfico entrante y dice que para el saliente se usan políticas menos estrictas |
| Regla explícita app a base | SP 800-41r1 (5.2.2) pide reglas tan específicas como sea posible; CM-7 es de funcionalidad mínima, no de reglas |
| Autenticación propia de la base | **Parcial.** IA-5 no dice que la base autentique tras el firewall; SP 800-207 (2.1) dice que la ubicación en la red no implica confianza |
| Registro de denegaciones | SP 800-41r1 (5.2.3) deja la decisión de registrar las denegaciones a cada administrador; registrarlas es criterio del patrón |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe contener un registro, no qué excluir |
| Origen validado por interfaz | **Hipótesis.** SP 800-41r1 (4.1.1) trata del perímetro; aplicarlo entre la zona de aplicación y la de datos es criterio del patrón |
| Vigencia de la regla | **Hipótesis (valor).** SP 800-41r1 (5.5) pide revisar las reglas a intervalos regulares sin fijar el plazo; los 180 días y el tope de 1 a 365 días del test son de laboratorio. Que una regla vencida deje de aplicarse es criterio del patrón |
| Cambio de regla con aprobación y rastro | SP 800-41r1 (5.5) y CM-3 |
| Salida desde la zona de datos denegada | **Hipótesis.** SP 800-41r1 (4.1.3) recomienda políticas menos estrictas para el tráfico saliente de los usuarios; negar toda conexión iniciada desde la zona de datos es criterio del patrón (la tarjeta OSA SP-017 trata la salida directa de la capa de datos hacia Internet como amenaza) |
| IPv6 y túneles bloqueados mientras no se usen | SP 800-41r1 (4.1.2) |
| Fallo cerrado del firewall | **Hipótesis.** SC-24 pide fallar a un estado conocido sin decir cuál |
| Campos del evento del firewall | **Hipótesis (valor).** AU-3 y SP 800-41r1 (4.3 y 5.5); los siete campos son criterio del patrón |
| Respuesta mínima al origen | **Hipótesis.** SI-11 pide mensajes sin información explotable; no habla de firewalls |
| Rol de base con privilegio mínimo | **Parcial.** AC-6 es general; no menciona bases de datos |
| Conexión a la base cifrada | SC-8 es general; SP 800-207 (2.1, principio 2) pide proteger toda comunicación sin importar su ubicación |
| Alerta ante denegaciones repetidas | **Hipótesis (valor).** SP 800-41r1 (5.2.3) pide alertas por cambios o desactivación de reglas, no por denegaciones; los 10 intentos y el tope de 3 a 100 del test son de laboratorio |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Denegación por defecto | `deny` | todo lo que no coincide con una regla explícita se deniega y se registra | Un equipo no autorizado alcanza el puerto de la base. | Los flujos legítimos no declarados fallan hasta que se agrega su regla. | V01 |
| Regla explícita app a base | `origen, destino y puerto concretos` | la regla de permiso nombra un origen, un destino y un puerto; ninguno puede ser «cualquiera» | Una regla amplia abre más caminos hacia la base de los que la aplicación necesita. | Cada servicio nuevo que necesita la base exige su propia regla. | V02 |
| Autenticación propia de la base | `requerida` | la base exige credenciales propias aunque el firewall haya permitido la conexión | Se asume que quien llega a la red puede leer los datos. | Los servicios sin credenciales propias deben migrarse. | V03 |
| Registro de denegaciones | `denegaciones y permisos contextuales` | cada denegación y cada permiso contextual deja un evento; el firewall nunca descarta en silencio | Los intentos denegados no quedan registrados y un reconocimiento pasa inadvertido. | El volumen de las denegaciones llena el registro; se resume por origen y se conserva el detalle por un plazo corto. | V04 |
| Datos excluidos del registro | `credenciales, tokens y contenido de la sesión` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido de la sesión | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
| Origen validado por interfaz | `la dirección debe llegar por la interfaz de su zona` | el firewall acepta una dirección de origen solo si llega por la interfaz de la zona a la que pertenece | Un equipo de otra zona usa la dirección de la aplicación y pasa la regla de permiso. | Los equipos que cambian de zona sin actualizar sus direcciones dejan de conectar. | V06 |
| Vigencia de la regla | `180 días sin revisión` | una regla sin revisión de su responsable en 180 días deja de aplicarse (se deniega) y se notifica | Las reglas obsoletas se acumulan y abren caminos que nadie recuerda. | Un plazo corto causa cortes si la revisión se olvida; hay que avisar antes del vencimiento. | V07 |
| Cambio de regla con aprobación y rastro | `aprobado y registrado` | ninguna regla cambia sin una aprobación registrada con su autor; cada cambio deja un evento | Alguien agrega una regla amplia sin aprobación y nadie lo advierte. | El proceso de aprobación retrasa los cambios urgentes; se define una vía de emergencia con revisión posterior. | V08 |
| Salida desde la zona de datos denegada | `deny` | la zona de datos no inicia conexiones hacia otras zonas ni hacia fuera; solo contesta las que recibe | Un servidor de la zona de datos comprometido envía los datos hacia fuera. | Las actualizaciones, la hora y las copias que necesitan salir requieren una regla explícita y un destino concreto. | V09 |
| IPv6 y túneles bloqueados mientras no se usen | `bloqueado` | mientras la base y la aplicación solo usen IPv4, el tráfico IPv6 y los túneles hacia la zona de datos se deniegan | Un camino por IPv6 o por un túnel evita las reglas escritas para IPv4. | Cuando la organización adopta IPv6 hay que escribir las reglas equivalentes antes de desbloquear. | V10 |
| Fallo cerrado del firewall | `cerrado` | si el firewall no puede cargar las reglas o falla, el tráfico entre zonas se deniega | Un fallo o un conjunto de reglas dañado deja pasar todo el tráfico. | Una avería del firewall corta la aplicación; se compensa con redundancia. | V11 |
| Campos del evento del firewall | `siete campos` | cada decisión y cada cambio de regla deja un evento con marca de tiempo, correlation_id, referencia del sujeto, decisión, motivo, versión de política y regla aplicada | No se puede reconstruir qué regla permitió o negó una conexión ni quién cambió una regla. | Más campos aumentan el volumen y el cuidado con los datos personales. | V12 |
| Respuesta mínima al origen | `sin detalle` | el origen recibe solo el código, el correlation_id y la decisión; la regla que negó queda en el registro | La respuesta enseña qué reglas existen y ayuda a un atacante a mapear la zona de datos. | Quien depura necesita el registro para conocer la regla. | V13 |
| Rol de base con privilegio mínimo | `sin privilegios administrativos` | el rol con el que la aplicación se conecta no puede cambiar el esquema ni administrar la base | La aplicación, o quien la comprometa, administra la base. | Las tareas de migración necesitan un rol separado y temporal. | V14 |
| Conexión a la base cifrada | `TLS obligatorio` | la base rechaza las conexiones sin TLS aunque el firewall las permita | Quien llega al segmento lee o altera las consultas y los datos en tránsito. | Los clientes antiguos sin TLS dejan de conectar hasta migrarse. | V15 |
| Alerta ante denegaciones repetidas | `10 denegaciones desde un mismo origen` | al llegar a 10 denegaciones desde un mismo origen se genera una alerta, una sola por ráfaga | Un reconocimiento de la zona de datos pasa sin que nadie lo vea. | Un umbral bajo llena de alertas por errores de configuración; uno alto retrasa la detección. | V16 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Firewall de zona | [Parámetros del componente](config.yaml) | [Denegación por defecto](Validacion.md#v01)<br>[Regla explícita app a base](Validacion.md#v02)<br>[Registro de denegaciones](Validacion.md#v04)<br>[Origen validado por interfaz](Validacion.md#v06)<br>[Vigencia de la regla](Validacion.md#v07)<br>[Cambio de regla con aprobación y rastro](Validacion.md#v08)<br>[Salida desde la zona de datos denegada](Validacion.md#v09)<br>[IPv6 y túneles bloqueados mientras no se usen](Validacion.md#v10)<br>[Fallo cerrado del firewall](Validacion.md#v11)<br>[Respuesta mínima al origen](Validacion.md#v13)<br>[Alerta ante denegaciones repetidas](Validacion.md#v16) |
| Base de datos | [Parámetros del componente](config.yaml) | [Autenticación propia de la base](Validacion.md#v03)<br>[Rol de base con privilegio mínimo](Validacion.md#v14)<br>[Conexión a la base cifrada](Validacion.md#v15) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v05)<br>[Campos del evento del firewall](Validacion.md#v12) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado. El script define las verificaciones de las reglas, de parámetro a caso y de coherencia. |
| [`pruebas/test_firewall_simulado.py`](pruebas/test_firewall_simulado.py) | Escrito a mano, no generado. Levanta un firewall de zona simulado en 127.0.0.1 que lee `config.yaml`: implementa en pocas líneas la denegación por defecto con una regla de permiso, el origen por interfaz, IPv6, el fallo cerrado, la antigüedad de la regla, el cambio con aprobación, la salida desde la zona de datos, la autenticación, el rol y el TLS de la base, la alerta por ráfaga, la respuesta mínima y el evento de cada decisión. Comprueba el criterio de V01 a V16 y que cada variante defectuosa (un valor relajado) lo incumpla. No hay firewall, red, base ni escáner reales y no genera tráfico ni escaneos: todo es memoria, como máximo 5 llamadas sueltas por caso, y las zonas, los puertos y las ráfagas son campos o contadores. El cliente HTTP del test ignora `HTTP_PROXY`. | Propuesto, sintético, no ejecutado. |

Casos que siguen en parte manuales contra un entorno real (modo «Parcial»): el firewall y la red reales (V01, V02, V06, V09, V10, V11), el sistema de cambios real (V07, V08), el registro y las alertas reales (V04, V05, V12, V16), la aplicación real (V13) y la base real (V03, V14, V15). Ninguna prueba de este patrón, simulada o manual, debe escanear ni generar tráfico contra redes o servicios ajenos ni contra producción, ni tocar un firewall real fuera de un laboratorio autorizado.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_firewall_simulado.py -v   # offline, simulador en 127.0.0.1
```

## Operación y escenarios de fallo

- Firewall caído o con reglas dañadas: deniega el tráfico entre zonas (V11); la disponibilidad se resuelve con redundancia, no abriendo el paso.
- Regla temporal: con responsable, aprobación y fecha; una regla sin revisión en el plazo deja de aplicarse (V07 y V08).
- Aplicación nueva: flujo declarado, revisado y aprobado antes de abrir.
- Reconocimiento de la zona de datos: diez denegaciones desde un mismo origen generan una alerta (V16).
- Servidor de datos comprometido: no puede iniciar conexiones hacia fuera (V09); las actualizaciones y las copias necesitan una regla explícita con destino concreto.
- Adopción de IPv6: escribir las reglas equivalentes antes de desbloquear (V10).

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; NIST SP 800-41 Rev.1 y SP 800-207 con su texto (ver «Qué respalda cada cita y qué falta»). OWASP no se cita: ningún texto de OWASP leído trata este patrón. SP 800-41r1 es de 2009; no se comprobó si existe una revisión posterior.
- **Valores:** los 180 días, los 10 intentos y todos los valores de `config.yaml` son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo, escucha solo en 127.0.0.1 y no representa a ningún producto.
- **Host del firewall:** quien comprometa el host del firewall puede alterar las reglas (F05); su endurecimiento está fuera de alcance.
- **Una sola capa:** el firewall decide por zona, dirección, puerto y protocolo; no ve la identidad del workload ni el contenido de la consulta (otro patrón de este dominio y la autenticación de la base).
- **Dependencia de otros dominios:** TLS con validación de nombre (patrón de comunicaciones seguras y dominio 07), identidad y credenciales de la aplicación (dominio 04) y detección y correlación (dominio 11) no se modelan aquí; solo se registra la dependencia.
- **`Baseline.md` y `contrato.json`:** se alinearon con `config.yaml` y `casos.json` en la ola 6; la fuente de verdad es `config.yaml`.
- **OSA:** SP-016 y SP-017 se leyeron en su tarjeta local; ver «Estándares y fundamentos técnicos».
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Inventariar los flujos entre la aplicación y la base y declarar una regla con origen, destino y puerto concretos.
2. Activar la denegación por defecto y el registro de denegaciones, con fallo cerrado y las interfaces por zona.
3. Bloquear IPv6 y los túneles mientras no se usen, y denegar la salida desde la zona de datos.
4. Exigir en la base autenticación propia, rol de mínimo privilegio y TLS.
5. Poner las reglas bajo aprobación, con responsable, plazo de revisión y registro de cada cambio.
6. Definir la alerta por ráfaga, la respuesta mínima y los siete campos del evento.
7. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-7, SC-7(5), AC-4, CM-7, CM-3, IA-5, AC-6, SC-8, SC-24, SI-4, SI-11, AU-12 y AU-3. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov no se leyó.
- [NIST SP 800-41 Rev.1](https://csrc.nist.gov/pubs/sp/800/41/r1/final) (Guidelines on Firewalls and Firewall Policy, septiembre de 2009): resumen ejecutivo y secciones 4.1.1, 4.1.2, 4.1.3, 4.3, 5.2.2, 5.2.3 y 5.5, leídas en el PDF de `nvlpubs.nist.gov` el 2026-12-23 (fuente no registrada). No se comprobó si existe una revisión posterior.
- [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) (Zero Trust Architecture): sección 2.1 (principios 2 y 3), leída en el PDF de `nvlpubs.nist.gov` el 2026-12-23 (fuente no registrada).
- [OSA SP-016 DMZ Module](../../../../osa/patterns/sp-016.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-016/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)) y [OSA SP-017 Secure Network Zone Module](../../../../osa/patterns/sp-017.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-017/), misma licencia): se leyeron las tarjetas locales; las páginas originales y la API no se leyeron. De SP-016, la amenaza T-DZ-007 (reglas de firewall mal configuradas que permiten el bypass; AC-04, CA-04, CA-05, AU-06) corresponde en parte con «Regla explícita app a base» (V02) por AC-04, y T-DZ-003 (movimiento lateral desde un host comprometido; AC-04, AC-06, SI-04, AU-06) con «Denegación por defecto» (V01), «Rol de base con privilegio mínimo» (V14) por AC-06 y «Alerta ante denegaciones repetidas» (V16) por SI-04. De SP-017, T-NZ-006 (reglas que se acumulan y crean caminos no previstos; CM-03, CM-06, AC-04, CA-07) corresponde con «Vigencia de la regla» (V07) y «Cambio de regla con aprobación y rastro» (V08) por CM-03; T-NZ-003 (salida de datos desde la capa de datos hacia Internet; AC-04, SC-07, AU-02, SI-04) con «Salida desde la zona de datos denegada» (V09). AU-06 (revisión de registros), CA-04, CA-05, CM-06, CA-07 y T-NZ-009 (salto de VLAN) no se modelan aquí. Sin correspondencia con V03, V05, V06, V10 a V13 y V15.
- Los demás valores (plazo de las reglas, umbral de la alerta y campos del evento) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo NIST SP 800-41 Rev.1, SP 800-207 y el catálogo OSCAL local. Current/Target/GAP corporativos no establecidos.
