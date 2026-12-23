# Política declarativa de admisión

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Una política declarativa y versionada decide si un cambio se admite, y el punto de aplicación bloquea y registra con correlación.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-23, controles NIST SP 800-53 contrastados con el catálogo OSCAL 5.2.0, páginas de Kubernetes (Validating Admission Policy) y de Open Policy Agent (pruebas, registros de decisión, seguridad y paquetes) leídas en sus hosts, ambos registrados en `sources.json`, y tarjeta OSA SP-011 leída por un agente (ola 4, tanda 3); sin revisión humana ni revisión independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Política versionada, pruebas de la política, decisión por regla y aplicación en el punto de admisión |
| Cobertura de la ola 4 | Además del alcance original: aprobación del cambio de la política por otra persona, paquete firmado, versión y regla en cada decisión, canal autenticado con el motor, objeto evaluado tomado de la solicitud, denegación si falta un parámetro, excepciones con alcance, responsable, vencimiento y aprobador distinto, respuesta mínima y registro de solo adición |
| Fuera de alcance | Definición de qué políticas debe tener la organización (dominio 01), el pipeline que valida y prueba las políticas (dominio 07), la admisión específica de Kubernetes y de contenedores (patrones de Kubernetes y de Seguridad de Contenedores) y el registro de cambios de la organización (dominio 11) |

## Aplicabilidad

**Úsalo cuando:** las reglas de seguridad de infraestructura viven en documentos y se aplican a mano o por revisión.

**No lo uses (o adáptalo) cuando:** hay muy pocas reglas y una revisión manual con evidencia.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Una regla dice «los almacenamientos no deben ser públicos», pero solo está en un documento. Un cambio de laboratorio la incumple y se despliega porque nadie lo revisa. Al implementarla como código surgen otros fallos: una regla mal escrita deja pasar casi todo y nadie lo nota porque no tiene pruebas, un solicitante declara datos que la regla toma como ciertos, un paquete alterado se activa, o una excepción sin vencimiento exime a un equipo para siempre.

**La idea.** La regla se expresa como política versionada, firmada y con pruebas que permiten y que deniegan. El motor evalúa el objeto real de la solicitud, autentica a quien lo consulta y fija él mismo la versión que decide. El punto de aplicación consulta al motor para cada cambio: si la regla deniega, bloquea y registra con una correlación; si el motor no responde o falta un parámetro, esa regla deniega. Un cambio de la política o una excepción necesita la aprobación de otra persona, y la excepción tiene responsable, alcance y vencimiento. El registro es de solo adición y no guarda credenciales ni tokens.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se solicita crear o cambiar un recurso**

El solicitante envía la definición del recurso al punto de aplicación.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SOL["Solicitante de recurso<br/>&nbsp;"]
  A["👤 Solicitante de recurso<br/>propone un recurso"]
 end
 subgraph MOT["Motor de políticas<br/>&nbsp;"]
  B["🛡️ Motor de políticas<br/>regla versionada y probada"]
 end
 A -.->|"F01 · objeto y contexto 🔒"| B
 style SOL fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style MOT fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Solicitante de recurso → Motor de políticas | JSON del objeto y su contexto | kind, public_access, namespace, policy_version, subject_ref | 🔒 identidad | El motor autentica al cliente, evalúa el objeto de la solicitud y la regla versionada que él fija; el punto de aplicación verifica la decisión y maneja la indisponibilidad. |

**2. El motor evalúa la política**

Compara la definición con la política versionada y las excepciones vigentes.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph MOT["Motor de políticas<br/>&nbsp;"]
  B["🛡️ Motor de políticas<br/>regla versionada y probada"]
  POL[/"📜 Política declarativa versionada"/]
  EXC[/"📝 Excepción acotada"/]
  APR["👤 Aprobador<br/>aprueba cambios y excepciones"]
 end
 B -->|"F05 · leer política versionada"| POL
 B -->|"F06 · buscar excepción vigente"| EXC
 APR -.->|"F07 · aprobar cambio o excepción 🔒"| B
 style MOT fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Motor de políticas → Política declarativa versionada | Lectura de política | policy_version, firma del paquete, parámetros de la política | 🔒 interno | Solo políticas aprobadas, con paquete firmado y parámetros presentes |
| F06 | Motor de políticas → Excepción acotada | Consulta de excepción | recurso, alcance, responsable, vencimiento | 🔒 interno | Excepción vencida: no aplica; solo con responsable, alcance acotado y aprobación de otra persona |
| F07 | Aprobador → Motor de políticas | Aprobación en el plano de gestión de políticas, con la misma ruta de autenticación que cualquier sesión | approval_id, approver_ref, change_ref | 🔒 identidad | El motor exige un aprobador distinto del solicitante, con su propia sesión, antes de activar una versión o una excepción, y registra a ambos. |

**3. El punto de aplicación obedece**

Admite o rechaza y devuelve el motivo.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SOL["Solicitante de recurso<br/>&nbsp;"]
  A["👤 Solicitante de recurso<br/>propone un recurso"]
 end
 subgraph MOT["Motor de políticas<br/>&nbsp;"]
  B["🛡️ Motor de políticas<br/>regla versionada y probada"]
 end
 subgraph PUN["Punto de aplicación<br/>&nbsp;"]
  C[("⚙️ Punto de aplicación<br/>bloquea o admite")]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · decisión"| C
 B -->|"F03 · resultado"| A
 B -.->|"F04 · decisión y correlación"| L
 style SOL fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style MOT fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style PUN fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Motor de políticas → Punto de aplicación | Respuesta de decisión | allow, reason, policy_version | 🔒 interno | El punto de aplicación bloquea el cambio y registra la correlación. |
| F03 | Motor de políticas → Solicitante de recurso | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Motor de políticas → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, regla | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación. Flechas: línea punteada azul = consulta de identidad · línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F07 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Solicitante de recurso<br/>propone un recurso
 participant n_B as 🛡️ Motor de políticas<br/>regla versionada y probada
 participant n_POL as 📜 Política declarativa versionada
 participant n_EXC as 📝 Excepción acotada
 participant n_APR as 👤 Aprobador<br/>aprueba cambios y excepciones
 participant n_C as ⚙️ Punto de aplicación<br/>bloquea o admite
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se solicita crear o cambiar un recurso
 n_A-->>n_B: F01 · objeto y contexto 🔒
 end
 rect rgb(236,253,245)
 Note over n_B,n_APR: 2. El motor evalúa la política
 n_B->>n_POL: F05 · leer política versionada
 n_B->>n_EXC: F06 · buscar excepción vigente
 n_APR-->>n_B: F07 · aprobar cambio o excepción 🔒
 end
 rect rgb(255,244,229)
 Note over n_A,n_L: 3. El punto de aplicación obedece
 n_B->>n_C: F02 · decisión
 n_B->>n_A: F03 · resultado
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una petición

Una persona propone una versión nueva de la política; el pipeline comprueba que sus reglas tengan casos que permiten y que deniegan (dominio 07), otra persona la aprueba (F07) y solo se activa un paquete con firma válida (F05). Cuando alguien propone un objeto (F01), el motor autentica al cliente, evalúa el objeto de la solicitud, no lo que el solicitante declare, y fija él mismo la versión de la política que decide. Si falta el parámetro que la regla necesita o el motor no responde, esa regla deniega (F02). Una excepción vigente, con responsable, alcance de un recurso o espacio de nombres y vencimiento, aprobada por otra persona (F07), exime al objeto mientras dure (F06). El rechazo vuelve al origen solo con el identificador de correlación, la decisión y un código de motivo (F03). El registro guarda cada decisión con la versión y la regla, sin credenciales ni tokens, y solo admite adición (F04).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Escribir la regla"]
  direction TB
  sp1[" "]:::sep
  c1_1["Pruebas de política obligatorias"]:::ctl
  c1_2["Aprobación del cambio de la política por otra persona"]:::ctl
  c1_3["Firma verificada del paquete de política"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3
 end
 subgraph S2["2 · Imponer"]
  direction TB
  sp2[" "]:::sep
  c2_1["Modo de aplicación en laboratorio"]:::ctl
  c2_2["Canal autenticado con el motor"]:::ctl
  c2_3["TLS con verificación del servidor"]:::ctl
  c2_4["Objeto evaluado tomado de la solicitud"]:::ctl
  c2_5["Acción si falta el parámetro de la política"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3 ~~~ c2_4 ~~~ c2_5
 end
 subgraph S3["3 · Fallar con criterio"]
  direction TB
  sp3[" "]:::sep
  c3_1["Denegación por defecto para esta regla"]:::ctl
  c3_2["Excepción con alcance, responsable y vencimiento"]:::ctl
  c3_3["Aprobación de excepciones por otra persona"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
 end
 subgraph S4["4 · Responder y registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Respuesta mínima al origen"]:::ctl
  c4_2["Versión de política y regla en cada decisión"]:::ctl
  c4_3["Datos excluidos del registro"]:::ctl
  c4_4["Registro de solo adición"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3 ~~~ c4_4
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c2_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c2_5 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/Validacion.md#v14" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un objeto que incumple la regla se admite"]:::amen
  g1_2["Una regla mal escrita deja pasar casi todo"]:::amen
  g1_3["El motor no responde y se admite todo"]:::amen
  g1_4["No se sabe qué versión de la política ni qué regla decidió"]:::amen
  g1_5["Se activa una versión o un paquete de política no aprobado"]:::amen
  g1_6["La regla evalúa lo que declara el solicitante"]:::amen
  g1_7["Una excepción sin vencimiento exime para siempre"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; Kubernetes y Open Policy Agent leídos en sus hosts registrados)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · CM-3(2)"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CM-5"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CM-6"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · CM-7"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · CM-14"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · SA-11"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · SC-24"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · SC-8"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · SI-10"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_14["NIST SP 800-53 Rev.5 · AU-9"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Escribir la regla** — _¿Qué se prohíbe y cómo se prueba?_<br>Si falla: reglas sin dueño ni pruebas.
- **2 · Imponer** — _¿Se aplica en admisión sobre el objeto real?_<br>Si falla: reglas que no bloquean o que evalúan lo que dice el solicitante.
- **3 · Fallar con criterio** — _¿Qué pasa si el motor cae o hay una excepción?_<br>Si falla: admisión abierta por falla o por una exención permanente.
- **4 · Responder y registrar** — _¿Qué regla decidió y qué ve el origen?_<br>Si falla: sin trazabilidad, con detalle de más o con un registro alterable.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Escribir la regla | Pruebas de política obligatorias | [Validacion.md#v03](Validacion.md#v03) |
|  | Aprobación del cambio de la política por otra persona | [Validacion.md#v05](Validacion.md#v05) |
|  | Firma verificada del paquete de política | [Validacion.md#v06](Validacion.md#v06) |
| 2 · Imponer | Modo de aplicación en laboratorio | [Validacion.md#v01](Validacion.md#v01) |
|  | Canal autenticado con el motor | [Validacion.md#v08](Validacion.md#v08) |
|  | TLS con verificación del servidor | [Validacion.md#v15](Validacion.md#v15) |
|  | Objeto evaluado tomado de la solicitud | [Validacion.md#v09](Validacion.md#v09) |
|  | Acción si falta el parámetro de la política | [Validacion.md#v10](Validacion.md#v10) |
| 3 · Fallar con criterio | Denegación por defecto para esta regla | [Validacion.md#v02](Validacion.md#v02) |
|  | Excepción con alcance, responsable y vencimiento | [Validacion.md#v11](Validacion.md#v11) |
|  | Aprobación de excepciones por otra persona | [Validacion.md#v12](Validacion.md#v12) |
| 4 · Responder y registrar | Respuesta mínima al origen | [Validacion.md#v13](Validacion.md#v13) |
|  | Versión de política y regla en cada decisión | [Validacion.md#v07](Validacion.md#v07) |
|  | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
|  | Registro de solo adición | [Validacion.md#v14](Validacion.md#v14) |

**Riesgos cubiertos:** [Un objeto que incumple la regla se admite](Validacion.md#v01) · [Una regla mal escrita deja pasar casi todo](Validacion.md#v03) · [El motor no responde y se admite todo](Validacion.md#v02) · [No se sabe qué versión de la política ni qué regla decidió](Validacion.md#v07) · [Se activa una versión o un paquete de política no aprobado](Validacion.md#v05) · [La regla evalúa lo que declara el solicitante](Validacion.md#v09) · [Una excepción sin vencimiento exime para siempre](Validacion.md#v11)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; Kubernetes y Open Policy Agent leídos en sus hosts registrados):** [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3(2)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-14](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-24](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Un objeto que incumple la regla se admite | Regla aplicada en el punto de admisión en modo de imposición | Modo de aplicación en laboratorio | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Una regla mal escrita deja pasar casi todo | Pruebas obligatorias de la política, con casos que permiten y que deniegan | Pruebas de política obligatorias | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | El solicitante declara que el objeto es privado o pide una versión anterior de la política y la regla evalúa lo declarado | El motor evalúa el objeto de la solicitud y fija la versión | Objeto evaluado tomado de la solicitud | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Un tercero consulta al motor o se hace pasar por el solicitante | Canal autenticado con el motor | Canal autenticado con el motor | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F01 | I · Divulgación de información | El token del cliente y el objeto viajan en claro hasta el motor y un tercero los lee o los reutiliza | TLS con verificación de la identidad del servidor | TLS con verificación del servidor | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F05 | T · Manipulación | Se activa un paquete de política alterado en el almacén o en tránsito | Firma verificada; si falla, se conserva la versión anterior | Firma verificada del paquete de política | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F05 | E · Elevación de privilegios | La política se evalúa sin su parámetro y se da por cumplida | Denegar si el parámetro falta | Acción si falta el parámetro de la política | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F06 | E · Elevación de privilegios | Una excepción sin vencimiento, sin responsable o de alcance amplio se vuelve una exención permanente | Excepción con alcance, responsable y vencimiento | Excepción con alcance, responsable y vencimiento | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | El motor no responde y se admite un objeto que debía rechazarse | Denegar por defecto para esta regla | Denegación por defecto para esta regla | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F02 | R · Repudio | No se sabe qué versión de la política ni qué regla decidió | Versión y regla en la decisión, fijadas por el motor | Versión de política y regla en cada decisión | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | La decisión se altera o la emite un tercero entre el motor y el punto de aplicación | TLS con verificación de la identidad del servidor | TLS con verificación del servidor | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela la regla y sus umbrales | Respuesta mínima al origen; el detalle solo en el registro | Respuesta mínima al origen | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión, con versión y regla | Versión de política y regla en cada decisión | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | T · Manipulación | Alguien edita o borra el evento de una decisión | Registro de solo adición | Registro de solo adición | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F07 | T · Manipulación | Se activa una versión de la política que nadie aprobó, o que su propio autor aprobó | Aprobación de otra persona antes de activar | Aprobación del cambio de la política por otra persona | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | Quien pide una excepción la aprueba y se exime a sí mismo | Aprobación de otra persona | Aprobación de excepciones por otra persona | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) por flujo.** Los siete flujos llevan análisis STRIDE. F01 cruza desde un solicitante no confiable hacia el motor y lleva su identidad; F02 cruza del motor al punto de aplicación y es donde se decide qué se admite; F03 devuelve la respuesta a un origen no confiable; F04 cruza hacia el registro y puede arrastrar credenciales. F05 y F06 no cruzan una frontera de zona (el motor lee la política y las excepciones dentro de su propia zona), pero son datos administrativos que deciden la admisión: quien altera la política o crea una excepción cambia lo que se admite sin tocar el objeto. Por eso ya no se declaran sin análisis. Sus filas son las de lectura: la firma del paquete (V06), el parámetro ausente (V10) y la excepción vigente o vencida (V11). F07 es el flujo nuevo del aprobador: lleva la identidad de quien aprueba y es administrativo (activa una versión de la política o una excepción), y sostiene las amenazas del camino de publicación, que antes colgaban de F05 y F06: la versión sin aprobar o autoaprobada (V05) y la excepción autoaprobada (V12).

**Criterio frente a Cloud Security Posture y Seguridad de Contenedores.** F05 y F06 llevan STRIDE aunque son lecturas dentro de la zona del motor: lo que se lee (la política cargada y la excepción vigente) decide por sí mismo cada admisión, de modo que alterarlo cambia todas las decisiones sin tocar el objeto evaluado. En Cloud Security Posture (F05 y F06) y Seguridad de Contenedores (F05 y F06), flujos parecidos van «sin análisis» porque el riesgo de alterar la configuración leída se analiza en un flujo administrativo que la escribe (F08 y F09 en Cloud Security Posture, F08 en Seguridad de Contenedores). La diferencia es deliberada; está escrita también en los README de esos dos patrones.

**Clasificación de F01.** F01 pasa a «identidad» y confidencial: la llamada autentica al cliente (V08) y puede transportar su token o certificado. El contrato lista una referencia (`subject_ref`); la clasificación sigue lo que la llamada real puede transportar, con el criterio de los demás patrones del dominio.

**Filas reasignadas y filas nuevas.** La fila de F02 «No se sabe qué versión de la política decidió» citaba «Pruebas de política obligatorias» (V03), que no la sostiene; ahora la sostiene «Versión de política y regla en cada decisión» (V07). La de F03 y la de F04 «No se puede demostrar qué decisión se tomó» citaban «Datos excluidos del registro» (V04); F03 la sostiene «Respuesta mínima al origen» (V13) y F04 la sostiene V07, y V04 respalda solo la fila de credenciales y tokens. Filas nuevas: F01 (declaración falsa del solicitante, V09, y consulta sin identidad, V08), F02 (decisión alterada, V08), F04 (registro editable, V14), F05 (dos filas: V06 y V10), F06 (una fila: V11) y F07 (dos filas: V05 y V12). Tras la revisión v1: V05 y V12 pasaron de F05 y F06 a F07, un flujo y un nodo (APR, el aprobador) nuevos; la decisión alterada o emitida por un tercero (F02) y el token en claro (F01, fila nueva) ya no se apoyan en el token sino en «TLS con verificación del servidor» (V15, parámetro y caso nuevos); la fila de F02 «el motor no responde y se admite todo» pasa de D a E, porque la consecuencia es una admisión indebida y no una indisponibilidad. Los IDs de flujos F01 a F06, de nodos, de vistas y de V01 a V14 se conservaron. Los IDs de flujos F01 a F06, de nodos, de vistas y de V01 a V04 se conservaron; V05 a V14 son casos nuevos.

### Flujos sin análisis STRIDE

Ninguno. Los dos flujos que antes no tenían análisis (F05 y F06) lo llevan ahora por la razón anterior; no se declaró ningún `sin_stride`. Riesgo residual: F05 y F06 modelan la lectura, no la escritura de la política y de las excepciones; F07 modela solo la aprobación, no quién escribe ni con qué identidad, que depende de dominios que este patrón no modela (ver «Riesgo residual y límites»).

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Solicitante de recurso → Motor de políticas | JSON del objeto y su contexto | kind, public_access, namespace, policy_version, subject_ref | 🔒 identidad | El motor autentica al cliente, evalúa el objeto de la solicitud y la regla versionada que él fija; el punto de aplicación verifica la decisión y maneja la indisponibilidad. |
| F05 | Motor de políticas → Política declarativa versionada | Lectura de política | policy_version, firma del paquete, parámetros de la política | 🔒 interno | Solo políticas aprobadas, con paquete firmado y parámetros presentes |
| F06 | Motor de políticas → Excepción acotada | Consulta de excepción | recurso, alcance, responsable, vencimiento | 🔒 interno | Excepción vencida: no aplica; solo con responsable, alcance acotado y aprobación de otra persona |
| F02 | Motor de políticas → Punto de aplicación | Respuesta de decisión | allow, reason, policy_version | 🔒 interno | El punto de aplicación bloquea el cambio y registra la correlación. |
| F03 | Motor de políticas → Solicitante de recurso | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Motor de políticas → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, regla | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F07 | Aprobador → Motor de políticas | Aprobación en el plano de gestión de políticas, con la misma ruta de autenticación que cualquier sesión | approval_id, approver_ref, change_ref | 🔒 identidad | El motor exige un aprobador distinto del solicitante, con su propia sesión, antes de activar una versión o una excepción, y registra a ambos. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"kind": "Storage", "public_access": true, "namespace": "lab", "policy_version": "v1", "allow": false, "reason": "public-storage"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Modo de aplicación en laboratorio | `imponer en laboratorio` | Punto de aplicación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-6: establecer y documentar ajustes de configuración que reflejen el modo más restrictivo coherente con los requisitos operativos, e identificar, documentar y aprobar las desviaciones (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no habla de modos de auditoría frente a imposición de una política; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-7: configurar el sistema para que provea solo las capacidades definidas como esenciales y prohibir o restringir las funciones, puertos, protocolos, software o servicios definidos (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no habla de políticas declarativas; el patrón la usa para respaldar que lo prohibido se impida y no solo se anote; [Kubernetes: Validating Admission Policy](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/) · cada vínculo de la política declara una o más acciones de validación: Deny hace que el fallo deniegue la solicitud, Warn lo informa al cliente como advertencia y Audit lo incluye en el evento de auditoría; la página dice que Deny y Warn no pueden usarse juntos porque la combinación duplica sin necesidad el fallo de validación en el cuerpo de la respuesta y en las cabeceras de advertencia. cláusula contrastada con la fuente: página leída en kubernetes.io (host registrado en sources.json) el 2026-12-23. Cobertura parcial: describe las acciones, no recomienda cuánto tiempo conviene usar Warn o Audit | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Denegación por defecto para esta regla | `deny` | Motor de políticas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-24: fallar a un estado conocido ante las fallas indicadas conservando la información de estado definida (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: la organización define qué fallas y qué estado; no dice que el estado sea denegar. SI-17 (procedimientos a prueba de fallos) no se cita; [Kubernetes: Validating Admission Policy](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/) · failurePolicy define cómo se tratan las configuraciones erróneas y las expresiones que dan error: Ignore deja pasar la solicitud y Fail la rechaza; el valor por defecto es Fail. cláusula contrastada con la fuente: página leída en kubernetes.io (host registrado en sources.json) el 2026-12-23; [Open Policy Agent (documentación)](https://www.openpolicyagent.org/docs/security) · la política de autorización de la propia API de OPA se escribe con default allow := false para rechazar por defecto, y una decisión indefinida o distinta de true rechaza la solicitud. cláusula contrastada con la fuente: página leída en openpolicyagent.org (host registrado en sources.json) el 2026-12-23. Cobertura parcial: describe la autorización de la API de OPA, no el comportamiento de un punto de aplicación cuando OPA no responde | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Pruebas de política obligatorias | `requeridas, con casos que permiten y que deniegan` | Motor de políticas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: revisar los cambios propuestos con consideración explícita de su impacto en seguridad y privacidad, aprobarlos o rechazarlos, documentarlos y retener sus registros (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). CM-3(2): probar, validar y documentar los cambios antes de finalizarlos. Cobertura parcial: hablan de cambios al sistema, no de pruebas de reglas; aplicarlas a la política es interpretación del patrón; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-11: exigir al desarrollador, en todas las etapas posteriores al diseño, un plan de evaluación continua, pruebas y evidencia de su ejecución, y corregir los fallos encontrados (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no menciona pruebas de reglas de política; [Open Policy Agent (documentación)](https://www.openpolicyagent.org/docs/policy-testing) · opa test ejecuta reglas con prefijo test_; un test que da indefinido o un valor distinto de true se reporta FAIL; si se escribe mal un nombre o no se ejecuta ningún test, opa test sigue pasando salvo que se use --fail-on-empty, útil en CI/CD para asegurar que los tests se ejecutan; el reporte de cobertura marca las líneas no evaluadas. cláusula contrastada con la fuente: página leída en openpolicyagent.org (host registrado en sources.json) el 2026-12-23. Cobertura parcial: el ejemplo de la página prueba un caso permitido y uno denegado, pero la página no exige que toda regla tenga ambos | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: el registro debe permitir establecer qué tipo de evento ocurrió, cuándo, dónde, su origen, su resultado y la identidad de quienes o lo que está asociado (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: dice qué contener, no qué excluir; [Open Policy Agent (documentación)](https://www.openpolicyagent.org/docs/management-decision-logs) · el input de una consulta puede contener información sensible (usuarios, contraseñas) que debe quitarse o modificarse antes de subir los registros de decisión; por defecto OPA consulta data.system.log.mask antes de codificar y subir cada evento, y la política devuelve punteros JSON a los campos que borra o modifica. cláusula contrastada con la fuente: página leída en openpolicyagent.org (host registrado en sources.json) el 2026-12-23. Cobertura parcial: OPA ofrece el mecanismo, no define qué se considera sensible | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Aprobación del cambio de la política por otra persona | `aprobación de otra persona antes de activar` | Motor de políticas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: revisar y aprobar o rechazar los cambios configurados bajo control, documentar la decisión y retener el registro (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). CM-5: definir, documentar, aprobar y hacer cumplir las restricciones de acceso lógico asociadas a los cambios del sistema (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no dicen que quien propone el cambio no pueda aprobarlo; esa regla es de ingeniería del patrón; [Kubernetes: Validating Admission Policy](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/) · la política de admisión es parte del plano de control del clúster y hay que escribirla y desplegarla con mucho cuidado. cláusula contrastada con la fuente: página leída en kubernetes.io (host registrado en sources.json) el 2026-12-23. Cobertura parcial: advierte del riesgo, no define un flujo de aprobación | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Firma verificada del paquete de política | `firma obligatoria` | Motor de políticas | [Open Policy Agent (documentación)](https://www.openpolicyagent.org/docs/management-bundles) · OPA admite firmar los paquetes de políticas (archivo .signatures.json con los hashes de los ficheros) y, si el paquete está configurado para verificar firmas, solo lo activa si la verificación tiene éxito con una clave configurada fuera de banda; si falla, sigue con el paquete anterior e informa el fallo de activación. Un bloque signing activa la exigencia: con solo una lista de claves, un paquete sin firma se activa igual. cláusula contrastada con la fuente: página leída en openpolicyagent.org (host registrado en sources.json) el 2026-12-23. Cobertura parcial: describe el mecanismo de OPA; el patrón no es específico de OPA; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-14: impedir la instalación de los componentes indicados sin verificar que están firmados digitalmente con un certificado reconocido y aprobado por la organización (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: habla de instalar componentes; tratar un paquete de política como componente es interpretación del patrón | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Versión de política y regla en cada decisión | `policy_version y rule_id en cada evento` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: el registro debe permitir establecer qué ocurrió, cuándo, dónde, su origen, el resultado y la identidad asociada (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no menciona la versión de la política ni la regla que decidió; esos campos son criterio del patrón; [Open Policy Agent (documentación)](https://www.openpolicyagent.org/docs/management-decision-logs) · cada evento de decisión incluye un decision_id único, la ruta de la política consultada, la entrada, el resultado, la revisión del paquete que produjo la decisión (bundles.revision) y la marca de tiempo. cláusula contrastada con la fuente: página leída en openpolicyagent.org (host registrado en sources.json) el 2026-12-23; [Kubernetes: Validating Admission Policy](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/) · el evento de auditoría de la API puede llevar anotaciones de la política cuya clave lleva como prefijo el nombre de la política, y el mensaje de rechazo nombra la política y el vínculo que denegó. cláusula contrastada con la fuente: página leída en kubernetes.io (host registrado en sources.json) el 2026-12-23 | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Canal autenticado con el motor | `token o TLS de cliente` | Motor de políticas | [Open Policy Agent (documentación)](https://www.openpolicyagent.org/docs/security) · por defecto OPA no autentica ni autoriza; para exponerlo como servicio recomienda TLS, autenticación del cliente (token de portador o certificado de cliente) y una política de autorización que al menos exija una identidad, y enlazar a localhost cuando no deba ser accesible desde fuera de la máquina. cláusula contrastada con la fuente: página leída en openpolicyagent.org (host registrado en sources.json) el 2026-12-23; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-8: proteger la confidencialidad o la integridad de la información transmitida, según defina la organización (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no dice cómo autenticar al cliente del motor; la integridad de la respuesta y la identidad del servidor se cubren con el parámetro «TLS con verificación del servidor»; [Kubernetes: Validating Admission Policy](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/) · la política de admisión se evalúa dentro del servidor de la API (declarativa y en proceso, alternativa a los webhooks de validación), por lo que ese caso no cruza una red entre el punto de aplicación y el motor. cláusula contrastada con la fuente: página leída en kubernetes.io (host registrado en sources.json) el 2026-12-23 | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| TLS con verificación del servidor | `TLS entre el punto de aplicación y el motor, con el certificado del servidor verificado` | Punto de aplicación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-8: proteger la confidencialidad o la integridad de la información transmitida, según defina la organización (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no dice cómo; verificar la identidad del servidor con un certificado es la forma que elige el patrón; [Open Policy Agent (documentación)](https://www.openpolicyagent.org/docs/security) · para exponer OPA como servicio la página recomienda TLS y autenticación del cliente por token de portador o certificado de cliente, y dice que la autenticación del cliente debería resolverse con TLS. cláusula contrastada con la fuente: página Security leída en openpolicyagent.org (host registrado en sources.json) el 2026-12-23. Cobertura parcial: no dice que el cliente deba verificar la identidad del servidor; esa parte es del patrón | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V15 |
| Objeto evaluado tomado de la solicitud | `objeto de la solicitud; versión fijada por el motor` | Motor de políticas | [Kubernetes: Validating Admission Policy](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/) · las expresiones de validación acceden al objeto de la solicitud entrante (variable object, nula en DELETE), al objeto anterior (oldObject), a los atributos de la solicitud y a los parámetros de la política. cláusula contrastada con la fuente: página leída en kubernetes.io (host registrado en sources.json) el 2026-12-23. Cobertura parcial: describe qué variables hay; no dice que no deban evaluarse datos que declare quien envía la solicitud. Esa regla (no evaluar lo que declara el solicitante) es del patrón, no de la página, y el objeto de la solicitud lo envía el propio solicitante; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-10: verificar la validez de las entradas de información indicadas por la organización (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no dice qué entradas ni contra qué fuente verificarlas | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Acción si falta el parámetro de la política | `deny` | Motor de políticas | [Kubernetes: Validating Admission Policy](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/) · parameterNotFoundAction es obligatorio en el vínculo: Allow trata la ausencia de parámetros como validación exitosa y Deny aplica la failurePolicy de la política; si se omite, el vínculo puede considerarse inválido o dar un comportamiento inesperado. La variable params es nula si no hay parámetro vinculado, y la página recomienda comprobar que hay uno cuando la política lo necesita. cláusula contrastada con la fuente: página leída en kubernetes.io (host registrado en sources.json) el 2026-12-23 | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Excepción con alcance, responsable y vencimiento | `máximo 30 días, un recurso o espacio de nombres, con responsable` | Motor de políticas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-6: identificar, documentar y aprobar las desviaciones de los ajustes establecidos (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no fija plazos ni vencimiento; los 30 días son hipótesis de laboratorio; [Kubernetes: Validating Admission Policy](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/) · el vínculo acota a qué recursos aplica una política mediante selectores de espacio de nombres y de objeto, y las condiciones de coincidencia excluyen solicitudes concretas. cláusula contrastada con la fuente: página leída en kubernetes.io (host registrado en sources.json) el 2026-12-23. Cobertura parcial: describe el alcance de un vínculo, no un proceso de excepciones con responsable ni vencimiento | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Aprobación de excepciones por otra persona | `aprobador distinto del solicitante` | Motor de políticas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: identificar y documentar las tareas que deben separarse y definir autorizaciones de acceso que sostengan la separación de funciones (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no dice que quien pide una excepción no pueda aprobarla; es la forma habitual de aplicarlo | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
| Respuesta mínima al origen | `correlation_id, decisión y reason_code` | Punto de aplicación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para actuar sin revelar información explotable, y mostrarlos solo a quienes la organización defina (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no habla de políticas de admisión; [Kubernetes: Validating Admission Policy](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/) · el mensaje de rechazo nombra la política y el vínculo y puede componerse con una expresión de mensaje que incluye valores de los parámetros; el autor de la política decide cuánto detalle devuelve. cláusula contrastada con la fuente: página leída en kubernetes.io (host registrado en sources.json) el 2026-12-23. Cobertura parcial: no recomienda un nivel mínimo de detalle | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
| Registro de solo adición | `solo adición` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría y las herramientas de registro del acceso, la modificación y el borrado no autorizados, y alertar ante su detección (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: «solo adición» es la forma que elige el patrón | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V14 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local `_rev/NIST_SP-800-53_rev5_catalog.json`, fuera del repositorio; procedencia: `nist.gov/SP800-53/rev5/json/NIST_SP-800-53_rev5_catalog.json` de `usnistgov/oscal-content`, versión 5.2.0, SHA-256 `64ca6b4161de51ab6af098a7d101d326f14c95e1abf721396cd8a049e8115eeb`) el 2026-12-23; no se leyó la página de csrc.nist.gov de SP 800-53. La página «Validating Admission Policy» de kubernetes.io se leyó completa con `web_fetch` el 2026-12-23. De openpolicyagent.org se leyeron «Policy Testing», «Decision Logs» (solo las secciones de campos del evento, enmascarado, descarte y límite de tasa), «Security» (solo TLS, enlace a interfaces, autenticación y autorización) y «Bundles» (solo descarga, persistencia y firma). Ambos hosts figuran en `sources.json`. La documentación de OPA y de Kubernetes es un ejemplo de implementación; el patrón es genérico («política declarativa»).

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Modo de aplicación en laboratorio | CM-6 y CM-7 solo en parte (no hablan de modos de auditoría frente a imposición). Kubernetes: las acciones Deny, Warn y Audit del vínculo y que Deny y Warn no pueden usarse juntos porque la combinación duplica sin necesidad el fallo. No dice cuánto tiempo conviene usar Warn o Audit; el patrón no fija un plazo |
| Denegación por defecto para esta regla | **Parcial.** SC-24 pide fallar a un estado conocido, sin decir cuál; el estado «denegar» es elección del patrón. Kubernetes: failurePolicy Ignore deja pasar y Fail rechaza (por defecto Fail). OPA: default allow := false en la política de autorización de su API; no describe qué hace un punto de aplicación cuando OPA no responde. Se retiró SA-11 de este parámetro (pruebas del desarrollador, no falla segura); se conserva en las pruebas de política |
| Pruebas de política obligatorias | **Parcial.** CM-3, CM-3(2) y SA-11 hablan de cambios y de pruebas del sistema, no de reglas de política. OPA: convención test_, FAIL de un test indefinido, --fail-on-empty en CI/CD y cobertura. La exigencia de un caso que permite y uno que deniega por regla es del patrón |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe contener un registro, no qué excluir. OPA ofrece un mecanismo de máscara, no define qué es sensible |
| Aprobación del cambio de la política por otra persona | **Parcial.** CM-3 y CM-5 hablan de cambios al sistema y de restricciones de acceso para cambiarlo; que el aprobador sea otra persona y aplicarlo a una política es del patrón. Kubernetes advierte que la política es parte del plano de control y debe desplegarse con cuidado; no define aprobación |
| Firma verificada del paquete de política | **Hipótesis (interpretación del patrón).** OPA describe la firma de paquetes y que, con un bloque signing, solo se activa un paquete verificado. CM-14 habla de componentes firmados; tratar el paquete como componente es interpretación. No se leyó cómo obtienen y rotan las claves los despliegues reales |
| Versión de política y regla en cada decisión | AU-3 solo en parte (no nombra versión ni regla). OPA: el evento incluye `decision_id` y la revisión del paquete. Kubernetes: anotaciones de auditoría con prefijo del nombre de la política. El campo `rule_id` y la exigencia de fijarlo en el motor son criterio del patrón |
| Canal autenticado con el motor | **Parcial.** OPA: por defecto sin autenticación ni autorización, y recomienda TLS, autenticación del cliente y enlazar a localhost. SC-8 no dice cómo autenticar al cliente. Autenticar al cliente protege al motor, no al punto de aplicación de una respuesta falsa; eso lo cubre el parámetro siguiente. En Kubernetes la política se evalúa en proceso y este parámetro no aplica a ese caso |
| TLS con verificación del servidor | **Parcial.** SC-8 pide proteger la confidencialidad o la integridad de lo transmitido, sin decir cómo. La página Security de OPA recomienda TLS y dice que la autenticación del cliente debería resolverse con TLS; no dice que el cliente deba verificar al servidor. Esa parte es del patrón. Sin TLS el token viaja en claro. El simulador de V15 compara un identificador de servidor, no ejecuta TLS |
| Objeto evaluado tomado de la solicitud | **Hipótesis (regla del patrón).** Kubernetes: las expresiones reciben el objeto de la solicitud entrante, sus atributos y los parámetros; la página no dice que no deban evaluarse datos declarados por el solicitante, y el propio objeto lo envía el solicitante. SI-10 no dice qué entradas ni contra qué fuente verificarlas. Que el motor ignore lo que el solicitante declare es una regla del patrón, no de la página |
| Acción si falta el parámetro de la política | Kubernetes: parameterNotFoundAction (Allow o Deny), que la variable params es nula si no hay parámetro y la recomendación de comprobarlo. No se leyó el comportamiento de OPA ante datos ausentes (en Rego, una referencia indefinida hace indefinida la expresión) |
| Excepción con alcance, responsable y vencimiento | **Hipótesis (valor numérico).** CM-6 pide identificar, documentar y aprobar las desviaciones, sin plazos. Kubernetes limita el alcance de un vínculo con selectores; no describe excepciones con responsable. Los 30 días son hipótesis de laboratorio (el patrón de Admisión de pod con perfil restringido usa 90 días: ver «Riesgo residual y límites») |
| Aprobación de excepciones por otra persona | **Parcial.** AC-5 no dice que quien pide no pueda aprobar; es la forma habitual de aplicarlo |
| Respuesta mínima al origen | **Hipótesis.** SI-11 pide mensajes sin información explotable, pero no habla de políticas de admisión. Kubernetes deja al autor de la política decidir el detalle del mensaje; no recomienda un mínimo |
| Registro de solo adición | **Parcial.** AU-9 pide proteger el registro de modificación y borrado no autorizados; «solo adición» es la forma que elige el patrón |

No se leyó cómo un punto de aplicación concreto registra la decisión cuando OPA no responde, ni la sintaxis de Rego más allá de los ejemplos de las páginas. OWASP API Security no aplica a este patrón, que no es una API.

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Modo de aplicación en laboratorio | `imponer en laboratorio` | imponer la regla (acción Deny o equivalente) en laboratorio antes de generalizar; Warn o Audit solo como ensayo previo, sin plazo medido en este patrón | Con solo Warn o Audit la regla nunca bloquea: el objeto prohibido se admite y queda anotado. | Imponer sin ensayar rompe despliegues legítimos; el ensayo previo con Warn o Audit se compensa con el esfuerzo de leer sus avisos. | V01 |
| Denegación por defecto para esta regla | `deny` | si el motor falla, no responde o la expresión da error, esta regla deniega (failurePolicy Fail o equivalente); un cambio a Ignore solo con aprobación y plazo | Una caída del motor o un error de la expresión deja pasar lo prohibido. | Una denegación por caída bloquea despliegues legítimos mientras el motor no responde; se acota a esta regla y no a toda la admisión. | V02 |
| Pruebas de política obligatorias | `requeridas, con casos que permiten y que deniegan` | cada regla tiene al menos un caso que permite y uno que deniega, el pipeline las ejecuta en cada cambio y falla si no se ejecuta ninguna prueba | Una regla errónea, o una que siempre permite, no se detecta; un conjunto de pruebas vacío pasa en verde. | Mantener casos que permiten y que deniegan para cada regla requiere esfuerzo en cada cambio. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible del objeto | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Aprobación del cambio de la política por otra persona | `aprobación de otra persona antes de activar` | el cambio de la política lo aprueba una persona distinta de quien lo propone, antes de activarlo, y el evento nombra a ambas | Quien escribe la regla puede relajarla o retirarla sin que nadie más lo vea. | Cada cambio espera a un segundo aprobador; una corrección urgente tarda más (el patrón no modela una vía de emergencia). | V05 |
| Firma verificada del paquete de política | `firma obligatoria` | el motor activa un paquete de política solo si su firma verifica con una clave configurada fuera de banda; si no verifica, conserva la versión anterior y alerta | Un paquete alterado en el almacén o en tránsito se activa como si fuera la política aprobada. | Gestionar las claves de firma y su rotación suma trabajo; una clave perdida impide publicar cambios. | V06 |
| Versión de política y regla en cada decisión | `policy_version y rule_id en cada evento` | cada decisión deja un evento con identificador de correlación, versión de la política y regla que decidió, fijados por el motor y no por el solicitante | No se puede reconstruir qué política y qué regla decidieron; una investigación depende de la memoria del equipo. | Más campos que mantener y proteger; el evento sigue sin credenciales, tokens ni contenido del objeto. | V07 |
| Canal autenticado con el motor | `token o TLS de cliente` | el motor solo responde a clientes autenticados y la respuesta llega al punto de aplicación por un canal con TLS; si el motor es interno al punto de aplicación, el parámetro no aplica | Cualquiera que alcance el motor consulta las reglas, suplanta al solicitante o responde por el motor. | Gestionar certificados o tokens del motor suma trabajo y una rotación fallida lo deja inalcanzable (entonces actúa la denegación por defecto). | V08 |
| TLS con verificación del servidor | `TLS entre el punto de aplicación y el motor, con el certificado del servidor verificado` | el punto de aplicación habla con el motor solo por TLS y verifica la identidad del servidor; el token del cliente nunca viaja sin TLS | Sin TLS el token viaja en claro y un tercero puede leer, alterar o emitir la decisión que el punto de aplicación obedece; con TLS sin verificar el servidor, un impostor lo hace igual. | Hay que emitir, distribuir y renovar certificados del motor; un certificado vencido corta la admisión (y, con la denegación por defecto, bloquea cambios legítimos). | V15 |
| Objeto evaluado tomado de la solicitud | `objeto de la solicitud; versión fijada por el motor` | el motor evalúa el objeto que el punto de aplicación está a punto de admitir, y la versión de la política la fija el motor; los campos que el solicitante declare sobre sí mismo no cambian la decisión | Un solicitante declara que el objeto es privado, o pide una versión anterior de la política, y la regla evalúa lo que él dice. | El punto de aplicación debe entregar el objeto completo al motor; objetos grandes aumentan la latencia. | V09 |
| Acción si falta el parámetro de la política | `deny` | si la política necesita un parámetro y no está, la solicitud se deniega; la regla comprueba que el parámetro existe antes de usarlo | Un parámetro que falta se interpreta como cumplido y la regla se desactiva sin que nadie lo vea. | Una ausencia accidental del parámetro bloquea despliegues legítimos hasta que se restaura. | V10 |
| Excepción con alcance, responsable y vencimiento | `máximo 30 días, un recurso o espacio de nombres, con responsable` | toda excepción nombra un responsable, abarca un recurso o un espacio de nombres y vence; una vencida no se aplica | Una excepción sin vencimiento o de alcance amplio se vuelve una exención permanente de la regla. | Excepciones cortas obligan a renovarlas con frecuencia y pueden empujar a los equipos a pedir alcances amplios. | V11 |
| Aprobación de excepciones por otra persona | `aprobador distinto del solicitante` | quien pide una excepción no la aprueba; el evento nombra a solicitante y aprobador | Una persona se concede a sí misma la exención de una regla que debía alcanzarla. | Un equipo pequeño puede no tener un segundo aprobador disponible y la excepción se retrasa. | V12 |
| Respuesta mínima al origen | `correlation_id, decisión y reason_code` | el origen recibe solo el identificador de correlación, la decisión y un código de motivo; el detalle (regla, valor del parámetro) queda en el registro bajo el mismo identificador | El mensaje revela la regla y sus umbrales y ayuda a construir un objeto que la esquive. | El equipo que despliega ve menos detalle y debe consultar el registro para corregir. | V13 |
| Registro de solo adición | `solo adición` | los eventos de decisión solo admiten adición; los intentos de editar o borrar se rechazan y dejan su propio evento | Quien tiene acceso al registro borra o reescribe la decisión que lo comprometía. | Corregir un evento erróneo exige agregar una corrección en lugar de editarlo. | V14 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Punto de aplicación | [Parámetros del componente](config.yaml) | [Modo de aplicación en laboratorio](Validacion.md#v01)<br>[Respuesta mínima al origen](Validacion.md#v13) |
| Motor de políticas | [Parámetros del componente](config.yaml) | [Denegación por defecto para esta regla](Validacion.md#v02)<br>[Pruebas de política obligatorias](Validacion.md#v03)<br>[Aprobación del cambio de la política por otra persona](Validacion.md#v05)<br>[Firma verificada del paquete de política](Validacion.md#v06)<br>[Canal autenticado con el motor](Validacion.md#v08)<br>[Objeto evaluado tomado de la solicitud](Validacion.md#v09)<br>[Acción si falta el parámetro de la política](Validacion.md#v10)<br>[Excepción con alcance, responsable y vencimiento](Validacion.md#v11)<br>[Aprobación de excepciones por otra persona](Validacion.md#v12) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Versión de política y regla en cada decisión](Validacion.md#v07)<br>[Registro de solo adición](Validacion.md#v14) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado. El script define las verificaciones de las reglas, de parámetro a caso y de coherencia. |
| [`pruebas/test_admision_simulada.py`](pruebas/test_admision_simulada.py) | Escrito a mano, no generado. Levanta un punto de admisión con motor simulado en 127.0.0.1 que lee `config.yaml`: implementa en pocas líneas la autenticación del cliente por token, la evaluación del objeto de la solicitud o de lo declarado, la versión fijada por el motor o por la solicitud, la denegación con el motor caído, la acción si falta un parámetro, el modo de imposición o de solo anotación, la validación de pruebas de una regla, la activación de una versión con aprobación y firma, las excepciones con responsable, alcance, vencimiento (con reloj sintético) y aprobador distinto, la respuesta mínima, el evento de decisión y el registro de solo adición, y un modelo de la verificación de la identidad del servidor (V15, sin TLS real). Objetos, versiones, credenciales, tokens y reloj son inventados. Comprueba por HTTP el criterio de V01 a V15; cada prueba exige que las variantes defectuosas (modo de solo anotación, denegación ausente, pruebas opcionales o incompletas, exclusiones del registro quitadas, cambio sin aprobación o autoaprobado, paquete sin firma, campos de menos, canal sin autenticar, sin TLS o sin verificar el servidor, objeto o versión declarados, parámetro ausente admitido, excepción sin responsable, larga o amplia, autoaprobación, respuesta con detalle y registro editable) incumplan el criterio del caso. | Propuesto, sintético, no ejecutado. Es un modelo de comportamiento, no una prueba contra un clúster ni un motor real. |

Casos que siguen en parte manuales contra un entorno real (modo «Parcial»): el punto de admisión, la política y el motor reales y su registro (V01, V02, V07, V09 y V10), el pipeline real que valida las pruebas de las reglas (V03, dominio 07), el flujo real de aprobación y la firma real del paquete (V05 y V06), TLS real, la cadena de certificados y la integridad de la respuesta en tránsito (V08, solo autenticación del cliente, y V15, solo un modelo), el mecanismo real de excepciones (V11 y V12), el mensaje de error real (V13) y la inmutabilidad real del registro (V14). No se ejecutó nada contra un entorno real.


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_admision_simulada.py -v   # offline, simulador en 127.0.0.1

```

## Operación y escenarios de fallo

- Motor caído o expresión con error: la regla deniega; nunca se admite lo prohibido por ausencia. Una denegación por caída bloquea despliegues legítimos hasta que el motor vuelva.
- Parámetro de la política ausente: la regla deniega; se restaura el parámetro y se repite la solicitud.
- Regla con falsos positivos: excepción de un recurso o espacio de nombres, con responsable y vencimiento, aprobada por otra persona.
- Cambio de la regla: se prueba con casos que permiten y que deniegan, lo aprueba otra persona y solo se activa un paquete con firma válida; si la firma no verifica, sigue la versión anterior y se alerta.
- Ensayo de una regla nueva: Warn o Audit antes de imponer es posible, pero el patrón no mide cuánto dura ese modo ni lo alerta; es una brecha declarada.
- Registro no disponible o con eventos descartados: el patrón no define la estrategia; OPA puede descartar decisiones si se supera su límite de tasa configurado. La decide el dueño del registro (dominio 11).

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0. La página de Validating Admission Policy de kubernetes.io se leyó completa; de openpolicyagent.org se leyeron solo las secciones citadas (ambos hosts registrados en `sources.json`). OWASP API Security no aplica a este patrón, que no es una API. Las citas no tuvieron revisión independiente.
- **Valores:** los 30 días de vencimiento máximo de una excepción y todos los valores de `config.yaml` son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo. Un punto de aplicación y un motor reales pueden comportarse distinto (por ejemplo, ante un error de expresión).
- **Solapamiento con Kubernetes y Seguridad de Contenedores:** este patrón comparte con el patrón de Admisión de pod con perfil restringido (Seguridad de Contenedores) los parámetros de modo de aplicación, excepciones, respuesta mínima, campos del evento y datos excluidos del registro. Con el patrón de Kubernetes (NetworkPolicy y RBAC) solo comparte «datos excluidos de la auditoría». Aquí se expresan de forma genérica y con su propio caso; el detalle de Pod Security Admission y de RBAC queda en aquellos patrones y no se duplica. Los valores no están unificados y el dominio no fija uno común: la excepción es de 30 días aquí, en Guardrail organizacional y en Responsabilidad compartida en almacenamiento, y de 90 en Seguridad de Contenedores y Cloud Security Posture; el evento de decisión lleva 7 campos aquí y en Contenedores, 8 en Cloud Security Posture e Infrastructure as Code y 9 en Guardrail y Virtualización. Son hipótesis de laboratorio que debe fijar el dueño; cada patrón declara el suyo.
- **Dependencia del dominio 07 (Pipeline y Cadena de Suministro):** el pipeline que valida y prueba las políticas, y sus pruebas de política, no se modela; el patrón exige que existan casos que permiten y que deniegan y que el paquete llegue firmado.
- **Dependencia del dominio 01 (Gobierno y Riesgo):** la autoridad que decide qué políticas debe haber, quién acepta una excepción amplia y qué plazo es razonable no se modela; el patrón recibe esa decisión como valor.
- **Quién escribe la política y las excepciones:** F05 y F06 modelan la lectura y F07 la aprobación. La identidad y el acceso de quien publica una política o registra una excepción no se modelan; el patrón solo exige aprobación de otra persona.
- **Vía de emergencia:** una corrección urgente o una excepción de emergencia tiene la misma aprobación y prueba que cualquier cambio; no se modeló una vía de emergencia auditada.
- **Ensayo en modo auditoría:** el patrón no fija cuánto puede durar Warn o Audit antes de imponer ni alerta si se prolonga.
- **Canal con el motor:** V08 prueba solo la autenticación del cliente por token y no prueba TLS ni la identidad del servidor ni la integridad de la respuesta. V15 modela la verificación de la identidad del servidor con un identificador comparado en 127.0.0.1; no hay TLS, certificados ni cifrado, así que TLS real, la cadena de certificados y su renovación quedan manuales. Con una política evaluada en proceso, como la de Kubernetes, ese canal no existe.
- **`Baseline.md` y `contrato.json`:** son el material original; `Baseline.md` solo lista tres parámetros y `contrato.json` enlaza a la documentación de Open Policy Agent con «cláusulas no revisadas en detalle». No se alinearon para no romper sus enlaces e IDs.

## Adopción

1. Escribir las reglas como código, con casos que permiten y que deniegan.
2. Publicar las políticas como paquetes firmados, aprobados por otra persona.
3. Aplicarlas en la admisión sobre el objeto real, con el motor autenticado y con denegación si falla o falta un parámetro.
4. Definir las excepciones (responsable, alcance, vencimiento, otra persona que apruebe), la respuesta mínima y el registro de solo adición, sin credenciales ni tokens.
5. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-3 (Configuration Change Control), CM-3(2) (Testing, Validation, and Documentation of Changes), CM-5 (Access Restrictions for Change), CM-6 (Configuration Settings), CM-7 (Least Functionality), CM-14 (Signed Components), SA-11 (Developer Testing and Evaluation), SC-24 (Fail in Known State), SC-8 (Transmission Confidentiality and Integrity), SI-10 (Information Input Validation), SI-11 (Error Handling), AC-5 (Separation of Duties), AU-3 (Content of Audit Records), AU-9 (Protection of Audit Information). Texto contrastado con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov no se leyó.
- [Kubernetes: Validating Admission Policy](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/): página leída completa con `web_fetch` el 2026-12-23 (host registrado en `sources.json`). Se usa para las acciones Deny, Warn y Audit, failurePolicy, parameterNotFoundAction, las variables de las expresiones, los mensajes de rechazo, las anotaciones de auditoría y la advertencia sobre el plano de control.
- [Open Policy Agent: Policy Testing](https://www.openpolicyagent.org/docs/policy-testing), [Decision Logs](https://www.openpolicyagent.org/docs/management-decision-logs), [Security](https://www.openpolicyagent.org/docs/security) y [Bundles](https://www.openpolicyagent.org/docs/management-bundles): leídas con `web_fetch` el 2026-12-23 (host registrado en `sources.json`). La primera, completa; las otras tres, solo las secciones indicadas en «Qué respalda cada cita y qué falta». No se leyeron la referencia del lenguaje Rego ni la integración con Kubernetes (Gatekeeper).
- [OSA SP-011 Cloud Computing Pattern](../../../../osa/patterns/sp-011.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-011/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta, que lista amenazas con sus controles NIST, sin cláusulas. Correspondencia: T-CC-001 (configuración errónea de recursos; CM-02, CM-04, CA-07, CM-03) con V01, V03, V05 y V10, en parte (el patrón impide la creación del recurso mal configurado; no hace la evaluación continua de CA-07 ni el análisis de impacto de CM-04); T-CC-005 (cadena de suministro por módulos de IaC o imágenes; SA-10, SA-11, SI-03, CM-02) con V03 y V06, solo en parte. Sin correspondencia con V02, V04, V07, V08, V09, V11, V12, V13 y V14. El resto de las amenazas de la tarjeta no se modelan.
- Los demás valores (30 días de vencimiento de una excepción, siete campos del evento, solo adición) son criterio de ingeniería sin cláusula citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las páginas de Kubernetes y de Open Policy Agent indicadas (leídas) y el catálogo OSCAL local. Current/Target/GAP corporativos no establecidos.
