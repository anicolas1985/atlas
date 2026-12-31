# Registro de aplicabilidad y evidencia

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Cada norma o requisito se registra con su fuente y su versión, y se decide si aplica, a qué alcance y desde cuándo, con qué justificación y con qué evidencia (con fecha, fuente y hash). Un «no aplica» lo aprueba otro rol y vence; quien asevera una evidencia no es quien la acepta; cuando cambia la norma, las decisiones que dependen de ella se revisan. El registro no emite opinión jurídica ni afirma cumplimiento: informa qué evidencia hay y de cuándo.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-24, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Registro de requisitos regulatorios y contractuales, decisión de aplicabilidad con responsable, vínculo con controles y evidencia, y revisión periódica |
| Alcance ampliado (versión 0.2) | Versión de la fuente, alcance y fecha de determinación, «no aplica» aprobado por otro rol y con vencimiento, mapeo obligación-control-evidencia, evidencia con fecha, fuente y hash, separación entre quien asevera y quien aprueba, revisión ante un cambio regulatorio, estados que no afirman cumplimiento, exportación acotada al auditor, hallazgos con plan de acción, retención de la evidencia, autenticación de quien decide y registro de solo anexar |
| Fuera de alcance | Asesoría jurídica, interpretación de normas, certificaciones y auditorías externas |
| Fuera de alcance ampliado (versión 0.2) | Qué normas existen y qué dicen (lo determina el responsable competente con la fuente oficial), la vigilancia regulatoria que detecta que una norma cambió, quién ocupa cada rol y cómo se delega (patrón «Decisión delegada y registro de autoridad»), qué rol acepta un riesgo residual (patrón «Tratamiento y aceptación de riesgo residual»), el repositorio real de la evidencia y su custodia, y el análisis de las normas de inteligencia artificial (dominio 10) |

## Aplicabilidad

**Úsalo cuando:** la organización debe responder a varias normas o contratos y necesita dejar claro qué aplica, quién lo decidió y con qué evidencia se sostiene.

**No lo uses (o adáptalo) cuando:** el requisito es único y trivial, o ya existe un sistema de gestión de cumplimiento con registro de aplicabilidad vigente (adaptar en lugar de duplicar).

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un auditor pregunta por qué una norma de protección de datos «no aplica» al servicio de reportes. Nadie recuerda quién lo decidió ni por qué; la evidencia está en tres hojas de cálculo y dos correos. La organización no puede probar que la decisión fue deliberada.

**La idea.** Cada requisito entra a un registro con su fuente y su versión, y una decisión de aplicabilidad firmada por un responsable competente, con la justificación, el alcance y la fecha de determinación. Un «no aplica» lo aprueba otro rol y vence. Cada obligación se vincula con los controles que la sostienen y con evidencia por referencia, con fecha, fuente y hash, que asevera una persona y acepta otra. El registro se revisa en fechas fijas y cuando cambia la norma; al auditor se le exporta solo lo de su alcance y el registro nunca dice «cumple»: dice qué evidencia hay y de cuándo.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Entra un requisito nuevo o cambia uno**

La fuente externa se registra con su versión, su alcance y su vigencia, y la revisión de cada decisión queda programada.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph FNT["Fuentes de requisitos<br/>&nbsp;"]
  F[/"📜 Normas, contratos y regulación"/]
 end
 subgraph REG["Registro de aplicabilidad<br/>&nbsp;"]
  R[("🗂 Registro de requisitos")]
  AGE{{"⏱ Agenda de revisión"}}
 end
 F -->|"F01 · nuevo requisito o cambio"| R
 R -->|"F07 · programar la revisión"| AGE
 style FNT fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style REG fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Normas, contratos y regulación → Registro de requisitos | Alta de requisito | source_id, source_version, change_ref | 🔒 interno | Sin fuente identificable y sin versión no se registra; un cambio de versión marca las decisiones dependientes como en revisión |
| F07 | Registro de requisitos → Agenda de revisión | Evento programado | requirement_id, review_date | 🔒 interno | Una decisión sin fecha de revisión se rechaza |

**2. Un responsable decide aplicabilidad**

Se decide si aplica, con justificación, alcance y fecha, y se asignan controles y dueños; un «no aplica» lo aprueba otro rol y vence.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph REG["Registro de aplicabilidad<br/>&nbsp;"]
  R[("🗂 Registro de requisitos")]
  L[("🗄 Registro de decisiones")]
 end
 subgraph RSP["Responsabilidad<br/>&nbsp;"]
  C{{"⚖ Responsable competente"}}
  K(["🧑🔧 Controles y dueños"])
  AP{{"🛡 Aprobador independiente<br/>distinto de quien decide y atesta"}}
 end
 R -->|"F02 · solicitar decisión"| C
 C -->|"F03 · asignar controles y dueños"| K
 C -.->|"F06 · decisión con justificación"| L
 C -->|"F08 · solicitar aprobación del «no aplica»"| AP
 AP -.->|"F09 · registrar la aprobación"| L
 style REG fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style RSP fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
 linkStyle 4 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Registro de requisitos → Responsable competente | Solicitud de decisión | requirement_id, context, applies, scope, decision_date, justification, review_date | 🔒 interno | Decide solo un rol competente tomado del registro, con sesión autenticada, alcance y fecha de determinación |
| F03 | Responsable competente → Controles y dueños | Asignación | requirement_id, control_id, owner_ref | 🔒 interno | Cada control es del catálogo y tiene un dueño |
| F06 | Responsable competente → Registro de decisiones | Registro de decisión | requirement_id, decision, justification, scope, decision_date, review_date | 🔒 interno | Sin motivo, sin fecha de revisión o sin alcance no es válida; el estado no afirma cumplimiento |
| F08 | Responsable competente → Aprobador independiente | Solicitud de aprobación | requirement_id, justification, scope, expires_at, requester_ref | 🔒 interno | El aprobador es distinto de quien decidió, tiene un rol aprobador y fija un vencimiento dentro del máximo |
| F09 | Aprobador independiente → Registro de decisiones | Registro de aprobación | timestamp, correlation_id, requirement_id, subject_ref, operation, decision, reason_code, decided_by_role, approver_ref, evidence_ref, review_date | 🔒 interno | El registro valida identidad, integridad y minimización y solo admite anexar |

**3. Se reúne evidencia referenciada**

Cada control apunta a evidencia con fecha, fuente y hash; quien la asevera y quien la acepta son distintos y la decisión queda registrada.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph REG["Registro de aplicabilidad<br/>&nbsp;"]
  L[("🗄 Registro de decisiones")]
 end
 subgraph RSP["Responsabilidad<br/>&nbsp;"]
  K(["🧑🔧 Controles y dueños"])
  AP{{"🛡 Aprobador independiente<br/>distinto de quien decide y atesta"}}
 end
 subgraph EVI["Evidencia<br/>&nbsp;"]
  E[("📎 Evidencia referenciada<br/>con fecha, fuente y hash")]
 end
 K -->|"F04 · reunir evidencia con fecha, fuente y hash 🔒"| E
 K -->|"F13 · aseverar el control y la evidencia"| AP
 E -.->|"F05 · referencia de evidencia"| L
 style REG fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style RSP fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style EVI fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F04 | Controles y dueños → Evidencia referenciada | Carga de evidencia | evidence_ref, collected_at, source, sha256, owner_ref | 🔒 evidencia sensible | La evidencia es referenciada y no copiada, con fecha, fuente y hash; no se borra antes del plazo de retención |
| F13 | Controles y dueños → Aprobador independiente | Aseveración y aceptación de evidencia | requirement_id, control_id, evidence_ref, attester_ref | 🔒 interno | Quien acepta la evidencia es distinto de quien la asevera y tiene un rol aprobador |
| F05 | Evidencia referenciada → Registro de decisiones | Registro | evidence_ref, sha256 | 🔒 interno | Queda trazable y verificable con su hash |

**4. Se revisa y se responde a la auditoría**

Las revisiones vencidas se escalan, el auditor recibe solo referencias y hash de su alcance, y cada hallazgo tiene dueño y fecha.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph REG["Registro de aplicabilidad<br/>&nbsp;"]
  L[("🗄 Registro de decisiones")]
  AGE{{"⏱ Agenda de revisión"}}
 end
 subgraph RSP["Responsabilidad<br/>&nbsp;"]
  C{{"⚖ Responsable competente"}}
  K(["🧑🔧 Controles y dueños"])
 end
 subgraph AUD["Auditoría<br/>&nbsp;"]
  AU(["🧾 Auditor<br/>con alcance acotado"])
 end
 AGE -->|"F10 · escalar revisión vencida"| C
 L -->|"F11 · exportar al auditor 🔒"| AU
 AU -->|"F12 · hallazgo y plan de acción"| K
 style REG fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style RSP fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style AUD fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F10 | Agenda de revisión → Responsable competente | Aviso y escalamiento | requirement_id, reason, due_date, action | 🔒 interno | La revisión vencida o pendiente por un cambio de la norma se señala y se escala |
| F11 | Registro de decisiones → Auditor | Exportación acotada | requirement_id, state, evidence_ref, sha256, access_until | 🔒 evidencia sensible | El auditor se autentica, recibe solo su alcance, solo referencias y hash, con un acceso que vence |
| F12 | Auditor → Controles y dueños | Registro de hallazgo | finding_id, requirement_id, owner_ref, due_date, evidence_ref | 🔒 interno | El hallazgo lleva un dueño y una fecha dentro del máximo y no se cierra sin referencia a evidencia |

_Zonas: 🟥 Zona no confiable · 🟩 Aplicación · 🟦 Identidad · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F13 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_F as 📜 Normas, contratos y regulación
 participant n_R as 🗂 Registro de requisitos
 participant n_L as 🗄 Registro de decisiones
 participant n_AGE as ⏱ Agenda de revisión
 participant n_C as ⚖ Responsable competente
 actor n_K as 🧑🔧 Controles y dueños
 participant n_AP as 🛡 Aprobador independiente<br/>distinto de quien decide y atesta
 participant n_E as 📎 Evidencia referenciada<br/>con fecha, fuente y hash
 actor n_AU as 🧾 Auditor<br/>con alcance acotado
 rect rgb(224,242,254)
 Note over n_F,n_AGE: 1. Entra un requisito nuevo o cambia uno
 n_F->>n_R: F01 · nuevo requisito o cambio
 n_R->>n_AGE: F07 · programar la revisión
 end
 rect rgb(236,253,245)
 Note over n_R,n_AP: 2. Un responsable decide aplicabilidad
 n_R->>n_C: F02 · solicitar decisión
 n_C->>n_K: F03 · asignar controles y dueños
 n_C-->>n_L: F06 · decisión con justificación
 n_C->>n_AP: F08 · solicitar aprobación del «no aplica»
 n_AP-->>n_L: F09 · registrar la aprobación
 end
 rect rgb(255,244,229)
 Note over n_L,n_E: 3. Se reúne evidencia referenciada
 n_K->>n_E: F04 · reunir evidencia con fecha, fuente y hash 🔒
 n_K->>n_AP: F13 · aseverar el control y la evidencia
 n_E-->>n_L: F05 · referencia de evidencia
 end
 rect rgb(245,243,255)
 Note over n_L,n_AU: 4. Se revisa y se responde a la auditoría
 n_AGE->>n_C: F10 · escalar revisión vencida
 n_L->>n_AU: F11 · exportar al auditor 🔒
 n_AU->>n_K: F12 · hallazgo y plan de acción
 end
```
<!-- /atlas:secuencia -->

## El recorrido de un requisito

Una norma o un contrato entra al registro con su fuente identificable y su versión (F01). Un cambio de versión pasa las decisiones que dependen de esa fuente a «en revisión» con un plazo (F01, V13), y cada decisión tiene su revisión programada (F07). Un responsable competente, tomado del registro, decide si aplica con justificación, alcance y fecha de determinación (F02, F06); si aplica, asigna controles del catálogo y un dueño (F03).

Un «no aplica» no vale hasta que lo aprueba un rol aprobador distinto de quien decidió, con un vencimiento (F08); la aprobación queda registrada (F09) y, al vencer, la norma vuelve a «sin determinar». El dueño del control carga la evidencia por referencia, con fecha, fuente y hash (F04, F05); quien asevera que el control opera y quien acepta la evidencia son distintos (F13). El estado de cada entrada dice qué evidencia hay y nunca «cumple».

Las revisiones vencidas se señalan y se escalan (F10). Al auditor se le exporta solo lo de su alcance, con referencias, estados y hash, y con un acceso que vence (F11); cada hallazgo se registra con un dueño y una fecha y no se cierra sin referencia a evidencia (F12). Los eventos se anexan con 11 campos y sin credenciales ni datos personales (F09), y la evidencia no se borra antes del plazo de retención (F04).

## Relación con otros patrones

Este patrón no repite valores de otros patrones ni los edita; solo registra dónde coinciden.

- **«Decisión delegada y registro de autoridad» (dominio 01):** quién ocupa cada rol y cómo se delega son de ese patrón. Aquí solo se exige que el decisor tenga un rol competente y el aprobador un rol aprobador, ambos tomados del registro (V02, V17). Coinciden la sesión autenticada con el rol del registro, la exclusión de credenciales y tokens y el registro de solo anexar.
- **«Tratamiento y aceptación de riesgo residual» (dominio 01):** que una obligación **no aplique** (este patrón) no es aceptar el riesgo residual de un control que no la satisface (ese patrón). Si una obligación aplica y un control no la sostiene, la aceptación va por ese patrón.
- **«Revisión de diseño mediante ADR» (dominio 01):** un ADR aprobado puede ser la evidencia de una decisión de diseño; este patrón guardaría su referencia y su hash.
- **«Cobertura de telemetría con denominador verificable» (dominio 01):** ese patrón también aprueba exclusiones con vencimiento; la diferencia es el objeto (activos que quedan fuera del denominador, aquí obligaciones que no aplican). No se copió ningún valor.
- **«Evaluación basada en resultados observables» (dominio 01):** ambos hablan de evidencia con vigencia; aquí la evidencia sostiene una obligación y allá una madurez. Sin valores compartidos.
- **Dominio 10 (inteligencia artificial, ver notas):** las normas de regulación de IA serían una fuente más de requisitos de este registro. Este patrón no las analiza; solo se registra la dependencia.
- **Open Security Architecture:** ver «Estándares y fundamentos técnicos».

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Registrar el requisito"]
  direction TB
  sp1[" "]:::sep
  c1_1["Versión de la fuente registrada"]:::ctl
  c1_2["Revisión ante cambio regulatorio"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Decidir la aplicabilidad"]
  direction TB
  sp2[" "]:::sep
  c2_1["Decisión por responsable competente"]:::ctl
  c2_2["Justificación obligatoria"]:::ctl
  c2_3["Alcance y fecha de determinación"]:::ctl
  c2_4["No aplicabilidad aprobada con vencimiento"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3 ~~~ c2_4
 end
 subgraph S3["3 · Asignar controles"]
  direction TB
  sp3[" "]:::sep
  c3_1["Controles y dueño obligatorios"]:::ctl
  c3_2["Mapeo obligación-control-evidencia"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Sostener con evidencia"]
  direction TB
  sp4[" "]:::sep
  c4_1["Vigencia de la evidencia"]:::ctl
  c4_2["Evidencia por referencia"]:::ctl
  c4_3["Evidencia con fecha, fuente y hash"]:::ctl
  c4_4["Separación entre quien asevera y quien aprueba"]:::ctl
  c4_5["Retención de la evidencia"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3 ~~~ c4_4 ~~~ c4_5
 end
 subgraph S5["5 · Revisar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Revisión periódica"]:::ctl
  c5_2["Escalamiento de revisiones vencidas"]:::ctl
  sp5 ~~~ c5_1 ~~~ c5_2
 end
 subgraph S6["6 · Responder a la auditoría"]
  direction TB
  sp6[" "]:::sep
  c6_1["Estados que no afirman cumplimiento"]:::ctl
  c6_2["Exportación acotada al auditor"]:::ctl
  c6_3["Hallazgo con plan de acción"]:::ctl
  c6_4["Autenticación de quien decide, atesta y aprueba"]:::ctl
  c6_5["Registro de decisiones sin edición"]:::ctl
  sp6 ~~~ c6_1 ~~~ c6_2 ~~~ c6_3 ~~~ c6_4 ~~~ c6_5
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c2_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c4_5 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v19" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c6_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c6_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c6_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v16" "Abrir en el repositorio" _blank
 click c6_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v17" "Abrir en el repositorio" _blank
 click c6_5 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v18" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Decisiones sin responsable"]:::amen
  g1_2["Requisitos sin controles"]:::amen
  g1_3["Evidencia vencida"]:::amen
  g1_4["Decisiones que envejecen"]:::amen
  g1_5["Versión de la norma desactualizada"]:::amen
  g1_6["Determinación sin alcance ni fecha"]:::amen
  g1_7["«No aplica» permanente"]:::amen
  g1_8["Quien asevera también aprueba"]:::amen
  g1_9["Evidencia alterada o sin origen"]:::amen
  g1_10["Mapeo incompleto"]:::amen
  g1_11["Cambio de la norma sin revisión"]:::amen
  g1_12["Se afirma cumplimiento sin sostenerlo"]:::amen
  g1_13["El auditor recibe de más"]:::amen
  g1_14["Hallazgo sin dueño ni fecha"]:::amen
  g1_15["Alguien se hace pasar por quien decide"]:::amen
  g1_16["Se edita una aprobación"]:::amen
  g1_17["Evidencia borrada antes de tiempo"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14 ~~~ g1_15 ~~~ g1_16 ~~~ g1_17
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; CSF 2.0 e IR 8286 con su texto; ISO/IEC 27001 no leída)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · PM-1"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · PM-9"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · PL-1"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · PL-2"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · CA-1"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · CA-2"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · CA-5"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · CA-7"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · SA-9"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · IA-2"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_14["NIST SP 800-53 Rev.5 · AU-9"]:::fund
  g2_15["NIST SP 800-53 Rev.5 · AU-10"]:::fund
  g2_16["NIST SP 800-53 Rev.5 · AU-11"]:::fund
  g2_17["NIST SP 800-53 Rev.5 · SI-7"]:::fund
  g2_18["NIST SP 800-53 Rev.5 · SI-12"]:::fund
  g2_19["NIST CSF 2.0 · GV.OC-03, GV.RR-02 y GV.PO-02"]:::fund
  g2_20["NIST IR 8286 · cambios de la regulación"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14 ~~~ g2_15 ~~~ g2_16 ~~~ g2_17 ~~~ g2_18 ~~~ g2_19 ~~~ g2_20
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v15" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v16" "Abrir en el repositorio" _blank
 click g1_15 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v17" "Abrir en el repositorio" _blank
 click g1_16 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v18" "Abrir en el repositorio" _blank
 click g1_17 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v19" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_15 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_16 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_17 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_18 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_19 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_20 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Registrar el requisito** — _¿Qué norma o contrato, en qué versión?_<br>Si falla: se trabaja con versiones desactualizadas.
- **2 · Decidir la aplicabilidad** — _¿Quién decide si aplica y por qué?_<br>Si falla: decisiones que nadie puede defender.
- **3 · Asignar controles** — _¿Qué controles y qué dueño sostienen el requisito?_<br>Si falla: un requisito que aplica queda sin ejecución.
- **4 · Sostener con evidencia** — _¿Qué evidencia hay, de cuándo y de quién?_<br>Si falla: evidencia vencida presentada como vigente.
- **5 · Revisar** — _¿Cuándo se vuelve a mirar la decisión?_<br>Si falla: las decisiones envejecen sin revisión.
- **6 · Responder a la auditoría** — _¿Qué se informa, a quién y sin afirmar de más?_<br>Si falla: se afirma cumplimiento sin sostenerlo o se filtra evidencia.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Registrar el requisito | Versión de la fuente registrada | [Validacion.md#v01](Validacion.md#v01) |
|  | Revisión ante cambio regulatorio | [Validacion.md#v13](Validacion.md#v13) |
| 2 · Decidir la aplicabilidad | Decisión por responsable competente | [Validacion.md#v02](Validacion.md#v02) |
|  | Justificación obligatoria | [Validacion.md#v06](Validacion.md#v06) |
|  | Alcance y fecha de determinación | [Validacion.md#v08](Validacion.md#v08) |
|  | No aplicabilidad aprobada con vencimiento | [Validacion.md#v09](Validacion.md#v09) |
| 3 · Asignar controles | Controles y dueño obligatorios | [Validacion.md#v03](Validacion.md#v03) |
|  | Mapeo obligación-control-evidencia | [Validacion.md#v12](Validacion.md#v12) |
| 4 · Sostener con evidencia | Vigencia de la evidencia | [Validacion.md#v04](Validacion.md#v04) |
|  | Evidencia por referencia | [Validacion.md#v05](Validacion.md#v05) |
|  | Evidencia con fecha, fuente y hash | [Validacion.md#v11](Validacion.md#v11) |
|  | Separación entre quien asevera y quien aprueba | [Validacion.md#v10](Validacion.md#v10) |
|  | Retención de la evidencia | [Validacion.md#v19](Validacion.md#v19) |
| 5 · Revisar | Revisión periódica | [Validacion.md#v06](Validacion.md#v06) |
|  | Escalamiento de revisiones vencidas | [Validacion.md#v07](Validacion.md#v07) |
| 6 · Responder a la auditoría | Estados que no afirman cumplimiento | [Validacion.md#v14](Validacion.md#v14) |
|  | Exportación acotada al auditor | [Validacion.md#v15](Validacion.md#v15) |
|  | Hallazgo con plan de acción | [Validacion.md#v16](Validacion.md#v16) |
|  | Autenticación de quien decide, atesta y aprueba | [Validacion.md#v17](Validacion.md#v17) |
|  | Registro de decisiones sin edición | [Validacion.md#v18](Validacion.md#v18) |

**Riesgos cubiertos:** [Decisiones sin responsable](Validacion.md#v02) · [Requisitos sin controles](Validacion.md#v03) · [Evidencia vencida](Validacion.md#v04) · [Decisiones que envejecen](Validacion.md#v06) · [Versión de la norma desactualizada](Validacion.md#v01) · [Determinación sin alcance ni fecha](Validacion.md#v08) · [«No aplica» permanente](Validacion.md#v09) · [Quien asevera también aprueba](Validacion.md#v10) · [Evidencia alterada o sin origen](Validacion.md#v11) · [Mapeo incompleto](Validacion.md#v12) · [Cambio de la norma sin revisión](Validacion.md#v13) · [Se afirma cumplimiento sin sostenerlo](Validacion.md#v14) · [El auditor recibe de más](Validacion.md#v15) · [Hallazgo sin dueño ni fecha](Validacion.md#v16) · [Alguien se hace pasar por quien decide](Validacion.md#v17) · [Se edita una aprobación](Validacion.md#v18) · [Evidencia borrada antes de tiempo](Validacion.md#v19)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; CSF 2.0 e IR 8286 con su texto; ISO/IEC 27001 no leída):** [NIST SP 800-53 Rev.5 · PM-1](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PM-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PL-1](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PL-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-1](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-12](README.md#estándares-y-fundamentos-técnicos) · [NIST CSF 2.0 · GV.OC-03, GV.RR-02 y GV.PO-02](README.md#estándares-y-fundamentos-técnicos) · [NIST IR 8286 · cambios de la regulación](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Se trabaja con una versión desactualizada de la norma | Registrar la versión de la fuente y revisar ante cambios | Versión de la fuente registrada | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Se registra un requisito tomado de un resumen de terceros que no es la fuente oficial | Se identifica la fuente y se contrasta con el original; sin fuente identificable no se registra | Versión de la fuente registrada | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Cambia la norma y las decisiones que dependen de ella siguen como vigentes | Un cambio de versión pasa las decisiones dependientes a «en revisión» con un plazo | Revisión ante cambio regulatorio | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F02 | R · Repudio | Decisiones de aplicabilidad sin responsable identificable | Decisión firmada por un responsable competente | Decisión por responsable competente | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Decide quien no tiene competencia sobre esa norma | Solo decide un rol competente tomado del registro | Decisión por responsable competente | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F02 | S · Suplantación | Alguien se hace pasar por el responsable y firma una decisión | Sesión autenticada; el rol sale del registro y no de la petición | Autenticación de quien decide, atesta y aprueba | [V17](Validacion.md#v17) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | La decisión no dice a qué alcance ni desde cuándo vale y se usa para otro servicio | Alcance y fecha de determinación obligatorios | Alcance y fecha de determinación | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F03 | E · Elevación de privilegios | Un requisito que aplica queda sin controles ni dueño | Asignación obligatoria al aplicar | Controles y dueño obligatorios | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F03 | T · Manipulación | Una obligación apunta a un control inexistente o sin evidencia y el mapeo parece completo | El mapeo se valida contra el catálogo y la entrada figura como «mapeo incompleto» si falta evidencia | Mapeo obligación-control-evidencia | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F06 | R · Repudio | Un «no aplica» sin justificación que nadie puede defender | Justificación y fecha de revisión obligatorias | Justificación obligatoria; Revisión periódica | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F06 | T · Manipulación | Una entrada con evidencia se registra y se lee como «cumple» | El registro solo admite estados de evidencia y no tiene un estado «cumple» | Estados que no afirman cumplimiento | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F08 | E · Elevación de privilegios | Quien decidió el «no aplica» lo aprueba él mismo | El aprobador es distinto de quien decidió | Separación entre quien asevera y quien aprueba | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F08 | S · Suplantación | Alguien se hace pasar por el aprobador | Sesión autenticada del aprobador; el rol sale del registro | Autenticación de quien decide, atesta y aprueba | [V17](Validacion.md#v17) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | Un «no aplica» sin vencimiento queda para siempre | La aprobación vence y, vencida, la norma vuelve a «sin determinar» | No aplicabilidad aprobada con vencimiento | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F09 | R · Repudio | No se puede demostrar quién decidió, quién aprobó y cuándo | Evento correlacionado con los 11 campos, el aprobador y el rol | Registro de decisiones sin edición | [V18](Validacion.md#v18) | escrito en parte, no ejecutado |
| F09 | T · Manipulación | Se edita o se borra el evento de una aprobación | El registro solo admite anexar eventos | Registro de decisiones sin edición | [V18](Validacion.md#v18) | escrito en parte, no ejecutado |
| F09 | I · Divulgación de información | El registro guarda credenciales, tokens o datos personales | Excluir credenciales, tokens y contenido de datos personales | Registro de decisiones sin edición | [V18](Validacion.md#v18) | escrito en parte, no ejecutado |
| F04 | T · Manipulación | Evidencia vencida o sin fecha presentada como vigente | Evidencia fechada con vigencia | Vigencia de la evidencia | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | Copias de evidencia con datos sensibles en el registro | Referencia en lugar de copia | Evidencia por referencia | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F04 | T · Manipulación | La evidencia se altera después de cargarla o no se sabe de dónde viene | Fecha, fuente y hash al cargar; el hash recalculado debe coincidir | Evidencia con fecha, fuente y hash | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F04 | T · Manipulación | La evidencia se borra antes del plazo de retención que fija la obligación | Plazo de retención: no se borra antes | Retención de la evidencia | [V19](Validacion.md#v19) | escrito en parte, no ejecutado |
| F13 | E · Elevación de privilegios | Quien asevera que el control opera también acepta la evidencia | El aprobador es distinto de quien atesta | Separación entre quien asevera y quien aprueba | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F13 | S · Suplantación | Alguien se hace pasar por el dueño o por el aprobador | Sesión autenticada; el rol sale del registro | Autenticación de quien decide, atesta y aprueba | [V17](Validacion.md#v17) | escrito en parte, no ejecutado |
| F13 | T · Manipulación | Se acepta evidencia sin fecha, sin fuente o sin hash | La carga exige fecha, fuente y hash antes de aceptarla | Evidencia con fecha, fuente y hash | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F05 | R · Repudio | Decisiones sin evidencia trazable | Referencia obligatoria en cada entrada que aplica | Evidencia por referencia | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F05 | T · Manipulación | La referencia apunta a un contenido distinto del que se evaluó | El hash guardado permite detectar el cambio | Evidencia con fecha, fuente y hash | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F10 | E · Elevación de privilegios | Una decisión con la revisión vencida sigue figurando como vigente | La revisión vencida se señala y se escala; el estado pasa a «revisión vencida» | Escalamiento de revisiones vencidas | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F10 | E · Elevación de privilegios | Las decisiones envejecen sin que nadie las revise. | Revisión periódica | Revisión periódica | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F10 | E · Elevación de privilegios | La revisión pendiente por un cambio de la norma vence sin que nadie la atienda | Plazo fijo tras el cambio de versión y escalamiento al vencer | Revisión ante cambio regulatorio | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F11 | I · Divulgación de información | La exportación incluye el contenido de la evidencia o las justificaciones internas | Solo referencias, estados y hash | Exportación acotada al auditor | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F11 | E · Elevación de privilegios | El auditor ve entradas de alcances que no le corresponden | La exportación se limita al alcance autorizado | Exportación acotada al auditor | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F11 | S · Suplantación | Alguien se hace pasar por el auditor | Sesión autenticada del auditor y acceso con vencimiento | Autenticación de quien decide, atesta y aprueba | [V17](Validacion.md#v17) | escrito en parte, no ejecutado |
| F11 | T · Manipulación | La exportación presenta como cumplimiento lo que solo es evidencia vigente | Solo estados de evidencia; la conformidad la determina el auditor | Estados que no afirman cumplimiento | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F12 | R · Repudio | Un hallazgo sin dueño ni fecha se pierde y reaparece en la auditoría siguiente | Dueño y fecha obligatorios dentro del máximo | Hallazgo con plan de acción | [V16](Validacion.md#v16) | escrito en parte, no ejecutado |
| F12 | T · Manipulación | El hallazgo se cierra sin evidencia de la remediación | El cierre exige referencia a evidencia | Hallazgo con plan de acción | [V16](Validacion.md#v16) | escrito en parte, no ejecutado |
| F12 | S · Suplantación | Alguien se hace pasar por el auditor y registra un hallazgo falso | Sesión autenticada del auditor | Autenticación de quien decide, atesta y aprueba | [V17](Validacion.md#v17) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio.** Se analizan doce de los trece flujos. Son administrativos F02 y F06 (determinar la aplicabilidad y registrarla), F08 y F09 (aprobar un «no aplica» y registrar la aprobación), F13 (aseverar y aceptar evidencia), F10 (escalar una revisión vencida) y F12 (registrar un hallazgo y su plan). Cruzan un límite de confianza o tocan datos sensibles F01 (la fuente externa es una zona no confiable), F11 y F12 (el auditor está fuera del registro y recibe evidencia), F04 (evidencia sensible) y F05. F03 asigna controles y dueños. F07 va como `sin_stride`.

**Etiquetas STRIDE.** Las filas de F01 sobre la fuente que no es la oficial, las de F02, F08, F13, F11 y F12 sobre alguien que se hace pasar por el responsable, el aprobador, el dueño o el auditor son suplantación. Son elevación de privilegios las de F02 (decide quien no es competente), F03 (requisito sin controles ni dueño), F08 y F13 (quien decide o asevera también aprueba), F10 (una revisión vencida o pendiente por un cambio de la norma deja la decisión como vigente) y F11 (el auditor ve otro alcance). Son manipulación las de F01 sobre la versión desactualizada y el cambio de la norma sin revisión, F02 sobre la decisión sin alcance ni fecha, F03 sobre el mapeo roto, F04 y F05 sobre la evidencia vencida, alterada o borrada antes de tiempo, F06 y F11 sobre el estado que afirma cumplimiento, F08 sobre el «no aplica» sin vencimiento, F09 sobre la edición de la aprobación y F12 sobre el hallazgo cerrado sin evidencia. Son repudio las de F02, F06, F05, F09 y F12 (decisión sin responsable, «no aplica» sin justificación, decisión sin evidencia trazable, aprobación que no se puede demostrar, hallazgo que se pierde). Son divulgación las de F04 (copia de evidencia sensible en el registro), F09 (credenciales o datos personales en el registro) y F11 (la exportación incluye contenido o justificaciones).

**Filas conservadas y nuevas.** Se conservan las siete filas originales (V01 a V06) y V07 se asocia ahora a F10, que antes no existía. Se ampliaron F01 (fuente y cambio de versión), F02 (competencia, sesión, alcance), F03 (mapeo), F04 (hash y retención), F05 (hash) y F06 (estado). Son nuevos los flujos F07 a F13, con sus nodos «Agenda de revisión», «Aprobador independiente» y «Auditor». Antes F02 a F06 apuntaban a V01 a V06 con una sola fila cada uno, y V07 (escalamiento) no tenía un flujo que lo sostuviera: ahora lo prueba F10.

### Flujos sin análisis STRIDE

**F07 (Registro de requisitos → Agenda de revisión, «programar la revisión»).** El evento programado viaja entre dos componentes de la misma zona («Registro de aplicabilidad»): no cruza un límite de confianza, no lleva secretos ni datos sensibles (identificador y fecha) y no es una operación administrativa, porque el alta de la fecha la controla F02 y la revisión vencida se escala en F10. Que cada decisión tenga fecha se prueba donde se registra (V06) y su escalamiento en V07. **Riesgo residual:** un evento programado que no se dispara deja la decisión sin revisar sin un control en este flujo; la vigilancia de cambios de las normas no la hace el registro sino una persona (V13), y ningún caso prueba el calendario real.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Normas, contratos y regulación → Registro de requisitos | Alta de requisito | source_id, source_version, change_ref | 🔒 interno | Sin fuente identificable y sin versión no se registra; un cambio de versión marca las decisiones dependientes como en revisión |
| F07 | Registro de requisitos → Agenda de revisión | Evento programado | requirement_id, review_date | 🔒 interno | Una decisión sin fecha de revisión se rechaza |
| F02 | Registro de requisitos → Responsable competente | Solicitud de decisión | requirement_id, context, applies, scope, decision_date, justification, review_date | 🔒 interno | Decide solo un rol competente tomado del registro, con sesión autenticada, alcance y fecha de determinación |
| F03 | Responsable competente → Controles y dueños | Asignación | requirement_id, control_id, owner_ref | 🔒 interno | Cada control es del catálogo y tiene un dueño |
| F06 | Responsable competente → Registro de decisiones | Registro de decisión | requirement_id, decision, justification, scope, decision_date, review_date | 🔒 interno | Sin motivo, sin fecha de revisión o sin alcance no es válida; el estado no afirma cumplimiento |
| F08 | Responsable competente → Aprobador independiente | Solicitud de aprobación | requirement_id, justification, scope, expires_at, requester_ref | 🔒 interno | El aprobador es distinto de quien decidió, tiene un rol aprobador y fija un vencimiento dentro del máximo |
| F09 | Aprobador independiente → Registro de decisiones | Registro de aprobación | timestamp, correlation_id, requirement_id, subject_ref, operation, decision, reason_code, decided_by_role, approver_ref, evidence_ref, review_date | 🔒 interno | El registro valida identidad, integridad y minimización y solo admite anexar |
| F04 | Controles y dueños → Evidencia referenciada | Carga de evidencia | evidence_ref, collected_at, source, sha256, owner_ref | 🔒 evidencia sensible | La evidencia es referenciada y no copiada, con fecha, fuente y hash; no se borra antes del plazo de retención |
| F13 | Controles y dueños → Aprobador independiente | Aseveración y aceptación de evidencia | requirement_id, control_id, evidence_ref, attester_ref | 🔒 interno | Quien acepta la evidencia es distinto de quien la asevera y tiene un rol aprobador |
| F05 | Evidencia referenciada → Registro de decisiones | Registro | evidence_ref, sha256 | 🔒 interno | Queda trazable y verificable con su hash |
| F10 | Agenda de revisión → Responsable competente | Aviso y escalamiento | requirement_id, reason, due_date, action | 🔒 interno | La revisión vencida o pendiente por un cambio de la norma se señala y se escala |
| F11 | Registro de decisiones → Auditor | Exportación acotada | requirement_id, state, evidence_ref, sha256, access_until | 🔒 evidencia sensible | El auditor se autentica, recibe solo su alcance, solo referencias y hash, con un acceso que vence |
| F12 | Auditor → Controles y dueños | Registro de hallazgo | finding_id, requirement_id, owner_ref, due_date, evidence_ref | 🔒 interno | El hallazgo lleva un dueño y una fecha dentro del máximo y no se cierra sin referencia a evidencia |
<!-- /atlas:interfaces -->

Ejemplo sintético de una entrada del registro (los valores son ficticios):

```json
{"requirement_id": "req-001", "source": "<norma-redacted>", "source_version": "v1", "applies": "si", "scope": ["servicio-reportes"], "decision_date": "2030-01-01", "decided_by": "<rol-redacted>", "review_date": "2030-06-30", "evidence": {"ref": "ev-014", "collected_at": "2030-01-01", "source": "<repositorio-redacted>", "sha256": "<hash-redacted>", "attested_by": "<rol-redacted>", "accepted_by": "<rol-redacted>"}}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos (365 días de vigencia de la evidencia y el tope de 1095 que usan las pruebas, 180 días de revisión y el tope de 365, 365 días del «no aplica» aprobado y el tope de 730, 30 días tras un cambio de la norma y el tope de 90, 30 días de acceso del auditor y el tope de 90, 90 días de un hallazgo y el tope de 365, y 1825 días de retención con un mínimo de 365 en las pruebas) son hipótesis de laboratorio, no política corporativa. La tabla de roles del simulador, el catálogo de controles y la lista de estados también lo son.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Versión de la fuente registrada | `obligatoria` | Registro de requisitos | [NIST CSF 2.0](https://www.nist.gov/cyberframework) · GV.OC-03: los requisitos legales, regulatorios y contractuales sobre ciberseguridad, incluidas las obligaciones de privacidad y libertades civiles, se entienden y se gestionan. Cobertura parcial: no dice que se registre la versión de cada norma (contrastada con el texto de NIST CSWP 29, leído el 2026-12-24 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V01 |
| Decisión por responsable competente | `obligatoria, el rol sale del registro` | Decisión y justificación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-1: el plan del programa de seguridad incluye la identificación y la asignación de roles, responsabilidades y cumplimiento, y lo aprueba un alto funcionario responsable del riesgo que se asume. Cobertura parcial: trata del plan del programa y no de decidir la aplicabilidad de una norma (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST CSF 2.0](https://www.nist.gov/cyberframework) · GV.RR-02: los roles, las responsabilidades y las autoridades sobre la gestión del riesgo de ciberseguridad se establecen, se comunican, se entienden y se hacen cumplir. Cobertura parcial: no menciona la aplicabilidad de las normas (contrastada con el texto de NIST CSWP 29, leído el 2026-12-24 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Justificación obligatoria | `también en «no aplica»` | Decisión y justificación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PL-2: el plan de seguridad y privacidad describe los controles previstos o implementados e incluye el fundamento de cualquier decisión de adaptación (tailoring). Cobertura parcial: trata del plan de un sistema; aplicar la idea a «no aplica» sobre una norma es la lectura del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Controles y dueño obligatorios | `al aplicar` | Controles y evidencia | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-1: el plan del programa de seguridad incluye roles, responsabilidades y coordinación. Cobertura parcial: no habla de asignar un dueño a cada control (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PL-2: el plan identifica a las personas que cumplen los roles y responsabilidades del sistema y describe los controles previstos o implementados para cumplir los requisitos. Cobertura parcial: trata del plan de un sistema (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-9: definir y documentar la supervisión y los roles y responsabilidades sobre los servicios externos de un sistema. Cobertura parcial: se limita a servicios externos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Vigencia de la evidencia | `365 días` | Controles y evidencia | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-7: el monitoreo continuo incluye evaluaciones continuas de los controles; la guía dice que «continuo» implica evaluar a una frecuencia suficiente para respaldar decisiones basadas en riesgo y que distintos controles pueden requerir distinta frecuencia. Cobertura parcial: no fija un plazo de vigencia para la evidencia (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-2: evaluar los controles para determinar si están bien implementados, operan como se pretende y producen el resultado deseado frente a los requisitos, y documentar los resultados en un informe. Cobertura parcial: no trata de la fecha de la evidencia (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V04 |
| Evidencia por referencia | `referencia, no copia` | Controles y evidencia | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría del acceso, la modificación y el borrado no autorizados; la guía incluye entre esa información los datos personales. Cobertura parcial: trata de registros de auditoría y no de evidencia de cumplimiento (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Revisión periódica | `cada 180 días` | Decisión y justificación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PL-2: revisar los planes con la frecuencia que defina la organización y actualizarlos ante cambios del sistema y del entorno. Cobertura parcial: trata del plan de un sistema (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-9: revisar y actualizar la estrategia de gestión de riesgos con la frecuencia que defina la organización o cuando se requiera para atender cambios organizacionales. Cobertura parcial: trata de la estrategia y no de las decisiones de aplicabilidad (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-1: revisar y actualizar el plan del programa de seguridad con la frecuencia que defina la organización. Cobertura parcial: trata del plan del programa (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Escalamiento de revisiones vencidas | `activo` | Decisión y justificación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-7: el monitoreo continuo incluye acciones de respuesta a los resultados del análisis y el reporte del estado a las personas que defina la organización. Cobertura parcial: trata de monitorear controles y no de revisiones de decisiones vencidas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Alcance y fecha de determinación | `obligatorios` | Decisión y justificación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PL-2: los planes se circunscriben al sistema y sus componentes dentro del límite de autorización definido (guía) y describen el contexto operativo y el entorno. Cobertura parcial: trata de un sistema y no del alcance de una determinación de aplicabilidad (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST CSF 2.0](https://www.nist.gov/cyberframework) · GV.OC-03: los requisitos legales, regulatorios y contractuales sobre ciberseguridad se entienden y se gestionan. Cobertura parcial: no menciona alcance ni fecha de cada determinación (contrastada con el texto de NIST CSWP 29, leído el 2026-12-24 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| No aplicabilidad aprobada con vencimiento | `aprobada por otro rol, vence a los 365 días` | Aprobación independiente | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PL-2: el plan incluye el fundamento de las decisiones de adaptación y lo revisa y aprueba el funcionario autorizante o su representante antes de implementarlo. Cobertura parcial: no fija un vencimiento ni se refiere a normas que no aplican (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-1: el plan del programa lo aprueba un alto funcionario responsable del riesgo que se asume. Cobertura parcial: trata del plan del programa (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Separación entre quien asevera y quien aprueba | `obligatoria` | Aprobación independiente | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: identificar y documentar las funciones que se separan y definir las autorizaciones de acceso que lo apoyen; la guía dice que reduce el riesgo de abuso de privilegios sin colusión. Cobertura parcial: trata de autorizaciones de acceso a sistemas; aplicarlo a quien asevera una evidencia y quien la acepta es la lectura del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-10: aportar evidencia irrefutable de que una persona realizó una acción; la guía incluye aprobar información entre las acciones que cubre. Cobertura parcial: describe el objetivo y no la separación entre dos personas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Evidencia con fecha, fuente y hash | `obligatorios, sha256` | Controles y evidencia | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7: emplear herramientas de verificación de integridad para detectar cambios no autorizados en la información y actuar cuando se detecten; la guía incluye entre los mecanismos los hashes criptográficos. Cobertura parcial: no habla de evidencia de cumplimiento ni de su fuente (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría de la modificación y el borrado no autorizados. Cobertura parcial: trata de registros de auditoría (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Mapeo obligación-control-evidencia | `completo antes de «aplica con evidencia vigente»` | Controles y evidencia | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PL-2: el plan describe los controles previstos o implementados para cumplir los requisitos de seguridad y privacidad y proporciona un panorama de esos requisitos. Cobertura parcial: trata del plan de un sistema y no del vínculo obligación-control-evidencia (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-9: exigir que los proveedores de servicios externos cumplan los requisitos de la organización y monitorear que cumplen los controles. Cobertura parcial: se limita a los servicios externos; no habla de registrar obligaciones contractuales (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Revisión ante cambio regulatorio | `30 días desde el cambio de versión` | Registro de requisitos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PL-1: la política de planificación debe ser coherente con las leyes, regulaciones, normas y guías aplicables; la guía incluye entre los eventos que motivan su actualización los cambios en esas leyes y regulaciones. Cobertura parcial: trata de la política de planificación (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-1: la política de evaluación, autorización y monitoreo debe ser coherente con las leyes y regulaciones aplicables; la guía incluye entre los eventos que motivan actualizarla los cambios en esas leyes. Cobertura parcial: trata de la política de la familia CA (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST CSF 2.0](https://www.nist.gov/cyberframework) · GV.PO-02: la política se revisa, se actualiza, se comunica y se hace cumplir para reflejar cambios en requisitos, amenazas, tecnología y misión. Cobertura parcial: trata de la política (contrastada con el texto de NIST CSWP 29, leído el 2026-12-24 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST IR 8286](https://csrc.nist.gov/pubs/ir/8286/final) · los cambios en el panorama de riesgo, incluidos los de la regulación de la industria, pueden requerir revisar periódicamente el apetito, la tolerancia y la capacidad de riesgo. Cobertura parcial: trata del apetito de riesgo y no de las decisiones de aplicabilidad (contrastada con el texto de la publicación, leído el 2026-12-24 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
| Estados que no afirman cumplimiento | `evidencia vigente, nunca «cumple»` | Exportación y hallazgos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-2: los resultados de la evaluación de controles se documentan en un informe, que determina en qué medida los controles están bien implementados y operan como se pretende. Cobertura parcial: describe evaluar y no impide que un registro afirme cumplimiento (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V14 |
| Exportación acotada al auditor | `referencias y hash, solo su alcance, acceso de 30 días` | Exportación y hallazgos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría del acceso no autorizado. Cobertura parcial: trata de registros de auditoría (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema. Cobertura parcial: no menciona entregar evidencia a un auditor (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-2: entregar los resultados de la evaluación de controles a las personas que defina la organización. Cobertura parcial: no habla de acotar el contenido ni el alcance (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V15 |
| Hallazgo con plan de acción | `dueño y fecha, máximo 90 días` | Exportación y hallazgos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-5: elaborar un plan de acción y de hitos que documente las acciones de remediación de las debilidades detectadas en la evaluación de controles y actualizarlo con los hallazgos de evaluaciones, auditorías independientes y monitoreo continuo. Cobertura parcial: no dice que cada hallazgo tenga dueño y fecha ni que no se cierre sin evidencia (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V16 |
| Autenticación de quien decide, atesta y aprueba | `obligatoria, el rol sale del registro` | Aprobación independiente | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-2: identificar y autenticar de forma única a los usuarios de la organización. Cobertura parcial: trata del acceso a sistemas; la sesión de quien decide, atesta o aprueba es la aplicación del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema. Cobertura parcial: no menciona decisiones de cumplimiento (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-10: aportar evidencia irrefutable de que una persona realizó una acción; la guía incluye aprobar información. Cobertura parcial: describe el objetivo y no la sesión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V17 |
| Registro de decisiones sin edición | `solo anexar, 11 campos, sin datos sensibles` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué evento ocurrió, cuándo, dónde, su fuente, su resultado y la identidad asociada; la guía advierte que el registro puede revelar datos personales. Cobertura parcial: no fija estos campos ni dice qué excluir (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría y las herramientas de registro del acceso, la modificación y el borrado no autorizados. Cobertura parcial: no fija que el registro sea solo de anexar (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-10: aportar evidencia irrefutable de que una persona realizó una acción; la guía incluye aprobar información. Cobertura parcial: no dice cómo conservar la decisión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V18 |
| Retención de la evidencia | `no se borra antes de 1825 días` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12: gestionar y conservar la información conforme a las leyes, regulaciones, normas y requisitos operativos aplicables; la guía incluye entre los registros a conservar los de salida de CA-2, CA-5, CA-7 y PL-2. Cobertura parcial: no fija un plazo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-11: conservar los registros de auditoría durante el período que defina la organización para apoyar investigaciones y cumplir los requisitos regulatorios de retención. Cobertura parcial: trata de registros de auditoría (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V19 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-24; la página de csrc.nist.gov de SP 800-53 no se leyó. Del CSF 2.0 (NIST CSWP 29) se leyó el texto de GV.OC-03, GV.RR-02 y GV.PO-02 y de NIST IR 8286 el párrafo sobre los cambios de la regulación; ambos en el PDF de nvlpubs.nist.gov, host que no figura en `sources.json` (las cláusulas lo dicen). PM-15, CA-3, CA-6, RA-2, CM-8, PM-5, SA-4 y PM-31 se leyeron y no se usan como cláusula: PM-15 trata del contacto con grupos de seguridad, CA-3 de acuerdos de intercambio entre sistemas, CA-6 de la autorización de un sistema, RA-2 de la categorización, CM-8 y PM-5 de inventarios de componentes y de sistemas, SA-4 de contratos de adquisición y PM-31 del monitoreo continuo de la organización. No se leyeron normas de la UE (por ejemplo el RGPD o las de IA) ni ninguna otra norma sectorial: el patrón no afirma qué obligación aplica a una organización. ISO/IEC 27001 es de pago, no está aprobada y no se leyó: no se marca contrastada ni sostiene ninguna cláusula.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Versión de la fuente registrada | **Hipótesis.** GV.OC-03 pide entender y gestionar los requisitos legales, regulatorios y contractuales; no dice que se registre la versión de cada norma. Que la fuente sea la oficial y no un resumen es criterio del patrón |
| Decisión por responsable competente | PM-1 incluye la asignación de roles, responsabilidades y cumplimiento y la aprobación por un alto funcionario; GV.RR-02 pide establecer y hacer cumplir roles y autoridades. Ninguna dice quién decide la aplicabilidad de una norma; que el rol salga del registro es diseño del patrón |
| Justificación obligatoria | **Parcial.** PL-2 pide incluir el fundamento de las decisiones de adaptación (tailoring); la lectura para un «no aplica» sobre una norma es del patrón |
| Controles y dueño obligatorios | **Parcial.** PM-1 y PL-2 piden roles y responsables y describir los controles que cumplen los requisitos; SA-9 pide documentar roles sobre servicios externos. Ninguno exige un dueño por control |
| Vigencia de la evidencia | **Hipótesis (valor).** CA-7 dice que «continuo» es una frecuencia suficiente para respaldar decisiones y que cada control puede requerir una distinta; CA-2 pide evaluar y documentar. Ninguno fija un plazo: los 365 días son del laboratorio |
| Evidencia por referencia | **Hipótesis.** AU-9 pide proteger la información de auditoría, incluidos datos personales; que el registro guarde referencias y no copias es diseño del patrón |
| Revisión periódica | **Hipótesis (valor).** PL-2, PM-9 y PM-1 piden revisar con la frecuencia que defina la organización; ninguno fija los 180 días |
| Escalamiento de revisiones vencidas | **Hipótesis.** CA-7 incluye acciones de respuesta y reporte del estado; no trata de revisiones de decisiones vencidas |
| Alcance y fecha de determinación | **Hipótesis.** La guía de PL-2 circunscribe los planes al sistema dentro de su límite de autorización; GV.OC-03 no menciona alcance ni fecha. Que cada determinación lleve alcance y fecha es del patrón |
| No aplicabilidad aprobada con vencimiento | **Hipótesis (valor).** PL-2 pide que el funcionario autorizante apruebe el plan con el fundamento de las adaptaciones y PM-1 que lo apruebe un alto funcionario. Ninguno fija un vencimiento ni habla de normas que no aplican |
| Separación entre quien asevera y quien aprueba | **Parcial.** AC-5 trata de la separación de funciones en las autorizaciones de acceso y AU-10 de aprobar información sin poder repudiarlo; aplicarlo a evidencia y a «no aplica» es la lectura del patrón |
| Evidencia con fecha, fuente y hash | **Hipótesis.** SI-7 pide verificar la integridad (la guía menciona los hashes criptográficos) y AU-9 proteger la información de auditoría de la modificación. Ninguno habla de evidencia de cumplimiento ni de su fuente; sha256 es un valor del laboratorio |
| Mapeo obligación-control-evidencia | **Hipótesis.** PL-2 pide describir los controles que cumplen los requisitos y SA-9 monitorear a los proveedores externos. Ninguno pide un mapeo completo ni un estado «mapeo incompleto» |
| Revisión ante cambio regulatorio | **Hipótesis (valor).** PL-1 y CA-1 incluyen los cambios en las leyes y regulaciones entre los eventos que motivan actualizar la política; GV.PO-02 pide reflejar los cambios en los requisitos; IR 8286 dice que los cambios de la regulación pueden requerir revisar el apetito y la tolerancia al riesgo. Ninguno habla de decisiones de aplicabilidad ni de un plazo: los 30 días son del laboratorio |
| Estados que no afirman cumplimiento | **Hipótesis.** CA-2 distingue evaluar y documentar los resultados; que el registro no tenga un estado «cumple» es criterio del patrón para no sobreafirmar |
| Exportación acotada al auditor | **Hipótesis.** AU-9 y AC-3 tratan de proteger y autorizar el acceso; CA-2 de entregar los resultados a quien defina la organización. Acotar el alcance, el contenido y el vencimiento del acceso es del patrón |
| Hallazgo con plan de acción | **Parcial.** CA-5 pide un plan de acción y de hitos para las debilidades y actualizarlo con los hallazgos de auditorías independientes; no dice que cada hallazgo tenga dueño y fecha ni que no se cierre sin evidencia |
| Autenticación de quien decide, atesta y aprueba | **Parcial.** IA-2 pide identificar y autenticar a los usuarios, AC-3 hacer cumplir las autorizaciones y AU-10 evidencia irrefutable de acciones como aprobar; tratan del acceso a sistemas |
| Registro de decisiones sin edición | **Hipótesis.** AU-3 dice qué contiene un registro, AU-9 pide protegerlo de la modificación y el borrado y AU-10 trata de la evidencia de una aprobación. Los 11 campos y el solo anexar son del patrón |
| Retención de la evidencia | **Hipótesis (valor).** SI-12 pide conservar la información conforme a las leyes y regulaciones aplicables y lista entre los registros de salida de controles los de CA-2, CA-5, CA-7 y PL-2; AU-11 pide conservar los registros de auditoría el período que defina la organización. Ninguno fija un plazo: los 1825 días son del laboratorio, sin cita |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Versión de la fuente registrada | `obligatoria` | cada requisito guarda la fuente identificable y la versión de la norma o del contrato de la que viene; sin una de las dos no se registra | Se decide sobre una versión que ya cambió o sobre un resumen de terceros que nadie contrastó con el original. | Más mantenimiento al cambiar las normas. | V01 |
| Decisión por responsable competente | `obligatoria, el rol sale del registro` | la decide un rol competente sobre esa norma, tomado del registro y no de lo que diga la petición; el patrón la registra y no la sustituye | Decisiones informales que nadie respalda o tomadas por quien no tiene competencia sobre esa norma. | Cuello de botella si hay un solo responsable; se compensa con un suplente del mismo rol y no con relajar la regla. | V02 |
| Justificación obligatoria | `también en «no aplica»` | toda decisión, incluida «no aplica», lleva justificación y alcance | Una exclusión que no se puede defender ante una auditoría. | Más carga documental. | V06 |
| Controles y dueño obligatorios | `al aplicar` | un requisito que aplica tiene controles del catálogo y un dueño asignados | Requisitos que aplican pero nadie ejecuta. | Requiere un catálogo de controles y de dueños actualizado. | V03 |
| Vigencia de la evidencia | `365 días` | la evidencia tiene fecha y vigencia; el plazo lo fija el responsable según el requisito (365 días en el laboratorio; el tope de las pruebas es 1095); la evidencia vencida no sostiene la entrada | Evidencia vencida se presenta como vigente. | Renovar con frecuencia consume tiempo. | V04 |
| Evidencia por referencia | `referencia, no copia` | el registro apunta a la evidencia; no la copia | El registro se vuelve otro repositorio de datos sensibles. | Si el repositorio de origen cambia, la referencia puede romperse; el hash permite detectarlo. | V05 |
| Revisión periódica | `cada 180 días` | revisión en fechas fijas y ante cambios de la fuente; el plazo es criterio del responsable (180 días en el laboratorio; el tope de las pruebas es 365) | Las decisiones envejecen sin que nadie las revise. | Revisiones muy frecuentes pierden profundidad. | V06 |
| Escalamiento de revisiones vencidas | `activo` | las revisiones vencidas se señalan en el registro y se escalan a un responsable distinto del dueño de la decisión | Las revisiones vencidas pasan desapercibidas. | Más avisos si los plazos están mal calibrados. | V07 |
| Alcance y fecha de determinación | `obligatorios` | toda determinación indica a qué sistemas, servicios o entidades se aplica y desde qué fecha; vale solo para ese alcance | Una decisión tomada para un servicio se usa para otro, o nadie sabe desde cuándo rige. | Alcances muy finos multiplican las entradas del registro. | V08 |
| No aplicabilidad aprobada con vencimiento | `aprobada por otro rol, vence a los 365 días` | un «no aplica» no vale hasta que lo aprueba un rol distinto de quien lo decidió; la aprobación vence (365 días en el laboratorio; el tope de las pruebas es 730) y, vencida, la norma vuelve a «sin determinar» | Un «no aplica» permanente que nadie vuelve a mirar, aunque cambie el negocio o la norma. | Vencimientos muy cortos obligan a renovar por inercia y sin revisar de verdad. | V09 |
| Separación entre quien asevera y quien aprueba | `obligatoria` | quien asevera que un control opera y quien acepta la evidencia son personas distintas; quien decidió un «no aplica» no lo aprueba | Quien asevera también aprueba y nadie contrasta lo que afirma. | En equipos pequeños no hay una segunda persona; se compensa con un aprobador de otro equipo y no con relajar la regla. | V10 |
| Evidencia con fecha, fuente y hash | `obligatorios, sha256` | toda evidencia se carga con su fecha, su fuente y el hash del contenido al cargarla (sha256 en el laboratorio); si el hash recalculado no coincide, la evidencia se marca alterada y no sostiene la entrada | Evidencia alterada o sin origen conocido que se presenta como válida. | Recalcular hashes de fuentes que cambian a menudo genera falsas alertas; se compensa con una nueva carga fechada y no con ignorar el hash. | V11 |
| Mapeo obligación-control-evidencia | `completo antes de «aplica con evidencia vigente»` | cada obligación que aplica apunta a controles del catálogo y cada control a evidencia aceptada; si falta un eslabón, la entrada figura como «mapeo incompleto» | Una obligación figura como sostenida con un control inexistente o sin evidencia. | Mantener el catálogo y el mapeo exige un dueño y tiempo. | V12 |
| Revisión ante cambio regulatorio | `30 días desde el cambio de versión` | cuando cambia la versión de una norma o de un contrato, las decisiones que dependen de ella pasan a «en revisión» y se revisan en un plazo fijo (30 días en el laboratorio; el tope de las pruebas es 90) | Una decisión de aplicabilidad sigue vigente sobre una norma que ya cambió. | Plazos muy cortos saturan al responsable cuando cambian muchas normas a la vez. | V13 |
| Estados que no afirman cumplimiento | `evidencia vigente, nunca «cumple»` | el registro informa estados de evidencia (por ejemplo «aplica con evidencia vigente» o «mapeo incompleto») y no tiene un estado «cumple»; la conformidad la determina un auditor competente | Una entrada con evidencia se lee como cumplimiento y se afirma ante un auditor o un cliente más de lo que se probó. | Un estado muy cauteloso puede no bastar para quien necesita una constancia; se resuelve con el informe del auditor y no con el estado. | V14 |
| Exportación acotada al auditor | `referencias y hash, solo su alcance, acceso de 30 días` | el auditor autenticado recibe solo referencias, estados y hash de las entradas de su alcance, con un acceso que vence (30 días en el laboratorio; el tope de las pruebas es 90); nunca contenido de la evidencia ni justificaciones internas | El auditor, o quien se haga pasar por él, se lleva evidencia sensible o decisiones de otros alcances. | Un acceso muy corto obliga a repetir el alta del auditor durante una auditoría larga. | V15 |
| Hallazgo con plan de acción | `dueño y fecha, máximo 90 días` | todo hallazgo se registra con un dueño y una fecha límite (90 días en el laboratorio; el tope de las pruebas es 365) y no se cierra sin referencia a la evidencia | Un hallazgo sin dueño ni fecha se pierde y el mismo incumplimiento reaparece en la auditoría siguiente. | Plazos muy cortos llevan a cerrar hallazgos sin remediar de verdad. | V16 |
| Autenticación de quien decide, atesta y aprueba | `obligatoria, el rol sale del registro` | decidir, atestar, aprobar, exportar y registrar hallazgos solo se aceptan con una sesión autenticada; el rol sale del registro y no de lo que diga la petición | Alguien se hace pasar por el responsable, el aprobador o el auditor y deja una decisión o un hallazgo que no le corresponde. | Sesiones muy cortas o con autenticación pesada llevan a aprobar por correo, fuera del registro. | V17 |
| Registro de decisiones sin edición | `solo anexar, 11 campos, sin datos sensibles` | cada decisión, aprobación, exportación y cambio deja un evento con 11 campos (sello de tiempo, correlación, requisito, sujeto, operación, decisión, motivo, rol, aprobador, evidencia y fecha de revisión), sin credenciales, tokens ni contenido de datos personales; el registro solo admite anexar | No se puede demostrar quién decidió, quién aprobó y cuándo; el evento de una aprobación se edita o el registro guarda secretos. | Un registro rígido dificulta corregir un error de captura; se compensa con un evento de corrección que enlaza al anterior. | V18 |
| Retención de la evidencia | `no se borra antes de 1825 días` | la evidencia y las decisiones no se borran antes del plazo de retención que fije la obligación aplicable (1825 días en el laboratorio, sin cita; el mínimo de las pruebas es 365); vencido el plazo, se borra con un evento | La evidencia se borra antes de que la pida la auditoría o un regulador, o se conserva más de lo que la norma permite. | Conservar de más aumenta la superficie de datos sensibles y puede chocar con la minimización de datos personales. | V19 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Registro de requisitos | [Campos obligatorios y versión de la fuente](config.yaml) | [Versión de la fuente registrada](Validacion.md#v01)<br>[Revisión ante cambio regulatorio](Validacion.md#v13) |
| Decisión y justificación | [Reglas de decisión](config.yaml) | [Decisión por responsable competente](Validacion.md#v02)<br>[Justificación obligatoria](Validacion.md#v06)<br>[Revisión periódica](Validacion.md#v06)<br>[Escalamiento de revisiones vencidas](Validacion.md#v07)<br>[Alcance y fecha de determinación](Validacion.md#v08) |
| Controles y evidencia | [Vínculo, evidencia y vigencia](config.yaml) | [Controles y dueño obligatorios](Validacion.md#v03)<br>[Vigencia de la evidencia](Validacion.md#v04)<br>[Evidencia por referencia](Validacion.md#v05)<br>[Evidencia con fecha, fuente y hash](Validacion.md#v11)<br>[Mapeo obligación-control-evidencia](Validacion.md#v12) |
| Aprobación independiente | [Aprobación y autenticación](config.yaml) | [No aplicabilidad aprobada con vencimiento](Validacion.md#v09)<br>[Separación entre quien asevera y quien aprueba](Validacion.md#v10)<br>[Autenticación de quien decide, atesta y aprueba](Validacion.md#v17) |
| Exportación y hallazgos | [Estados, exportación y hallazgos](config.yaml) | [Estados que no afirman cumplimiento](Validacion.md#v14)<br>[Exportación acotada al auditor](Validacion.md#v15)<br>[Hallazgo con plan de acción](Validacion.md#v16) |
| Registro protegido | [Registro y retención](config.yaml) | [Registro de decisiones sin edición](Validacion.md#v18)<br>[Retención de la evidencia](Validacion.md#v19) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_registro_aplicabilidad_simulada.py`](pruebas/test_registro_aplicabilidad_simulada.py) | Criterio de V01 a V19 contra un registro de aplicabilidad simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), y contra variantes defectuosas de `config.yaml`. Las normas, los requisitos, las evidencias, los hash, los roles y los días son diccionarios, cadenas y números en memoria con nombres sintéticos; no hay normas, organizaciones, repositorios de evidencia ni auditores reales. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1
```

## Operación y escenarios de fallo

- Cambio de una norma: las decisiones que dependen de ella pasan a «en revisión» con un plazo fijo; vencido el plazo se escala.
- Evidencia vencida: la entrada pasa a «aplica sin evidencia vigente»; no se considera sostenida.
- Evidencia alterada (el hash recalculado no coincide): se marca alterada, no sostiene la entrada y se vuelve a cargar con una fecha nueva; el original no se borra antes del plazo de retención.
- Responsable ausente: la decisión queda pendiente hasta que otro responsable competente la tome.
- «No aplica» vencido: la norma vuelve a «sin determinar» y se decide de nuevo.
- Revisión periódica incumplida: se señala en el registro y se escala a un responsable distinto del dueño de la decisión.
- Un solo aprobador disponible: decide un suplente del mismo rol, de otro equipo; quien decidió o atestó nunca aprueba.
- Hallazgo del auditor: se registra con dueño y fecha; no se cierra sin referencia a evidencia.
- Error de captura en el registro: se corrige con un evento nuevo que enlaza al anterior; el original no se edita.

## Riesgo residual y límites

- **No es asesoría jurídica:** la decisión de aplicabilidad corresponde a un responsable competente; este patrón la registra, no la sustituye. Qué normas aplican a una organización lo determina quien tiene competencia sobre la fuente oficial.
- **Sin afirmación de cumplimiento:** que haya evidencia vigente no significa que se cumpla; el registro no tiene un estado «cumple» y el patrón no lo declara. La conformidad la determina un auditor competente.
- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; el CSF 2.0 y la IR 8286 con su texto (leído en un host que no figura en `sources.json`). OSA SP-018 se leyó en la tarjeta local. ISO/IEC 27001 y COBIT no se leyeron; ninguna norma de la UE ni sectorial se leyó.
- **Valores:** los 365 días de vigencia, los 180 de revisión, los 365 del «no aplica» aprobado, los 30 tras un cambio de la norma, los 30 de acceso del auditor, los 90 de un hallazgo, los 1825 de retención, sus topes y todos los valores de `config.yaml` son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables. La retención real la fija cada obligación.
- **Alcance de las citas:** las fuentes leídas tratan de planificación, evaluación y monitoreo de sistemas; ninguna dice que un registro de aplicabilidad deba cumplir este patrón. Las citas dicen qué texto se leyó y no afirman que el patrón cumpla esas publicaciones.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo y no toca ninguna organización, norma, repositorio de evidencia ni auditor reales.
- **Lo que el modelo no alcanza:** detectar que una norma cambió (hoy lo hace una persona), que la fuente registrada sea la oficial, que el control elegido sostenga de verdad la obligación, la independencia real entre las personas, la custodia de la evidencia en su origen y la remediación real de un hallazgo no los comprueba ningún caso automático (V01, V10, V11, V12, V13, V16).
- **Dependencias:** quién ocupa cada rol (patrón «Decisión delegada y registro de autoridad»), la aceptación del riesgo residual (patrón «Tratamiento y aceptación de riesgo residual») y la regulación de IA (dominio 10) son de otros patrones o dominios y solo se registran; las políticas de `01. Gobierno y Riesgo/Políticas/` no se modifican.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`; antes describían otros flujos y otros parámetros.
- **OSA:** SP-018 se leyó; ver «Estándares y fundamentos técnicos».
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Inventariar las normas y contratos con obligaciones de seguridad y su fuente oficial.
2. Definir quién decide la aplicabilidad de cada una (responsable competente) y quién aprueba (otro rol).
3. Crear el registro con los campos mínimos (fuente, versión, alcance, fecha, justificación, revisión) y la plantilla de justificación.
4. Vincular cada requisito que aplica con controles del catálogo y evidencia por referencia, con dueño, fecha, fuente y hash.
5. Establecer revisiones periódicas, el plazo ante un cambio de la norma y quién vigila esos cambios.
6. Acordar con el auditor qué recibe (referencias, estados y hash de su alcance), por cuánto tiempo y cómo se registran los hallazgos.
7. Ejecutar los casos de `Validacion.md` sobre un conjunto piloto y guardar la evidencia.

## Estándares y fundamentos técnicos

- [ISO/IEC 27001](https://www.iso.org/standard/27001): norma de pago y no aprobada en el repositorio; no se leyó, no se marca contrastada y no sostiene ninguna cláusula de este patrón. Se nombra solo porque suele ser una de las fuentes que un registro de aplicabilidad contiene.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): PM-1, PM-9, PL-1, PL-2, CA-1, CA-2, CA-5, CA-7, SA-9, AC-3, AC-5, IA-2, AU-3, AU-9, AU-10, AU-11, SI-7 y SI-12. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-24; la página de csrc.nist.gov no se leyó. PM-15, CA-3, CA-6, RA-2, CM-8, PM-5, SA-4 y PM-31 se leyeron y no se usan como cláusula (ver «Qué respalda cada cita y qué falta»).
- [NIST CSF 2.0](https://www.nist.gov/cyberframework): se leyó el texto de GV.OC-03 (requisitos legales, regulatorios y contractuales), GV.RR-02 y GV.PO-02 en el PDF de NIST CSWP 29 (nvlpubs.nist.gov, host no registrado).
- [NIST IR 8286](https://csrc.nist.gov/pubs/ir/8286/final): se leyó el texto sobre los cambios de la regulación y la revisión del apetito y la tolerancia al riesgo, en el PDF de nvlpubs.nist.gov (host no registrado).
- [OSA SP-018 Information Security Management System](../../../../osa/patterns/sp-018.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-018/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta local. No hay un patrón de OSA de registro de aplicabilidad. SP-018 incluye la amenaza T-IS-002 (incumplimiento regulatorio y fallo de auditoría), asociada a CA-02, CA-04, CA-07 y CA-05, que es el riesgo de fondo de este patrón; T-IS-014 (deriva entre marcos: los conjuntos de controles de ISO 27001, SOC 2, NIS2, DORA e ISO 42001 divergen con el tiempo) coincide con la versión de la fuente y la revisión ante un cambio (V01, V13); T-IS-013 (evidencia de seguro cibernético que falla) coincide con la evidencia vigente (V04); T-IS-012 (uso de IA fuera del alcance del sistema de gestión) enlaza con el dominio 10. SP-018 lista CA-01, CA-02, CA-05, CA-07, PL-01, PM-01 y PM-09 entre los controles críticos y PL-02, RA-02 y AU-01 entre los importantes; no trae una amenaza sobre un «no aplica» sin aprobación ni sobre la exportación al auditor.
- Los demás valores (plazos, estados, catálogo de controles, hash y retención) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).
- Normativa aplicable de cada jurisdicción: fuente primaria de cada requisito, a contrastar por el responsable competente. Ninguna se leyó para este patrón.

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
