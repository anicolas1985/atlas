# Baseline de sistema operativo con verificación de drift

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Los hosts se configuran con una línea base versionada, firmada y cambiada por revisión; se verifica de forma periódica que la configuración efectiva no se haya desviado, y las excepciones llevan motivo, aprobador y vencimiento.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-23, controles NIST SP 800-53 contrastados con el catálogo OSCAL 5.2.0, NIST SP 800-123, 800-128 y 800-70 Rev. 4 contrastadas con el PDF que enlazan las páginas de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en `sources.json`) y tarjetas OSA SP-001 y SP-002 leídas por un agente (ola 5, tanda 1); sin revisión humana ni revisión independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Línea base versionada y firmada, revisión del cambio, versión aprobada, prueba de acceso y reversión, verificación de la configuración efectiva, excepciones con vencimiento, clasificación y remediación del drift |
| Cobertura de la ola 5 | Además del alcance original: firma de la línea base, revisión independiente, solo la versión aprobada, prueba de acceso antes de confirmar, antigüedad máxima de la verificación, diferencias sin clasificar, plazo de remediación, motivo y aprobador de las excepciones, servicios innecesarios, campos del evento de decisión y respuesta mínima |
| Fuera de alcance | Gestión de parches y detección de intrusiones, el contenido concreto de la línea base de cada sistema operativo (hoy solo ilustrado con el acceso directo de root por SSH y dos servicios), el inventario de hosts y la herramienta de gestión de configuración |

## Aplicabilidad

**Úsalo cuando:** los hosts se configuran a mano y con el tiempo se desvían de la línea base sin que nadie lo vea.

**No lo uses (o adáptalo) cuando:** hay un solo host o la configuración es efímera y siempre se reconstruye desde cero.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un administrador habilita el acceso directo de root por SSH «un momento» para resolver un incidente y lo olvida. Meses después, un atacante prueba contraseñas contra esa cuenta: el archivo de configuración fuente decía «no», pero la configuración efectiva del servicio no.

**La idea.** Una línea base versionada y firmada se cambia solo por revisión de otra persona y se aplica desde un repositorio por un gestor de configuración que lee solo la versión aprobada, prueba el acceso antes de confirmar y conserva la reversión. El verificador consulta la configuración efectiva del servicio, no solo el archivo, clasifica cada diferencia como conforme, excepción vigente o drift, y marca no conforme al host que no se verifica a tiempo. Las excepciones llevan motivo, aprobador distinto y vencimiento, y cada drift abre una tarea con responsable y plazo.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se define el baseline con revisión**

El baseline vive en el repositorio con versión y se cambia por revisión.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph REP["Repositorio de configuración<br/>&nbsp;"]
  A["👤 Repositorio de configuración<br/>línea base versionada"]
  REV["👥 Revisión de cambios"]
 end
 subgraph GES["Gestor de configuración<br/>&nbsp;"]
  B["🛡 Gestor de configuración<br/>compatibilidad, excepciones, reversión"]
 end
 A -.->|"F05 · cambio de baseline 🔒"| REV
 A -->|"F01 · línea base versionada"| B
 style REP fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style GES fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#0891b2,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Repositorio de configuración → Revisión de cambios | Pull request | cambios, versión, autor_ref, revisor_ref | 🔒 identidad | Se exige revisión independiente: el revisor es distinto del autor. |
| F01 | Repositorio de configuración → Gestor de configuración | Obtención de configuración firmada y versionada | baseline_id, host_id, setting, value, firma | 🔒 interno | El gestor comprueba firma, versión, compatibilidad, autorización y excepción, y prepara la reversión. |

**2. Se aplica al host**

El gestor de configuración aplica el baseline y reporta su versión.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph REP["Repositorio de configuración<br/>&nbsp;"]
  A["👤 Repositorio de configuración<br/>línea base versionada"]
 end
 subgraph GES["Gestor de configuración<br/>&nbsp;"]
  B["🛡 Gestor de configuración<br/>compatibilidad, excepciones, reversión"]
  BAS[/"📐 Baseline versionado"/]
 end
 subgraph HOS["Host<br/>&nbsp;"]
  C[("⚙ Host y verificador<br/>configuración efectiva")]
 end
 B -->|"F06 · leer baseline de la versión"| BAS
 B -->|"F02 · aplicación y verificación"| C
 B -->|"F03 · resultado"| A
 style REP fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style GES fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style HOS fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Gestor de configuración → Baseline versionado | Lectura de baseline | baseline_version | 🔒 interno | Se aplica solo una versión aprobada y vigente. |
| F02 | Gestor de configuración → Host y verificador | Configuración y comprobación local | host_id, setting, observed, result, acceso_ok | 🔒 interno | El gestor prueba el acceso legítimo antes de confirmar y conserva la versión anterior para revertir. |
| F03 | Gestor de configuración → Repositorio de configuración | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Se verifica la desviación**

El verificador compara el host con el baseline y distingue excepciones aprobadas de drift.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph GES["Gestor de configuración<br/>&nbsp;"]
  B["🛡 Gestor de configuración<br/>compatibilidad, excepciones, reversión"]
 end
 subgraph HOS["Host<br/>&nbsp;"]
  C[("⚙ Host y verificador<br/>configuración efectiva")]
 end
 subgraph VER["Verificación y registro<br/>&nbsp;"]
  DRI{{"🔎 Verificador de drift"}}
  EXC[/"📝 Excepción aprobada con vencimiento"/]
  L[("🗄 Registro protegido")]
 end
 C -->|"F07 · medir contra el baseline"| DRI
 DRI -.->|"F08 · ¿hay excepción vigente? 🔒"| EXC
 DRI -->|"F09 · drift y remediación"| B
 B -.->|"F04 · decisión y correlación"| L
 style GES fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style HOS fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style VER fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#0891b2,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Host y verificador → Verificador de drift | Verificación de configuración | host, controles, observado, esperado | 🔒 interno | Cada diferencia se clasifica; una diferencia sin clasificar cuenta como drift y un host sin verificación reciente es no conforme. |
| F08 | Verificador de drift → Excepción aprobada con vencimiento | Consulta de excepción | control, vencimiento, aprobador_ref, motivo | 🔒 identidad | Una excepción vencida cuenta como drift; una excepción exige motivo y aprobador distinto del solicitante. |
| F09 | Verificador de drift → Gestor de configuración | Orden de remediación | host, control, responsable_ref, vence_dia | 🔒 interno | Cada drift abre una tarea con responsable y plazo; vencida, se escala. |
| F04 | Gestor de configuración → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, operación, objeto, aprobador_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación · 🟪 Datos. Flechas: línea punteada azul = consulta de identidad · línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F09 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Repositorio de configuración<br/>línea base versionada
 participant n_REV as 👥 Revisión de cambios
 participant n_B as 🛡 Gestor de configuración<br/>compatibilidad, excepciones, reversión
 participant n_BAS as 📐 Baseline versionado
 participant n_C as ⚙ Host y verificador<br/>configuración efectiva
 participant n_DRI as 🔎 Verificador de drift
 participant n_EXC as 📝 Excepción aprobada con vencimiento
 participant n_L as 🗄 Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se define el baseline con revisión
 n_A-->>n_REV: F05 · cambio de baseline 🔒
 n_A->>n_B: F01 · línea base versionada
 end
 rect rgb(236,253,245)
 Note over n_A,n_C: 2. Se aplica al host
 n_B->>n_BAS: F06 · leer baseline de la versión
 n_B->>n_C: F02 · aplicación y verificación
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se verifica la desviación
 n_C->>n_DRI: F07 · medir contra el baseline
 n_DRI-->>n_EXC: F08 · ¿hay excepción vigente? 🔒
 n_DRI->>n_B: F09 · drift y remediación
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de un cambio de línea base

Un cambio de la línea base se propone por pull request y lo revisa una persona distinta de su autor (F05). El gestor obtiene la línea base con su firma y su versión (F01) y solo lee la versión marcada como aprobada y vigente (F06). Antes de confirmar un cambio en el host prueba que el acceso administrativo legítimo sigue funcionando; si falla, no lo confirma, y conserva la configuración anterior para revertir (F02). El verificador mide el host contra la línea base con la configuración efectiva del servicio, no con el archivo; clasifica cada diferencia como conforme, excepción vigente o drift, cuenta como drift lo que no se puede clasificar y marca no conforme al host cuya última verificación es demasiado vieja (F07). Para saber si una excepción está vigente consulta su motivo, su aprobador y su vencimiento; una excepción vencida vuelve a ser drift (F08). Cada drift abre una tarea de remediación con responsable y plazo (F09). El rechazo vuelve al origen solo con el identificador de correlación, la decisión y un código de motivo (F03); el registro guarda el detalle con nueve campos y sin credenciales ni tokens (F04).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Definir la línea base"]
  direction TB
  sp1[" "]:::sep
  c1_1["Acceso directo de root denegado"]:::ctl
  c1_2["Servicios innecesarios deshabilitados"]:::ctl
  c1_3["Revisión independiente del cambio de línea base"]:::ctl
  c1_4["Línea base firmada y versionada"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3 ~~~ c1_4
 end
 subgraph S2["2 · Aplicar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Solo versión aprobada de la línea base"]:::ctl
  c2_2["Prueba de acceso antes de confirmar el cambio"]:::ctl
  c2_3["Reversión obligatoria"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3
 end
 subgraph S3["3 · Verificar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Verificación de la configuración efectiva"]:::ctl
  c3_2["Antigüedad máxima de la verificación de drift"]:::ctl
  c3_3["Diferencia no clasificada cuenta como drift"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
 end
 subgraph S4["4 · Gestionar excepciones y drift"]
  direction TB
  sp4[" "]:::sep
  c4_1["Excepciones con vencimiento"]:::ctl
  c4_2["Excepción aprobada y con motivo"]:::ctl
  c4_3["Plazo de remediación del drift"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3
 end
 subgraph S5["5 · Registrar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Campos del evento de decisión"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c1_4 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v16" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Se reintroduce el acceso directo de root"]:::amen
  g1_2["Un servicio innecesario permanece activo"]:::amen
  g1_3["Quien propone un cambio de línea base lo aprueba él mismo"]:::amen
  g1_4["Una línea base alterada se aplica"]:::amen
  g1_5["Se aplica una versión anterior o sin aprobar"]:::amen
  g1_6["Una configuración endurecida bloquea el acceso legítimo"]:::amen
  g1_7["Un cambio que rompe un servicio no se puede deshacer"]:::amen
  g1_8["El archivo dice «no» pero el servicio usa otro valor"]:::amen
  g1_9["Un host sin verificar se asume conforme"]:::amen
  g1_10["Una diferencia sin clasificar se descarta como ruido"]:::amen
  g1_11["Una excepción permanente debilita el host"]:::amen
  g1_12["Una excepción se concede a sí mismo o sin motivo"]:::amen
  g1_13["Un drift detectado queda sin dueño ni plazo"]:::amen
  g1_14["No se puede demostrar qué se cambió ni quién lo aprobó"]:::amen
  g1_15["El registro guarda credenciales o tokens"]:::amen
  g1_16["La respuesta revela por qué falló la validación"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14 ~~~ g1_15 ~~~ g1_16
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-123, 800-128 y 800-70 Rev. 4 con el texto del PDF)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CM-6"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · CM-6(1)"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CM-6(2)"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · CM-3(2)"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · CM-2"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · CM-5"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · CM-7"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · AC-6(2)"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · SI-7"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · CA-7"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_14["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_15["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14 ~~~ g2_15
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v15" "Abrir en el repositorio" _blank
 click g1_15 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_16 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v16" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_15 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Definir la línea base** — _¿Qué debe cumplirse y quién lo aprobó?_<br>Si falla: configuración inconsistente o cambiada por una sola persona.
- **2 · Aplicar** — _¿Se puede deshacer y no bloquea el acceso?_<br>Si falla: endurecimientos que rompen o versiones no aprobadas.
- **3 · Verificar** — _¿Qué dice la configuración efectiva y cuándo se midió?_<br>Si falla: desviaciones invisibles.
- **4 · Gestionar excepciones y drift** — _¿Quién aprobó la desviación y cuándo se corrige?_<br>Si falla: excepciones permanentes y drift sin dueño.
- **5 · Registrar** — _¿Qué desvío hubo y sin exponer qué?_<br>Si falla: sin trazabilidad o con secretos en el registro.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Definir la línea base | Acceso directo de root denegado | [Validacion.md#v01](Validacion.md#v01) |
|  | Servicios innecesarios deshabilitados | [Validacion.md#v14](Validacion.md#v14) |
|  | Revisión independiente del cambio de línea base | [Validacion.md#v06](Validacion.md#v06) |
|  | Línea base firmada y versionada | [Validacion.md#v05](Validacion.md#v05) |
| 2 · Aplicar | Solo versión aprobada de la línea base | [Validacion.md#v13](Validacion.md#v13) |
|  | Prueba de acceso antes de confirmar el cambio | [Validacion.md#v09](Validacion.md#v09) |
|  | Reversión obligatoria | [Validacion.md#v03](Validacion.md#v03) |
| 3 · Verificar | Verificación de la configuración efectiva | [Validacion.md#v02](Validacion.md#v02) |
|  | Antigüedad máxima de la verificación de drift | [Validacion.md#v10](Validacion.md#v10) |
|  | Diferencia no clasificada cuenta como drift | [Validacion.md#v11](Validacion.md#v11) |
| 4 · Gestionar excepciones y drift | Excepciones con vencimiento | [Validacion.md#v07](Validacion.md#v07) |
|  | Excepción aprobada y con motivo | [Validacion.md#v08](Validacion.md#v08) |
|  | Plazo de remediación del drift | [Validacion.md#v12](Validacion.md#v12) |
| 5 · Registrar | Campos del evento de decisión | [Validacion.md#v15](Validacion.md#v15) |
|  | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
|  | Respuesta mínima al origen | [Validacion.md#v16](Validacion.md#v16) |

**Riesgos cubiertos:** [Se reintroduce el acceso directo de root](Validacion.md#v01) · [Un servicio innecesario permanece activo](Validacion.md#v14) · [Quien propone un cambio de línea base lo aprueba él mismo](Validacion.md#v06) · [Una línea base alterada se aplica](Validacion.md#v05) · [Se aplica una versión anterior o sin aprobar](Validacion.md#v13) · [Una configuración endurecida bloquea el acceso legítimo](Validacion.md#v09) · [Un cambio que rompe un servicio no se puede deshacer](Validacion.md#v03) · [El archivo dice «no» pero el servicio usa otro valor](Validacion.md#v02) · [Un host sin verificar se asume conforme](Validacion.md#v10) · [Una diferencia sin clasificar se descarta como ruido](Validacion.md#v11) · [Una excepción permanente debilita el host](Validacion.md#v07) · [Una excepción se concede a sí mismo o sin motivo](Validacion.md#v08) · [Un drift detectado queda sin dueño ni plazo](Validacion.md#v12) · [No se puede demostrar qué se cambió ni quién lo aprobó](Validacion.md#v15) · [El registro guarda credenciales o tokens](Validacion.md#v04) · [La respuesta revela por qué falló la validación](Validacion.md#v16)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-123, 800-128 y 800-70 Rev. 4 con el texto del PDF):** [NIST SP 800-53 Rev.5 · CM-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-6(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-6(2)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3(2)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6(2)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | E · Elevación de privilegios | Quien propone un cambio de línea base lo aprueba él mismo | Revisión de una persona distinta del autor antes de publicar la versión | Revisión independiente del cambio de línea base | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Una línea base alterada se aplica | Obtener solo una línea base con firma válida y versión identificada | Línea base firmada y versionada | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F06 | T · Manipulación | Se aplica una versión anterior más débil o un borrador sin aprobar | Leer solo la versión marcada como aprobada y vigente | Solo versión aprobada de la línea base | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Se reintroduce el acceso directo de root | Línea base con acceso directo de root denegado y elevación desde cuentas nominales | Acceso directo de root denegado | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | Una configuración endurecida bloquea el acceso legítimo | Probar el acceso antes de confirmar y revertir solo si falla | Prueba de acceso antes de confirmar el cambio | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | Un cambio que rompe un servicio no se puede deshacer | Conservar la configuración anterior y revertir | Reversión obligatoria | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Un servicio innecesario activo ofrece a un atacante una vía para ejecutar código y elevar privilegios | Mantener deshabilitados los servicios de la lista de la línea base | Servicios innecesarios deshabilitados | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F07 | T · Manipulación | El archivo dice «no» pero el servicio en ejecución usa otro valor y nadie lo ve | Verificar la configuración efectiva del servicio | Verificación de la configuración efectiva | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F07 | T · Manipulación | La configuración de un host cambia y, sin verificación reciente, se asume conforme | Marcar no conforme el host con verificación vencida | Antigüedad máxima de la verificación de drift | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F07 | T · Manipulación | Un cambio no autorizado queda como diferencia no contemplada y se descarta como ruido | Clasificar cada diferencia y contar como drift la que no tenga clase | Diferencia no clasificada cuenta como drift | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F08 | E · Elevación de privilegios | Una excepción permanente debilita el host | Excepciones con vencimiento máximo; vencida, vuelve a ser drift | Excepciones con vencimiento | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F08 | S · Suplantación | Quien necesita saltarse un control se concede la excepción a sí mismo o sin motivo | Exigir motivo y un aprobador distinto del solicitante | Excepción aprobada y con motivo | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F09 | R · Repudio | Un drift detectado queda sin dueño ni plazo | Abrir una tarea con responsable y vencimiento acotado | Plazo de remediación del drift | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al origen | [V16](Validacion.md#v16) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué se cambió, quién lo aprobó y por qué | Evento correlacionado por decisión con nueve campos | Campos del evento de decisión | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Clasificación de F05 y F08.** F05 lleva la identidad del autor y del revisor del cambio, y F08 la del aprobador de la excepción y su motivo, igual que los flujos de aprobación del dominio 09 y del patrón de despliegue controlado de esta ola. Se clasifican «identidad» y confidenciales. F04 también lleva `actor_ref` y `aprobador_ref`, pero son referencias opacas dentro de un evento de auditoría que ya se protege como registro (V04, V15); el flujo se mantiene «interno» y la clasificación «identidad» queda para los flujos donde la identidad es el dato que se decide (F05 y F08). Si el dueño prefiere clasificar por la presencia de referencias a personas, F04 pasaría a «identidad».

**Etiquetas STRIDE.** Las filas de V10 y V11 se describen como manipulación: la configuración cambia y la falta de verificación reciente o la clasificación como ruido deja pasar el cambio. La fila de V14 es elevación porque un servicio innecesario ofrece una vía de ataque (SP 800-123, 4.2.1). La de V12 sigue como repudio: sin responsable ni plazo nadie responde por el drift detectado, que es un fallo de trazabilidad de la decisión y no de la detección.

**Filas reasignadas y nuevas.** La fila de F01 «Una línea base alterada se aplica» citaba «Reversión obligatoria» (V03), que no verifica la firma; ahora la sostiene «Línea base firmada y versionada» (V05). La fila de F01 «Una excepción permanente debilita el host» se movió a F08, que es donde se consultan las excepciones, con «Excepciones con vencimiento» (V07) en lugar de V03. La fila de F02 «Se reintroduce el acceso directo de root» citaba «Verificación de la configuración efectiva» (V02) y ahora la sostiene «Acceso directo de root denegado» (V01); V02 pasó a F07, que es el flujo donde el verificador lee el host. La fila «Una configuración endurecida bloquea el acceso legítimo» citaba V03 y ahora la sostiene «Prueba de acceso antes de confirmar el cambio» (V09); V03 queda con el cambio que no se puede deshacer. La fila de F04 «No se puede demostrar qué decisión se tomó y por qué» citaba «Datos excluidos del registro» (V04); ahora la sostiene «Campos del evento de decisión» (V15), y la de F03 ahora cita «Respuesta mínima al origen» (V16). F05, F06, F07 y F08 no tenían análisis. F09 es un flujo nuevo (del verificador al gestor, con la orden de remediación), y la zona «Verificación y registro» agrupa el verificador, las excepciones y el registro, antes dentro de «Host». Los IDs de flujos F01 a F08, de nodos, de vistas y de V01 a V04 se conservaron.

### Flujos sin análisis STRIDE

Ninguno. F05, F06, F07 y F08 estaban sin análisis en la versión anterior y ahora lo tienen; el criterio por flujo está arriba. F05 y F08 llevan identidad, F06 decide qué versión se aplica, F07 decide si un host se declara conforme y F09 decide si un drift tiene dueño.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Repositorio de configuración → Revisión de cambios | Pull request | cambios, versión, autor_ref, revisor_ref | 🔒 identidad | Se exige revisión independiente: el revisor es distinto del autor. |
| F01 | Repositorio de configuración → Gestor de configuración | Obtención de configuración firmada y versionada | baseline_id, host_id, setting, value, firma | 🔒 interno | El gestor comprueba firma, versión, compatibilidad, autorización y excepción, y prepara la reversión. |
| F06 | Gestor de configuración → Baseline versionado | Lectura de baseline | baseline_version | 🔒 interno | Se aplica solo una versión aprobada y vigente. |
| F02 | Gestor de configuración → Host y verificador | Configuración y comprobación local | host_id, setting, observed, result, acceso_ok | 🔒 interno | El gestor prueba el acceso legítimo antes de confirmar y conserva la versión anterior para revertir. |
| F07 | Host y verificador → Verificador de drift | Verificación de configuración | host, controles, observado, esperado | 🔒 interno | Cada diferencia se clasifica; una diferencia sin clasificar cuenta como drift y un host sin verificación reciente es no conforme. |
| F08 | Verificador de drift → Excepción aprobada con vencimiento | Consulta de excepción | control, vencimiento, aprobador_ref, motivo | 🔒 identidad | Una excepción vencida cuenta como drift; una excepción exige motivo y aprobador distinto del solicitante. |
| F09 | Verificador de drift → Gestor de configuración | Orden de remediación | host, control, responsable_ref, vence_dia | 🔒 interno | Cada drift abre una tarea con responsable y plazo; vencida, se escala. |
| F03 | Gestor de configuración → Repositorio de configuración | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Gestor de configuración → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, operación, objeto, aprobador_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"baseline_id": "b-3", "host_id": "h-01", "setting": "ssh_root_login", "value": "no", "firma": "valida", "observed": "no", "result": "conforme"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Acceso directo de root denegado | `no` | Host y verificador | [NIST SP 800-123](https://csrc.nist.gov/pubs/sp/800/123/final) · Si el servidor no se va a administrar de forma remota, se indica deshabilitar la posibilidad de que las cuentas de administrador o root inicien sesión desde la red (sección 4.2.2). Cobertura parcial: la condición es que no haya administración remota; el patrón fija «no» para el acceso directo de root por SSH aunque haya administración remota, que pasa por cuentas nominales con elevación (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-6: establecer y documentar los valores de configuración de los componentes con el modo más restrictivo compatible con los requisitos operativos, e implementarlos. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6(2): exigir que quienes tienen cuentas con acceso a funciones privilegiadas usen cuentas o roles sin privilegios para las funciones que no son de seguridad. Cobertura parcial: no habla del inicio de sesión directo de root; sostiene la elevación desde una cuenta nominal (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Verificación de la configuración efectiva | `configuración efectiva` | Host y verificador | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-6(1): gestionar, aplicar y verificar los valores de configuración con mecanismos automatizados. Cobertura parcial: no distingue el archivo de la configuración efectiva del servicio; es la premisa del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-128](https://csrc.nist.gov/pubs/sp/800/128/upd1/final) · El monitoreo de la configuración consiste en determinar si los sistemas están configurados de acuerdo con las líneas base acordadas y si los componentes son coherentes con el inventario (sección 2.3.10); identifica configuraciones erróneas y cambios no autorizados, y las herramientas automatizadas ayudan a detectar cuándo el sistema se aparta de la línea base aprobada (sección 2.2.4). Cobertura parcial: no dice que se lea la configuración efectiva del servicio en lugar del archivo (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Reversión obligatoria | `requerida` | Gestor de configuración | [NIST SP 800-128](https://csrc.nist.gov/pubs/sp/800/128/upd1/final) · El procedimiento de control de cambios de configuración incluye, entre otros elementos, requisitos de reversión de los cambios si surgen problemas (sección 3.1.1), y las versiones anteriores de las líneas base aprobadas se conservan y quedan disponibles para su revisión o reversión (sección 2.3.7). (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-70 Rev. 4 (retirada)](https://csrc.nist.gov/pubs/sp/800/70/r4/final) · Se recomienda con insistencia respaldar la configuración del producto antes de aplicar las recomendaciones de una lista de verificación, y el campo de capacidad de reversión indica si el resultado puede deshacerse (sección 4.4). Cobertura parcial: la publicación está retirada y reemplazada por la Rev. 5, de la que solo se leyó el resumen (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: revisar y aprobar o rechazar los cambios controlados, documentar las decisiones y retener los registros de los cambios. Cobertura parcial: no habla de reversión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros de auditoría deben establecer qué ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de las personas, sujetos u objetos asociados. Cobertura parcial: dice qué debe contener un registro, no qué excluir (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Línea base firmada y versionada | `firmada y versionada` | Gestor de configuración | [NIST SP 800-128](https://csrc.nist.gov/pubs/sp/800/128/upd1/final) · Cuando se establece una nueva línea base se entiende que todos los cambios respecto de la anterior están aprobados, y las versiones anteriores se conservan para revisión o reversión (sección 2.3.7). Cobertura parcial: no menciona la firma; exigirla es criterio del patrón (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-2: desarrollar, documentar y mantener bajo control de configuración una línea base actual del sistema, y revisarla y actualizarla. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7: emplear herramientas de verificación de integridad para detectar cambios no autorizados en el software, el firmware y la información. Cobertura parcial: habla de integridad en general; la firma de la línea base es una aplicación del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Revisión independiente del cambio de línea base | `obligatoria` | Repositorio de configuración | [NIST SP 800-128](https://csrc.nist.gov/pubs/sp/800/128/upd1/final) · El procedimiento de control de cambios incluye, entre otros elementos, el establecimiento de un grupo que apruebe los cambios (por ejemplo una junta de control de configuración) y requisitos de prueba de los cambios que se le presentan (sección 3.1.1); el control de cambios incluye la propuesta, la justificación, la implementación, la prueba, la revisión y la disposición de los cambios (sección 2.3.8). (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: revisar y aprobar o rechazar los cambios controlados, con consideración explícita de su impacto en seguridad y privacidad. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-5: definir, documentar, aprobar y hacer cumplir las restricciones de acceso físico y lógico asociadas a los cambios del sistema. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: identificar y documentar las funciones que requieren separación de deberes y definir las autorizaciones de acceso que la respalden. Cobertura parcial: no dice que quien propone un cambio no pueda aprobarlo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Excepciones con vencimiento | `máximo 90 días` | Verificador de drift | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-6: identificar, documentar y aprobar las desviaciones de los valores de configuración establecidos, según los criterios de la organización. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-128](https://csrc.nist.gov/pubs/sp/800/128/upd1/final) · Las desviaciones respecto de las configuraciones seguras comunes se tratan con métodos aceptables para evaluarlas, aprobarlas, documentarlas y justificarlas, y con los controles que mitigan el riesgo de la desviación (sección 3.1.1). Cobertura parcial: no fija vencimiento; limitar la vida de la excepción es criterio del patrón y los 90 días son hipótesis de laboratorio (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Excepción aprobada y con motivo | `aprobador distinto y motivo obligatorio` | Verificador de drift | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-6: identificar, documentar y aprobar las desviaciones de los valores de configuración establecidos. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-70 Rev. 4 (retirada)](https://csrc.nist.gov/pubs/sp/800/70/r4/final) · Todas las desviaciones respecto de los valores de la lista de verificación deberían documentarse para consulta futura, con la razón, el efecto de conservar el valor y el efecto de desviarse (sección 4.3). Cobertura parcial: la publicación está retirada y reemplazada por la Rev. 5, de la que solo se leyó el resumen; no habla de quién aprueba (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: identificar y documentar las funciones que requieren separación de deberes. Cobertura parcial: no dice que quien pide la excepción no pueda aprobarla (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Prueba de acceso antes de confirmar el cambio | `obligatoria` | Gestor de configuración | [NIST SP 800-70 Rev. 4 (retirada)](https://csrc.nist.gov/pubs/sp/800/70/r4/final) · Antes de aplicar una lista de verificación que altera valores del producto conviene probarla en sistemas no críticos, en un entorno controlado cuya configuración coincida con la de despliegue, porque un cambio de seguridad puede afectar la funcionalidad o la usabilidad, y hay que documentar los resultados de la prueba (sección 4.3). Cobertura parcial: la publicación está retirada y reemplazada por la Rev. 5; no habla de una prueba de acceso administrativo antes de confirmar (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-123](https://csrc.nist.gov/pubs/sp/800/123/final) · Conviene mantener un servidor de prueba para probar los valores de configuración antes de aplicarlos a los servidores de producción (sección 6.2.3). Cobertura parcial: no habla de confirmar el cambio con una prueba de acceso (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3(2): probar, validar y documentar los cambios del sistema antes de finalizar su implementación. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Antigüedad máxima de la verificación de drift | `24 horas` | Verificador de drift | [NIST SP 800-128](https://csrc.nist.gov/pubs/sp/800/128/upd1/final) · La estrategia de monitoreo de la configuración se basa en la tolerancia al riesgo y los requisitos de seguridad de la organización, e incluye un calendario de monitoreo y de reportes con evaluaciones programadas y ad hoc (sección 3.1.1). Cobertura parcial: no fija frecuencia; las 24 horas son hipótesis de laboratorio (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-7: desarrollar e implementar una estrategia de monitoreo continuo con métricas, frecuencias de monitoreo y de evaluación definidas por la organización. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Diferencia no clasificada cuenta como drift | `toda diferencia se clasifica; sin clase, drift` | Verificador de drift | [NIST SP 800-128](https://csrc.nist.gov/pubs/sp/800/128/upd1/final) · El monitoreo identifica componentes no descubiertos o no documentados, configuraciones erróneas y cambios no autorizados, y las herramientas automatizadas facilitan la documentación de las desviaciones respecto de la línea base (sección 2.2.4). Cobertura parcial: no dice cómo tratar una diferencia sin clasificar (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-6(2): tomar las acciones que defina la organización ante cambios no autorizados de los valores de configuración. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
| Plazo de remediación del drift | `7 días` | Verificador de drift | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-6(2): tomar las acciones que defina la organización ante cambios no autorizados de los valores de configuración. Cobertura parcial: no fija plazo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-128](https://csrc.nist.gov/pubs/sp/800/128/upd1/final) · El monitoreo detecta cuándo el sistema no es coherente con la línea base aprobada y cuándo son necesarias acciones de remediación (sección 2.2.4). Cobertura parcial: no fija plazo; los 7 días son hipótesis de laboratorio (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Solo versión aprobada de la línea base | `versión aprobada vigente` | Gestor de configuración | [NIST SP 800-128](https://csrc.nist.gov/pubs/sp/800/128/upd1/final) · Cuando se establece una nueva línea base se entiende que todos los cambios respecto de la anterior están aprobados, y las versiones anteriores se conservan para revisión o reversión (sección 2.3.7). Cobertura parcial: conservar versiones anteriores no implica prohibir aplicarlas; que el gestor solo aplique la vigente es criterio del patrón (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-2: mantener bajo control de configuración una línea base actual y revisarla y actualizarla. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
| Servicios innecesarios deshabilitados | `telnet y ftp deshabilitados` | Host y verificador | [NIST SP 800-123](https://csrc.nist.gov/pubs/sp/800/123/final) · Al configurar el sistema operativo se deben quitar todos los servicios, aplicaciones y protocolos de red que no se necesitan y deshabilitar los que no se puedan quitar; entre los que normalmente deberían quitarse si no se requieren figuran los servicios de archivos compartidos (como FTP) y los programas de control remoto que no cifran de forma robusta (como Telnet) (sección 4.2.1). Cobertura parcial: quitar es preferible a deshabilitar porque un servicio deshabilitado puede habilitarse por error; el patrón mide que no esté activo y la lista de dos servicios es hipótesis de laboratorio (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-7: configurar el sistema para que proporcione solo las capacidades esenciales definidas y prohibir o restringir las funciones, puertos, protocolos, software y servicios que defina la organización. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V14 |
| Campos del evento de decisión | `9 campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros de auditoría deben establecer qué ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de las personas, sujetos u objetos asociados. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría de los tipos de eventos definidos, con el contenido definido en AU-3. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V15 |
| Respuesta mínima al origen | `correlation_id, decisión y reason_code` | Gestor de configuración | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error que den la información necesaria para corregir sin revelar información explotable, y revelarlos solo a quien se defina. Cobertura parcial: no habla de gestores de configuración; el canal de respuesta mínimo es decisión de diseño (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V16 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; no se leyó la página de csrc.nist.gov de SP 800-53. De las otras tres publicaciones, la página de csrc.nist.gov solo trae el resumen y la ficha; el texto completo se leyó en el PDF que cada página enlaza, alojado en nvlpubs.nist.gov. Ese host no figura en `sources.json` (registra el prefijo `https://csrc.nist.gov/`), así que cada cláusula dice dónde se leyó y los enlaces apuntan a csrc.nist.gov. Se leyeron: NIST SP 800-123 (julio de 2008, guía de seguridad general de servidores; es para servidores, el patrón también cubre otros hosts), las secciones 4.1, 4.2.1, 4.2.2 y 6.2.3; NIST SP 800-128 (agosto de 2011, con actualizaciones de octubre de 2019), las secciones 2.2.4, 2.3.7, 2.3.8, 2.3.10 y 3.1.1; y NIST SP 800-70 Rev. 4 (febrero de 2018), **retirada el 8 de mayo de 2026 y reemplazada por la Rev. 5** (mayo de 2026), de la que solo se leyó el resumen en csrc.nist.gov; las cláusulas de SP 800-70 lo dicen. Donde la fuente dice «should» o «must», la cláusula lo conserva («debería», «debe»). Los parámetros con valor numérico o con un mecanismo propio del patrón llevan la etiqueta «hipótesis» aunque la cláusula respalde la parte cualitativa.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Acceso directo de root denegado | **Parcial.** SP 800-123 (4.2.2) indica deshabilitar el inicio de sesión de root desde la red solo si el servidor no se administra de forma remota; CM-6 pide el modo más restrictivo compatible con la operación y AC-6(2), usar cuentas sin privilegios para funciones que no son de seguridad. Fijar «no» para SSH con elevación desde cuentas nominales es criterio del patrón |
| Verificación de la configuración efectiva | **Parcial.** CM-6(1) y SP 800-128 (2.2.4 y 2.3.10) piden verificar y monitorear la configuración frente a la línea base, pero no distinguen el archivo de la configuración efectiva del servicio; es la premisa del patrón |
| Reversión obligatoria | **Parcial.** SP 800-128 (3.1.1) incluye la reversión entre los requisitos del control de cambios y (2.3.7) conserva las versiones anteriores de las líneas base; SP 800-70 Rev. 4 (4.4) recomienda respaldar antes de aplicar. CM-3 no habla de reversión |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe contener un registro, no qué excluir |
| Línea base firmada y versionada | **Hipótesis.** SP 800-128 (2.3.7) conserva las versiones anteriores, CM-2 pide mantener la línea base bajo control de configuración y SI-7 detecta cambios no autorizados; ninguno exige firmarla. La firma es criterio del patrón |
| Revisión independiente del cambio de línea base | **Parcial.** SP 800-128 (2.3.8 y 3.1.1), CM-3 y CM-5 piden un grupo y un proceso de aprobación; AC-5 no dice que quien propone no pueda aprobar |
| Excepciones con vencimiento | **Hipótesis (valor).** CM-6 y SP 800-128 (3.1.1) piden aprobar, documentar y justificar las desviaciones; ninguno pide que venzan. Los 90 días son del laboratorio |
| Excepción aprobada y con motivo | **Parcial.** CM-6 y SP 800-70 Rev. 4 (4.3) piden documentar y aprobar la desviación con su razón; que el aprobador sea distinto del solicitante es criterio (AC-5 solo en parte) |
| Prueba de acceso antes de confirmar el cambio | **Hipótesis.** SP 800-70 Rev. 4 (4.3), SP 800-123 (6.2.3) y CM-3(2) piden probar antes de aplicar, no confirmar con una prueba de acceso administrativo |
| Antigüedad máxima de la verificación de drift | **Hipótesis (valor).** SP 800-128 (3.1.1) y CA-7 dejan la frecuencia a la organización según su riesgo; las 24 horas y la regla «sin verificación reciente es no conforme» son del patrón |
| Diferencia no clasificada cuenta como drift | **Parcial.** SP 800-128 (2.2.4) y CM-6(2) piden identificar cambios no autorizados y responder; contar como drift lo que no tiene clase es criterio |
| Plazo de remediación del drift | **Hipótesis (valor).** CM-6(2) deja la acción a la organización y SP 800-128 (2.2.4) menciona la remediación sin plazo; los 7 días son del laboratorio |
| Solo versión aprobada de la línea base | **Hipótesis.** SP 800-128 (2.3.7) y CM-2 tratan las versiones y su aprobación; aplicar solo la vigente es criterio |
| Servicios innecesarios deshabilitados | SP 800-123 (4.2.1) pide quitar o deshabilitar los servicios no necesarios y cita Telnet y FTP entre los habituales; CM-7. La lista de dos servicios es del laboratorio. La fuente prefiere quitar a deshabilitar; el patrón solo mide que no estén activos |
| Campos del evento de decisión | **Hipótesis (valor).** AU-3 y AU-12 dicen qué debe contener un registro y que se genere; los nueve campos y qué decisiones auditar son criterio del patrón |
| Respuesta mínima al origen | **Hipótesis.** SI-11 pide mensajes sin información explotable, pero no habla de gestores de configuración; el canal de respuesta es decisión de diseño |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Acceso directo de root denegado | `no` | el acceso directo del superusuario por SSH está deshabilitado en la línea base y quien necesita privilegios eleva desde una cuenta nominal | Un atacante prueba contraseñas contra la cuenta más poderosa y no queda rastro de quién la usó. | Impedirlo obliga a usar cuentas nominales con elevación, que es el comportamiento deseado; las herramientas que dependen de root directo deben migrarse. | V01 |
| Verificación de la configuración efectiva | `configuración efectiva` | el verificador consulta la configuración efectiva del servicio (lo que el proceso en ejecución usa), no solo el archivo | El archivo dice una cosa y el servicio hace otra: un cambio en tiempo de ejecución pasa inadvertido. | Requiere herramientas que consulten el servicio y permisos para ejecutarlas en cada host. | V02 |
| Reversión obligatoria | `requerida` | cada cambio de línea base conserva la configuración anterior y tiene una reversión probada | Un endurecimiento que rompe un servicio no se puede deshacer y la configuración anterior se pierde. | Mantener la reversión añade trabajo y almacenamiento. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido de sesiones | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Línea base firmada y versionada | `firmada y versionada` | el gestor solo obtiene una línea base con firma válida de un firmante aprobado y con una versión identificada | Una línea base alterada en el repositorio o en tránsito se aplica a toda la flota. | La rotación o revocación de claves puede bloquear líneas base legítimas; hace falta un procedimiento de excepción. | V05 |
| Revisión independiente del cambio de línea base | `obligatoria` | todo cambio de línea base pasa por una revisión de una persona distinta de su autor, y sin esa revisión no se publica una versión aprobada | Una sola persona cambia y aprueba la línea base y una cuenta comprometida debilita la flota entera. | Exigir otra persona retrasa los cambios urgentes si no hay revisores disponibles; la solución es más revisores, no relajar la regla. | V06 |
| Excepciones con vencimiento | `máximo 90 días` | una excepción vence como máximo a los 90 días (valor de laboratorio) y, vencida, la diferencia vuelve a contar como drift | Una excepción permanente debilita el host y nadie la revisa. | Vencimientos muy cortos generan trámites repetidos y fatiga de aprobación. | V07 |
| Excepción aprobada y con motivo | `aprobador distinto y motivo obligatorio` | una excepción lleva motivo y la aprueba una persona distinta de quien la pide; sin ambos no se registra | Quien necesita saltarse un control se concede la excepción a sí mismo, sin justificación. | Exigir aprobador y motivo retrasa las excepciones legítimas; se resuelve con un trámite ágil, no sin trámite. | V08 |
| Prueba de acceso antes de confirmar el cambio | `obligatoria` | antes de confirmar un cambio, el gestor comprueba que el acceso administrativo legítimo sigue funcionando; si no, el cambio se revierte solo | Un endurecimiento deja al administrador fuera del host y hay que recuperar el acceso por la consola. | La prueba añade una espera y requiere una segunda vía de acceso; un mecanismo de confirmación por tiempo la evita. | V09 |
| Antigüedad máxima de la verificación de drift | `24 horas` | un host cuya última verificación tiene más de 24 horas (valor de laboratorio) se considera no conforme, aunque no haya fallado nada | Un host sin verificar o inaccesible se asume conforme y el drift crece sin que se vea. | Un plazo muy corto marca como no conformes a los equipos que están apagados o de viaje; hay que distinguir ese caso. | V10 |
| Diferencia no clasificada cuenta como drift | `toda diferencia se clasifica; sin clase, drift` | cada diferencia entre el host y la línea base se clasifica como conforme, excepción vigente o drift; una diferencia que no se puede clasificar cuenta como drift | Un valor que la línea base no contempla se descarta como ruido y el drift se acumula. | Clasificar todo genera falsos positivos al principio; se resuelven ampliando la línea base, no ignorando. | V11 |
| Plazo de remediación del drift | `7 días` | cada drift abre una tarea con responsable y fecha de vencimiento a 7 días como máximo (valor de laboratorio); vencida, se escala | Un drift detectado queda sin dueño ni plazo y la desviación se vuelve permanente. | Plazos muy cortos que el equipo no puede cumplir se ignoran; se ajustan según la severidad. | V12 |
| Solo versión aprobada de la línea base | `versión aprobada vigente` | el gestor solo lee y aplica la versión de línea base marcada como aprobada y vigente; una versión anterior o sin aprobar se rechaza | Se aplica una versión anterior más débil o un borrador sin aprobar, por error o por un ataque de degradación. | Las reversiones legítimas a una versión anterior pasan por el trámite de reversión, no por la lectura directa. | V13 |
| Servicios innecesarios deshabilitados | `telnet y ftp deshabilitados` | los servicios de la lista de la línea base (telnet y ftp en el laboratorio) no están activos en la configuración efectiva del host | Un servicio innecesario reaparece activo y abre una vía de acceso que la línea base no preveía. | Quitar servicios puede romper una aplicación heredada que dependía de ellos; se resuelve con una excepción con vencimiento. | V14 |
| Campos del evento de decisión | `9 campos` | cada decisión deja un evento con sello de tiempo, correlación, sujeto, decisión, motivo, versión de política, operación, objeto y aprobador | Sin sujeto, operación u objeto no se reconstruye quién cambió qué ni quién aprobó la excepción. | Más campos aumentan el volumen del registro y el riesgo de guardar datos de más. | V15 |
| Respuesta mínima al origen | `correlation_id, decisión y reason_code` | el rechazo vuelve al origen solo con el identificador de correlación, la decisión y un código de motivo; el detalle queda en el registro | La respuesta revela qué regla, qué firma o qué control falló y ayuda a quien prueba el sistema. | Menos detalle en la respuesta obliga a consultar el registro para diagnosticar. | V16 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Host y verificador | [Parámetros del componente](config.yaml) | [Acceso directo de root denegado](Validacion.md#v01)<br>[Verificación de la configuración efectiva](Validacion.md#v02)<br>[Servicios innecesarios deshabilitados](Validacion.md#v14) |
| Gestor de configuración | [Parámetros del componente](config.yaml) | [Reversión obligatoria](Validacion.md#v03)<br>[Línea base firmada y versionada](Validacion.md#v05)<br>[Prueba de acceso antes de confirmar el cambio](Validacion.md#v09)<br>[Solo versión aprobada de la línea base](Validacion.md#v13)<br>[Respuesta mínima al origen](Validacion.md#v16) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del evento de decisión](Validacion.md#v15) |
| Repositorio de configuración | [Parámetros del componente](config.yaml) | [Revisión independiente del cambio de línea base](Validacion.md#v06) |
| Verificador de drift | [Parámetros del componente](config.yaml) | [Excepciones con vencimiento](Validacion.md#v07)<br>[Excepción aprobada y con motivo](Validacion.md#v08)<br>[Antigüedad máxima de la verificación de drift](Validacion.md#v10)<br>[Diferencia no clasificada cuenta como drift](Validacion.md#v11)<br>[Plazo de remediación del drift](Validacion.md#v12) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado. El script define las verificaciones de las reglas, de parámetro a caso y de coherencia. |
| [`pruebas/test_baseline_simulado.py`](pruebas/test_baseline_simulado.py) | Escrito a mano, no generado. Levanta un gestor de configuración y verificador de drift simulado en 127.0.0.1 que lee `config.yaml`: implementa en pocas líneas la verificación de la firma, la revisión independiente, la versión aprobada, la prueba de acceso antes de confirmar y la reversión, la medición con el valor efectivo o el del archivo, la clasificación de diferencias y servicios no deseados, la antigüedad de la verificación, las excepciones con motivo, aprobador y vencimiento, la tarea de remediación, el evento de decisión y la respuesta mínima. Los hosts, valores, firmas, personas y reloj son inventados y viven en memoria. Comprueba por HTTP el criterio de V01 a V16; cada prueba exige que las variantes defectuosas (línea base que admite root, verificación del archivo, sin reversión, exclusiones del registro quitadas, firma sin verificar, sin revisión, excepciones largas, sin motivo, autoconcedidas o sin aprobador, sin prueba de acceso, verificación sin límite, diferencias ignoradas, remediación sin plazo, versión sin aprobar, sin lista de servicios, campos de menos y respuesta con detalle) incumplan el criterio del caso. | Propuesto, sintético, no ejecutado. Es un modelo de comportamiento, no un gestor de configuración ni un producto. Ninguna prueba cambia la configuración de un dispositivo real. |

Casos que siguen en parte manuales contra un entorno real (modo «Parcial»): el servicio SSH real y su configuración efectiva (V01 y V02), la reversión y la prueba de acceso reales (V03 y V09), la verificación criptográfica real (V05), el repositorio y sus protecciones (V06 y V13), el almacén de excepciones y el directorio (V07 y V08), los relojes reales (V07 y V10), el catálogo de valores y los servicios reales (V11 y V14), el sistema de tareas (V12) y el registro y el canal de respuesta reales (V04, V15 y V16). No se ejecutó nada contra un entorno real.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_baseline_simulado.py -v   # offline, simulador en 127.0.0.1
```

## Operación y escenarios de fallo

- Desvío detectado: corregir en el plazo de remediación o documentar la excepción con motivo, aprobador y vencimiento.
- Línea base incompatible con una aplicación: excepción acotada, con vencimiento; vencida, vuelve a contar como drift.
- Host no accesible: sin verificación reciente se considera no conforme.
- Cambio que bloquea el acceso: no se confirma; si la prueba de acceso no es posible, la reversión debe estar disponible por otra vía (consola), que este patrón no modela.
- Clave de firma revocada: las líneas base legítimas se rechazan; hace falta un procedimiento de excepción aprobado y registrado.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; NIST SP 800-123, 800-128 y 800-70 Rev. 4 con el PDF que enlazan sus páginas de csrc.nist.gov, alojado en nvlpubs.nist.gov (host no registrado en `sources.json`; ver «Qué respalda cada cita y qué falta»). SP 800-70 Rev. 4 está retirada y reemplazada por la Rev. 5, que no se leyó. SP 800-123 es una guía de servidores de 2008. Las guías CIS Benchmarks y los STIG de DISA no se leyeron: la referencia CIS Controls v8.1 de `contrato.json` solo tiene página pública sin el texto de los safeguards (el PDF exige formulario); OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** los 90 días de excepción, las 24 horas de verificación, los 7 días de remediación, los dos servicios de la lista y todos los valores de `config.yaml` son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo y no toca ningún dispositivo.
- **Alcance de la línea base:** el patrón ilustra un único valor (el acceso directo de root por SSH) y una lista de servicios. Cubrir un sistema operativo real exige adoptar una línea base publicada y tailorizarla (SP 800-70 Rev. 4, 4.3), con sus valores y su verificación automatizada (SCAP u otra); no se modela.
- **Quitar frente a deshabilitar:** SP 800-123 (4.2.1) prefiere quitar un servicio a deshabilitarlo, porque uno deshabilitado puede reactivarse por error; el patrón solo mide que no esté activo.
- **Verificación en el propio host:** el verificador corre en el host que mide; un host comprometido puede mentir sobre su configuración. La verificación remota, la atestación y la detección de intrusiones quedan fuera.
- **Dependencia de otros dominios:** la identidad real de los revisores y aprobadores (dominio 04), la protección del repositorio (dominio 07), la gestión de parches (capacidad vecina de este dominio) y el respaldo de configuración para la recuperación (dominio 13) no se modelan aquí.
- **`Baseline.md` y `contrato.json`:** son el material original; `contrato.json` numera sus pruebas (V01 a V03) con otro criterio que `casos.json` y `Baseline.md` guarda `no-in-example` como valor de `ssh_root_login`. No se alinearon para no romper sus enlaces e IDs.
- **OSA:** SP-001 (Client Module) y SP-002 (Server Module) se leyeron; ver «Estándares y fundamentos técnicos».
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Definir la línea base desde una guía publicada y adaptarla a la organización, con la revisión de otra persona.
2. Firmarla, versionarla y marcar la versión aprobada y vigente.
3. Aplicarla con prueba de acceso antes de confirmar y con reversión.
4. Verificar la configuración efectiva de forma periódica, con un plazo máximo desde la última verificación.
5. Registrar las excepciones con motivo, aprobador distinto y vencimiento, y abrir una tarea con responsable y plazo por cada drift.
6. Definir la respuesta al origen y los nueve campos del evento, sin credenciales ni tokens.
7. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-6, CM-6(1), CM-6(2), CM-3, CM-3(2), CM-2, CM-5, CM-7, AC-6(2), AC-5, SI-7, CA-7, AU-3, AU-12 y SI-11. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov no se leyó.
- [NIST SP 800-123](https://csrc.nist.gov/pubs/sp/800/123/final): Guide to General Server Security (julio de 2008). La página de csrc.nist.gov se leyó (resumen); el texto de las secciones 4.1, 4.2.1, 4.2.2 y 6.2.3 se leyó en el PDF que enlaza, alojado en nvlpubs.nist.gov (el PDF se obtuvo de la ruta de publicaciones antiguas de ese host); las demás secciones no se leyeron completas.
- [NIST SP 800-128](https://csrc.nist.gov/pubs/sp/800/128/upd1/final): Guide for Security-Focused Configuration Management of Information Systems (agosto de 2011, con actualizaciones de octubre de 2019). La página de csrc.nist.gov se leyó (resumen); el texto se leyó en el PDF que enlaza, alojado en nvlpubs.nist.gov (secciones 2.2.4, 2.3.7, 2.3.8, 2.3.10 y 3.1.1; los demás capítulos y los apéndices no se leyeron completos).
- [NIST SP 800-70 Rev. 4](https://csrc.nist.gov/pubs/sp/800/70/r4/final) (retirada; reemplazada por la [Rev. 5](https://csrc.nist.gov/pubs/sp/800/70/r5/final)): National Checklist Program for IT Products (febrero de 2018). Las páginas de csrc.nist.gov de ambas revisiones se leyeron (resumen); el texto de la Rev. 4 se leyó en el PDF que enlaza, alojado en nvlpubs.nist.gov (secciones 2.2, 4.3 y 4.4). El texto de la Rev. 5 no se leyó.
- [OSA SP-001 Client Module](../../../../osa/patterns/sp-001.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-001/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)) y [OSA SP-002 Server Module](../../../../osa/patterns/sp-002.md): no hay una tarjeta de OSA sobre líneas base de sistema operativo; estas dos listan amenazas con sus controles NIST, sin cláusulas. Correspondencia: SP-001 T-CM-007 y SP-002 T-SM-008 (deriva de configuración y cambios no autorizados; CM-02, CM-03, CM-04, CM-06, CA-07) con «Verificación de la configuración efectiva» (V02), «Antigüedad máxima de la verificación de drift» (V10), «Diferencia no clasificada cuenta como drift» (V11), «Excepciones con vencimiento» (V07) y «Revisión independiente del cambio de línea base» (V06); SP-001 T-CM-004 (acceso no autorizado y escalada de privilegios; AC-03, AC-06, AC-05, CM-05) con «Acceso directo de root denegado» (V01), solo en parte; SP-001 T-CM-001 (CM-07, menor funcionalidad) con «Servicios innecesarios deshabilitados» (V14), solo en parte. Sin correspondencia con V03, V04, V05, V08, V09, V12, V13, V15 y V16.
- Los demás valores (vigencia de las excepciones, antigüedad de la verificación, plazo de remediación, lista de servicios) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las páginas de csrc.nist.gov de SP 800-123, 800-128 y 800-70 (resumen) y el catálogo OSCAL local. Current/Target/GAP corporativos no establecidos.
