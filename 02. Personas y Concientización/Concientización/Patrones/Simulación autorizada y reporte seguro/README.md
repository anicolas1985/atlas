# Simulación autorizada y reporte seguro

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Los ejercicios de simulación de ataques se hacen con una cohorte aprobada, sin recolectar credenciales, y premian el reporte en lugar de castigar el clic.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-23, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Aprobación independiente del ejercicio, cohorte aprobada, plantilla con revisión legal y sin captura de credenciales ni marcas reales, aviso del programa, marca del ejercicio, canal de reporte que reenvía lo real a respuesta a incidentes, detención ante un incidente real, resultados agregados con tamaño mínimo y acceso por necesidad, uso no punitivo y retención limitada |
| Fuera de alcance | Capacitación técnica especializada, la herramienta que envía los mensajes y mide los clics, la base jurídica del tratamiento de datos de empleados, la evaluación de impacto sobre la protección de datos y las medidas disciplinarias |

## Aplicabilidad

**Úsalo cuando:** se quiere medir y mejorar la reacción de las personas ante engaños sin dañarlas ni vigilarlas individualmente.

**No lo uses (o adáptalo) cuando:** no hay autorización ni un canal para reportar mensajes sospechosos, no hay una persona que apruebe distinta de quien opera la plataforma, o la cohorte es tan pequeña que cualquier resultado identifica a una persona. Este patrón no envía ni modela mensajes reales: describe los controles alrededor de un ejercicio, y sus pruebas usan un simulador en memoria.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un ejercicio de correo falso engaña a medio equipo y se publica una lista con los nombres de quienes hicieron clic. Esas personas dejan de reportar por miedo, y el ejercicio siguiente no mide nada: nadie se atreve a informar. Mientras tanto, un mensaje real llega durante el ejercicio, alguien lo reporta y nadie lo distingue del simulacro.

**La idea.** Un responsable distinto de quien lo pide aprueba el ejercicio, su cohorte y su plantilla (revisada por Legal, sin marcas reales ni captura de credenciales), y el programa se avisa antes. La plataforma envía un mensaje con una marca a la cohorte aprobada. Quien sospecha lo reporta por un canal que valida la marca: lo que no es un ejercicio registrado va a respuesta a incidentes, que puede detener el ejercicio. El analista del programa agrega los resultados por cohorte, sin identidades y por encima de un mínimo, los usa para mejorar la formación y no para sancionar, y los datos individuales se eliminan pronto.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**0. Se aprueba el ejercicio y se avisa del programa**

Un responsable distinto de quien lo solicita aprueba el ejercicio, su cohorte y su plantilla; el programa se avisa a las personas antes del primer envío.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph PER["Personas (cohorte aprobada)<br/>&nbsp;"]
  U(["👤 Persona de la cohorte"])
  A["👤 Plataforma de formación<br/>envía el ejercicio"]
 end
 subgraph OPE["Operación del programa<br/>&nbsp;"]
  AP(["👤 Responsable de la aprobación"])
 end
 subgraph OPE["Operación del programa<br/>&nbsp;"]
  AP(["👤 Responsable de la aprobación"])
 end
 AP -->|"F08 · aprobar ejercicio y cohorte"| A
 A -->|"F09 · aviso del programa"| U
 style PER fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style OPE fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style OPE fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Responsable de la aprobación → Plataforma de formación | Aprobación de ejercicio | exercise_id, aprobador, cohort_id, template_id | 🔒 interno | El aprobador es distinto de quien solicita; la aprobación queda en el registro con su referencia |
| F09 | Plataforma de formación → Persona de la cohorte | Aviso general del programa | finalidad, uso de resultados, canal de reporte | interno | El aviso del programa está publicado antes del primer ejercicio y no fija la fecha de cada ejercicio |

**0. Se aprueba el ejercicio y se avisa del programa**

Un responsable distinto de quien lo solicita aprueba el ejercicio, su cohorte y su plantilla; el programa se avisa a las personas antes del primer envío.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph PER["Personas (cohorte aprobada)<br/>&nbsp;"]
  U(["👤 Persona de la cohorte"])
  A["👤 Plataforma de formación<br/>envía el ejercicio"]
 end
 subgraph OPE["Operación del programa<br/>&nbsp;"]
  AP(["👤 Responsable de la aprobación"])
 end
 subgraph OPE["Operación del programa<br/>&nbsp;"]
  AP(["👤 Responsable de la aprobación"])
 end
 AP -->|"F08 · aprobar ejercicio y cohorte"| A
 A -->|"F09 · aviso del programa"| U
 style PER fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style OPE fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style OPE fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Responsable de la aprobación → Plataforma de formación | Aprobación de ejercicio | exercise_id, aprobador, cohort_id, template_id | 🔒 interno | El aprobador es distinto de quien solicita; la aprobación queda en el registro con su referencia |
| F09 | Plataforma de formación → Persona de la cohorte | Aviso general del programa | finalidad, uso de resultados, canal de reporte | interno | El aviso del programa está publicado antes del primer ejercicio y no fija la fecha de cada ejercicio |

**1. Se envía el ejercicio a la cohorte aprobada**

La plataforma envía una plantilla que no pide contraseñas, solo a quienes están en la cohorte autorizada.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph PER["Personas (cohorte aprobada)<br/>&nbsp;"]
  A["👤 Plataforma de formación<br/>envía el ejercicio"]
 end
 subgraph PLA["Plataforma de formación<br/>&nbsp;"]
  B["🛡️ Canal de reporte<br/>destinatarios autorizados"]
  COH[/"✅ Cohorte aprobada"/]
  TPL[/"✉️ Plantilla sin captura de credenciales"/]
 end
 A -->|"F05 · validar destinatarios"| COH
 A -->|"F06 · cargar plantilla"| TPL
 A -->|"F01 · ejercicio y reporte"| B
 style PER fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style PLA fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Plataforma de formación → Cohorte aprobada | Consulta de cohorte | cohort_id, recipient_ref | 🔒 interno | Se rechaza un destinatario fuera de la cohorte |
| F06 | Plataforma de formación → Plantilla sin captura de credenciales | Lectura de plantilla | template_id, versión | 🔒 interno | La plantilla no contiene formulario de credenciales |
| F01 | Plataforma de formación → Canal de reporte | Correo de ejercicio y reporte interno | exercise_id, recipient_ref, template_id, event | 🔒 interno | La plataforma valida destinatarios autorizados y no pide contraseñas; el canal está etiquetado. |

**2. La persona reporta**

Quien sospecha usa el botón de reporte; el canal valida la marca del ejercicio, reenvía a respuesta a incidentes lo que no sea un ejercicio registrado y puede detener un ejercicio ante un incidente real.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph PER["Personas (cohorte aprobada)<br/>&nbsp;"]
  U(["👤 Persona de la cohorte"])
  A["👤 Plataforma de formación<br/>envía el ejercicio"]
 end
 subgraph PLA["Plataforma de formación<br/>&nbsp;"]
  B["🛡️ Canal de reporte<br/>destinatarios autorizados"]
 end
 subgraph RIN["Respuesta a incidentes (dominio 11)<br/>&nbsp;"]
  IR["🛡 Respuesta a incidentes"]
 end
 subgraph RIN["Respuesta a incidentes (dominio 11)<br/>&nbsp;"]
  IR["🛡 Respuesta a incidentes"]
 end
 U -->|"F07 · reportar mensaje"| B
 B -->|"F10 · reenviar reporte real"| IR
 IR -->|"F13 · detener ejercicio"| A
 B -->|"F03 · resultado"| A
 style PER fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style PLA fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style RIN fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style RIN fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Persona de la cohorte → Canal de reporte | Reporte de mensaje | exercise_id, evento, elapsed_seconds | 🔒 interno | El canal etiqueta el reporte y no expone al usuario |
| F10 | Canal de reporte → Respuesta a incidentes | Reenvío de reporte a respuesta a incidentes | mensaje_id, referencia de quien reporta, clasificación | 🔒 interno; datos personales mínimos | Todo reporte sin ejercicio registrado se reenvía; el reporte de un ejercicio no |
| F13 | Respuesta a incidentes → Plataforma de formación | Orden de detención | exercise_id, origen | 🔒 interno | Solo respuesta a incidentes detiene un ejercicio y el envío se rechaza hasta la reanudación |
| F03 | Canal de reporte → Plataforma de formación | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Se aprende en agregado**

Los resultados se agrupan por cohorte, sin exponer identidades, solo los consulta el analista del programa y los datos individuales se eliminan al cumplirse su finalidad.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph PLA["Plataforma de formación<br/>&nbsp;"]
  B["🛡️ Canal de reporte<br/>destinatarios autorizados"]
 end
 subgraph APR["Aprendizaje agregado<br/>&nbsp;"]
  C[("⚙️ Gestor de aprendizaje<br/>resultados agregados")]
  L[("🗄️ Registro protegido")]
 end
 subgraph OPE["Operación del programa<br/>&nbsp;"]
  AN(["👤 Analista del programa"])
 end
 subgraph OPE["Operación del programa<br/>&nbsp;"]
  AN(["👤 Analista del programa"])
 end
 B -->|"F02 · aprendizaje agregado"| C
 B -.->|"F04 · decisión y correlación"| L
 AN -->|"F11 · consultar resultados"| C
 AN -->|"F12 · purgar datos vencidos"| C
 style PLA fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style APR fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 style OPE fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style OPE fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Canal de reporte → Gestor de aprendizaje | Registro agregado de aprendizaje | exercise_id, reported, elapsed_seconds, cohort | 🔒 interno | El analista separa las identidades de los agregados y restringe el acceso. |
| F04 | Canal de reporte → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F11 | Analista del programa → Gestor de aprendizaje | Consulta de resultados agregados | exercise_id, cohort, enviados, reportados | 🔒 interno | Solo el analista del programa consulta; la respuesta es agregada y rechaza una cohorte menor al mínimo |
| F12 | Analista del programa → Gestor de aprendizaje | Purga de datos individuales | exercise_id, día de corte | 🔒 interno; datos personales mínimos | La purga elimina los datos individuales al cerrar el ejercicio o pasar el máximo y conserva el agregado |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟪 Datos · 🟦 Identidad · 🟨 Gobierno y decisión. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F13 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 actor n_U as 👤 Persona de la cohorte
 participant n_A as 👤 Plataforma de formación<br/>envía el ejercicio
 participant n_B as 🛡️ Canal de reporte<br/>destinatarios autorizados
 participant n_COH as ✅ Cohorte aprobada
 participant n_TPL as ✉️ Plantilla sin captura de credenciales
 participant n_C as ⚙️ Gestor de aprendizaje<br/>resultados agregados
 participant n_L as 🗄️ Registro protegido
 actor n_AP as 👤 Responsable de la aprobación
 actor n_AN as 👤 Analista del programa
 participant n_IR as 🛡 Respuesta a incidentes
 actor n_AP as 👤 Responsable de la aprobación
 actor n_AN as 👤 Analista del programa
 participant n_IR as 🛡 Respuesta a incidentes
 rect rgb(224,242,254)
 Note over n_U,n_AP: 0. Se aprueba el ejercicio y se avisa del programa
 n_AP->>n_A: F08 · aprobar ejercicio y cohorte
 n_A->>n_U: F09 · aviso del programa
 end
 rect rgb(236,253,245)
 Note over n_U,n_AP: 0. Se aprueba el ejercicio y se avisa del programa
 n_AP->>n_A: F08 · aprobar ejercicio y cohorte
 n_A->>n_U: F09 · aviso del programa
 end
 rect rgb(255,244,229)
 Note over n_A,n_TPL: 1. Se envía el ejercicio a la cohorte aprobada
 n_A->>n_COH: F05 · validar destinatarios
 n_A->>n_TPL: F06 · cargar plantilla
 n_A->>n_B: F01 · ejercicio y reporte
 end
 rect rgb(245,243,255)
 Note over n_U,n_IR: 2. La persona reporta
 n_U->>n_B: F07 · reportar mensaje
 n_B->>n_IR: F10 · reenviar reporte real
 n_IR->>n_A: F13 · detener ejercicio
 n_B->>n_A: F03 · resultado
 end
 rect rgb(241,245,249)
 Note over n_B,n_AN: 3. Se aprende en agregado
 n_B->>n_C: F02 · aprendizaje agregado
 n_B-->>n_L: F04 · decisión y correlación
 n_AN->>n_C: F11 · consultar resultados
 n_AN->>n_C: F12 · purgar datos vencidos
 end
```
<!-- /atlas:secuencia -->

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Autorizar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Cohorte aprobada"]:::ctl
  c1_2["Aprobación independiente del ejercicio"]:::ctl
  c1_3["Aviso del programa de ejercicios"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3
 end
 subgraph S2["2 · Simular sin daño"]
  direction TB
  sp2[" "]:::sep
  c2_1["Captura de credenciales deshabilitada"]:::ctl
  c2_2["Revisión legal de la plantilla"]:::ctl
  c2_3["Marca de identificación del ejercicio"]:::ctl
  c2_4["Detención ante incidente real"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3 ~~~ c2_4
 end
 subgraph S3["3 · Reportar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Reporte real reenviado a respuesta a incidentes"]:::ctl
  c3_2["Respuesta mínima al origen"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Aprender"]
  direction TB
  sp4[" "]:::sep
  c4_1["Resultados agregados sin identidades"]:::ctl
  c4_2["Tamaño mínimo de cohorte"]:::ctl
  c4_3["Uso no punitivo de los resultados"]:::ctl
  c4_4["Acceso a resultados por necesidad"]:::ctl
  c4_5["Retención definida por finalidad"]:::ctl
  c4_6["Retención máxima en días"]:::ctl
  c4_7["Datos excluidos del registro"]:::ctl
  c4_8["Campos del evento de decisión"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3 ~~~ c4_4 ~~~ c4_5 ~~~ c4_6 ~~~ c4_7 ~~~ c4_8
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c2_4 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v16" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c4_5 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_6 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c4_7 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_8 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v17" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["El ejercicio captura credenciales reales"]:::amen
  g1_2["Se envía a personas fuera de la cohorte"]:::amen
  g1_3["Se publican nombres de quienes fallaron"]:::amen
  g1_4["Se usan datos para sancionar"]:::amen
  g1_5["Un agregado pequeño identifica a una persona"]:::amen
  g1_6["Una plantilla usa una marca real sin revisión"]:::amen
  g1_7["Un reporte real se descarta como ejercicio"]:::amen
  g1_8["Un reporte real no llega a respuesta a incidentes"]:::amen
  g1_9["Un ejercicio sigue durante un incidente real"]:::amen
  g1_10["Un ejercicio se lanza sin aprobación independiente"]:::amen
  g1_11["Las personas no saben que existe el programa"]:::amen
  g1_12["Se conservan datos individuales sin límite"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-50 Rev.1 con su PDF; RGPD con una transcripción no oficial)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · AT-2"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AT-2(1)"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AT-2(3)"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AT-4"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · SI-12"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · SI-12(1)"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · SI-12(3)"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · PT-5"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · IR-4"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · IR-6"]:::fund
  g2_14["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_15["NIST SP 800-50 Rev.1 · sección 2.7.2"]:::fund
  g2_16["RGPD · art. 5"]:::fund
  g2_17["RGPD · art. 88"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14 ~~~ g2_15 ~~~ g2_16 ~~~ g2_17
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_15 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_16 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_17 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Autorizar** — _¿A quién se simula y quién lo aprueba?_<br>Si falla: ejercicios sin permiso ni aviso.
- **2 · Simular sin daño** — _¿Se piden credenciales y se puede detener?_<br>Si falla: captura real o ruido en un incidente real.
- **3 · Reportar** — _¿Llega lo real a quien responde?_<br>Si falla: un incidente real sin atender o una respuesta que revela de más.
- **4 · Aprender** — _¿Qué se mejora y qué se conserva?_<br>Si falla: uso punitivo o datos de personas sin límite.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Autorizar | Cohorte aprobada | [Validacion.md#v01](Validacion.md#v01) |
|  | Aprobación independiente del ejercicio | [Validacion.md#v13](Validacion.md#v13) |
|  | Aviso del programa de ejercicios | [Validacion.md#v09](Validacion.md#v09) |
| 2 · Simular sin daño | Captura de credenciales deshabilitada | [Validacion.md#v02](Validacion.md#v02) |
|  | Revisión legal de la plantilla | [Validacion.md#v08](Validacion.md#v08) |
|  | Marca de identificación del ejercicio | [Validacion.md#v10](Validacion.md#v10) |
|  | Detención ante incidente real | [Validacion.md#v12](Validacion.md#v12) |
| 3 · Reportar | Reporte real reenviado a respuesta a incidentes | [Validacion.md#v11](Validacion.md#v11) |
|  | Respuesta mínima al origen | [Validacion.md#v16](Validacion.md#v16) |
| 4 · Aprender | Resultados agregados sin identidades | [Validacion.md#v06](Validacion.md#v06) |
|  | Tamaño mínimo de cohorte | [Validacion.md#v05](Validacion.md#v05) |
|  | Uso no punitivo de los resultados | [Validacion.md#v07](Validacion.md#v07) |
|  | Acceso a resultados por necesidad | [Validacion.md#v15](Validacion.md#v15) |
|  | Retención definida por finalidad | [Validacion.md#v03](Validacion.md#v03) |
|  | Retención máxima en días | [Validacion.md#v14](Validacion.md#v14) |
|  | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
|  | Campos del evento de decisión | [Validacion.md#v17](Validacion.md#v17) |

**Riesgos cubiertos:** [El ejercicio captura credenciales reales](Validacion.md#v02) · [Se envía a personas fuera de la cohorte](Validacion.md#v01) · [Se publican nombres de quienes fallaron](Validacion.md#v06) · [Se usan datos para sancionar](Validacion.md#v07) · [Un agregado pequeño identifica a una persona](Validacion.md#v05) · [Una plantilla usa una marca real sin revisión](Validacion.md#v08) · [Un reporte real se descarta como ejercicio](Validacion.md#v10) · [Un reporte real no llega a respuesta a incidentes](Validacion.md#v11) · [Un ejercicio sigue durante un incidente real](Validacion.md#v12) · [Un ejercicio se lanza sin aprobación independiente](Validacion.md#v13) · [Las personas no saben que existe el programa](Validacion.md#v09) · [Se conservan datos individuales sin límite](Validacion.md#v14)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-50 Rev.1 con su PDF; RGPD con una transcripción no oficial):** [NIST SP 800-53 Rev.5 · AT-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AT-2(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AT-2(3)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AT-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-12(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-12(3)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PT-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-50 Rev.1 · sección 2.7.2](README.md#estándares-y-fundamentos-técnicos) · [RGPD · art. 5](README.md#estándares-y-fundamentos-técnicos) · [RGPD · art. 88](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | T · Manipulación | Una lista de destinatarios alterada suma a una persona fuera de la cohorte aprobada | Cada destinatario se valida contra la cohorte aprobada antes de enviar | Cohorte aprobada | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F05 | I · Divulgación de información | La consulta de cohorte entrega nombres en claro a quien opera la plataforma | Referencia seudónima (recipient_ref) en lugar del nombre; el resultado sale agregado | Resultados agregados sin identidades | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F06 | T · Manipulación | La plantilla se modifica para incluir un formulario que captura credenciales | No se aprueba una plantilla con formulario de credenciales | Captura de credenciales deshabilitada | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F06 | T · Manipulación | La plantilla usa una marca u organización real o sale sin revisión legal | Revisión legal obligatoria y sin marcas reales | Revisión legal de la plantilla | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F01 | I · Divulgación de información | El ejercicio captura credenciales reales | Captura de credenciales deshabilitada | Captura de credenciales deshabilitada | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Se envía a personas fuera de la cohorte | Cohorte aprobada | Cohorte aprobada | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Se envía un ejercicio que no tiene aprobación o aviso previo del programa | El envío exige ejercicio aprobado y aviso del programa publicado | Aviso del programa de ejercicios | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Quien opera la plataforma lanza ejercicios sin que nadie los autorice. | Aprobación independiente del ejercicio | Aprobación independiente del ejercicio | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F08 | E · Elevación de privilegios | Un ejercicio se lanza sin aprobación o lo aprueba quien lo solicita | Aprobación independiente obligatoria | Aprobación independiente del ejercicio | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F08 | R · Repudio | No se puede demostrar quién aprobó el ejercicio ni para qué cohorte | El evento de aprobación lleva la referencia del aprobador | Aprobación independiente del ejercicio | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F09 | R · Repudio | No se puede demostrar que se informó a las personas del programa de ejercicios | El envío se rechaza si el aviso del programa no está publicado | Aviso del programa de ejercicios | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F07 | S · Suplantación | Un mensaje real copia el identificador de un ejercicio para que su reporte se descarte como simulado | El canal valida el identificador contra los ejercicios registrados y trata el desconocido como real | Marca de identificación del ejercicio | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F10 | D · Denegación de servicio | Un reporte real no llega a respuesta a incidentes y queda sin atender | Reenvío obligatorio de todo reporte que no sea de un ejercicio registrado | Reporte real reenviado a respuesta a incidentes | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F13 | D · Denegación de servicio | Un ejercicio sigue en marcha durante un incidente real y confunde la respuesta | Detención ante incidente real | Detención ante incidente real | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F02 | I · Divulgación de información | Se publican nombres de quienes fallaron | Resultados agregados, sin identidades | Resultados agregados sin identidades | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F02 | I · Divulgación de información | Un agregado de una cohorte muy pequeña permite identificar a una persona | No se entregan resultados de una cohorte menor al mínimo | Tamaño mínimo de cohorte | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Se usan datos para sancionar | Uso solo para formación | Uso no punitivo de los resultados | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al origen | [V16](Validacion.md#v16) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión, con el aprobador cuando lo hay | Campos del evento de decisión | [V17](Validacion.md#v17) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F11 | I · Divulgación de información | Quien consulta ve resultados individuales o de un ejercicio que no le corresponde | Acceso por necesidad y resultado agregado | Acceso a resultados por necesidad | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F12 | I · Divulgación de información | Los datos individuales de un ejercicio se conservan más de lo necesario | Eliminación al cumplirse la finalidad | Retención definida por finalidad | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F12 | I · Divulgación de información | Los datos individuales de un ejercicio abierto se conservan sin tope | Máximo de días de retención | Retención máxima en días | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio.** Se analizan los flujos que cruzan un límite de confianza (de la plataforma hacia la cohorte y hacia el canal, de la persona al canal de reporte, del canal a respuesta a incidentes y de respuesta a incidentes hacia la plataforma), los que tocan la identidad (F08, aprobación) o datos personales de empleados (F05, F01, F07, F10, F02, F04, F11, F12) y los administrativos (F06, plantilla; F09, aviso; F12, purga; F13, detención). F09 va entre personas de una misma zona: se analiza porque la prueba de que se informó del programa es una obligación de transparencia, no porque cruce un límite.

**Etiquetas STRIDE.** STRIDE no tiene una categoría de privacidad ni de uso indebido. Las filas de F02 y F12 sobre divulgación o conservación excesiva se etiquetan como divulgación (I) porque la información de una persona queda expuesta más tiempo o a más gente de lo necesario. La fila de F02 «Se usan datos para sancionar» se etiquetaba como repudio; ahora es elevación de privilegios (E), porque es un abuso de la autoridad sobre un dato. La de F09 «no se puede demostrar que se informó» es repudio (R) porque falta la prueba. Las de F10 y F13 son denegación de servicio (D) en sentido amplio, porque afectan la disponibilidad de la capacidad de respuesta a incidentes: un reporte real que no llega le quita su insumo, y un ejercicio en marcha durante un incidente real le suma ruido y la distrae. ADR-002 no fija un criterio de categorías, así que se conserva D y se declara el sentido amplio. La de F07 es suplantación (S): un mensaje real copia el identificador de un ejercicio.

**Filas reasignadas y nuevas.** La respuesta de F03 citaba «Datos excluidos del registro» (V04) para la amenaza de revelar por qué falló la validación; ahora la sostiene «Respuesta mínima al origen» (V16) y V04 queda con las credenciales y los tokens del registro (F04). La fila de repudio de F04 («No se puede demostrar qué decisión se tomó y por qué») citaba también V04, que verifica la exclusión de credenciales y no los campos del evento; ahora la sostiene el parámetro nuevo «Campos del evento de decisión» (V17), con el aprobador cuando lo hay. El valor de «Datos excluidos del registro» pasó de «credenciales y tokens» a «credenciales, tokens y contenido de sesión»: se ajustó al `audit.exclude` de `config.yaml`, que ya excluía `session_contents`. La fila de F02 «Se publican nombres de quienes fallaron» y la de «Se usan datos para sancionar» citaban «Retención definida por finalidad» (V03), que no las sostiene; ahora las sostienen «Resultados agregados sin identidades» (V06) y «Uso no punitivo de los resultados» (V07), y V03 pasó a F12, que es donde se purga. Son nuevas las filas de F05 (lista alterada, nombres en claro), F06 (formulario de credenciales, marcas reales), F01 (envío sin aprobación o sin aviso), F07 (identificador copiado), F02 (cohorte pequeña), F08 (aprobación), F09 (aviso), F10 (reenvío), F11 (acceso a resultados), F12 (retención máxima) y F13 (detención).

### Flujos sin análisis STRIDE

Ninguno. F05, F06 y F07 estaban sin análisis en la versión anterior y ahora lo tienen: F05 lleva la lista de destinatarios, que es un dato personal; F06 es una operación administrativa sobre la plantilla, donde se decide si hay captura de credenciales o marcas reales; F07 cruza del lado de la persona al canal y es donde se puede suplantar un ejercicio. F08 a F13 son nuevos.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Plataforma de formación → Cohorte aprobada | Consulta de cohorte | cohort_id, recipient_ref | 🔒 interno | Se rechaza un destinatario fuera de la cohorte |
| F06 | Plataforma de formación → Plantilla sin captura de credenciales | Lectura de plantilla | template_id, versión | 🔒 interno | La plantilla no contiene formulario de credenciales |
| F01 | Plataforma de formación → Canal de reporte | Correo de ejercicio y reporte interno | exercise_id, recipient_ref, template_id, event | 🔒 interno | La plataforma valida destinatarios autorizados y no pide contraseñas; el canal está etiquetado. |
| F08 | Responsable de la aprobación → Plataforma de formación | Aprobación de ejercicio | exercise_id, aprobador, cohort_id, template_id | 🔒 interno | El aprobador es distinto de quien solicita; la aprobación queda en el registro con su referencia |
| F09 | Plataforma de formación → Persona de la cohorte | Aviso general del programa | finalidad, uso de resultados, canal de reporte | interno | El aviso del programa está publicado antes del primer ejercicio y no fija la fecha de cada ejercicio |
| F07 | Persona de la cohorte → Canal de reporte | Reporte de mensaje | exercise_id, evento, elapsed_seconds | 🔒 interno | El canal etiqueta el reporte y no expone al usuario |
| F10 | Canal de reporte → Respuesta a incidentes | Reenvío de reporte a respuesta a incidentes | mensaje_id, referencia de quien reporta, clasificación | 🔒 interno; datos personales mínimos | Todo reporte sin ejercicio registrado se reenvía; el reporte de un ejercicio no |
| F13 | Respuesta a incidentes → Plataforma de formación | Orden de detención | exercise_id, origen | 🔒 interno | Solo respuesta a incidentes detiene un ejercicio y el envío se rechaza hasta la reanudación |
| F02 | Canal de reporte → Gestor de aprendizaje | Registro agregado de aprendizaje | exercise_id, reported, elapsed_seconds, cohort | 🔒 interno | El analista separa las identidades de los agregados y restringe el acceso. |
| F03 | Canal de reporte → Plataforma de formación | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Canal de reporte → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F11 | Analista del programa → Gestor de aprendizaje | Consulta de resultados agregados | exercise_id, cohort, enviados, reportados | 🔒 interno | Solo el analista del programa consulta; la respuesta es agregada y rechaza una cohorte menor al mínimo |
| F12 | Analista del programa → Gestor de aprendizaje | Purga de datos individuales | exercise_id, día de corte | 🔒 interno; datos personales mínimos | La purga elimina los datos individuales al cerrar el ejercicio o pasar el máximo y conserva el agregado |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"exercise_id": "EX-01", "recipient_ref": "p-3fa91c2e", "template_id": "T-01", "marca": "EX-01", "event": "reported", "elapsed_seconds": 120, "cohort": "c-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos (10 personas de cohorte mínima con piso de 5, y 90 días de retención con tope de 365) son hipótesis de laboratorio, no política corporativa. Los pisos y topes de 5 personas y 365 días son los que exigen las pruebas V05 y V14.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Cohorte aprobada | `aprobada` | Plataforma de formación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AT-2: la capacitación de alfabetización incluye técnicas para aumentar la conciencia de los usuarios; la guía lista las técnicas de concienciación. Cobertura parcial: no dice a quién se dirige un ejercicio (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AT-2(1): ejercicios prácticos que simulan eventos e incidentes; la guía menciona intentos de ingeniería social sin aviso. Cobertura parcial: ningún control leído exige limitar el ejercicio a una cohorte aprobada; es decisión del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-50 Rev.1](https://csrc.nist.gov/pubs/sp/800/50/r1/final) · sección 2.7.2: un ejercicio de phishing puede dirigirse a todos los usuarios o a roles específicos, y se recomienda partir de las tasas de clic de un grupo o rol; no habla de aprobar la cohorte (contrastada con el texto del PDF en nvlpubs.nist.gov, leído el 2026-12-23; fuente no registrada: nvlpubs.nist.gov no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Captura de credenciales deshabilitada | `deshabilitada` | Plataforma de formación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AT-2(1): ejercicios prácticos que simulan eventos e incidentes; la guía incluye intentos sin aviso de recolectar información u obtener acceso no autorizado. Cobertura parcial: el control no prohíbe ni exige capturar credenciales; el patrón es más estricto y no las captura (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12(1): limitar los elementos de información personal tratados durante su ciclo de vida a los definidos por la organización. Cobertura parcial: una credencial real no es necesaria para medir el reporte (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [RGPD (Reglamento (UE) 2016/679)](https://gdpr-info.eu/art-5-gdpr/) · art. 5(1)(c): los datos personales deben ser adecuados, pertinentes y limitados a lo necesario para los fines (minimización). Cobertura parcial (contrastada con el texto del artículo en una transcripción no oficial, leída el 2026-12-23; fuente no registrada: gdpr-info.eu no figura en sources.json y EUR-Lex no devolvió contenido legible) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Retención definida por finalidad | `según finalidad` | Gestor de aprendizaje | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AT-4: documentar y monitorear las actividades de capacitación y conservar los registros individuales durante un período definido por la organización. Cobertura parcial: deja el período a la organización (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12: gestionar y conservar la información según las leyes, políticas y requisitos operativos aplicables (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12(3): eliminar la información con las técnicas definidas al terminar el período de retención; la guía incluye copias, archivos y registros del sistema (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [RGPD (Reglamento (UE) 2016/679)](https://gdpr-info.eu/art-5-gdpr/) · art. 5(1)(e): los datos que permiten identificar a las personas se conservan no más de lo necesario para los fines (limitación del plazo de conservación) (contrastada con el texto del artículo en una transcripción no oficial, leída el 2026-12-23; fuente no registrada: gdpr-info.eu no figura en sources.json y EUR-Lex no devolvió contenido legible) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales, tokens y contenido de sesión` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros de auditoría establecen qué evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados; la guía pide considerar cómo los registros revelan información de las personas. Cobertura parcial: no dice qué excluir (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Campos del evento de decisión | `nueve campos, con el aprobador cuando lo hay` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros de auditoría establecen qué evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría para los tipos de evento definidos, con el contenido que fija AU-3. Cobertura parcial: qué decisiones se auditan y los campos exactos son criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V17 |
| Tamaño mínimo de cohorte | `10 personas` | Gestor de aprendizaje | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12(1): limitar los elementos de información personal tratados al mínimo definido; la guía dice que reducirlos baja el riesgo de privacidad. Cobertura parcial: no habla de agregados ni de un tamaño mínimo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Resultados agregados sin identidades | `agregado por cohorte` | Gestor de aprendizaje | [NIST SP 800-50 Rev.1](https://csrc.nist.gov/pubs/sp/800/50/r1/final) · sección 2.7.2: los resultados de un ejercicio de phishing se usan para guiar futuras actividades de aprendizaje y no debería señalarse a ningún empleado por su respuesta. Cobertura parcial: no define la agregación por cohorte, que es decisión del patrón (contrastada con el texto del PDF en nvlpubs.nist.gov, leído el 2026-12-23; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12(1): limitar los elementos de información personal tratados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Uso no punitivo de los resultados | `sanción deshabilitada` | Gestor de aprendizaje | [NIST SP 800-50 Rev.1](https://csrc.nist.gov/pubs/sp/800/50/r1/final) · sección 2.7.2: las actividades de phishing no deberían ser punitivas y es importante informar que los resultados guían el aprendizaje futuro (contrastada con el texto del PDF en nvlpubs.nist.gov, leído el 2026-12-23; fuente no registrada: nvlpubs.nist.gov no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Revisión legal de la plantilla | `requerida, sin marcas reales` | Plataforma de formación | [NIST SP 800-50 Rev.1](https://csrc.nist.gov/pubs/sp/800/50/r1/final) · sección 2.7.2: el equipo legal debería participar en el diseño y la revisión de los ejercicios de phishing para evitar efectos negativos, como usar marcas legítimas o nombrar organizaciones federales en el cebo, que podrían generar correos o llamadas a esas entidades (contrastada con el texto del PDF en nvlpubs.nist.gov, leído el 2026-12-23; fuente no registrada: nvlpubs.nist.gov no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Aviso del programa de ejercicios | `publicado antes de enviar` | Plataforma de formación | [NIST SP 800-50 Rev.1](https://csrc.nist.gov/pubs/sp/800/50/r1/final) · sección 2.7.2: es importante informar a los empleados que la organización hace ejercicios de phishing de forma aleatoria y que los resultados guían el aprendizaje futuro. Cobertura parcial: avisa del programa, no de cada ejercicio (contrastada con el texto del PDF en nvlpubs.nist.gov, leído el 2026-12-23; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PT-5: aviso claro, en lenguaje sencillo, que identifica la autoridad y los fines del tratamiento de información personal (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [RGPD (Reglamento (UE) 2016/679)](https://gdpr-info.eu/art-88-gdpr/) · art. 88(2): las reglas sobre datos de empleados incluyen medidas adecuadas de transparencia y atención a los sistemas de supervisión en el lugar de trabajo; el art. 88(1) remite al derecho de cada Estado miembro o a convenios colectivos (contrastada con el texto del artículo en una transcripción no oficial, leída el 2026-12-23; fuente no registrada: gdpr-info.eu no figura en sources.json y EUR-Lex no devolvió contenido legible) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Marca de identificación del ejercicio | `obligatoria` | Canal de reporte | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-6: el personal reporta los incidentes sospechados a la capacidad de respuesta de la organización. Cobertura parcial: no dice cómo distinguir un ejercicio de un incidente real; la marca es decisión del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Reporte real reenviado a respuesta a incidentes | `obligatorio` | Canal de reporte | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-6: exigir al personal que reporte los incidentes sospechados a la capacidad de respuesta a incidentes (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AT-2(3): capacitar para reconocer y reportar casos de ingeniería social, incluida la forma de comunicar las preocupaciones por los canales de la organización (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-50 Rev.1](https://csrc.nist.gov/pubs/sp/800/50/r1/final) · sección 2.7.2: algunas organizaciones incluyen una función «reportar phishing» en la plataforma de correo para fomentar la práctica (contrastada con el texto del PDF en nvlpubs.nist.gov, leído el 2026-12-23; fuente no registrada: nvlpubs.nist.gov no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
| Detención ante incidente real | `habilitada` | Plataforma de formación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: capacidad de manejo de incidentes con preparación, detección y análisis, contención, erradicación y recuperación. Cobertura parcial: el control no trata de pausar ejercicios de concienciación; detenerlos es decisión del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Aprobación independiente del ejercicio | `independiente` | Plataforma de formación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: separar funciones de las personas para reducir el riesgo de actuación maliciosa sin colusión; la guía trata de funciones del sistema. Cobertura parcial: no habla de aprobar ejercicios de concienciación (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
| Retención máxima en días | `90 días` | Gestor de aprendizaje | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AT-4: conservar los registros individuales de capacitación durante un período definido por la organización (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12(3): eliminar la información con las técnicas definidas al terminar el período de retención (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V14 |
| Acceso a resultados por necesidad | `analista del programa` | Gestor de aprendizaje | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: emplear el principio de mínimo privilegio, permitiendo solo los accesos autorizados necesarios para las tareas asignadas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V15 |
| Respuesta mínima al origen | `correlation_id, decisión y reason_code` | Canal de reporte | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para corregir sin revelar información que se pueda explotar, y revelarlos solo a quien se defina; la guía incluye la información personal entre lo explotable. Cobertura parcial: no habla de ejercicios de concienciación (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V16 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

El texto de NIST SP 800-53 se contrastó con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; no se leyó la página de csrc.nist.gov de SP 800-53. NIST SP 800-50 Rev. 1 (septiembre de 2024) se leyó en su PDF: la página de csrc.nist.gov solo trae el resumen y el texto salió de `nvlpubs.nist.gov`, que no figura en `sources.json` y por eso cada cláusula lo declara. Los artículos 5 y 88 del RGPD se leyeron en una transcripción no oficial (gdpr-info.eu, también no registrada) porque EUR-Lex no devolvió contenido legible. El texto de la sección 2.7.2 de SP 800-50 Rev. 1 y el resumen del NIST Phish Scale (NIST TN 2276, noviembre de 2023, leído en el PDF de `nvlpubs.nist.gov`) respaldan las prácticas de aviso, revisión legal y no punición; el Phish Scale no respalda ningún parámetro de este patrón (ver «Riesgo residual y límites»).

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Cohorte aprobada | **Parcial.** AT-2(1) pide ejercicios prácticos que simulan incidentes y SP 800-50 Rev. 1 dice que pueden dirigirse a todos o a roles específicos; ninguno exige aprobar la cohorte. La aprobación previa es decisión del patrón |
| Captura de credenciales deshabilitada | **Parcial.** AT-2(1) no prohíbe ni exige capturar credenciales (su guía menciona intentos sin aviso de recolectar información); el patrón es más estricto y se apoya en SI-12(1) y en el art. 5(1)(c), que piden limitar los datos personales a lo necesario |
| Retención definida por finalidad | **Parcial.** AT-4 pide conservar los registros individuales un período que fija la organización, SI-12(3) pide eliminar al terminar y el art. 5(1)(e) limita la conservación. Ninguno fija un plazo |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe contener un registro y pide considerar cómo revela información de las personas; no dice qué excluir |
| Campos del evento de decisión | **Hipótesis (valor).** AU-3 y AU-12 dicen qué debe contener un registro y que se genere; los nueve campos, con el aprobador cuando lo hay, son criterio del patrón |
| Tamaño mínimo de cohorte | **Hipótesis (valor).** SI-12(1) limita los datos personales tratados; ninguna fuente leída habla de un tamaño mínimo de grupo. Las 10 personas y el piso de 5 son del laboratorio |
| Resultados agregados sin identidades | **Parcial.** SP 800-50 Rev. 1 dice que los resultados guían el aprendizaje futuro y que no debería señalarse a ningún empleado; la agregación por cohorte es la aplicación del patrón |
| Uso no punitivo de los resultados | **Respaldada.** SP 800-50 Rev. 1 dice que estas actividades no deberían ser punitivas. Lo que falta es cómo se actúa ante una conducta negligente reiterada: queda fuera del patrón |
| Revisión legal de la plantilla | **Respaldada.** SP 800-50 Rev. 1 pide que el equipo legal participe en el diseño y la revisión, y menciona evitar marcas legítimas y organizaciones federales en el cebo. Qué cuenta como una marca real lo decide Legal |
| Aviso del programa de ejercicios | **Parcial.** SP 800-50 Rev. 1 dice que es importante informar que se hacen ejercicios de forma aleatoria y que los resultados guían el aprendizaje; PT-5 y el art. 88(2) piden transparencia. El contenido del aviso y su base jurídica los define el dueño con Legal; el art. 88(1) remite al derecho de cada Estado miembro |
| Marca de identificación del ejercicio | **Hipótesis.** IR-6 pide que el personal reporte incidentes a la capacidad de respuesta; ninguna fuente leída dice cómo distinguir un ejercicio de un incidente real ni exige una marca |
| Reporte real reenviado a respuesta a incidentes | **Respaldada.** IR-6 pide que el personal reporte los incidentes sospechados a la capacidad de respuesta, AT-2(3) pide capacitar para reconocer y reportar ingeniería social, y SP 800-50 Rev. 1 menciona el botón «reportar phishing». El plazo de IR-6 lo fija la organización |
| Detención ante incidente real | **Hipótesis.** IR-4 describe la capacidad de manejo de incidentes; ningún control leído trata de pausar ejercicios de concienciación |
| Aprobación independiente del ejercicio | **Hipótesis.** AC-5 separa funciones en los sistemas; no trata de aprobar ejercicios de concienciación. En un equipo pequeño puede no haber otra persona |
| Retención máxima en días | **Hipótesis (valor).** AT-4 y SI-12(3) dejan el plazo a la organización. Los 90 días y el tope de 365 son del laboratorio |
| Acceso a resultados por necesidad | **Parcial.** AC-6 pide solo los accesos necesarios para las tareas asignadas; qué rol consulta resultados es decisión del patrón |
| Respuesta mínima al origen | **Hipótesis.** SI-11 pide mensajes de error sin información explotable e incluye la información personal entre lo explotable; no habla de plataformas de ejercicios |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Cohorte aprobada | `aprobada` | cada ejercicio se dirige solo a una cohorte autorizada previamente | Se simula contra quien no corresponde. | Cohortes muy pequeñas permiten identificar a las personas; se compensa con el tamaño mínimo de cohorte. | V01 |
| Captura de credenciales deshabilitada | `deshabilitada` | las plantillas no solicitan ni almacenan contraseñas reales; una plantilla con formulario de credenciales no se aprueba | Credenciales reales quedan expuestas. | Un ejercicio sin captura mide menos fielmente el engaño completo; se mide el reporte y el clic, no la contraseña. | V02 |
| Retención definida por finalidad | `según finalidad` | los datos individuales de un ejercicio se eliminan al cumplirse su finalidad y solo se conserva lo agregado | Se acumulan datos que permiten perfilar personas. | Retener poco impide ver la evolución en el tiempo; se compensa conservando el agregado por cohorte. | V03 |
| Datos excluidos del registro | `credenciales, tokens y contenido de sesión` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido de sesión | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Campos del evento de decisión | `nueve campos, con el aprobador cuando lo hay` | cada decisión deja sello de tiempo, correlación, referencia seudónima, decisión, motivo, versión de política, operación y objeto; la aprobada, además, el aprobador | No se puede reconstruir quién decidió ni por qué. | Más campos son más datos sobre personas; se compensa con la referencia seudónima. | V17 |
| Tamaño mínimo de cohorte | `10 personas` | no se publican resultados de una cohorte con menos de 10 personas; el valor no baja de 5 (valor de laboratorio, hipótesis) | Un agregado de pocas personas equivale a un resultado individual. | Menos cohortes con resultados visibles; se compensa agrupando cohortes pequeñas. | V05 |
| Resultados agregados sin identidades | `agregado por cohorte` | los resultados se entregan por cohorte, sin nombres ni referencias individuales; la referencia de la persona es seudónima | Se publica o se infiere quién hizo clic o quién reportó. | Sin detalle individual no se puede acompañar a quien necesita apoyo; se compensa con formación general y reportes voluntarios. | V06 |
| Uso no punitivo de los resultados | `sanción deshabilitada` | los resultados solo alimentan la formación; ningún resultado se usa para sancionar | Las personas dejan de reportar por miedo y el ejercicio siguiente no mide nada. | Una organización que necesita actuar ante una conducta negligente reiterada lo hace por otro proceso formal, fuera de este patrón. | V07 |
| Revisión legal de la plantilla | `requerida, sin marcas reales` | toda plantilla pasa una revisión legal y no usa marcas ni organizaciones reales | Una marca o entidad real recibe consultas o reclamos por un ejercicio interno. | Plantillas menos realistas y una revisión que demora cada campaña. | V08 |
| Aviso del programa de ejercicios | `publicado antes de enviar` | el aviso del programa está publicado antes del primer ejercicio y dice finalidad, uso de los resultados y canal de reporte; no avisa la fecha de cada ejercicio | Las personas descubren el programa por un ejercicio y lo viven como engaño. | Avisar cada ejercicio con su fecha elimina el efecto que se quiere medir. | V09 |
| Marca de identificación del ejercicio | `obligatoria` | cada mensaje del ejercicio lleva un identificador que el canal valida contra los ejercicios registrados; un identificador desconocido se trata como mensaje real | Un atacante copia el identificador y su mensaje real se descarta como ejercicio. | Más trabajo para el equipo que prepara cada ejercicio; se compensa con identificadores generados por la plataforma. | V10 |
| Reporte real reenviado a respuesta a incidentes | `obligatorio` | todo reporte que no corresponda a un ejercicio registrado se reenvía a respuesta a incidentes | Un mensaje malicioso real reportado queda sin atender. | Más reportes falsos llegan al equipo de respuesta; se compensa clasificando por la marca del ejercicio. | V11 |
| Detención ante incidente real | `habilitada` | respuesta a incidentes puede detener un ejercicio en curso y el envío se rechaza hasta que lo reanuden | El ejercicio añade ruido y confunde la atención de un incidente real. | Detener ejercicios con facilidad interrumpe la medición; se compensa con una reanudación registrada. | V12 |
| Aprobación independiente del ejercicio | `independiente` | quien aprueba un ejercicio es una persona distinta de quien lo solicita y el evento de aprobación guarda su referencia | Quien opera la plataforma lanza ejercicios sin que nadie los autorice. | En un equipo pequeño puede no haber otra persona; se compensa con un aprobador de otra área. | V13 |
| Retención máxima en días | `90 días` | los datos individuales de un ejercicio no se conservan más de 90 días; el valor no supera 365 (valor de laboratorio, hipótesis) | Datos individuales de comportamiento acumulados indefinidamente permiten perfilar a una persona. | Un plazo corto impide revisar un caso en curso; se compensa con el agregado por cohorte. | V14 |
| Acceso a resultados por necesidad | `analista del programa` | solo el analista del programa consulta los resultados de un ejercicio | Gerentes u otras áreas consultan resultados de su equipo y los usan para presionar. | Un acceso muy cerrado frena el uso de lo aprendido; se compensa con informes agregados a quienes gestionan la formación. | V15 |
| Respuesta mínima al origen | `correlation_id, decisión y reason_code` | el rechazo trae solo el identificador de correlación, la decisión y el código de motivo; el detalle va al registro | La respuesta le dice a quien opera por qué falló la validación y qué probar. | Menos detalle para corregir; se compensa con el identificador y el registro. | V16 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Plataforma de formación | [Parámetros del componente](config.yaml) | [Cohorte aprobada](Validacion.md#v01)<br>[Captura de credenciales deshabilitada](Validacion.md#v02)<br>[Revisión legal de la plantilla](Validacion.md#v08)<br>[Aviso del programa de ejercicios](Validacion.md#v09)<br>[Detención ante incidente real](Validacion.md#v12)<br>[Aprobación independiente del ejercicio](Validacion.md#v13) |
| Canal de reporte | [Parámetros del componente](config.yaml) | [Marca de identificación del ejercicio](Validacion.md#v10)<br>[Reporte real reenviado a respuesta a incidentes](Validacion.md#v11)<br>[Respuesta mínima al origen](Validacion.md#v16) |
| Gestor de aprendizaje | [Parámetros del componente](config.yaml) | [Retención definida por finalidad](Validacion.md#v03)<br>[Tamaño mínimo de cohorte](Validacion.md#v05)<br>[Resultados agregados sin identidades](Validacion.md#v06)<br>[Uso no punitivo de los resultados](Validacion.md#v07)<br>[Retención máxima en días](Validacion.md#v14)<br>[Acceso a resultados por necesidad](Validacion.md#v15) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del evento de decisión](Validacion.md#v17) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_simulacion_simulado.py`](pruebas/test_simulacion_simulado.py) | Criterio de V01 a V17 contra una plataforma de ejercicios y un canal de reporte simulados en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), y contra variantes defectuosas de `config.yaml`. Los ejercicios, las cohortes, los mensajes, los reportes y los nombres son diccionarios en memoria con nombres sintéticos; «enviar» agrega un registro a una lista. No hay correo, mensajería, directorio, plataforma de formación ni personas reales, y ninguna prueba envía un phishing. | Propuesto, sintético, no ejecutado contra un entorno real. |


```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1

```

## Operación y escenarios de fallo

- Persona confundida por un mensaje real: lo reporta; el canal lo trata como real si no lleva la marca de un ejercicio registrado y lo reenvía a respuesta a incidentes.
- Cohorte pequeña: se agrupa con otras o no se publica el resultado; el simulador rechaza cohortes menores al mínimo.
- Evento real durante el ejercicio: respuesta a incidentes detiene el ejercicio y el envío se rechaza hasta que se lo reanude con registro.
- Quien solicita intenta aprobar: se rechaza; aprueba otra persona.
- Plantilla sin revisión legal, con marcas reales o con formulario de credenciales: no se aprueba.
- Aviso del programa sin publicar: no se envía.
- Resultados pedidos con fines disciplinarios: se rechazan y el caso se deriva al proceso formal de Recursos Humanos, fuera de este patrón.
- Ejercicio cerrado o vencido: se eliminan los datos individuales y queda el agregado; si la purga falla, se reintenta y el fallo queda en el registro.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; NIST SP 800-50 Rev. 1 y el NIST Phish Scale (TN 2276) con sus PDF en `nvlpubs.nist.gov` (host no registrado en `sources.json`); los artículos 5 y 88 del RGPD con una transcripción no oficial (gdpr-info.eu, no registrada) porque EUR-Lex no fue legible. No se leyeron NIST SP 800-181 Rev. 1, las directrices del Comité Europeo de Protección de Datos sobre supervisión de empleados ni ninguna página de CISA. CIS Controls v8.1, la referencia de `contrato.json`, solo tiene página pública sin el texto de los safeguards. OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** las 10 personas de cohorte mínima con piso de 5, los 90 días de retención con tope de 365 y todos los valores de `config.yaml` son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo y no envía ni recibe mensajes de ninguna persona.
- **Discrepancia con NIST:** la guía de AT-2(1) menciona intentos de ingeniería social sin aviso, incluso para recolectar información. SP 800-50 Rev. 1 pide avisar del programa de forma general, no de cada ejercicio. El patrón avisa el programa, no la fecha de cada ejercicio, y no recolecta información real; que un ejercicio sin aviso previo del programa sea aceptable depende del derecho laboral local (el art. 88 remite a cada Estado miembro).
- **Dificultad del ejercicio:** el NIST Phish Scale pide valorar cuán difícil es de detectar un correo de phishing (número de señales y alineación con el contexto de quien lo recibe) para interpretar las tasas de clic y de reporte. El patrón no modela ese valor: comparar cohortes con ejercicios de dificultad distinta puede llevar a conclusiones erradas. Queda como práctica del analista, no como parámetro.
- **Base jurídica y evaluación de impacto:** el patrón no define la base de licitud del tratamiento de datos de empleados, ni las reglas laborales locales, ni si hace falta una evaluación de impacto sobre la protección de datos. Se necesita a Legal y a Recursos Humanos antes de usarlo.
- **Seudonimia:** la referencia seudónima de una persona sigue siendo un dato personal; dónde se guarda su correspondencia con la persona y quién puede resolverla no se define aquí.
- **Marca del ejercicio:** valida contra los ejercicios registrados; un atacante que acierte un identificador válido todavía puede disfrazar un mensaje real. El patrón no modela la firma del mensaje ni el secreto del identificador.
- **Agregación:** un mínimo de personas no impide inferir a un individuo cuando se cruzan agregados de cohortes que se solapan; el simulador no lo modela.
- **Retención del registro de eventos:** el patrón define la retención de los datos individuales de un ejercicio, no la del registro protegido de eventos, que guarda una referencia seudónima y necesita su propio plazo.
- **Aprobador independiente:** en un equipo pequeño puede no haber otra persona con autoridad; el patrón propone un aprobador de otra área sin modelarlo.
- **Otros dominios:** la herramienta que envía los mensajes y mide los clics, y la respuesta a incidentes que recibe los reportes reales, son del dominio 11 (operaciones de seguridad) y no se modelan; la identidad real de quien aprueba y de quien analiza es del dominio 04; el gobierno del programa es del dominio 01.
- **Nodo A:** el nodo «Plataforma de formación que envía el ejercicio» (A) conserva su zona «Personas (cohorte aprobada)» de la versión anterior para no romper los identificadores; en rigor es la plataforma que envía y el límite de confianza se lee entre A y la cohorte aprobada y el canal.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`; `contrato.json` conserva su fuente (CIS Controls v8.1) sin cláusulas leídas.
- **OSA:** SP-014 se leyó en la ficha y en las líneas de amenazas y controles; ver «Estándares y fundamentos técnicos».
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Definir con Legal y Recursos Humanos el aviso del programa, la base jurídica y si hace falta una evaluación de impacto.
2. Nombrar a quien aprueba los ejercicios (distinto de quien opera la plataforma) y al analista del programa.
3. Aprobar las cohortes y el tamaño mínimo para publicar resultados.
4. Preparar plantillas con revisión legal, sin marcas reales y sin captura de credenciales, y definir cómo se genera la marca del ejercicio.
5. Definir el canal de reporte y su reenvío a respuesta a incidentes, y cómo se detiene y reanuda un ejercicio.
6. Definir la retención de los datos individuales, la del agregado y la del registro de eventos.
7. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado, sin datos de personas reales, y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AT-2, AT-2(1), AT-2(3), AT-4, SI-12, SI-12(1), SI-12(3), AU-3, PT-5, AC-5, AC-6, IR-4, IR-6 y SI-11. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov no se leyó.
- [NIST SP 800-50 Rev. 1](https://csrc.nist.gov/pubs/sp/800/50/r1/final), «Building a Cybersecurity and Privacy Learning Program» (septiembre de 2024): se leyó la sección 2.7.2 (aprendizaje experiencial y ejercicios de phishing) y la lista de métricas. El texto salió del PDF en `nvlpubs.nist.gov`; fuente no registrada: ese host no figura en `sources.json`.
- [NIST Phish Scale User Guide (NIST TN 2276)](https://doi.org/10.6028/NIST.TN.2276) (noviembre de 2023): se leyó el resumen, la introducción y la tabla de dificultad en el PDF de `nvlpubs.nist.gov`; fuente no registrada. No respalda ningún parámetro (ver «Riesgo residual y límites»). La licencia del Phish Scale pide contactar a NIST para uso comercial.
- [RGPD, art. 5](https://gdpr-info.eu/art-5-gdpr/) y [art. 88](https://gdpr-info.eu/art-88-gdpr/) (Reglamento (UE) 2016/679): se leyó el texto de los dos artículos en una transcripción no oficial el 2026-12-23. Fuente no registrada: gdpr-info.eu no figura en `sources.json`. EUR-Lex no devolvió contenido legible.
- [OSA SP-014 Awareness and Training Pattern](../../../../osa/patterns/sp-014.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-014/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyeron la ficha y las líneas de amenazas y controles de la tarjeta local. Correspondencia: T-AT-001 (ingeniería social y phishing; AT-02, AT-03, IR-02, PL-04) con la cohorte, la captura de credenciales y la revisión de plantillas (AT-2, AT-2(1)); T-AT-008 (reporte tardío de incidentes; IR-02, AT-02, PL-04, AT-01) con el reenvío de reportes reales (V11) y T-AT-010 (obligaciones de capacitación; AT-01, AT-04, PS-06, RA-03) con los registros de AT-4. SP-014 usa IR-02 (capacitación en respuesta a incidentes) donde este patrón usa IR-6 (reporte de incidentes), y no trae contraparte para la aprobación independiente, el aviso del programa, la agregación de resultados, el uso no punitivo ni la retención.
- Los demás valores (tamaño mínimo de cohorte, plazos, marca del ejercicio, detención y campos del evento) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo los artículos del RGPD en gdpr-info.eu, el PDF de SP 800-50 Rev. 1, el de TN 2276 y el catálogo OSCAL local. Current/Target/GAP corporativos no establecidos.
