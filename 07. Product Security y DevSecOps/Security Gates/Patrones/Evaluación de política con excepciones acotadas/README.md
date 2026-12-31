# Evaluación de política con excepciones acotadas

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. El gate evalúa los resultados de seguridad contra una política versionada y solo admite excepciones con alcance y vencimiento.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-22, citas leídas contra la fuente por un agente (tanda 4 de la ola 1); revisión independiente aprobada (v2, 2026-12-22; [revisión](../../../../.atlas/decisiones/evidencia/ola-07/revisiones/2026-12-22-030553-review-parte-A-aprobada.md)), sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Integridad de resultados, evaluación de política, excepciones acotadas y decisión por digest |
| Fuera de alcance | Ejecución de las pruebas y corrección de vulnerabilidades |

## Aplicabilidad

**Úsalo cuando:** los resultados de varias herramientas se interpretan a mano y las excepciones se acumulan sin control.

**No lo uses (o adáptalo) cuando:** hay un solo control sencillo y no se admiten excepciones.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Una vulnerabilidad bloqueante recibe una excepción «temporal» para cumplir un lanzamiento. Nadie la vuelve a revisar: dieciocho meses después sigue activa y cubre también versiones nuevas del componente, donde el problema empeoró.

**La idea.** El motor de política recibe resultados íntegros, los evalúa con reglas versionadas y decide por digest. Una excepción solo cubre un hallazgo concreto, sobre un artefacto concreto y hasta una fecha; vencida, vuelve a bloquear.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Las herramientas entregan hallazgos**

Escáneres y pruebas envían hallazgos con severidad y artefacto.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph HER["Herramientas de seguridad<br/>&nbsp;"]
  A["👤 Herramientas de seguridad<br/>resultados a verificar"]
 end
 subgraph MOT["Motor de políticas<br/>&nbsp;"]
  B["🛡️ Motor de políticas<br/>reglas versionadas y excepciones"]
 end
 A -->|"F01 · hallazgos y resultados"| B
 B -->|"F03 · resultado"| A
 style HER fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style MOT fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Herramientas de seguridad → Motor de políticas | JSON de hallazgos y resultados | finding_id, severity, exploitable, artifact_digest, test_status | 🔒 interno | El motor valida la integridad del resultado, la política, el riesgo y la excepción por digest. |
| F03 | Motor de políticas → Herramientas de seguridad | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. El motor evalúa política y excepciones**

Compara con la política versionada; una excepción aplica solo si está vigente y dentro de su alcance.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph MOT["Motor de políticas<br/>&nbsp;"]
  B["🛡️ Motor de políticas<br/>reglas versionadas y excepciones"]
  POL[/"📜 Política como código<br/>versionada"/]
  EXC[/"📝 Excepción acotada<br/>dueño · alcance · vencimiento"/]
 end
 B -->|"F05 · cargar política versionada"| POL
 B -->|"F06 · buscar excepción vigente"| EXC
 style MOT fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Motor de políticas → Política como código | Lectura de política | policy_version | 🔒 interno | Solo políticas aprobadas |
| F06 | Motor de políticas → Excepción acotada | Consulta de excepciones | control, alcance, vencimiento | 🔒 interno | La excepción vencida no aplica |

**3. Se decide la promoción**

Bloquea, advierte o permite, y deja la regla y la excepción usadas.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph MOT["Motor de políticas<br/>&nbsp;"]
  B["🛡️ Motor de políticas<br/>reglas versionadas y excepciones"]
 end
 subgraph PRO["Control de promoción<br/>&nbsp;"]
  C[("⚙️ Control de promoción<br/>decisión por digest")]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · decisión versionada"| C
 B -.->|"F04 · decisión y correlación"| L
 style MOT fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style PRO fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Motor de políticas → Control de promoción | Decisión versionada | decision_id, result, rule_id, exception_ref | 🔒 interno | El desplegador comprueba la decisión para el digest exacto y no acepta resultados de otro build. |
| F04 | Motor de políticas → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F06 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Herramientas de seguridad<br/>resultados a verificar
 participant n_B as 🛡️ Motor de políticas<br/>reglas versionadas y excepciones
 participant n_POL as 📜 Política como código<br/>versionada
 participant n_EXC as 📝 Excepción acotada<br/>dueño · alcance · vencimiento
 participant n_C as ⚙️ Control de promoción<br/>decisión por digest
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Las herramientas entregan hallazgos
 n_A->>n_B: F01 · hallazgos y resultados
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_EXC: 2. El motor evalúa política y excepciones
 n_B->>n_POL: F05 · cargar política versionada
 n_B->>n_EXC: F06 · buscar excepción vigente
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se decide la promoción
 n_B->>n_C: F02 · decisión versionada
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
 subgraph S1["1 · Verificar resultados"]
  direction TB
  sp1[" "]:::sep
  c1_1["Versión de política obligatoria"]:::ctl
  c1_2["Resultados ligados al digest"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Evaluar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Política cargada solo si está aprobada"]:::ctl
  c2_2["Resultado requerido ausente"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Excepcionar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Excepciones con alcance y vencimiento"]:::ctl
  c3_2["Excepción con dueño y aprobador distinto del solicitante"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Decidir"]
  direction TB
  sp4[" "]:::sep
  c4_1["Decisión ligada al digest"]:::ctl
  sp4 ~~~ c4_1
 end
 subgraph S5["5 · Registrar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Datos excluidos del registro"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un resultado alterado o de otro build se acepta"]:::amen
  g1_2["Falta un resultado requerido"]:::amen
  g1_3["Excepción vencida o de alcance mayor al necesario"]:::amen
  g1_4["No se puede reconstruir por qué se aprobó"]:::amen
  g1_5["Se carga una política no aprobada"]:::amen
  g1_6["Una excepción sin dueño o autoaprobada se aplica"]:::amen
  g1_7["Se promueve con la decisión de otro digest"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; SLSA y OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · CA-5"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SA-11"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · CA-6"]:::fund
  g2_6["SLSA v1.2 · Verifying artifacts"]:::fund
  g2_7["OWASP Cheat Sheet Series · Logging"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Verificar resultados** — _¿Los resultados son íntegros y del digest correcto?_<br>Si falla: resultados falsos o ajenos.
- **2 · Evaluar** — _¿Qué falta o incumple?_<br>Si falla: ausencias tratadas como éxito.
- **3 · Excepcionar** — _¿La excepción es acotada?_<br>Si falla: excepciones permanentes.
- **4 · Decidir** — _¿La decisión corresponde al digest que se promueve?_<br>Si falla: se promueve un artefacto con la decisión de otro.
- **5 · Registrar** — _¿Se puede reproducir la decisión?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Verificar resultados | Versión de política obligatoria | [Validacion.md#v01](Validacion.md#v01) |
|  | Resultados ligados al digest | [Validacion.md#v05](Validacion.md#v05) |
| 2 · Evaluar | Política cargada solo si está aprobada | [Validacion.md#v06](Validacion.md#v06) |
|  | Resultado requerido ausente | [Validacion.md#v03](Validacion.md#v03) |
| 3 · Excepcionar | Excepciones con alcance y vencimiento | [Validacion.md#v02](Validacion.md#v02) |
|  | Excepción con dueño y aprobador distinto del solicitante | [Validacion.md#v07](Validacion.md#v07) |
| 4 · Decidir | Decisión ligada al digest | [Validacion.md#v08](Validacion.md#v08) |
| 5 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Un resultado alterado o de otro build se acepta](Validacion.md#v05) · [Falta un resultado requerido](Validacion.md#v03) · [Excepción vencida o de alcance mayor al necesario](Validacion.md#v02) · [No se puede reconstruir por qué se aprobó](Validacion.md#v01) · [Se carga una política no aprobada](Validacion.md#v06) · [Una excepción sin dueño o autoaprobada se aplica](Validacion.md#v07) · [Se promueve con la decisión de otro digest](Validacion.md#v08)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; SLSA y OWASP con su texto):** [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-6](README.md#estándares-y-fundamentos-técnicos) · [SLSA v1.2 · Verifying artifacts](README.md#estándares-y-fundamentos-técnicos) · [OWASP Cheat Sheet Series · Logging](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Un resultado alterado o de otro build se acepta | Vincular resultados al digest | Resultados ligados al digest | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F01 | D · Denegación de servicio | Falta un resultado requerido | Un resultado requerido ausente bloquea | Resultado requerido ausente | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F05 | T · Manipulación | El motor carga una versión de política no aprobada o modificada fuera del proceso de cambio | Cargar solo versiones aprobadas y conservar la anterior ante un rechazo | Política cargada solo si está aprobada | [V06](Validacion.md#v06) | guía manual, no ejecutado |
| F06 | E · Elevación de privilegios | Una excepción sin dueño o aprobada por quien la solicitó se aplica | Exigir dueño y un aprobador distinto del solicitante | Excepción con dueño y aprobador distinto del solicitante | [V07](Validacion.md#v07) | guía manual, no ejecutado |
| F06 | T · Manipulación | La consulta devuelve la excepción de otro hallazgo o de otro digest porque empareja solo por control | Excepción por hallazgo, artefacto y fecha | Excepciones con alcance y vencimiento | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Excepción vencida o de alcance mayor al necesario | Excepción por hallazgo, artefacto y fecha | Excepciones con alcance y vencimiento | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | R · Repudio | No se puede reconstruir por qué se aprobó | Decisión con regla y versión de política | Versión de política obligatoria | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | T · Manipulación | El control de promoción acepta una decisión que corresponde a otro digest | Comprobar la decisión contra el digest exacto que se promueve | Decisión ligada al digest | [V08](Validacion.md#v08) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

Todos los flujos tienen al menos una fila STRIDE. La fila de F03 («la respuesta revela por qué falló la validación») es el texto de la plantilla común que comparten 79 patrones de la biblioteca; no se modificó y su relación con el gate es débil. La fila de F01 «Un resultado alterado o de otro build se acepta» pasaba por «Versión de política obligatoria» (V01), que no prueba la ligadura al digest; ahora pasa por «Resultados ligados al digest» (V05).

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) de las filas nuevas.**

| Flujo | Criterio | Razón |
|---|---|---|
| F05 · cargar política versionada | Excepción declarada del patrón: no cumple ninguno de los tres criterios de ADR-003 (ambos extremos están en la zona «Motor de políticas» y la clasificación es «interno», sin dato confidencial); se analiza porque la política cargada es lo que decide qué se bloquea | El flujo es una lectura. La amenaza real es el cambio de la política antes de cargarla; esa ruta de edición no está dibujada como flujo y queda como brecha abierta. |
| F06 · buscar excepción vigente | Excepción declarada del patrón: no cumple ninguno de los tres criterios de ADR-003 (ambos extremos están en la zona «Motor de políticas», la clasificación es «interno» y el flujo lleva `control, alcance, vencimiento`, sin identidad) | Se analiza porque la excepción que devuelve la consulta decide si un hallazgo se acepta. La fila E (dueño y aprobador) es una propiedad de la excepción guardada, no de lo que el flujo transporta. La fila T (emparejamiento por hallazgo y digest) se distingue de F02 E: F02 E es qué alcance y vencimiento tiene la excepción al decidir; F06 T es qué excepción devuelve la consulta. |
| F02 · fila T de la decisión | Cruza un límite de confianza | Va del motor (zona «Motor de políticas») al control de promoción (zona «Control de promoción»). |

Ningún flujo se declara «sin análisis STRIDE».

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Herramientas de seguridad → Motor de políticas | JSON de hallazgos y resultados | finding_id, severity, exploitable, artifact_digest, test_status | 🔒 interno | El motor valida la integridad del resultado, la política, el riesgo y la excepción por digest. |
| F05 | Motor de políticas → Política como código | Lectura de política | policy_version | 🔒 interno | Solo políticas aprobadas |
| F06 | Motor de políticas → Excepción acotada | Consulta de excepciones | control, alcance, vencimiento | 🔒 interno | La excepción vencida no aplica |
| F02 | Motor de políticas → Control de promoción | Decisión versionada | decision_id, result, rule_id, exception_ref | 🔒 interno | El desplegador comprueba la decisión para el digest exacto y no acepta resultados de otro build. |
| F03 | Motor de políticas → Herramientas de seguridad | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Motor de políticas → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"decision_id": "D-01", "result": "deny", "rule_id": "R-blocking", "exception_ref": null, "policy_version": "v1"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Versión de política obligatoria | `requerida` | Motor de políticas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3 Configuration Change Control: pide documentar «configuration change decisions associated with the system» y conservar los registros de los cambios controlados. El control no dice que una decisión de evaluación indique la versión de la política aplicada: esa ligadura, que permite reproducir la decisión, es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Excepciones con alcance y vencimiento | `hallazgo, artefacto y fecha` | Motor de políticas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-5 Plan of Action and Milestones: pide un plan que documente «the planned remediation actions» para corregir debilidades y que se actualice según los hallazgos; no trata excepciones a una política, su alcance ni su vencimiento, de modo que la cobertura es parcial (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Resultado requerido ausente | `denegar` | Motor de políticas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-11 Developer Testing and Evaluation: pide al desarrollador «Produce evidence of the execution of the assessment plan and the results of the testing and evaluation»; la guía dice que el plan incluye «the types of analyses, testing, evaluation, and reviews». El control no dice qué hacer cuando falta un resultado: denegar ante la ausencia es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [OWASP Cheat Sheet Series, Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · «Data to exclude»: «The following should usually not be recorded directly in the logs, but instead should be removed, masked, sanitized, hashed, or encrypted», con access tokens, authentication passwords, database connection strings y encryption keys and other primary secrets entre los datos listados; la hoja dice «usually» y el patrón lo exige siempre; contrastada con el texto fuente de OWASP; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3 Content of Audit Records: define qué debe contener un registro de auditoría; no trata la exclusión de credenciales (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Resultados ligados al digest | `digest del artefacto` | Motor de políticas | [SLSA v1.2, Build: Verifying artifacts](https://slsa.dev/spec/v1.2/verifying-artifacts) · «Verify that statement’s subject matches the digest of the artifact in question.»; la página compara el sujeto de una declaración con el digest del artefacto; no trata resultados de escáneres ni de pruebas; contrastada con el texto de la especificación; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-11 Developer Testing and Evaluation: pide producir «evidence of the execution of the assessment plan and the results of the testing and evaluation»; no dice que el resultado deba corresponder al digest evaluado: ligarlo es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Política cargada solo si está aprobada | `aprobada` | Política como código | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3 Configuration Change Control: pide «Review proposed configuration-controlled changes to the system and approve or disapprove such changes with explicit consideration for security and privacy impact analyses», y la guía menciona «Configuration Control Boards or Change Advisory Boards that review and approve proposed changes». El control no habla de políticas como código ni de motores de decisión: que el motor cargue solo versiones aprobadas es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Excepción con dueño y aprobador distinto del solicitante | `dueño y aprobador distinto` | Excepción acotada | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5 Separation of Duties: pide «Define system access authorizations to support separation of duties», y la guía incluye «dividing mission or business functions and support functions among different individuals or roles»; CA-6 Authorization, guía: las autorizaciones son decisiones de «senior officials» que «explicitly accept the risk» según los controles acordados, y se refiere a la autorización de sistemas. Ninguno trata excepciones a un gate: que cada excepción tenga dueño y la apruebe alguien distinto de quien la pide es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Decisión ligada al digest | `digest exacto` | Control de promoción | [SLSA v1.2, Build: Verifying artifacts](https://slsa.dev/spec/v1.2/verifying-artifacts) · «Verify that statement’s subject matches the digest of the artifact in question.»; la página compara el sujeto de una declaración con el digest del artefacto; no trata decisiones de promoción; contrastada con el texto de la especificación | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
<!-- /atlas:parametros -->

### Parámetros sin fundamento normativo

| Parámetro | Valor | Qué se buscó y qué falta |
|---|---|---|
| Versión de política obligatoria | `requerida` | CM-3 pide documentar las decisiones de cambio y conservar sus registros. No dice que una decisión de evaluación indique la versión de la política aplicada |
| Excepciones con alcance y vencimiento | `hallazgo, artefacto y fecha` | CA-5 documenta acciones de remediación con hitos. No trata excepciones a una política, su alcance ni su vencimiento; el alcance y la fecha son criterio del patrón |
| Resultado requerido ausente | `denegar` | SA-11 pide producir la evidencia de las pruebas. No dice qué hacer cuando falta un resultado |
| Resultados ligados al digest | `digest del artefacto` | SLSA compara el sujeto de una declaración con el digest del artefacto y SA-11 pide producir la evidencia de los resultados. Ninguna trata resultados de escáneres ligados al digest |
| Política cargada solo si está aprobada | `aprobada` | CM-3 pide revisar y aprobar los cambios controlados. No habla de políticas como código ni de motores de decisión |
| Excepción con dueño y aprobador distinto del solicitante | `dueño y aprobador distinto` | AC-5 pide separar funciones y CA-6 habla de autorizar el sistema con aceptación explícita del riesgo. Ninguna trata las excepciones a un gate |
| Decisión ligada al digest | `digest exacto` | SLSA compara el sujeto de una declaración con el digest del artefacto. No trata decisiones de promoción |
| Datos excluidos del registro | `credenciales y tokens` | La hoja de Logging dice «usually» y el patrón lo exige siempre; AU-3 no trata la exclusión de credenciales |

Ningún parámetro queda como hipótesis pura: cada uno tiene una cláusula leída que respalda la práctica con cobertura parcial dicha en la cita. El valor concreto es siempre criterio del patrón.

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Versión de política obligatoria | `requerida` | cada decisión indica la versión de la política aplicada, de modo que se pueda reproducir | Decisiones que no se pueden explicar ni reproducir. | Versionar la política añade proceso de cambio. | V01 |
| Excepciones con alcance y vencimiento | `hallazgo, artefacto y fecha` | una excepción cubre un hallazgo en un artefacto concreto y vence en una fecha definida | Excepciones amplias y permanentes. | Excepciones muy estrechas multiplican las solicitudes. | V02 |
| Resultado requerido ausente | `denegar` | si falta un resultado requerido, el gate deniega; la ausencia no es aprobación | Un escáner caído equivale a «sin hallazgos». | Más bloqueos cuando una herramienta falla; se mitiga con redundancia. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Resultados ligados al digest | `digest del artefacto` | cada resultado trae el digest del artefacto evaluado y su integridad se verifica; un resultado alterado o de otro digest se rechaza y el registro nombra el motivo | Un resultado alterado o de otro build habilita la promoción de un artefacto que no se evaluó. | Verificar cada resultado añade una comprobación por herramienta; una herramienta que no entrega el digest queda fuera hasta que lo haga. | V05 |
| Política cargada solo si está aprobada | `aprobada` | el motor carga solo una versión de política aprobada por el proceso de cambio; ante una versión no aprobada conserva la anterior y registra el rechazo | Una política modificada fuera del proceso cambia lo que se bloquea sin que nadie lo apruebe. | Cada cambio de política pasa por aprobación; un cambio urgente espera, o se tramita como excepción con vencimiento. | V06 |
| Excepción con dueño y aprobador distinto del solicitante | `dueño y aprobador distinto` | cada excepción tiene un dueño identificado y la aprueba una persona o rol distinto de quien la solicita; sin dueño o con autoaprobación no aplica | El solicitante se aprueba su propia excepción o queda una excepción sin responsable y se renueva sin revisión. | Un equipo pequeño no siempre tiene otro aprobador disponible; se define un suplente. | V07 |
| Decisión ligada al digest | `digest exacto` | el control de promoción acepta una decisión solo para el digest exacto que se promueve; una decisión de otro digest se rechaza | Una decisión «permitir» de otro build habilita la promoción de un artefacto que no se evaluó. | Cada build nuevo requiere una decisión nueva, aunque el cambio parezca menor. | V08 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Motor de políticas | [Parámetros del componente](config.yaml) | [Versión de política obligatoria](Validacion.md#v01)<br>[Excepciones con alcance y vencimiento](Validacion.md#v02)<br>[Resultado requerido ausente](Validacion.md#v03)<br>[Resultados ligados al digest](Validacion.md#v05) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04) |
| Política como código | [Parámetros del componente](config.yaml) | [Política cargada solo si está aprobada](Validacion.md#v06) |
| Excepción acotada | [Parámetros del componente](config.yaml) | [Excepción con dueño y aprobador distinto del solicitante](Validacion.md#v07) |
| Control de promoción | [Parámetros del componente](config.yaml) | [Decisión ligada al digest](Validacion.md#v08) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado sin conexión el 2026-12-22: 21 verificaciones pasan. En copias con un valor relajado cada vez (`policy.version`, `exceptions`, `missing_required_result`, `results_bound_to_digest`, `approved_only`, `exception_approval`, `decision_bound_to_digest`, `audit.exclude` y `audit.fields` con `credentials`), una regla falla por cada valor, nueve en total. |

Los ocho casos de [Validacion.md](Validacion.md) son guías manuales en un laboratorio autorizado. Ninguno se escribió como prueba automática: la lógica de evaluación es la del motor que el patrón no define, y un evaluador de ejemplo inventaría una interfaz y probaría su propio código. No se ejecutó nada contra un entorno real.


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Herramienta caída: el gate deniega salvo decisión explícita con vencimiento.
- Política en conflicto con una fecha crítica: excepción formal; no se relaja la regla por defecto.
- Discrepancia entre herramientas: se aplica la regla más estricta hasta resolverla.

## Riesgo residual y límites

- **Plazo máximo de una excepción:** el patrón dice que vence en una fecha definida, pero no fija un plazo máximo ni si una renovación exige una aprobación nueva; ninguna fuente leída lo fija.
- **Qué severidad exige gate:** el patrón evalúa lo que la política define como bloqueante; no define umbrales de severidad ni qué herramientas son «requeridas».
- **Edición de la política:** la ruta por la que se cambia la política no está dibujada como flujo; «Política cargada solo si está aprobada» comprueba la carga, no quién la edita ni cómo se aprueba.
- **Discrepancia entre herramientas:** «Operación» aplica la regla más estricta hasta resolverla; no hay parámetro ni caso que lo pruebe.
- **Uso del OWASP Cheat Sheet Series como fuente:** decisión abierta del programa ([ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md)). Solo lo usa «Datos excluidos del registro»; sin su aprobación queda apoyado solo en AU-3, que no cubre la exclusión.
- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0, SLSA con el texto de «Verifying artifacts» (v1.2) y la hoja de Logging de OWASP con su texto, el 2026-12-22. OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real.

## Adopción

1. Versionar la política.
2. Definir excepciones por hallazgo y artefacto.
3. Medir excepciones vencidas y bloqueos.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-3, CA-5, SA-11, AC-5, CA-6 y AU-3. Texto y guía contrastados con el catálogo OSCAL 5.2.0. CM-3 no habla de decisiones de evaluación ni de políticas como código; CA-5 no trata excepciones ni su vencimiento; SA-11 no dice qué hacer ante un resultado ausente; AC-5 y CA-6 no tratan excepciones a un gate; AU-3 no cubre la exclusión de credenciales. Cobertura parcial dicha en cada cita.
- [SLSA v1.2, Build: Verifying artifacts](https://slsa.dev/spec/v1.2/verifying-artifacts): el sujeto de la declaración debe coincidir con el digest del artefacto. Leída el 2026-12-22. El [contrato](contrato.json) hereda como referencia NIST SP 800-218 (SSDF), cuyas cláusulas no se revisaron en esta tanda; de SLSA solo se leyó esta página.
- [OWASP Cheat Sheet Series, Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): datos que no deben registrarse.
- [OSA SP-028 Secure DevOps Pipeline](../../../../osa/patterns/sp-028.md): amenazas T-DSO-010 (despliegue sin verificación de la compuerta de seguridad; CM-04, AC-05, CA-02, AU-02), T-DSO-003 (envenenamiento del pipeline; CM-03, AC-03, AC-05, AU-02) y T-DSO-012 (manipulación de la evidencia de cumplimiento; AU-02, AU-03, AU-12, SI-07). Correspondencia: T-DSO-010 con «Resultado requerido ausente» (V03), «Decisión ligada al digest» (V08) y «Excepción con dueño y aprobador distinto del solicitante» (V07, por AC-05); T-DSO-003 con «Política cargada solo si está aprobada» (V06, por CM-03); T-DSO-012 con «Resultados ligados al digest» (V05) y «Versión de política obligatoria» (V01, por AU-03). OSA no trata el alcance ni el vencimiento de las excepciones: «Excepciones con alcance y vencimiento» (V02) no tiene respaldo en OSA. Los controles CA-02, AC-03, AU-12 y SI-07 de OSA no se usan como parámetros. Correspondencias orientativas.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
