# Revisión de diseño mediante ADR

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Todo cambio que altera límites de confianza, datos sensibles, identidad o una dependencia crítica se revisa y se registra en un registro de decisión de arquitectura (ADR) versionado: con contexto, alternativas, consecuencias y amenazas consideradas, revisado por alguien que no participó en el diseño y aprobado por un rol con autoridad distinto del autor. Un ADR aprobado no se edita: se reemplaza con otro aprobado y enlazado. El ADR tiene fecha de revisión, el cambio cita un ADR vigente y las excepciones a la revisión vencen.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-24, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Disparadores de revisión, ADR con estados, aprobación por rol, alternativas evaluadas y preservación de decisiones reemplazadas |
| Alcance ampliado (versión 0.2) | Contenido mínimo del ADR, revisor independiente del autor, amenazas consideradas vinculadas al modelo de amenazas, fecha de revisión, reemplazo enlazado, trazabilidad del ADR al cambio con falla cerrada, excepciones a la revisión con vencimiento, plazo del ADR retroactivo en un cambio urgente, autenticación de autor, revisor y aprobador, respuesta mínima y registro de decisiones de solo anexar |
| Fuera de alcance | Diseño detallado de controles y revisión de código |
| Fuera de alcance ampliado (versión 0.2) | El análisis del modelo de amenazas (dominio 07), quién ocupa cada rol y cómo se delega (patrón «Decisión delegada y registro de autoridad»), qué rol acepta cada riesgo residual (patrón «Tratamiento y aceptación de riesgo residual»), la protección real de la rama y del historial del repositorio y la herramienta de CI |

## Aplicabilidad

**Úsalo cuando:** los cambios de arquitectura se deciden en reuniones o chats sin dejar rastro de alternativas, riesgos ni aprobador.

**No lo uses (o adáptalo) cuando:** el cambio no altera datos, límites ni dependencias.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un equipo agrega una integración externa que envía datos de clientes a un proveedor. Se decidió en una llamada. Un año después nadie sabe por qué se eligió ese proveedor, qué alternativas había ni quién aceptó el riesgo; la auditoría pide la decisión y no existe.

**La idea.** El equipo propone el cambio con diagrama, límites, alternativas y el modelo de amenazas. Un revisor que no participó en el diseño lo revisa y lo aprueba un rol con autoridad que no es el autor. La decisión se registra como ADR (propuesto, aprobado, reemplazado) con riesgo residual, aprobador y fecha de revisión; un ADR aprobado no se edita, se reemplaza con otro aprobado y enlazado. La verificación bloquea el cambio que no cita un ADR aprobado y vigente. Una excepción a la revisión vence y un cambio urgente tiene un plazo para su ADR; las decisiones antiguas se conservan.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se propone el cambio con su ADR y su DFD**

El equipo sube el ADR y el diagrama de flujo de datos; la verificación automática comprueba que existan, que el cambio de límite de confianza esté declarado y que el ADR citado esté aprobado y vigente.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph EQ["Equipo de producto<br/>&nbsp;"]
  A["👤 Equipo de arquitectura<br/>propone el cambio"]
  GIT[("🌿 Repositorio Git<br/>rama protegida")]
 end
 subgraph CI["Controles automáticos<br/>&nbsp;"]
  CHK["🤖 Verificación de CI<br/>ADR, DFD y trazabilidad"]
 end
 subgraph REV["Revisión de seguridad<br/>&nbsp;"]
  B["🛡 Revisión de seguridad<br/>revisor independiente del autor"]
 end
 subgraph REG["Registro de decisiones<br/>&nbsp;"]
  C[("⚙ Registro ADR<br/>decisión versionada")]
 end
 A -->|"F05 · commit con ADR y DFD"| GIT
 GIT -->|"F06 · disparar verificación"| CHK
 GIT -->|"F01 · propuesta de cambio"| B
 CHK -->|"F12 · verificar el ADR citado"| C
 style EQ fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style CI fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style REV fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style REG fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Equipo de arquitectura → Repositorio Git | Pull request | adr_id, diagram_ref, boundary, author_ref | 🔒 interno | La rama protegida exige verificación y revisión antes de integrar, y la persona se autentica en el commit y en el pull request |
| F06 | Repositorio Git → Verificación de CI | Webhook de CI | commit, rutas modificadas | 🔒 interno | El CI detecta cambios de límite, datos, identidad o dependencia crítica sin ADR y bloquea; si no responde, no se integra |
| F01 | Repositorio Git → Revisión de seguridad | Pull request de documentos y diagrama | system_id, diagram_ref, boundary, alternative, threat_model_ref | 🔒 interno | El revisor, que no participó en el diseño, verifica límites, datos, dependencias, controles, alternativas y amenazas. |
| F12 | Verificación de CI → Registro ADR | Consulta del estado del ADR | adr_id, change_ref | 🔒 interno | La verificación consulta el registro: el ADR citado existe, está aprobado, vigente y no reemplazado; si el registro no responde, no se integra. |

**2. La revisión de seguridad decide**

Un revisor que no participó en el diseño contrasta el DFD, las amenazas y las alternativas; aprueba un rol con autoridad distinto del autor, y nadie aprueba su propio cambio.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph EQ["Equipo de producto<br/>&nbsp;"]
  A["👤 Equipo de arquitectura<br/>propone el cambio"]
 end
 subgraph REV["Revisión de seguridad<br/>&nbsp;"]
  B["🛡 Revisión de seguridad<br/>revisor independiente del autor"]
  TM[/"🧭 Modelo de amenazas<br/>DFD por límite de confianza"/]
 end
 subgraph REG["Registro de decisiones<br/>&nbsp;"]
  C[("⚙ Registro ADR<br/>decisión versionada")]
 end
 B -->|"F07 · contrastar DFD y alternativas"| TM
 B -->|"F02 · registro de decisión"| C
 B -->|"F03 · resultado"| A
 style EQ fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style REV fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style REG fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Revisión de seguridad → Modelo de amenazas | Revisión de modelo | DFD, amenazas, alternativas | 🔒 interno | El revisor confirma datos, dependencias y controles |
| F02 | Revisión de seguridad → Registro ADR | Merge de ADR versionado | adr_id, status, decision, residual_risk, review_date, approver_ref, reviewer_ref | 🔒 interno | El repositorio exige aprobación por rol de un aprobador distinto del autor, y preserva las decisiones reemplazadas. |
| F03 | Revisión de seguridad → Equipo de arquitectura | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. La decisión queda versionada**

El ADR pasa a aprobado con su fecha de revisión, las decisiones anteriores quedan como reemplazadas y todo se registra en un registro que nadie edita.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph REV["Revisión de seguridad<br/>&nbsp;"]
  B["🛡 Revisión de seguridad<br/>revisor independiente del autor"]
 end
 subgraph REG["Registro de decisiones<br/>&nbsp;"]
  C[("⚙ Registro ADR<br/>decisión versionada")]
  L[("🗄 Registro protegido")]
  AGE{{"⏱ Agenda de revisión"}}
 end
 B -.->|"F04 · decisión y correlación"| L
 C -->|"F11 · fijar fecha de revisión"| AGE
 style REV fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style REG fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#d97706,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F04 | Revisión de seguridad → Registro protegido | Canal de auditoría aprobado | timestamp, correlation_id, subject_ref, decisión, reason_code, policy_version, operation, object_ref, approver_ref, reviewer_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F11 | Registro ADR → Agenda de revisión | Evento programado | adr_id, review_date | 🔒 interno | Un ADR aprobado sin fecha de revisión se rechaza |

**4. Excepciones, reemplazos y plazos**

Una excepción a la revisión vence, un ADR solo se reemplaza con otro aprobado y enlazado, y un cambio urgente tiene un plazo para su ADR.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph EQ["Equipo de producto<br/>&nbsp;"]
  A["👤 Equipo de arquitectura<br/>propone el cambio"]
 end
 subgraph REV["Revisión de seguridad<br/>&nbsp;"]
  AP["⚖ Aprobador con mandato<br/>aprueba, exceptúa y reemplaza"]
 end
 subgraph REG["Registro de decisiones<br/>&nbsp;"]
  C[("⚙ Registro ADR<br/>decisión versionada")]
  AGE{{"⏱ Agenda de revisión"}}
 end
 A -->|"F08 · solicitar excepción de revisión"| AP
 AP -->|"F09 · conceder la excepción"| C
 AP -->|"F10 · reemplazar un ADR"| C
 AP -->|"F13 · fijar el plazo del ADR retroactivo"| AGE
 style EQ fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style REV fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style REG fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Equipo de arquitectura → Aprobador con mandato | Solicitud de excepción | exception_id, change_ref, reason, expires_at, requester_ref | 🔒 interno | La solicitud lleva motivo y vencimiento dentro del máximo; el solicitante se autentica. |
| F09 | Aprobador con mandato → Registro ADR | Registro de la excepción | exception_id, approver_ref, expires_at, status | 🔒 interno | Solo concede un aprobador con autoridad en el mandato y distinto del solicitante; la excepción vence y deja de eximir. |
| F10 | Aprobador con mandato → Registro ADR | Merge de ADR reemplazante | adr_id, supersedes, superseded_by, status, approver_ref | 🔒 interno | El ADR reemplazante está aprobado y se enlaza con el reemplazado en ambos sentidos; el reemplazado se conserva. |
| F13 | Aprobador con mandato → Agenda de revisión | Evento programado de cambio urgente | change_ref, due_date, status | 🔒 interno | Un cambio urgente se integra con un plazo para su ADR; vencido el plazo sin ADR aprobado se escala o se revierte. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟨 Gobierno y decisión · 🟪 Datos. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F13 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Equipo de arquitectura<br/>propone el cambio
 participant n_GIT as 🌿 Repositorio Git<br/>rama protegida
 participant n_CHK as 🤖 Verificación de CI<br/>ADR, DFD y trazabilidad
 participant n_B as 🛡 Revisión de seguridad<br/>revisor independiente del autor
 participant n_TM as 🧭 Modelo de amenazas<br/>DFD por límite de confianza
 participant n_AP as ⚖ Aprobador con mandato<br/>aprueba, exceptúa y reemplaza
 participant n_C as ⚙ Registro ADR<br/>decisión versionada
 participant n_L as 🗄 Registro protegido
 participant n_AGE as ⏱ Agenda de revisión
 rect rgb(224,242,254)
 Note over n_A,n_C: 1. Se propone el cambio con su ADR y su DFD
 n_A->>n_GIT: F05 · commit con ADR y DFD
 n_GIT->>n_CHK: F06 · disparar verificación
 n_GIT->>n_B: F01 · propuesta de cambio
 n_CHK->>n_C: F12 · verificar el ADR citado
 end
 rect rgb(236,253,245)
 Note over n_A,n_C: 2. La revisión de seguridad decide
 n_B->>n_TM: F07 · contrastar DFD y alternativas
 n_B->>n_C: F02 · registro de decisión
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_AGE: 3. La decisión queda versionada
 n_B-->>n_L: F04 · decisión y correlación
 n_C->>n_AGE: F11 · fijar fecha de revisión
 end
 rect rgb(245,243,255)
 Note over n_A,n_AGE: 4. Excepciones, reemplazos y plazos
 n_A->>n_AP: F08 · solicitar excepción de revisión
 n_AP->>n_C: F09 · conceder la excepción
 n_AP->>n_C: F10 · reemplazar un ADR
 n_AP->>n_AGE: F13 · fijar el plazo del ADR retroactivo
 end
```
<!-- /atlas:secuencia -->

## El recorrido de un ADR

El equipo propone el cambio con su ADR, su diagrama y el modelo de amenazas en un pull request a la rama protegida (F05). La verificación de CI detecta si el cambio toca un límite de confianza, datos sensibles, identidad o una dependencia crítica y, si es así, exige un ADR (F06); consulta además el registro y bloquea el cambio que cita un ADR propuesto, reemplazado, inexistente o con la revisión vencida, y también bloquea si la verificación no responde (F12). Un revisor que no participó en el diseño contrasta el diagrama, las alternativas y las amenazas (F01, F07).

El ADR se aprueba si tiene contexto, decisión, al menos dos alternativas, consecuencias, riesgo residual y amenazas tratadas, una fecha de revisión dentro del máximo, y lo aprueba un rol del mandato distinto del autor (F02); la fecha se programa aparte (F11). El autor recibe el identificador, la decisión y un código de motivo (F03), y cada operación deja un evento con el aprobador y el revisor, sin credenciales ni tokens, en un registro que nadie edita (F04).

Un ADR aprobado no se edita. Para cambiar una decisión, un aprobador del mandato reemplaza el ADR con otro ya aprobado: los dos se enlazan en ambos sentidos y el reemplazado se conserva (F10). Una excepción a la revisión la concede un aprobador distinto del solicitante, con motivo y vencimiento (F08, F09). Un cambio urgente se integra con un plazo para su ADR retroactivo y, vencido el plazo sin ADR aprobado, se escala (F13).

## Formato del ADR y relación con `.atlas/decisiones/`

El repositorio ya usa ADR en [`.atlas/decisiones/`](../../../../.atlas/decisiones/README.md) (ADR-002 a ADR-010) y en [`Explorar/GraphRAG/`](../../../../Explorar/GraphRAG/ADR-001-distribucion.md) (ADR-001). Este patrón **se alinea con ese formato y lo amplía**, sin reescribir ningún ADR existente. El índice de `.atlas/decisiones/` dice que sus estados vienen de este patrón (Propuesto, Aprobado, Reemplazado) y que las decisiones reemplazadas se conservan.

Plantilla propuesta (las secciones marcadas «nueva» no están en los ADR actuales; los ADR actuales separan «Estado» del valor con una raya y aquí se usan dos puntos, solo por tipografía):

```markdown
# ADR-NNN · Título como frase nominal corta

**Estado**: Propuesto | Aprobado (AAAA-MM-DD) | Reemplazado por ADR-MMM (AAAA-MM-DD). Aprobación: <rol>. Revisión de diseño: <revisor>. Próxima revisión: AAAA-MM-DD.

## Contexto
## Decisión
## Alternativas consideradas
## Amenazas consideradas      (nueva: enlace al modelo de amenazas y tratamiento de cada amenaza)
## Consecuencias
## Riesgo residual            (nueva: referencia al riesgo y a quién lo aceptó)
## Trazabilidad               (nueva: cambio o pull request que lo implementa)
Ver también: ...
```

| Aspecto | ADR actuales del repositorio | Este patrón |
|---|---|---|
| Secciones | Contexto, Decisión, Alternativas consideradas, Consecuencias y Ver también (leído en ADR-002, ADR-005, ADR-007 y ADR-009) | Las mismas, más amenazas consideradas, riesgo residual y trazabilidad |
| Estados | Propuesto, Aprobado, Reemplazado (ADR-001 usa «Propuesto para revisión») | Los mismos tres. «Vencido» no es un estado: es la condición de un ADR cuya fecha de revisión pasó, y deja de autorizar cambios nuevos hasta que se revise |
| Valor en `config.yaml` | No aplica | `proposed-approved-superseded` (en inglés, como las demás claves de configuración); la correspondencia con los nombres en español es una convención de este patrón |
| Quién aprueba | El dueño de ATLAS o el usuario, según el ADR | Un rol del mandato distinto del autor. La regla de que el revisor no participó en el diseño no figura en los ADR actuales (diferencia, no incumplimiento: el repositorio no declara cumplir este patrón) |
| Fecha de revisión | No tienen | Obligatoria, con máximo |
| Enlace a la implementación | No tienen | El cambio cita el ADR y la verificación lo comprueba |
| Inmutabilidad | El índice dice que las decisiones reemplazadas se conservan y ADR-009 dice que al decidir se registra un ADR nuevo que reemplaza al anterior | Igual. ADR-009 también registra una excepción: por decisión del usuario del 2026-12-22, la aprobación de fuentes se anota directamente en ADR-009 y ADR-006, sin ADR nuevo. Es una excepción documentada, con fecha y aprobador, pero sin vencimiento; este patrón la trataría como una excepción con vencimiento (V11) o como un ADR nuevo |
| Numeración | Secuencial global (ADR-001 vive en otra carpeta) | Secuencial, sin reutilizar números (como en el formato de Nygard) |

Este patrón no modifica ni migra los ADR existentes. Si el dueño de ATLAS quiere alinearlos con las secciones nuevas, es una decisión abierta que se registra en las notas.

## Relación con otros patrones

Este patrón no repite valores de otros patrones ni los edita; solo registra dónde coinciden.

- **«Decisión delegada y registro de autoridad» (dominio 01):** quién ocupa cada rol, cómo se delega y las decisiones reservadas son de ese patrón. Aquí solo se exige que el aprobador tenga un rol del mandato y no sea el autor (V03, V13). Coinciden la sesión autenticada con el rol tomado del registro, la respuesta mínima, la exclusión de credenciales y tokens y el registro de solo anexar; aquí los diez campos llevan `approver_ref` y `reviewer_ref` y allá llevan `authority_ref`.
- **«Tratamiento y aceptación de riesgo residual» (dominio 01):** qué rol acepta cada severidad y cuándo expira esa aceptación son de ese patrón. El ADR solo nombra el riesgo residual y lo enlaza.
- **«Registro de aplicabilidad y evidencia» (dominio 01):** un ADR aprobado sirve de evidencia de una decisión de diseño; el patrón de aplicabilidad define cómo se registra esa evidencia.
- **Dominio 07 (ver notas):** «DFD y amenazas por límite de confianza» (Threat Modeling) es dueño del modelo de amenazas que el ADR enlaza (V07); «Pull request protegido y revisión independiente» (Seguridad de Repositorios Git) cubre la revisión independiente del código y la rama protegida (V06, V10); «Evaluación de política con excepciones acotadas» (Security Gates) trata las excepciones con alcance y vencimiento en las compuertas (V11); «Revisión de nuevo flujo de datos sensibles» (Secure by Design) usa DFD y ADR como evidencia y se superpone con el disparador (V02). Los valores de esos patrones no se copian ni se editan.
- **Open Security Architecture:** ver «Estándares y fundamentos técnicos».

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Detectar el cambio"]
  direction TB
  sp1[" "]:::sep
  c1_1["Disparador de revisión"]:::ctl
  c1_2["Trazabilidad del ADR al cambio"]:::ctl
  c1_3["Plazo del ADR retroactivo"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3
 end
 subgraph S2["2 · Evaluar alternativas"]
  direction TB
  sp2[" "]:::sep
  c2_1["Estados del ADR"]:::ctl
  c2_2["Contenido mínimo del ADR"]:::ctl
  c2_3["Amenazas consideradas"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3
 end
 subgraph S3["3 · Aprobar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Aprobación obligatoria"]:::ctl
  c3_2["Revisor independiente del autor"]:::ctl
  c3_3["Autenticación de autor, revisor y aprobador"]:::ctl
  c3_4["Respuesta mínima al autor"]:::ctl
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
 subgraph S5["5 · Revisar y reemplazar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Fecha de revisión del ADR"]:::ctl
  c5_2["Reemplazo enlazado"]:::ctl
  c5_3["Excepción de revisión con vencimiento"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c3_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v16" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v11" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Se agrega un flujo externo sin revisión"]:::amen
  g1_2["No queda rastro de las alternativas consideradas"]:::amen
  g1_3["Se reescribe una decisión aprobada"]:::amen
  g1_4["Aprueba quien no tiene autoridad"]:::amen
  g1_5["El registro guarda credenciales o tokens"]:::amen
  g1_6["Revisa quien diseñó el cambio"]:::amen
  g1_7["Se aprueba con amenazas que nadie evaluó"]:::amen
  g1_8["Una decisión caducada sigue autorizando cambios"]:::amen
  g1_9["Se reemplaza una decisión sin enlazarla"]:::amen
  g1_10["El cambio se integra sin un ADR aprobado"]:::amen
  g1_11["Una excepción de revisión no vence"]:::amen
  g1_12["Un cambio urgente queda sin ADR"]:::amen
  g1_13["Alguien se hace pasar por el revisor o el aprobador"]:::amen
  g1_14["La respuesta revela las notas de la revisión"]:::amen
  g1_15["No se puede demostrar quién revisó y quién aprobó"]:::amen
  g1_16["Se edita el evento de una aprobación"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14 ~~~ g1_15 ~~~ g1_16
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-218, CSF 2.0 y Nygard con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · PL-8"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SA-8"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CM-4"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · CM-3(1)"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · CM-3(4)"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · CM-5"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · SA-10"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · RA-3"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · IA-2"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_14["NIST SP 800-53 Rev.5 · AU-9"]:::fund
  g2_15["NIST SP 800-53 Rev.5 · AU-10"]:::fund
  g2_16["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_17["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_18["NIST SP 800-218 · PW.1 y PW.2.1"]:::fund
  g2_19["NIST CSF 2.0 · GV.PO-02"]:::fund
  g2_20["Nygard · Documenting Architecture Decisions"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14 ~~~ g2_15 ~~~ g2_16 ~~~ g2_17 ~~~ g2_18 ~~~ g2_19 ~~~ g2_20
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_15 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v15" "Abrir en el repositorio" _blank
 click g1_16 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v16" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_15 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_16 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_17 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_18 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_19 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_20 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Detectar el cambio** — _¿Altera un límite?_<br>Si falla: cambios sin revisar.
- **2 · Evaluar alternativas** — _¿Qué otras opciones y amenazas hubo?_<br>Si falla: decisiones sin respaldo.
- **3 · Aprobar** — _¿Quién decide?_<br>Si falla: aprobaciones sin autoridad.
- **4 · Registrar** — _¿Queda rastro?_<br>Si falla: decisiones perdidas.
- **5 · Revisar y reemplazar** — _¿Sigue vigente?_<br>Si falla: decisiones y excepciones eternas.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Detectar el cambio | Disparador de revisión | [Validacion.md#v02](Validacion.md#v02) |
|  | Trazabilidad del ADR al cambio | [Validacion.md#v10](Validacion.md#v10) |
|  | Plazo del ADR retroactivo | [Validacion.md#v12](Validacion.md#v12) |
| 2 · Evaluar alternativas | Estados del ADR | [Validacion.md#v01](Validacion.md#v01) |
|  | Contenido mínimo del ADR | [Validacion.md#v05](Validacion.md#v05) |
|  | Amenazas consideradas | [Validacion.md#v07](Validacion.md#v07) |
| 3 · Aprobar | Aprobación obligatoria | [Validacion.md#v03](Validacion.md#v03) |
|  | Revisor independiente del autor | [Validacion.md#v06](Validacion.md#v06) |
|  | Autenticación de autor, revisor y aprobador | [Validacion.md#v13](Validacion.md#v13) |
|  | Respuesta mínima al autor | [Validacion.md#v14](Validacion.md#v14) |
| 4 · Registrar | Campos del evento de decisión | [Validacion.md#v15](Validacion.md#v15) |
|  | Registro de decisiones sin edición | [Validacion.md#v16](Validacion.md#v16) |
|  | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
| 5 · Revisar y reemplazar | Fecha de revisión del ADR | [Validacion.md#v08](Validacion.md#v08) |
|  | Reemplazo enlazado | [Validacion.md#v09](Validacion.md#v09) |
|  | Excepción de revisión con vencimiento | [Validacion.md#v11](Validacion.md#v11) |

**Riesgos cubiertos:** [Se agrega un flujo externo sin revisión](Validacion.md#v02) · [No queda rastro de las alternativas consideradas](Validacion.md#v05) · [Se reescribe una decisión aprobada](Validacion.md#v01) · [Aprueba quien no tiene autoridad](Validacion.md#v03) · [El registro guarda credenciales o tokens](Validacion.md#v04) · [Revisa quien diseñó el cambio](Validacion.md#v06) · [Se aprueba con amenazas que nadie evaluó](Validacion.md#v07) · [Una decisión caducada sigue autorizando cambios](Validacion.md#v08) · [Se reemplaza una decisión sin enlazarla](Validacion.md#v09) · [El cambio se integra sin un ADR aprobado](Validacion.md#v10) · [Una excepción de revisión no vence](Validacion.md#v11) · [Un cambio urgente queda sin ADR](Validacion.md#v12) · [Alguien se hace pasar por el revisor o el aprobador](Validacion.md#v13) · [La respuesta revela las notas de la revisión](Validacion.md#v14) · [No se puede demostrar quién revisó y quién aprobó](Validacion.md#v15) · [Se edita el evento de una aprobación](Validacion.md#v16)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-218, CSF 2.0 y Nygard con su texto):** [NIST SP 800-53 Rev.5 · PL-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3(4)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · RA-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-218 · PW.1 y PW.2.1](README.md#estándares-y-fundamentos-técnicos) · [NIST CSF 2.0 · GV.PO-02](README.md#estándares-y-fundamentos-técnicos) · [Nygard · Documenting Architecture Decisions](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | S · Suplantación | Alguien se hace pasar por el autor y propone un ADR o un cambio | Autenticación de la persona en el commit y en el pull request | Autenticación de autor, revisor y aprobador | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F05 | E · Elevación de privilegios | El cambio llega a la rama principal sin pasar por la revisión ni por la verificación | Rama protegida: no se integra sin la verificación de trazabilidad | Trazabilidad del ADR al cambio | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F06 | T · Manipulación | Un cambio de límite, de datos, de identidad o de dependencia crítica no se reconoce como tal y no se exige ADR | La verificación compara el cambio con los disparadores declarados | Disparador de revisión | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F06 | D · Denegación de servicio | La verificación no responde y el cambio se integra igual | Falla cerrada: sin resultado de la verificación no se integra | Trazabilidad del ADR al cambio | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Se agrega un flujo externo sin revisión | Revisión obligatoria ante cambio de límite de confianza | Disparador de revisión | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | R · Repudio | No queda rastro de las alternativas consideradas | ADR con contexto, decisión, alternativas, consecuencias y riesgo residual | Contenido mínimo del ADR | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Revisa quien diseñó o redactó el cambio | El revisor no es el autor ni participó en el diseño | Revisor independiente del autor | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Se aprueba un diseño con amenazas que nadie evaluó | El ADR enlaza el modelo de amenazas y trata cada amenaza | Amenazas consideradas | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | Se reescribe una decisión aprobada | Historial versionado; reemplazar, no borrar | Estados del ADR | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Aprueba quien no tiene autoridad o quien redactó el ADR | Aprobación por rol con autoridad en el mandato, distinta del autor | Aprobación obligatoria | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Una decisión caducada sigue autorizando cambios porque nadie la reconsidera | Fecha de revisión obligatoria; un ADR con la revisión vencida no autoriza cambios | Fecha de revisión del ADR | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F02 | S · Suplantación | Alguien se hace pasar por el aprobador al integrar el ADR | Sesión autenticada; el rol sale del registro | Autenticación de autor, revisor y aprobador | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela las notas de la revisión y por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al autor | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó, quién revisó, quién aprobó y por qué | Evento correlacionado por decisión, con los diez campos, el aprobador y el revisor | Campos del evento de decisión | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | T · Manipulación | Se edita o se borra el evento de una aprobación | El registro solo admite anexar eventos | Registro de decisiones sin edición | [V16](Validacion.md#v16) | escrito en parte, no ejecutado |
| F12 | E · Elevación de privilegios | El cambio cita un ADR propuesto, reemplazado o inexistente y se integra como si estuviera aprobado | La verificación consulta el estado del ADR en el registro y no confía en el texto del pull request | Trazabilidad del ADR al cambio | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F12 | E · Elevación de privilegios | El cambio cita un ADR cuya revisión venció | El ADR con la revisión vencida no autoriza cambios | Fecha de revisión del ADR | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F08 | S · Suplantación | Alguien se hace pasar por el solicitante y pide una excepción | Sesión autenticada del solicitante | Autenticación de autor, revisor y aprobador | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | La solicitud no tiene vencimiento y equivale a omitir la revisión de forma permanente | Vencimiento obligatorio y máximo | Excepción de revisión con vencimiento | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F09 | S · Suplantación | Alguien se hace pasar por el aprobador y concede una excepción | Sesión autenticada del aprobador; el rol sale del registro | Autenticación de autor, revisor y aprobador | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F09 | E · Elevación de privilegios | El solicitante concede su propia excepción | El aprobador es distinto del solicitante | Aprobación obligatoria | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F09 | T · Manipulación | Una excepción vencida sigue eximiendo de la revisión | La excepción vence y la verificación la ignora | Excepción de revisión con vencimiento | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F10 | S · Suplantación | Alguien se hace pasar por el aprobador y reemplaza una decisión | Sesión autenticada del aprobador | Autenticación de autor, revisor y aprobador | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F10 | T · Manipulación | Se reemplaza una decisión sin enlazarla o se borra la anterior | Enlace en ambos sentidos y el reemplazado se conserva | Reemplazo enlazado | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F10 | E · Elevación de privilegios | Un ADR sin aprobar desplaza a la decisión vigente | El reemplazante debe estar aprobado antes del cambio de estado | Reemplazo enlazado | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F13 | E · Elevación de privilegios | Un cambio urgente queda sin ADR y se vuelve permanente | Plazo del ADR retroactivo con escalamiento al vencer | Plazo del ADR retroactivo | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio.** Se analizan once de los trece flujos. Son administrativos F02 (aprobar un ADR y cambiar su estado), F08 y F09 (pedir y conceder una excepción de revisión), F10 (reemplazar un ADR) y F13 (fijar el plazo de un cambio urgente). Cruzan el límite de confianza del equipo, que se modela como zona no confiable porque propone el cambio y declara su propio ADR, F05, F01 y F03; F06 y F12 pasan por la zona de controles automáticos (borde), que decide si el cambio se integra. F04 es el registro de decisiones, con identidades. F07 y F11 van como `sin_stride`.

**Etiquetas STRIDE.** Las filas de F05, F08, F09, F10 y F02 sobre alguien que se hace pasar por el autor, el solicitante o el aprobador son suplantación. Las de F01 sobre el revisor que diseñó, la de F02 sobre el aprobador sin autoridad o que es el autor, la de F02 y F12 sobre un ADR vencido, la de F09 sobre el solicitante que concede su propia excepción, las de F10 y F12 sobre un ADR sin aprobar o reemplazado que se usa como vigente, la de F05 sobre el cambio que llega a la rama principal sin verificación y la de F13 sobre el cambio urgente que queda sin ADR son elevación de privilegios. Las de F06 sobre el cambio de límite que no se reconoce, la de F01 sobre las amenazas sin evaluar, las de F08 y F09 sobre las excepciones sin vencimiento o vencidas, la de F10 sobre el reemplazo sin enlace y las de F02 y F04 sobre la edición de una decisión o de su evento son manipulación. La de F06 sobre la verificación que no responde es denegación, porque el control deja de actuar. Las de F01 y F04 sobre las alternativas y la evidencia de la decisión son repudio, y la de F03 y la segunda de F04 son divulgación.

**Filas reasignadas y nuevas.** Se conservan las filas de F01 sobre el flujo externo sin revisión (V02), de F02 sobre la reescritura de una decisión aprobada (V01) y sobre la aprobación sin autoridad (V03, con la amenaza ampliada a quien redactó el ADR) y de F04 sobre las credenciales (V04). La fila de F01 «No queda rastro de las alternativas consideradas» citaba «Estados del ADR» (V01), que no la sostiene: ahora cita «Contenido mínimo del ADR» (V05). La de F03 citaba «Datos excluidos del registro» (V04) para una respuesta con detalle y la primera de F04 para la falta de evidencia de la decisión: ahora citan «Respuesta mínima al autor» (V14) y «Campos del evento de decisión» (V15); V04 conserva las credenciales y los tokens. F05, F06 y F07 no tenían análisis ni razón: F05 y F06 ahora se analizan y F07 declara su razón. Son nuevas las filas de F05, F06, F12, F08, F09, F10 y F13 y las demás de F01, F02 y F04. El texto de V01 a V04 se conservó y V01 ahora cubre también el cambio de estado.

### Flujos sin análisis STRIDE

**F07 (Revisión de seguridad → Modelo de amenazas, «contrastar DFD y alternativas»).** La revisión del modelo es una lectura entre dos componentes de la misma zona («Revisión de seguridad»): no cruza un límite de confianza, no lleva secretos ni datos sensibles (diagrama, amenazas y alternativas) y no es una operación administrativa, porque el vínculo del ADR con el modelo se comprueba en F01 (V07) y la aprobación en F02. **Riesgo residual:** un modelo de amenazas incompleto o equivocado no lo detecta ningún control de este patrón; el análisis del modelo es del dominio 07 (Threat Modeling) y ningún caso lo prueba.

**F11 (Registro ADR → Agenda de revisión, «fijar fecha de revisión»).** El evento programado viaja entre dos componentes de la misma zona («Registro de decisiones»): no cruza un límite de confianza, no lleva secretos ni datos sensibles (identificador y fecha) y no es una operación administrativa, porque el alta de la fecha la controla F02. Que cada ADR aprobado tenga fecha se prueba donde se aprueba, en F02 (V08). **Riesgo residual:** un evento programado que no se dispara deja el ADR sin revisar sin un control en este flujo; ningún caso prueba el calendario real de revisiones.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Equipo de arquitectura → Repositorio Git | Pull request | adr_id, diagram_ref, boundary, author_ref | 🔒 interno | La rama protegida exige verificación y revisión antes de integrar, y la persona se autentica en el commit y en el pull request |
| F06 | Repositorio Git → Verificación de CI | Webhook de CI | commit, rutas modificadas | 🔒 interno | El CI detecta cambios de límite, datos, identidad o dependencia crítica sin ADR y bloquea; si no responde, no se integra |
| F01 | Repositorio Git → Revisión de seguridad | Pull request de documentos y diagrama | system_id, diagram_ref, boundary, alternative, threat_model_ref | 🔒 interno | El revisor, que no participó en el diseño, verifica límites, datos, dependencias, controles, alternativas y amenazas. |
| F07 | Revisión de seguridad → Modelo de amenazas | Revisión de modelo | DFD, amenazas, alternativas | 🔒 interno | El revisor confirma datos, dependencias y controles |
| F02 | Revisión de seguridad → Registro ADR | Merge de ADR versionado | adr_id, status, decision, residual_risk, review_date, approver_ref, reviewer_ref | 🔒 interno | El repositorio exige aprobación por rol de un aprobador distinto del autor, y preserva las decisiones reemplazadas. |
| F03 | Revisión de seguridad → Equipo de arquitectura | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Revisión de seguridad → Registro protegido | Canal de auditoría aprobado | timestamp, correlation_id, subject_ref, decisión, reason_code, policy_version, operation, object_ref, approver_ref, reviewer_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F11 | Registro ADR → Agenda de revisión | Evento programado | adr_id, review_date | 🔒 interno | Un ADR aprobado sin fecha de revisión se rechaza |
| F12 | Verificación de CI → Registro ADR | Consulta del estado del ADR | adr_id, change_ref | 🔒 interno | La verificación consulta el registro: el ADR citado existe, está aprobado, vigente y no reemplazado; si el registro no responde, no se integra. |
| F08 | Equipo de arquitectura → Aprobador con mandato | Solicitud de excepción | exception_id, change_ref, reason, expires_at, requester_ref | 🔒 interno | La solicitud lleva motivo y vencimiento dentro del máximo; el solicitante se autentica. |
| F09 | Aprobador con mandato → Registro ADR | Registro de la excepción | exception_id, approver_ref, expires_at, status | 🔒 interno | Solo concede un aprobador con autoridad en el mandato y distinto del solicitante; la excepción vence y deja de eximir. |
| F10 | Aprobador con mandato → Registro ADR | Merge de ADR reemplazante | adr_id, supersedes, superseded_by, status, approver_ref | 🔒 interno | El ADR reemplazante está aprobado y se enlaza con el reemplazado en ambos sentidos; el reemplazado se conserva. |
| F13 | Aprobador con mandato → Agenda de revisión | Evento programado de cambio urgente | change_ref, due_date, status | 🔒 interno | Un cambio urgente se integra con un plazo para su ADR; vencido el plazo sin ADR aprobado se escala o se revierte. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"system_id": "S-01", "diagram_ref": "dfd-01", "boundary": "externo", "alternative": "ALT-02", "threat_model_ref": "TM-01", "adr_id": "ADR-0001", "status": "approved", "residual_risk": "R-01", "review_date": "2030-01-01", "approver_ref": "<rol>", "reviewer_ref": "<rol>"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos (365 días de revisión del ADR y el tope de 730 que usan las pruebas, 90 días de excepción y el tope de 180, 15 días del ADR retroactivo y el tope de 30, y 2 alternativas mínimas) son hipótesis de laboratorio, no política corporativa. La tabla de roles del simulador (qué rol aprueba) y las listas de disparadores y de secciones también lo son.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Estados del ADR | `propuesto, aprobado, reemplazado` | Registro ADR | [Michael Nygard, Documenting Architecture Decisions (2011)](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions) · los ADR se numeran en secuencia y los números no se reutilizan; si se revierte una decisión se conserva la anterior marcada como reemplazada, con referencia a su reemplazo; el estado puede ser propuesto o aceptado, y reemplazado u obsoleto. Cobertura parcial: no dice que un ADR aceptado no se edite ni cómo se impide (contrastada con el texto de la entrada del blog, leído el 2026-12-24 en cognitect.com; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PL-8: revisar y actualizar las arquitecturas con la frecuencia que defina la organización y reflejar los cambios previstos en los planes. Cobertura parcial: trata de la arquitectura de un sistema y no de un registro de decisiones (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: documentar las decisiones de cambio de configuración y conservar los registros de los cambios controlados por el tiempo que defina la organización. Cobertura parcial: trata de cambios de configuración de sistemas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Disparador de revisión | `cambio de límite de confianza` | Revisión de seguridad | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-8: aplicar principios de ingeniería de seguridad en la especificación, el diseño, el desarrollo y la modificación del sistema; la guía incluye entre ellos delimitar las fronteras de seguridad físicas y lógicas. Cobertura parcial: no fija qué cambios disparan una revisión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-4: analizar los cambios del sistema para determinar sus impactos de seguridad y privacidad antes de implementarlos; la guía incluye revisar la documentación de diseño y evaluar qué riesgos nuevos crea el cambio. Cobertura parcial: no lista disparadores (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: determinar y documentar los tipos de cambios del sistema que se controlan por configuración. Cobertura parcial: no dice que un cambio de límite de confianza sea uno de ellos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Aprobación obligatoria | `requerida por rol` | Aprobador con mandato | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: revisar los cambios propuestos y aprobarlos o rechazarlos considerando de forma explícita los análisis de impacto de seguridad y privacidad; la guía menciona los comités de control de cambios que revisan y aprueban. Cobertura parcial: trata de cambios de configuración y no de ADR (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: identificar y documentar las funciones que se separan y definir las autorizaciones de acceso que lo apoyen; la guía dice que reduce el riesgo de abuso de privilegios sin colusión. Cobertura parcial: trata de autorizaciones de acceso a sistemas; aplicarlo a quien redacta y quien aprueba es la lectura del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-5: definir, documentar, aprobar y hacer cumplir las restricciones de acceso físico y lógico asociadas con los cambios del sistema; la guía dice que solo personas calificadas y autorizadas pueden iniciar cambios. Cobertura parcial: trata del acceso para cambiar sistemas y no de aprobar un ADR (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué evento ocurrió, cuándo, dónde, su fuente, su resultado y la identidad asociada; la guía advierte que el registro puede revelar datos personales. Cobertura parcial: no dice qué excluir (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Contenido mínimo del ADR | `contexto, decisión, 2 alternativas, consecuencias, riesgo residual y amenazas` | Revisión de seguridad | [Michael Nygard, Documenting Architecture Decisions (2011)](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions) · el registro de cada decisión tiene título, contexto (las fuerzas en tensión), decisión, estado y consecuencias; las consecuencias incluyen las positivas, las negativas y las neutras. Cobertura parcial: el formato no tiene una sección de alternativas ni de riesgo residual; esas dos secciones son del repositorio y del patrón (contrastada con el texto de la entrada del blog, leído el 2026-12-24 en cognitect.com; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PL-8: describir los requisitos y el enfoque para proteger la confidencialidad, la integridad y la disponibilidad, cómo se integra la arquitectura en la arquitectura de la organización y los supuestos y dependencias de sistemas y servicios externos. Cobertura parcial: describe la arquitectura y no el contenido de una decisión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-218 (SSDF 1.1)](https://csrc.nist.gov/pubs/sp/800/218/final) · PW.1.2: llevar el registro de los requisitos de seguridad, los riesgos y las decisiones de diseño; el ejemplo 1 incluye anotar la respuesta a cada riesgo y las justificaciones de las excepciones aprobadas. Cobertura parcial: no fija secciones (contrastada con el texto de la publicación, leído el 2026-12-24 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Revisor independiente del autor | `obligatorio` | Revisión de seguridad | [NIST SP 800-218 (SSDF 1.1)](https://csrc.nist.gov/pubs/sp/800/218/final) · PW.2.1: la revisión del diseño la hace una persona calificada que no participó en el diseño o un proceso automatizado de la cadena de herramientas, para confirmar que cumple los requisitos de seguridad y que atiende los riesgos identificados; el ejemplo 6 pide registrar los hallazgos de la revisión (contrastada con el texto de la publicación, leído el 2026-12-24 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: separación de funciones para reducir el abuso de privilegios. Cobertura parcial: trata de autorizaciones de acceso a sistemas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3(4): exigir que representantes de seguridad y privacidad integren el órgano de control de cambios; la guía dice que cambios de configuración pueden tener efectos secundarios relevantes para la seguridad. Cobertura parcial: pide representación y no independencia (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Amenazas consideradas | `vinculadas al modelo de amenazas` | Revisión de seguridad | [NIST SP 800-218 (SSDF 1.1)](https://csrc.nist.gov/pubs/sp/800/218/final) · PW.1.1: usar formas de modelado de riesgo, como el modelado de amenazas, el modelado de ataques o el mapeo de la superficie de ataque, para evaluar el riesgo de seguridad del software; PW.1.2: registrar la respuesta a cada riesgo, incluido cómo se logran las mitigaciones (contrastada con el texto de la publicación, leído el 2026-12-24 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-8: la guía incluye entre los principios la realización de modelado de amenazas para identificar casos de uso, agentes de amenaza, vectores y patrones de ataque, patrones de diseño y controles compensatorios. Cobertura parcial: no pide que cada decisión enlace su modelo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-3: identificar amenazas y vulnerabilidades del sistema, determinar la probabilidad y la magnitud del daño y actualizar la evaluación cuando haya cambios significativos. Cobertura parcial: no menciona los ADR (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Fecha de revisión del ADR | `obligatoria, máximo 365 días` | Aprobador con mandato | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PL-8: revisar y actualizar las arquitecturas con la frecuencia que defina la organización. Cobertura parcial: la frecuencia la define la organización y trata de la arquitectura del sistema (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST CSF 2.0](https://www.nist.gov/cyberframework) · GV.PO-02: la política para gestionar los riesgos de ciberseguridad se revisa, se actualiza, se comunica y se hace cumplir para reflejar cambios en requisitos, amenazas, tecnología y misión. Cobertura parcial: trata de la política y no de cada decisión de diseño (contrastada con el texto de NIST CSWP 29, leído el 2026-12-24 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [Michael Nygard, Documenting Architecture Decisions (2011)](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions) · si el contexto cambió, la decisión puede necesitar revisarse; aceptarla sin entenderla o cambiarla sin entenderla dañan el proyecto. Cobertura parcial: no fija una fecha ni un plazo (contrastada con el texto de la entrada del blog, leído el 2026-12-24 en cognitect.com; fuente no registrada: ese host no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Reemplazo enlazado | `obligatorio, ADR nuevo aprobado y enlazado en ambos sentidos` | Registro ADR | [Michael Nygard, Documenting Architecture Decisions (2011)](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions) · si una decisión posterior cambia o revierte otra, la anterior se conserva y se marca como reemplazada con una referencia a su reemplazo; los números no se reutilizan. Cobertura parcial: describe el enlace desde la decisión reemplazada y no dice que el reemplazante deba estar aprobado ni que el enlace sea en ambos sentidos (contrastada con el texto de la entrada del blog, leído el 2026-12-24 en cognitect.com; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: documentar las decisiones de cambio y conservar los registros de los cambios controlados. Cobertura parcial: trata de cambios de configuración de sistemas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Trazabilidad del ADR al cambio | `obligatoria, el cambio cita un ADR aprobado y vigente; falla cerrada` | Verificación de CI | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3(1): usar mecanismos automatizados para documentar los cambios propuestos, pedir su aprobación y prohibir los cambios hasta recibir las aprobaciones designadas. Cobertura parcial: trata de cambios de configuración y no cita ADR (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: implementar los cambios aprobados y retener los registros de los cambios controlados. Cobertura parcial: no menciona el ADR (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-10: permitir solo cambios aprobados por la organización y documentar los cambios aprobados y sus impactos de seguridad potenciales; la guía habla de control de configuración del desarrollador. Cobertura parcial: se dirige al desarrollador y no a los ADR (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-218 (SSDF 1.1)](https://csrc.nist.gov/pubs/sp/800/218/final) · PW.1.2: mantener los registros de las decisiones de diseño, las respuestas a los riesgos y las excepciones aprobadas para auditar y mantener el software durante el resto de su ciclo de vida. Cobertura parcial: no pide enlazar cada cambio (contrastada con el texto de la publicación, leído el 2026-12-24 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Excepción de revisión con vencimiento | `obligatoria, máximo 90 días, aprobador distinto del solicitante` | Aprobador con mandato | [NIST SP 800-218 (SSDF 1.1)](https://csrc.nist.gov/pubs/sp/800/218/final) · PW.1: justificar los casos en los que el análisis de riesgos indica que los requisitos de seguridad deben relajarse o eximirse; PW.1.2, ejemplos 1 y 3: registrar las justificaciones de las excepciones aprobadas y reevaluar periódicamente todas las excepciones aprobadas. Cobertura parcial: no fija un plazo ni quién aprueba (contrastada con el texto de la publicación, leído el 2026-12-24 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: revisar los cambios propuestos y aprobarlos o rechazarlos; documentar las decisiones. Cobertura parcial: no menciona excepciones a la revisión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Plazo del ADR retroactivo | `15 días` | Aprobador con mandato | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: la guía dice que el control de cambios de configuración incluye los cambios no programados o no autorizados. Cobertura parcial: no menciona un ADR posterior al cambio (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-218 (SSDF 1.1)](https://csrc.nist.gov/pubs/sp/800/218/final) · PW.1.2: mantener los registros de las decisiones de diseño. Cobertura parcial: no dice qué hacer con una decisión que se registra después del cambio (contrastada con el texto de la publicación, leído el 2026-12-24 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Autenticación de autor, revisor y aprobador | `obligatoria, el rol sale del registro` | Aprobador con mandato | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-2: identificar y autenticar de forma única a los usuarios de la organización y asociar esa identificación con los procesos que actúan en su nombre. Cobertura parcial: trata del acceso a sistemas; la sesión de quien redacta, revisa o aprueba es la aplicación del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema. Cobertura parcial: no menciona decisiones de gobierno (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-10: aportar evidencia irrefutable de que una persona realizó una acción; la guía incluye aprobar información entre las acciones que cubre. Cobertura parcial: describe el objetivo y no la sesión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V13 |
| Respuesta mínima al autor | `solo código de motivo` | Revisión de seguridad | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para corregir sin revelar información explotable. Cobertura parcial: no habla de procesos de gobierno ni de lo que revela un rechazo sobre las notas de la revisión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V14 |
| Campos del evento de decisión | `diez campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué evento ocurrió, cuándo, dónde, su fuente, su resultado y la identidad asociada (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría de los eventos definidos con el contenido que define AU-3 (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-10: aportar evidencia irrefutable de que una persona realizó una acción; la guía incluye aprobar información. Cobertura parcial: el control habla de mecanismos como las firmas digitales y no fija estos campos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V15 |
| Registro de decisiones sin edición | `solo anexar` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría y las herramientas de registro del acceso, la modificación y el borrado no autorizados. Cobertura parcial: el control no fija que el registro sea solo de anexar (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-10: aportar evidencia irrefutable de que una persona realizó una acción; la guía incluye aprobar información. Cobertura parcial: no dice cómo conservar la decisión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V16 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-24; la página de csrc.nist.gov de SP 800-53 no se leyó. De NIST SP 800-218 (SSDF 1.1) se leyó el PDF en nvlpubs.nist.gov (PW.1, PW.1.1, PW.1.2 y PW.2.1) y del CSF 2.0 (NIST CSWP 29) el texto de GV.PO; ese host no figura en `sources.json` y las cláusulas lo dicen. De Michael Nygard, «Documenting Architecture Decisions» (2011), se leyó la entrada del blog en cognitect.com, que tampoco figura en `sources.json` (fuente no registrada); adr.github.io no se leyó. SA-17, SA-3, PM-7, CM-2, CM-9, PL-2, CA-2 y CA-6 se leyeron y no se usan como cláusula: SA-17 se dirige al desarrollador externo (PL-8 al interno), PM-7 trata de la arquitectura de la organización y no de una decisión, SA-3 de los roles del ciclo de vida, CA-6 de la autorización de un sistema y no de aprobar un ADR, y CM-2, CM-9 y PL-2 de líneas base y planes, no de decisiones. ISO/IEC 27001 y COBIT no se leyeron.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Estados del ADR | Nygard describe los estados propuesto y aceptado, y reemplazado u obsoleto con referencia al reemplazo, y que los números no se reutilizan. Ninguna fuente leída dice que un ADR aprobado no se edite; la inmutabilidad es diseño del patrón. PL-8 y CM-3 tratan de arquitecturas y de cambios de configuración, no de un registro de decisiones |
| Disparador de revisión | **Parcial.** SA-8 pide aplicar principios de ingeniería en el diseño y la modificación; CM-4 pide analizar el impacto antes de implementar; CM-3 pide determinar qué tipos de cambio se controlan. Ninguna lista los disparadores: cambio de límite, datos sensibles, identidad y dependencia crítica son la lectura del patrón |
| Aprobación obligatoria | **Parcial.** CM-3 pide aprobar o rechazar los cambios con análisis de impacto y la guía menciona los comités de cambios; CM-5 limita quién puede iniciar cambios; AC-5 trata de la separación de funciones en las autorizaciones de acceso. Que el aprobador sea distinto del autor y tenga un rol del mandato es la lectura del patrón |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe contener un registro y menciona los riesgos de privacidad, no qué excluir |
| Contenido mínimo del ADR | **Hipótesis.** Nygard fija título, contexto, decisión, estado y consecuencias (todas, no solo las positivas) y no tiene sección de alternativas ni de riesgo residual; esas dos y las 2 alternativas mínimas son del repositorio y del patrón. PW.1.2 pide registrar la respuesta a cada riesgo y las justificaciones de las excepciones |
| Revisor independiente del autor | PW.2.1 pide que la revisión del diseño la haga una persona calificada que no participó en el diseño, o un proceso automatizado; es la fuente más directa. AC-5 y CM-3(4) (representantes de seguridad en el órgano de cambios) son parciales: no piden independencia |
| Amenazas consideradas | PW.1.1 y PW.1.2 piden modelar el riesgo y registrar la respuesta a cada riesgo; la guía de SA-8 incluye el modelado de amenazas y RA-3 pide identificar amenazas y actualizar la evaluación ante cambios significativos. Ninguna pide que cada decisión enlace su modelo; el vínculo es diseño del patrón |
| Fecha de revisión del ADR | **Hipótesis (valor).** PL-8 pide revisar y actualizar las arquitecturas con la frecuencia que defina la organización; GV.PO-02 pide revisar la política; Nygard dice que si el contexto cambió la decisión puede necesitar revisarse. Ninguna fija un plazo: los 365 días y el tope de 730 son del laboratorio, y que un ADR vencido no autorice cambios es diseño del patrón |
| Reemplazo enlazado | **Parcial.** Nygard conserva la decisión anterior marcada como reemplazada, con referencia a su reemplazo. Que el reemplazante esté aprobado y que el enlace sea en ambos sentidos son diseño del patrón |
| Trazabilidad del ADR al cambio | **Parcial.** CM-3(1) pide prohibir los cambios hasta recibir las aprobaciones designadas, CM-3 implementar los cambios aprobados y retener los registros, SA-10 permitir solo cambios aprobados; PW.1.2 pide mantener los registros de las decisiones de diseño. Ninguna menciona que el cambio cite un ADR ni la falla cerrada de la verificación |
| Excepción de revisión con vencimiento | **Hipótesis (valor).** PW.1 pide justificar los casos en que los requisitos se relajan o se eximen y PW.1.2 pide registrar las justificaciones y reevaluar periódicamente las excepciones aprobadas. No fija un plazo ni quién aprueba: los 90 días, el tope de 180 y el aprobador distinto son del laboratorio |
| Plazo del ADR retroactivo | **Hipótesis.** La guía de CM-3 incluye los cambios no programados o no autorizados; ninguna fuente leída dice qué hacer con una decisión que se registra después del cambio. Los 15 días y el tope de 30 son del laboratorio |
| Autenticación de autor, revisor y aprobador | **Parcial.** IA-2 pide identificar y autenticar de forma única a los usuarios y AC-3 hacer cumplir las autorizaciones; AU-10 incluye aprobar información. Los tres tratan del acceso a sistemas y la sesión de quien redacta, revisa o aprueba es la aplicación del patrón |
| Respuesta mínima al autor | **Hipótesis.** SI-11 pide mensajes de error sin información explotable; no habla de procesos de gobierno ni de lo que revela un rechazo sobre las notas de la revisión |
| Campos del evento de decisión | **Hipótesis (valor).** AU-3 y AU-12 dicen qué debe contener un registro y que se genere, y AU-10 incluye aprobar información entre las acciones que no se pueden repudiar; los diez campos son criterio del patrón |
| Registro de decisiones sin edición | **Hipótesis.** AU-9 pide proteger la información de auditoría de la modificación y el borrado no autorizados y AU-10 trata de la evidencia de una aprobación; que el registro sea solo de anexar es una elección del patrón |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Estados del ADR | `propuesto, aprobado, reemplazado` | cada ADR tiene un estado, un ADR aprobado no se edita y solo cambia de estado al ser reemplazado por otro ADR; las decisiones reemplazadas se conservan | Se pierde por qué se decidió algo y una decisión aprobada se reescribe sin que nadie lo note. | Un proceso rígido de estados se puede percibir como burocracia y empuja a corregir por fuera del registro. | V01 |
| Disparador de revisión | `cambio de límite de confianza` | todo cambio de límite de confianza, de datos sensibles, de identidad o de dependencia crítica obliga a revisión de diseño | Cambios que alteran la superficie de ataque sin ser vistos. | Disparadores muy amplios saturan a seguridad y se revisa por inercia; muy estrechos dejan cambios sin revisar. | V02 |
| Aprobación obligatoria | `requerida por rol` | la aprobación la da un rol con autoridad en el mandato, distinto del autor; nadie aprueba su propio ADR ni su propia excepción | Aprueba quien no tiene mandato o quien redactó el cambio. | Exigir un rol específico puede retrasar decisiones y empuja a decidir en un chat. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido de sesiones | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Contenido mínimo del ADR | `contexto, decisión, 2 alternativas, consecuencias, riesgo residual y amenazas` | un ADR no se aprueba sin contexto, decisión, al menos 2 alternativas, consecuencias, riesgo residual y amenazas consideradas | No queda rastro de las alternativas ni del riesgo aceptado; la auditoría pide la decisión y no se puede defender. | Plantillas largas se llenan por cumplir con texto genérico y nadie las lee. | V05 |
| Revisor independiente del autor | `obligatorio` | quien revisa el diseño no es el autor ni participó en él; si el único revisor disponible participó, la revisión no cuenta | El autor revisa su propio diseño y no detecta lo que no vio al diseñarlo. | En equipos pequeños no hay un revisor sin participación; se compensa con un revisor de otro equipo y no con relajar la regla. | V06 |
| Amenazas consideradas | `vinculadas al modelo de amenazas` | el ADR enlaza el modelo de amenazas vigente y cada amenaza que identifica tiene una mitigación o un riesgo residual aceptado | Se aprueba un diseño con amenazas que nadie evaluó, y el riesgo aceptado no se puede defender. | Exigir un modelo completo para cambios pequeños frena el trabajo y lleva a modelos copiados. | V07 |
| Fecha de revisión del ADR | `obligatoria, máximo 365 días` | todo ADR aprobado tiene una fecha de revisión dentro del máximo que fije la organización (365 días en el laboratorio; el tope de las pruebas es 730); un ADR con la revisión vencida no autoriza cambios nuevos | Una decisión que ya no corresponde sigue autorizando cambios porque nadie la reconsidera. | Revisar con demasiada frecuencia genera carga sin valor y se renueva por inercia. | V08 |
| Reemplazo enlazado | `obligatorio, ADR nuevo aprobado y enlazado en ambos sentidos` | un ADR solo pasa a reemplazado cuando otro ADR aprobado lo reemplaza; ambos se enlazan (reemplazado por, reemplaza a) y el reemplazado sigue legible | Se reemplaza una decisión sin enlace o con un ADR sin aprobar y nadie sabe cuál vale. | Exigir el reemplazante aprobado antes de cambiar el estado retrasa una corrección urgente; se compensa con una excepción acotada. | V09 |
| Trazabilidad del ADR al cambio | `obligatoria, el cambio cita un ADR aprobado y vigente; falla cerrada` | todo cambio con disparador cita un ADR aprobado, vigente y no reemplazado; si el cambio no cita uno, o la verificación no responde, no se integra | El cambio que se implementa no es el que se aprobó, o se integra sin ADR; la auditoría no puede relacionar decisión e implementación. | Bloquear por una verificación caída frena todos los cambios; se compensa con una excepción acotada. | V10 |
| Excepción de revisión con vencimiento | `obligatoria, máximo 90 días, aprobador distinto del solicitante` | toda excepción a la revisión de diseño lleva motivo, vencimiento que no supera el máximo que fije la organización (90 días en el laboratorio; el tope de las pruebas es 180) y un aprobador distinto del solicitante; una excepción vencida no exime | Una excepción sin vencimiento es una omisión permanente de la revisión que nadie vuelve a mirar. | Vencimientos muy cortos obligan a renovar sin revisar de verdad. | V11 |
| Plazo del ADR retroactivo | `15 días` | un cambio urgente se integra con un compromiso de ADR retroactivo en un plazo que fija la organización (15 días en el laboratorio; el tope de las pruebas es 30); si el ADR aprobado no llega, se revierte o se eleva | El cambio urgente se queda sin revisar y se vuelve permanente. | Un plazo muy corto empuja a aprobar un ADR sin revisión real para cumplirlo. | V12 |
| Autenticación de autor, revisor y aprobador | `obligatoria, el rol sale del registro` | proponer, revisar, aprobar, excepcionar y reemplazar solo se registran con una sesión autenticada de la persona; el rol sale del registro y no de lo que diga la petición | Alguien se hace pasar por el revisor o el aprobador y registra una decisión que no le corresponde. | Sesiones muy cortas o con autenticación pesada llevan a aprobar por correo, fuera del registro. | V13 |
| Respuesta mínima al autor | `solo código de motivo` | el autor recibe el identificador, la decisión y un código de motivo; el detalle (notas del revisor, amenazas, quién tiene el mandato) queda solo en el registro | El rechazo revela las notas de la revisión y la estructura de la autoridad, y el autor ajusta el ADR para pasar sin corregir el diseño. | Un mensaje muy escueto lleva a pedir ayuda fuera del proceso. | V14 |
| Campos del evento de decisión | `diez campos` | cada decisión deja sello de tiempo, correlación, sujeto, decisión, motivo, versión de política, operación, objeto, aprobador y revisor | No se puede demostrar quién revisó, quién aprobó y cuándo. | Más campos aumentan el volumen del registro y el riesgo de guardar datos sensibles. | V15 |
| Registro de decisiones sin edición | `solo anexar` | el registro solo admite anexar eventos; corregir una decisión es un evento nuevo que enlaza al anterior | Se edita o se borra el evento de una aprobación y desaparece quién la dio. | Un registro rígido dificulta corregir un error de captura; se compensa con un evento de corrección. | V16 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Registro ADR | [Parámetros del componente](config.yaml) | [Estados del ADR](Validacion.md#v01)<br>[Reemplazo enlazado](Validacion.md#v09) |
| Revisión de seguridad | [Parámetros del componente](config.yaml) | [Disparador de revisión](Validacion.md#v02)<br>[Contenido mínimo del ADR](Validacion.md#v05)<br>[Revisor independiente del autor](Validacion.md#v06)<br>[Amenazas consideradas](Validacion.md#v07)<br>[Respuesta mínima al autor](Validacion.md#v14) |
| Aprobador con mandato | [Parámetros del componente](config.yaml) | [Aprobación obligatoria](Validacion.md#v03)<br>[Fecha de revisión del ADR](Validacion.md#v08)<br>[Excepción de revisión con vencimiento](Validacion.md#v11)<br>[Plazo del ADR retroactivo](Validacion.md#v12)<br>[Autenticación de autor, revisor y aprobador](Validacion.md#v13) |
| Verificación de CI | [Parámetros del componente](config.yaml) | [Trazabilidad del ADR al cambio](Validacion.md#v10) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del evento de decisión](Validacion.md#v15)<br>[Registro de decisiones sin edición](Validacion.md#v16) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_revision_adr_simulada.py`](pruebas/test_revision_adr_simulada.py) | Criterio de V01 a V16 contra un registro de ADR simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), y contra variantes defectuosas de `config.yaml`. Los ADR, los roles, las excepciones y los días son diccionarios y números en memoria con nombres sintéticos; no hay repositorio, CI, directorio ni registro de decisiones reales. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1
```

## Operación y escenarios de fallo

- Cambio urgente: se integra con un plazo para el ADR retroactivo; vencido el plazo sin ADR aprobado, se escala o se revierte. El plazo no lo prorroga quien hizo el cambio.
- Discrepancia entre revisores: escala al comité; el revisor que participó en el diseño no cuenta como independiente.
- ADR obsoleto o con la revisión vencida: se revisa; si ya no corresponde, se reemplaza con un ADR nuevo aprobado y enlazado, y el anterior queda como reemplazado.
- Verificación de CI sin servicio: no se integra; los cambios urgentes siguen el procedimiento de excepción con aprobador y vencimiento.
- Excepción a la revisión vencida: deja de eximir; el cambio vuelve a exigir un ADR.
- Equipo sin un segundo aprobador: decide un rol suplente del mandato de otro equipo; el autor nunca aprueba su propio ADR.
- Error de captura en el registro: se corrige con un evento nuevo que enlaza al anterior; el original no se edita.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; SP 800-218, el CSF 2.0 y la entrada de Nygard con su texto (leído en hosts que no figuran en `sources.json`). OSA se leyó en tarjetas locales y no tiene un patrón de ADR. ISO/IEC 27001 y COBIT no se leyeron. OWASP API Security no aplica a este patrón, que no es una API.
- **Alcance de las fuentes:** Nygard describe una práctica de documentación y SP 800-218 trata de software seguro; ninguna dice que un ADR deba cumplir este patrón. Las citas dicen qué texto se leyó y no afirman que el patrón cumpla esas publicaciones.
- **Valores:** los 365 días de revisión, los 90 días de excepción, los 15 días del ADR retroactivo, las 2 alternativas mínimas, sus topes y todos los valores de `config.yaml` son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Contenido y juicio:** que cada sección del ADR sea sustancial, que el modelo de amenazas sea correcto y que el revisor sea de verdad independiente no los comprueba ningún caso automático (V05, V06, V07); revisar las actas sigue siendo manual.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo y no toca ningún repositorio, CI ni registro de decisiones.
- **Lo que el modelo no alcanza:** una decisión de diseño tomada por fuera del registro (en una llamada o por chat) no la ve ningún control de este patrón, y la verificación solo detecta los cambios que sus reglas reconocen como disparadores; que el cambio implementado coincida con lo decidido tampoco se prueba (V10).
- **Dependencias:** el modelado de amenazas (dominio 07), los roles y delegaciones (patrón «Decisión delegada y registro de autoridad») y la aceptación del riesgo residual (patrón «Tratamiento y aceptación de riesgo residual») son de otros dominios o patrones y solo se registran; las políticas de `01. Gobierno y Riesgo/Políticas/` no se modifican.
- **ADR existentes:** no se editaron ni se migraron; la diferencia de formato está en «Formato del ADR y relación con `.atlas/decisiones/`».
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.
- **OSA:** SP-012 y SP-018 se leyeron; ver «Estándares y fundamentos técnicos».
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Definir los disparadores (límite de confianza, datos sensibles, identidad, dependencia crítica) y qué detecta la verificación de CI.
2. Elegir la plantilla de ADR (la del repositorio más las secciones de amenazas, riesgo residual y trazabilidad).
3. Asignar los roles aprobadores en el mandato y el procedimiento para conseguir un revisor que no participó en el diseño.
4. Fijar la fecha de revisión máxima, el vencimiento máximo de una excepción y el plazo del ADR retroactivo.
5. Hacer que la verificación de CI consulte el registro y no integre sin un ADR aprobado y vigente, ni si no responde.
6. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): PL-8, SA-8, CM-4, CM-3, CM-3(1), CM-3(4), CM-5, SA-10, RA-3, AC-5, AC-3, IA-2, AU-3, AU-9, AU-10, AU-12 y SI-11. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-24; la página de csrc.nist.gov no se leyó. SA-17, SA-3, PM-7, CM-2, CM-9, PL-2, CA-2 y CA-6 se leyeron y no se usan como cláusula (ver «Qué respalda cada cita y qué falta»).
- [NIST SP 800-218 (SSDF 1.1)](https://csrc.nist.gov/pubs/sp/800/218/final): se leyó el PDF en nvlpubs.nist.gov (host no registrado en `sources.json`; la página de csrc.nist.gov sí está registrada y no se leyó) en las prácticas PW.1 (diseño que cumpla los requisitos y mitigue los riesgos, incluidos los casos en que se relajan o se eximen), PW.1.1 (modelado de riesgo), PW.1.2 (registro de requisitos, riesgos, decisiones de diseño y excepciones aprobadas, y su reevaluación periódica) y PW.2.1 (revisión del diseño por una persona que no participó o por un proceso automatizado).
- [NIST CSF 2.0](https://www.nist.gov/cyberframework): se leyó el texto de GV.PO-01 y GV.PO-02 e ID.IM-01 a ID.IM-04 en el PDF de NIST CSWP 29 (nvlpubs.nist.gov, host no registrado); se cita GV.PO-02.
- [Michael Nygard, Documenting Architecture Decisions (2011)](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions): se leyó la entrada del blog (host cognitect.com no registrado en `sources.json`: fuente no registrada) en las secciones sobre el formato (título, contexto, decisión, estado, consecuencias), los estados y la conservación de las decisiones reemplazadas. [adr.github.io](https://adr.github.io/) no se leyó y no se cita para ningún valor.
- [OSA SP-012 Secure Software Development Lifecycle](../../../../osa/patterns/sp-012.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-012/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)) y [OSA SP-018 Information Security Management System](../../../../osa/patterns/sp-018.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-018/), misma licencia): se leyeron las tarjetas locales. No hay un patrón de OSA de registro de decisiones de arquitectura. SP-012 incluye el modelado de amenazas en el diseño y lista SA-08 entre sus controles críticos y PL-08, CM-03, CM-04 y RA-03 entre los importantes; asocia SA-08 a T-SDLC-001, 004, 006, 007 y 009 y CM-04 a T-SDLC-003 y T-SDLC-010. Coincide con este patrón en revisar el diseño y las amenazas (V02, V07) y en el control de cambios, y no trae CM-5, CM-3(1), SA-10 ni una amenaza sobre decisiones de diseño que no quedan registradas. SP-018 asocia RA-01, PM-09, PL-01 y CA-01 a la amenaza T-IS-001 (decisiones de seguridad tomadas sin una evaluación de riesgo estructurada), que es la amenaza de fondo de este patrón; no trae una amenaza sobre un registro de decisiones.
- Los demás valores (plazos, secciones, alternativas mínimas, disparadores y campos del evento) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
