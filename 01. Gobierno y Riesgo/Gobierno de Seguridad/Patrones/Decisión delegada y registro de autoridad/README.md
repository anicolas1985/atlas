# Decisión delegada y registro de autoridad

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Cada decisión de seguridad la toma un comité o rol con mandato y delegación vigentes en el momento de decidir, distinto de quien la propuso, y queda en un acta que nadie edita, con la autoridad con que se tomó y fecha de revisión. La delegación tiene alcance, límite y vencimiento, se puede revocar y no se sub-delega.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-23, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Mandato y delegación vigentes, quórum, conflictos de interés, acta versionada y fecha de revisión |
| Alcance ampliado (versión 0.2) | Quién delega y a quién, alcance y límite de la delegación, vencimiento, revocación (incluida la de quien cambia de cargo), sub-delegación prohibida, decisiones reservadas a su titular, separación entre proponente y decisor, verificación de la autoridad en el momento de decidir, quórum y conflictos de interés, decisor y otorgante autenticados, respuesta mínima, diez campos del evento y registro sin ediciones |
| Fuera de alcance | Ejecución técnica de las decisiones |
| Fuera de alcance ampliado (versión 0.2) | Qué decide cada severidad de riesgo y la expiración de una aceptación (los define «Tratamiento y aceptación de riesgo residual»), el directorio de identidades, el sistema real de personal, el calendario real de revisiones y la firma electrónica de las actas |

## Aplicabilidad

**Úsalo cuando:** las decisiones de seguridad se toman sin mandato claro o se aprueban por quien ya no tiene la autoridad.

**No lo uses (o adáptalo) cuando:** la organización es muy pequeña y una persona decide todo.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Una excepción de seguridad la aprobó un gerente que había cambiado de puesto tres meses atrás. Nadie revisó su vigencia, la delegación no tenía vencimiento y nunca se revocó. Cuando hay un incidente, se descubre que la decisión no estaba bajo su mandato y no se puede defender ante el regulador.

**La idea.** El titular de la autoridad otorga cada delegación con las clases de decisión que cubre, un límite y un vencimiento, y no se puede sub-delegar; las decisiones que la dirección se reservó no se delegan. Un aviso de personal revoca las delegaciones de quien cambia de cargo. Al decidir, el decisor comprueba su autoridad en el registro en ese momento, no es quien propuso el expediente, hay quórum y quien tiene un conflicto se abstiene. La decisión queda en un acta que nadie edita, con el aprobador, la autoridad con que se tomó y fecha de revisión.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El expediente llega al comité**

El proponente y la secretaría arman el expediente con el alcance y el riesgo; se coteja mandato, delegación, vigencia y quórum.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SEC["Proponente y secretaría<br/>&nbsp;"]
  A["👤 Proponente y secretaría<br/>arman el expediente"]
 end
 subgraph COM["Comité con mandato<br/>&nbsp;"]
  B["🛡 Comité con mandato<br/>mandato, vigencia, quórum"]
  MAN[/"📜 Mandato y delegaciones<br/>alcance, límite y vencimiento"/]
 end
 A -->|"F05 · cotejar mandato y vigencia"| MAN
 A -->|"F01 · expediente"| B
 style SEC fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style COM fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Proponente y secretaría → Mandato y delegaciones | Consulta de mandato | authority_ref, vigencia, alcance, quórum | 🔒 interno | Se rechaza una delegación vencida, revocada, de otra clase o por encima de su límite; el authority_ref se resuelve en el registro y no se acepta lo que declare el proponente. |
| F01 | Proponente y secretaría → Comité con mandato | Expediente y flujo de aprobación | decision_id, scope, authority_ref, risk_ref, proposer_ref | 🔒 interno | La secretaría coteja mandato, delegación, vigencia y quórum; los miembros declaran conflictos; el proponente no es el decisor. |

**2. El comité decide con mandato**

Cada miembro declara conflictos, el decisor comprueba su autoridad en el momento de decidir y la decisión la toma el rol que el mandato define.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SEC["Proponente y secretaría<br/>&nbsp;"]
  A["👤 Proponente y secretaría<br/>arman el expediente"]
 end
 subgraph COM["Comité con mandato<br/>&nbsp;"]
  B["🛡 Comité con mandato<br/>mandato, vigencia, quórum"]
  MAN[/"📜 Mandato y delegaciones<br/>alcance, límite y vencimiento"/]
  CI{{"⚠ Declaración de conflicto de interés"}}
 end
 subgraph REG["Registro de decisiones<br/>&nbsp;"]
  C[("⚙ Registro de decisiones<br/>acta versionada")]
 end
 B -->|"F06 · declarar conflictos"| CI
 B -->|"F10 · verificar la autoridad al decidir"| MAN
 B -->|"F02 · acta"| C
 B -->|"F03 · resultado"| A
 style SEC fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style COM fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style REG fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Comité con mandato → Declaración de conflicto de interés | Declaración | miembro, conflicto, abstención | 🔒 interno | El miembro conflictuado no vota y no cuenta para el quórum |
| F10 | Comité con mandato → Mandato y delegaciones | Consulta de delegación vigente | decision_ref, approver_ref, clase, importe | 🔒 interno | El decisor consulta el registro en el momento de decidir; si el registro no responde, no se decide. |
| F02 | Comité con mandato → Registro de decisiones | Acta versionada con control de acceso | decision_id, status, owner, review_date, authority_ref | 🔒 interno | El custodio comprueba que los aprobadores estén autorizados, que la clase no sea reservada y preserva la versión. |
| F03 | Comité con mandato → Proponente y secretaría | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. El acta queda versionada y revisable**

La decisión se registra con responsable, la autoridad con que se tomó y fecha de revisión.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph COM["Comité con mandato<br/>&nbsp;"]
  B["🛡 Comité con mandato<br/>mandato, vigencia, quórum"]
 end
 subgraph REG["Registro de decisiones<br/>&nbsp;"]
  C[("⚙ Registro de decisiones<br/>acta versionada")]
  L[("🗄 Registro protegido")]
  REV{{"⏱ Agenda de revisión"}}
 end
 C -->|"F07 · fijar fecha de revisión"| REV
 B -.->|"F04 · decisión y correlación"| L
 style COM fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style REG fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Registro de decisiones → Agenda de revisión | Evento programado | decision_id, review_date | 🔒 interno | Una decisión sin fecha de revisión se rechaza |
| F04 | Comité con mandato → Registro protegido | Canal de auditoría aprobado | timestamp, correlation_id, subject_ref, decisión, reason_code, policy_version, operation, object_ref, approver_ref, authority_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |

**4. Se otorga, se revoca y se acota la delegación**

El titular de la autoridad otorga la delegación con clases, límite y vencimiento, y la revoca; un aviso de personal revoca las delegaciones de quien cambia de cargo.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph COM["Comité con mandato<br/>&nbsp;"]
  MAN[/"📜 Mandato y delegaciones<br/>alcance, límite y vencimiento"/]
  TIT["👤 Titular de la autoridad<br/>otorga y revoca"]
 end
 subgraph PER["Personal (otro dominio)<br/>&nbsp;"]
  RH[("👥 Altas, bajas y traslados<br/>fuente del cargo")]
 end
 TIT -->|"F08 · otorgar una delegación"| MAN
 TIT -->|"F09 · revocar una delegación"| MAN
 RH -->|"F11 · informar baja o traslado"| MAN
 style COM fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style PER fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Titular de la autoridad → Mandato y delegaciones | Alta de delegación | delegado, clases, límite, vencimiento, otorgante_ref | 🔒 interno | Solo el titular de la clase otorga; la delegación lleva clases, límite y un vencimiento dentro del máximo, y no es sobre una clase reservada ni para quien la otorga. |
| F09 | Titular de la autoridad → Mandato y delegaciones | Baja de delegación | delegación_ref, motivo, revocador_ref | 🔒 interno | Solo el titular o su superior revoca; la revocación vale desde su registro y las decisiones anteriores no se tocan. |
| F11 | Altas, bajas y traslados → Mandato y delegaciones | Aviso de personal | persona_ref, tipo de cambio, fecha | 🔒 interno | La baja o el traslado de una persona revoca sus delegaciones dentro del plazo. |

_Zonas: 🟥 Zona no confiable · 🟨 Gobierno y decisión · 🟦 Identidad · 🟪 Datos. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F11 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Proponente y secretaría<br/>arman el expediente
 participant n_B as 🛡 Comité con mandato<br/>mandato, vigencia, quórum
 participant n_MAN as 📜 Mandato y delegaciones<br/>alcance, límite y vencimiento
 participant n_CI as ⚠ Declaración de conflicto de interés
 participant n_TIT as 👤 Titular de la autoridad<br/>otorga y revoca
 participant n_RH as 👥 Altas, bajas y traslados<br/>fuente del cargo
 participant n_C as ⚙ Registro de decisiones<br/>acta versionada
 participant n_L as 🗄 Registro protegido
 participant n_REV as ⏱ Agenda de revisión
 rect rgb(224,242,254)
 Note over n_A,n_MAN: 1. El expediente llega al comité
 n_A->>n_MAN: F05 · cotejar mandato y vigencia
 n_A->>n_B: F01 · expediente
 end
 rect rgb(236,253,245)
 Note over n_A,n_C: 2. El comité decide con mandato
 n_B->>n_CI: F06 · declarar conflictos
 n_B->>n_MAN: F10 · verificar la autoridad al decidir
 n_B->>n_C: F02 · acta
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_REV: 3. El acta queda versionada y revisable
 n_C->>n_REV: F07 · fijar fecha de revisión
 n_B-->>n_L: F04 · decisión y correlación
 end
 rect rgb(245,243,255)
 Note over n_MAN,n_RH: 4. Se otorga, se revoca y se acota la delegación
 n_TIT->>n_MAN: F08 · otorgar una delegación
 n_TIT->>n_MAN: F09 · revocar una delegación
 n_RH->>n_MAN: F11 · informar baja o traslado
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una decisión

El titular de la autoridad otorga una delegación con las clases de decisión que cubre, un límite y un vencimiento, y la revoca cuando deja de hacer falta (F08, F09); un aviso de personal revoca las delegaciones de quien se da de baja o cambia de cargo (F11). El proponente y la secretaría arman el expediente y cotejan el mandato (F05, F01). Al decidir, el decisor consulta el registro de nuevo en ese momento y, si el registro no responde, no se decide (F10); el miembro con un conflicto declarado se abstiene y no cuenta para el quórum (F06).

El acta registra la decisión solo si el rol está en el mandato, la clase y el importe caben en la delegación, la clase no es de las reservadas a su titular y hay una fecha de revisión (F02). El proponente recibe el identificador, la decisión y un código de motivo, sin saber quién tiene la delegación ni cuál es su límite (F03). Cada decisión deja un evento con su aprobador y la autoridad con que se tomó, sin credenciales ni tokens, que el registro no admite editar (F04); la fecha de revisión se programa aparte (F07).

## Relación con «Tratamiento y aceptación de riesgo residual»

Este patrón define el registro de autoridad para cualquier clase de decisión de seguridad. El patrón «Tratamiento y aceptación de riesgo residual» (patrón 1 del dominio, V14 y V19) usa un registro parecido para aceptar riesgos según su severidad. Quedan separados así, sin repetir ni contradecir:

- **Este patrón** es dueño de las reglas generales de la delegación: quién otorga y revoca, alcance y límite, vencimiento, sub-delegación, revocación por cambio de cargo y verificación al decidir. Sus valores de laboratorio coinciden con los del otro patrón (365 días de vencimiento máximo y tope de 730 en las pruebas).
- **El patrón de riesgo residual** es dueño de qué rol acepta cada severidad (crítico, comité de riesgos; alto, dirección; medio, responsable de dominio; bajo, dueño del servicio), de la justificación, del plazo de cada aceptación y de su expiración. Este patrón no repite esa correspondencia.
- **Coincidencia:** este patrón reserva a su titular la clase «aceptación de un riesgo crítico» (`critical-risk-acceptance`), que en el otro patrón corresponde al comité de riesgos; ninguno la delega. Para las severidades menores, quien otorga la delegación es el que define el otro patrón (la función ejecutiva de riesgo), que en este modelo es el titular de esa clase.
- **Discrepancia abierta con SP 800-37 (tarea R-4):** NIST dice que la aceptación explícita del riesgo es del oficial autorizador y no se delega. Aquí la reserva se limita a la clase crítica. Si la organización sigue R-4 al pie de la letra, agrega todas las clases de aceptación de riesgo a `governance.reserved_decisions` y el patrón de riesgo residual deja de asignar autoridad por severidad. La decisión es del usuario y se registra en las notas.

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Otorgar la delegación"]
  direction TB
  sp1[" "]:::sep
  c1_1["Otorgante con autoridad propia"]:::ctl
  c1_2["Alcance y límite de la delegación"]:::ctl
  c1_3["Vencimiento de la delegación"]:::ctl
  c1_4["Sub-delegación prohibida"]:::ctl
  c1_5["Decisiones reservadas"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3 ~~~ c1_4 ~~~ c1_5
 end
 subgraph S2["2 · Verificar el mandato"]
  direction TB
  sp2[" "]:::sep
  c2_1["Registro de delegaciones obligatorio"]:::ctl
  c2_2["Rol de aprobación definido por el mandato"]:::ctl
  c2_3["Verificación de la autoridad al decidir"]:::ctl
  c2_4["Decisor y otorgante autenticados"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3 ~~~ c2_4
 end
 subgraph S3["3 · Decidir"]
  direction TB
  sp3[" "]:::sep
  c3_1["Separación entre proponente y decisor"]:::ctl
  c3_2["Quórum de la decisión"]:::ctl
  c3_3["Abstención por conflicto de interés"]:::ctl
  c3_4["Respuesta mínima al proponente"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3 ~~~ c3_4
 end
 subgraph S4["4 · Registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Campos del evento de decisión"]:::ctl
  c4_2["Registro de decisiones sin edición"]:::ctl
  c4_3["Datos excluidos del registro"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3
 end
 subgraph S5["5 · Revisar y revocar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Fecha de revisión obligatoria"]:::ctl
  c5_2["Efecto de la revocación"]:::ctl
  c5_3["Revocación al cambiar de cargo"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v19" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c1_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c1_5 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c2_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v18" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c3_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v17" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v16" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v10" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Aprueba quien no tiene mandato vigente"]:::amen
  g1_2["Se decide con un rol que el mandato no prevé"]:::amen
  g1_3["Una decisión envejece sin revisarse"]:::amen
  g1_4["El registro guarda credenciales o tokens"]:::amen
  g1_5["La delegación cubre más de lo que se quiso delegar"]:::amen
  g1_6["La delegación no vence"]:::amen
  g1_7["Se decide con una delegación revocada entre el expediente y la reunión"]:::amen
  g1_8["El proponente aprueba su propio expediente"]:::amen
  g1_9["La revocación no surte efecto"]:::amen
  g1_10["Quien cambió de puesto sigue decidiendo"]:::amen
  g1_11["Un delegado delega a su vez"]:::amen
  g1_12["Un delegado toma una decisión reservada"]:::amen
  g1_13["Se decide sin quórum"]:::amen
  g1_14["Vota un miembro con conflicto de interés"]:::amen
  g1_15["Una decisión no se puede atribuir"]:::amen
  g1_16["Se edita o se borra una decisión"]:::amen
  g1_17["La respuesta revela quién tiene la delegación"]:::amen
  g1_18["Alguien se hace pasar por el decisor o el titular"]:::amen
  g1_19["Quien no tiene autoridad otorga o revoca una delegación"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14 ~~~ g1_15 ~~~ g1_16 ~~~ g1_17 ~~~ g1_18 ~~~ g1_19
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-37, 800-39 y CSF 2.0 con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · PM-10"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · PM-29"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · PM-1"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CA-6"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AC-2"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · IA-2"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · PS-4"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · PS-5"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · AU-9"]:::fund
  g2_14["NIST SP 800-53 Rev.5 · AU-10"]:::fund
  g2_15["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_16["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_17["NIST SP 800-37 Rev. 2 · delegación de tareas y R-4"]:::fund
  g2_18["NIST SP 800-39 · decisiones reservadas y delegables"]:::fund
  g2_19["NIST CSF 2.0 · GV.RR-02"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14 ~~~ g2_15 ~~~ g2_16 ~~~ g2_17 ~~~ g2_18 ~~~ g2_19
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_15 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v15" "Abrir en el repositorio" _blank
 click g1_16 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v16" "Abrir en el repositorio" _blank
 click g1_17 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v17" "Abrir en el repositorio" _blank
 click g1_18 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v18" "Abrir en el repositorio" _blank
 click g1_19 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v19" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_15 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_16 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_17 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_18 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_19 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Otorgar la delegación** — _¿Quién delega, a quién, hasta dónde y hasta cuándo?_<br>Si falla: autoridad sin dueño ni límite.
- **2 · Verificar el mandato** — _¿Quién puede decidir esto, ahora?_<br>Si falla: aprobaciones sin autoridad.
- **3 · Decidir** — _¿Decide quien corresponde y sin interés propio?_<br>Si falla: decisiones que no se pueden defender.
- **4 · Registrar** — _¿Queda el acta y con qué autoridad?_<br>Si falla: decisiones perdidas o sin atribución.
- **5 · Revisar y revocar** — _¿Sigue vigente?_<br>Si falla: decisiones y delegaciones eternas.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Otorgar la delegación | Otorgante con autoridad propia | [Validacion.md#v19](Validacion.md#v19) |
|  | Alcance y límite de la delegación | [Validacion.md#v05](Validacion.md#v05) |
|  | Vencimiento de la delegación | [Validacion.md#v06](Validacion.md#v06) |
|  | Sub-delegación prohibida | [Validacion.md#v11](Validacion.md#v11) |
|  | Decisiones reservadas | [Validacion.md#v12](Validacion.md#v12) |
| 2 · Verificar el mandato | Registro de delegaciones obligatorio | [Validacion.md#v01](Validacion.md#v01) |
|  | Rol de aprobación definido por el mandato | [Validacion.md#v02](Validacion.md#v02) |
|  | Verificación de la autoridad al decidir | [Validacion.md#v07](Validacion.md#v07) |
|  | Decisor y otorgante autenticados | [Validacion.md#v18](Validacion.md#v18) |
| 3 · Decidir | Separación entre proponente y decisor | [Validacion.md#v08](Validacion.md#v08) |
|  | Quórum de la decisión | [Validacion.md#v13](Validacion.md#v13) |
|  | Abstención por conflicto de interés | [Validacion.md#v14](Validacion.md#v14) |
|  | Respuesta mínima al proponente | [Validacion.md#v17](Validacion.md#v17) |
| 4 · Registrar | Campos del evento de decisión | [Validacion.md#v15](Validacion.md#v15) |
|  | Registro de decisiones sin edición | [Validacion.md#v16](Validacion.md#v16) |
|  | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
| 5 · Revisar y revocar | Fecha de revisión obligatoria | [Validacion.md#v03](Validacion.md#v03) |
|  | Efecto de la revocación | [Validacion.md#v09](Validacion.md#v09) |
|  | Revocación al cambiar de cargo | [Validacion.md#v10](Validacion.md#v10) |

**Riesgos cubiertos:** [Aprueba quien no tiene mandato vigente](Validacion.md#v01) · [Se decide con un rol que el mandato no prevé](Validacion.md#v02) · [Una decisión envejece sin revisarse](Validacion.md#v03) · [El registro guarda credenciales o tokens](Validacion.md#v04) · [La delegación cubre más de lo que se quiso delegar](Validacion.md#v05) · [La delegación no vence](Validacion.md#v06) · [Se decide con una delegación revocada entre el expediente y la reunión](Validacion.md#v07) · [El proponente aprueba su propio expediente](Validacion.md#v08) · [La revocación no surte efecto](Validacion.md#v09) · [Quien cambió de puesto sigue decidiendo](Validacion.md#v10) · [Un delegado delega a su vez](Validacion.md#v11) · [Un delegado toma una decisión reservada](Validacion.md#v12) · [Se decide sin quórum](Validacion.md#v13) · [Vota un miembro con conflicto de interés](Validacion.md#v14) · [Una decisión no se puede atribuir](Validacion.md#v15) · [Se edita o se borra una decisión](Validacion.md#v16) · [La respuesta revela quién tiene la delegación](Validacion.md#v17) · [Alguien se hace pasar por el decisor o el titular](Validacion.md#v18) · [Quien no tiene autoridad otorga o revoca una delegación](Validacion.md#v19)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-37, 800-39 y CSF 2.0 con su texto):** [NIST SP 800-53 Rev.5 · PM-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PM-29](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PM-1](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PS-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PS-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-37 Rev. 2 · delegación de tareas y R-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-39 · decisiones reservadas y delegables](README.md#estándares-y-fundamentos-técnicos) · [NIST CSF 2.0 · GV.RR-02](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | T · Manipulación | El expediente presenta como vigente una delegación vencida o revocada | El cotejo consulta el registro y rechaza lo vencido | Vencimiento de la delegación | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F05 | E · Elevación de privilegios | El expediente cita una delegación que no cubre esa clase de decisión o ese importe | El cotejo compara clase e importe con el alcance y el límite | Alcance y límite de la delegación | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Aprueba quien no tiene mandato vigente | Registro de delegaciones | Registro de delegaciones obligatorio | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Se decide sin quórum | Quórum verificado | Quórum de la decisión | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | El proponente aprueba su propio expediente | El decisor es distinto del proponente | Separación entre proponente y decisor | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F06 | T · Manipulación | Un miembro con un conflicto declarado vota o completa el quórum | Abstención obligatoria que excluye el voto y el quórum | Abstención por conflicto de interés | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F10 | E · Elevación de privilegios | Se decide con una delegación que se revocó o venció entre el expediente y la reunión | Nueva consulta al registro al decidir, no se reutiliza el cotejo del expediente | Verificación de la autoridad al decidir | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F10 | D · Denegación de servicio | Con el registro sin servicio se decide igual con lo último que se sabía | Falla cerrada: sin respuesta del registro no se decide | Verificación de la autoridad al decidir | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F10 | S · Suplantación | Alguien se hace pasar por el decisor en la reunión o en el sistema de aprobación | Sesión autenticada; el rol sale del registro | Decisor y otorgante autenticados | [V18](Validacion.md#v18) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Se registra una decisión con un rol que el mandato no prevé | El custodio rechaza roles fuera del mandato aunque estén en el registro | Rol de aprobación definido por el mandato | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Se registra una decisión fuera de la clase o por encima del límite de la delegación | El custodio compara la decisión con el alcance y el límite | Alcance y límite de la delegación | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Un delegado registra una decisión reservada al titular | Las clases reservadas solo las registra su titular | Decisiones reservadas | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F02 | R · Repudio | Una decisión no se puede atribuir ni se sabe con qué autoridad se tomó | Acta versionada con el aprobador y la referencia de la autoridad | Campos del evento de decisión | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | Una decisión envejece sin revisarse | Fecha de revisión | Fecha de revisión obligatoria | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela quién tiene la delegación y qué límite aplica | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al proponente | [V17](Validacion.md#v17) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó, quién la aprobó y con qué autoridad | Evento correlacionado por decisión, con los diez campos, el aprobador y la autoridad | Campos del evento de decisión | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | T · Manipulación | Se edita o se borra la decisión después de tomada | El registro solo admite anexar eventos | Registro de decisiones sin edición | [V16](Validacion.md#v16) | escrito en parte, no ejecutado |
| F08 | S · Suplantación | Alguien se hace pasar por el titular y otorga una delegación | Sesión autenticada del otorgante | Decisor y otorgante autenticados | [V18](Validacion.md#v18) | escrito en parte, no ejecutado |
| F08 | E · Elevación de privilegios | Quien no tiene la autoridad otorga una delegación o se la otorga a sí mismo | Solo el titular de la clase otorga; no se otorga a uno mismo | Otorgante con autoridad propia | [V19](Validacion.md#v19) | escrito en parte, no ejecutado |
| F08 | E · Elevación de privilegios | Un delegado delega a su vez y la cadena de autoridad se pierde | La sub-delegación está prohibida | Sub-delegación prohibida | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F08 | E · Elevación de privilegios | Se delega una decisión que la dirección reservó | Las clases reservadas no admiten delegación | Decisiones reservadas | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | La delegación no tiene vencimiento o su plazo equivale a un permiso permanente | Vencimiento obligatorio y máximo | Vencimiento de la delegación | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | La delegación no tiene alcance ni límite y cubre cualquier decisión | Clases y límite obligatorios | Alcance y límite de la delegación | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F09 | S · Suplantación | Alguien se hace pasar por el titular y revoca o conserva delegaciones | Sesión autenticada del revocador | Decisor y otorgante autenticados | [V18](Validacion.md#v18) | escrito en parte, no ejecutado |
| F09 | E · Elevación de privilegios | Quien no tiene la autoridad revoca la delegación de otro | Solo el titular o su superior revoca | Otorgante con autoridad propia | [V19](Validacion.md#v19) | escrito en parte, no ejecutado |
| F09 | T · Manipulación | La revocación se registra pero el delegado sigue decidiendo hasta el vencimiento | La revocación vale desde el momento en que se registra | Efecto de la revocación | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F11 | E · Elevación de privilegios | El aviso no revoca y la delegación del cargo anterior sigue vigente en el cargo nuevo | El aviso revoca las delegaciones de la persona en un plazo fijo | Revocación al cambiar de cargo | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F11 | D · Denegación de servicio | El aviso de personal no llega y nadie revoca | Plazo máximo de la revocación y revisión de las delegaciones sin aviso | Revocación al cambiar de cargo | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio.** Se analizan diez de los once flujos. Son administrativos F08 (otorgar una delegación), F09 (revocarla), F02 (registrar la decisión), F10 (comprobar la autoridad al decidir), F01 (aprobar el expediente) y F06 (declarar conflictos). Cruzan el límite de confianza del proponente, que se modela como zona no confiable porque declara la autoridad que invoca, F05, F01 y F03. F11 trae un dato de identidad desde otro dominio (personal) y F04 es el registro de decisiones, con identidades. F07 va como `sin_stride`.

**Etiquetas STRIDE.** La fila de F05 sobre una delegación vencida presentada como vigente es manipulación. Las de F01 sobre el quórum y la de F06 sobre el voto con conflicto son manipulación del resultado de la decisión. Las de F01 (proponente que se aprueba), F02 (rol fuera del mandato, decisión fuera del alcance o reservada), F08 (otorgante sin autoridad, sub-delegación, delegación de una clase reservada), F10 (delegación revocada entre el expediente y la reunión) y F11 (delegación del cargo anterior que sigue vigente) son elevación de privilegios. Las de F08 y F10 sobre el decisor y el titular suplantados son suplantación. La de F08 sobre la delegación sin vencimiento o sin alcance y la de F09 sobre la revocación que no surte efecto son manipulación. La de F10 con el registro sin servicio y la de F11 con el aviso que no llega son denegación, porque el control deja de actuar. Las de F02 y F04 sobre la decisión sin atribución son repudio, y la de F03 y la segunda de F04 son divulgación.

**Filas reasignadas y nuevas.** La fila de F01 «Se decide sin quórum» citaba «Rol de aprobación definido por el mandato» (V02), que no la sostiene: ahora cita «Quórum de la decisión» (V13), y V02 pasa a F02 con la fila de roles fuera del mandato. La de F02 «Una decisión no se puede atribuir» citaba «Fecha de revisión obligatoria» (V03): ahora cita «Campos del evento de decisión» (V15). La de F03 citaba «Datos excluidos del registro» (V04) para una respuesta con detalle y la primera de F04 para la falta de evidencia de la decisión: ahora citan «Respuesta mínima al proponente» (V17) y «Campos del evento de decisión» (V15); V04 conserva las credenciales y los tokens. Se conservan las filas de F01 sobre el mandato (V01), de F02 sobre la revisión (V03) y de F04 sobre las credenciales (V04). F06 y F07 no tenían análisis ni razón: F06 ahora se analiza y F07 declara su razón. Son nuevas las filas de F05, F10, F08, F09 y F11 y las demás de F01, F02 y F04.

### Flujos sin análisis STRIDE

**F07 (Registro de decisiones → Agenda de revisión, «fijar fecha de revisión»).** El evento programado viaja entre dos componentes de la misma zona («Registro de decisiones»): no cruza un límite de confianza, no lleva secretos ni datos sensibles (identificador y fecha) y no es una operación administrativa, porque el alta de la decisión ya la controla F02. Que cada decisión tenga fecha se prueba donde se registra, en F02 (V03). **Riesgo residual:** un evento programado que no se dispara deja la decisión sin revisar sin un control en este flujo; ningún caso prueba el calendario real de revisiones.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Proponente y secretaría → Mandato y delegaciones | Consulta de mandato | authority_ref, vigencia, alcance, quórum | 🔒 interno | Se rechaza una delegación vencida, revocada, de otra clase o por encima de su límite; el authority_ref se resuelve en el registro y no se acepta lo que declare el proponente. |
| F01 | Proponente y secretaría → Comité con mandato | Expediente y flujo de aprobación | decision_id, scope, authority_ref, risk_ref, proposer_ref | 🔒 interno | La secretaría coteja mandato, delegación, vigencia y quórum; los miembros declaran conflictos; el proponente no es el decisor. |
| F06 | Comité con mandato → Declaración de conflicto de interés | Declaración | miembro, conflicto, abstención | 🔒 interno | El miembro conflictuado no vota y no cuenta para el quórum |
| F10 | Comité con mandato → Mandato y delegaciones | Consulta de delegación vigente | decision_ref, approver_ref, clase, importe | 🔒 interno | El decisor consulta el registro en el momento de decidir; si el registro no responde, no se decide. |
| F02 | Comité con mandato → Registro de decisiones | Acta versionada con control de acceso | decision_id, status, owner, review_date, authority_ref | 🔒 interno | El custodio comprueba que los aprobadores estén autorizados, que la clase no sea reservada y preserva la versión. |
| F07 | Registro de decisiones → Agenda de revisión | Evento programado | decision_id, review_date | 🔒 interno | Una decisión sin fecha de revisión se rechaza |
| F03 | Comité con mandato → Proponente y secretaría | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Comité con mandato → Registro protegido | Canal de auditoría aprobado | timestamp, correlation_id, subject_ref, decisión, reason_code, policy_version, operation, object_ref, approver_ref, authority_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F08 | Titular de la autoridad → Mandato y delegaciones | Alta de delegación | delegado, clases, límite, vencimiento, otorgante_ref | 🔒 interno | Solo el titular de la clase otorga; la delegación lleva clases, límite y un vencimiento dentro del máximo, y no es sobre una clase reservada ni para quien la otorga. |
| F09 | Titular de la autoridad → Mandato y delegaciones | Baja de delegación | delegación_ref, motivo, revocador_ref | 🔒 interno | Solo el titular o su superior revoca; la revocación vale desde su registro y las decisiones anteriores no se tocan. |
| F11 | Altas, bajas y traslados → Mandato y delegaciones | Aviso de personal | persona_ref, tipo de cambio, fecha | 🔒 interno | La baja o el traslado de una persona revoca sus delegaciones dentro del plazo. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"decision_id": "D-01", "scope": "exception", "authority_ref": "DEL-01", "risk_ref": "R-01", "proposer_ref": "<rol>", "approver_ref": "<rol>", "status": "approved", "review_date": "2030-01-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos (365 días de vencimiento máximo de una delegación y el tope de 730 que usan las pruebas, 1 día para revocar tras una baja y el tope de 7, y 3 votantes de quórum) son hipótesis de laboratorio, no política corporativa. La tabla de mandato del simulador (qué rol es titular y cuál puede recibir una delegación en cada clase) y las clases reservadas también lo son.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Registro de delegaciones obligatorio | `requerido` | Mandato y delegaciones | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-10: designar a las personas que cumplen roles y responsabilidades específicos dentro del proceso de gestión de riesgos; la guía nombra a la función ejecutiva de riesgo y a los oficiales autorizadores designados. Cobertura parcial: no pide un registro de quién puede decidir qué (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-37 Rev. 2](https://csrc.nist.gov/pubs/sp/800/37/r2/final) · sección sobre la delegación de tareas: el rol con la responsabilidad primaria puede delegar la tarea en roles de apoyo salvo que la delegación esté prohibida, y sigue siendo responsable de que se cumpla. Cobertura parcial: trata de las tareas del marco de gestión de riesgos y no de un registro (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST CSF 2.0](https://www.nist.gov/cyberframework) · GV.RR-02: se establecen, comunican, entienden y hacen cumplir los roles, las responsabilidades y las autoridades de la gestión de riesgos de ciberseguridad. Cobertura parcial: no menciona un registro (contrastada con el texto de NIST CSWP 29, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Rol de aprobación definido por el mandato | `definido por mandato` | Mandato y delegaciones | [NIST SP 800-39](https://csrc.nist.gov/pubs/sp/800/39/final) · la dirección, con la función ejecutiva de riesgo, determina qué tipos de decisiones de riesgo se reservan a roles de liderazgo, cuáles son de toda la organización y cuáles se pueden delegar a otros roles. Cobertura parcial: describe el principio y no un mandato por clase de decisión (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST CSF 2.0](https://www.nist.gov/cyberframework) · GV.RR-02: se establecen, comunican, entienden y hacen cumplir los roles, las responsabilidades y las autoridades de la gestión de riesgos de ciberseguridad. Cobertura parcial: no dice qué rol decide cada clase (contrastada con el texto de NIST CSWP 29, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-10: designar a las personas que cumplen roles y responsabilidades específicos dentro del proceso de gestión de riesgos. Cobertura parcial: no fija qué rol aprueba qué decisión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Fecha de revisión obligatoria | `obligatoria` | Registro de decisiones | [NIST SP 800-37 Rev. 2](https://csrc.nist.gov/pubs/sp/800/37/r2/final) · la decisión de autorización lleva la fecha de terminación, que fija el oficial autorizador, o la frecuencia de una autorización continua, y la fecha se puede ajustar en cualquier momento. Cobertura parcial: trata de autorizar un sistema y no de cada decisión de seguridad (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-6: actualizar las autorizaciones con la frecuencia que defina la organización. Cobertura parcial: la frecuencia la define la organización y trata de la autorización de sistemas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-1: revisar y actualizar el plan del programa de seguridad con una frecuencia y tras los eventos que defina la organización. Cobertura parcial: trata del plan y no de cada decisión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué evento ocurrió, cuándo, dónde, su fuente, su resultado y la identidad asociada; la guía advierte que el registro puede revelar datos personales. Cobertura parcial: no dice qué excluir (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Alcance y límite de la delegación | `clases e importe máximo` | Mandato y delegaciones | [NIST SP 800-39](https://csrc.nist.gov/pubs/sp/800/39/final) · la dirección define las estructuras de gobierno que indican el alcance y los límites de la autoridad para decidir sobre riesgos que se puede delegar a los dueños de misión o negocio. Cobertura parcial: describe el principio y no cómo se registra el límite (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-2: especificar, para cada cuenta, los usuarios autorizados, la pertenencia a grupos y roles y las autorizaciones de acceso (privilegios). Cobertura parcial: trata de cuentas de sistemas; aplicarlo a la autoridad de decidir es la lectura del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: emplear el principio de mínimo privilegio, permitiendo solo los accesos autorizados necesarios para las tareas asignadas. Cobertura parcial: trata del acceso a sistemas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Vencimiento de la delegación | `obligatorio, máximo 365 días` | Mandato y delegaciones | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-2: la guía dice que las políticas de cuentas pueden incluir fechas de expiración u otros factores que desencadenan la baja. Cobertura parcial: trata de cuentas de sistemas, no de delegaciones de autoridad (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-37 Rev. 2](https://csrc.nist.gov/pubs/sp/800/37/r2/final) · la fecha de terminación la establece el oficial autorizador e indica cuándo vence la autorización; la organización puede eliminarla si el sistema opera bajo autorización continua. Cobertura parcial: trata de autorizar un sistema y no de delegaciones (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Verificación de la autoridad al decidir | `al momento de decidir, falla cerrada` | Mandato y delegaciones | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema. Cobertura parcial: trata del acceso a sistemas y no dice cuándo comprobar la autoridad de quien decide (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Separación entre proponente y decisor | `obligatoria` | Comité con mandato | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: identificar y documentar las funciones que se separan y definir las autorizaciones de acceso que lo apoyen; la guía dice que reduce el riesgo de abuso de privilegios sin colusión. Cobertura parcial: trata de autorizaciones de acceso a sistemas; aplicarlo a quien propone y a quien decide es la lectura del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-37 Rev. 2](https://csrc.nist.gov/pubs/sp/800/37/r2/final) · sección sobre los roles de gestión de riesgos: la organización se asegura de que no haya conflictos de interés cuando una misma persona ocupa varios roles, y el oficial autorizador no puede ser el dueño del sistema que autoriza. Cobertura parcial: trata de los roles sobre un sistema y no de quien propone una decisión (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Efecto de la revocación | `inmediato` | Mandato y delegaciones | [NIST SP 800-37 Rev. 2](https://csrc.nist.gov/pubs/sp/800/37/r2/final) · apéndice F, rescisión de la autorización: el oficial autorizador puede rescindir una decisión de autorización previa ante una violación de las políticas o de las condiciones de la autorización. Cobertura parcial: trata de autorizar un sistema y no dice desde cuándo vale la rescisión (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-2: crear, habilitar, modificar, deshabilitar y eliminar cuentas conforme a las reglas de la organización, y avisar a los administradores de cuentas cuando ya no hacen falta. Cobertura parcial: trata de cuentas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Revocación al cambiar de cargo | `automática en 1 día` | Mandato y delegaciones | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PS-5: revisar y confirmar la necesidad operativa de las autorizaciones de acceso cuando las personas se reasignan o se trasladan, y modificarlas según corresponda en el plazo que defina la organización. Cobertura parcial: trata del acceso físico y lógico, no de la autoridad de decidir (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PS-4: al terminar el empleo, deshabilitar el acceso al sistema en el plazo que defina la organización y revocar los autenticadores y credenciales. Cobertura parcial: trata del acceso al sistema (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-2: avisar a los administradores de cuentas cuando los usuarios se dan de baja o se trasladan, y alinear la gestión de cuentas con los procesos de baja y traslado de personal. Cobertura parcial: trata de cuentas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Sub-delegación prohibida | `prohibida` | Titular de la autoridad | [NIST SP 800-37 Rev. 2](https://csrc.nist.gov/pubs/sp/800/37/r2/final) · la delegación de tareas es posible salvo que esté prohibida; el único acto que el oficial autorizador no puede delegar en su representante designado es la decisión de autorización. Cobertura parcial: ninguna fuente leída trata la sub-delegación (que un delegado delegue a su vez) (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Decisiones reservadas | `riesgo crítico y cambio de mandato` | Mandato y delegaciones | [NIST SP 800-37 Rev. 2](https://csrc.nist.gov/pubs/sp/800/37/r2/final) · tarea R-4: la aceptación explícita del riesgo es responsabilidad del oficial autorizador y no se puede delegar en otros funcionarios; el apéndice D agrega que lo único que no se delega en el representante designado es la decisión de autorización. Cobertura parcial: trata de autorizar sistemas de agencias federales de Estados Unidos (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-39](https://csrc.nist.gov/pubs/sp/800/39/final) · la dirección determina qué decisiones de riesgo se reservan a roles específicos de liderazgo y cuáles se pueden delegar. Cobertura parcial: no lista las clases reservadas (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
| Quórum de la decisión | `3 votantes sin conflicto` | Comité con mandato | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
| Abstención por conflicto de interés | `obligatoria` | Comité con mandato | [NIST SP 800-39](https://csrc.nist.gov/pubs/sp/800/39/final) · apéndice D: cuando una persona ocupa varios roles del proceso de riesgo, se cuida que conserve su independencia y esté libre de conflictos de interés. Cobertura parcial: trata de la asignación de roles y no de la abstención en una votación (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-37 Rev. 2](https://csrc.nist.gov/pubs/sp/800/37/r2/final) · la organización se asegura de que no haya conflictos de interés cuando una misma persona ocupa varios roles de gestión de riesgos. Cobertura parcial: no dice que el miembro con un conflicto no vote ni cuente para el quórum (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V14 |
| Campos del evento de decisión | `diez campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué evento ocurrió, cuándo, dónde, su fuente, su resultado y la identidad asociada (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría de los eventos definidos con el contenido que define AU-3 (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-10: aportar evidencia irrefutable de que una persona realizó una acción; la guía incluye aprobar información entre las acciones que cubre. Cobertura parcial: el control habla de mecanismos como las firmas digitales y no fija estos campos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V15 |
| Registro de decisiones sin edición | `solo anexar` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría y las herramientas de registro del acceso, la modificación y el borrado no autorizados. Cobertura parcial: el control no fija que el registro sea solo de anexar (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-10: aportar evidencia irrefutable de que una persona realizó una acción; la guía incluye aprobar información. Cobertura parcial: no dice cómo conservar la decisión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V16 |
| Respuesta mínima al proponente | `solo código de motivo` | Comité con mandato | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para corregir sin revelar información explotable. Cobertura parcial: no habla de procesos de gobierno ni de lo que revela un rechazo sobre la estructura de la autoridad (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V17 |
| Decisor y otorgante autenticados | `obligatorio` | Comité con mandato | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-2: identificar y autenticar de forma única a los usuarios de la organización y asociar esa identificación con los procesos que actúan en su nombre. Cobertura parcial: trata del acceso a sistemas; la sesión de quien decide, otorga o revoca es la aplicación del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema. Cobertura parcial: no menciona decisiones de gobierno (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-10: aportar evidencia irrefutable de que una persona realizó una acción; la guía incluye aprobar información. Cobertura parcial: describe el objetivo y no la sesión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V18 |
| Otorgante con autoridad propia | `titular de la clase` | Titular de la autoridad | [NIST SP 800-37 Rev. 2](https://csrc.nist.gov/pubs/sp/800/37/r2/final) · sección sobre la delegación de tareas: el rol con la responsabilidad primaria puede delegar la tarea y sigue siendo responsable de que se cumpla; el representante del oficial autorizador es designado por este. Cobertura parcial: no trata de quién puede revocar ni del auto-otorgamiento (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-29: nombrar a un oficial responsable de la gestión de riesgos y establecer una función ejecutiva de riesgo. Cobertura parcial: no dice quién otorga una delegación (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-2: exigir aprobaciones, por quien defina la organización, para las solicitudes de crear cuentas. Cobertura parcial: trata de cuentas de sistemas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V19 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov de SP 800-53 no se leyó. De NIST SP 800-37 Rev. 2 y SP 800-39 se leyó el PDF en nvlpubs.nist.gov y del CSF 2.0 (NIST CSWP 29) el texto de GV.RR; ese host no figura en `sources.json`, y las cláusulas lo dicen. Se contrastó con las tarjetas locales de OSA SP-018 y SP-022 (no hay un patrón de OSA equivalente). ISO/IEC 27001 y COBIT no se leyeron. Las citas dicen qué texto se leyó: el vocabulario de NIST (oficial autorizador, representante designado, autorización de sistemas) es de otro dominio y se aplicó por analogía a la autoridad de decidir. Se retiraron de los parámetros PM-2 (designa a un oficial de seguridad, no un registro de delegaciones), PM-3 (trata de recursos, no del mandato) y CA-2 (evaluación de controles, no la revisión de una decisión).

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Registro de delegaciones obligatorio | **Parcial.** PM-10 pide designar a quienes cumplen roles del proceso de riesgo, SP 800-37 dice que quien tiene la responsabilidad primaria de una tarea puede delegarla y sigue siendo responsable, y GV.RR-02 pide que las autoridades se establezcan y se hagan cumplir. Ninguna pide un registro de quién puede decidir qué; el registro es diseño del patrón |
| Rol de aprobación definido por el mandato | SP 800-39 dice que la dirección determina qué decisiones de riesgo se reservan a ciertos roles y cuáles se pueden delegar, y GV.RR-02 y PM-10 piden fijar los roles. Una tabla de mandato por clase de decisión, con titulares y roles que pueden recibir una delegación, es la lectura del patrón |
| Fecha de revisión obligatoria | **Parcial.** SP 800-37 lleva la fecha de terminación a la autorización de sistemas y CA-6 deja la frecuencia de actualización a la organización; PM-1 pide revisar el plan del programa. Aplicar una fecha de revisión a cada decisión de seguridad es la lectura del patrón |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe contener un registro y menciona los riesgos de privacidad del registro, no qué excluir |
| Alcance y límite de la delegación | **Parcial.** SP 800-39 incluye los límites de la autoridad para decidir sobre riesgos que se puede delegar; AC-2 y AC-6 piden especificar las autorizaciones de cada cuenta y el mínimo privilegio, sobre el acceso a sistemas. El límite en importe o impacto y las clases de decisión son diseño del patrón |
| Vencimiento de la delegación | **Hipótesis (valor).** AC-2 menciona las fechas de expiración de las cuentas y SP 800-37 la fecha de terminación de una autorización; ninguna fija un máximo para una delegación. Los 365 días y el tope de 730 son del laboratorio |
| Verificación de la autoridad al decidir | **Hipótesis.** AC-3 pide hacer cumplir las autorizaciones aprobadas en el acceso; ninguna fuente leída dice cuándo comprobar la autoridad de quien decide ni qué hacer si el registro no responde. La falla cerrada es diseño del patrón |
| Separación entre proponente y decisor | **Parcial.** SP 800-37 pide evitar conflictos de interés cuando una persona ocupa varios roles de gestión de riesgos y da como ejemplo que el oficial autorizador no puede ser el dueño del sistema que autoriza; AC-5 trata de la separación de funciones en las autorizaciones de acceso. Ninguna dice que quien propone una decisión no la apruebe: es la lectura del patrón |
| Efecto de la revocación | **Hipótesis.** SP 800-37 permite al oficial autorizador rescindir una autorización por una violación, y AC-2 habla de deshabilitar cuentas; ninguna dice desde cuándo vale una revocación ni que las decisiones anteriores se conserven |
| Revocación al cambiar de cargo | **Parcial.** PS-5 pide revisar las autorizaciones de acceso ante un traslado, PS-4 deshabilitar el acceso ante una baja y AC-2 avisar a los administradores de cuentas y alinear la gestión con los procesos de baja y traslado; todos tratan del acceso y no de la autoridad de decidir. El plazo de 1 día y el tope de 7 son del laboratorio |
| Sub-delegación prohibida | **Hipótesis.** SP 800-37 admite delegar tareas salvo que esté prohibido y fija lo que no se delega al representante del oficial autorizador; ninguna fuente leída trata de que un delegado delegue a su vez |
| Decisiones reservadas | **Parcial.** SP 800-37 (R-4 y apéndice D) y SP 800-39 reservan la aceptación del riesgo y otras decisiones a roles de liderazgo. Qué clases se reservan (el riesgo crítico y el cambio de mandato en el laboratorio) lo decide la organización; ver «Relación con «Tratamiento y aceptación de riesgo residual»» |
| Quórum de la decisión | **Hipótesis sin cita.** Ninguna fuente leída fija un quórum ni dice cómo se cuenta; los 3 votantes son del laboratorio |
| Abstención por conflicto de interés | **Hipótesis.** SP 800-37 y SP 800-39 (apéndice D) piden evitar conflictos de interés y cuidar la independencia cuando una persona ocupa varios roles de riesgo; tratan de la asignación de roles y no dicen que el miembro con un conflicto se abstenga ni que deje de contar para el quórum |
| Campos del evento de decisión | **Hipótesis (valor).** AU-3 y AU-12 dicen qué debe contener un registro y que se genere, y AU-10 incluye aprobar información entre las acciones que no se pueden repudiar; los diez campos y qué decisiones auditar son criterio del patrón |
| Registro de decisiones sin edición | **Hipótesis.** AU-9 pide proteger la información de auditoría de la modificación y el borrado no autorizados y AU-10 trata de la evidencia de una aprobación; que el registro sea solo de anexar es una elección del patrón |
| Respuesta mínima al proponente | **Hipótesis.** SI-11 pide mensajes de error sin información explotable; no habla de procesos de gobierno ni de lo que revela un rechazo sobre quién tiene la autoridad |
| Decisor y otorgante autenticados | **Parcial.** IA-2 pide identificar y autenticar de forma única a los usuarios y AC-3 hacer cumplir las autorizaciones; AU-10 incluye aprobar información. Los tres tratan del acceso a sistemas y la sesión de quien decide, otorga o revoca es la aplicación del patrón |
| Otorgante con autoridad propia | **Parcial.** SP 800-37 dice que quien tiene la responsabilidad primaria delega y sigue siendo responsable, y PM-29 y AC-2 piden nombrar a quien responde y aprobar las altas. Que solo el titular otorgue, que solo él o su superior revoque y que nadie se otorgue una delegación a sí mismo son diseño del patrón |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Registro de delegaciones obligatorio | `requerido` | existe un registro vigente de quién puede decidir qué, y solo decide quien es titular de la autoridad o consta en el registro con una delegación vigente | Delegaciones que nadie puede comprobar: se aprueba con una autoridad que solo existe de palabra. | Mantener el registro cuesta trabajo continuo y, si es lento, se decide por correo fuera de él. | V01 |
| Rol de aprobación definido por el mandato | `definido por mandato` | el rol que aprueba cada clase de decisión surge del mandato (titulares y roles que pueden recibir una delegación), no de la costumbre; un rol fuera del mandato no decide aunque figure en el registro | Se aprueba con roles no autorizados porque alguien los registró. | Un mandato muy rígido bloquea decisiones urgentes y empuja a decidir por fuera. | V02 |
| Fecha de revisión obligatoria | `obligatoria` | toda decisión registrada tiene una fecha de revisión | Decisiones que nunca se reconsideran y siguen valiendo cuando ya no corresponden. | Revisar con demasiada frecuencia genera carga sin valor y se aprueba por inercia. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido de sesiones | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Alcance y límite de la delegación | `clases e importe máximo` | cada delegación nombra las clases de decisión que cubre y un límite (importe o impacto); una decisión de otra clase o por encima del límite no la cubre | Una delegación acotada se usa para decidir lo que nadie quiso delegar. | Límites muy finos multiplican las delegaciones y los pedidos de ampliación. | V05 |
| Vencimiento de la delegación | `obligatorio, máximo 365 días` | toda delegación lleva un vencimiento que no supera el máximo que fije la organización (365 días en el laboratorio; el tope de las pruebas es 730); una delegación vencida no decide | Una delegación sin vencimiento queda como permiso permanente y sobrevive al motivo que la originó. | Vencimientos muy cortos obligan a renovar sin revisar de verdad. | V06 |
| Verificación de la autoridad al decidir | `al momento de decidir, falla cerrada` | el decisor comprueba la delegación contra el registro en el momento de decidir y no confía en el cotejo del expediente; si el registro no responde, no se decide | Se decide con una delegación que se revocó o venció entre el expediente y la reunión, o con el registro caído. | Un registro que cae bloquea decisiones; se compensa con un procedimiento extraordinario con ratificación. | V07 |
| Separación entre proponente y decisor | `obligatoria` | quien propone una decisión no la aprueba; la aprueba otra persona con la autoridad que corresponde | El proponente se aprueba a sí mismo lo que pidió. | En equipos pequeños no hay un segundo decisor; se compensa con una autoridad suplente de un nivel superior. | V08 |
| Efecto de la revocación | `inmediato` | una delegación revocada deja de valer en el momento de la revocación; las decisiones anteriores siguen registradas y no se reescriben | El delegado sigue decidiendo hasta el vencimiento de una delegación que ya se quiso retirar. | Una revocación inmediata invalida decisiones en curso; se compensa con una ratificación posterior. | V09 |
| Revocación al cambiar de cargo | `automática en 1 día` | las delegaciones de una persona se revocan al informarse su baja o su traslado, en un plazo que fija la organización (1 día en el laboratorio; el tope de las pruebas es 7) | Un gerente que cambió de puesto sigue decidiendo meses después con la delegación del cargo anterior. | Una revocación automática por un aviso erróneo de personal frena decisiones legítimas; se compensa con una renovación rápida. | V10 |
| Sub-delegación prohibida | `prohibida` | quien recibió una delegación no delega a su vez; solo el titular de la autoridad otorga | Una cadena de delegaciones donde nadie sabe quién decide ni quién respondió por el alcance original. | En una organización grande, exigir que cada alta pase por el titular la ralentiza; se compensa con delegaciones por rol. | V11 |
| Decisiones reservadas | `riesgo crítico y cambio de mandato` | las clases de decisión reservadas (aceptar un riesgo crítico y cambiar el mandato en el laboratorio) las toma solo su titular y no admiten delegación | Una decisión que la dirección quiso conservar la toma un delegado. | Reservar demasiadas clases concentra la carga en pocas personas y retrasa las decisiones. | V12 |
| Quórum de la decisión | `3 votantes sin conflicto` | una decisión colegiada se toma con al menos el quórum que fija el mandato (3 votantes sin conflicto en el laboratorio) | Se decide con presentes que no representan al comité. | Un quórum alto bloquea decisiones cuando faltan miembros. | V13 |
| Abstención por conflicto de interés | `obligatoria` | el miembro que declara un conflicto de interés no vota y no cuenta para el quórum | Un miembro con interés propio decide o completa el quórum. | Declarar conflictos de forma exagerada deja al comité sin quórum; se compensa con suplentes. | V14 |
| Campos del evento de decisión | `diez campos` | cada decisión deja sello de tiempo, correlación, sujeto, decisión, motivo, versión de política, operación, objeto, aprobador y referencia de la autoridad (la delegación o el título) con que se tomó | No se puede demostrar quién decidió, con qué autoridad y cuándo. | Más campos aumentan el volumen del registro y el riesgo de guardar datos sensibles. | V15 |
| Registro de decisiones sin edición | `solo anexar` | el registro solo admite anexar eventos; corregir una decisión es un evento nuevo que enlaza al anterior | Se edita o se borra una decisión después de tomada y desaparece quién la aprobó y con qué autoridad. | Un registro rígido dificulta corregir un error de captura; se compensa con un evento de corrección. | V16 |
| Respuesta mínima al proponente | `solo código de motivo` | el proponente recibe el identificador, la decisión y un código de motivo; el detalle (quién tiene la delegación, qué límite) queda solo en el registro | El rechazo revela quién tiene la autoridad y qué límite aplica, y el proponente busca a quien sí puede aprobar. | Un mensaje muy escueto lleva a pedir ayuda fuera del proceso. | V17 |
| Decisor y otorgante autenticados | `obligatorio` | decidir, otorgar y revocar solo se registran con una sesión autenticada de la persona; el rol sale del registro y no de lo que diga la petición | Alguien se hace pasar por el decisor o por el titular y registra una decisión o una delegación que no le corresponde. | Sesiones muy cortas o con autenticación pesada llevan a decidir por correo, fuera del registro. | V18 |
| Otorgante con autoridad propia | `titular de la clase` | solo el titular de la clase de decisión otorga una delegación sobre ella y solo él o su superior la revoca; nadie se otorga una delegación a sí mismo | Alguien que no tiene la autoridad la delega, se la otorga o revoca la de otro. | Concentrar altas y bajas en los titulares ralentiza los cambios de personal; se compensa con delegaciones por rol. | V19 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Comité con mandato | [Parámetros del componente](config.yaml) | [Separación entre proponente y decisor](Validacion.md#v08)<br>[Quórum de la decisión](Validacion.md#v13)<br>[Abstención por conflicto de interés](Validacion.md#v14)<br>[Respuesta mínima al proponente](Validacion.md#v17)<br>[Decisor y otorgante autenticados](Validacion.md#v18) |
| Mandato y delegaciones | [Parámetros del componente](config.yaml) | [Registro de delegaciones obligatorio](Validacion.md#v01)<br>[Rol de aprobación definido por el mandato](Validacion.md#v02)<br>[Alcance y límite de la delegación](Validacion.md#v05)<br>[Vencimiento de la delegación](Validacion.md#v06)<br>[Verificación de la autoridad al decidir](Validacion.md#v07)<br>[Efecto de la revocación](Validacion.md#v09)<br>[Revocación al cambiar de cargo](Validacion.md#v10)<br>[Decisiones reservadas](Validacion.md#v12) |
| Titular de la autoridad | [Parámetros del componente](config.yaml) | [Sub-delegación prohibida](Validacion.md#v11)<br>[Otorgante con autoridad propia](Validacion.md#v19) |
| Registro de decisiones | [Parámetros del componente](config.yaml) | [Fecha de revisión obligatoria](Validacion.md#v03) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del evento de decisión](Validacion.md#v15)<br>[Registro de decisiones sin edición](Validacion.md#v16) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_decision_delegada_simulada.py`](pruebas/test_decision_delegada_simulada.py) | Criterio de V01 a V19 contra un registro de autoridad simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), y contra variantes defectuosas de `config.yaml`. Los roles, las delegaciones, las clases, los importes y los días son diccionarios y números en memoria con nombres sintéticos; no hay registro de delegaciones, directorio, comité ni persona reales. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1
```

## Operación y escenarios de fallo

- Cambio de cargo: el aviso de personal revoca las delegaciones de la persona en el plazo fijado; las decisiones ya tomadas no se reescriben y se listan para revisión.
- Delegación vencida: el delegado no decide hasta que el titular la renueve con una decisión nueva.
- Registro de delegaciones sin servicio: no se decide; las decisiones urgentes siguen un procedimiento extraordinario con ratificación posterior.
- Conflicto de interés: el miembro se abstiene y no cuenta para el quórum; si falta quórum, se convoca a un suplente.
- Equipo sin segundo decisor: decide la autoridad suplente de un nivel superior; el proponente nunca se aprueba a sí mismo.
- Decisión reservada: solo la toma su titular; un delegado que la recibe la eleva.
- Error de captura en el registro: se corrige con un evento nuevo que enlaza al anterior; el original no se edita.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; SP 800-37, SP 800-39 y el CSF 2.0 con su texto (leído en un host que no figura en `sources.json`). OSA se leyó en tarjetas locales y no tiene un patrón equivalente. ISO/IEC 27001 y COBIT no se leyeron. OWASP API Security no aplica a este patrón, que no es una API.
- **Aplicabilidad:** SP 800-37 y SP 800-39 describen la autorización de sistemas de agencias federales de Estados Unidos; fuera de ellas son contexto y no requisito. Las citas dicen qué texto se leyó; no afirman que el patrón cumpla esas publicaciones.
- **Aceptación de riesgo:** SP 800-37 (tarea R-4) dice que la aceptación explícita del riesgo es del oficial autorizador y no se delega. Este patrón reserva solo la clase crítica; ver «Relación con «Tratamiento y aceptación de riesgo residual»».
- **Valores:** los 365 días de vencimiento, el plazo de 1 día para revocar, los 3 votantes de quórum, sus topes y todos los valores de `config.yaml` son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Sub-delegación, quórum y conflicto de interés:** ninguna fuente leída trata del quórum (hipótesis sin cita), de que un delegado delegue a su vez ni de que un miembro con un conflicto se abstenga; las fuentes leídas tratan de delegar tareas y de evitar conflictos al asignar roles. Los tres parámetros son diseño del patrón y quedan como hipótesis.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo y no toca ningún registro de delegaciones, directorio ni comité.
- **Lo que el modelo no alcanza:** una decisión tomada por fuera del registro (por correo o de palabra) no la ve ningún control de este patrón; tampoco que el mandato real sea el correcto. V01, V02 y V19 prueban que el control exista, y revisar el mandato y las actas sigue siendo manual.
- **Dependencias:** el directorio de identidades, el sistema de personal que informa las bajas y el patrón de riesgo residual son de otros dominios o patrones y solo se registran; las políticas de `01. Gobierno y Riesgo/Políticas/` no se modifican.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.
- **OSA:** SP-018 y SP-022 se leyeron; ver «Estándares y fundamentos técnicos».
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Redactar el mandato: clases de decisión, titulares, roles que pueden recibir una delegación y clases reservadas.
2. Crear el registro de delegaciones con clases, límite, vencimiento y otorgante, y conectarlo con el aviso de bajas y traslados.
3. Hacer que quien decide consulte el registro en el momento de decidir y que, sin respuesta, no se decida.
4. Exigir proponente distinto del decisor, quórum, abstención por conflicto y sesión autenticada.
5. Definir la respuesta mínima al proponente y los diez campos del evento, sin credenciales ni tokens, en un registro que solo admita anexar.
6. Programar las revisiones y ejecutar los casos de `Validacion.md` en un laboratorio autorizado, guardando la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): PM-10, PM-29, PM-1, CA-6, AC-2, AC-3, AC-5, AC-6, IA-2, PS-4, PS-5, AU-3, AU-9, AU-10, AU-12 y SI-11. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov no se leyó. PM-2, PM-3 y CA-2 se citaban en la versión 0.1 y se retiraron de los parámetros (no sostienen un registro de delegaciones, un mandato ni la revisión de una decisión). PL-9 (gestión central) se leyó y no se usa.
- [NIST SP 800-37 Rev. 2](https://csrc.nist.gov/pubs/sp/800/37/r2/final): se leyó el PDF en nvlpubs.nist.gov (host no registrado en `sources.json`) en la sección sobre la delegación de tareas, la tarea R-4, la descripción de los roles de oficial autorizador y su representante designado (apéndice D), la fecha de terminación de la autorización y la rescisión de una autorización (apéndice F). Dice que la aceptación explícita del riesgo no se delega; ver «Relación con «Tratamiento y aceptación de riesgo residual»».
- [NIST SP 800-39](https://csrc.nist.gov/pubs/sp/800/39/final): se leyó el PDF en nvlpubs.nist.gov (host no registrado) en las decisiones de riesgo reservadas a roles de liderazgo y las que se pueden delegar, y en los límites de la autoridad de decidir delegada a los dueños de misión o negocio.
- [NIST CSF 2.0](https://www.nist.gov/cyberframework): se leyó el texto de GV.RR-01 a GV.RR-04 y de GV.OC en el PDF de NIST CSWP 29 (nvlpubs.nist.gov, host no registrado); se cita GV.RR-02.
- [OSA SP-018 Information Security Management System](../../../../osa/patterns/sp-018.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-018/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)) y [OSA SP-022 Board of Directors Room](../../../../osa/patterns/sp-022.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-022/), misma licencia): se leyeron las tarjetas locales. No hay un patrón de OSA equivalente: SP-018 trata de la gestión de seguridad en su conjunto y asocia PM-29 a la competencia del órgano de gestión (T-IS-015), no a la delegación; SP-022 trata de distribuir documentos de gobierno a un consejo y sus amenazas T-BR-006 (abuso de un miembro o de la secretaría), T-BR-007 (alteración del registro de auditoría) y T-BR-010 (evidencia insuficiente) se parecen a V15 y V16 (AU-9, AU-10, AU-3). Ninguna de las dos tarjetas trae PM-10, AC-5, AC-6, PS-4 ni PS-5, ni una amenaza sobre la delegación de autoridad.
- Los demás valores (plazos, quórum, clases reservadas y campos del evento) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
