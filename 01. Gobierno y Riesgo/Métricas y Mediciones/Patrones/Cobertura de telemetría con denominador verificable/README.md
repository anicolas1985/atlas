# Cobertura de telemetría con denominador verificable

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Una métrica de cobertura solo es creíble si su denominador sale de un inventario independiente de la telemetría, que se concilia con ella, está fresco y solo pierde activos por exclusiones justificadas, con dueño, vencimiento y un aprobador distinto; el denominador no se mueve para mejorar el porcentaje, y lo desconocido se muestra y no se cuenta como cero.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-23, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Inventario como fuente del denominador, deduplicación, ventana aprobada, umbral de obsolescencia y tablero con faltantes |
| Alcance ampliado (versión 0.2) | Publicación del inventario por su responsable, frescura del inventario, conciliación con la telemetría, fuente de telemetría autenticada y heartbeat con fecha futura, exclusiones del denominador (motivo, dueño, vencimiento, vigencia máxima, aprobador distinto y tope), cobertura bruta y neta, cambio de denominador versionado, aprobación de la métrica y de sus cambios, respuesta mínima, nueve campos del evento y registro sin ediciones |
| Fuera de alcance | Selección de herramientas de monitoreo |
| Fuera de alcance ampliado (versión 0.2) | El contenido y la completitud del inventario real (la CMDB y su descubrimiento son de otro dominio), la cobertura de detección de amenazas (qué se detecta con la telemetría), la elección de la cifra objetivo, la política de decisiones delegadas y las herramientas reales de telemetría, de inventario y de tablero |

## Aplicabilidad

**Úsalo cuando:** se informa una cobertura alta sin saber cuántos activos existen realmente, o los activos que no reportan simplemente desaparecen del cálculo.

**No lo uses (o adáptalo) cuando:** no existe un inventario ni una fuente de telemetría.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** El tablero dice que el noventa y ocho por ciento de los servidores tiene el agente instalado. Pero el denominador son solo los servidores que reportaron; los que nunca se registraron no aparecen. La cobertura real era sesenta por ciento.

**La idea.** Un inventario independiente de la telemetría, que publica su responsable, fija el denominador. Los colectores envían activos y señales de vida desde fuentes autenticadas; el agregador deduplica, concilia lo que reporta con lo inventariado y marca como obsoleto lo que venció. Un activo solo sale del denominador con una exclusión justificada, con dueño, vencimiento y un aprobador distinto, dentro de un tope, y el cambio de definición de la métrica crea una versión nueva y publica el efecto. El tablero muestra numerador, denominador, las cifras con y sin exclusiones, fecha de corte y faltantes; lo desconocido no se reemplaza por cero.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se recibe el inventario y la señal de vida**

El responsable del inventario publica la foto del denominador y las fuentes de telemetría envían activos con su último contacto.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph FUE["Fuentes de telemetría<br/>&nbsp;"]
  A["👤 Colector y fuentes<br/>activos y heartbeat"]
 end
 subgraph INV["Inventario independiente de la telemetría<br/>&nbsp;"]
  INV[("🗂 Inventario autoritativo<br/>fuente del denominador")]
 end
 subgraph AGR["Agregación de métricas<br/>&nbsp;"]
  B["🛡 Agregador de métricas<br/>población, ventana, deduplicación"]
 end
 INV -->|"F05 · población esperada"| B
 A -->|"F01 · recolección"| B
 style FUE fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style INV fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 style AGR fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Inventario autoritativo → Agregador de métricas | Exportación de inventario | asset_id, criticidad, dueño, publicador_ref, snapshot_date | 🔒 interno | El inventario es la única fuente del denominador; lo publica su responsable con una sesión y lleva la fecha de la foto. |
| F01 | Colector y fuentes → Agregador de métricas | Exportación de inventario y heartbeat | asset_id, critical, last_seen, source, corte | 🔒 interno | El agregador autentica la fuente, deduplica asset_id, rechaza fechas futuras y contrasta población y ventana. |

**2. Las exclusiones se piden, se aprueban y vencen**

El dueño pide excluir un activo con motivo, dueño y vencimiento; otra persona lo aprueba dentro de un tope y, al vencer, el activo vuelve al denominador.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph DUE["Dueños de activos<br/>&nbsp;"]
  OWN["👤 Dueño del activo<br/>pide excluirlo del denominador"]
 end
 subgraph INV["Inventario independiente de la telemetría<br/>&nbsp;"]
  EXC[("📋 Registro de exclusiones<br/>motivo, dueño y vencimiento")]
 end
 subgraph AGR["Agregación de métricas<br/>&nbsp;"]
  B["🛡 Agregador de métricas<br/>población, ventana, deduplicación"]
 end
 subgraph PUB["Aprobación y publicación<br/>&nbsp;"]
  APR["✅ Aprobador de exclusiones y de la métrica<br/>distinto del solicitante y del dueño"]
 end
 OWN -->|"F08 · pedir una exclusión"| EXC
 APR -->|"F09 · aprobar o rechazar la exclusión"| EXC
 EXC -->|"F10 · exclusiones vigentes"| B
 style DUE fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style INV fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 style AGR fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style PUB fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Dueño del activo → Registro de exclusiones | Solicitud de exclusión | asset_id, motivo, dueño, vence, solicitante_ref | 🔒 interno | La solicitud sin motivo, dueño o vencimiento, o con un vencimiento mayor al máximo, se rechaza. |
| F09 | Aprobador de exclusiones y de la métrica → Registro de exclusiones | Aprobación de exclusión | exclusion_id, aprobador_ref, decisión | 🔒 interno | El aprobador entra con una sesión, es distinto del solicitante y no supera el tope de exclusiones. |
| F10 | Registro de exclusiones → Agregador de métricas | Lectura de exclusiones | asset_id, exclusion_id, vigente_hasta | 🔒 interno | El agregador solo aplica las exclusiones aprobadas y vigentes; al vencer, el activo vuelve al denominador. |

**3. Se concilia y se calcula la cobertura**

El agregador deduplica, concilia el inventario con la telemetría, contrasta la población con la ventana aprobada y marca los activos obsoletos.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph FUE["Fuentes de telemetría<br/>&nbsp;"]
  A["👤 Colector y fuentes<br/>activos y heartbeat"]
 end
 subgraph AGR["Agregación de métricas<br/>&nbsp;"]
  B["🛡 Agregador de métricas<br/>población, ventana, deduplicación"]
  DED{{"🔁 Deduplicación por asset_id"}}
  VEN[/"📅 Ventana y umbral de obsolescencia"/]
  REC{{"🔍 Conciliación entre inventario y telemetría"}}
 end
 B -->|"F06 · deduplicar registros"| DED
 B -->|"F07 · aplicar ventana y umbral"| VEN
 B -->|"F11 · conciliar inventario y telemetría"| REC
 B -->|"F03 · resultado"| A
 style FUE fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style AGR fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Agregador de métricas → Deduplicación por asset_id | Proceso interno | asset_id, source | 🔒 interno | Un activo con varios registros se cuenta una vez |
| F07 | Agregador de métricas → Ventana y umbral de obsolescencia | Lectura de parámetros | window, stale_threshold | 🔒 interno | Un activo vencido se marca obsoleto y no cubierto |
| F11 | Agregador de métricas → Conciliación entre inventario y telemetría | Proceso interno | asset_id, en_inventario, en_telemetria | 🔒 interno | La diferencia entre inventario y telemetría se calcula en cada corte y se publica. |
| F03 | Agregador de métricas → Colector y fuentes | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**4. Se aprueba la métrica y se publica sin ocultar lo desconocido**

Un aprobador distinto del dueño versiona la definición de la métrica; el tablero muestra numerador, denominador, las dos cifras, los excluidos, la fecha de corte y los desconocidos.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph AGR["Agregación de métricas<br/>&nbsp;"]
  B["🛡 Agregador de métricas<br/>población, ventana, deduplicación"]
 end
 subgraph PUB["Aprobación y publicación<br/>&nbsp;"]
  APR["✅ Aprobador de exclusiones y de la métrica<br/>distinto del solicitante y del dueño"]
  MET[/"📐 Definición de la métrica versionada"/]
  C[("⚙ Tablero ejecutivo<br/>cobertura con faltantes")]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄 Registro protegido")]
 end
 APR -->|"F12 · aprobar y versionar la métrica"| MET
 B -->|"F02 · tablero"| C
 B -.->|"F04 · decisión y correlación"| L
 style AGR fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style PUB fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F12 | Aprobador de exclusiones y de la métrica → Definición de la métrica versionada | Alta de versión de la métrica | metric_id, versión, alcance_denominador, aprobador_ref | 🔒 interno | Un cambio de alcance crea una versión nueva, publica el denominador anterior y el nuevo, y no reescribe la anterior. |
| F02 | Agregador de métricas → Tablero ejecutivo | Dataset agregado | metric_id, versión, numerator, denominator, coverage, cobertura_bruta, cobertura_neta, excluidos, no_inventariados, desconocidos, cutoff | 🔒 interno | El tablero muestra fecha, faltantes y fuente; no sustituye desconocidos por cero y publica las dos cifras con los excluidos. |
| F04 | Agregador de métricas → Registro protegido | Canal de auditoría aprobado | timestamp, correlation_id, subject_ref, decisión, reason_code, policy_version, operation, object_ref, approver_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟪 Datos · 🟧 Borde · 🟨 Gobierno y decisión · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F12 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Colector y fuentes<br/>activos y heartbeat
 participant n_OWN as 👤 Dueño del activo<br/>pide excluirlo del denominador
 participant n_INV as 🗂 Inventario autoritativo<br/>fuente del denominador
 participant n_EXC as 📋 Registro de exclusiones<br/>motivo, dueño y vencimiento
 participant n_B as 🛡 Agregador de métricas<br/>población, ventana, deduplicación
 participant n_DED as 🔁 Deduplicación por asset_id
 participant n_VEN as 📅 Ventana y umbral de obsolescencia
 participant n_REC as 🔍 Conciliación entre inventario y telemetría
 participant n_APR as ✅ Aprobador de exclusiones y de la métrica<br/>distinto del solicitante y del dueño
 participant n_MET as 📐 Definición de la métrica versionada
 participant n_C as ⚙ Tablero ejecutivo<br/>cobertura con faltantes
 participant n_L as 🗄 Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se recibe el inventario y la señal de vida
 n_INV->>n_B: F05 · población esperada
 n_A->>n_B: F01 · recolección
 end
 rect rgb(236,253,245)
 Note over n_OWN,n_APR: 2. Las exclusiones se piden, se aprueban y vencen
 n_OWN->>n_EXC: F08 · pedir una exclusión
 n_APR->>n_EXC: F09 · aprobar o rechazar la exclusión
 n_EXC->>n_B: F10 · exclusiones vigentes
 end
 rect rgb(255,244,229)
 Note over n_A,n_REC: 3. Se concilia y se calcula la cobertura
 n_B->>n_DED: F06 · deduplicar registros
 n_B->>n_VEN: F07 · aplicar ventana y umbral
 n_B->>n_REC: F11 · conciliar inventario y telemetría
 n_B->>n_A: F03 · resultado
 end
 rect rgb(245,243,255)
 Note over n_B,n_L: 4. Se aprueba la métrica y se publica sin ocultar lo desconocido
 n_APR->>n_MET: F12 · aprobar y versionar la métrica
 n_B->>n_C: F02 · tablero
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una medición

El responsable del inventario publica la foto del denominador con una sesión autenticada y con su fecha (F05). Las fuentes de telemetría, registradas y autenticadas, envían activos con su último contacto y su corte (F01); el agregador rechaza el dato de otro corte y el último contacto posterior al corte, deduplica por `asset_id` y no descarta lo que reporta sin estar inventariado. El dueño de un activo puede pedir excluirlo del denominador con motivo, dueño y vencimiento (F08); un aprobador distinto, dentro de un tope, lo acepta o lo rechaza (F09), y el agregador solo aplica las exclusiones vigentes: al vencer, el activo vuelve al denominador (F10).

Con eso el agregador concilia el inventario con la telemetría (F11), aplica la ventana y el umbral de obsolescencia por criticidad (F07) y calcula la cobertura (F06). Un aprobador distinto del dueño de la métrica aprueba su definición, y un cambio de alcance crea una versión nueva y publica el denominador anterior y el nuevo (F12). El tablero publica el numerador, el denominador, la cobertura bruta (inventario completo) y la neta (sin excluidos), los excluidos, los no inventariados y los desconocidos (F02); el colector recibe solo un código de motivo (F03). Cada decisión deja un evento con su aprobador, sin credenciales ni tokens, que el registro no admite editar (F04).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Inventariar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Denominador desde el inventario independiente"]:::ctl
  c1_2["Publicación del inventario solo por su responsable"]:::ctl
  c1_3["Frescura del inventario"]:::ctl
  c1_4["Deduplicación por identificador de activo"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3 ~~~ c1_4
 end
 subgraph S2["2 · Recolectar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Umbral de obsolescencia contextual"]:::ctl
  c2_2["Fuente de telemetría autenticada"]:::ctl
  c2_3["Heartbeat con fecha futura"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3
 end
 subgraph S3["3 · Calcular"]
  direction TB
  sp3[" "]:::sep
  c3_1["Ventana de medición aprobada"]:::ctl
  c3_2["Conciliación entre inventario y telemetría"]:::ctl
  c3_3["Cambio de denominador versionado y visible"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
 end
 subgraph S4["4 · Excluir y aprobar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Exclusión con justificación, dueño y vencimiento"]:::ctl
  c4_2["Vigencia máxima de una exclusión"]:::ctl
  c4_3["Aprobador de exclusión distinto del solicitante"]:::ctl
  c4_4["Tope de exclusiones"]:::ctl
  c4_5["Aprobador de la métrica distinto y autenticado"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3 ~~~ c4_4 ~~~ c4_5
 end
 subgraph S5["5 · Publicar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Cobertura bruta y neta publicadas"]:::ctl
  c5_2["Lo desconocido se muestra"]:::ctl
  c5_3["Respuesta mínima al origen"]:::ctl
  c5_4["Campos del evento de decisión"]:::ctl
  c5_5["Registro de decisiones sin edición"]:::ctl
  c5_6["Datos excluidos del registro"]:::ctl
  sp5 ~~~ c5_1 ~~~ c5_2 ~~~ c5_3 ~~~ c5_4 ~~~ c5_5 ~~~ c5_6
 end
 S1 --> S2 --> S3 --> S4 --> S5
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S5 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c1_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v16" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v17" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c4_5 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v18" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v19" "Abrir en el repositorio" _blank
 click c5_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v20" "Abrir en el repositorio" _blank
 click c5_5 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v21" "Abrir en el repositorio" _blank
 click c5_6 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Activos duplicados inflan la cobertura"]:::amen
  g1_2["Una fuente deja de reportar y desaparece del cálculo"]:::amen
  g1_3["Se informa cobertura sin denominador"]:::amen
  g1_4["Se oculta lo desconocido"]:::amen
  g1_5["Datos de dos cortes se mezclan"]:::amen
  g1_6["Un activo reporta sin estar en el inventario"]:::amen
  g1_7["Un inventario viejo se usa como vigente"]:::amen
  g1_8["Alguien publica el inventario en nombre del responsable"]:::amen
  g1_9["Un activo se excluye sin motivo ni dueño"]:::amen
  g1_10["Una exclusión que nunca vence"]:::amen
  g1_11["El solicitante aprueba su propia exclusión"]:::amen
  g1_12["Las exclusiones acumuladas encogen el denominador"]:::amen
  g1_13["Solo se publica la cifra neta"]:::amen
  g1_14["El denominador se mueve para mejorar el porcentaje"]:::amen
  g1_15["El dueño de la métrica la aprueba él mismo"]:::amen
  g1_16["Heartbeats de una fuente no registrada"]:::amen
  g1_17["Heartbeat con fecha futura"]:::amen
  g1_18["La respuesta revela umbrales o faltantes"]:::amen
  g1_19["No se sabe quién aprobó una exclusión"]:::amen
  g1_20["Se edita una decisión ya tomada"]:::amen
  g1_21["El registro guarda credenciales o tokens"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14 ~~~ g1_15 ~~~ g1_16 ~~~ g1_17 ~~~ g1_18 ~~~ g1_19 ~~~ g1_20 ~~~ g1_21
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-55 v1 y v2 y CSF 2.0 con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CA-7"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · PM-6"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SI-4"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CM-8"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · CM-8(1)"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · CM-8(2)"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · CM-8(3)"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · CM-8(4)"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · CM-8(7)"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · PM-5"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_14["NIST SP 800-53 Rev.5 · IA-2"]:::fund
  g2_15["NIST SP 800-53 Rev.5 · IA-3"]:::fund
  g2_16["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_17["NIST SP 800-53 Rev.5 · AU-8"]:::fund
  g2_18["NIST SP 800-53 Rev.5 · AU-9"]:::fund
  g2_19["NIST SP 800-53 Rev.5 · AU-10"]:::fund
  g2_20["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_21["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_22["NIST SP 800-55 v1 · alcance, tiempo de referencia y calidad de datos"]:::fund
  g2_23["NIST CSF 2.0 · ID.AM-01, ID.AM-05 y GV.OV-03"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14 ~~~ g2_15 ~~~ g2_16 ~~~ g2_17 ~~~ g2_18 ~~~ g2_19 ~~~ g2_20 ~~~ g2_21 ~~~ g2_22 ~~~ g2_23
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v18" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_15 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v15" "Abrir en el repositorio" _blank
 click g1_16 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v16" "Abrir en el repositorio" _blank
 click g1_17 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v17" "Abrir en el repositorio" _blank
 click g1_18 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v19" "Abrir en el repositorio" _blank
 click g1_19 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v20" "Abrir en el repositorio" _blank
 click g1_20 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v21" "Abrir en el repositorio" _blank
 click g1_21 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_15 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_16 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_17 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_18 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_19 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_20 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_21 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_22 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_23 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Inventariar** — _¿Cuántos activos existen y quién lo dice?_<br>Si falla: denominador falso.
- **2 · Recolectar** — _¿Quién reporta y con qué identidad?_<br>Si falla: fuentes que desaparecen o que se inventan.
- **3 · Calcular** — _¿Con qué ventana y qué definición?_<br>Si falla: datos mezclados o un denominador movido.
- **4 · Excluir y aprobar** — _¿Quién saca activos del denominador y por cuánto tiempo?_<br>Si falla: un denominador que se encoge solo.
- **5 · Publicar** — _¿Qué falta?_<br>Si falla: ocultar lo desconocido.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Inventariar | Denominador desde el inventario independiente | [Validacion.md#v05](Validacion.md#v05) |
|  | Publicación del inventario solo por su responsable | [Validacion.md#v08](Validacion.md#v08) |
|  | Frescura del inventario | [Validacion.md#v07](Validacion.md#v07) |
|  | Deduplicación por identificador de activo | [Validacion.md#v03](Validacion.md#v03) |
| 2 · Recolectar | Umbral de obsolescencia contextual | [Validacion.md#v02](Validacion.md#v02) |
|  | Fuente de telemetría autenticada | [Validacion.md#v16](Validacion.md#v16) |
|  | Heartbeat con fecha futura | [Validacion.md#v17](Validacion.md#v17) |
| 3 · Calcular | Ventana de medición aprobada | [Validacion.md#v01](Validacion.md#v01) |
|  | Conciliación entre inventario y telemetría | [Validacion.md#v06](Validacion.md#v06) |
|  | Cambio de denominador versionado y visible | [Validacion.md#v14](Validacion.md#v14) |
| 4 · Excluir y aprobar | Exclusión con justificación, dueño y vencimiento | [Validacion.md#v09](Validacion.md#v09) |
|  | Vigencia máxima de una exclusión | [Validacion.md#v10](Validacion.md#v10) |
|  | Aprobador de exclusión distinto del solicitante | [Validacion.md#v11](Validacion.md#v11) |
|  | Tope de exclusiones | [Validacion.md#v12](Validacion.md#v12) |
|  | Aprobador de la métrica distinto y autenticado | [Validacion.md#v15](Validacion.md#v15) |
| 5 · Publicar | Cobertura bruta y neta publicadas | [Validacion.md#v13](Validacion.md#v13) |
|  | Lo desconocido se muestra | [Validacion.md#v18](Validacion.md#v18) |
|  | Respuesta mínima al origen | [Validacion.md#v19](Validacion.md#v19) |
|  | Campos del evento de decisión | [Validacion.md#v20](Validacion.md#v20) |
|  | Registro de decisiones sin edición | [Validacion.md#v21](Validacion.md#v21) |
|  | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Activos duplicados inflan la cobertura](Validacion.md#v03) · [Una fuente deja de reportar y desaparece del cálculo](Validacion.md#v02) · [Se informa cobertura sin denominador](Validacion.md#v05) · [Se oculta lo desconocido](Validacion.md#v18) · [Datos de dos cortes se mezclan](Validacion.md#v01) · [Un activo reporta sin estar en el inventario](Validacion.md#v06) · [Un inventario viejo se usa como vigente](Validacion.md#v07) · [Alguien publica el inventario en nombre del responsable](Validacion.md#v08) · [Un activo se excluye sin motivo ni dueño](Validacion.md#v09) · [Una exclusión que nunca vence](Validacion.md#v10) · [El solicitante aprueba su propia exclusión](Validacion.md#v11) · [Las exclusiones acumuladas encogen el denominador](Validacion.md#v12) · [Solo se publica la cifra neta](Validacion.md#v13) · [El denominador se mueve para mejorar el porcentaje](Validacion.md#v14) · [El dueño de la métrica la aprueba él mismo](Validacion.md#v15) · [Heartbeats de una fuente no registrada](Validacion.md#v16) · [Heartbeat con fecha futura](Validacion.md#v17) · [La respuesta revela umbrales o faltantes](Validacion.md#v19) · [No se sabe quién aprobó una exclusión](Validacion.md#v20) · [Se edita una decisión ya tomada](Validacion.md#v21) · [El registro guarda credenciales o tokens](Validacion.md#v04)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-55 v1 y v2 y CSF 2.0 con su texto):** [NIST SP 800-53 Rev.5 · CA-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PM-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-8(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-8(2)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-8(3)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-8(4)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-8(7)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PM-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-55 v1 · alcance, tiempo de referencia y calidad de datos](README.md#estándares-y-fundamentos-técnicos) · [NIST CSF 2.0 · ID.AM-01, ID.AM-05 y GV.OV-03](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | S · Suplantación | Alguien publica un inventario en nombre del responsable y quita del denominador a los activos débiles | Solo el responsable del inventario publica, con sesión autenticada | Publicación del inventario solo por su responsable | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F05 | T · Manipulación | El denominador son los activos que reportan y no el inventario, y la cobertura sale alta | El denominador sale del inventario independiente de la telemetría | Denominador desde el inventario independiente | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F05 | T · Manipulación | Un inventario viejo se usa como si fuera vigente y la cobertura se calcula sobre una población que ya no existe | Fecha de la foto y máximo de antigüedad | Frescura del inventario | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Activos duplicados inflan la cobertura | Deduplicación por asset_id | Deduplicación por identificador de activo | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F01 | D · Denegación de servicio | Una fuente deja de reportar y desaparece del cálculo | Umbral de obsolescencia por criticidad | Umbral de obsolescencia contextual | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Datos de dos cortes se mezclan y la cobertura no se puede reproducir | Una sola ventana aprobada; el dato de otro corte se rechaza | Ventana de medición aprobada | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Alguien envía heartbeats de un activo que no reporta, o desde una fuente no registrada, y lo hace figurar como cubierto | Fuente registrada y sesión autenticada | Fuente de telemetría autenticada | [V16](Validacion.md#v16) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Un heartbeat con fecha futura mantiene al activo como vigente | Se rechaza un último contacto posterior al corte más la tolerancia | Heartbeat con fecha futura | [V17](Validacion.md#v17) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Un activo reporta sin estar en el inventario y no aparece en ninguna cifra | Se informa como no inventariado en la conciliación | Conciliación entre inventario y telemetría | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F08 | E · Elevación de privilegios | El dueño del activo se excluye del denominador sin justificarlo | Motivo, dueño y vencimiento obligatorios | Exclusión con justificación, dueño y vencimiento | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | Una exclusión sin vencimiento, o muy larga, se vuelve permanente y el denominador se encoge | Vigencia máxima de una exclusión | Vigencia máxima de una exclusión | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F09 | E · Elevación de privilegios | El solicitante aprueba su propia exclusión | El aprobador es distinto del solicitante y entra con sesión | Aprobador de exclusión distinto del solicitante | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F09 | T · Manipulación | Las exclusiones se acumulan hasta que la cobertura llega al objetivo | Tope de exclusiones del inventario | Tope de exclusiones | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F09 | R · Repudio | No queda registrado quién aprobó una exclusión ni cuándo | Evento correlacionado con el aprobador | Campos del evento de decisión | [V20](Validacion.md#v20) | escrito en parte, no ejecutado |
| F10 | T · Manipulación | Una exclusión vencida sigue aplicándose y el activo no cuenta | Al vencer, el activo vuelve al denominador | Vigencia máxima de una exclusión | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F12 | T · Manipulación | Se reduce el denominador (por ejemplo a los activos críticos) para mejorar el porcentaje y no queda rastro | Versión nueva con el efecto publicado | Cambio de denominador versionado y visible | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F12 | E · Elevación de privilegios | El dueño de la métrica la redefine y la aprueba él mismo | El aprobador es distinto del dueño de la métrica | Aprobador de la métrica distinto y autenticado | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F12 | S · Suplantación | Alguien aprueba la definición de la métrica sin una sesión del aprobador | Sesión autenticada del aprobador | Aprobador de la métrica distinto y autenticado | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F02 | R · Repudio | Se informa cobertura sin denominador | Denominador del inventario independiente | Denominador desde el inventario independiente | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F02 | I · Divulgación de información | Se oculta lo desconocido | Mostrar faltantes y desconocidos | Lo desconocido se muestra | [V18](Validacion.md#v18) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | Se publica solo la cifra neta y el efecto de las exclusiones queda oculto | Cobertura bruta y neta, con los excluidos | Cobertura bruta y neta publicadas | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela los umbrales o qué activos faltan y el colector ajusta lo que envía | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al origen | [V19](Validacion.md#v19) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó, quién la aprobó y por qué | Evento correlacionado por decisión, con los nueve campos y el aprobador | Campos del evento de decisión | [V20](Validacion.md#v20) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | T · Manipulación | Se edita o se borra una decisión después de tomada | El registro solo admite anexar eventos | Registro de decisiones sin edición | [V21](Validacion.md#v21) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio.** Se analizan nueve de los doce flujos. Son administrativos F05 (publicar el inventario que fija el denominador), F08 (pedir una exclusión), F09 (aprobar una exclusión) y F12 (aprobar y versionar la definición de la métrica). Cruzan el límite de confianza las fuentes de telemetría, que se modelan como zona no confiable porque pueden enviar lo que les conviene (F01 y F03), y los dueños de activos, que tienen interés en salir del denominador (F08). F10 lleva las exclusiones del registro al agregador y F02 publica el resultado en el tablero; ambos cambian de zona y de ellos depende lo que se mide y lo que se informa. F04 es el registro de decisiones, con identidades. F06, F07 y F11 van como `sin_stride`.

**Etiquetas STRIDE.** Las de F05 y F12 sobre quien publica o aprueba en nombre de otro son suplantación (S), y las de quien se excluye o aprueba a sí mismo (F08, F09, F12) son elevación de privilegios (E). Las que cambian lo que se toma por denominador (F05, F01, F08, F09, F10, F12, F02) son manipulación (T): el denominador son los que reportan, un inventario viejo, un heartbeat de otro corte o con fecha futura, una exclusión sin vencimiento o que se acumula, una definición que se reduce y una cifra neta sin los excluidos. La de F01 sobre la fuente que deja de reportar es denegación (D). Las de F02 y F04 sobre lo que no se puede reconstruir son repudio (R), y las de F02, F03 y F04 sobre lo que se oculta o se revela son divulgación (I).

**Filas reasignadas y nuevas.** La fila de F02 «Se informa cobertura sin denominador» citaba «Ventana de medición aprobada» (V01), que no sostiene el denominador: ahora cita «Denominador desde el inventario independiente» (V05). La de F02 «Se oculta lo desconocido» citaba «Umbral de obsolescencia contextual» (V02): ahora cita «Lo desconocido se muestra» (V18), y V02 queda en F01, donde una fuente deja de reportar. La de F03 y la primera de F04 citaban «Datos excluidos del registro» (V04) para una respuesta con detalle y para la falta de evidencia de la decisión: ahora citan «Respuesta mínima al origen» (V19) y «Campos del evento de decisión» (V20); V04 conserva las credenciales y los tokens. V01 pasó de F02 a F01, donde se mezclan datos de dos cortes. Se conservan las filas de F01 sobre los duplicados (V03) y la fuente que deja de reportar (V02). Son nuevas las demás filas de F05, F01, F08, F09, F10, F12, F02 y F04.

### Flujos sin análisis STRIDE

**F06 (Agregador de métricas → Deduplicación por asset_id, «deduplicar registros»).** La lectura viaja entre dos componentes de la misma zona («Agregación de métricas»): no cruza un límite de confianza, no lleva secretos ni datos sensibles y no es una operación administrativa. Lo que importa de este paso, que un activo se cuente una vez, se prueba donde llega la telemetría, en F01 (V03). **Riesgo residual:** un identificador mal asignado por la fuente (dos activos con el mismo `asset_id`) los fusiona sin que ninguna prueba lo detecte; lo cubre la conciliación manual de identificadores.

**F07 (Agregador de métricas → Ventana y umbral de obsolescencia, «aplicar ventana y umbral»).** La lectura de la ventana y del umbral ocurre dentro de la misma zona («Agregación de métricas»): no cruza un límite de confianza, no lleva secretos ni datos sensibles y no es una operación administrativa. Quién cambia la ventana y la definición se analiza en F12 (V14, V15), y el efecto de un umbral relajado se prueba en F01 (V02). **Riesgo residual:** un valor de umbral aprobado pero mal elegido se aplica tal cual; ningún caso prueba que el umbral sea adecuado para un tipo de activo real.

**F11 (Agregador de métricas → Conciliación entre inventario y telemetría, «conciliar inventario y telemetría»).** La conciliación compara dos datos que el agregador ya recibió, dentro de la misma zona («Agregación de métricas»): no cruza un límite de confianza, no lleva secretos ni datos sensibles y no es una operación administrativa. Su resultado (los activos no inventariados) se prueba donde llega la telemetría, en F01 (V06), y se publica en F02 (V18). **Riesgo residual:** la conciliación depende de que el identificador sea el mismo en el inventario y en la telemetría; ningún caso prueba la correspondencia real entre identificadores de herramientas distintas.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Inventario autoritativo → Agregador de métricas | Exportación de inventario | asset_id, criticidad, dueño, publicador_ref, snapshot_date | 🔒 interno | El inventario es la única fuente del denominador; lo publica su responsable con una sesión y lleva la fecha de la foto. |
| F01 | Colector y fuentes → Agregador de métricas | Exportación de inventario y heartbeat | asset_id, critical, last_seen, source, corte | 🔒 interno | El agregador autentica la fuente, deduplica asset_id, rechaza fechas futuras y contrasta población y ventana. |
| F06 | Agregador de métricas → Deduplicación por asset_id | Proceso interno | asset_id, source | 🔒 interno | Un activo con varios registros se cuenta una vez |
| F07 | Agregador de métricas → Ventana y umbral de obsolescencia | Lectura de parámetros | window, stale_threshold | 🔒 interno | Un activo vencido se marca obsoleto y no cubierto |
| F11 | Agregador de métricas → Conciliación entre inventario y telemetría | Proceso interno | asset_id, en_inventario, en_telemetria | 🔒 interno | La diferencia entre inventario y telemetría se calcula en cada corte y se publica. |
| F08 | Dueño del activo → Registro de exclusiones | Solicitud de exclusión | asset_id, motivo, dueño, vence, solicitante_ref | 🔒 interno | La solicitud sin motivo, dueño o vencimiento, o con un vencimiento mayor al máximo, se rechaza. |
| F09 | Aprobador de exclusiones y de la métrica → Registro de exclusiones | Aprobación de exclusión | exclusion_id, aprobador_ref, decisión | 🔒 interno | El aprobador entra con una sesión, es distinto del solicitante y no supera el tope de exclusiones. |
| F10 | Registro de exclusiones → Agregador de métricas | Lectura de exclusiones | asset_id, exclusion_id, vigente_hasta | 🔒 interno | El agregador solo aplica las exclusiones aprobadas y vigentes; al vencer, el activo vuelve al denominador. |
| F12 | Aprobador de exclusiones y de la métrica → Definición de la métrica versionada | Alta de versión de la métrica | metric_id, versión, alcance_denominador, aprobador_ref | 🔒 interno | Un cambio de alcance crea una versión nueva, publica el denominador anterior y el nuevo, y no reescribe la anterior. |
| F02 | Agregador de métricas → Tablero ejecutivo | Dataset agregado | metric_id, versión, numerator, denominator, coverage, cobertura_bruta, cobertura_neta, excluidos, no_inventariados, desconocidos, cutoff | 🔒 interno | El tablero muestra fecha, faltantes y fuente; no sustituye desconocidos por cero y publica las dos cifras con los excluidos. |
| F03 | Agregador de métricas → Colector y fuentes | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Agregador de métricas → Registro protegido | Canal de auditoría aprobado | timestamp, correlation_id, subject_ref, decisión, reason_code, policy_version, operation, object_ref, approver_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"metric_id": "M-01", "metric_version": "M-1", "numerator": 80, "denominator": 95, "coverage": 0.8421, "cobertura_bruta": 0.8, "cobertura_neta": 0.8421, "excluidos": 5, "no_inventariados": 2, "obsoletos": 3, "sin_id": 1, "desconocidos": 4, "cutoff": "2030-01-01T00:00:00Z"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos (umbrales de 24 y 168 horas, 7 días de antigüedad máxima del inventario, 90 días de vigencia de una exclusión, tope de 10 %, 5 minutos de tolerancia) son hipótesis de laboratorio, no política corporativa. Los activos, las fuentes y las personas del simulador son sintéticos.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Ventana de medición aprobada | `aprobada` | Agregador de métricas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-7: establecer las métricas que se monitorean, monitorearlas de forma continua según la estrategia e informar el estado; la guía pide una frecuencia suficiente para apoyar decisiones basadas en riesgo. Cobertura parcial: no habla de una ventana ni de una fecha de corte (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-55 v1](https://csrc.nist.gov/pubs/sp/800/55/v1/final) · apartados 2.4 y 3.2: las métricas están ligadas a un punto de referencia fijo en el tiempo, son replicables y comparables con las anteriores. Cobertura parcial: no define una ventana de medición (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Umbral de obsolescencia contextual | `según criticidad` | Agregador de métricas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-7: la guía dice que distintos tipos de controles pueden requerir distintas frecuencias de monitoreo y que las actividades se escalan según la categoría de seguridad de los sistemas. Cobertura parcial: no define cuándo un dato está obsoleto (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST CSF 2.0](https://www.nist.gov/cyberframework) · ID.AM-05: los activos se priorizan según su clasificación, criticidad, recursos e impacto en la misión. Cobertura parcial: no habla de umbrales de telemetría (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-4: ajustar el nivel de monitoreo cuando cambia el riesgo para la organización. Cobertura parcial: trata del monitoreo del sistema y no de la frescura de una métrica (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Deduplicación por identificador de activo | `asset_id` | Agregador de métricas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-8: el inventario no incluye contabilidad duplicada de componentes; la guía pide un identificador único por componente y señala que el escaneo con varios protocolos (IPv4 e IPv6) puede duplicar componentes en distintos espacios de direcciones (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué evento ocurrió, cuándo, dónde, su fuente, su resultado y la identidad asociada; la guía pide considerar los riesgos de privacidad de lo que se registra. Cobertura parcial: no dice qué excluir (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Denominador desde el inventario independiente | `inventario autoritativo` | Agregador de métricas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-8: el inventario refleja con exactitud el sistema e incluye todos los componentes. Cobertura parcial: no dice que el denominador de una métrica salga de ese inventario (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-8(7): proveer un repositorio centralizado del inventario de componentes. Cobertura parcial: no habla de métricas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-55 v1](https://csrc.nist.gov/pubs/sp/800/55/v1/final) · apartado 3.1.4: la validez de los datos es dudosa si la fuente primaria solo guarda lo que reportan unos pocos elementos de la organización. Cobertura parcial: lo dice de una base de incidentes y no de la cobertura de telemetría (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST CSF 2.0](https://www.nist.gov/cyberframework) · ID.AM-01: se mantienen inventarios del hardware que gestiona la organización. Cobertura parcial: no dice quién calcula el denominador de una métrica (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-5: la guía aclara que el inventario de PM-5 es del conjunto de sistemas de la organización y no de sus componentes (eso es CM-8). Cobertura parcial: sirve como inventario de sistemas, no como denominador de activos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Conciliación entre inventario y telemetría | `obligatoria, con la diferencia publicada` | Agregador de métricas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-8(3): detectar la presencia de componentes no autorizados; la guía avisa de que algunos tipos de componentes no soportan agentes (por ejemplo sensores y dispositivos IoT), y el patrón lo lee como que un denominador formado solo por agentes los dejaría fuera. Cobertura parcial: no habla de comparar el inventario con una métrica (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-8(2): mantener la vigencia, la integridad, la exactitud y la disponibilidad del inventario con mecanismos automáticos. Cobertura parcial: no menciona la conciliación con otra fuente (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-55 v1](https://csrc.nist.gov/pubs/sp/800/55/v1/final) · apartado 3.1.4: tener un proceso de validación que revise la integridad, la exactitud y la estructura de los datos antes de analizarlos. Cobertura parcial: no menciona inventarios (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Frescura del inventario | `7 días como máximo` | Inventario autoritativo | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-8: revisar y actualizar el inventario con la frecuencia que defina la organización. Cobertura parcial: la frecuencia la fija cada organización y los 7 días son del laboratorio (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-8(1): actualizar el inventario cuando se instalan o se retiran componentes y cuando se actualiza el sistema; la guía dice que sin esas actualizaciones es más probable que la información no quede documentada. Cobertura parcial: no fija un máximo de antigüedad (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-55 v1](https://csrc.nist.gov/pubs/sp/800/55/v1/final) · apartado 3.1.1: el momento en que se tomó la medida ayuda a identificar datos vencidos o inválidos. Cobertura parcial: habla de la medida y no del inventario (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Publicación del inventario solo por su responsable | `sesión del responsable del inventario` | Inventario autoritativo | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-2: identificar y autenticar de forma única a los usuarios de la organización y asociar esa identificación con los procesos que actúan en su nombre. Cobertura parcial: el control trata del acceso a sistemas; la sesión del publicador es la aplicación del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema. Cobertura parcial: no menciona quién publica un inventario (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-8(4): incluir en el inventario un medio para identificar a las personas responsables de administrar cada componente. Cobertura parcial: no dice quién puede publicar el inventario (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Exclusión con justificación, dueño y vencimiento | `motivo, dueño y vencimiento obligatorios` | Registro de exclusiones | [NIST SP 800-55 v1](https://csrc.nist.gov/pubs/sp/800/55/v1/final) · apartado 3.1.1: la medida define qué está dentro y fuera del alcance, y el alcance ayuda a distinguir el riesgo total del que se mide. Cobertura parcial: no habla de exclusiones con vencimiento (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-8(4): incluir en el inventario un medio para identificar a las personas responsables de administrar cada componente. Cobertura parcial: no trata de componentes que se retiran del denominador (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-55 v2](https://csrc.nist.gov/pubs/sp/800/55/v2/final) · apartado 2.4.2: el CIO asigna a personas con autoridad y recursos para remediar las excepciones que identifica el programa de mediciones. Cobertura parcial: trata de las excepciones que detecta el programa y no de quién pide excluir un activo (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Vigencia máxima de una exclusión | `90 días` | Registro de exclusiones | [NIST SP 800-55 v1](https://csrc.nist.gov/pubs/sp/800/55/v1/final) · apartado 3.1.1: el momento en que se tomó la medida ayuda a identificar datos vencidos o inválidos, y el alcance dice qué queda fuera. Cobertura parcial: ninguna fija un plazo para una exclusión (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: documentar las decisiones de cambio de configuración y revisar y aprobar o rechazar los cambios propuestos. Cobertura parcial: una exclusión del denominador no es un cambio de configuración; se usa por analogía (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Aprobador de exclusión distinto del solicitante | `distinto del solicitante, con sesión` | Aprobador de exclusiones y de la métrica | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: dividir las funciones entre personas o roles distintos para reducir el riesgo de abuso de privilegios sin colusión. Cobertura parcial: el control trata del acceso a sistemas y no de aprobar excepciones de una métrica (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: revisar los cambios propuestos y aprobarlos o rechazarlos considerando el análisis de impacto; la guía menciona comités que revisan y aprueban los cambios. Cobertura parcial: se usa por analogía (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-55 v1](https://csrc.nist.gov/pubs/sp/800/55/v1/final) · nota 8 del apartado 3.1.1: cuando es posible, quien recoge los datos es una persona o una unidad distinta del dueño de la información, para evitar un conflicto de interés y separar funciones, aunque puede no ser viable en organizaciones pequeñas. Cobertura parcial: trata del recolector y del dueño y no de las exclusiones (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Tope de exclusiones | `10 % del inventario` | Aprobador de exclusiones y de la métrica | [NIST SP 800-55 v1](https://csrc.nist.gov/pubs/sp/800/55/v1/final) · apartado 3.1.1: el alcance ayuda a explicar los riesgos agregados y a distinguir el riesgo total del que se mide. Cobertura parcial: no fija un tope de exclusiones (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Cobertura bruta y neta publicadas | `ambas, con los excluidos` | Tablero ejecutivo | [NIST SP 800-55 v1](https://csrc.nist.gov/pubs/sp/800/55/v1/final) · apartado 3.1.2: el informe de una medida incluye el contexto, como el riesgo que indica y si cabe en el apetito de riesgo de la organización; el apartado 3.1.1 pide el alcance y la fórmula. Cobertura parcial: no dice qué cifras publicar con las exclusiones (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-6: informar medidas de desempeño basadas en resultados. Cobertura parcial: no habla de mostrar la medida con y sin exclusiones (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-7: la guía pide que las salidas del monitoreo sean específicas, medibles, accionables, relevantes y oportunas. Cobertura parcial: no menciona exclusiones (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
| Cambio de denominador versionado y visible | `versión nueva con el efecto publicado` | Agregador de métricas | [NIST SP 800-55 v1](https://csrc.nist.gov/pubs/sp/800/55/v1/final) · apartados 2.4 y 3.1.1: las métricas son replicables y comparables con las anteriores, y la documentación de la medida registra la fórmula, el alcance y las partes responsables. Cobertura parcial: no habla de cambios de definición (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-55 v2](https://csrc.nist.gov/pubs/sp/800/55/v2/final) · apartado 3.1.4: las medidas existentes se retiran y se desarrollan otras cuando cambian las prácticas; la organización puede revisar las medidas con regularidad. Cobertura parcial: no trata de cambiar el denominador de una medida vigente (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: documentar las decisiones de cambio y conservar los registros de los cambios controlados. Cobertura parcial: se usa por analogía (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V14 |
| Aprobador de la métrica distinto y autenticado | `distinto del dueño de la métrica, con sesión` | Aprobador de exclusiones y de la métrica | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-6: desarrollar, monitorear e informar las medidas de desempeño. Cobertura parcial: no dice quién aprueba la definición de una medida (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-55 v2](https://csrc.nist.gov/pubs/sp/800/55/v2/final) · apartados 2.4.2 y 2.4.3: el CIO aprueba y emite políticas y procedimientos para instituir las medidas y el CISO lidera las guías internas sobre medidas. Cobertura parcial: no dice que quien aprueba sea distinto del dueño de la medida (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-2: identificar y autenticar de forma única a los usuarios de la organización. Cobertura parcial: la sesión del aprobador es la aplicación del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST CSF 2.0](https://www.nist.gov/cyberframework) · GV.OV-03: el desempeño de la gestión del riesgo de ciberseguridad se evalúa y se revisa para hacer ajustes. Cobertura parcial: no dice quién aprueba una métrica (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V15 |
| Fuente de telemetría autenticada | `obligatoria` | Agregador de métricas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-3: identificar y autenticar de forma única a los dispositivos antes de establecer una conexión; la guía admite limitar el control a algunos tipos de dispositivos por la dificultad de aplicarlo a gran escala. Cobertura parcial: trata de conexiones de dispositivos y no del origen de un heartbeat (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-4: la guía dice que la información que se recoge depende de los objetivos del monitoreo y de la capacidad de los sistemas. Cobertura parcial: no habla de autenticar la fuente (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V16 |
| Heartbeat con fecha futura | `se rechaza` | Agregador de métricas | [NIST SP 800-55 v1](https://csrc.nist.gov/pubs/sp/800/55/v1/final) · apartado 3.1.4: tener un proceso de validación que revise la integridad, la exactitud y la estructura de los datos antes de analizarlos. Cobertura parcial: no habla de fechas (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-8: los registros de auditoría usan relojes internos del sistema y registran sellos de tiempo con una referencia como UTC. Cobertura parcial: trata de los registros de auditoría y no del last_seen de un heartbeat (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V17 |
| Lo desconocido se muestra | `obligatorio` | Tablero ejecutivo | [NIST SP 800-55 v1](https://csrc.nist.gov/pubs/sp/800/55/v1/final) · apartado 3.1.5: entre los métodos para reducir la incertidumbre figura la imputación, que reemplaza un dato desconocido por un valor. El patrón no imputa: muestra lo desconocido. Discrepancia declarada con el método que describe la fuente (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-55 v1](https://csrc.nist.gov/pubs/sp/800/55/v1/final) · apartado 3.1.4: la validez de los datos es dudosa si la fuente primaria solo guarda lo que reportan unos pocos elementos. Cobertura parcial: no habla de mostrar lo desconocido (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-6: informar medidas de desempeño basadas en resultados. Cobertura parcial: no dice cómo mostrar lo desconocido (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V18 |
| Respuesta mínima al origen | `solo código de motivo` | Agregador de métricas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para corregir, sin revelar información que se pueda explotar, y mostrarlos solo a quien corresponde. Cobertura parcial: el control trata de los errores del sistema y no de la respuesta a un colector (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V19 |
| Campos del evento de decisión | `nueve campos, con el aprobador` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué evento ocurrió, cuándo, dónde, su fuente, su resultado y la identidad asociada. Cobertura parcial: no fija estos nueve campos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría de los eventos definidos con el contenido que define AU-3 (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-10: aportar evidencia irrefutable de que una persona realizó una acción; la guía incluye aprobar información entre las acciones que cubre. Cobertura parcial: no fija estos campos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V20 |
| Registro de decisiones sin edición | `solo anexar` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría y las herramientas de registro del acceso, la modificación y el borrado no autorizados. Cobertura parcial: el control no fija que el registro sea solo de anexar (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-10: aportar evidencia irrefutable de que una persona realizó una acción. Cobertura parcial: no dice cómo conservar la decisión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V21 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov de SP 800-53 no se leyó. De NIST SP 800-55 Volumen 1 (diciembre de 2024) se leyó el PDF en nvlpubs.nist.gov (medidas y métricas, documentación de las medidas, reporte, gestión y calidad de los datos, incertidumbre, características y tipos de medida) y la página de la publicación en csrc.nist.gov (`web_fetch`); del Volumen 2 el PDF final (roles y evaluación de la implementación actual); del CSF 2.0 (NIST CSWP 29) el texto de las categorías GV.OV, ID.AM y DE.CM. Esos hosts de PDF no figuran en `sources.json` y las cláusulas lo dicen. El vocabulario de NIST (sistema, oficial autorizador) es de otro dominio y se aplicó por analogía a una métrica de cobertura. No se leyeron SP 800-137, SP 800-137A ni SP 800-53A.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Ventana de medición aprobada | CA-7 pide establecer las métricas y monitorearlas de forma continua, y SP 800-55 v1 dice que las métricas están ligadas a un punto fijo en el tiempo y son replicables. Ninguna habla de una ventana ni de rechazar un dato de otro corte |
| Umbral de obsolescencia contextual | CA-7 admite distintas frecuencias según el tipo de control y escala las actividades según la categoría de seguridad; CSF ID.AM-05 prioriza los activos por criticidad; SI-4 ajusta el monitoreo cuando cambia el riesgo. Ninguna define cuándo un dato de telemetría está obsoleto. Las 24 y 168 horas son del laboratorio |
| Deduplicación por identificador de activo | CM-8 pide un inventario sin contabilidad duplicada y la guía pide un identificador único por componente. Se corrigió la cita anterior de PM-5 para este parámetro: la guía de PM-5 dice que es el inventario de sistemas y no de componentes |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe contener un registro y menciona los riesgos de privacidad del registro, no qué excluir |
| Denominador desde el inventario independiente | **Hipótesis.** CM-8 y CM-8(7) tratan de un inventario completo y centralizado, SP 800-55 v1 (3.1.4) dice que la validez es dudosa si la fuente solo guarda lo que reportan unos pocos elementos, y CSF ID.AM-01 pide mantener los inventarios. Ninguna dice que el denominador de una métrica salga de un inventario independiente de la telemetría. PM-5 se cita para delimitar: es un inventario de sistemas, no de activos |
| Conciliación entre inventario y telemetría | **Hipótesis.** CM-8(3) pide detectar componentes no autorizados y avisa de que algunos no soportan agentes, CM-8(2) pide un inventario vigente y exacto, y SP 800-55 v1 pide validar los datos antes de analizarlos. Ninguna pide comparar el inventario con una métrica ni publicar la diferencia |
| Frescura del inventario | CM-8 pide revisar y actualizar el inventario con la frecuencia que defina la organización y CM-8(1) actualizarlo en altas y bajas. Los 7 días son del laboratorio |
| Publicación del inventario solo por su responsable | **Hipótesis.** IA-2 y AC-3 tratan de autenticar y autorizar a los usuarios de un sistema, y CM-8(4) de identificar a los responsables de cada componente. Ninguna dice quién publica un inventario |
| Exclusión con justificación, dueño y vencimiento | **Hipótesis.** SP 800-55 v1 (3.1.1) pide definir qué está dentro y fuera del alcance, CM-8(4) identifica responsables y SP 800-55 v2 asigna a personas la remediación de las excepciones que detecta el programa. Ninguna habla de excluir un activo con vencimiento |
| Vigencia máxima de una exclusión | **Hipótesis (valor).** Ninguna fuente leída fija un plazo para una exclusión; los 90 días son del laboratorio. CM-3 (documentar las decisiones de cambio) se usa por analogía |
| Aprobador de exclusión distinto del solicitante | **Hipótesis.** AC-5 trata de separar funciones en el acceso a sistemas, CM-3 de aprobar o rechazar los cambios propuestos y SP 800-55 v1 (nota 8 de 3.1.1) pide, cuando es posible, que el recolector de los datos no sea el dueño de la información. Discrepancia: la nota 8 admite que no sea viable en organizaciones pequeñas; el patrón pide un aprobador distinto y no cubre esa alternativa |
| Tope de exclusiones | **Hipótesis (valor).** SP 800-55 v1 pide distinguir el riesgo total del que se mide, pero ninguna fuente leída fija un tope; el 10 % es del laboratorio |
| Cobertura bruta y neta publicadas | **Hipótesis.** SP 800-55 v1 (3.1.2) pide dar contexto al informar una medida, PM-6 informar medidas basadas en resultados y CA-7 salidas específicas, medibles y oportunas. Ninguna dice qué cifras publicar con las exclusiones |
| Cambio de denominador versionado y visible | **Hipótesis.** SP 800-55 v1 pide métricas replicables y comparables con las anteriores, y v2 que las medidas se revisen y se retiren cuando cambian las prácticas; CM-3 pide documentar las decisiones de cambio. Ninguna trata de cambiar el denominador de una medida vigente |
| Aprobador de la métrica distinto y autenticado | **Hipótesis.** PM-6, SP 800-55 v2 (el CIO aprueba las políticas para instituir las medidas), IA-2 y CSF GV.OV-03 no dicen que quien aprueba una definición sea distinto de su dueño |
| Fuente de telemetría autenticada | **Hipótesis.** IA-3 pide identificar y autenticar dispositivos antes de una conexión y admite limitar el control a algunos tipos; SI-4 dice que lo recogido depende de los objetivos del monitoreo. Ninguna trata del origen de un heartbeat |
| Heartbeat con fecha futura | **Hipótesis.** SP 800-55 v1 pide validar la integridad, la exactitud y la estructura de los datos y AU-8 fija sellos de tiempo en los registros de auditoría. Ninguna trata de rechazar un último contacto posterior al corte; la tolerancia de 5 minutos es del laboratorio |
| Lo desconocido se muestra | **Hipótesis, con discrepancia.** SP 800-55 v1 (3.1.5) lista la imputación (reemplazar datos desconocidos por un valor) entre los métodos para reducir la incertidumbre; el patrón no imputa y muestra lo desconocido. PM-6 informa medidas y 3.1.4 dice que la validez es dudosa si faltan elementos. Ninguna fija mostrar los desconocidos |
| Respuesta mínima al origen | **Hipótesis.** SI-11 pide mensajes de error sin información explotable; no habla de colectores de telemetría ni de que el origen ajuste lo que envía |
| Campos del evento de decisión | **Hipótesis (valor).** AU-3 y AU-12 dicen qué debe contener un registro y que se genere, y AU-10 incluye aprobar información entre las acciones que no se pueden repudiar; los nueve campos y qué decisiones auditar son criterio del patrón |
| Registro de decisiones sin edición | **Hipótesis.** AU-9 pide proteger la información de auditoría de la modificación y el borrado no autorizados; que el registro sea solo de anexar es una elección del patrón |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Ventana de medición aprobada | `aprobada` | la ventana de medición y la fecha de corte están definidas y aprobadas, y un dato de otro corte se rechaza | Datos de períodos distintos mezclados y una cobertura que no se puede reproducir. | Ventanas muy cortas son ruidosas; muy largas ocultan caídas. | V01 |
| Umbral de obsolescencia contextual | `según criticidad` | un activo que no reporta dentro del umbral de su criticidad se marca como obsoleto y no como cubierto, y el umbral de un activo crítico es más corto que el de uno estándar | Activos muertos cuentan como cubiertos. | Un umbral corto genera falsas alarmas; largo oculta caídas. | V02 |
| Deduplicación por identificador de activo | `asset_id` | los registros se deduplican por identificador único de activo y un activo con varios registros cuenta una vez | Cobertura inflada por duplicados. | Identificadores inconsistentes requieren conciliación previa. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido de sesión | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Denominador desde el inventario independiente | `inventario autoritativo` | el denominador sale de un inventario independiente de la telemetría, de modo que un activo sin telemetría cuenta como no cubierto y no desaparece | El denominador son los que reportan y la cobertura sale siempre alta, como el 98 % del relato con una cobertura real de 60 %. | Exige mantener un inventario fuera de la herramienta de telemetría y conciliar sus identificadores. | V05 |
| Conciliación entre inventario y telemetría | `obligatoria, con la diferencia publicada` | cada corte compara el inventario con lo que reporta la telemetría y publica la diferencia: los activos que reportan sin estar en el inventario se informan como no inventariados y no se cuentan como cubiertos ni se descartan | Un activo que reporta sin estar inventariado, o uno inventariado que nunca reportó, pasa inadvertido y la cobertura no cambia. | Conciliar exige identificadores comunes entre inventario y herramientas; el primer corte suele mostrar una diferencia grande. | V06 |
| Frescura del inventario | `7 días como máximo` | si la foto del inventario es más antigua que el máximo, la cobertura se marca como denominador vencido y no se publica como vigente | Un inventario viejo no refleja altas ni bajas y la cobertura se calcula sobre una población que ya no existe. | Un máximo corto obliga a automatizar la publicación del inventario; uno largo deja pasar altas y bajas. | V07 |
| Publicación del inventario solo por su responsable | `sesión del responsable del inventario` | solo el responsable del inventario, con una sesión autenticada, publica una foto del inventario; el resto lo lee | Quien quiere subir la cobertura quita del inventario los activos débiles y nadie lo nota. | Un único publicador es un cuello de botella; se compensa con una publicación automática desde la fuente con la identidad del responsable. | V08 |
| Exclusión con justificación, dueño y vencimiento | `motivo, dueño y vencimiento obligatorios` | toda exclusión del denominador lleva motivo, dueño y fecha de vencimiento; sin alguno de los tres se rechaza | Un activo se excluye sin motivo ni responsable y nadie vuelve a revisarlo. | Pedir motivo y dueño ralentiza las altas de excepciones legítimas, como un equipo en reparación. | V09 |
| Vigencia máxima de una exclusión | `90 días` | una exclusión no dura más del máximo y, al vencer, el activo vuelve al denominador | Las exclusiones temporales se vuelven permanentes y el denominador se encoge sin que nadie lo decida. | Un plazo corto obliga a renovar a menudo; se compensa con una renovación que pida la misma aprobación. | V10 |
| Aprobador de exclusión distinto del solicitante | `distinto del solicitante, con sesión` | quien aprueba una exclusión es distinto de quien la pidió y entra con una sesión autenticada | El dueño del activo se excluye a sí mismo del denominador y mejora su cobertura. | En un equipo pequeño no siempre hay otra persona; se declara la alternativa y se registra. | V11 |
| Tope de exclusiones | `10 % del inventario` | las exclusiones vigentes no superan el tope del inventario; una más se rechaza hasta que otra venza o se escale a quien fija el tope | Se excluye a los activos problemáticos hasta que la cobertura llega al objetivo. | Un tope bajo bloquea excepciones legítimas tras un incidente que afecta a muchos activos; se compensa con una escalada aprobada. | V12 |
| Cobertura bruta y neta publicadas | `ambas, con los excluidos` | el tablero publica la cobertura sobre el inventario completo y la cobertura sin los excluidos, con la cantidad de excluidos | Se informa solo la cifra neta y el efecto de las exclusiones queda oculto. | Dos cifras confunden a quien lee sin contexto; se compensa con una nota fija de qué significa cada una. | V13 |
| Cambio de denominador versionado y visible | `versión nueva con el efecto publicado` | un cambio en la definición del denominador crea una versión nueva, publica el denominador anterior y el nuevo, y no reescribe los resultados de la versión anterior | Se reduce el denominador a los activos críticos justo cuando la cobertura de todos cae y no queda rastro del cambio. | Versionar cada cambio genera series con cortes; se compensa con una tabla de equivalencias entre versiones. | V14 |
| Aprobador de la métrica distinto y autenticado | `distinto del dueño de la métrica, con sesión` | la definición de la métrica y sus cambios los aprueba una persona distinta del dueño de la métrica, con una sesión autenticada | El dueño de la métrica la redefine a su favor. | Un aprobador independiente tarda más; se compensa con una revisión programada de las definiciones. | V15 |
| Fuente de telemetría autenticada | `obligatoria` | un heartbeat solo se acepta de una fuente registrada y con una sesión autenticada; los demás se rechazan | Quien envía heartbeats falsos hace aparecer como cubierto a un activo que no reporta. | Autenticar todas las fuentes puede dejar fuera dispositivos que no soportan un agente; se declaran como excluidos o con otra fuente. | V16 |
| Heartbeat con fecha futura | `se rechaza` | un heartbeat con fecha de último contacto posterior al corte (más la tolerancia) se rechaza y no hace que un activo figure como cubierto | Un heartbeat con una fecha lejana en el futuro mantiene a un activo como vigente para siempre. | Una tolerancia muy chica rechaza heartbeats de relojes con deriva; una muy grande deja pasar fechas falsas. | V17 |
| Lo desconocido se muestra | `obligatorio` | el tablero muestra la cantidad de desconocidos (registros sin identificador y activos obsoletos) y no los reemplaza por cero ni los suma a lo cubierto | Lo que no se sabe desaparece del número y la cobertura sale mejor de lo que es. | Mostrar desconocidos preocupa a quien lee; se compensa explicando qué significa cada categoría. | V18 |
| Respuesta mínima al origen | `solo código de motivo` | la respuesta al colector lleva el identificador de correlación, la decisión y un código de motivo, sin umbrales ni parte del inventario | Quien envía heartbeats aprende los umbrales o qué activos faltan y ajusta lo que envía. | El colector tiene menos pistas para corregir su envío; se compensa con un código de motivo documentado. | V19 |
| Campos del evento de decisión | `nueve campos, con el aprobador` | cada decisión (publicar el inventario, aceptar o rechazar una exclusión, aprobar la métrica, rechazar un heartbeat) deja un evento con los nueve campos de config.yaml y el aprobador | No se puede reconstruir quién excluyó un activo ni quién aprobó la métrica. | Más campos aumentan el volumen y el cuidado con los datos personales del aprobador. | V20 |
| Registro de decisiones sin edición | `solo anexar` | el registro solo admite anexar eventos y un error se corrige con un evento nuevo que enlaza al anterior | Se edita la decisión sobre una exclusión o una aprobación después de tomada. | Corregir un error de captura exige un evento nuevo y deja el error a la vista; se compensa enlazando los eventos. | V21 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Agregador de métricas | [Parámetros del componente](config.yaml) | [Ventana de medición aprobada](Validacion.md#v01)<br>[Umbral de obsolescencia contextual](Validacion.md#v02)<br>[Deduplicación por identificador de activo](Validacion.md#v03)<br>[Denominador desde el inventario independiente](Validacion.md#v05)<br>[Conciliación entre inventario y telemetría](Validacion.md#v06)<br>[Cambio de denominador versionado y visible](Validacion.md#v14)<br>[Fuente de telemetría autenticada](Validacion.md#v16)<br>[Heartbeat con fecha futura](Validacion.md#v17)<br>[Respuesta mínima al origen](Validacion.md#v19) |
| Inventario autoritativo | [Parámetros del componente](config.yaml) | [Frescura del inventario](Validacion.md#v07)<br>[Publicación del inventario solo por su responsable](Validacion.md#v08) |
| Registro de exclusiones | [Parámetros del componente](config.yaml) | [Exclusión con justificación, dueño y vencimiento](Validacion.md#v09)<br>[Vigencia máxima de una exclusión](Validacion.md#v10) |
| Aprobador de exclusiones y de la métrica | [Parámetros del componente](config.yaml) | [Aprobador de exclusión distinto del solicitante](Validacion.md#v11)<br>[Tope de exclusiones](Validacion.md#v12)<br>[Aprobador de la métrica distinto y autenticado](Validacion.md#v15) |
| Tablero ejecutivo | [Parámetros del componente](config.yaml) | [Cobertura bruta y neta publicadas](Validacion.md#v13)<br>[Lo desconocido se muestra](Validacion.md#v18) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del evento de decisión](Validacion.md#v20)<br>[Registro de decisiones sin edición](Validacion.md#v21) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_cobertura_simulada.py`](pruebas/test_cobertura_simulada.py) | Criterio de V01 a V21 contra un servicio de cobertura simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), y contra variantes defectuosas de `config.yaml`. Los activos, los inventarios, los heartbeats, las fuentes, las personas y los días son diccionarios y números en memoria con nombres sintéticos; no hay herramienta de telemetría, inventario, directorio ni tablero reales. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1
```

## Operación y escenarios de fallo

- Activo sin identificador: cuenta como desconocido y se muestra; no se descarta ni se cuenta como cubierto.
- Fuente caída: se señala, no se descarta; sus activos pasan a obsoletos al vencer el umbral de su criticidad.
- Cambio de inventario: se versiona el denominador y un cambio de definición de la métrica crea una versión nueva con el efecto publicado.
- Activo que reporta y no está inventariado: se informa como no inventariado, se investiga su alta y no suma a la cobertura.
- Dispositivo que no soporta agente (sensor, IoT): queda en el denominador como no cubierto, o con otra fuente de telemetría, o como exclusión justificada con vencimiento; no desaparece.
- Inventario vencido: el tablero marca el denominador como vencido y no publica la cobertura como vigente hasta que el responsable publique una foto nueva.
- Exclusión vencida: el activo vuelve al denominador; renovarla pide la misma aprobación.
- Tope de exclusiones superado (por ejemplo tras un incidente que afecta a muchos activos): se escala a quien fija el tope y la decisión queda registrada.
- Aprobador no disponible en un equipo pequeño: se declara y se registra la alternativa (una revisión posterior independiente); no se salta la aprobación.
- Registro con un error de captura: se corrige con un evento nuevo que enlaza al anterior; el original no se edita.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; SP 800-55 v1 y v2 y el CSF 2.0 con su texto, en un host que no figura en `sources.json`. OSA se leyó en tarjetas locales y no tiene un patrón equivalente. SP 800-137, SP 800-137A, SP 800-53A, ISO/IEC 27001 y 27004 no se leyeron. OWASP API Security no aplica a este patrón, que no es una API.
- **Aplicabilidad:** CM-8, CA-7 y PM-6 describen el inventario y el monitoreo de un sistema de una agencia federal de Estados Unidos; para el denominador de una métrica son contexto y no requisito. Las citas dicen qué texto se leyó; no afirman que el patrón cumpla esas publicaciones.
- **Inventario:** el patrón no puede comprobar que el inventario esté completo. Si falta un activo en el inventario y en la telemetría, ninguna cifra lo muestra; V05 y V06 prueban que el control exista, y el descubrimiento real de activos sigue siendo trabajo de otro dominio.
- **Cobertura no es detección:** que un activo reporte no demuestra que lo que reporta sirva para detectar un ataque; este patrón mide presencia, no calidad ni cobertura de detección.
- **Valores:** los umbrales de 24 y 168 horas, los 7 días del inventario, los 90 días de una exclusión, el tope de 10 % y la tolerancia de 5 minutos son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Independencia:** SP 800-55 v1 admite que separar al recolector del dueño de la información puede no ser viable en organizaciones pequeñas; el patrón pide un aprobador distinto del solicitante y del dueño de la métrica.
- **Imputación:** SP 800-55 v1 describe la imputación como método para reducir la incertidumbre; el patrón elige mostrar lo desconocido y no imputar.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo y no toca ninguna herramienta de telemetría ni de inventario.
- **Solapamientos:** la aprobación de exclusiones y de la métrica (F09, F12) y su registro (V20, V21) se parecen a «Decisión delegada y registro de autoridad» (patrón 4 del dominio) y a las decisiones de «Tratamiento y aceptación de riesgo residual» (patrón 1, V15 a V18 de ese patrón; V19 a V21 de este repiten la respuesta mínima, los campos y el registro sin ediciones). «Evaluación basada en resultados observables» (patrón 2) usa muestras y evidencia por capa; este patrón define qué se mide y su denominador, y aquel no. «Registro de aplicabilidad y evidencia» (patrón 6) puede consumir la cobertura como evidencia, y este patrón no define ese registro.
- **Dependencias:** el inventario y su descubrimiento (CMDB, endpoints, identidades), la telemetría y el SOC (dominio de monitoreo) y el directorio de aprobadores son de otros dominios y solo se registran; las políticas de `01. Gobierno y Riesgo/Políticas/` no se modifican.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Definir la fuente de verdad del inventario, quién la publica y cada cuánto.
2. Aprobar la ventana.
3. Mostrar faltantes en el tablero.
4. Registrar fuentes de telemetría autenticadas y conciliar su identificador de activo con el del inventario.
5. Definir quién aprueba las exclusiones y la métrica, el máximo de vigencia y el tope.
6. Publicar la cobertura bruta y la neta con los excluidos.
7. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CA-7, PM-6, SI-4, CM-8, CM-8(1), CM-8(2), CM-8(3), CM-8(4), CM-8(7), PM-5, CM-3, AC-3, AC-5, IA-2, IA-3, AU-3, AU-8, AU-9, AU-10, AU-12 y SI-11. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov no se leyó. AU-6 y PM-31 se leyeron y no se usan como fundamento: tratan de revisar registros y de la estrategia de monitoreo continuo de la organización, no del denominador de una métrica.
- [NIST SP 800-55 v1](https://csrc.nist.gov/pubs/sp/800/55/v1/final): se leyó el PDF en nvlpubs.nist.gov (host no registrado en `sources.json`) en las métricas (2.4), la documentación de las medidas (3.1.1), el reporte (3.1.2), la gestión y la calidad de los datos (3.1.3 y 3.1.4), la incertidumbre (3.1.5), las características (3.2) y los tipos de medida (3.3), y la página de la publicación en csrc.nist.gov.
- [NIST SP 800-55 v2](https://csrc.nist.gov/pubs/sp/800/55/v2/final): se leyó el PDF final en nvlpubs.nist.gov (host no registrado) en los roles (2.4) y la evaluación de la implementación actual (3.1.4).
- [NIST CSF 2.0](https://www.nist.gov/cyberframework): se leyó el texto de ID.AM-01 a ID.AM-08, GV.OV-01 a GV.OV-03 y DE.CM-01 a DE.CM-09 en el PDF de NIST CSWP 29 (nvlpubs.nist.gov, host no registrado).
- [OSA SP-043 Security Metrics and Measurement](../../../../osa/patterns/sp-043.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-043/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)) y [OSA SP-038 Vulnerability Management and Patching](../../../../osa/patterns/sp-038.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-038/), misma licencia): se leyeron las tarjetas locales. No hay un patrón de OSA equivalente. SP-043 trae T-43-007 (la medición solo cubre lo que ve y los activos no administrados quedan invisibles), T-43-003 (un tablero verde oculta áreas críticas en rojo), T-43-006 (manipulación de las fuentes de datos de las métricas) y T-43-001 (optimizar la métrica en vez del resultado), que este patrón cubre en parte con el denominador independiente, lo desconocido visible, la fuente autenticada y las exclusiones con aprobador y tope. SP-038 trae T-VM-009 (sistemas de TI en la sombra sin escanear fuera del alcance), con CM-08 y PM-05 entre sus controles. Contraste: la tarjeta de SP-043 asocia T-43-007 con CA-07, RA-05 y PM-06 y no lista CM-08; el patrón sí usa CM-8 como base del denominador. Estas tarjetas no traen CM-8(3), IA-3, AU-8 ni AC-5.
- Los demás valores (umbrales por criticidad, vigencia de la exclusión, tope, tolerancia de fecha y los nueve campos del evento) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
