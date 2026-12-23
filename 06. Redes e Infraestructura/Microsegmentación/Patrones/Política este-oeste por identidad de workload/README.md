# Política este-oeste por identidad de workload

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. La comunicación entre cargas de trabajo se permite por la identidad de cada una, con una política de denegación por defecto y un despliegue gradual.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-23, controles NIST SP 800-53 contrastados con el catálogo OSCAL 5.2.0; NIST SP 800-207 y las especificaciones SPIFFE X509-SVID y SPIFFE-ID leídos en su texto; tarjetas OSA SP-029 y SP-017 leídas por un agente (ola 6, tanda 2); sin revisión humana ni revisión independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Política por identidad, denegación por defecto, enforcement distribuido y despliegue de observar a imponer |
| Cobertura de la ola 6 | Además del alcance original: validación del certificado de identidad, vigencia corta y renovación, revocación inmediata, identidad exclusiva por carga, un solo sentido, mismo entorno, fallo cerrado del punto de decisión, observación mínima antes de imponer, cambio de política con aprobación, autorización propia del backend, campos del evento y respuesta mínima |
| Fuera de alcance | Segmentación de red perimetral (patrón «Firewall entre zona de aplicación y datos»), la emisión de identidades de workload en la plataforma en la nube (dominio 09, que aquí solo se registra como dependencia), la identidad de las personas (dominio 04) y el endurecimiento del host del punto de aplicación |

## Aplicabilidad

**Úsalo cuando:** las cargas de trabajo en una misma red se comunican libremente y una intrusión puede moverse lateralmente.

**No lo uses (o adáptalo) cuando:** no hay comunicación entre cargas de trabajo o es trivial.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Las cargas de trabajo comparten una red plana y se hablan libremente: quien compromete una sola puede moverse hacia el resto. Una política por dirección IP no ayuda, porque las direcciones cambian y se suplantan.

**La idea.** Cada carga recibe una identidad de vida corta y exclusiva, y el punto de aplicación decide por esa identidad verificada, con denegación por defecto, un solo sentido, el mismo entorno y fallo cerrado. La política se observa antes de imponerse, cambia con aprobación y el backend autoriza por su cuenta.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Cada workload recibe una identidad**

Un certificado de vida corta ligado al workload, no a la dirección IP.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph FRO["Workload frontend<br/>&nbsp;"]
  A["👤 Workload frontend<br/>identidad por carga"]
  SVD["🪪 Identidad del workload<br/>certificado corto"]
 end
 subgraph ENF["Enforcement distribuido<br/>&nbsp;"]
  B["🛡️ Enforcement distribuido<br/>política por identidad"]
 end
 subgraph IDN["Autoridad de identidad<br/>&nbsp;"]
  AUT["🪪 Autoridad de identidad<br/>revocación y raíces"]
 end
 SVD -->|"F05 · certificado corto del workload 🔒"| A
 B -.->|"F08 · estado de revocación y raíces"| AUT
 style FRO fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style ENF fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style IDN fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Identidad del workload → Workload frontend | Emisión de identidad | workload_id, certificado, vigencia | 🔒 confidencial | La identidad se emite a una sola carga, dura poco y se renueva antes de vencer. |
| F08 | Enforcement distribuido → Autoridad de identidad | Consulta a la autoridad de identidad | identidad, estado, raíces del dominio | 🔒 interno | El punto de aplicación consulta qué identidades se revocaron y qué raíces son de confianza. |

**2. El enforcement decide por identidad**

El punto de aplicación valida la identidad del origen y consulta la política origen → destino.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph FRO["Workload frontend<br/>&nbsp;"]
  A["👤 Workload frontend<br/>identidad por carga"]
 end
 subgraph ENF["Enforcement distribuido<br/>&nbsp;"]
  B["🛡️ Enforcement distribuido<br/>política por identidad"]
  POL{{"⚖️ Política por identidad<br/>origen → destino"}}
 end
 A -->|"F01 · conexión entre cargas"| B
 B -->|"F06 · ¿origen puede hablar con destino?"| POL
 B -->|"F03 · resultado"| A
 style FRO fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style ENF fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Workload frontend → Enforcement distribuido | TLS desde una carga con identidad | src_identity, dst_identity, port, environment, certificado | 🔒 interno | El punto de aplicación valida el certificado, toma la identidad del certificado y no de las etiquetas, comprueba la revocación, el entorno y el sentido, y consulta la política; si no puede consultarla, deniega. |
| F06 | Enforcement distribuido → Política por identidad | Consulta de política | origen, destino, puerto | 🔒 interno | Denegar por defecto. |
| F03 | Enforcement distribuido → Workload frontend | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Solo pasa lo permitido**

El tráfico permitido llega al backend; lo demás se descarta y se registra.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ENF["Enforcement distribuido<br/>&nbsp;"]
  B["🛡️ Enforcement distribuido<br/>política por identidad"]
 end
 subgraph BAC["Workload backend<br/>&nbsp;"]
  C[("⚙️ Workload backend<br/>autentica al servicio")]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · conexión permitida"| C
 B -->|"F04 · decisión y correlación"| L
 style ENF fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style BAC fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Enforcement distribuido → Workload backend | Conexión permitida con telemetría | policy_id, src, dst, port, decision, mode | 🔒 interno | El backend autentica al servicio y autoriza la operación; en la fase de observación la conexión pasa y queda registrada. |
| F04 | Enforcement distribuido → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, política, modo | 🔒 interno | El registro valida identidad, integridad y minimización. |

**4. La política cambia con control**

Un cambio de política necesita aprobación y deja un evento; no se pasa a imponer sin observar.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ENF["Enforcement distribuido<br/>&nbsp;"]
  POL{{"⚖️ Política por identidad<br/>origen → destino"}}
 end
 subgraph ADM["Administración de la política<br/>&nbsp;"]
  ADMN["🧑‍💼 Responsable de la política<br/>aprueba y cambia"]
 end
 ADMN -.->|"F07 · cambio de la política"| POL
 style ENF fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style ADM fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Responsable de la política → Política por identidad | Consola de administración de la política | autor, aprobación, regla, motivo | 🔒 interno | Un cambio exige aprobación registrada; una regla con origen o destino «cualquiera» se rechaza. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación · ⬜ Observabilidad · 🟦 Identidad · 🟨 Gobierno y decisión. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F08 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Workload frontend<br/>identidad por carga
 participant n_SVD as 🪪 Identidad del workload<br/>certificado corto
 participant n_B as 🛡️ Enforcement distribuido<br/>política por identidad
 participant n_POL as ⚖️ Política por identidad<br/>origen → destino
 participant n_C as ⚙️ Workload backend<br/>autentica al servicio
 participant n_L as 🗄️ Registro protegido
 participant n_AUT as 🪪 Autoridad de identidad<br/>revocación y raíces
 participant n_ADMN as 🧑‍💼 Responsable de la política<br/>aprueba y cambia
 rect rgb(224,242,254)
 Note over n_A,n_AUT: 1. Cada workload recibe una identidad
 n_SVD->>n_A: F05 · certificado corto del workload 🔒
 n_B-->>n_AUT: F08 · estado de revocación y raíces
 end
 rect rgb(236,253,245)
 Note over n_A,n_POL: 2. El enforcement decide por identidad
 n_A->>n_B: F01 · conexión entre cargas
 n_B->>n_POL: F06 · ¿origen puede hablar con destino?
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Solo pasa lo permitido
 n_B->>n_C: F02 · conexión permitida
 n_B->>n_L: F04 · decisión y correlación
 end
 rect rgb(245,243,255)
 Note over n_POL,n_ADMN: 4. La política cambia con control
 n_ADMN-->>n_POL: F07 · cambio de la política
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una conexión

La autoridad de identidad emite a cada carga un certificado exclusivo y de vida corta (F05) y la carga lo renueva a la mitad de su vigencia. El frontend intenta una conexión hacia el backend (F01). El punto de aplicación valida el certificado (cadena del dominio de confianza, hoja, una sola identidad, vigente), toma la identidad del certificado y nunca de una etiqueta, consulta si la identidad fue revocada (F08) y compara la política: denegación por defecto, un solo sentido, mismo entorno y puerto concreto (F06). Si no puede consultar la política, deniega. En la fase de observación la conexión pasa y queda registrada como «would-deny»; el paso a imposición exige al menos 14 días de observación (F02). El backend autoriza cada operación por su cuenta, aunque la política de red haya permitido el paso. El origen recibe solo el código, el correlation_id y la decisión (F03). Cada decisión deja un evento con ocho campos y su modo, sin credenciales, tokens ni contenido de la sesión (F04). La política cambia solo con una aprobación registrada (F07). Todos los valores son hipótesis de laboratorio.

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Dar identidad"]
  direction TB
  sp1[" "]:::sep
  c1_1["Identidad exclusiva por carga"]:::ctl
  c1_2["Vigencia del certificado de identidad"]:::ctl
  c1_3["Renovación antes del vencimiento"]:::ctl
  c1_4["Revocación inmediata de la identidad"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3 ~~~ c1_4
 end
 subgraph S2["2 · Decidir por identidad"]
  direction TB
  sp2[" "]:::sep
  c2_1["Política por identidad"]:::ctl
  c2_2["Validación del certificado de identidad"]:::ctl
  c2_3["Denegación por defecto"]:::ctl
  c2_4["Sentido de la regla"]:::ctl
  c2_5["Entorno en la política"]:::ctl
  c2_6["Fallo cerrado del punto de decisión"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3 ~~~ c2_4 ~~~ c2_5 ~~~ c2_6
 end
 subgraph S3["3 · Imponer con cuidado"]
  direction TB
  sp3[" "]:::sep
  c3_1["Despliegue de observar a imponer"]:::ctl
  c3_2["Observación mínima antes de imponer"]:::ctl
  c3_3["Cambio de política con aprobación y rastro"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
 end
 subgraph S4["4 · El backend decide también"]
  direction TB
  sp4[" "]:::sep
  c4_1["Autorización propia del backend"]:::ctl
  sp4 ~~~ c4_1
 end
 subgraph S5["5 · Registrar y responder"]
  direction TB
  sp5[" "]:::sep
  c5_1["Campos del evento de enforcement"]:::ctl
  c5_2["Datos excluidos del registro"]:::ctl
  c5_3["Respuesta mínima al origen"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/Validacion.md#v16" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c1_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c2_5 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c2_6 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/Validacion.md#v17" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/Validacion.md#v14" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Movimiento lateral hacia sistemas no relacionados"]:::amen
  g1_2["Una carga se hace pasar por otra cambiando una etiqueta"]:::amen
  g1_3["Imponer la política de golpe rompe servicios"]:::amen
  g1_4["El certificado de una carga robado se usa para suplantarla"]:::amen
  g1_5["Una carga comprometida sigue hablando hasta que vence su certificado"]:::amen
  g1_6["Dos cargas comparten la misma identidad"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-207 y SPIFFE con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SC-7(5)"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-4"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SC-7(21)"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · IA-9"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · IA-5"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · IA-4"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · SC-24"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_13["NIST SP 800-207 · microsegmentación, principios y despliegue (2.1, 3.1.2, 3.4.1 y 7.3.6)"]:::fund
  g2_14["SPIFFE · X509-SVID (5) y SPIFFE-ID (4.1.1)"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/Validacion.md#v16" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Dar identidad** — _¿Quién es cada carga?_<br>Si falla: etiquetas falsas, identidades compartidas o certificados robados.
- **2 · Decidir por identidad** — _¿Puede este origen hablar con este destino?_<br>Si falla: movimiento lateral, certificados inválidos, otro entorno o sentido inverso.
- **3 · Imponer con cuidado** — _¿Ya se observó lo suficiente?_<br>Si falla: cortes por imponer de golpe o con poca observación.
- **4 · El backend decide también** — _¿La red basta para dar acceso?_<br>Si falla: acceso a datos por estar permitido en la red.
- **5 · Registrar y responder** — _¿Qué se decidió y qué se dice?_<br>Si falla: sin trazabilidad, secretos en el registro o respuestas que enseñan la política.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Dar identidad | Identidad exclusiva por carga | [Validacion.md#v16](Validacion.md#v16) |
|  | Vigencia del certificado de identidad | [Validacion.md#v06](Validacion.md#v06) |
|  | Renovación antes del vencimiento | [Validacion.md#v07](Validacion.md#v07) |
|  | Revocación inmediata de la identidad | [Validacion.md#v08](Validacion.md#v08) |
| 2 · Decidir por identidad | Política por identidad | [Validacion.md#v02](Validacion.md#v02) |
|  | Validación del certificado de identidad | [Validacion.md#v05](Validacion.md#v05) |
|  | Denegación por defecto | [Validacion.md#v01](Validacion.md#v01) |
|  | Sentido de la regla | [Validacion.md#v09](Validacion.md#v09) |
|  | Entorno en la política | [Validacion.md#v10](Validacion.md#v10) |
|  | Fallo cerrado del punto de decisión | [Validacion.md#v11](Validacion.md#v11) |
| 3 · Imponer con cuidado | Despliegue de observar a imponer | [Validacion.md#v03](Validacion.md#v03) |
|  | Observación mínima antes de imponer | [Validacion.md#v15](Validacion.md#v15) |
|  | Cambio de política con aprobación y rastro | [Validacion.md#v12](Validacion.md#v12) |
| 4 · El backend decide también | Autorización propia del backend | [Validacion.md#v17](Validacion.md#v17) |
| 5 · Registrar y responder | Campos del evento de enforcement | [Validacion.md#v13](Validacion.md#v13) |
|  | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
|  | Respuesta mínima al origen | [Validacion.md#v14](Validacion.md#v14) |

**Riesgos cubiertos:** [Movimiento lateral hacia sistemas no relacionados](Validacion.md#v01) · [Una carga se hace pasar por otra cambiando una etiqueta](Validacion.md#v02) · [Imponer la política de golpe rompe servicios](Validacion.md#v03) · [El certificado de una carga robado se usa para suplantarla](Validacion.md#v06) · [Una carga comprometida sigue hablando hasta que vence su certificado](Validacion.md#v08) · [Dos cargas comparten la misma identidad](Validacion.md#v16)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-207 y SPIFFE con su texto):** [NIST SP 800-53 Rev.5 · SC-7(5)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-7(21)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-24](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-207 · microsegmentación, principios y despliegue (2.1, 3.1.2, 3.4.1 y 7.3.6)](README.md#estándares-y-fundamentos-técnicos) · [SPIFFE · X509-SVID (5) y SPIFFE-ID (4.1.1)](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Movimiento lateral hacia sistemas no relacionados | Denegación por defecto | Denegación por defecto | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Una carga se hace pasar por otra cambiando una etiqueta | Identidad verificada, no etiqueta declarada | Política por identidad | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Se acepta un certificado de otro dominio, de una CA o con varias identidades | Validar la cadena y la hoja del certificado | Validación del certificado de identidad | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Una carga de un entorno menos protegido alcanza cargas de producción | La política exige el mismo entorno | Entorno en la política | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Un backend comprometido inicia conexiones hacia el frontend | Regla de un solo sentido | Sentido de la regla | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | El servicio de política no responde y el tráfico pasa sin política | Fallo cerrado | Fallo cerrado del punto de decisión | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F05 | I · Divulgación de información | El certificado de una carga robado se usa para suplantarla | Vigencia corta | Vigencia del certificado de identidad | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F05 | D · Denegación de servicio | El certificado vence antes de renovarse y la carga queda incomunicada | Renovación a la mitad de la vigencia | Renovación antes del vencimiento | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F05 | S · Suplantación | Dos cargas comparten la misma identidad | Identidad exclusiva por carga | Identidad exclusiva por carga | [V16](Validacion.md#v16) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | Imponer la política de golpe rompe servicios | Observar antes de imponer | Despliegue de observar a imponer | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | Se pasa a imponer con una observación demasiado corta | Observación mínima antes de imponer | Observación mínima antes de imponer | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Permitir red no concede acceso a datos pero se asume que sí | El backend autoriza por su cuenta | Autorización propia del backend | [V17](Validacion.md#v17) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela qué política negó la conexión | Respuesta mínima; el detalle solo en el registro | Respuesta mínima al origen | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué se bloqueó y qué solo se observó | Evento correlacionado por decisión con ocho campos y el modo | Campos del evento de enforcement | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales, tokens o contenido de la sesión | Excluir credenciales, tokens y contenido de la sesión | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | Alguien agrega o amplía una regla sin aprobación | Cambio con aprobación y rastro | Cambio de política con aprobación y rastro | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F07 | R · Repudio | Un cambio de política no deja constancia de quién lo hizo | Evento con la referencia del autor y la política | Campos del evento de enforcement | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F08 | S · Suplantación | Una carga comprometida sigue hablando con su certificado hasta que vence | Revocación inmediata de la identidad | Revocación inmediata de la identidad | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio por flujo.** Siete de los ocho flujos llevan análisis STRIDE. F01 cruza del frontend, que no es confiable, al punto de aplicación y trae la identidad; F05 emite el material de identidad (un secreto); F08 consulta a la autoridad de identidad; F02 lleva la conexión permitida hacia el backend; F03 y F04 llevan lo que se dice al origen y lo que prueba la decisión; F07 es administrativo. F06 se declara sin análisis.

**Excepción de 8 flujos.** El patrón tiene 8 flujos, uno menos que el umbral de 9 de la medición. Los 8 son los caminos reales del patrón y no se agregó ninguno para llegar al umbral: cualquier flujo adicional sería un subflujo del mismo mensaje.

**Etiquetas y filas reasignadas.** La fila de F02 «Permitir red no concede acceso a datos pero se asume que sí» citaba «Política por identidad» (V02), que decide el paso y no la autorización del backend; ahora la sostiene «Autorización propia del backend» (V17). Las filas de F03 y F04 citaban «Datos excluidos del registro» (V04) para la respuesta de error y para el evento; ahora las sostienen «Respuesta mínima al origen» (V14) y «Campos del evento de enforcement» (V13), y V04 conserva la fila de credenciales, tokens y contenido de la sesión. La fila de F01 «Una carga se hace pasar por otra cambiando una etiqueta» conserva V02, pero su fundamento cambió: antes citaba SC-7(5) (denegar por defecto), que no trata de la identidad; ahora cita SP 800-207 (2.1 y 3.4.1) e IA-9. F05 no tenía análisis y ahora lleva tres filas (robo del certificado, vencimiento sin renovar e identidad compartida), porque emite un secreto. Los IDs F01 a F06 y V01 a V04 se conservaron; F07, F08 y V05 a V17 son nuevos.

### Flujos sin análisis STRIDE

- **F06 (consulta de política entre el punto de aplicación y el punto de decisión):** ocurre dentro de la zona del enforcement, sin cruzar un límite de confianza. No cumple ninguna de las condiciones de ADR-003: no es administrativo, y lleva identificadores de origen, destino y puerto que ya se validaron al emitir la identidad (F05) y al presentarla (F01), no credenciales ni datos sensibles; si la consulta se perdiera, el fallo se trata en F01 (V11). El cambio de la política se analiza en F07 y la falta de respuesta del punto de decisión en F01 (V11). Riesgo residual: una respuesta de política falsificada entre el punto de aplicación y el de decisión no tiene fila ni caso, y quien comprometa el host del enforcement puede alterar la política en memoria; su endurecimiento está fuera del alcance.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Workload frontend → Enforcement distribuido | TLS desde una carga con identidad | src_identity, dst_identity, port, environment, certificado | 🔒 interno | El punto de aplicación valida el certificado, toma la identidad del certificado y no de las etiquetas, comprueba la revocación, el entorno y el sentido, y consulta la política; si no puede consultarla, deniega. |
| F05 | Identidad del workload → Workload frontend | Emisión de identidad | workload_id, certificado, vigencia | 🔒 confidencial | La identidad se emite a una sola carga, dura poco y se renueva antes de vencer. |
| F06 | Enforcement distribuido → Política por identidad | Consulta de política | origen, destino, puerto | 🔒 interno | Denegar por defecto. |
| F02 | Enforcement distribuido → Workload backend | Conexión permitida con telemetría | policy_id, src, dst, port, decision, mode | 🔒 interno | El backend autentica al servicio y autoriza la operación; en la fase de observación la conexión pasa y queda registrada. |
| F03 | Enforcement distribuido → Workload frontend | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Enforcement distribuido → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, política, modo | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F07 | Responsable de la política → Política por identidad | Consola de administración de la política | autor, aprobación, regla, motivo | 🔒 interno | Un cambio exige aprobación registrada; una regla con origen o destino «cualquiera» se rechaza. |
| F08 | Enforcement distribuido → Autoridad de identidad | Consulta a la autoridad de identidad | identidad, estado, raíces del dominio | 🔒 interno | El punto de aplicación consulta qué identidades se revocaron y qué raíces son de confianza. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"src_identity": "frontend", "dst_identity": "backend", "port": 8443, "environment": "prod", "decision": "allow", "policy_id": "P-frontend-backend-8443", "mode": "enforce"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Denegación por defecto | `deny` | Enforcement distribuido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7(5): denegar el tráfico de comunicaciones por defecto y permitirlo por excepción. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-4: aplicar las autorizaciones aprobadas para controlar el flujo de información dentro del sistema y entre sistemas conectados. Cobertura parcial: no dice que se deniegue por defecto. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · una empresa puede colocar recursos individuales o grupos de recursos relacionados en un segmento de red propio, protegido por un componente de puerta de enlace que actúa como punto de aplicación de la política, o aplicar la microsegmentación en el propio equipo con agentes o firewalls (sección 3.1.2) Cobertura parcial: describe los puntos de aplicación por recurso y no pide denegar por defecto; ese apoyo está en SC-7(5) y AC-4. (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; el enlace es el de csrc.nist.gov) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Política por identidad | `identidad de workload` | Enforcement distribuido | [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · el acceso a los recursos lo determina una política dinámica que incluye el estado observable de la identidad del cliente, la aplicación o el servicio y el activo que solicita (sección 2.1, principio 4); la empresa debe distinguir los activos por credenciales emitidas por ella y no por información que no puede autenticarse, como las direcciones MAC, que pueden suplantarse (sección 3.4.1, requisito 2) (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; el enlace es el de csrc.nist.gov); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-9: identificar y autenticar de forma única los servicios que defina la organización antes de establecer comunicaciones con dispositivos, usuarios u otros servicios o aplicaciones. Cobertura parcial: no dice cómo se obtiene la identidad. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Despliegue de observar a imponer | `por fases` | Enforcement distribuido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: revisar los cambios de configuración propuestos y aprobarlos o rechazarlos con consideración explícita del impacto en la seguridad y la privacidad. Cobertura parcial: no menciona la observación previa. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · los administradores pueden querer operar al principio en un modo de observación y monitoreo, porque pocos conjuntos de políticas están completos en su primera iteración; el flujo puede operarse un tiempo en modo solo de informes, en el que se concede el acceso a la mayoría de las solicitudes y se comparan los registros con la política inicial (sección 7.3.6) (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; el enlace es el de csrc.nist.gov) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales, tokens y contenido de la sesión` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros deben establecer qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados. Cobertura parcial: dice qué debe contener un registro, no qué excluir. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Validación del certificado de identidad | `cadena del dominio de confianza y hoja válida` | Identidad del workload | [SPIFFE X509-SVID](https://github.com/spiffe/spiffe/blob/main/standards/X509-SVID.md) · la validación sigue la validación estándar de la ruta de RFC 5280; el validador DEBE comprobar que el campo cA de las restricciones básicas es falso y que keyCertSign y cRLSign no están activos, que el esquema del identificador es spiffe y que tiene una ruta no raíz; los certificados con más de un URI SAN DEBEN rechazarse (secciones 5.1 y 5.2) (contrastada con el texto de la especificación en su repositorio público, leído el 2026-12-23 en raw.githubusercontent.com; el prefijo github.com/spiffe/spiffe está registrado en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5: gestionar los autenticadores del sistema, entre otras cosas verificando la identidad de quien los recibe y asegurando que tengan fuerza suficiente para el uso previsto. Cobertura parcial: no trata de la validación de la ruta. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Vigencia del certificado de identidad | `60 minutos` | Identidad del workload | [SPIFFE-ID](https://github.com/spiffe/spiffe/blob/main/standards/SPIFFE-ID.md) · los SVID son válidos por un tiempo limitado, principalmente para reducir la probabilidad de que una clave se comprometa y el daño asociado (sección 4.1.1) Cobertura parcial: no fija una duración; los 60 minutos son un valor de laboratorio. (contrastada con el texto de la especificación en su repositorio público, leído el 2026-12-23 en raw.githubusercontent.com; el prefijo github.com/spiffe/spiffe está registrado en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5: cambiar o renovar los autenticadores con la periodicidad que defina la organización o cuando ocurran los eventos que defina. Cobertura parcial: no fija la periodicidad. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Renovación antes del vencimiento | `a la mitad de la vigencia` | Identidad del workload | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5: cambiar o renovar los autenticadores con la periodicidad que defina la organización. Cobertura parcial: no dice cuándo renovar dentro de la vigencia; la mitad es un valor de laboratorio. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Revocación inmediata de la identidad | `inmediata` | Identidad del workload | [SPIFFE-ID](https://github.com/spiffe/spiffe/blob/main/standards/SPIFFE-ID.md) · cambiar o revocar una afirmación de un SVID en un sistema vivo es lento, porque primero deben vencer todos los SVID con la afirmación anterior (sección 4.1.1) Cobertura parcial: no define un mecanismo de revocación. (contrastada con el texto de la especificación en su repositorio público, leído el 2026-12-23 en raw.githubusercontent.com; el prefijo github.com/spiffe/spiffe está registrado en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5: establecer e implementar procedimientos administrativos para los autenticadores perdidos, comprometidos o dañados y para revocar los autenticadores. Cobertura parcial: es general. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · la autenticación y la autorización de los recursos son dinámicas y se aplican estrictamente antes de permitir el acceso, en un ciclo constante de reevaluar la confianza en la comunicación en curso (sección 2.1, principio 6) (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; el enlace es el de csrc.nist.gov) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Sentido de la regla | `un solo sentido` | Enforcement distribuido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-4: aplicar las autorizaciones aprobadas para controlar el flujo de información entre sistemas conectados. Cobertura parcial: no habla del sentido de la conexión. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Entorno en la política | `mismo entorno` | Enforcement distribuido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7(21): emplear mecanismos de protección de frontera para aislar los componentes del sistema que defina la organización. Cobertura parcial: no menciona entornos. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Fallo cerrado del punto de decisión | `denegar` | Enforcement distribuido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-24: fallar a un estado conocido ante los fallos que defina la organización en los componentes indicados. Cobertura parcial: no dice que el estado conocido deba ser cerrado. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Cambio de política con aprobación y rastro | `aprobado y registrado` | Enforcement distribuido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: revisar los cambios de configuración propuestos y aprobarlos o rechazarlos con consideración explícita del impacto en la seguridad y la privacidad, y conservar los registros de los cambios. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
| Campos del evento de enforcement | `ocho campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros deben establecer el tipo de evento, cuándo y dónde ocurrió, la fuente, el resultado y la identidad de los sujetos u objetos asociados. Cobertura parcial: los ocho campos concretos son criterio del patrón. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría con el contenido definido en AU-3 para los eventos que el sistema puede auditar. Cobertura parcial: no fija campos. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
| Respuesta mínima al origen | `sin detalle` | Enforcement distribuido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error que den la información necesaria para corregir el fallo sin revelar información que se pueda explotar. Cobertura parcial: no habla de microsegmentación. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V14 |
| Observación mínima antes de imponer | `14 días` | Enforcement distribuido | [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · el flujo de trabajo puede operarse en modo solo de informes durante un tiempo para asegurarse de que las políticas son efectivas y viables, y para conocer la línea base de solicitudes de acceso, comportamiento y patrones de comunicación (sección 7.3.6) Cobertura parcial: no fija una duración; los 14 días son un valor de laboratorio. (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; el enlace es el de csrc.nist.gov) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V15 |
| Identidad exclusiva por carga | `requerida` | Identidad del workload | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-4: gestionar los identificadores del sistema, entre otras cosas asignando el identificador a la persona, el grupo, el rol, el servicio o el dispositivo previsto. Cobertura parcial: no dice que dos cargas no puedan compartir un identificador. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V16 |
| Autorización propia del backend | `requerida` | Workload backend | [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · el acceso a los recursos individuales se concede por sesión y la autenticación y autorización de un recurso no conceden acceso automático a otro (sección 2.1, principio 3) (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; el enlace es el de csrc.nist.gov); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema. Cobertura parcial: es general. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V17 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; no se leyó la página de csrc.nist.gov de SP 800-53. NIST SP 800-207 (agosto de 2020) se leyó el 2026-12-23 en su PDF de `nvlpubs.nist.gov` (fuente no registrada; csrc.nist.gov sí está registrada y es el enlace): secciones 2.1, 3.1.2, 3.4.1 y 7.3.6. SPIFFE X509-SVID (secciones 5.1 y 5.2) y SPIFFE-ID (4.1.1) se leyeron el 2026-12-23 en `raw.githubusercontent.com` (el prefijo `github.com/spiffe/spiffe` está registrado en `sources.json`). Donde la fuente dice «should», «must» o «may», la cláusula lo conserva («debería», «debe», «puede»). Los parámetros con valor o mecanismo propio del patrón llevan la etiqueta «hipótesis».

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Denegación por defecto | SC-7(5), AC-4 y SP 800-207 (3.1.2). 3.1.2 describe los puntos de aplicación por recurso y no dice «denegar por defecto» con esas palabras |
| Política por identidad | SP 800-207 (2.1, principio 4, y 3.4.1, requisito 2) e IA-9. **Corrección:** la versión anterior citaba SC-7(5), que trata de denegar por defecto |
| Despliegue de observar a imponer | SP 800-207 (7.3.6) describe el modo solo de informes; CM-3 no menciona la observación |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe contener un registro, no qué excluir |
| Validación del certificado de identidad | SPIFFE X509-SVID (5.1 y 5.2). Es la regla de SPIFFE; el patrón la usa como modelo de validación de un certificado de workload y no exige SPIFFE |
| Vigencia del certificado de identidad | **Hipótesis (valor).** SPIFFE-ID (4.1.1) dice que los SVID duran un tiempo limitado para reducir el daño de una clave comprometida, sin fijar una duración; los 60 minutos y el tope de 5 a 1440 minutos del test son de laboratorio |
| Renovación antes del vencimiento | **Hipótesis (valor).** IA-5 pide renovar con la periodicidad que defina la organización; la mitad de la vigencia y el tope de 0,3 a 0,9 del test son de laboratorio |
| Revocación inmediata de la identidad | **Hipótesis.** SPIFFE-ID (4.1.1) advierte de que cambiar o revocar una afirmación es lento porque los SVID deben vencer; ningún texto leído define el mecanismo de revocación inmediata |
| Sentido de la regla | **Hipótesis.** AC-4 no habla del sentido de la conexión |
| Entorno en la política | **Hipótesis.** SC-7(21) trata de aislar componentes; no menciona entornos |
| Fallo cerrado del punto de decisión | **Hipótesis.** SC-24 pide fallar a un estado conocido sin decir cuál |
| Cambio de política con aprobación y rastro | CM-3 |
| Campos del evento de enforcement | **Hipótesis (valor).** AU-3 y AU-12; los ocho campos son criterio del patrón |
| Respuesta mínima al origen | **Hipótesis.** SI-11 no habla de microsegmentación |
| Observación mínima antes de imponer | **Hipótesis (valor).** SP 800-207 (7.3.6) no fija una duración; los 14 días y el tope de 7 a 90 días del test son de laboratorio |
| Identidad exclusiva por carga | **Hipótesis.** IA-4 trata de asignar el identificador a quien corresponde; no dice que dos cargas no puedan compartirlo |
| Autorización propia del backend | SP 800-207 (2.1, principio 3) y AC-3 son generales |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Denegación por defecto | `deny` | toda conexión entre cargas que no coincide con una regla explícita se deniega | Una carga comprometida alcanza sistemas sin relación con ella (movimiento lateral). | Los flujos legítimos no declarados fallan al imponer; por eso se observan antes (V03). | V01 |
| Política por identidad | `identidad de workload` | la política se evalúa sobre la identidad verificada del workload; una etiqueta, una dirección o un nombre declarados por la carga no cuentan | Una carga se hace pasar por otra cambiando una etiqueta o usando una dirección. | Las cargas sin identidad emitida no pueden hablar con nadie hasta obtenerla. | V02 |
| Despliegue de observar a imponer | `por fases` | en la fase de observación no se bloquea y cada conexión que se denegaría se registra; en la fase de imposición se bloquea | Imponer la política de golpe corta servicios que nadie había declarado. | Observar demasiado tiempo deja la red abierta; el plazo mínimo y el máximo se fijan por servicio. | V03 |
| Datos excluidos del registro | `credenciales, tokens y contenido de la sesión` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido de la sesión | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Validación del certificado de identidad | `cadena del dominio de confianza y hoja válida` | el punto de aplicación acepta un certificado solo si su cadena llega a la raíz del dominio de confianza, está vigente, es un certificado hoja y tiene exactamente una identidad | Se acepta un certificado de otro dominio, de una CA intermedia o con varias identidades. | Cada cambio de raíz exige distribuir el nuevo conjunto de raíces a todos los puntos de aplicación. | V05 |
| Vigencia del certificado de identidad | `60 minutos` | el certificado de una carga dura 60 minutos; la autoridad de identidad recorta cualquier vigencia pedida mayor | Un certificado robado sirve para suplantar a la carga durante días. | Vigencias muy cortas aumentan la carga de la autoridad de identidad y los fallos por relojes desajustados. | V06 |
| Renovación antes del vencimiento | `a la mitad de la vigencia` | la carga renueva su certificado cuando pasó la mitad de su vigencia, con margen para reintentar antes de vencer | El certificado vence antes de renovarse y la carga queda sin comunicación. | Renovar muy pronto multiplica las emisiones. | V07 |
| Revocación inmediata de la identidad | `inmediata` | una identidad revocada se rechaza en el siguiente intento de conexión, sin esperar a que venza su certificado | Una carga comprometida sigue hablando hasta que vence su certificado. | Una lista de revocación inalcanzable corta conexiones legítimas o, si se ignora, deja pasar las revocadas. | V08 |
| Sentido de la regla | `un solo sentido` | la regla permite que el frontend inicie conexiones hacia el backend; el backend no puede iniciar conexiones hacia el frontend | Un backend comprometido llega al frontend y a lo que éste alcanza. | Los llamados de retorno (callbacks) del backend necesitan su propia regla. | V09 |
| Entorno en la política | `mismo entorno` | una carga solo se comunica con cargas de su mismo entorno (producción con producción, desarrollo con desarrollo) | Una carga de desarrollo, menos protegida, alcanza datos de producción. | Los flujos entre entornos (despliegue, pruebas) necesitan una excepción explícita. | V10 |
| Fallo cerrado del punto de decisión | `denegar` | si el punto de aplicación no puede consultar la política, la conexión se deniega | Una caída del servicio de política deja pasar todo el tráfico. | La caída del servicio de política corta las conexiones nuevas; se compensa con una copia local de la política y con redundancia. | V11 |
| Cambio de política con aprobación y rastro | `aprobado y registrado` | ningún cambio de la política se aplica sin una aprobación registrada con su autor; una regla con origen o destino «cualquiera» se rechaza | Alguien agrega una regla amplia sin aprobación y nadie lo advierte. | El proceso de aprobación retrasa los cambios urgentes; se define una vía de emergencia con revisión posterior. | V12 |
| Campos del evento de enforcement | `ocho campos` | cada decisión y cada cambio de política deja un evento con marca de tiempo, correlation_id, referencia del sujeto, decisión, motivo, versión de política, política aplicada y modo (observación o imposición) | No se puede distinguir lo que se bloqueó de lo que solo se observó, ni quién cambió la política. | Más campos aumentan el volumen y el cuidado con los datos personales. | V13 |
| Respuesta mínima al origen | `sin detalle` | el origen recibe solo el código, el correlation_id y la decisión; la política que negó queda en el registro | La respuesta enseña qué identidades y reglas existen y ayuda a mapear la red. | Quien depura necesita el registro para conocer la política. | V14 |
| Observación mínima antes de imponer | `14 días` | el paso a imposición exige al menos 14 días de observación; con menos se rechaza | Se impone una política con una observación demasiado corta y se cortan flujos que ocurren una vez al mes. | Una observación larga mantiene la red abierta más tiempo. | V15 |
| Identidad exclusiva por carga | `requerida` | cada carga recibe su propia identidad; la autoridad no emite la misma identidad a dos cargas | Dos cargas con la misma identidad se confunden y el compromiso de una afecta a la otra. | Las cargas con muchas réplicas necesitan una identidad por servicio, no por réplica; se decide el nivel. | V16 |
| Autorización propia del backend | `requerida` | el backend autoriza cada operación por su cuenta; que la política de red permita la conexión no concede acceso a los datos | Se asume que quien llega al backend puede usar todas sus operaciones. | Cada operación necesita su regla de autorización en el backend. | V17 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Enforcement distribuido | [Parámetros del componente](config.yaml) | [Denegación por defecto](Validacion.md#v01)<br>[Política por identidad](Validacion.md#v02)<br>[Despliegue de observar a imponer](Validacion.md#v03)<br>[Sentido de la regla](Validacion.md#v09)<br>[Entorno en la política](Validacion.md#v10)<br>[Fallo cerrado del punto de decisión](Validacion.md#v11)<br>[Cambio de política con aprobación y rastro](Validacion.md#v12)<br>[Respuesta mínima al origen](Validacion.md#v14)<br>[Observación mínima antes de imponer](Validacion.md#v15) |
| Identidad del workload | [Parámetros del componente](config.yaml) | [Validación del certificado de identidad](Validacion.md#v05)<br>[Vigencia del certificado de identidad](Validacion.md#v06)<br>[Renovación antes del vencimiento](Validacion.md#v07)<br>[Revocación inmediata de la identidad](Validacion.md#v08)<br>[Identidad exclusiva por carga](Validacion.md#v16) |
| Workload backend | [Parámetros del componente](config.yaml) | [Autorización propia del backend](Validacion.md#v17) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del evento de enforcement](Validacion.md#v13) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado. El script define las verificaciones de las reglas, de parámetro a caso y de coherencia. |
| [`pruebas/test_microsegmentacion_simulado.py`](pruebas/test_microsegmentacion_simulado.py) | Escrito a mano, no generado. Levanta un punto de aplicación de microsegmentación simulado en 127.0.0.1 que lee `config.yaml`: implementa en pocas líneas la validación del certificado, la identidad por certificado y no por etiqueta, la revocación, el entorno, el sentido, la denegación por defecto con una regla, el fallo cerrado, la fase de observación con «would-deny», el paso a imposición con observación mínima, la vigencia y la renovación del certificado, la identidad exclusiva, el cambio de política con aprobación, la autorización del backend, la respuesta mínima y el evento de cada decisión. Comprueba el criterio de V01 a V17 y que cada variante defectuosa (un valor relajado) lo incumpla. No hay agente, malla, autoridad de identidad ni red reales y no genera tráfico: todo es memoria, como máximo 5 llamadas sueltas por caso, y los certificados son diccionarios. El cliente HTTP del test ignora `HTTP_PROXY`. | Propuesto, sintético, no ejecutado. |

Casos que siguen en parte manuales contra un entorno real (modo «Parcial»): el enforcement y la red reales (V01, V02, V09, V10, V11), la validación real de la ruta (V05), la autoridad de identidad y el agente reales (V06, V07, V08, V16), la telemetría real (V03, V15), el registro real (V04, V13), el sistema de cambios real (V12), la aplicación real (V14) y el backend real (V17). Ninguna prueba de este patrón, simulada o manual, debe generar tráfico contra redes o servicios ajenos ni contra producción.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_microsegmentacion_simulado.py -v   # offline, simulador en 127.0.0.1
```

## Operación y escenarios de fallo

- Agente o punto de decisión caído: las conexiones nuevas se deniegan (V11); se compensa con redundancia y con una copia local de la política, no abriendo el paso.
- Flujo nuevo: se agrega a la política con un cambio aprobado (V12) y se observa antes de imponer (V03 y V15).
- Identidad comprometida: se revoca y se rechaza en el siguiente intento (V08); la vigencia corta limita lo que un certificado robado permite (V06).
- Autoridad de identidad caída: las cargas no pueden renovar; la renovación a la mitad de la vigencia deja margen para reintentar antes del vencimiento (V07).
- Reloj desajustado en una carga: los certificados de vida corta fallan; se vigila la hora de las cargas.
- Réplicas de un mismo servicio: se decide si la identidad es por servicio o por réplica (V16).

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; NIST SP 800-207 y SPIFFE con su texto (ver «Qué respalda cada cita y qué falta»). OWASP no se cita: ningún texto de OWASP leído trata este patrón. De SP 800-207 solo se leyeron las secciones citadas.
- **Valores:** los 60 minutos, la mitad de la vigencia, los 14 días y todos los valores de `config.yaml` son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo, escucha solo en 127.0.0.1 y no representa a ningún producto ni a SPIFFE.
- **Revocación:** el modelo supone una consulta inmediata a la autoridad de identidad; ningún texto leído define cómo hacerlo ni qué hacer si la consulta falla.
- **Host del punto de aplicación:** quien lo comprometa puede alterar la política en memoria (F06); su endurecimiento está fuera de alcance.
- **Dependencia de otros dominios:** la emisión de la identidad del workload en la plataforma en la nube (dominio 09) y la identidad de las personas (dominio 04) no se modelan aquí; solo se registra la dependencia.
- **`Baseline.md` y `contrato.json`:** se alinearon con `config.yaml` y `casos.json` en la ola 6; la fuente de verdad es `config.yaml`.
- **OSA:** SP-029 y SP-017 se leyeron en su tarjeta local; ver «Estándares y fundamentos técnicos».
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Inventariar las cargas y asignar a cada una una identidad exclusiva con un certificado de vida corta.
2. Activar el punto de aplicación en modo observación y revisar los flujos que se habrían denegado.
3. Declarar las reglas con un solo sentido, el mismo entorno y puertos concretos, con cambios aprobados.
4. Pasar a imposición tras la observación mínima, con fallo cerrado y revocación inmediata.
5. Exigir en cada backend su propia autorización.
6. Definir la respuesta mínima y los ocho campos del evento.
7. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-7(5), AC-4, SC-7(21), IA-9, IA-5, IA-4, AC-3, CM-3, SC-24, SI-11, AU-12 y AU-3. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov no se leyó.
- [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) (Zero Trust Architecture): secciones 2.1 (principios 3, 4 y 6), 3.1.2, 3.4.1 (requisito 2) y 7.3.6, leídas en el PDF de `nvlpubs.nist.gov` el 2026-12-23 (fuente no registrada).
- [SPIFFE X509-SVID](https://github.com/spiffe/spiffe/blob/main/standards/X509-SVID.md) (secciones 5.1 y 5.2) y [SPIFFE-ID](https://github.com/spiffe/spiffe/blob/main/standards/SPIFFE-ID.md) (sección 4.1.1): leídos en el repositorio público de SPIFFE el 2026-12-23. No se leyeron la Workload API ni las demás secciones.
- [OSA SP-029 Zero Trust Architecture](../../../../osa/patterns/sp-029.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-029/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)) y [OSA SP-017 Secure Network Zone Module](../../../../osa/patterns/sp-017.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-017/), misma licencia): se leyeron las tarjetas locales; las páginas originales y la API no se leyeron. De SP-029, la amenaza T-ZTA-001 (movimiento lateral tras una brecha del perímetro; SC-07, SC-32, AC-03, AC-04) corresponde con «Denegación por defecto» (V01) y «Autorización propia del backend» (V17) por AC-03 y AC-04; T-ZTA-002 (robo y repetición de credenciales; IA-02, IA-05, SC-08, AC-12) con «Vigencia del certificado de identidad» (V06) y «Revocación inmediata de la identidad» (V08) por IA-05; T-ZTA-010 (elusión del punto de aplicación; CA-02, SA-08, SC-07, SI-04) en parte con «Fallo cerrado del punto de decisión» (V11) por SC-07. De SP-017, T-NZ-001 (movimiento lateral en una red plana; SC-07, AC-04, SC-32, SI-04) corresponde con V01 y T-NZ-006 (acumulación de reglas; CM-03, CM-06, AC-04, CA-07) con «Cambio de política con aprobación y rastro» (V12) por CM-03. SC-32 (partición del sistema), SI-04, AU-06, AC-12, CA-02, CA-07 y SA-08 no se modelan aquí. Sin correspondencia con V03, V04, V05, V07, V09, V10 y V13 a V16.
- Los demás valores (vigencia, renovación, observación y campos del evento) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo NIST SP 800-207, las especificaciones SPIFFE citadas y el catálogo OSCAL local. Current/Target/GAP corporativos no establecidos.
