# Plan revisado y aplicación por identidad separada

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. El cambio de infraestructura se revisa como un plan, y se aplica ese mismo plan con una identidad separada y acotada.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-23, citas de NIST SP 800-53 (catálogo OSCAL 5.2.0), de la hoja CI/CD Security de OWASP y de la página de Terraform de Open Policy Agent leídas contra su texto por un agente (ola 4, tanda 1); sin revisión humana ni revisión independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Plan con identidad de solo lectura, política de exposición que falla cerrada, plan guardado como artefacto sensible, aprobación de otra persona ligada al digest y de un solo uso, credencial de aplicación acotada y corta emitida tras la aprobación, estado cifrado y bloqueado, drift, respuesta al repositorio sin valores sensibles y registro de decisiones |
| Fuera de alcance | Seguridad del repositorio y del pipeline (07), federación de la identidad de aplicación (04), módulos y proveedores de terceros, y el contenido de las reglas de política |

## Aplicabilidad

**Úsalo cuando:** la infraestructura se cambia desde código pero nadie revisa qué cambia realmente ni quién lo aplica.

**No lo uses (o adáptalo) cuando:** la infraestructura no se gestiona como código.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un cambio de código parece inocuo, pero el plan resultante expone un almacenamiento al público. Nadie leyó el plan: se aprobó la revisión del texto. Además, la identidad que aplica el cambio tiene permisos de administrador completo, el código de la solicitud corre con esa misma identidad desde el plan, y el archivo de estado, con secretos, está en un lugar sin cifrar.

**La idea.** Un pipeline calcula el plan con una identidad de solo lectura, lo guarda cifrado con su digest, lo evalúa con políticas que fallan cerradas y lo presenta a una persona distinta del autor. Solo se aplica el plan aprobado, con una aprobación ligada a su digest y de un solo uso, y con otra identidad de vigencia corta que se emite tras la aprobación. El estado se guarda cifrado y con bloqueo, y tras aplicar se verifica el resultado y el drift.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se genera el plan con identidad de solo lectura**

El runner calcula el plan con una credencial de solo lectura, lo guarda cifrado y versionado y responde al repositorio sin valores sensibles.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph IAC["Repositorio IaC<br/>&nbsp;"]
  A["👤 Repositorio IaC<br/>propone cambios"]
 end
 subgraph RUN["Runner de plan y gate<br/>&nbsp;"]
  B["🛡️ Runner de plan y gate<br/>plan, política, identidad"]
  PLA[/"📄 Plan versionado"/]
 end
 subgraph NUB["Proveedor cloud<br/>&nbsp;"]
  IDP["🔑 Identidad de planificación<br/>solo lectura"]
 end
 A -->|"F01 · plan y solicitud de cambio"| B
 B -->|"F05 · guardar plan versionado 🔒"| PLA
 IDP -.->|"F12 · credencial de planificación 🔒"| B
 B -->|"F03 · resultado"| A
 style IAC fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style RUN fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style NUB fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#0891b2,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Repositorio IaC → Runner de plan y gate | Pull request y plan JSON | commit, plan_digest, resource, public_access | 🔒 interno | El gate evalúa el plan y la política; el revisor comprueba versión y alcance; el job de plan corre con una identidad de solo lectura y el estado está protegido. |
| F05 | Runner de plan y gate → Plan versionado | Artefacto de plan | plan, digest | 🔒 confidencial | Se aplica solo el plan aprobado; el artefacto se guarda cifrado y se calcula su digest. |
| F12 | Identidad de planificación → Runner de plan y gate | Credencial de solo lectura | rol de planificación | 🔒 confidencial | La credencial de planificación solo permite leer. |
| F03 | Runner de plan y gate → Repositorio IaC | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. El plan se evalúa y se revisa**

La política analiza el plan y una persona distinta del autor lo aprueba; la aprobación queda ligada al digest.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph IAC["Repositorio IaC<br/>&nbsp;"]
  REV["👥 Revisión del plan"]
 end
 subgraph RUN["Runner de plan y gate<br/>&nbsp;"]
  B["🛡️ Runner de plan y gate<br/>plan, política, identidad"]
  POL{{"⚖️ Política sobre el plan"}}
  PLA[/"📄 Plan versionado"/]
 end
 B -->|"F06 · evaluar el plan 🔒"| POL
 PLA -->|"F07 · aprobación independiente"| REV
 REV -.->|"F10 · decisión de aprobación 🔒"| B
 style IAC fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style RUN fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Runner de plan y gate → Política sobre el plan | Evaluación de política | plan, reglas | 🔒 confidencial | Un plan que viola la política se bloquea; si la política falla o un atributo de exposición es desconocido, no pasa solo. |
| F07 | Plan versionado → Revisión del plan | Solicitud de revisión | plan, cambios | 🔒 interno | El autor no aprueba. |
| F10 | Revisión del plan → Runner de plan y gate | Aprobación registrada en el sistema de revisión | approval_id, plan_digest, approver_ref, decision | 🔒 identidad | La aprobación queda ligada al digest del plan revisado, sirve una vez y vence. |

**3. Se aplica con otra identidad**

Con una aprobación válida, otra identidad de vigencia corta aplica exactamente el plan aprobado, escribe el estado bajo bloqueo, verifica el drift y registra la decisión.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph RUN["Runner de plan y gate<br/>&nbsp;"]
  B["🛡️ Runner de plan y gate<br/>plan, política, identidad"]
  PLA[/"📄 Plan versionado"/]
 end
 subgraph EST["Estado remoto<br/>&nbsp;"]
  ES[("🗄 Estado remoto<br/>cifrado y con bloqueo")]
 end
 subgraph NUB["Proveedor cloud<br/>&nbsp;"]
  C[("⚙️ Proveedor cloud<br/>recibe solo lo aprobado")]
  IDE["🔑 Identidad de aplicación<br/>distinta a la de planificación"]
  L[("🗄️ Registro protegido")]
 end
 IDE -.->|"F08 · credenciales de aplicación 🔒"| B
 B -->|"F09 · leer y escribir el estado 🔒"| ES
 PLA -->|"F13 · recuperar el plan aprobado 🔒"| B
 B -->|"F02 · aplicación del plan 🔒"| C
 C -->|"F11 · estado real de los recursos"| B
 B -.->|"F04 · decisión y correlación"| L
 style RUN fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style EST fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 style NUB fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#0891b2,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
 linkStyle 4 stroke:#2563eb,stroke-width:1.6px
 linkStyle 5 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Identidad de aplicación → Runner de plan y gate | Credencial corta | rol de aplicación | 🔒 confidencial | Distinta a la identidad de planificación; se emite solo con una aprobación válida y vence en minutos. |
| F09 | Runner de plan y gate → Estado remoto | API del almacenamiento de estado | state_ref, lock_id, serial | 🔒 confidencial | El estado se guarda cifrado y solo se escribe con el bloqueo tomado; el bloqueo solo lo libera su titular o una persona con ticket. |
| F13 | Plan versionado → Runner de plan y gate | Artefacto de plan | plan, digest | 🔒 confidencial | El runner recalcula el digest del plan recuperado y lo compara con el aprobado. |
| F02 | Runner de plan y gate → Proveedor cloud | API de aplicación con identidad acotada | plan_digest, change_ref, environment | 🔒 confidencial | El runner aplica el plan aprobado, verifica los cambios y el drift posterior. |
| F11 | Proveedor cloud → Runner de plan y gate | API de lectura del proveedor con identidad de planificación | resource_id, atributos de exposición | 🔒 interno | El runner compara el estado real con lo declarado tras aplicar y de forma periódica. |
| F04 | Runner de plan y gate → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, plan_digest, approval_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟪 Datos · 🟩 Aplicación. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F13 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Repositorio IaC<br/>propone cambios
 participant n_REV as 👥 Revisión del plan
 participant n_B as 🛡️ Runner de plan y gate<br/>plan, política, identidad
 participant n_POL as ⚖️ Política sobre el plan
 participant n_PLA as 📄 Plan versionado
 participant n_ES as 🗄 Estado remoto<br/>cifrado y con bloqueo
 participant n_C as ⚙️ Proveedor cloud<br/>recibe solo lo aprobado
 participant n_IDE as 🔑 Identidad de aplicación<br/>distinta a la de planificación
 participant n_IDP as 🔑 Identidad de planificación<br/>solo lectura
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_IDP: 1. Se genera el plan con identidad de solo lectura
 n_A->>n_B: F01 · plan y solicitud de cambio
 n_B->>n_PLA: F05 · guardar plan versionado 🔒
 n_IDP-->>n_B: F12 · credencial de planificación 🔒
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_REV,n_PLA: 2. El plan se evalúa y se revisa
 n_B->>n_POL: F06 · evaluar el plan 🔒
 n_PLA->>n_REV: F07 · aprobación independiente
 n_REV-->>n_B: F10 · decisión de aprobación 🔒
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se aplica con otra identidad
 n_IDE-->>n_B: F08 · credenciales de aplicación 🔒
 n_B->>n_ES: F09 · leer y escribir el estado 🔒
 n_PLA->>n_B: F13 · recuperar el plan aprobado 🔒
 n_B->>n_C: F02 · aplicación del plan 🔒
 n_C->>n_B: F11 · estado real de los recursos
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una petición

Ana propone en una solicitud de cambio modificar el almacenamiento `bucket-lab`. El runner toma la credencial de planificación, que solo lee (F12), calcula el plan y lo evalúa con la política de exposición (F06): si la política no responde, o si el atributo de exposición es desconocido al planificar, el plan no pasa solo. Si pasa, lo guarda cifrado con su digest (F05) y responde a la solicitud con recursos, acciones, regla y `correlation_id`, sin valores sensibles (F03). Beto, que no es el autor, revisa el resumen y aprueba (F07 y F10): la aprobación guarda el digest del plan, sirve una vez y vence a los 3600 s. Con esa aprobación, el emisor entrega al runner una credencial de aplicación acotada a ese cambio y de 900 s (F08). El runner recupera el plan (F13), recalcula el digest y, si coincide, toma el bloqueo del estado, aplica (F02), escribe el estado cifrado y libera el bloqueo (F09). Después lee el estado real (F11) y alerta si algo no coincide con lo declarado. Cada decisión deja un evento de ocho campos, sin credenciales ni tokens (F04). Los controles de cada etapa:

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Revisar el plan"]
  direction TB
  sp1[" "]:::sep
  c1_1["Plan con política de exposición"]:::ctl
  c1_2["Gate que falla cerrado"]:::ctl
  c1_3["Aprobador distinto del autor"]:::ctl
  c1_4["Aprobación ligada al plan y de un solo uso"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3 ~~~ c1_4
 end
 subgraph S2["2 · Proteger el estado y el plan"]
  direction TB
  sp2[" "]:::sep
  c2_1["Estado cifrado y bloqueado"]:::ctl
  c2_2["Liberación del bloqueo auditada"]:::ctl
  c2_3["Plan guardado como artefacto sensible"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3
 end
 subgraph S3["3 · Aplicar lo aprobado"]
  direction TB
  sp3[" "]:::sep
  c3_1["Aplicación del mismo plan"]:::ctl
  c3_2["Credencial de aplicación solo tras aprobación"]:::ctl
  c3_3["Detección de drift tras aplicar"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
 end
 subgraph S4["4 · Separar identidades"]
  direction TB
  sp4[" "]:::sep
  c4_1["Identidad de planificación de solo lectura"]:::ctl
  c4_2["Identidad de aplicación restringida"]:::ctl
  c4_3["Credencial de aplicación de corta duración"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3
 end
 subgraph S5["5 · Informar sin filtrar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Salida del plan al repositorio redactada"]:::ctl
  c5_2["Campos del evento de decisión"]:::ctl
  c5_3["Datos excluidos del registro"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c1_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v16" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v05" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Se aprueba el código pero el plan hace algo distinto"]:::amen
  g1_2["El código de la solicitud de cambio se ejecuta en el runner con permisos de escritura sobre la nube"]:::amen
  g1_3["Un cambio inocuo produce un plan que hace público un recurso"]:::amen
  g1_4["Una política caída o un atributo que se conoce solo al aplicar se trata como permitido"]:::amen
  g1_5["El autor aprueba su propio cambio"]:::amen
  g1_6["Una aprobación se reutiliza para otro plan o fuera de su vigencia"]:::amen
  g1_7["El job de plan obtiene la credencial de aplicación sin aprobación"]:::amen
  g1_8["La identidad de aplicación tiene permisos de administrador"]:::amen
  g1_9["El archivo de estado expone secretos"]:::amen
  g1_10["Se aplica un plan distinto al aprobado"]:::amen
  g1_11["Un cambio manual en el proveedor no queda reflejado en el código"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP CI/CD y OPA con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SC-28"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CM-5"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · CM-6"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · CM-4"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · SA-11"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · IA-5(7)"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · IA-5"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · CM-5(1)"]:::fund
  g2_14["NIST SP 800-53 Rev.5 · CM-3(7)"]:::fund
  g2_15["NIST SP 800-53 Rev.5 · AU-10"]:::fund
  g2_16["OWASP CI/CD Security Cheat Sheet"]:::fund
  g2_17["Open Policy Agent · Terraform"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14 ~~~ g2_15 ~~~ g2_16 ~~~ g2_17
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_15 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_16 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_17 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Revisar el plan** — _¿Qué cambia de verdad y quién lo aprueba?_<br>Si falla: aprobar texto sin ver el efecto o que el autor se apruebe a sí mismo.
- **2 · Proteger el estado y el plan** — _¿Dónde viven y quién los lee?_<br>Si falla: secretos expuestos o dos escrituras a la vez.
- **3 · Aplicar lo aprobado** — _¿Es el mismo plan y se emitió tras la aprobación?_<br>Si falla: cambios no revisados o cambios manuales sin detectar.
- **4 · Separar identidades** — _¿Con qué identidad y por cuánto tiempo?_<br>Si falla: poder excesivo o credenciales de larga vida.
- **5 · Informar sin filtrar** — _¿Qué ve el repositorio y qué queda en el registro?_<br>Si falla: secretos en comentarios o en registros, o decisiones sin rastro.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Revisar el plan | Plan con política de exposición | [Validacion.md#v04](Validacion.md#v04) |
|  | Gate que falla cerrado | [Validacion.md#v10](Validacion.md#v10) |
|  | Aprobador distinto del autor | [Validacion.md#v08](Validacion.md#v08) |
|  | Aprobación ligada al plan y de un solo uso | [Validacion.md#v09](Validacion.md#v09) |
| 2 · Proteger el estado y el plan | Estado cifrado y bloqueado | [Validacion.md#v01](Validacion.md#v01) |
|  | Liberación del bloqueo auditada | [Validacion.md#v13](Validacion.md#v13) |
|  | Plan guardado como artefacto sensible | [Validacion.md#v07](Validacion.md#v07) |
| 3 · Aplicar lo aprobado | Aplicación del mismo plan | [Validacion.md#v02](Validacion.md#v02) |
|  | Credencial de aplicación solo tras aprobación | [Validacion.md#v11](Validacion.md#v11) |
|  | Detección de drift tras aplicar | [Validacion.md#v14](Validacion.md#v14) |
| 4 · Separar identidades | Identidad de planificación de solo lectura | [Validacion.md#v06](Validacion.md#v06) |
|  | Identidad de aplicación restringida | [Validacion.md#v03](Validacion.md#v03) |
|  | Credencial de aplicación de corta duración | [Validacion.md#v12](Validacion.md#v12) |
| 5 · Informar sin filtrar | Salida del plan al repositorio redactada | [Validacion.md#v15](Validacion.md#v15) |
|  | Campos del evento de decisión | [Validacion.md#v16](Validacion.md#v16) |
|  | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Se aprueba el código pero el plan hace algo distinto](Validacion.md#v02) · [El código de la solicitud de cambio se ejecuta en el runner con permisos de escritura sobre la nube](Validacion.md#v06) · [Un cambio inocuo produce un plan que hace público un recurso](Validacion.md#v04) · [Una política caída o un atributo que se conoce solo al aplicar se trata como permitido](Validacion.md#v10) · [El autor aprueba su propio cambio](Validacion.md#v08) · [Una aprobación se reutiliza para otro plan o fuera de su vigencia](Validacion.md#v09) · [El job de plan obtiene la credencial de aplicación sin aprobación](Validacion.md#v11) · [La identidad de aplicación tiene permisos de administrador](Validacion.md#v03) · [El archivo de estado expone secretos](Validacion.md#v01) · [Se aplica un plan distinto al aprobado](Validacion.md#v02) · [Un cambio manual en el proveedor no queda reflejado en el código](Validacion.md#v14)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP CI/CD y OPA con su texto):** [NIST SP 800-53 Rev.5 · SC-28](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-5(7)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-5(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3(7)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-10](README.md#estándares-y-fundamentos-técnicos) · [OWASP CI/CD Security Cheat Sheet](README.md#estándares-y-fundamentos-técnicos) · [Open Policy Agent · Terraform](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Se aprueba el código pero el plan hace algo distinto | Revisar el plan, no solo el código; el plan se guarda con su digest antes de la revisión | Aplicación del mismo plan | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | El código de la solicitud de cambio se ejecuta en el runner con permisos de escritura sobre la nube | El job de plan usa una identidad de solo lectura | Identidad de planificación de solo lectura | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F05 | I · Divulgación de información | El plan guardado contiene valores sensibles en claro y lo lee quien accede al artefacto | Plan cifrado, con acceso restringido y resumen para la revisión | Plan guardado como artefacto sensible | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F05 | T · Manipulación | El plan guardado se reemplaza después de aprobarse | Digest calculado al guardar y recalculado al aplicar | Aplicación del mismo plan | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F06 | I · Divulgación de información | Un cambio inocuo produce un plan que hace público un recurso | Evaluar el plan con política de exposición antes de la revisión | Plan con política de exposición | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F06 | T · Manipulación | Una política caída o un atributo que se conoce solo al aplicar se trata como permitido | El gate falla cerrado: sin respuesta o con valor desconocido, el plan no pasa solo | Gate que falla cerrado | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | El autor aprueba su propio cambio | El aprobador debe ser distinto del autor | Aprobador distinto del autor | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F10 | T · Manipulación | Una aprobación se reutiliza para otro plan o fuera de su vigencia | Aprobación ligada al digest, de un solo uso y con vencimiento | Aprobación ligada al plan y de un solo uso | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F12 | I · Divulgación de información | El código de la solicitud de cambio filtra la credencial de planificación | La credencial solo permite leer, así que su filtración no permite cambiar la infraestructura | Identidad de planificación de solo lectura | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F08 | E · Elevación de privilegios | El job de plan obtiene la credencial de aplicación sin aprobación | La credencial de aplicación solo se emite con una aprobación válida para ese plan | Credencial de aplicación solo tras aprobación | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F08 | I · Divulgación de información | Una credencial de aplicación de larga vida se filtra y se usa después | Credencial de vigencia corta | Credencial de aplicación de corta duración | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F09 | I · Divulgación de información | El archivo de estado expone secretos | Estado cifrado y con bloqueo | Estado cifrado y bloqueado | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F09 | T · Manipulación | Una liberación forzada del bloqueo permite dos escrituras simultáneas del estado | Liberación solo por el titular o con ticket, y con registro | Liberación del bloqueo auditada | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F13 | I · Divulgación de información | El runner de aplicación recupera un plan con valores sensibles en claro y lo lee quien accede al artefacto o al canal de recuperación | Plan cifrado, con acceso restringido al revisor y al runner de aplicación | Plan guardado como artefacto sensible | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F13 | T · Manipulación | El almacén de artefactos devuelve un plan distinto del aprobado | Digest recalculado al recuperar y comparado con el aprobado | Aplicación del mismo plan | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | La identidad de aplicación tiene permisos de administrador | Identidad restringida al alcance del cambio | Identidad de aplicación restringida | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | Se aplica un plan distinto al aprobado | Coincidencia del digest del plan | Aplicación del mismo plan | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F11 | T · Manipulación | Un cambio manual en el proveedor no queda reflejado en el código | Comparar el estado real con lo declarado tras aplicar y cada 24 h, y alertar de las diferencias | Detección de drift tras aplicar | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | El comentario de la solicitud de cambio muestra valores sensibles del plan | Resumen de recursos y acciones, regla que bloqueó el plan y correlation_id; sin valores sensibles | Salida del plan al repositorio redactada | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué plan se aprobó, quién lo aprobó y qué decisión se tomó | Evento correlacionado por decisión con ocho campos | Campos del evento de decisión | [V16](Validacion.md#v16) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) por flujo.** Los trece flujos llevan análisis STRIDE. F01 cruza de la zona del repositorio, no confiable, al runner; F12 y F08 llevan credenciales (identidad); F05, F13 y F06 llevan el plan, que puede contener valores sensibles en claro y por eso se clasifica «confidencial»; F07 y F10 son el canal administrativo de la aprobación; F09 lleva el estado, con secretos, al almacén; F02 aplica en la nube con una identidad; F11 trae atributos del estado real desde la nube; F03 devuelve el resultado al repositorio y F04 lleva datos al registro.

**Clasificación de F10.** F10 lleva la identidad del aprobador (`approver_ref`) y la decisión sobre un cambio de infraestructura, igual que los flujos de aprobación de Cloud Landing Zones (F07), Policy as Code (F07), Servicios Gestionados (F08) y Virtualización (F08). Se clasifica «identidad» y confidencial en los cinco patrones, porque el tratamiento de la amenaza es el mismo (elevación o manipulación de la propia aprobación).

**Filas que comparten parámetro y filas reasignadas.** «Aplicación del mismo plan» (V02) respalda F01 T, F05 T y F02 T: son tres puntos distintos (qué se revisa, el artefacto guardado y la aplicación) de la misma comparación de digest. «Identidad de planificación de solo lectura» (V06) respalda F01 E (el código de la solicitud) y F12 I (la credencial que ese código puede filtrar). La fila «El archivo de estado expone secretos» estaba en F01 con V01; pasó a F09 porque F01 no lleva el estado. «Plan con política de exposición» (V04) no tenía ninguna fila STRIDE: ahora respalda F06 I. En F03 I, el parámetro pasó de «Datos excluidos del registro» a «Salida del plan al repositorio redactada» (V15), y F04 R pasó de ese mismo parámetro a «Campos del evento de decisión» (V16); «Datos excluidos del registro» (V05) conserva F04 I. F10, F12, F13, F09 y F11 son flujos nuevos: la aprobación y las credenciales de plan y de aplicación no tenían un flujo que dijera cómo viajan, el estado y el estado real no estaban modelados y la lectura del plan al aplicar tampoco.

### Flujos sin análisis STRIDE

Ninguno. Los trece flujos llevan análisis STRIDE. F13 se declaró «sin análisis» en la primera versión; la revisión v1 observó que recupera el plan, que el patrón trata como dato sensible, y pasó a llevar filas I (V07) y T (V02).

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Repositorio IaC → Runner de plan y gate | Pull request y plan JSON | commit, plan_digest, resource, public_access | 🔒 interno | El gate evalúa el plan y la política; el revisor comprueba versión y alcance; el job de plan corre con una identidad de solo lectura y el estado está protegido. |
| F05 | Runner de plan y gate → Plan versionado | Artefacto de plan | plan, digest | 🔒 confidencial | Se aplica solo el plan aprobado; el artefacto se guarda cifrado y se calcula su digest. |
| F06 | Runner de plan y gate → Política sobre el plan | Evaluación de política | plan, reglas | 🔒 confidencial | Un plan que viola la política se bloquea; si la política falla o un atributo de exposición es desconocido, no pasa solo. |
| F07 | Plan versionado → Revisión del plan | Solicitud de revisión | plan, cambios | 🔒 interno | El autor no aprueba. |
| F10 | Revisión del plan → Runner de plan y gate | Aprobación registrada en el sistema de revisión | approval_id, plan_digest, approver_ref, decision | 🔒 identidad | La aprobación queda ligada al digest del plan revisado, sirve una vez y vence. |
| F12 | Identidad de planificación → Runner de plan y gate | Credencial de solo lectura | rol de planificación | 🔒 confidencial | La credencial de planificación solo permite leer. |
| F08 | Identidad de aplicación → Runner de plan y gate | Credencial corta | rol de aplicación | 🔒 confidencial | Distinta a la identidad de planificación; se emite solo con una aprobación válida y vence en minutos. |
| F09 | Runner de plan y gate → Estado remoto | API del almacenamiento de estado | state_ref, lock_id, serial | 🔒 confidencial | El estado se guarda cifrado y solo se escribe con el bloqueo tomado; el bloqueo solo lo libera su titular o una persona con ticket. |
| F13 | Plan versionado → Runner de plan y gate | Artefacto de plan | plan, digest | 🔒 confidencial | El runner recalcula el digest del plan recuperado y lo compara con el aprobado. |
| F02 | Runner de plan y gate → Proveedor cloud | API de aplicación con identidad acotada | plan_digest, change_ref, environment | 🔒 confidencial | El runner aplica el plan aprobado, verifica los cambios y el drift posterior. |
| F11 | Proveedor cloud → Runner de plan y gate | API de lectura del proveedor con identidad de planificación | resource_id, atributos de exposición | 🔒 interno | El runner compara el estado real con lo declarado tras aplicar y de forma periódica. |
| F03 | Runner de plan y gate → Repositorio IaC | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Runner de plan y gate → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, plan_digest, approval_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"commit": "abc123", "plan_digest": "sha256:<redacted>", "resource": "bucket-lab", "public_access": false, "change_ref": "CH-01", "approval_ref": "ap-1", "correlation_id": "c-1"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Estado cifrado y bloqueado | `cifrado y con bloqueo` | Estado remoto | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-28: proteger la confidencialidad y la integridad de la información en reposo que defina la organización. Cobertura parcial: no habla de archivos de estado de IaC ni de bloqueo; que el estado cuente como información a proteger es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema según las políticas de control de acceso aplicables (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP CI/CD Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/CI_CD_Security_Cheat_Sheet.html) · Secretos: deben cifrarse con estándares aceptados mientras están en reposo en un sistema de archivos, una bóveda o un almacén similar, y no deben quedar en claro ni impresos ni registrados por su uso en el pipeline. Cobertura parcial: no habla de archivos de estado ni de bloqueo (contrastada con el texto de la hoja leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Aplicación del mismo plan | `mismo digest` | Runner de plan y gate | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: revisar los cambios propuestos sujetos a control de configuración, aprobarlos o rechazarlos considerando su impacto en seguridad y privacidad, implementar los cambios aprobados y conservar el registro de las decisiones. Cobertura parcial: no habla de planes ni de digest; que se aplique exactamente lo aprobado es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-5: definir, documentar, aprobar y hacer cumplir las restricciones de acceso físico y lógico asociadas a los cambios del sistema (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Identidad de aplicación restringida | `separada y acotada` | Proveedor cloud | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el principio de mínimo privilegio: permitir solo los accesos autorizados que las personas, o los procesos que actúan en su nombre, necesitan para sus tareas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: identificar y documentar las funciones que deben separarse y definir las autorizaciones de acceso que respalden esa separación. Cobertura parcial: no dice qué funciones separar en un pipeline de IaC; separar plan, aprobación y aplicación es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP CI/CD Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/CI_CD_Security_Cheat_Sheet.html) · Mínimo privilegio: las identidades del pipeline reciben solo los permisos mínimos para su tarea y se debería adoptar una mentalidad de denegar por defecto; las credenciales de un servicio de nube solo pueden hacer las operaciones sobre los recursos que la tarea requiere, y el reparto de credenciales debería reducirse al mínimo y no darse entre pipelines de sensibilidad o valor distinto. Cobertura parcial: no distingue la identidad de plan de la de aplicación (contrastada con el texto de la hoja leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Plan con política de exposición | `evaluación obligatoria` | Runner de plan y gate | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-6: establecer y documentar parámetros de configuración en el modo más restrictivo compatible con los requisitos operativos, implementarlos, aprobar las desviaciones y vigilar y controlar los cambios de esos parámetros (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-4: analizar los cambios del sistema para determinar su impacto en seguridad y privacidad antes de implementarlos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-11: exigir al desarrollador, en todas las etapas posteriores al diseño, un plan de evaluación continua de controles, pruebas con evidencia de su ejecución y la corrección de las fallas. Cobertura parcial: habla del desarrollador del sistema, no de evaluar un plan de infraestructura antes de aplicarlo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP CI/CD Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/CI_CD_Security_Cheat_Sheet.html) · Escaneo: incorporar al pipeline herramientas de análisis, entre ellas el escaneo de vulnerabilidades de IaC. Cobertura parcial: no fija reglas de exposición (contrastada con el texto de la hoja leído el 2026-12-23); [Open Policy Agent · Terraform](https://www.openpolicyagent.org/docs/terraform) · OPA permite escribir políticas que comprueban los cambios que Terraform va a hacer antes de hacerlos, sobre el plan en JSON; la página advierte que ciertos valores (los que se conocen solo al aplicar, los bloques dinámicos y los resultados de funciones) pueden no estar en el plan y que hay que confirmar que la información necesaria esté en el JSON antes de escribir la política. Cobertura parcial: ejemplifica reglas de radio de impacto y de seguridad, no de exposición pública; las reglas de exposición son criterio del patrón (contrastada con el texto de la página leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: asegurar que los registros de auditoría establezcan qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de las personas, sujetos u objetos asociados. Dice qué debe contener un registro, no qué excluir (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP CI/CD Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/CI_CD_Security_Cheat_Sheet.html) · Visibilidad: decidir con cuidado qué contenido se registra y no registrar nunca contraseñas en claro, tokens de autenticación, claves de API ni secretos similares (contrastada con el texto de la hoja leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Identidad de planificación de solo lectura | `solo lectura` | Runner de plan y gate | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el principio de mínimo privilegio: permitir solo los accesos autorizados que las personas, o los procesos que actúan en su nombre, necesitan para sus tareas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP CI/CD Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/CI_CD_Security_Cheat_Sheet.html) · Mínimo privilegio: las identidades del pipeline reciben solo los permisos mínimos para su tarea y se debería adoptar una mentalidad de denegar por defecto; las credenciales de un servicio de nube solo pueden hacer las operaciones sobre los recursos que la tarea requiere, y el reparto de credenciales debería reducirse al mínimo y no darse entre pipelines de sensibilidad o valor distinto. Cobertura parcial: no distingue la identidad de plan de la de aplicación (contrastada con el texto de la hoja leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Plan guardado como artefacto sensible | `cifrado y con acceso restringido` | Runner de plan y gate | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-28: proteger la confidencialidad y la integridad de la información en reposo que defina la organización. Cobertura parcial: no habla de archivos de estado de IaC ni de bloqueo; que el estado cuente como información a proteger es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5(7): asegurar que no haya autenticadores estáticos sin cifrar embebidos en aplicaciones ni en otras formas de almacenamiento estático. Cobertura parcial: no menciona planes de IaC; tratar el plan guardado como almacenamiento estático que puede contener secretos es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP CI/CD Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/CI_CD_Security_Cheat_Sheet.html) · Secretos fuera de los artefactos: deben quitarse de artefactos como imágenes de contenedor y binarios compilados. Cobertura parcial: no menciona planes de IaC (contrastada con el texto de la hoja leído el 2026-12-23) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Aprobador distinto del autor | `otra persona` | Revisión del plan | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: identificar y documentar las funciones que deben separarse y definir las autorizaciones de acceso que respalden esa separación. Cobertura parcial: no dice qué funciones separar en un pipeline de IaC; separar plan, aprobación y aplicación es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: revisar los cambios propuestos sujetos a control de configuración, aprobarlos o rechazarlos considerando su impacto en seguridad y privacidad, implementar los cambios aprobados y conservar el registro de las decisiones. Cobertura parcial: no habla de planes ni de digest; que se aplique exactamente lo aprobado es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP CI/CD Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/CI_CD_Security_Cheat_Sheet.html) · Revisión: exigir que las solicitudes de cambio se revisen antes de fusionarse sin que ese paso se pueda omitir, y exigir aprobación manual y revisión antes de desplegar a producción. Cobertura parcial: no dice que quien aprueba sea distinto del autor ni cómo se liga la aprobación a un plan (contrastada con el texto de la hoja leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Aprobación ligada al plan y de un solo uso | `digest, un uso y 3600 s (laboratorio)` | Revisión del plan | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: revisar los cambios propuestos sujetos a control de configuración, aprobarlos o rechazarlos considerando su impacto en seguridad y privacidad, implementar los cambios aprobados y conservar el registro de las decisiones. Cobertura parcial: no habla de planes ni de digest; que se aplique exactamente lo aprobado es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-5: definir, documentar, aprobar y hacer cumplir las restricciones de acceso físico y lógico asociadas a los cambios del sistema (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Gate que falla cerrado | `denegar` | Runner de plan y gate | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-6: establecer y documentar parámetros de configuración en el modo más restrictivo compatible con los requisitos operativos, implementarlos, aprobar las desviaciones y vigilar y controlar los cambios de esos parámetros (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [Open Policy Agent · Terraform](https://www.openpolicyagent.org/docs/terraform) · OPA permite escribir políticas que comprueban los cambios que Terraform va a hacer antes de hacerlos, sobre el plan en JSON; la página advierte que ciertos valores (los que se conocen solo al aplicar, los bloques dinámicos y los resultados de funciones) pueden no estar en el plan y que hay que confirmar que la información necesaria esté en el JSON antes de escribir la política. Cobertura parcial: no dice qué hacer con esos valores; denegar es criterio del patrón (contrastada con el texto de la página leído el 2026-12-23); [OWASP CI/CD Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/CI_CD_Security_Cheat_Sheet.html) · Mínimo privilegio: las identidades del pipeline reciben solo los permisos mínimos para su tarea y se debería adoptar una mentalidad de denegar por defecto; las credenciales de un servicio de nube solo pueden hacer las operaciones sobre los recursos que la tarea requiere, y el reparto de credenciales debería reducirse al mínimo y no darse entre pipelines de sensibilidad o valor distinto. Cobertura parcial: no distingue la identidad de plan de la de aplicación (contrastada con el texto de la hoja leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Credencial de aplicación solo tras aprobación | `tras la aprobación` | Identidad de aplicación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: identificar y documentar las funciones que deben separarse y definir las autorizaciones de acceso que respalden esa separación. Cobertura parcial: no dice qué funciones separar en un pipeline de IaC; separar plan, aprobación y aplicación es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP CI/CD Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/CI_CD_Security_Cheat_Sheet.html) · Credenciales de despliegue: separar el permiso de intercambiar un token del permiso de acceder a secretos concretos, y limitar las cuentas del pipeline a los secretos o destinos de despliegue de la etapa activa. Cobertura parcial: no menciona una aprobación humana previa; exigirla es criterio del patrón (contrastada con el texto de la hoja leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
| Credencial de aplicación de corta duración | `900 s (laboratorio)` | Identidad de aplicación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5: gestionar los autenticadores, con procedimientos para revocarlos y para cambiarlos o refrescarlos con la periodicidad que defina la organización o cuando ocurran los eventos que esta defina. Cobertura parcial: no fija una duración; 900 s es hipótesis de laboratorio (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP CI/CD Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/CI_CD_Security_Cheat_Sheet.html) · Credenciales efímeras: preferir credenciales dinámicas con vigencia corta a las de despliegue de larga vida; detener un runner no revoca lo ya emitido, que vence por su TTL. Cobertura parcial: no fija una duración (contrastada con el texto de la hoja leído el 2026-12-23) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Liberación del bloqueo auditada | `auditada` | Estado remoto | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-5: definir, documentar, aprobar y hacer cumplir las restricciones de acceso físico y lógico asociadas a los cambios del sistema (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-5(1): hacer cumplir las restricciones de acceso con los mecanismos que defina la organización y generar automáticamente registros de auditoría de las acciones de cumplimiento. Cobertura parcial: habla de restricciones de acceso para cambios, no de liberar el bloqueo de un estado (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V13 |
| Detección de drift tras aplicar | `tras cada aplicación y cada 24 h (laboratorio)` | Runner de plan y gate | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3(7): revisar los cambios del sistema con la periodicidad o ante las circunstancias que defina la organización para determinar si ocurrieron cambios no autorizados. Cobertura parcial: no fija la periodicidad; 24 h es hipótesis de laboratorio (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-6: establecer y documentar parámetros de configuración en el modo más restrictivo compatible con los requisitos operativos, implementarlos, aprobar las desviaciones y vigilar y controlar los cambios de esos parámetros (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V14 |
| Salida del plan al repositorio redactada | `resumen sin valores sensibles` | Runner de plan y gate | [OWASP CI/CD Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/CI_CD_Security_Cheat_Sheet.html) · Secretos en la salida: no deben imprimirse en la consola ni registrarse ni quedar en el historial de comandos (contrastada con el texto de la hoja leído el 2026-12-23); [OWASP CI/CD Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/CI_CD_Security_Cheat_Sheet.html) · Visibilidad: decidir con cuidado qué contenido se registra y no registrar nunca contraseñas en claro, tokens de autenticación, claves de API ni secretos similares (contrastada con el texto de la hoja leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V15 |
| Campos del evento de decisión | `ocho campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: asegurar que los registros de auditoría establezcan qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de las personas, sujetos u objetos asociados. Dice qué debe contener un registro, no qué excluir (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-10: aportar evidencia irrefutable de que una persona, o un proceso que actúa en su nombre, realizó las acciones que defina la organización. Cobertura parcial: no define campos; que el evento enlace el digest del plan y la aprobación es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V16 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Estado cifrado y bloqueado | SC-28 pide proteger la confidencialidad y la integridad de la información en reposo que defina la organización y AC-3 hacer cumplir las autorizaciones; ninguno habla de archivos de estado ni de bloqueo. La hoja de CI/CD pide cifrar los secretos en reposo y no dejarlos en claro por su uso en el pipeline. Que el estado cuente como información a proteger y que haya bloqueo es criterio del patrón |
| Aplicación del mismo plan | **Parcial.** CM-3 pide aprobar los cambios y luego implementar los aprobados; CM-5 restringir el acceso para cambiar. Ninguno habla de planes ni de digest: que se recalcule y compare al aplicar es criterio del patrón |
| Identidad de aplicación restringida | AC-6 pide mínimo privilegio para procesos que actúan en nombre de usuarios, AC-5 separar funciones y la hoja de CI/CD que las credenciales de nube solo hagan las operaciones sobre los recursos que la tarea requiere. Ninguno define «una identidad por cambio» |
| Plan con política de exposición | **Parcial.** CM-6 pide la configuración más restrictiva compatible con la operación, CM-4 analizar el impacto antes de implementar y la hoja de CI/CD incluir el escaneo de IaC en el pipeline; SA-11 habla del desarrollador del sistema. La página de OPA muestra políticas sobre el plan en JSON con ejemplos de radio de impacto, no de exposición pública: las reglas de exposición son criterio del patrón |
| Datos excluidos del registro | AU-3 dice qué debe contener un registro, no qué excluir. La hoja de CI/CD pide no registrar nunca contraseñas en claro, tokens de autenticación ni claves de API. Uso de la hoja sujeto a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md) |
| Identidad de planificación de solo lectura | **Parcial.** AC-6 y la hoja de CI/CD piden mínimo privilegio para las identidades del pipeline; ninguna distingue la identidad de planificar de la de aplicar. Que el job de plan solo lea es criterio del patrón |
| Plan guardado como artefacto sensible | **Hipótesis (premisa).** **Parcial.** SC-28 (información en reposo), IA-5(7) (autenticadores estáticos sin cifrar en almacenamiento estático) y la hoja de CI/CD (secretos fuera de los artefactos) no mencionan planes de IaC. Que el plan guardado pueda contener valores sensibles en claro se tomó de la documentación de Terraform, fuente no registrada (ver «Riesgo residual y límites») |
| Aprobador distinto del autor | **Parcial.** AC-5 pide separar funciones, CM-3 aprobar o rechazar los cambios y la hoja de CI/CD exigir la revisión de las solicitudes de cambio sin poder omitirla. Ninguno dice que quien aprueba sea otra persona que el autor: es criterio del patrón |
| Aprobación ligada al plan y de un solo uso | **Hipótesis (valor).** **Parcial.** CM-3 y CM-5 piden aprobar y restringir los cambios; no dicen cómo se liga la aprobación a un plan concreto. El digest, el uso único y los 3600 s son criterio y hipótesis de laboratorio |
| Gate que falla cerrado | **Parcial.** La página de OPA advierte que ciertos valores pueden no estar en el plan al planificar y que hay que confirmarlo antes de escribir la política; no dice qué hacer con ellos. CM-6 y la hoja de CI/CD (que recomienda denegar por defecto) apuntan a lo restrictivo; denegar ante un error o un valor desconocido es criterio del patrón |
| Credencial de aplicación solo tras aprobación | **Parcial.** AC-5 pide separar funciones y la hoja de CI/CD separar el permiso de intercambiar un token del de acceder a secretos y limitar las cuentas a la etapa activa. Ninguno exige una aprobación humana previa a la emisión: es criterio del patrón |
| Credencial de aplicación de corta duración | **Hipótesis (valor).** **Parcial.** IA-5 pide cambiar o refrescar los autenticadores con la periodicidad que defina la organización y la hoja de CI/CD preferir credenciales efímeras a las de larga vida, y advierte que detener un runner no revoca lo emitido. Ninguno fija una duración: 900 s es hipótesis de laboratorio |
| Liberación del bloqueo auditada | **Parcial.** CM-5 pide restricciones de acceso para los cambios y CM-5(1) generar registros de auditoría de su cumplimiento; no hablan del bloqueo de un estado. Que solo el titular o una persona con ticket lo libere es criterio del patrón |
| Detección de drift tras aplicar | **Hipótesis (valor).** **Parcial.** CM-3(7) pide revisar los cambios del sistema para detectar los no autorizados y CM-6 vigilar los cambios de configuración; ninguno fija la periodicidad. 24 h es hipótesis de laboratorio |
| Salida del plan al repositorio redactada | **Parcial.** La hoja de CI/CD pide que los secretos no se impriman ni se registren y no registrar contraseñas, tokens ni claves de API; habla de la consola y de los registros, no de los comentarios de una solicitud de cambio. Es el único parámetro que depende solo de la hoja, sujeta a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md) |
| Campos del evento de decisión | AU-3 pide qué, cuándo, dónde, fuente, resultado e identidad y AU-10 evidencia de que alguien realizó una acción; no nombran el digest del plan ni la referencia a la aprobación. Los ocho campos son criterio del patrón |

Un parámetro queda como hipótesis declarada por su premisa: «Plan guardado como artefacto sensible». Que el plan guardado contenga valores sensibles en claro viene de la documentación de Terraform, fuente no registrada en `sources.json`; SC-28, IA-5(7) y la hoja de CI/CD respaldan el tratamiento, no la premisa. Además, los tres parámetros con valor numérico de laboratorio (aprobación de 3600 s, credencial de 900 s y drift cada 24 h) son `hipotesis`, con el mismo criterio que Contenedores, Cloud Security Posture y Landing Zones; las cláusulas se conservan porque respaldan la parte cualitativa. Once de los 16 parámetros citan la hoja de CI/CD de OWASP, cuyo uso como fuente sigue abierto en ADR-009.


### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Estado cifrado y bloqueado | `cifrado y con bloqueo` | el estado se guarda cifrado, con acceso mínimo y bloqueo contra aplicaciones concurrentes | El estado filtra secretos o se corrompe por cambios simultáneos. | El bloqueo puede dejar un cambio atascado; se prevé liberación auditada. | V01 |
| Aplicación del mismo plan | `mismo digest` | solo se aplica el plan cuyo digest fue aprobado; el digest del plan guardado se recalcula al aplicar | Se aplica algo distinto de lo revisado. | Cambios menores obligan a repetir la revisión. | V02 |
| Identidad de aplicación restringida | `separada y acotada` | la identidad que aplica es distinta de la de quien propone y solo tiene lo necesario para ese cambio | Un cambio comprometido controla toda la cuenta. | Permisos muy ajustados requieren mantenimiento por proyecto. | V03 |
| Plan con política de exposición | `evaluación obligatoria` | el plan se evalúa con políticas que bloquean exposición pública no autorizada | Un cambio inocuo expone recursos. | Políticas muy generales producen falsos positivos. | V04 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
| Identidad de planificación de solo lectura | `solo lectura` | el job que calcula el plan, que ejecuta código de una solicitud de cambio, usa una identidad que solo lee y no puede crear, modificar ni borrar | Una solicitud de cambio maliciosa ejecuta código con permisos de escritura antes de cualquier revisión. | Algunos recursos exigen permisos de lectura amplios para planificar; hay que mantenerlos por servicio y un plan puede fallar si falta alguno. | V06 |
| Plan guardado como artefacto sensible | `cifrado y con acceso restringido` | el plan guardado se cifra, solo lo leen el revisor y el runner de aplicación, y lo que ve el repositorio es un resumen | Cualquiera con acceso al artefacto del pipeline lee los valores sensibles que el plan contiene en claro. | Menos personas pueden leer el plan completo; se compensa con un resumen sin valores sensibles para la revisión. | V07 |
| Aprobador distinto del autor | `otra persona` | quien aprueba el plan no es quien propuso el cambio | El autor aprueba su propio cambio y nadie lo revisa de forma independiente. | Un equipo pequeño sin segundo revisor retrasa los cambios urgentes; se prevé un revisor de guardia, no una excepción silenciosa. | V08 |
| Aprobación ligada al plan y de un solo uso | `digest, un uso y 3600 s (laboratorio)` | la aprobación guarda el digest del plan revisado, sirve para una sola aplicación y vence | Una aprobación se reutiliza para otro plan o después de que la infraestructura cambió. | Un vencimiento corto obliga a repetir la aprobación si la ventana de cambio se retrasa. | V09 |
| Gate que falla cerrado | `denegar` | si la política no responde, o si un atributo de exposición es desconocido al planificar, el plan no pasa solo | Una política caída o un valor que se conoce solo al aplicar deja pasar un plan sin evaluar. | Los valores desconocidos al planificar son frecuentes y generan trabajo de revisión manual. | V10 |
| Credencial de aplicación solo tras aprobación | `tras la aprobación` | la credencial de aplicación solo se emite cuando existe una aprobación válida para ese plan; el job de plan no puede pedirla | El código de una solicitud de cambio obtiene la credencial de aplicación sin que nadie haya revisado el plan. | Una caída del emisor o del sistema de aprobación detiene las aplicaciones, incluso las urgentes. | V11 |
| Credencial de aplicación de corta duración | `900 s (laboratorio)` | la credencial de aplicación vence en minutos y cubre solo ese cambio | Una credencial de larga vida que se filtra permite aplicar cambios mucho después. | Una aplicación larga puede superar la vigencia y fallar a medias; hay que renovarla o dividir el cambio. | V12 |
| Liberación del bloqueo auditada | `auditada` | solo quien tiene el bloqueo, o una persona con ticket y registro, lo libera | Una liberación forzada permite dos escrituras simultáneas del estado y deja sin rastro quién lo hizo. | Un bloqueo atascado retrasa los cambios hasta que alguien con autoridad lo libere. | V13 |
| Detección de drift tras aplicar | `tras cada aplicación y cada 24 h (laboratorio)` | tras aplicar y de forma periódica se compara el estado real con lo declarado y se alerta de las diferencias | Un cambio manual fuera del flujo pasa inadvertido y el siguiente plan lo deshace o lo oculta. | Comparar con mucha frecuencia consume cuota de la API del proveedor y produce alertas por cambios legítimos de plataforma. | V14 |
| Salida del plan al repositorio redactada | `resumen sin valores sensibles` | el repositorio recibe recursos y acciones, la regla que bloqueó el plan y el correlation_id; no los valores sensibles del plan | El comentario de la solicitud de cambio muestra secretos a quien puede leerla. | Quien propone el cambio ve menos detalle; se compensa con el resumen de recursos y la regla que lo bloqueó. | V15 |
| Campos del evento de decisión | `ocho campos` | cada decisión deja timestamp, correlation_id, subject_ref, decision, reason_code, policy_version, plan_digest y approval_ref | No se puede reconstruir qué plan se aprobó, quién lo aprobó y cuál fue la decisión. | Más campos exigen más cuidado para no registrar datos sensibles; los ocho son referencias, no contenido. | V16 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Runner de plan y gate | [Parámetros del componente](config.yaml) | [Aplicación del mismo plan](Validacion.md#v02)<br>[Plan con política de exposición](Validacion.md#v04)<br>[Identidad de planificación de solo lectura](Validacion.md#v06)<br>[Plan guardado como artefacto sensible](Validacion.md#v07)<br>[Gate que falla cerrado](Validacion.md#v10)<br>[Detección de drift tras aplicar](Validacion.md#v14)<br>[Salida del plan al repositorio redactada](Validacion.md#v15) |
| Estado remoto | [Parámetros del componente](config.yaml) | [Estado cifrado y bloqueado](Validacion.md#v01)<br>[Liberación del bloqueo auditada](Validacion.md#v13) |
| Proveedor cloud | [Parámetros del componente](config.yaml) | [Identidad de aplicación restringida](Validacion.md#v03) |
| Revisión del plan | [Parámetros del componente](config.yaml) | [Aprobador distinto del autor](Validacion.md#v08)<br>[Aprobación ligada al plan y de un solo uso](Validacion.md#v09) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v05)<br>[Campos del evento de decisión](Validacion.md#v16) |
| Identidad de aplicación | [Parámetros del componente](config.yaml) | [Credencial de aplicación solo tras aprobación](Validacion.md#v11)<br>[Credencial de aplicación de corta duración](Validacion.md#v12) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado. El script define 41 verificaciones (21 reglas, 16 de parámetro a caso y 4 de coherencia); se prevé que cada copia con un valor relajado, una por regla, haga fallar una regla. |
| [`pruebas/test_iac_simulado.py`](pruebas/test_iac_simulado.py) | Escrito a mano, no generado. Levanta un runner, un almacén de estado y un proveedor cloud simulados en 127.0.0.1 que leen `config.yaml`; el plan, los recursos, las aprobaciones y las credenciales son inventados, el «cifrado» no tiene valor criptográfico y el reloj es un número de segundos que la prueba mueve. Comprueba por HTTP el criterio de V01 a V16; cada prueba exige que las variantes defectuosas (estado sin cifrar o sin bloqueo, plan sin comparar el digest, identidad de aplicación de administrador, gate opcional o abierto, registro con tokens o credenciales, identidad de plan igual a la de aplicación, plan en claro, autoaprobación, aprobación no ligada, reutilizable o sin vencimiento, credencial emitida sin aprobación o de larga vida, bloqueo liberado sin ticket, drift sin detectar, respuesta con el plan completo, evento sin campos) incumplan el criterio. | Propuesto, sintético, no ejecutado. El script define 42 verificaciones: el conjunto conforme (16), 25 variantes defectuosas, cada una de las cuales debe incumplir el criterio, y la comprobación de que los servicios escuchan solo en 127.0.0.1. No hay Terraform ni OpenTofu, ni motor de política, ni nube reales. |

Casos que siguen en parte manuales contra un entorno real (modo «Parcial»): el plan y la aplicación de la herramienta de IaC real y el motor de política real con sus reglas de exposición (V02, V04 y V10), el almacén real de estado y de artefactos (V01, V07 y V13), el sistema de revisión real (V08 y V09), el emisor real de credenciales y la nube real (V03, V06, V11 y V12), la detección de drift real (V14) y el almacén real del registro (V05, V15 y V16). No se ejecutó nada contra un entorno real.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_iac_simulado.py -v   # offline, simulador en 127.0.0.1
```

## Operación y escenarios de fallo

- Estado bloqueado: liberación auditada, solo por el titular o con ticket (V13).
- Drift detectado: revisión del cambio manual y reconciliación (V14).
- Plan rechazado: corregir el código, no omitir el gate (V04).
- Política caída o atributo desconocido: el plan no pasa solo; se revisa a mano o se corrige la regla (V10).
- Aprobación vencida o usada: se pide una nueva sobre el plan vigente (V09).
- Aplicación a medias: no hay vuelta atrás automática; el drift tras aplicar informa lo que no coincide (V14) y se aplica de nuevo o se corrige a mano.
- Emisor de credenciales o sistema de aprobación caído: no se aplica; las aplicaciones urgentes siguen el mismo camino con un revisor de guardia (V08 y V11).

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; la hoja CI/CD Security de OWASP y la página de Terraform de Open Policy Agent se leyeron el 2026-12-23. OWASP API Security no aplica a este patrón, que no es una API. El uso del OWASP Cheat Sheet Series como fuente sigue abierto en [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md).
- **Documentación de Terraform (fuente no registrada):** el contexto del patrón se apoya en lo que la documentación pública de Terraform dice sobre el plan guardado (su contenido incluye en claro los valores sensibles aunque la consola los oculte; pasarlo a la aplicación se toma como aprobación; se recomienda un solo plan pendiente a la vez; las credenciales del plan y de la aplicación deben pertenecer a la misma cuenta; una aplicación fallida no se revierte sola). La fuente no está en `sources.json`, no respalda ningún parámetro y se propone en las notas de la ola; el patrón no depende de una herramienta concreta.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables. 3600 s de vigencia de la aprobación, 900 s de la credencial y 24 h de comparación del drift no tienen cláusula.
- **Identidad de aplicación:** el patrón supone que el emisor de credenciales y el sistema de revisión autentican bien a las personas y a los runners. Cómo se federan esas identidades es de 04. Identidades y Accesos y no se modela aquí.
- **Seguridad del pipeline:** el aislamiento del runner, las ramas protegidas, la firma de commits y la integridad de los proveedores y módulos que el plan descarga son de 07. Seguridad de Producto (pipeline). Este patrón supone un runner que no comparte secretos entre jobs y limita el daño de un job comprometido con la identidad de solo lectura.
- **Módulos y proveedores de terceros:** OSA SP-011 lista el ataque a la cadena de suministro por módulos de IaC (T-CC-005); este patrón no lo modela.
- **Aprobación humana:** no se modela la fatiga de revisión ni un aprobador comprometido; el resumen que ve la persona lo arma el runner, y su calidad no se parametriza.
- **Integridad del registro:** el patrón excluye datos sensibles y fija campos, pero no parametriza que el registro sea de solo agregado; no se cita AU-9 ni se inventa una amenaza sobre eso.
- **Reglas de política:** que las reglas de exposición sean completas y correctas no se parametriza; solo se prueba que el gate se aplique y falle cerrado.
- **Consistencia de cuentas:** que la identidad de planificación y la de aplicación apunten a la misma cuenta del proveedor no se parametriza ni se prueba.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo y los casos son de revisión de proceso y de evidencia.
- **Parámetros compartidos con otros patrones:** «Datos excluidos del registro» y «Campos del evento de decisión» se repiten, con valores parecidos, en patrones de otros dominios; aquí cada uno tiene su amenaza, su flujo y su caso, pero no deben leerse como profundidad propia del patrón mientras el uso de las hojas de OWASP siga abierto.
- **`Baseline.md` y `contrato.json`:** son el material original; `contrato.json` numera sus flujos y pruebas con otro criterio que `arquitectura.json` y `casos.json`. No se alinearon para no romper sus enlaces e IDs.

## Adopción

1. Activar el plan en el pipeline, con una identidad de solo lectura y guardándolo cifrado con su digest.
2. Evaluar el plan con políticas de exposición que fallen cerradas.
3. Exigir una aprobación de otra persona, ligada al digest, de un solo uso y con vencimiento.
4. Proteger el estado: cifrado, bloqueo y liberación auditada.
5. Separar la identidad de aplicación: emitida tras la aprobación, acotada al cambio y de vigencia corta.
6. Comparar el estado real con lo declarado tras aplicar y de forma periódica.
7. Definir la salida al repositorio y los ocho campos del evento de decisión.
8. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-3, AC-5, AC-6, AU-3, AU-10, CM-3, CM-3(7), CM-4, CM-5, CM-5(1), CM-6, IA-5, IA-5(7), SA-11 y SC-28. Texto y guía contrastados con el catálogo OSCAL 5.2.0.
- [OWASP CI/CD Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/CI_CD_Security_Cheat_Sheet.html): secretos, mínimo privilegio, credenciales efímeras, revisión y visibilidad, leída el 2026-12-23. Uso sujeto a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md).
- [Open Policy Agent, Terraform](https://www.openpolicyagent.org/docs/terraform): políticas sobre el plan en JSON y sus límites con los valores desconocidos al planificar, leída el 2026-12-23.
- [OSA SP-011 Cloud Computing Pattern](../../../../osa/patterns/sp-011.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-011/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)) y [OSA SP-028 Secure DevOps Pipeline](../../../../osa/patterns/sp-028.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-028/)): las tarjetas listan amenazas con sus controles NIST, sin cláusulas. Correspondencia: T-CC-001 (configuración errónea de recursos, almacenamiento público; CM-02, CM-04, CA-07, CM-03) y T-DSO-010 (despliegue sin verificar el gate de seguridad; CM-04, AC-05, CA-02, AU-02) con «Plan con política de exposición» (V04) y «Gate que falla cerrado» (V10); T-DSO-003 (envenenamiento del pipeline; CM-03, AC-03, AC-05, AU-02) con «Identidad de planificación de solo lectura» (V06) y «Aprobador distinto del autor» (V08); T-DSO-006 (código no autorizado por una solicitud de cambio; AC-03, AC-05, CM-03, SA-11) con «Aprobador distinto del autor» (V08); T-DSO-005 (escalada de privilegios por cuentas de servicio del CI/CD; AC-06, AC-02, IA-05, AU-02) y T-CC-002 (compromiso de credenciales y acceso al plano de gestión; IA-02, IA-05, AC-02, AC-03) con «Identidad de aplicación restringida» (V03), «Credencial de aplicación solo tras aprobación» (V11) y «Credencial de aplicación de corta duración» (V12); T-DSO-007 (drift respecto del estado declarado; CM-02, CM-06, CA-07, SA-10) con «Detección de drift tras aplicar» (V14); y T-DSO-002 (secretos en registros o artefactos; IA-05, SC-12, SC-28, AU-03) con «Estado cifrado y bloqueado» (V01), «Plan guardado como artefacto sensible» (V07), «Datos excluidos del registro» (V05) y «Salida del plan al repositorio redactada» (V15). Todas en parte. Ninguna de las amenazas leídas en esas tarjetas corresponde a «Aplicación del mismo plan» (V02), «Aprobación ligada al plan y de un solo uso» (V09), «Liberación del bloqueo auditada» (V13) ni «Campos del evento de decisión» (V16). T-CC-005 (cadena de suministro por módulos de IaC) y T-DSO-012 (alteración de la evidencia) no se modelan. Correspondencias orientativas.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces citados en este apartado se leyeron el 2026-12-23. Current/Target/GAP corporativos no establecidos.
