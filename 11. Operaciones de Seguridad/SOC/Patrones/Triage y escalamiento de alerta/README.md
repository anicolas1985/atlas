# Triage y escalamiento de alerta

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Una alerta pasa por enriquecimiento, clasificación, plazos y escalamiento hasta una decisión registrada; no prescribe una plataforma de SIEM o SOAR.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-27, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Recepción, enriquecimiento, clasificación, plazos de atención, escalamiento y cierre de alertas de seguridad en un SOC |
| Alcance ampliado (versión 0.2) | Validación de la alerta como dato no confiable, agrupación de alertas repetidas, baja de prioridad con motivo y aprobación de otra persona (de un solo uso y con vencimiento), escalamiento una sola vez por alerta y nivel, notificación de los P1 a la dirección por un canal acordado y dentro de un plazo, criterios de declaración de incidente con traspaso de la referencia y no de la carga, y registro de casos con ocho campos |
| Fuera de alcance | Detección (reglas y analítica), respuesta técnica a un incidente confirmado y comunicación de crisis |
| Fuera de alcance ampliado (versión 0.2) | El SIEM, el sistema de guardia y la cola de casos reales; el proceso de respuesta que recibe el traspaso; el proceso de recepción y escalamiento de hallazgos de producto del dominio 02; la contención de cualquier sistema o cuenta; la comunicación a reguladores y terceros |

## Aplicabilidad

**Úsalo cuando:** un SOC recibe más alertas de las que puede revisar y necesita criterios comunes de prioridad, plazos y escalamiento.

**No lo uses (o adáptalo) cuando:** el volumen es muy bajo y lo gestiona una sola persona con un registro simple, o el proceso ya está cubierto por un servicio gestionado con acuerdos de servicio propios.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Llega una alerta de inicio de sesión desde un país inusual un viernes por la tarde. El analista de turno la deja «para después» porque hay otras cincuenta; no hay un plazo ni a quién subirla. El lunes se descubre que era una cuenta de administración comprometida y que el atacante estuvo tres días dentro.

**La idea.** Cada alerta se valida como dato no confiable, se enriquece con contexto, se clasifica por impacto y confianza y recibe un plazo de atención según su prioridad. Si el plazo vence o la prioridad es alta, escala a una persona concreta, una sola vez por nivel; bajar una prioridad exige una aprobación de otra persona, y toda decisión (incluido «falso positivo») queda registrada con su motivo.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Llega la alerta**

La alerta se trata como dato no confiable y entra a la cola con plazo.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph DET["Detección<br/>&nbsp;"]
  D[("🚨 Fuente de detección<br/>las alertas son datos no confiables")]
 end
 subgraph TRI["Triage<br/>&nbsp;"]
  T["📥 Cola de triage<br/>prioridad y plazo"]
 end
 D -->|"F01 · alerta"| T
 style DET fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style TRI fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Fuente de detección → Cola de triage | Alerta | regla, activo, hora | 🔒 dato no confiable | Es dato no confiable |

**2. Se enriquece y se prioriza**

Contexto del activo y del usuario; prioridad según criticidad.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph TRI["Triage<br/>&nbsp;"]
  T["📥 Cola de triage<br/>prioridad y plazo"]
  E[("🔎 Enriquecimiento<br/>activo y usuario")]
 end
 subgraph ANA["Análisis y escalamiento<br/>&nbsp;"]
  A(["🧑‍💻 Analista"])
 end
 T -->|"F02 · contexto del activo y del usuario"| E
 T -->|"F03 · alerta enriquecida con prioridad y plazo"| A
 A -->|"F10 · ajuste de prioridad"| T
 style TRI fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style ANA fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Cola de triage → Enriquecimiento | Consulta de contexto | activo, usuario | 🔒 interno | Sin contexto sube la prioridad |
| F03 | Cola de triage → Analista | Asignación | caso, prioridad, plazo | 🔒 interno | El plazo es obligatorio |
| F10 | Analista → Cola de triage | Cambio de prioridad | caso, prioridad nueva, motivo, aprobación | 🔒 interno | Bajar la prioridad exige motivo y una aprobación de otra persona, de un solo uso y vigente. |

**3. Se analiza, se escala o se cierra**

El analista decide; el escalamiento lleva evidencia; todo cierre tiene motivo.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ANA["Análisis y escalamiento<br/>&nbsp;"]
  A(["🧑‍💻 Analista"])
  X["📟 Escalamiento y guardia"]
 end
 subgraph OPS["Registro<br/>&nbsp;"]
  L[("🗄️ Registro de casos")]
 end
 subgraph GES["Dirección y respuesta<br/>&nbsp;"]
  DIR(["🏛 Dirección<br/>recibe los P1"])
  IRN{{"🚒 Respuesta a incidentes<br/>otra capacidad"}}
 end
 subgraph MEJ["Mejora de la detección<br/>&nbsp;"]
  FB[/"🔁 Retroalimentación a detección<br/>motivos de cierre"/]
 end
 A -->|"F04 · escalamiento con evidencia"| X
 X -->|"F07 · notificación de P1 🔒"| DIR
 X -->|"F08 · declaración y traspaso del incidente 🔒"| IRN
 X -.->|"F05 · decisión y responsable"| L
 A -.->|"F06 · cierre con motivo"| L
 L -->|"F09 · motivos de cierre a detección"| FB
 style ANA fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 style GES fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style MEJ fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#d97706,stroke-width:1.6px
 linkStyle 4 stroke:#d97706,stroke-width:1.6px
 linkStyle 5 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F04 | Analista → Escalamiento y guardia | Escalamiento | caso, evidencia | 🔒 interno | La evidencia acompaña al caso |
| F07 | Escalamiento y guardia → Dirección | Aviso a la dirección | caso, prioridad, resumen | 🔒 interno | El aviso va por el canal acordado, dentro del plazo y sin el contenido sensible del caso. |
| F08 | Escalamiento y guardia → Respuesta a incidentes | Traspaso a respuesta | caso, criterio, referencia a la evidencia | 🔒 evidencia sensible | Se declara solo con un criterio definido y se traspasa la referencia, no la carga. |
| F05 | Escalamiento y guardia → Registro de casos | Registro | decisión, responsable | 🔒 interno | Todo escalamiento queda trazado |
| F06 | Analista → Registro de casos | Registro | motivo de cierre | 🔒 interno | Sin motivo no se cierra |
| F09 | Registro de casos → Retroalimentación a detección | Retroalimentación | regla, motivo, conteo | 🔒 interno | Detección recibe la regla y el motivo agregados, sin la carga. |

_Zonas: 🟥 Zona no confiable · 🟩 Aplicación · 🟦 Identidad · ⬜ Observabilidad · 🟨 Gobierno y decisión. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_D as 🚨 Fuente de detección<br/>las alertas son datos no confiables
 participant n_T as 📥 Cola de triage<br/>prioridad y plazo
 participant n_E as 🔎 Enriquecimiento<br/>activo y usuario
 actor n_A as 🧑‍💻 Analista
 participant n_X as 📟 Escalamiento y guardia
 participant n_L as 🗄️ Registro de casos
 actor n_DIR as 🏛 Dirección<br/>recibe los P1
 participant n_IRN as 🚒 Respuesta a incidentes<br/>otra capacidad
 participant n_FB as 🔁 Retroalimentación a detección<br/>motivos de cierre
 rect rgb(224,242,254)
 Note over n_D,n_T: 1. Llega la alerta
 n_D->>n_T: F01 · alerta
 end
 rect rgb(236,253,245)
 Note over n_T,n_A: 2. Se enriquece y se prioriza
 n_T->>n_E: F02 · contexto del activo y del usuario
 n_T->>n_A: F03 · alerta enriquecida con prioridad y plazo
 n_A->>n_T: F10 · ajuste de prioridad
 end
 rect rgb(255,244,229)
 Note over n_A,n_FB: 3. Se analiza, se escala o se cierra
 n_A->>n_X: F04 · escalamiento con evidencia
 n_X->>n_DIR: F07 · notificación de P1 🔒
 n_X->>n_IRN: F08 · declaración y traspaso del incidente 🔒
 n_X-->>n_L: F05 · decisión y responsable
 n_A-->>n_L: F06 · cierre con motivo
 n_L->>n_FB: F09 · motivos de cierre a detección
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una alerta

La fuente de detección envía una alerta (F01). La cola la trata como un dato no confiable: la acepta solo de una fuente registrada y con los campos requeridos, y su texto nunca cambia la prioridad ni el dueño (V09). Si es repetida de la misma regla y el mismo activo dentro de la ventana, se agrupa en el caso abierto con su conteo (V13). Antes de priorizar, consulta el contexto del activo y del usuario (F02); sin contexto, lo marca y sube la prioridad un nivel (V02). Calcula la prioridad por impacto y confianza, asigna un dueño y un plazo (F03, V01, V03). Bajar la prioridad después exige un motivo y la aprobación de otra persona, de un solo uso y vigente (F10, V12). Si el plazo vence, el escalamiento avisa a la persona del nivel siguiente, de guardia fuera de horario, una sola vez por alerta y nivel (F04, V04, V05, V11). Un P1 se notifica a la dirección por el canal acordado y dentro del plazo, sin la carga (F07, V08). El analista declara un incidente solo si se cumple un criterio definido y traspasa la referencia a la evidencia a respuesta a incidentes (F08, V10). Cada decisión deja un registro de ocho campos sin credenciales ni carga completa (F05, V07, V14); el cierre exige un motivo y un falso positivo vuelve a detección (F06, F09, V06).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Recibir con dueño"]
  direction TB
  sp1[" "]:::sep
  c1_1["Alerta sin dueño no permitida"]:::ctl
  c1_2["Alerta validada como dato no confiable"]:::ctl
  c1_3["Agrupación de alertas repetidas"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3
 end
 subgraph S2["2 · Enriquecer"]
  direction TB
  sp2[" "]:::sep
  c2_1["Enriquecimiento previo al triage"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Priorizar con plazo"]
  direction TB
  sp3[" "]:::sep
  c3_1["Plazos por prioridad"]:::ctl
  c3_2["Bajar la prioridad con justificación y aprobación"]:::ctl
  c3_3["Aprobación de un solo uso y con vencimiento"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
 end
 subgraph S4["4 · Escalar a una persona"]
  direction TB
  sp4[" "]:::sep
  c4_1["Escalamiento automático"]:::ctl
  c4_2["Responsable nombrado y guardia"]:::ctl
  c4_3["Escalamiento idempotente por alerta y nivel"]:::ctl
  c4_4["Notificación a la dirección en P1"]:::ctl
  c4_5["Criterios de declaración de incidente"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3 ~~~ c4_4 ~~~ c4_5
 end
 subgraph S5["5 · Cerrar con motivo"]
  direction TB
  sp5[" "]:::sep
  c5_1["Motivo de cierre obligatorio"]:::ctl
  c5_2["Datos excluidos del registro"]:::ctl
  c5_3["Campos del registro de casos"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c4_5 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v14" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Alertas perdidas o sin dueño"]:::amen
  g1_2["Una alerta falsa de una fuente no registrada entra a la cola"]:::amen
  g1_3["El texto de una alerta pide cambiar su prioridad o su dueño"]:::amen
  g1_4["Una avalancha de alertas repetidas satura la cola"]:::amen
  g1_5["Prioridad baja por falta de contexto"]:::amen
  g1_6["Una alerta crítica espera detrás de otras de baja prioridad"]:::amen
  g1_7["Se baja la prioridad de un P1 sin motivo ni aprobación"]:::amen
  g1_8["Una aprobación usada o vencida se reutiliza para bajar otra alerta"]:::amen
  g1_9["El plazo vence y nadie escala"]:::amen
  g1_10["Escalamiento sin persona responsable"]:::amen
  g1_11["Cada revisión repite el aviso y la guardia se satura"]:::amen
  g1_12["El aviso de un P1 llega por un canal no acordado y expone el caso"]:::amen
  g1_13["La dirección se entera tarde de un incidente grave"]:::amen
  g1_14["No se sabe por qué se declaró o no se declaró un incidente"]:::amen
  g1_15["El traspaso copia la carga completa y datos sensibles"]:::amen
  g1_16["Decisiones sin registro"]:::amen
  g1_17["El registro guarda credenciales, la carga completa o datos personales"]:::amen
  g1_18["Cierres sin motivo que impiden mejorar la detección"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14 ~~~ g1_15 ~~~ g1_16 ~~~ g1_17 ~~~ g1_18
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-61 Rev.3 con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · IR-4"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · IR-5"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · IR-6"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · SI-10"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_15 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_16 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_17 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_18 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Recibir con dueño** — _¿Toda alerta queda en la cola y con un responsable?_<br>Si falla: alertas perdidas, falsas o ignoradas.
- **2 · Enriquecer** — _¿Qué activo, qué usuario y qué historial hay detrás?_<br>Si falla: se prioriza a ciegas.
- **3 · Priorizar con plazo** — _¿Cuál es el impacto, la confianza y cuánto tiempo hay?_<br>Si falla: lo crítico espera detrás de lo trivial.
- **4 · Escalar a una persona** — _¿Quién sigue si el plazo vence o la prioridad es alta?_<br>Si falla: nadie actúa a tiempo.
- **5 · Cerrar con motivo** — _¿La decisión queda registrada y mejora la detección?_<br>Si falla: no se aprende ni se audita.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Recibir con dueño | Alerta sin dueño no permitida | [Validacion.md#v01](Validacion.md#v01) |
|  | Alerta validada como dato no confiable | [Validacion.md#v09](Validacion.md#v09) |
|  | Agrupación de alertas repetidas | [Validacion.md#v13](Validacion.md#v13) |
| 2 · Enriquecer | Enriquecimiento previo al triage | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Priorizar con plazo | Plazos por prioridad | [Validacion.md#v03](Validacion.md#v03) |
|  | Bajar la prioridad con justificación y aprobación | [Validacion.md#v12](Validacion.md#v12) |
|  | Aprobación de un solo uso y con vencimiento | [Validacion.md#v12](Validacion.md#v12) |
| 4 · Escalar a una persona | Escalamiento automático | [Validacion.md#v04](Validacion.md#v04) |
|  | Responsable nombrado y guardia | [Validacion.md#v05](Validacion.md#v05) |
|  | Escalamiento idempotente por alerta y nivel | [Validacion.md#v11](Validacion.md#v11) |
|  | Notificación a la dirección en P1 | [Validacion.md#v08](Validacion.md#v08) |
|  | Criterios de declaración de incidente | [Validacion.md#v10](Validacion.md#v10) |
| 5 · Cerrar con motivo | Motivo de cierre obligatorio | [Validacion.md#v06](Validacion.md#v06) |
|  | Datos excluidos del registro | [Validacion.md#v07](Validacion.md#v07) |
|  | Campos del registro de casos | [Validacion.md#v14](Validacion.md#v14) |

**Riesgos cubiertos:** [Alertas perdidas o sin dueño](Validacion.md#v01) · [Una alerta falsa de una fuente no registrada entra a la cola](Validacion.md#v09) · [El texto de una alerta pide cambiar su prioridad o su dueño](Validacion.md#v09) · [Una avalancha de alertas repetidas satura la cola](Validacion.md#v13) · [Prioridad baja por falta de contexto](Validacion.md#v02) · [Una alerta crítica espera detrás de otras de baja prioridad](Validacion.md#v03) · [Se baja la prioridad de un P1 sin motivo ni aprobación](Validacion.md#v12) · [Una aprobación usada o vencida se reutiliza para bajar otra alerta](Validacion.md#v12) · [El plazo vence y nadie escala](Validacion.md#v04) · [Escalamiento sin persona responsable](Validacion.md#v05) · [Cada revisión repite el aviso y la guardia se satura](Validacion.md#v11) · [El aviso de un P1 llega por un canal no acordado y expone el caso](Validacion.md#v08) · [La dirección se entera tarde de un incidente grave](Validacion.md#v08) · [No se sabe por qué se declaró o no se declaró un incidente](Validacion.md#v10) · [El traspaso copia la carga completa y datos sensibles](Validacion.md#v07) · [Decisiones sin registro](Validacion.md#v14) · [El registro guarda credenciales, la carga completa o datos personales](Validacion.md#v07) · [Cierres sin motivo que impiden mejorar la detección](Validacion.md#v06)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-61 Rev.3 con su texto):** [NIST SP 800-53 Rev.5 · IR-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | R · Repudio | Alertas perdidas o sin dueño | Toda alerta entra a la cola con dueño | Alerta sin dueño no permitida | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Una alerta falsa de una fuente no registrada entra a la cola | Aceptar solo alertas de fuentes registradas y con los campos requeridos | Alerta validada como dato no confiable | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | El texto de una alerta pide cambiar su prioridad o su dueño | Tratar el texto como un dato: la prioridad y el dueño salen de campos estructurados | Alerta validada como dato no confiable | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F01 | D · Denegación de servicio | Una avalancha de alertas repetidas satura la cola | Agrupar las alertas repetidas por regla y activo dentro de una ventana | Agrupación de alertas repetidas | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | Prioridad baja por falta de contexto | Enriquecimiento previo a la prioridad; falta de contexto se marca | Enriquecimiento previo al triage | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F03 | D · Denegación de servicio | Una alerta crítica espera detrás de otras de baja prioridad | Prioridad por impacto y confianza con plazo por nivel | Plazos por prioridad | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F10 | T · Manipulación | Se baja la prioridad de un P1 sin motivo ni aprobación | Exigir motivo y la aprobación de otra persona para bajar la prioridad | Bajar la prioridad con justificación y aprobación | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F10 | T · Manipulación | Una aprobación usada o vencida se reutiliza para bajar otra alerta | La aprobación sirve una vez y vence | Aprobación de un solo uso y con vencimiento | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F04 | D · Denegación de servicio | El plazo vence y nadie escala | Escalamiento automático al vencer el plazo | Escalamiento automático | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | R · Repudio | Escalamiento sin persona responsable | Responsable nombrado y guardia | Responsable nombrado y guardia | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F04 | D · Denegación de servicio | Cada revisión repite el aviso y la guardia se satura | Un aviso por alerta y nivel | Escalamiento idempotente por alerta y nivel | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F07 | I · Divulgación de información | El aviso de un P1 llega por un canal no acordado y expone el caso | Enviar solo por el canal acordado y sin la carga | Notificación a la dirección en P1 | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F07 | D · Denegación de servicio | La dirección se entera tarde de un incidente grave | Plazo de notificación con alerta si se supera | Notificación a la dirección en P1 | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F08 | R · Repudio | No se sabe por qué se declaró o no se declaró un incidente | Declarar con un criterio definido y registrar la decisión con ese criterio | Criterios de declaración de incidente | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F08 | I · Divulgación de información | El traspaso copia la carga completa y datos sensibles | Traspasar la referencia a la evidencia, no la carga | Datos excluidos del registro | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F05 | R · Repudio | Decisiones sin registro | Registro de la decisión con responsable | Campos del registro de casos | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F05 | I · Divulgación de información | El registro guarda credenciales, la carga completa o datos personales | Excluir credenciales, carga completa y datos personales del registro | Datos excluidos del registro | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F06 | R · Repudio | Cierres sin motivo que impiden mejorar la detección | Motivo obligatorio y retroalimentación | Motivo de cierre obligatorio | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Etiquetas STRIDE.** Una alerta falsa de una fuente no registrada (F01) es suplantación. El texto de una alerta que intenta cambiar su prioridad, la prioridad que se baja sin aprobación y la aprobación reutilizada (F01, F10) afectan la integridad del triage, es decir manipulación. La falta de contexto (F02) altera la prioridad por datos incompletos. «Alertas sin dueño», «decisiones sin registro», «cierres sin motivo», «escalamiento sin responsable» y «por qué se declaró un incidente» (F01, F05, F06, F04, F08) son repudio. El aviso y el traspaso que exponen el caso y el registro con datos sensibles (F07, F08, F05) son divulgación. La avalancha de alertas, la alerta crítica que espera, el plazo vencido, el aviso repetido y la notificación tardía (F01, F03, F04, F07) son denegación de servicio sobre la capacidad del SOC.

**Riesgos de proceso.** Varias filas no encajan del todo en la categoría STRIDE con que se etiquetan y se declaran aquí como riesgos de calidad del triage, no como ataques: la fila T de F02 (prioridad baja por falta de contexto), las filas R de F01, F04 y F06 (alertas sin dueño, escalamiento sin responsable y cierres sin motivo, que son defectos de proceso más que repudio en sentido estricto), las filas D de F01 (avalancha de alertas), F03 (la alerta crítica que espera), F04 (el plazo que vence sin escalar y el aviso repetido) y F07 (la notificación tardía), que describen la pérdida de utilidad del SOC por saturación o demora y no una denegación de servicio en sentido estricto, y la segunda fila T de F10 (la aprobación reutilizada, un defecto del ciclo de vida de la aprobación). Se mantienen con esa etiqueta porque cada una tiene mitigación, parámetro y caso.

**Filas conservadas, reasignadas y nuevas.** Se conservan las siete filas originales (F01 R con V01; F02 T con V02; F03 D con V03; F04 D con V04 y R con V05; F05 R, reasignada como se explica a continuación; F06 R con V06) y todos los parámetros existentes. La fila R de F05 «Decisiones sin registro» citaba «Datos excluidos del registro» (V07), que prueba otra cosa: ahora cita «Campos del registro de casos» (V14), y la divulgación en el registro pasa a una fila I que conserva V07. Son nuevas las demás filas, los flujos F07, F08, F09 y F10 y los nodos «Dirección», «Respuesta a incidentes» y «Retroalimentación a detección». El parámetro «Notificación a la dirección en P1» existía sin un flujo ni una amenaza que lo probaran: ahora tiene F07.

### Flujos sin análisis STRIDE

Un flujo, con razón declarada ([ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) y [ADR-010](../../../../.atlas/decisiones/ADR-010-lectura-de-flujos-sin-stride.md)):

- **F09 (motivos de cierre a detección):** retroalimentación interna que pasa de la zona del registro (observabilidad) a la de mejora de la detección (gobierno), ambas dentro de la organización y bajo el mismo operador, por lo que el cruce de zona no cambia quién emite ni quién recibe; lleva el identificador de la regla, el motivo y un conteo, sin identidades, secretos ni cargas. Riesgo residual: que detección no actúe sobre la retroalimentación, que es operación de Detection Engineering (otra capacidad) y solo se registra aquí.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Fuente de detección → Cola de triage | Alerta | regla, activo, hora | 🔒 dato no confiable | Es dato no confiable |
| F02 | Cola de triage → Enriquecimiento | Consulta de contexto | activo, usuario | 🔒 interno | Sin contexto sube la prioridad |
| F03 | Cola de triage → Analista | Asignación | caso, prioridad, plazo | 🔒 interno | El plazo es obligatorio |
| F10 | Analista → Cola de triage | Cambio de prioridad | caso, prioridad nueva, motivo, aprobación | 🔒 interno | Bajar la prioridad exige motivo y una aprobación de otra persona, de un solo uso y vigente. |
| F04 | Analista → Escalamiento y guardia | Escalamiento | caso, evidencia | 🔒 interno | La evidencia acompaña al caso |
| F07 | Escalamiento y guardia → Dirección | Aviso a la dirección | caso, prioridad, resumen | 🔒 interno | El aviso va por el canal acordado, dentro del plazo y sin el contenido sensible del caso. |
| F08 | Escalamiento y guardia → Respuesta a incidentes | Traspaso a respuesta | caso, criterio, referencia a la evidencia | 🔒 evidencia sensible | Se declara solo con un criterio definido y se traspasa la referencia, no la carga. |
| F05 | Escalamiento y guardia → Registro de casos | Registro | decisión, responsable | 🔒 interno | Todo escalamiento queda trazado |
| F06 | Analista → Registro de casos | Registro | motivo de cierre | 🔒 interno | Sin motivo no se cierra |
| F09 | Registro de casos → Retroalimentación a detección | Retroalimentación | regla, motivo, conteo | 🔒 interno | Detección recibe la regla y el motivo agregados, sin la carga. |
<!-- /atlas:interfaces -->

Ejemplo sintético de una alerta enriquecida (los valores son ficticios):

```json
{"alert_id": "al-001", "rule": "login-geo-anomaly", "asset_criticality": "alta", "user_role": "administrador", "priority": "P1", "sla_minutes": 15, "owner": "<rol-redacted>"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Alerta sin dueño no permitida | `toda alerta con dueño` | Cola de triage | [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · DE.AE-06 (R1 y R3): generar alertas y entregarlas al personal y a las herramientas de ciberseguridad y respuesta, como el SOC; considerar crear y asignar tickets automáticamente en el sistema de tickets cuando ocurran ciertos tipos de alertas (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-5: rastrear y documentar los incidentes, con el estado de cada uno y la información necesaria para el análisis (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V01 |
| Enriquecimiento previo al triage | `obligatorio` | Cola de triage | [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · DE.AE-07 (R1): integrar información de contexto actualizada, como los inventarios de activos, en el análisis de eventos adversos (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V02 |
| Plazos por prioridad | `P1 15 min, P2 60 min, P3 8 h, P4 24 h` | Cola de triage | [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MA-03 (R2): priorizar la rapidez de la respuesta de cada incidente según su alcance, su impacto probable, su carácter urgente y la disponibilidad de recursos (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MA (R1, R2 y N2): por la limitación de recursos los incidentes no deberían atenderse por orden de llegada; el triage, la priorización y la escalación deberían basarse en un conjunto de factores de evaluación de riesgo, como la criticidad del activo, el impacto funcional y el impacto en los datos (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MA-02 (R1): hacer una revisión preliminar de un nuevo informe de incidente para verificar que ocurrió un incidente y estimar su gravedad y el nivel de urgencia de la respuesta (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V03 |
| Escalamiento automático | `al vencer el plazo` | Escalamiento | [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MA-04 (N1 y R1): escalar suele significar aumentar recursos o plazos y elevar suele significar involucrar a un nivel superior de la dirección; se recomienda rastrear y validar el estado de todos los incidentes en curso para detectar los que necesitan más recursos o un cambio de estrategia (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V04 |
| Responsable nombrado y guardia | `requerido` | Escalamiento | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: implementar una capacidad de manejo de incidentes con preparación, detección y análisis, contención, erradicación y recuperación, y asegurar que el rigor, el alcance y los resultados sean comparables y predecibles (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MA-01 (C1): considerar designar un responsable del incidente para cada incidente (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Motivo de cierre obligatorio | `requerido` | Registro de casos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: incorporar las lecciones aprendidas de las actividades de manejo de incidentes en los procedimientos, la capacitación y las pruebas de respuesta, e implementar los cambios resultantes (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · DE.AE-08 (R1): aplicar los criterios de incidente a las características conocidas y supuestas de la actividad analizada y considerar los falsos positivos conocidos para decidir si se declara un incidente (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Notificación a la dirección en P1 | `activa, 30 min por el canal acordado` | Escalamiento | [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.CO-02 (R1 y R2): al analizar y priorizar un incidente, coordinar con las personas adecuadas dentro y fuera de la organización y seguir procedimientos que incluyan qué se informa a quién y cuándo (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MA-04 (N1 y R1): escalar suele significar aumentar recursos o plazos y elevar suele significar involucrar a un nivel superior de la dirección; se recomienda rastrear y validar el estado de todos los incidentes en curso para detectar los que necesitan más recursos o un cambio de estrategia (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-6: exigir que el personal informe los incidentes sospechosos a la capacidad de respuesta de la organización dentro de un plazo definido, e informar la información del incidente a las autoridades definidas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Datos excluidos del registro | `credenciales y carga completa` | Registro de casos | [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.AN-06 (R1 y N2): proteger la confidencialidad y la integridad de los registros de la respuesta, con acceso solo del personal autorizado, porque pueden contener información sensible, como vulnerabilidades explotadas y datos de usuarios (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Alerta validada como dato no confiable | `solo fuentes registradas y campos requeridos` | Cola de triage | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-10: comprobar la validez de las entradas, incluidos su sintaxis y su semántica, valores aceptables, longitud y rango (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MA-02 (R1): hacer una revisión preliminar de un nuevo informe de incidente para verificar que ocurrió un incidente y estimar su gravedad y el nivel de urgencia de la respuesta (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Criterios de declaración de incidente | `criterios definidos y decisión registrada` | Escalamiento | [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · DE.AE-08 (R1): aplicar los criterios de incidente a las características conocidas y supuestas de la actividad analizada y considerar los falsos positivos conocidos para decidir si se declara un incidente (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MA-02 (R1): hacer una revisión preliminar de un nuevo informe de incidente para verificar que ocurrió un incidente y estimar su gravedad y el nivel de urgencia de la respuesta (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Escalamiento idempotente por alerta y nivel | `una página por alerta y nivel` | Escalamiento | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Bajar la prioridad con justificación y aprobación | `motivo y aprobación de otra persona` | Cola de triage | [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MA (R1, R2 y N2): por la limitación de recursos los incidentes no deberían atenderse por orden de llegada; el triage, la priorización y la escalación deberían basarse en un conjunto de factores de evaluación de riesgo, como la criticidad del activo, el impacto funcional y el impacto en los datos (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: dividir funciones entre personas o roles distintos para reducir el riesgo de abuso de privilegios sin colusión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Aprobación de un solo uso y con vencimiento | `un uso y 3600 s (laboratorio)` | Cola de triage | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Agrupación de alertas repetidas | `por regla y activo, ventana de 600 s` | Cola de triage | [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · DE.AE-03 (R2): usar tecnología de correlación de eventos, como un SIEM o un SOAR, para reunir los datos relacionados que capturan varias fuentes (contrastada con el texto del documento, leído el 2026-12-27; apoyo parcial: trata de correlacionar eventos de varias fuentes, no de agrupar alertas repetidas) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
| Campos del registro de casos | `ocho campos` | Registro de casos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.AN-06 (N1): los hechos descubiertos y las acciones realizadas durante la respuesta se registran por distintos medios, como un cuaderno, grabaciones o el registro automático de sesiones (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-5: rastrear y documentar los incidentes, con el estado de cada uno y la información necesaria para el análisis (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V14 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

El catálogo OSCAL 5.2.0 (copia local) se leyó el 2026-12-27 para IR-4, IR-5, IR-6, SI-10, AC-5 y AU-3. Se extrajo el texto del PDF de NIST SP 800-61 Rev. 3 (abril de 2025) y se leyeron las filas citadas de su tabla de recomendaciones (DE.AE-03, DE.AE-06, DE.AE-07, DE.AE-08, RS.MA, RS.MA-01 a RS.MA-04, RS.AN-06 y RS.CO-02); la página de csrc.nist.gov no se leyó. No se leyó SP 800-92 ni MITRE ATT&CK para este patrón. Las citas dicen qué texto se leyó y qué no cubre.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Alerta sin dueño no permitida | DE.AE-06 sugiere considerar crear y asignar tickets de forma automática y entregar las alertas al SOC; IR-5 pide rastrear y documentar los incidentes. **Hipótesis:** que no haya alertas sin dueño es criterio del patrón |
| Enriquecimiento previo al triage | DE.AE-07 pide integrar información de contexto, como los inventarios de activos, en el análisis. **Hipótesis:** ninguna dice qué prioridad dar a una alerta cuando falta el contexto; subir un nivel es del patrón |
| Plazos por prioridad | RS.MA-03 pide priorizar la rapidez de la respuesta según alcance, impacto probable, urgencia y recursos; RS.MA dice que los incidentes no deberían atenderse por orden de llegada y que el triage se base en factores de riesgo como la criticidad del activo, el impacto funcional y el impacto en los datos; RS.MA-02 pide estimar gravedad y urgencia. **Hipótesis (valores):** los plazos 15 min, 60 min, 8 h y 24 h son del laboratorio; los factores que enumera SP 800-61r3 no incluyen la confianza de la alerta, que el patrón añade |
| Escalamiento automático | RS.MA-04 distingue escalar (más recursos o plazos) de elevar (más nivel de dirección) y pide rastrear el estado de los incidentes. **Hipótesis:** el escalamiento automático al vencer el plazo es del patrón |
| Responsable nombrado y guardia | IR-4 pide una capacidad de manejo de incidentes; RS.MA-01 sugiere designar un responsable para cada incidente. **Hipótesis:** ninguna trata de guardias fuera de horario; IR-4 no las menciona |
| Motivo de cierre obligatorio | IR-4 pide incorporar las lecciones aprendidas; DE.AE-08 pide considerar los falsos positivos conocidos. **Hipótesis:** el motivo obligatorio al cerrar y la retroalimentación a detección son del patrón |
| Notificación a la dirección en P1 | RS.CO-02 pide coordinar con quien corresponda y seguir procedimientos que digan qué se informa a quién y cuándo; RS.MA-04 describe elevar a la dirección; IR-6 trata del reporte de incidentes. **Hipótesis (valor):** los 30 min y el canal acordado son del laboratorio y del patrón |
| Datos excluidos del registro | RS.AN-06 pide proteger la confidencialidad e integridad de los registros de respuesta porque pueden contener información sensible; AU-3 dice qué contiene un registro. **Hipótesis:** la lista de exclusiones (credenciales, carga completa y datos personales) y traspasar solo la referencia son del patrón |
| Alerta validada como dato no confiable | SI-10 pide comprobar la validez de las entradas; RS.MA-02 pide verificar un informe antes de estimar su gravedad. **Hipótesis:** aceptar solo fuentes registradas y tratar el texto de la alerta como un dato son del patrón |
| Criterios de declaración de incidente | DE.AE-08 pide aplicar los criterios de incidente a las características conocidas y supuestas de la actividad y considerar los falsos positivos; RS.MA-02 pide verificar que ocurrió un incidente. **Parcial:** ninguna dice cómo registrar la decisión; registrar el criterio aplicado es del patrón |
| Escalamiento idempotente por alerta y nivel | **Hipótesis sin cita:** ninguna fuente leída trata de la repetición de avisos |
| Bajar la prioridad con justificación y aprobación | RS.MA pide que priorización y escalación se basen en factores de riesgo; AC-5 pide dividir funciones para reducir el riesgo de abuso. **Hipótesis:** exigir motivo y la aprobación de otra persona para bajar una prioridad es del patrón |
| Aprobación de un solo uso y con vencimiento | **Hipótesis sin cita:** ninguna fuente leída exige que una aprobación sirva una sola vez ni fija su vencimiento; los 3600 s son del laboratorio |
| Agrupación de alertas repetidas | DE.AE-03 sugiere usar un SIEM o un SOAR para reunir datos relacionados de varias fuentes. **Hipótesis:** agrupar por regla y activo en una ventana de 600 s es del patrón; OSA lo trata como fatiga de alertas (SP-031, T-SMR-008) sin fijar una regla |
| Campos del registro de casos | AU-3 y RS.AN-06 tratan de qué contiene un registro y de registrar las acciones de la respuesta; IR-5 pide rastrear y documentar. **Hipótesis (valor):** los ocho campos son del patrón; AU-3 no fija ocho |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Alerta sin dueño no permitida | `toda alerta con dueño` | toda alerta entra a la cola y tiene un responsable asignado | Alertas que nadie atiende. | Asignar a todo exige capacidad; puede requerir agrupar alertas repetitivas. DE.AE-06 menciona crear y asignar tickets de forma automática; que no haya alertas sin dueño es criterio del patrón. | V01 |
| Enriquecimiento previo al triage | `obligatorio` | enriquecer con criticidad del activo y rol del usuario antes de priorizar; si falta, se marca y la prioridad sube un nivel | Se priorizan alertas sin contexto. | Depende de inventarios y directorios actualizados. DE.AE-07 pide integrar contexto, no qué prioridad dar si falta. | V02 |
| Plazos por prioridad | `P1 15 min, P2 60 min, P3 8 h, P4 24 h` | un plazo de atención por nivel y una prioridad por impacto y confianza; los valores son hipótesis de laboratorio y deberían alinearse con el riesgo y los acuerdos de servicio | Alertas críticas esperan demasiado. | Plazos agresivos sin capacidad se incumplen y pierden credibilidad. SP 800-61r3 pide priorizar la rapidez, no fija plazos; los factores que enumera no incluyen la confianza de la alerta. | V03 |
| Escalamiento automático | `al vencer el plazo` | escalar de forma automática a la siguiente persona al vencer el plazo | Un plazo vencido pasa desapercibido. | Escalamientos excesivos si los plazos están mal calibrados. RS.MA-04 describe la escalación pero no que sea automática al vencer un plazo. | V04 |
| Responsable nombrado y guardia | `requerido` | cada escalamiento nombra a una persona y existe una guardia efectiva fuera de horario | Nadie actúa fuera de horario. | Costo de la guardia y fatiga del equipo. IR-4 pide una capacidad de manejo de incidentes y RS.MA-01 sugiere designar un responsable; ninguna trata de guardias fuera de horario. | V05 |
| Motivo de cierre obligatorio | `requerido` | todo cierre, incluido el falso positivo, lleva su motivo y retroalimenta a detección | El ruido de la detección nunca mejora. | Fricción al cerrar rápido; compensar con motivos predefinidos. IR-4 pide incorporar las lecciones aprendidas y DE.AE-08 considerar los falsos positivos conocidos; el motivo obligatorio al cerrar es del patrón. | V06 |
| Notificación a la dirección en P1 | `activa, 30 min por el canal acordado` | los P1 se comunican a la dirección con el canal acordado y dentro del plazo, sin el contenido sensible del caso | La dirección se entera tarde de un incidente grave, o por un canal que expone el caso. | Demasiados avisos desgastan el canal. Los 30 min son del laboratorio; SP 800-61r3 pide seguir procedimientos de qué se informa a quién y cuándo, sin fijar plazos. | V08 |
| Datos excluidos del registro | `credenciales y carga completa` | referenciar la evidencia, no copiarla; nunca credenciales ni datos personales completos; el traspaso a respuesta lleva la referencia y no la carga | El registro se vuelve otra copia de datos sensibles. | Menos detalle en el caso: se compensa con referencias a la evidencia. RS.AN-06 pide proteger los registros porque son sensibles; que no contengan credenciales ni la carga completa es criterio del patrón. | V07 |
| Alerta validada como dato no confiable | `solo fuentes registradas y campos requeridos` | la cola acepta alertas solo de fuentes registradas y con los campos requeridos; el texto de la alerta es un dato y nunca cambia su prioridad ni su dueño | Una alerta falsa entra a la cola o su texto altera cómo se trata. | Rechazar alertas de fuentes aún no registradas puede dejar fuera una detección legítima hasta darla de alta. SI-10 trata de validar entradas; que las alertas sean datos no confiables y las fuentes estén registradas es criterio del patrón. | V09 |
| Criterios de declaración de incidente | `criterios definidos y decisión registrada` | un incidente se declara solo cuando la alerta cumple un criterio definido, y la decisión queda registrada con el criterio aplicado | Se declaran incidentes sin criterio o no se declaran los que lo cumplen, y no se sabe por qué. | Criterios muy rígidos dejan fuera casos que un analista reconocería. DE.AE-08 pide aplicar criterios definidos; no dice cómo registrar la decisión. | V10 |
| Escalamiento idempotente por alerta y nivel | `una página por alerta y nivel` | repetir la revisión de plazos no repite el aviso: se avisa una vez por alerta y por nivel | Cada revisión repite la página y la guardia se satura. | Una sola página por nivel puede ocultar que la persona no respondió; el siguiente nivel cubre ese caso. Ninguna fuente leída trata de la idempotencia del escalamiento. | V11 |
| Bajar la prioridad con justificación y aprobación | `motivo y aprobación de otra persona` | bajar la prioridad de una alerta exige un motivo y la aprobación de una persona distinta de quien lo pide; subirla no exige aprobación | Un P1 se baja para cerrarlo rápido, por error o por abuso, y nadie lo ve. | Retrasa el cierre de falsos positivos evidentes. RS.MA pide decidir según factores de riesgo y AC-5 dividir funciones; exigir aprobación para bajar la prioridad es criterio del patrón. | V12 |
| Aprobación de un solo uso y con vencimiento | `un uso y 3600 s (laboratorio)` | cada aprobación sirve para un solo cambio de prioridad y vence; una aprobación usada o vencida se rechaza | Una aprobación antigua se reutiliza para bajar otra alerta. | Un vencimiento corto obliga a repetir la aprobación si el cambio se retrasa. Ninguna fuente leída fija que una aprobación sirva una vez ni su vencimiento. | V12 |
| Agrupación de alertas repetidas | `por regla y activo, ventana de 600 s` | las alertas repetidas de la misma regla sobre el mismo activo dentro de la ventana se agrupan en un caso con su conteo y el mismo dueño | Cada repetición abre otro caso y el SOC deja de mirarlos. | Agrupar demasiado oculta que el ataque continúa; el conteo del caso lo muestra. Los 600 s son del laboratorio. | V13 |
| Campos del registro de casos | `ocho campos` | cada decisión del triage deja un registro con hora, alerta, prioridad, rol del analista, decisión, motivo, cumplimiento del plazo y correlación | No se reconstruye quién decidió qué ni si se cumplió el plazo. | Más campos exigen cuidado para no registrar la carga de la alerta. AU-3 no fija ocho campos. | V14 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Cola de triage | [Parámetros del componente](config.yaml) | [Alerta sin dueño no permitida](Validacion.md#v01)<br>[Enriquecimiento previo al triage](Validacion.md#v02)<br>[Plazos por prioridad](Validacion.md#v03)<br>[Alerta validada como dato no confiable](Validacion.md#v09)<br>[Bajar la prioridad con justificación y aprobación](Validacion.md#v12)<br>[Aprobación de un solo uso y con vencimiento](Validacion.md#v12)<br>[Agrupación de alertas repetidas](Validacion.md#v13) |
| Escalamiento | [Parámetros del componente](config.yaml) | [Escalamiento automático](Validacion.md#v04)<br>[Responsable nombrado y guardia](Validacion.md#v05)<br>[Notificación a la dirección en P1](Validacion.md#v08)<br>[Criterios de declaración de incidente](Validacion.md#v10)<br>[Escalamiento idempotente por alerta y nivel](Validacion.md#v11) |
| Registro de casos | [Parámetros del componente](config.yaml) | [Motivo de cierre obligatorio](Validacion.md#v06)<br>[Datos excluidos del registro](Validacion.md#v07)<br>[Campos del registro de casos](Validacion.md#v14) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_triage_simulado.py`](pruebas/test_triage_simulado.py) | Criterio de V01 a V14 contra una cola de triage simulada en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), con alertas, activos, usuarios, guardias, aprobaciones y reloj sintéticos en memoria, y contra variantes defectuosas de `config.yaml`. No hay SIEM, SOC ni sistema de guardia reales, y ninguna prueba contiene ni ejecuta una acción sobre un sistema real. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1 y datos en memoria
```

## Operación y escenarios de fallo

- Cola saturada: se aplica la prioridad; lo de prioridad alta no espera detrás de lo de baja. Las alertas repetidas se agrupan en un caso con su conteo.
- Falta de contexto: la alerta se atiende con la información disponible, se marca y sube un nivel de prioridad; no se descarta.
- Plazo vencido sin atención: escala de forma automática a la persona siguiente, una sola vez por alerta y nivel.
- Fuera de horario: debe existir un responsable de guardia, nombrado; sin él, el plazo no es creíble.
- Alerta de una fuente no registrada o incompleta: se rechaza y queda registrada; darla de alta es un cambio aparte.
- Prioridad que se quiere bajar: exige motivo y la aprobación de otra persona, de un solo uso y vigente.

## Riesgo residual y límites

- **Calidad de la detección:** el triage no corrige reglas que generan demasiado ruido; hay que retroalimentar a detección.
- **Plazos y valores:** los plazos por prioridad, los 30 min de notificación a la dirección, la ventana de 600 s y los 3600 s de vigencia de la aprobación son hipótesis de laboratorio; deberían alinearse con el riesgo y los acuerdos de servicio de la organización.
- **Alcance:** no cubre la respuesta técnica a un incidente confirmado ni la contención. Ninguna prueba del patrón contiene, bloquea ni ejecuta una acción sobre un sistema, una red o un endpoint real.
- **Confianza de la alerta:** la clasificación por impacto y confianza es del patrón; SP 800-61r3 enumera otros factores (criticidad del activo, impacto funcional y en los datos, etapa de la actividad). La tabla de impacto por confianza del simulador es un modelo del laboratorio.
- **Aprobaciones:** el modelo comprueba que la aprobación exista, no se haya usado, no haya vencido y no sea de quien pide el cambio; que quien aprueba sea quien dice ser queda manual (V12).
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real. El simulador comprueba que `config.yaml` active las reglas del patrón, no que un SOC real las cumpla. Quedan manuales la cola y su capacidad reales (V01, V13), el inventario y el directorio reales (V02), los criterios reales de impacto y confianza (V03), el sistema real de escalamiento (V04, V11), la guardia real (V05), la recepción de la retroalimentación (V06), el registro y el traspaso reales (V07, V10, V14), el canal real de la dirección (V08), la autenticación real de las fuentes de alertas (V09) y la aprobación real (V12).
- **Dependencia con los dominios 02 y 12:** el mapa de dependencias de la ola (`.atlas/decisiones/evidencia/olas.md`) registra para este patrón dependencias con el dominio 02 (Personas y Concientización) y el dominio 12 (Respuesta a Incidentes). Según `.atlas/feature-02/retrieval/relaciones-transversales.json` (ADR-007), la relación con el dominio 02 es que `PAT-02-ESCALAMIENTO-DE-HALLAZGO-DE-PRODUCTO` complementa a este patrón (estado `propuesta_documentada`): ambos documentan clasificación, responsables y escalamiento, y la recepción de un hallazgo puede continuar con el triage de una alerta operativa. Este patrón no modela esa entrada. La relación con el dominio 12 es el traspaso del incidente declarado (F08), que el mismo archivo registra hacia `PAT-12-DECLARACION-Y-COORDINACION-DE-INCIDENTE`. Solo se registra; no se editó ningún patrón de esos dominios.
- **Dependencia con Detection Engineering:** la retroalimentación (F09) la consume la capacidad de detección. Solo se registra.
- **Supuestos:** hay una guardia efectiva, un registro de casos y acceso a contexto de activos y usuarios.
- **Citas:** no tuvieron revisión independiente.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`. Las filas anteriores de `Baseline.md` `triage_sla: severity-based` y `closure: evidence-required` eran marcadores genéricos: `triage_sla` no tenía respaldo en `config.yaml` y `closure: evidence-required` no era una clave de ese archivo, cuyo bloque `closure` ya existía con `reason_required` y `false_positive_feedback_to_detection`. Se retiraron al derivar el archivo. Los plazos por prioridad los cubre el bloque `sla` y el cierre con motivo lo cubre `closure.reason_required`. La fila `dedup` pasó de `alert-id` a `per-rule-asset-window` (agrupar por regla y activo dentro de una ventana de 600 s en lugar de por identificador de alerta), cambio que se describe en el parámetro «Agrupación de alertas repetidas».

## Adopción

1. Definir los niveles de prioridad y los criterios de impacto y confianza.
2. Fijar plazos de atención y cadena de escalamiento por prioridad, con guardia.
3. Registrar las fuentes de alertas que se aceptan y quién las da de alta.
4. Conectar el enriquecimiento con el inventario de activos y el directorio.
5. Definir los criterios de declaración de incidente y el traspaso a respuesta.
6. Acordar el canal y el plazo de notificación de los P1 a la dirección.
7. Definir quién aprueba el cambio a una prioridad menor.
8. Registrar toda decisión con su motivo, incluidos los falsos positivos.
9. Medir el cumplimiento de plazos y el ruido por regla, y retroalimentar a detección.
10. Ejecutar los casos de `Validacion.md` en un ejercicio de mesa y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final): respuesta a incidentes (abril de 2025). Se leyeron las recomendaciones citadas del PDF el 2026-12-27 (DE.AE-03, DE.AE-06, DE.AE-07, DE.AE-08, RS.MA, RS.MA-01 a RS.MA-04, RS.AN-06, RS.CO-02); la página de csrc.nist.gov no se leyó.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IR-4, IR-5, IR-6, SI-10, AC-5 y AU-3. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-27.
- [OSA SP-036 Incident Response](../../../../osa/patterns/sp-036.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-036/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)) y [OSA SP-031 Security Monitoring and Response](../../../../osa/patterns/sp-031.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-031/), misma licencia): se leyeron las tarjetas locales. No hay un patrón de OSA equivalente: SP-036 cubre el ciclo completo de respuesta (preparación, detección, triage, contención, erradicación y recuperación) y SP-031 la monitorización y la respuesta de extremo a extremo; ninguno trata del triage y el escalamiento de una alerta como patrón propio. Coinciden en IR-4, IR-5 e IR-6 (críticos en SP-036). SP-031 trae T-SMR-008 (fatiga de alertas que causa detecciones críticas perdidas; AU-07, IR-05, PM-14, AT-03), que se relaciona con la agrupación de alertas repetidas de este patrón.
- Los demás valores (los plazos, 30 min, 600 s, 3600 s, los ocho campos) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
