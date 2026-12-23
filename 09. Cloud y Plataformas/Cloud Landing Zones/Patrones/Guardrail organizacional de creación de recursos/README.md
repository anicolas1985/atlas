# Guardrail organizacional de creación de recursos

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Una política organizacional limita lo que se puede crear en las cuentas de trabajo, aunque el permiso individual lo permita.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-23, controles NIST SP 800-53 contrastados con el catálogo OSCAL 5.2.0, documentación de AWS Organizations leída en docs.aws.amazon.com (host no registrado en `sources.json`) y tarjeta OSA SP-011 leída por un agente (ola 4, tanda 3); sin revisión humana ni revisión independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Política de límites a nivel de organización, denegaciones explícitas contextuales y verificación del rechazo real |
| Proveedor de ejemplo | **Ejemplo: AWS Organizations.** La cuenta de administración fuera del alcance, el permiso exigido en cada nivel y los roles vinculados a servicio son propiedades de las SCP de AWS; los valores de `config.yaml` (`management_account`, `uncovered_documented`) y las cláusulas de AWS están atados a ese ejemplo. No se leyó la documentación de Azure ni de GCP, así que no se afirma que valgan allí. Decisión del usuario pendiente: dejar el patrón en AWS Organizations o separar lo específico de AWS |
| Cobertura de la ola 4 | Además del alcance original: cambio de la política con aprobación y registro, prueba previa en una unidad, entidades que el límite no alcanza, prueba periódica del rechazo, excepciones con alcance, responsable y vencimiento, aprobador distinto del solicitante, respuesta mínima, campos del evento de decisión y registro de solo adición |
| Fuera de alcance | Permisos individuales de cada cuenta, la operación de la cuenta de administración y de la federación de identidades (dominio 04), la política organizacional que define qué se prohíbe (dominio 01) y el registro de cambios de la organización (dominio 11) |

## Aplicabilidad

**Úsalo cuando:** los equipos tienen cuentas cloud con libertad para crear recursos y necesitas límites que no dependan de cada equipo.

**No lo uses (o adáptalo) cuando:** hay una sola cuenta y un equipo, con controles equivalentes a nivel de cuenta.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un equipo crea un recurso de almacenamiento público en una región no autorizada. Nada lo impedía: el rol del equipo tenía permiso de crear almacenamiento y no existía ningún límite superior. El hallazgo llegó semanas después, en una revisión.

**La idea.** Una política a nivel de organización fija el máximo de lo que cualquier cuenta miembro puede hacer (por ejemplo, regiones permitidas y servicios prohibidos). El permiso individual sigue siendo necesario, pero no basta: si la política deniega, la acción falla. Un cambio de la política o una excepción necesita la aprobación de otra persona, se prueba primero en una unidad y la excepción vence. La plataforma verifica con una prueba periódica que el rechazo ocurra de verdad, reconoce lo que el límite no alcanza y deja un evento de solo adición, sin credenciales.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. La organización define guardrails**

Políticas preventivas heredadas por todas las cuentas: regiones, servicios y configuraciones prohibidas.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORG["Organización y control de cuenta<br/>&nbsp;"]
  B["🛡️ Organización y control de cuenta<br/>política máxima y denegaciones"]
  SCP[/"🚧 Política preventiva<br/>guardrail"/]
 end
 B -->|"F05 · aplicar política preventiva"| SCP
 style ORG fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Organización y control de cuenta → Política preventiva | Política de organización | regla, alcance, version_ref | 🔒 interno | La política la asocia solo quien tiene la función de administrar la organización, con aprobación previa; se aplica primero a una unidad de prueba y la heredan las cuentas miembro. |

**2. El equipo crea recursos**

Una solicitud que viola el guardrail se deniega antes de crearse.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph PLA["Equipo de plataforma<br/>&nbsp;"]
  A["👤 Equipo de plataforma<br/>define límites"]
 end
 subgraph ORG["Organización y control de cuenta<br/>&nbsp;"]
  B["🛡️ Organización y control de cuenta<br/>política máxima y denegaciones"]
 end
 subgraph WRK["Cuenta de workload<br/>&nbsp;"]
  C[("⚙️ Cuenta de workload<br/>sujeta al límite")]
 end
 A -.->|"F01 · política y asignación 🔒"| B
 B -->|"F02 · acción y evento de auditoría"| C
 B -->|"F03 · resultado"| A
 style PLA fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style ORG fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style WRK fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#0891b2,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Equipo de plataforma → Organización y control de cuenta | API cloud autenticada | account_ref, action, region, principal | 🔒 identidad | La política limita los permisos máximos de las cuentas miembro; el permiso IAM sigue requiriendo autorización. |
| F02 | Organización y control de cuenta → Cuenta de workload | API cloud y evento de auditoría | action, decision, policy_ref | 🔒 interno | El servicio de auditoría registra el evento; la plataforma verifica que el rechazo ocurra de verdad. |
| F03 | Organización y control de cuenta → Equipo de plataforma | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Las excepciones son acotadas**

Una excepción tiene alcance, dueño y vencimiento y queda registrada.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph PLA["Equipo de plataforma<br/>&nbsp;"]
  A["👤 Equipo de plataforma<br/>define límites"]
 end
 subgraph ORG["Organización y control de cuenta<br/>&nbsp;"]
  B["🛡️ Organización y control de cuenta<br/>política máxima y denegaciones"]
  EXC[/"📝 Excepción con vencimiento"/]
  APR["👤 Segundo aprobador<br/>aprueba cambios y excepciones"]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 A -->|"F06 · solicitar excepción"| EXC
 B -.->|"F04 · decisión y correlación"| L
 APR -.->|"F07 · aprobar cambio o excepción 🔒"| B
 style PLA fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style ORG fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
 linkStyle 2 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Equipo de plataforma → Excepción con vencimiento | Solicitud de excepción | recurso, alcance, motivo, responsable, dias | 🔒 interno | La excepción se limita a una cuenta o unidad, tiene responsable y vence; la aprueba una persona distinta del solicitante (F07). |
| F04 | Organización y control de cuenta → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización; admite solo adición. |
| F07 | Segundo aprobador → Organización y control de cuenta | Aprobación en el plano de la organización, con la misma ruta de autenticación que cualquier sesión | approval_id, approver_ref, change_ref | 🔒 identidad | La organización exige un aprobador distinto del solicitante, con su propia sesión, y registra a ambos. |

_Zonas: 🟥 Zona no confiable · 🟨 Gobierno y decisión · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F07 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Equipo de plataforma<br/>define límites
 participant n_B as 🛡️ Organización y control de cuenta<br/>política máxima y denegaciones
 participant n_SCP as 🚧 Política preventiva<br/>guardrail
 participant n_EXC as 📝 Excepción con vencimiento
 participant n_APR as 👤 Segundo aprobador<br/>aprueba cambios y excepciones
 participant n_C as ⚙️ Cuenta de workload<br/>sujeta al límite
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_B,n_SCP: 1. La organización define guardrails
 n_B->>n_SCP: F05 · aplicar política preventiva
 end
 rect rgb(236,253,245)
 Note over n_A,n_C: 2. El equipo crea recursos
 n_A-->>n_B: F01 · política y asignación 🔒
 n_B->>n_C: F02 · acción y evento de auditoría
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_A,n_L: 3. Las excepciones son acotadas
 n_A->>n_EXC: F06 · solicitar excepción
 n_B-->>n_L: F04 · decisión y correlación
 n_APR-->>n_B: F07 · aprobar cambio o excepción 🔒
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una petición

El equipo de plataforma pide cambiar la política de la organización; la aprueba otra persona (F07), se prueba en una unidad de prueba y solo después se asocia a las unidades de trabajo o a la raíz (F05). Cuando el equipo de plataforma, con un rol de una cuenta miembro, intenta crear un recurso, su solicitud llega a la organización con el principal, la cuenta, la acción y la región (F01, el mismo flujo que lleva la política y su asignación), y la organización evalúa el límite además del permiso individual: si la región o el servicio están prohibidos, la acción se rechaza aunque el permiso la permita; la cuenta de administración, los roles vinculados a servicio y los principales de fuera de la organización quedan fuera del límite y su uso está documentado (F02). Una prueba de rechazo periódica comprueba que la política sigue denegando. El rechazo vuelve al origen solo con el identificador de correlación, la decisión y un código de motivo (F03). Una excepción se pide con alcance de una cuenta o unidad, responsable y vencimiento, y la aprueba otra persona (F06 y F07). El registro guarda cada decisión con nueve campos, sin credenciales ni tokens, y solo admite adición (F04).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Fijar el límite"]
  direction TB
  sp1[" "]:::sep
  c1_1["Alcance de la política en las cuentas miembro"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Denegar con contexto"]
  direction TB
  sp2[" "]:::sep
  c2_1["Denegaciones explícitas contextuales"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Cambiar con control"]
  direction TB
  sp3[" "]:::sep
  c3_1["Cambio de la política con aprobación y registro"]:::ctl
  c3_2["Cambio de la política probado en una unidad primero"]:::ctl
  c3_3["Aprobador distinto del solicitante"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
 end
 subgraph S4["4 · Acotar las excepciones"]
  direction TB
  sp4[" "]:::sep
  c4_1["Excepción con alcance, responsable y vencimiento"]:::ctl
  sp4 ~~~ c4_1
 end
 subgraph S5["5 · Reconocer y verificar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Cuenta de administración no cubierta"]:::ctl
  c5_2["Entidades que la política no alcanza, documentadas"]:::ctl
  c5_3["Verificación periódica del rechazo real"]:::ctl
  sp5 ~~~ c5_1 ~~~ c5_2 ~~~ c5_3
 end
 subgraph S6["6 · Registrar"]
  direction TB
  sp6[" "]:::sep
  c6_1["Respuesta mínima al origen"]:::ctl
  c6_2["Campos del evento de decisión"]:::ctl
  c6_3["Datos excluidos del registro"]:::ctl
  c6_4["Registro protegido contra modificación"]:::ctl
  sp6 ~~~ c6_1 ~~~ c6_2 ~~~ c6_3 ~~~ c6_4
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c6_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c6_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c6_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c6_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v13" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un permiso individual excede lo que la organización permite"]:::amen
  g1_2["Una denegación demasiado amplia bloquea operaciones legítimas"]:::amen
  g1_3["La política no se aplica a la cuenta de administración"]:::amen
  g1_4["La política parece aplicada pero no deniega"]:::amen
  g1_5["Una entidad que la política no alcanza parece cubierta"]:::amen
  g1_6["Alguien relaja o retira la política sin aprobación"]:::amen
  g1_7["Una política defectuosa llega a todas las cuentas a la vez"]:::amen
  g1_8["Una excepción sin vencimiento deja un hueco permanente"]:::amen
  g1_9["Quien pide un cambio o una excepción lo aprueba él mismo"]:::amen
  g1_10["La respuesta revela qué política denegó la acción"]:::amen
  g1_11["No se sabe qué se denegó, dónde y con qué política"]:::amen
  g1_12["El registro guarda credenciales o tokens"]:::amen
  g1_13["Quien relaja la política edita o borra los eventos"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; documentación de AWS Organizations leída en un host no registrado)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · CM-7"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · CM-3(2)"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · CM-5"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · CM-6"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · CA-7"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · AU-9"]:::fund
  g2_14["AWS Organizations · Service control policies (documentación del proveedor)"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Fijar el límite** — _¿Qué se puede hacer como máximo?_<br>Si falla: cuentas sin techo.
- **2 · Denegar con contexto** — _¿Qué se prohíbe?_<br>Si falla: límites amplios o ausentes.
- **3 · Cambiar con control** — _¿Quién cambia la política y cómo se prueba?_<br>Si falla: límite relajado sin aprobación o política defectuosa en todas las cuentas.
- **4 · Acotar las excepciones** — _¿Cuánto dura y qué alcanza una excepción?_<br>Si falla: hueco permanente en el límite.
- **5 · Reconocer y verificar** — _¿Qué queda fuera y sigue denegando?_<br>Si falla: falsa sensación de cobertura.
- **6 · Registrar** — _¿Qué se denegó y quién puede alterarlo?_<br>Si falla: sin trazabilidad o evidencia alterable.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Fijar el límite | Alcance de la política en las cuentas miembro | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Denegar con contexto | Denegaciones explícitas contextuales | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Cambiar con control | Cambio de la política con aprobación y registro | [Validacion.md#v05](Validacion.md#v05) |
|  | Cambio de la política probado en una unidad primero | [Validacion.md#v06](Validacion.md#v06) |
|  | Aprobador distinto del solicitante | [Validacion.md#v10](Validacion.md#v10) |
| 4 · Acotar las excepciones | Excepción con alcance, responsable y vencimiento | [Validacion.md#v09](Validacion.md#v09) |
| 5 · Reconocer y verificar | Cuenta de administración no cubierta | [Validacion.md#v03](Validacion.md#v03) |
|  | Entidades que la política no alcanza, documentadas | [Validacion.md#v07](Validacion.md#v07) |
|  | Verificación periódica del rechazo real | [Validacion.md#v08](Validacion.md#v08) |
| 6 · Registrar | Respuesta mínima al origen | [Validacion.md#v11](Validacion.md#v11) |
|  | Campos del evento de decisión | [Validacion.md#v12](Validacion.md#v12) |
|  | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
|  | Registro protegido contra modificación | [Validacion.md#v13](Validacion.md#v13) |

**Riesgos cubiertos:** [Un permiso individual excede lo que la organización permite](Validacion.md#v01) · [Una denegación demasiado amplia bloquea operaciones legítimas](Validacion.md#v02) · [La política no se aplica a la cuenta de administración](Validacion.md#v03) · [La política parece aplicada pero no deniega](Validacion.md#v08) · [Una entidad que la política no alcanza parece cubierta](Validacion.md#v07) · [Alguien relaja o retira la política sin aprobación](Validacion.md#v05) · [Una política defectuosa llega a todas las cuentas a la vez](Validacion.md#v06) · [Una excepción sin vencimiento deja un hueco permanente](Validacion.md#v09) · [Quien pide un cambio o una excepción lo aprueba él mismo](Validacion.md#v10) · [La respuesta revela qué política denegó la acción](Validacion.md#v11) · [No se sabe qué se denegó, dónde y con qué política](Validacion.md#v12) · [El registro guarda credenciales o tokens](Validacion.md#v04) · [Quien relaja la política edita o borra los eventos](Validacion.md#v13)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; documentación de AWS Organizations leída en un host no registrado):** [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3(2)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9](README.md#estándares-y-fundamentos-técnicos) · [AWS Organizations · Service control policies (documentación del proveedor)](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | T · Manipulación | Alguien con acceso a la organización asocia, modifica o desasocia la política sin que nadie lo apruebe ni quede registro | Aprobación previa del cambio y evento con solicitante y aprobador | Cambio de la política con aprobación y registro | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F05 | D · Denegación de servicio | Una política defectuosa llega a todas las cuentas a la vez y bloquea servicios clave | Asociar primero a una unidad de prueba con cuentas de laboratorio | Cambio de la política probado en una unidad primero | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Un permiso individual excede lo que la organización permite | Política máxima en la organización | Alcance de la política en las cuentas miembro | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | D · Denegación de servicio | Una denegación demasiado amplia bloquea operaciones legítimas | Denegaciones explícitas contextuales | Denegaciones explícitas contextuales | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | La política no se aplica a la cuenta de administración | Documentar la cuenta de administración como no cubierta, limitar su uso y no alojar cargas de trabajo en ella | Cuenta de administración no cubierta | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Una acción hecha por una entidad que la política no alcanza (rol vinculado a servicio, principal de fuera de la organización) parece cubierta y no lo está | Listar las entidades no alcanzadas y su control compensatorio | Entidades que la política no alcanza, documentadas | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | La política parece aplicada pero no deniega (desasociada, asignada a una unidad equivocada o reemplazada) | Prueba de rechazo real periódica y tras cada cambio de la política | Verificación periódica del rechazo real | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F06 | E · Elevación de privilegios | Una excepción sin vencimiento, sin responsable o sobre toda la organización deja un hueco permanente en el límite | Excepción con una sola cuenta o unidad, responsable y vencimiento máximo | Excepción con alcance, responsable y vencimiento | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela qué política, regla o nivel denegó la acción | Mensaje mínimo al origen; el motivo detallado va solo al registro | Respuesta mínima al origen | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué se denegó, dónde y con qué política | Evento por decisión con nueve campos, correlacionado | Campos del evento de decisión | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens del registro | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | T · Manipulación | Quien relaja la política edita o borra los eventos que lo muestran | Registro de solo adición; el intento de modificar deja su propio evento | Registro protegido contra modificación | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | Quien pide un cambio de la política o una excepción lo aprueba con su propia sesión | El aprobador debe ser una persona distinta del solicitante | Aprobador distinto del solicitante | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) por flujo.** Los siete flujos llevan análisis STRIDE. F05 es administrativo (asocia, modifica o desasocia el límite de toda la organización); F01 cruza desde el equipo de plataforma, una zona no confiable, hacia el plano de la organización y lleva la identidad del solicitante; F02 cruza hacia las cuentas de trabajo y es donde se decide qué queda cubierto; F03 devuelve la respuesta a un origen no confiable; F04 cruza hacia la observabilidad y puede arrastrar credenciales; F06 pide una excepción desde una zona no confiable y F07 lleva la identidad del aprobador. Ningún flujo queda sin análisis.

**Clasificación de F01 y F07.** F01 es una llamada autenticada con el principal del solicitante y F07 lleva la identidad del aprobador, así que ambos pasan a «identidad» y confidencial, con el criterio de los demás patrones del dominio (credenciales o identidad son confidenciales). Los campos del contrato son referencias (`principal`, `approver_ref`); la clasificación sigue lo que la llamada real puede transportar.

**Filas reasignadas y filas nuevas.** La fila de F02 «No se verifica que la política realmente deniegue» estaba clasificada como repudio y citaba el alcance (V01); no es un repudio y ahora es una elevación de privilegios («La política parece aplicada pero no deniega») sostenida por «Verificación periódica del rechazo real» (V08). La de F03 citaba «Datos excluidos del registro» (V04) y ahora la sostiene «Respuesta mínima al origen» (V11). La de F04 «No se puede demostrar qué decisión se tomó y por qué» citaba V04 y ahora la sostiene «Campos del evento de decisión» (V12); V04 respalda solo la fila de credenciales y tokens. Se agregó el flujo F07 y el nodo APR (segundo aprobador), porque la aprobación de cambios y de excepciones no tenía actor. Los IDs de flujos F01 a F06, de nodos, de vistas y de V01 a V04 se conservaron; V05 a V13 son casos nuevos.

### Flujos sin análisis STRIDE

Ninguno. Los seis flujos originales ya tenían o necesitaban análisis por el criterio de ADR-003 y el flujo nuevo F07 lo lleva; no se declaró ningún `sin_stride`.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Organización y control de cuenta → Política preventiva | Política de organización | regla, alcance, version_ref | 🔒 interno | La política la asocia solo quien tiene la función de administrar la organización, con aprobación previa; se aplica primero a una unidad de prueba y la heredan las cuentas miembro. |
| F01 | Equipo de plataforma → Organización y control de cuenta | API cloud autenticada | account_ref, action, region, principal | 🔒 identidad | La política limita los permisos máximos de las cuentas miembro; el permiso IAM sigue requiriendo autorización. |
| F02 | Organización y control de cuenta → Cuenta de workload | API cloud y evento de auditoría | action, decision, policy_ref | 🔒 interno | El servicio de auditoría registra el evento; la plataforma verifica que el rechazo ocurra de verdad. |
| F06 | Equipo de plataforma → Excepción con vencimiento | Solicitud de excepción | recurso, alcance, motivo, responsable, dias | 🔒 interno | La excepción se limita a una cuenta o unidad, tiene responsable y vence; la aprueba una persona distinta del solicitante (F07). |
| F03 | Organización y control de cuenta → Equipo de plataforma | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Organización y control de cuenta → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización; admite solo adición. |
| F07 | Segundo aprobador → Organización y control de cuenta | Aprobación en el plano de la organización, con la misma ruta de autenticación que cualquier sesión | approval_id, approver_ref, change_ref | 🔒 identidad | La organización exige un aprobador distinto del solicitante, con su propia sesión, y registra a ambos. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"account_ref": "acct-lab", "action": "s3:CreateBucket", "region": "region-no-permitida", "decision": "deny", "policy_ref": "SCP-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Alcance de la política en las cuentas miembro | `unidades de las cuentas miembro` | Organización y control de cuenta | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no habla de límites que una organización fija sobre todas sus cuentas; [AWS Organizations (docs.aws.amazon.com, host no registrado en sources.json)](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html) · Service control policies (SCPs): las SCP fijan los permisos máximos de los usuarios y roles de las cuentas miembro (incluido el usuario raíz de cada cuenta), no conceden permisos (cláusula contrastada con la página leída con web_fetch el 2026-12-23; host no registrado en sources.json, no se registra); [AWS Organizations (docs.aws.amazon.com, host no registrado en sources.json)](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps_evaluation.html) · SCP evaluation: una acción solo se permite si todos los niveles por encima de la cuenta la permiten (cláusula contrastada con la página leída con web_fetch el 2026-12-23; host no registrado en sources.json, no se registra); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-7: configurar el sistema para que provea solo las capacidades definidas como esenciales y prohibir o restringir las funciones, puertos, protocolos, software o servicios definidos (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no menciona unidades organizativas ni cuentas | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Denegaciones explícitas contextuales | `por contexto` | Organización y control de cuenta | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-7: prohibir o restringir el uso de las funciones, puertos, protocolos, software o servicios definidos por la organización (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no dice cómo expresar la denegación; [AWS Organizations (docs.aws.amazon.com, host no registrado en sources.json)](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps_evaluation.html) · SCP evaluation: una denegación en cualquier nivel de la ruta hasta la cuenta prevalece sobre los permisos de los niveles inferiores, y apoyarse solo en permisos puede dejar accesos no previstos. La sintaxis de condiciones por región no se leyó (cláusula contrastada con la página leída con web_fetch el 2026-12-23; host no registrado en sources.json, no se registra) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Cuenta de administración no cubierta | `documentada` | Organización y control de cuenta | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el principio de mínimo privilegio, permitiendo solo los accesos autorizados que las tareas asignadas necesitan (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no habla de la cuenta de administración de una organización cloud; [AWS Organizations (docs.aws.amazon.com, host no registrado en sources.json)](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_best-practices_mgmt-acct.html) · Best practices for the management account: las SCP no afectan a los usuarios ni roles de la cuenta de administración; recomienda limitar quién accede a ella, usarla solo para tareas que la requieren y no desplegar cargas de trabajo en ella (cláusula contrastada con la página leída con web_fetch el 2026-12-23; host no registrado en sources.json, no se registra) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Cambio de la política con aprobación y registro | `aprobación previa y evento` | Organización y control de cuenta | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: determinar y documentar los tipos de cambios que se controlan, revisarlos y aprobarlos o rechazarlos con consideración explícita de su impacto de seguridad, documentar la decisión y conservar el registro del cambio (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: el control habla de cambios al sistema; aplicarlo a la política de organización es una interpretación del patrón; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-5: definir, documentar, aprobar y hacer cumplir las restricciones de acceso lógico asociadas con los cambios al sistema (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no dice quién puede cambiar una política de organización; [AWS Organizations (docs.aws.amazon.com, host no registrado en sources.json)](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html) · Service control policies (SCPs): al deshabilitar el tipo de política se desasocian todas las SCP y la reactivación no las restaura (cláusula contrastada con la página leída con web_fetch el 2026-12-23; host no registrado en sources.json, no se registra) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Cambio de la política probado en una unidad primero | `unidad de prueba antes de la raíz` | Organización y control de cuenta | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3(2): probar, validar y documentar los cambios al sistema antes de finalizar su implementación (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: habla de cambios al sistema, no de políticas de organización; [AWS Organizations (docs.aws.amazon.com, host no registrado en sources.json)](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html) · Service control policies (SCPs): recomienda con firmeza no asociar una SCP a la raíz sin probar su efecto, moverse con unidades de prueba y pocas cuentas a la vez, y advierte que quitar la política de permiso total sin reemplazarla hace fallar todas las acciones de las cuentas miembro (cláusula contrastada con la página leída con web_fetch el 2026-12-23; host no registrado en sources.json, no se registra) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Entidades que la política no alcanza, documentadas | `cuenta de administración, roles vinculados a servicio y principales externos` | Organización y control de cuenta | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no dice qué entidades quedan fuera de una política de organización; [AWS Organizations (docs.aws.amazon.com, host no registrado en sources.json)](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html) · Service control policies (SCPs): las SCP no restringen las acciones de la cuenta de administración ni las hechas con permisos de un rol vinculado a servicio, no afectan por sí solas a las políticas basadas en recursos (por ejemplo, una cuenta de fuera de la organización con acceso por la política de un depósito) y tienen otras excepciones. La lista completa de excepciones de la fuente y su vigencia no se contrastó en este patrón; el listado concreto lo fija el dueño (cláusula contrastada con la página leída con web_fetch el 2026-12-23; host no registrado en sources.json, no se registra) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Verificación periódica del rechazo real | `periódica` | Organización y control de cuenta | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-7: desarrollar e implementar el monitoreo continuo, con evaluaciones continuas de los controles y análisis de lo que generan (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no menciona pruebas de rechazo ni plazos | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Excepción con alcance, responsable y vencimiento | `30 días como máximo, un responsable y una sola cuenta o unidad` | Organización y control de cuenta | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-6: identificar, documentar y aprobar cualquier desviación respecto de los valores de configuración establecidos y monitorear y controlar los cambios (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no fija plazos ni dice que las desviaciones deban vencer. El plazo de 30 días es hipótesis de laboratorio | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Aprobador distinto del solicitante | `persona distinta` | Organización y control de cuenta | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: identificar y documentar las funciones que se separan y definir autorizaciones de acceso que apoyen la separación de funciones (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no dice que quien pide un cambio no pueda aprobarlo; es la forma habitual de aplicarlo | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Respuesta mínima al origen | `correlation_id, decisión y reason_code` | Organización y control de cuenta | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para corregir sin revelar información que pueda explotarse, y revelarlos solo a quien se defina (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no habla de políticas de organización ni dice cuánto detalle devuelven los servicios cloud (no se leyó) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Campos del evento de decisión | `9 campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: asegurar que el registro establezca qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de las personas, sujetos u objetos asociados (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: proveer la capacidad de generar registros para los tipos de evento auditables, con el contenido definido en AU-3 (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: la lista de nueve campos y qué decisiones se auditan son criterio del patrón | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría; asegurar que el registro establezca qué, cuándo, dónde, fuente, resultado e identidad (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: dice qué debe contener un registro, no qué excluir | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Registro protegido contra modificación | `solo adición` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría y las herramientas de registro contra acceso, modificación y borrado no autorizados, y alertar a quien se defina ante una detección (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no dice cómo; «solo adición» es la forma que elige el patrón | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V13 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local `_rev/NIST_SP-800-53_rev5_catalog.json`, fuera del repositorio; procedencia: `nist.gov/SP800-53/rev5/json/NIST_SP-800-53_rev5_catalog.json` de `usnistgov/oscal-content`, versión 5.2.0, SHA-256 `64ca6b4161de51ab6af098a7d101d326f14c95e1abf721396cd8a049e8115eeb`) el 2026-12-23; no se leyó la página de csrc.nist.gov de SP 800-53. La documentación de AWS Organizations (páginas «Service control policies», «SCP evaluation» y «Best practices for the management account», con la sintaxis de SCP leída solo en parte) se leyó con `web_fetch` en docs.aws.amazon.com el 2026-12-23. Ese host no figura en `sources.json`, así que cada cláusula que se apoya en esa lectura lo dice y los enlaces apuntan a csrc.nist.gov. Cada lectura de AWS es una entrada propia de fundamento (marco «AWS Organizations», host no registrado), separada de NIST. El patrón se declara «ejemplo: AWS Organizations» mientras el usuario decide si se generaliza; no hay lectura de Azure ni de GCP.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Alcance de la política en las cuentas miembro | AC-3 y CM-7 solo en parte (no hablan de límites que una organización fija sobre sus cuentas). La documentación de AWS dice que las SCP fijan el máximo, afectan a las cuentas miembro (incluido el usuario raíz de cada una) y que cada nivel por encima de la cuenta debe permitir la acción |
| Denegaciones explícitas contextuales | CM-7 solo en parte (no dice cómo expresar la denegación). AWS: una denegación en cualquier nivel prevalece; apoyarse solo en permisos puede dejar accesos no previstos. La sintaxis de condiciones por región no se leyó |
| Cuenta de administración no cubierta | AC-6 solo en parte. AWS: las SCP no afectan a la cuenta de administración; recomienda limitar su acceso, usarla solo para tareas que la requieren y no desplegar cargas de trabajo en ella |
| Cambio de la política con aprobación y registro | **Parcial.** CM-3 y CM-5 hablan de cambios al sistema; aplicarlos a la política de organización es interpretación del patrón. AWS advierte que deshabilitar el tipo de política desasocia todas las SCP y que la reactivación no las restaura |
| Cambio de la política probado en una unidad primero | **Parcial.** CM-3(2) pide probar y validar antes de finalizar un cambio. AWS recomienda con firmeza no asociar una SCP a la raíz sin probar su efecto |
| Entidades que la política no alcanza, documentadas | **Hipótesis.** AC-3 no dice qué entidades quedan fuera. AWS lista la cuenta de administración, los roles vinculados a servicio y las políticas basadas en recursos con principales externos, entre otras excepciones; la lista completa y vigente no se contrastó |
| Verificación periódica del rechazo real | **Parcial.** CA-7 pide evaluaciones continuas de los controles; no habla de pruebas de rechazo ni de plazos. La periodicidad no se fija |
| Excepción con alcance, responsable y vencimiento | **Hipótesis (valor numérico).** CM-6 pide identificar, documentar y aprobar las desviaciones, sin plazos ni vencimiento. Los 30 días son hipótesis de laboratorio |
| Aprobador distinto del solicitante | **Parcial.** AC-5 no dice que quien pide no pueda aprobar; es la forma habitual de aplicarlo |
| Respuesta mínima al origen | **Hipótesis.** SI-11 pide mensajes sin información explotable, pero no habla de políticas de organización; no se leyó cuánto detalle devuelven los servicios cloud |
| Campos del evento de decisión | **Hipótesis (valor).** AU-3 y AU-12 dicen qué debe contener un registro y que se genere. Qué decisiones se auditan y la lista de nueve campos son criterio del patrón; otros patrones del dominio usan 7 u 8 |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe contener un registro, no qué excluir |
| Registro protegido contra modificación | **Parcial.** AU-9 pide proteger el registro de modificación y borrado no autorizados; «solo adición» es la forma que elige el patrón |

No se leyó si el servicio de auditoría de AWS (CloudTrail) registra cada rechazo de una SCP ni con qué campos; `contrato.json` dice «según configuración». Por eso el patrón exige el evento de decisión como requisito propio y no como una propiedad de un producto.

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Alcance de la política en las cuentas miembro | `unidades de las cuentas miembro` | aplicar la política a las unidades que contienen cuentas de trabajo, de modo que toda cuenta miembro (y su usuario raíz) quede dentro del límite aunque su rol permita la acción | Cuentas fuera del alcance, o con un permiso individual amplio, escapan al límite. | Un alcance aplicado sin prueba previa puede romper cuentas existentes (ver «Cambio de la política probado en una unidad primero»). | V01 |
| Denegaciones explícitas contextuales | `por contexto` | denegar por servicio, región o condición, con excepciones acotadas por unidad; la denegación explícita prevalece sobre cualquier permiso heredado | Un límite solo por permisos (sin denegación) deja acciones no previstas, o uno demasiado amplio impide el trabajo y se desactiva. | Un conjunto amplio de denegaciones bloquea operaciones legítimas y genera excepciones que lo debilitan. | V02 |
| Cuenta de administración no cubierta | `documentada` | la política no restringe a la cuenta de administración: se documenta, se limita su acceso, se usa solo para tareas de la organización y no aloja cargas de trabajo | Se asume una cobertura que no existe y una carga de trabajo en esa cuenta queda sin límite. | Controles extra sobre esa cuenta añaden operación y tareas de la organización más lentas. | V03 |
| Cambio de la política con aprobación y registro | `aprobación previa y evento` | ningún cambio a la política (asociar, modificar o desasociar) se aplica sin una aprobación previa, y cada cambio deja un evento con quién lo pidió y quién lo aprobó | Quien llega al plano de la organización relaja o retira el límite sin que nadie lo apruebe ni lo registre. | Cada cambio exige una aprobación; una corrección urgente tarda más y sin una vía auditada de emergencia (no modelada) puede empujar a saltarse el proceso. | V05 |
| Cambio de la política probado en una unidad primero | `unidad de prueba antes de la raíz` | una política nueva o modificada se asocia primero a una unidad de prueba con cuentas de laboratorio y solo después a las unidades de trabajo o a la raíz | Una política defectuosa llega a todas las cuentas a la vez y bloquea servicios clave o deja huecos sin que nadie lo haya visto. | Cada cambio pasa por una etapa más y retrasa un guardrail urgente; la unidad de prueba tiene que mantenerse representativa. | V06 |
| Entidades que la política no alcanza, documentadas | `cuenta de administración, roles vinculados a servicio y principales externos` | el patrón lista las entidades y tareas que el límite no alcanza y para cada una nombra el control compensatorio; una entidad no listada se trata como una brecha | Una acción hecha por una entidad fuera del alcance parece cubierta y nadie lo advierte. | Lista larga de entidades y controles compensatorios que mantener al día; cada cambio de la plataforma obliga a revisarla. | V07 |
| Verificación periódica del rechazo real | `periódica` | una prueba de rechazo (una acción de laboratorio que la política debe denegar) se repite con periodicidad definida y tras cada cambio de la política, y una falla genera una alerta | La política puede estar desasociada o mal asignada y parecer efectiva; el hallazgo llega semanas después, en una revisión. | Una prueba que crea o intenta recursos consume operación y puede generar ruido en el registro si no se aísla en una cuenta de laboratorio. | V08 |
| Excepción con alcance, responsable y vencimiento | `30 días como máximo, un responsable y una sola cuenta o unidad` | toda excepción lleva alcance acotado a una cuenta o unidad, un responsable nombrado y un vencimiento no mayor que el máximo; al vencer, el límite vuelve a aplicarse | Una excepción sin vencimiento o sobre toda la organización se vuelve permanente y deja un hueco en el límite. | Un plazo muy corto obliga a renovar a menudo y empuja a los equipos a pedir excepciones más amplias. | V09 |
| Aprobador distinto del solicitante | `persona distinta` | una excepción o un cambio de la política lo aprueba una persona distinta de quien lo pide, con su propia sesión | Una sola cuenta pide y aprueba su propia excepción o su propio cambio. | Con un equipo muy pequeño no siempre hay otra persona disponible y se demoran los cambios urgentes. | V10 |
| Respuesta mínima al origen | `correlation_id, decisión y reason_code` | el rechazo vuelve con correlation_id, decisión y reason_code; el nombre de la política, la regla y el nivel donde se denegó van solo al registro | El origen aprende qué política o qué nivel lo bloqueó y ajusta la solicitud para rodearla. | El equipo necesita un paso más (consultar el registro con el correlation_id) para entender el rechazo. | V11 |
| Campos del evento de decisión | `9 campos` | cada decisión deja timestamp, correlation_id, subject_ref, decision, reason_code, policy_version, action, account_ref y region | Sin acción, cuenta ni región el evento no permite reconstruir qué se denegó y dónde. | Más campos aumentan el volumen y la sensibilidad del registro; se compensa con referencias en lugar de contenido. | V12 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido de sesión | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Registro protegido contra modificación | `solo adición` | el registro de decisiones admite solo adición para el equipo y los administradores de la organización; un intento de modificar o borrar se rechaza y deja su propio evento | Quien relaja la política también borra o edita la evidencia, y el cambio no se puede demostrar. | Un error en el registro no se corrige en el lugar; se corrige con un evento nuevo y esa práctica tiene que estar aceptada. | V13 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Organización y control de cuenta | [Parámetros del componente](config.yaml) | [Alcance de la política en las cuentas miembro](Validacion.md#v01)<br>[Denegaciones explícitas contextuales](Validacion.md#v02)<br>[Cuenta de administración no cubierta](Validacion.md#v03)<br>[Cambio de la política con aprobación y registro](Validacion.md#v05)<br>[Cambio de la política probado en una unidad primero](Validacion.md#v06)<br>[Entidades que la política no alcanza, documentadas](Validacion.md#v07)<br>[Verificación periódica del rechazo real](Validacion.md#v08)<br>[Excepción con alcance, responsable y vencimiento](Validacion.md#v09)<br>[Aprobador distinto del solicitante](Validacion.md#v10)<br>[Respuesta mínima al origen](Validacion.md#v11) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del evento de decisión](Validacion.md#v12)<br>[Registro protegido contra modificación](Validacion.md#v13) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado. El script define las verificaciones de las reglas, de parámetro a caso y de coherencia. |
| [`pruebas/test_guardrail_simulado.py`](pruebas/test_guardrail_simulado.py) | Escrito a mano, no generado. Levanta una organización simulada en 127.0.0.1 que lee `config.yaml`: implementa en pocas líneas la decisión por cuenta, permiso individual, región y servicio, las entidades que el límite no alcanza, la cuenta de administración, el cambio de la política con aprobación y prueba previa, las excepciones con responsable, alcance y vencimiento (con reloj sintético), la prueba de rechazo, la respuesta mínima, el evento de decisión y el registro de solo adición. Cuentas, roles, regiones, servicios, credenciales, tokens y reloj son inventados. Comprueba por HTTP el criterio de V01 a V13; cada prueba exige que las variantes defectuosas (alcance de una sola cuenta o ninguna, denegación ausente o amplia, uso libre de la cuenta de administración, exclusiones del registro quitadas, cambio sin aprobación, sin prueba previa, entidades sin documentar, sin prueba de rechazo, excepción sin responsable, larga o amplia, autoaprobación, respuesta con detalle, campos de menos y registro editable) incumplan el criterio del caso. | Propuesto, sintético, no ejecutado. Es un modelo de comportamiento, no una organización cloud ni un producto. |

Casos que siguen en parte manuales contra un entorno real (modo «Parcial»): la política, las cuentas y la evaluación reales y su registro de auditoría (V01, V02, V03 y V12), la lista real de entidades no alcanzadas (V07), los controles reales de la cuenta de administración (V03), el flujo real de cambios y de aprobación (V05, V06 y V10), la periodicidad real de la prueba de rechazo (V08), el mecanismo real de excepciones (V09), el mensaje de error real (V11) y la inmutabilidad real del servicio de auditoría (V13). No se ejecutó nada contra un entorno real.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_guardrail_simulado.py -v   # offline, simulador en 127.0.0.1
```

## Operación y escenarios de fallo

- Política rompe una operación legítima: excepción de una cuenta o unidad, con responsable y vencimiento, aprobada por otra persona.
- Cuenta nueva: se incorpora al alcance automáticamente; la prueba de rechazo lo confirma.
- Cambio de la política: probado en una unidad de prueba antes y aprobado por otra persona; no se retira la política de permiso total sin reemplazarla, porque todas las acciones de las cuentas miembro fallarían (según la documentación de AWS).
- La política se desasocia o se asigna a la unidad equivocada: la prueba de rechazo periódica alerta.
- Cuenta de administración comprometida: el límite no la alcanza; actúan sus controles propios (acceso mínimo, revisión) y el registro de solo adición.
- Registro o servicio de auditoría no disponible: el patrón no define la estrategia; la decide el dueño del registro (dominio 11).

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0. La documentación de AWS Organizations se leyó en docs.aws.amazon.com (host no registrado en `sources.json`); no se leyó la sintaxis de condiciones por región, la lista completa de excepciones de las SCP ni el comportamiento del servicio de auditoría. OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** los 30 días de vencimiento máximo de una excepción y todos los valores de `config.yaml` son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo.
- **Dependencia del dominio 04 (Identidades y Accesos):** la federación y las cuentas de administración de la organización (quién administra la política, con qué MFA y revisión periódica) no se modelan; el patrón solo exige aprobación de otra persona.
- **Dependencia del dominio 01 (Gobierno y Riesgo):** la política organizacional que decide qué regiones y servicios se prohíben y quién acepta una excepción amplia no se modela; el patrón recibe esa decisión como valor.
- **Dependencia del dominio 11 (registro de cambios):** el registro de cambios de la organización y la retención del servicio de auditoría no se modelan; el patrón exige el evento de decisión y que sea de solo adición.
- **Vía de emergencia:** una corrección urgente de la política o una excepción de emergencia tiene la misma aprobación y prueba que cualquier cambio; no se modeló una vía de emergencia auditada.
- **Salida de la organización:** la página «Best practices for the management account» (leída) recomienda una SCP en la raíz que deniegue `organizations:LeaveOrganization` y `account:CloseAccount`, para que una cuenta miembro no salga de la organización ni se cierre sin aprobación de la cuenta de administración; según esa página, las organizaciones creadas por la consola después del 10 de julio de 2026 la reciben automáticamente, y las creadas por CLI, SDK o CloudFormation, o antes de esa fecha, la crean a mano. Este patrón no modela ese escape: una cuenta que sale queda libre del límite. Es un límite declarado, no una fila STRIDE; evaluar una fila y un parámetro propios queda como decisión del usuario.
- **Valores entre patrones:** la excepción es de 30 días aquí, en Policy as Code y en Servicios Gestionados, y de 90 en Seguridad de Contenedores y Cloud Security Posture; el evento de decisión lleva 9 campos aquí y en Virtualización, 8 en Cloud Security Posture e Infrastructure as Code y 7 en Policy as Code y Contenedores. Son valores de laboratorio y cada patrón elige el suyo; el dominio no fija uno común. Unificarlos es decisión del usuario.
- **Casos V07 y V08:** la parte simulada de V07 solo comprueba que la lista `guardrail.uncovered_documented` de `config.yaml` incluya las tres entidades y que una entidad sin listar alerte: compara la configuración con sí misma y no aporta evidencia más allá de `pruebas/test_politica.py`. En V08 la detección de deriva sí tiene lógica propia (desasociar la política y comprobar que la prueba de rechazo falla), pero que la prueba se repita con periodicidad es solo el valor `guardrail.rejection_check`, también contra sí mismo. Ambos siguen en modo «Parcial» y la parte real es manual.
- **Lo que la política no alcanza:** la cuenta de administración, los roles vinculados a servicio y los principales externos quedan fuera; el patrón los documenta y no los controla.
- **`Baseline.md` y `contrato.json`:** son el material original (escritos con términos de AWS: SCP, CloudTrail); `contrato.json` numera sus pruebas (V01 a V03) con otro criterio que `casos.json` y `Baseline.md` solo lista tres parámetros. No se alinearon para no romper sus enlaces e IDs.
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Definir el límite máximo y la lista de lo que el límite no alcanza, con su control compensatorio.
2. Aplicar la política primero a una unidad de prueba y luego por unidades, con aprobación de otra persona.
3. Definir la denegación por región, servicio o condición, con excepciones de una cuenta o unidad, responsable y vencimiento.
4. Probar el rechazo real al asociar la política y de forma periódica.
5. Definir la respuesta al origen y los nueve campos del evento, en un registro de solo adición y sin credenciales ni tokens.
6. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-3 (Access Enforcement), CM-7 (Least Functionality), AC-6 (Least Privilege), CM-3 (Configuration Change Control), CM-3(2) (Testing, Validation, and Documentation of Changes), CM-5 (Access Restrictions for Change), CM-6 (Configuration Settings), CA-7 (Continuous Monitoring), AC-5 (Separation of Duties), SI-11 (Error Handling), AU-3 (Content of Audit Records), AU-12 (Audit Record Generation), AU-9 (Protection of Audit Information). Texto contrastado con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov no se leyó.
- [AWS Organizations: Service control policies](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html), [SCP evaluation](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps_evaluation.html) y [Best practices for the management account](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_best-practices_mgmt-acct.html): documentación del proveedor leída con `web_fetch` el 2026-12-23 (host docs.aws.amazon.com no registrado en `sources.json`). Se leyó el texto de las tres páginas y la parte de la sintaxis de SCP sobre acciones y elementos; no se leyó la página de ejemplos de SCP, la sintaxis de condiciones por región ni la documentación de CloudTrail.
- [OSA SP-011 Cloud Computing Pattern](../../../../osa/patterns/sp-011.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-011/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta local, que lista amenazas con sus controles NIST, sin cláusulas. Correspondencia: T-CC-001 (configuración errónea de recursos; CM-02, CM-04, CA-07, CM-03) con V01, V02, V05, V06 y V08; T-CC-002 (compromiso de credenciales y acceso no autorizado al plano de gestión; IA-02, IA-05, AC-02, AC-03) con V01 y V10, solo en parte; T-CC-004 (amenaza interna; PS-06, PS-07, AC-13, AU-06) con V10 y V13, solo en parte; T-CC-008 (violación de soberanía de datos por replicación entre regiones; AC-04, SC-07, SA-09, CM-02) con V02, solo en parte (el patrón restringe regiones de creación, no la replicación). Sin correspondencia con V03, V04, V07, V09, V11 y V12. El resto de las amenazas de la tarjeta no se modelan.
- Los demás valores (30 días de vencimiento de una excepción, nueve campos del evento, solo adición) son criterio de ingeniería sin cláusula citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las tres páginas de AWS Organizations (leídas) y el catálogo OSCAL local. Current/Target/GAP corporativos no establecidos.
