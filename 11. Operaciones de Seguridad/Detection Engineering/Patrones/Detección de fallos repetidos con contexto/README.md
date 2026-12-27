# Detección de fallos repetidos con contexto

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Una regla detecta fallos de autenticación repetidos agrupándolos por cuenta y ventana, con umbrales probados y con pruebas positivas y negativas.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-26, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Normalización del evento, regla versionada, umbral y ventana, exclusiones justificadas y pruebas |
| Alcance ampliado (versión 0.2) | Hora en UTC, agrupación por cuenta y por origen, umbral por criticidad de la cuenta, vencimiento de las exclusiones, vigilancia de la fuente silenciosa, prioridad cuando falta contexto, una alerta por cuenta y ventana, respuesta mínima, ocho campos del evento y registro de solo anexar |
| Fuera de alcance | Respuesta a la alerta (triage) y reglas sin relación con autenticación |
| Fuera de alcance ampliado (versión 0.2) | El SIEM, el proveedor de identidad y la fuente de contexto reales; el bloqueo o la contención de cuentas; el despliegue de la regla en un producto concreto; la gestión de casos del SOC; la llegada de eventos fuera de orden o tardía (el modelo y sus pruebas evalúan los eventos en el orden en que llegan) |

## Aplicabilidad

**Úsalo cuando:** se necesita detectar ataques de fuerza bruta o abuso de credenciales sin saturar al SOC de falsos positivos.

**No lo uses (o adáptalo) cuando:** no hay eventos de autenticación centralizados.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Una regla alerta por cada fallo de inicio de sesión: el SOC recibe miles de alertas diarias y deja de mirarlas. Otra regla, con un umbral muy alto, nunca dispara y un ataque de adivinación de contraseñas pasa durante semanas.

**La idea.** La regla agrupa eventos normalizados por cuenta y por origen dentro de una ventana, usa un umbral derivado de una línea base y se versiona. Cada alerta indica regla, versión, conteo y ventana; las exclusiones están justificadas y vencen, y la regla tiene casos de prueba positivos (dispara con 5) y negativos (no dispara con 4). Si la fuente se calla, también alerta.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Llegan eventos de autenticación**

Intentos fallidos y exitosos con usuario, origen, resultado y hora en UTC; una fuente que se calla genera su propia alerta.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph AUT["Fuente de autenticación<br/>&nbsp;"]
  A["👤 Fuente de autenticación<br/>eventos normalizados"]
  IDP["🔑 Proveedor de identidad"]
 end
 subgraph SIE["Regla de correlación SIEM<br/>&nbsp;"]
  B["🛡 Regla de correlación SIEM<br/>umbral, ventana, agrupación"]
  SIL{{"🔇 Vigilancia de la fuente silenciosa"}}
 end
 IDP -.->|"F05 · eventos de autenticación"| A
 A -->|"F01 · evento de autenticación"| B
 A -.->|"F09 · volumen de eventos por fuente"| SIL
 B -->|"F03 · resultado"| A
 style AUT fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style SIE fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#d97706,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Proveedor de identidad → Fuente de autenticación | Eventos | usuario, origen, resultado, event_time | 🔒 interno | El evento incluye la hora normalizada |
| F01 | Fuente de autenticación → Regla de correlación SIEM | Evento normalizado | event_type, account_ref, source_ref, event_time | 🔒 interno | La regla verifica campo y fuente; agrupa por cuenta y ventana sin asumir compromiso. |
| F09 | Fuente de autenticación → Vigilancia de la fuente silenciosa | Conteo por fuente | source_ref, last_event_time, event_count | 🔒 interno | La vigilancia compara el último evento con el silencio máximo. |
| F03 | Regla de correlación SIEM → Fuente de autenticación | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se gestiona la regla**

La regla y sus exclusiones se despliegan con versión, pruebas positiva y negativa y justificación.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SIE["Regla de correlación SIEM<br/>&nbsp;"]
  B["🛡 Regla de correlación SIEM<br/>umbral, ventana, agrupación"]
 end
 subgraph GOB["Gestión de reglas<br/>&nbsp;"]
  RUL[/"📦 Reglas y exclusiones versionadas<br/>con pruebas"/]
 end
 RUL -->|"F08 · regla y exclusiones desplegadas"| B
 style SIE fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style GOB fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Reglas y exclusiones versionadas → Regla de correlación SIEM | Despliegue de regla | rule_id, rule_version, tests, exclusions | 🔒 interno | El despliegue exige versión nueva, pruebas positiva y negativa y exclusiones justificadas. |

**3. La regla correlaciona con contexto**

Agrupa por usuario y origen, aplica el umbral según la criticidad y enriquece con contexto.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SIE["Regla de correlación SIEM<br/>&nbsp;"]
  B["🛡 Regla de correlación SIEM<br/>umbral, ventana, agrupación"]
  CTX[("🧩 Contexto del usuario<br/>geografía · dispositivo · rol")]
  UMB[/"📏 Umbrales por criticidad"/]
 end
 B -->|"F06 · enriquecer con contexto"| CTX
 B -->|"F07 · aplicar umbral por criticidad"| UMB
 style SIE fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Regla de correlación SIEM → Contexto del usuario | Enriquecimiento | usuario, dispositivo, rol | 🔒 interno | Sin contexto, la prioridad sube |
| F07 | Regla de correlación SIEM → Umbrales por criticidad | Lectura de parámetros | umbral, ventana, criticidad | 🔒 interno | El umbral depende de la criticidad |

**4. El SOC recibe un caso con contexto**

La alerta llega con evidencia, versión de la regla y prioridad; no se le pide reconstruirla.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SIE["Regla de correlación SIEM<br/>&nbsp;"]
  B["🛡 Regla de correlación SIEM<br/>umbral, ventana, agrupación"]
  SIL{{"🔇 Vigilancia de la fuente silenciosa"}}
 end
 subgraph SOC["Triage SOC<br/>&nbsp;"]
  C[("⚙ Triage SOC<br/>alerta con contexto")]
 end
 subgraph REG["Registro<br/>&nbsp;"]
  L[("🗄 Registro protegido")]
 end
 SIL -->|"F10 · alerta de fuente silenciosa"| C
 B -->|"F02 · alerta versionada"| C
 B -.->|"F04 · decisión y correlación"| L
 style SIE fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style SOC fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style REG fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F10 | Vigilancia de la fuente silenciosa → Triage SOC | Alerta interna | source_ref, silence_seconds | 🔒 interno | El SOC recibe la alerta con la fuente y el tiempo de silencio. |
| F02 | Regla de correlación SIEM → Triage SOC | Alerta versionada | rule_id, rule_version, count, window_seconds, severity, context | 🔒 interno | El triage correlaciona señales, exclusiones justificadas y la prueba positiva y negativa. |
| F04 | Regla de correlación SIEM → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, rule_id, rule_version | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟨 Gobierno y decisión · ⬜ Observabilidad. Flechas: línea punteada naranja = telemetría · línea continua = flujo de la petición; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Fuente de autenticación<br/>eventos normalizados
 participant n_IDP as 🔑 Proveedor de identidad
 participant n_B as 🛡 Regla de correlación SIEM<br/>umbral, ventana, agrupación
 participant n_CTX as 🧩 Contexto del usuario<br/>geografía · dispositivo · rol
 participant n_UMB as 📏 Umbrales por criticidad
 participant n_SIL as 🔇 Vigilancia de la fuente silenciosa
 participant n_RUL as 📦 Reglas y exclusiones versionadas<br/>con pruebas
 participant n_C as ⚙ Triage SOC<br/>alerta con contexto
 participant n_L as 🗄 Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_SIL: 1. Llegan eventos de autenticación
 n_IDP-->>n_A: F05 · eventos de autenticación
 n_A->>n_B: F01 · evento de autenticación
 n_A-->>n_SIL: F09 · volumen de eventos por fuente
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_RUL: 2. Se gestiona la regla
 n_RUL->>n_B: F08 · regla y exclusiones desplegadas
 end
 rect rgb(255,244,229)
 Note over n_B,n_UMB: 3. La regla correlaciona con contexto
 n_B->>n_CTX: F06 · enriquecer con contexto
 n_B->>n_UMB: F07 · aplicar umbral por criticidad
 end
 rect rgb(245,243,255)
 Note over n_B,n_L: 4. El SOC recibe un caso con contexto
 n_SIL->>n_C: F10 · alerta de fuente silenciosa
 n_B->>n_C: F02 · alerta versionada
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una detección

El proveedor de identidad envía eventos de autenticación con su hora (F05) y la fuente los entrega a la regla (F01). La regla lleva la hora a UTC y rechaza el evento sin zona (V08). Cuenta los fallos de cada cuenta dentro de la ventana contra el umbral de su criticidad (F07), y también las cuentas distintas que fallan desde un mismo origen (F01). Antes de alertar, aplica solo las exclusiones vigentes (F08). Si supera el umbral, abre una alerta por cuenta y ventana con la versión de la regla, el conteo y la prioridad: sin contexto de la cuenta (F06), la prioridad sube (F02). Si una fuente deja de enviar eventos, la vigilancia lo detecta (F09) y avisa al SOC (F10). Una regla o una exclusión se despliegan solo con versión nueva, pruebas positiva y negativa y justificación con vencimiento (F08). El origen recibe la decisión y un código de motivo (F03), y cada decisión deja un evento de ocho campos en un registro de solo anexar (F04).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Normalizar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Pruebas positivas y negativas obligatorias"]:::ctl
  c1_2["Hora normalizada en UTC"]:::ctl
  c1_3["Vigilancia de la fuente silenciosa"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3
 end
 subgraph S2["2 · Calibrar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Umbral y ventana desde línea base"]:::ctl
  c2_2["Umbral por criticidad de la cuenta"]:::ctl
  c2_3["Agrupación por cuenta y por origen"]:::ctl
  c2_4["Exclusiones justificadas con vencimiento"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3 ~~~ c2_4
 end
 subgraph S3["3 · Versionar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Regla versionada"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Alertar"]
  direction TB
  sp4[" "]:::sep
  c4_1["La falta de contexto sube la prioridad"]:::ctl
  c4_2["Una alerta por cuenta y ventana"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 subgraph S5["5 · Registrar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Datos excluidos del registro"]:::ctl
  c5_2["Campos del evento de detección"]:::ctl
  c5_3["Registro de solo anexar"]:::ctl
  c5_4["Respuesta mínima al origen"]:::ctl
  sp5 ~~~ c5_1 ~~~ c5_2 ~~~ c5_3 ~~~ c5_4
 end
 S1 --> S2 --> S3 --> S4 --> S5
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S5 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c2_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c5_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v13" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un evento sin hora normalizada se cuenta en una ventana equivocada y la regla no dispara"]:::amen
  g1_2["Fuente que deja de enviar eventos y la regla se calla"]:::amen
  g1_3["Eventos mal normalizados que evaden la regla"]:::amen
  g1_4["El atacante reparte pocos intentos entre muchas cuentas y ninguna llega al umbral"]:::amen
  g1_5["Un contexto ausente o desactualizado baja la prioridad de un ataque real"]:::amen
  g1_6["Una cuenta privilegiada usa el umbral de una común y un ataque contra ella tarda más en verse"]:::amen
  g1_7["Una regla cambia sin versión nueva y no se sabe qué cambió"]:::amen
  g1_8["Una regla sin pruebas positivas y negativas llega a producción"]:::amen
  g1_9["Una exclusión sin justificación ni vencimiento silencia la detección de una cuenta"]:::amen
  g1_10["No se sabe qué versión de la regla alertó"]:::amen
  g1_11["Exceso de falsos positivos satura al SOC"]:::amen
  g1_12["Cada intento adicional abre otra alerta y el SOC deja de mirarlas"]:::amen
  g1_13["La respuesta revela por qué falló la validación"]:::amen
  g1_14["No se puede demostrar qué decisión se tomó y por qué"]:::amen
  g1_15["El registro guarda credenciales o tokens"]:::amen
  g1_16["Se modifica o borra una alerta o un evento ya registrado"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14 ~~~ g1_15 ~~~ g1_16
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-92, CSF 2.0, ATT&CK y Sigma con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SI-4"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AU-6"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AU-5"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · AU-8"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · AU-9"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · CA-2"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_15 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_16 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Normalizar** — _¿El evento es confiable?_<br>Si falla: reglas que se evaden o que no ven la ventana correcta.
- **2 · Calibrar** — _¿Qué umbral?_<br>Si falla: saturación o ceguera.
- **3 · Versionar** — _¿Qué regla alertó?_<br>Si falla: cambios sin trazabilidad.
- **4 · Alertar** — _¿La alerta es útil?_<br>Si falla: alertas sin contexto o repetidas.
- **5 · Registrar** — _¿Qué se alertó?_<br>Si falla: sin evidencia.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Normalizar | Pruebas positivas y negativas obligatorias | [Validacion.md#v02](Validacion.md#v02) |
|  | Hora normalizada en UTC | [Validacion.md#v08](Validacion.md#v08) |
|  | Vigilancia de la fuente silenciosa | [Validacion.md#v05](Validacion.md#v05) |
| 2 · Calibrar | Umbral y ventana desde línea base | [Validacion.md#v01](Validacion.md#v01) |
|  | Umbral por criticidad de la cuenta | [Validacion.md#v06](Validacion.md#v06) |
|  | Agrupación por cuenta y por origen | [Validacion.md#v14](Validacion.md#v14) |
|  | Exclusiones justificadas con vencimiento | [Validacion.md#v07](Validacion.md#v07) |
| 3 · Versionar | Regla versionada | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Alertar | La falta de contexto sube la prioridad | [Validacion.md#v09](Validacion.md#v09) |
|  | Una alerta por cuenta y ventana | [Validacion.md#v10](Validacion.md#v10) |
| 5 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
|  | Campos del evento de detección | [Validacion.md#v11](Validacion.md#v11) |
|  | Registro de solo anexar | [Validacion.md#v12](Validacion.md#v12) |
|  | Respuesta mínima al origen | [Validacion.md#v13](Validacion.md#v13) |

**Riesgos cubiertos:** [Un evento sin hora normalizada se cuenta en una ventana equivocada y la regla no dispara](Validacion.md#v08) · [Fuente que deja de enviar eventos y la regla se calla](Validacion.md#v05) · [Eventos mal normalizados que evaden la regla](Validacion.md#v02) · [El atacante reparte pocos intentos entre muchas cuentas y ninguna llega al umbral](Validacion.md#v14) · [Un contexto ausente o desactualizado baja la prioridad de un ataque real](Validacion.md#v09) · [Una cuenta privilegiada usa el umbral de una común y un ataque contra ella tarda más en verse](Validacion.md#v06) · [Una regla cambia sin versión nueva y no se sabe qué cambió](Validacion.md#v03) · [Una regla sin pruebas positivas y negativas llega a producción](Validacion.md#v02) · [Una exclusión sin justificación ni vencimiento silencia la detección de una cuenta](Validacion.md#v07) · [No se sabe qué versión de la regla alertó](Validacion.md#v03) · [Exceso de falsos positivos satura al SOC](Validacion.md#v01) · [Cada intento adicional abre otra alerta y el SOC deja de mirarlas](Validacion.md#v10) · [La respuesta revela por qué falló la validación](Validacion.md#v13) · [No se puede demostrar qué decisión se tomó y por qué](Validacion.md#v11) · [El registro guarda credenciales o tokens](Validacion.md#v04) · [Se modifica o borra una alerta o un evento ya registrado](Validacion.md#v12)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-92, CSF 2.0, ATT&CK y Sigma con su texto):** [NIST SP 800-53 Rev.5 · SI-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | R · Repudio | Un evento sin hora normalizada se cuenta en una ventana equivocada y la regla no dispara | Llevar la hora a UTC y rechazar el evento sin zona | Hora normalizada en UTC | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F01 | D · Denegación de servicio | Fuente que deja de enviar eventos y la regla se calla | Verificar la fuente y alertar su ausencia | Vigilancia de la fuente silenciosa | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Eventos mal normalizados que evaden la regla | Verificar campos requeridos | Pruebas positivas y negativas obligatorias | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | El atacante reparte pocos intentos entre muchas cuentas y ninguna llega al umbral | Agrupar también por origen | Agrupación por cuenta y por origen | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F06 | T · Manipulación | Un contexto ausente o desactualizado baja la prioridad de un ataque real | Sin contexto, la prioridad sube | La falta de contexto sube la prioridad | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F07 | T · Manipulación | Una cuenta privilegiada usa el umbral de una común y un ataque contra ella tarda más en verse | Umbral menor para cuentas privilegiadas | Umbral por criticidad de la cuenta | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | Una regla cambia sin versión nueva y no se sabe qué cambió | Cada cambio crea una versión | Regla versionada | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | Una regla sin pruebas positivas y negativas llega a producción | Despliegue solo con las dos pruebas | Pruebas positivas y negativas obligatorias | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | Una exclusión sin justificación ni vencimiento silencia la detección de una cuenta | Exclusión con motivo, dueño y vencimiento | Exclusiones justificadas con vencimiento | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F02 | R · Repudio | No se sabe qué versión de la regla alertó | Versión de la regla en la alerta | Regla versionada | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | Exceso de falsos positivos satura al SOC | Ajuste por línea base | Umbral y ventana desde línea base | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | Cada intento adicional abre otra alerta y el SOC deja de mirarlas | Una alerta abierta por cuenta y ventana | Una alerta por cuenta y ventana | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al origen | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión, con la regla y su versión | Campos del evento de detección | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | T · Manipulación | Se modifica o borra una alerta o un evento ya registrado | Registro de solo anexar | Registro de solo anexar | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Etiquetas STRIDE.** Una regla que cambia sin versión, sin pruebas o con una exclusión sin justificar (F08), los eventos mal normalizados y el reparto de intentos entre cuentas (F01), el umbral de una cuenta privilegiada igual al de una común (F07), el contexto ausente (F06) y el registro que se modifica (F04) afectan la integridad de la detección, es decir manipulación. La fuente que se calla y las alertas repetidas (F01, F02) son denegación de servicio sobre la detección y sobre el SOC. «No se sabe qué versión alertó», la hora sin normalizar y la falta de campos (F02, F05, F04) son repudio. La respuesta con detalle y el registro con secretos (F03, F04) son divulgación.

**Riesgos de proceso.** Varias filas no encajan del todo en la categoría STRIDE con que se etiquetan y se declaran aquí como riesgos de calidad de la detección, no como ataques: la fila R de F05 (hora sin normalizar), las filas T de F01 (eventos mal normalizados y reparto entre cuentas, que son evasión), la fila T de F06 (contexto ausente) y la fila T de F07 (umbral de una cuenta privilegiada). Las filas D de F01 y F02 (la fuente que se calla y las alertas repetidas) describen la pérdida de utilidad de la detección, no una denegación de servicio en sentido estricto. Se mantienen con esa etiqueta porque cada una tiene mitigación, parámetro y caso (revisión v1 de la tanda 1, punto 8).

**Filas reasignadas y nuevas.** La fila D de F01 «Fuente que deja de enviar eventos y la regla se calla» citaba «Umbral y ventana desde línea base» (V01), que prueba otra cosa: ahora cita «Vigilancia de la fuente silenciosa» (V05). La fila R de F04 citaba «Datos excluidos del registro» (V04) para la falta de evidencia: ahora cita «Campos del evento de detección» (V11). La fila I de F03 citaba «Datos excluidos del registro» (V04) para una respuesta con detalle: ahora cita «Respuesta mínima al origen» (V13). La fila I de F04 conserva V04. Se conservan las demás filas existentes: F01 T con V02, F02 R con V03, F02 D con V01. Son nuevas las demás filas, los flujos F08, F09 y F10 y los nodos «Vigilancia de la fuente silenciosa» y «Reglas y exclusiones versionadas».

### Flujos sin análisis STRIDE

Dos flujos, con razón declarada ([ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) y [ADR-010](../../../../.atlas/decisiones/ADR-010-lectura-de-flujos-sin-stride.md)):

- **F09 (conteo por fuente):** conteos dentro de la misma zona, sin identidades ni valores de los eventos. Riesgo residual: que la señal de conteo falle junto con la fuente, que acota el silencio máximo (V05).
- **F10 (alerta de fuente silenciosa):** alerta interna con el nombre de la fuente y el tiempo de silencio. Riesgo residual: que el SOC no la atienda, que es operación del SOC (otra capacidad) y solo se registra aquí.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Proveedor de identidad → Fuente de autenticación | Eventos | usuario, origen, resultado, event_time | 🔒 interno | El evento incluye la hora normalizada |
| F01 | Fuente de autenticación → Regla de correlación SIEM | Evento normalizado | event_type, account_ref, source_ref, event_time | 🔒 interno | La regla verifica campo y fuente; agrupa por cuenta y ventana sin asumir compromiso. |
| F09 | Fuente de autenticación → Vigilancia de la fuente silenciosa | Conteo por fuente | source_ref, last_event_time, event_count | 🔒 interno | La vigilancia compara el último evento con el silencio máximo. |
| F10 | Vigilancia de la fuente silenciosa → Triage SOC | Alerta interna | source_ref, silence_seconds | 🔒 interno | El SOC recibe la alerta con la fuente y el tiempo de silencio. |
| F06 | Regla de correlación SIEM → Contexto del usuario | Enriquecimiento | usuario, dispositivo, rol | 🔒 interno | Sin contexto, la prioridad sube |
| F07 | Regla de correlación SIEM → Umbrales por criticidad | Lectura de parámetros | umbral, ventana, criticidad | 🔒 interno | El umbral depende de la criticidad |
| F08 | Reglas y exclusiones versionadas → Regla de correlación SIEM | Despliegue de regla | rule_id, rule_version, tests, exclusions | 🔒 interno | El despliegue exige versión nueva, pruebas positiva y negativa y exclusiones justificadas. |
| F02 | Regla de correlación SIEM → Triage SOC | Alerta versionada | rule_id, rule_version, count, window_seconds, severity, context | 🔒 interno | El triage correlaciona señales, exclusiones justificadas y la prueba positiva y negativa. |
| F03 | Regla de correlación SIEM → Fuente de autenticación | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Regla de correlación SIEM → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, rule_id, rule_version | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"rule_id": "R-AUTH-FAIL", "rule_version": "v2", "account_ref": "synthetic-user-1", "count": 5, "window_seconds": 300, "severity": "medium", "context": "present"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Umbral y ventana desde línea base | `5 en 300 s (laboratorio)` | Regla de correlación SIEM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-4: monitorear el sistema para detectar ataques e indicadores de posibles ataques, analizar los eventos y anomalías detectados y ajustar el nivel de monitoreo cuando cambia el riesgo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-6: revisar y analizar los registros de auditoría para detectar actividad inapropiada o inusual y su impacto potencial, informar los hallazgos y ajustar el nivel de revisión cuando cambia el riesgo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [Sigma (SigmaHQ), correlaciones](https://sigmahq.io/docs/meta/correlations.html) · la correlación de tipo event_count cuenta los eventos de un grupo dentro de un período (timespan) y se usa, por ejemplo, para fallos de inicio de sesión que superan un umbral; la documentación incluye un ejemplo de varios fallos de inicio de sesión de un mismo usuario en 5 minutos (contrastada con el texto del documento, leído el 2026-12-26); [Sigma (SigmaHQ), documentación de reglas](https://sigmahq.io/docs/basics/rules.html) · las reglas de nivel high detectan amenazas de alta relevancia que deben revisarse a mano; sus falsos positivos son raros y se indica que hace falta una línea base (baselining) (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V01 |
| Pruebas positivas y negativas obligatorias | `obligatorias` | Regla de correlación SIEM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-2: elaborar un plan de evaluación de controles que describa su alcance y asegurar que lo revise y apruebe el responsable de autorizar o su delegado antes de evaluar (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-4: monitorear el sistema para detectar ataques e indicadores de posibles ataques, analizar los eventos y anomalías detectados y ajustar el nivel de monitoreo cuando cambia el riesgo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V02 |
| Regla versionada | `versionada` | Regla de correlación SIEM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: revisar los cambios propuestos sujetos a control de configuración y aprobarlos o rechazarlos considerando su impacto en seguridad y privacidad, documentar la decisión e implementar solo los cambios aprobados; la guía incluye entre estos cambios los que remedian vulnerabilidades (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [Sigma (SigmaHQ), documentación de reglas](https://sigmahq.io/docs/basics/rules.html) · el campo id identifica globalmente la regla y se recomienda un UUID v4 generado al crearla; el campo status declara el estado de la regla (stable, test, experimental, etc.) (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final) · §5.1.3: evitar registrar datos sensibles innecesarios, como contraseñas; cuando sea posible, configurar el registro para no guardarlos (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Vigilancia de la fuente silenciosa | `silencio máximo de 900 s` | Regla de correlación SIEM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-5: avisar a los roles definidos, dentro de un plazo definido, cuando falla el proceso de registro de auditoría; la guía incluye entre los fallos los errores en los mecanismos que capturan los registros (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [Sigma (SigmaHQ), correlaciones](https://sigmahq.io/docs/meta/correlations.html) · event_count también sirve para problemas de fiabilidad de una fuente de registros, cuando la cantidad de eventos cae por debajo de un umbral (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Umbral por criticidad de la cuenta | `3 para privilegiadas, 5 para las demás` | Regla de correlación SIEM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-4: monitorear el sistema para detectar ataques e indicadores de posibles ataques, analizar los eventos y anomalías detectados y ajustar el nivel de monitoreo cuando cambia el riesgo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-6: revisar y analizar los registros de auditoría para detectar actividad inapropiada o inusual y su impacto potencial, informar los hallazgos y ajustar el nivel de revisión cuando cambia el riesgo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [MITRE ATT&CK, técnica T1110](https://attack.mitre.org/techniques/T1110/) · mitigación M1036: establecer un bloqueo de cuentas tras un número de intentos fallidos para evitar que se adivinen contraseñas; una política demasiado estricta puede crear una denegación de servicio al bloquear todas las cuentas usadas en el ataque (contrastada con el texto de la página, leída el 2026-12-26; apoyo parcial: trata del bloqueo de cuentas como mitigación, no de umbrales de detección) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Exclusiones justificadas con vencimiento | `motivo, dueño y vencimiento` | Regla de correlación SIEM | [Sigma (SigmaHQ), documentación de reglas](https://sigmahq.io/docs/basics/rules.html) · para filtrar ciertos eventos se usa la condición con un filtro en la sección de detección; el campo de falsos positivos conocidos solo ayuda a quien analiza la alerta y los convertidores no lo interpretan (contrastada con el texto del documento, leído el 2026-12-26); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: revisar los cambios propuestos sujetos a control de configuración y aprobarlos o rechazarlos considerando su impacto en seguridad y privacidad, documentar la decisión e implementar solo los cambios aprobados; la guía incluye entre estos cambios los que remedian vulnerabilidades (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Hora normalizada en UTC | `UTC con desfase explícito` | Regla de correlación SIEM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-8: registrar sellos de tiempo de los registros de auditoría que usen el Tiempo Universal Coordinado (UTC), un desfase local fijo respecto de UTC o que incluyan el desfase local en el propio sello (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final) · §2.3.1: los relojes inexactos de cada equipo producen marcas de tiempo inexactas y dificultan el análisis de registros de varios equipos (contrastada con el texto del documento, leído el 2026-12-26); [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final) · §5.5: sincronizar el reloj de cada sistema con una fuente de tiempo común para que sus marcas coincidan con las de otros sistemas (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| La falta de contexto sube la prioridad | `prioridad alta sin contexto` | Triage SOC | [NIST CSF 2.0 (CSWP 29)](https://www.nist.gov/publications/nist-cybersecurity-framework-csf-20) · DE.AE-07: la inteligencia de amenazas y otra información de contexto se integran en el análisis (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Una alerta por cuenta y ventana | `supresión de duplicados` | Regla de correlación SIEM | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Campos del evento de detección | `ocho campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría con el contenido definido en AU-3 para los tipos de evento definidos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Registro de solo anexar | `solo anexar` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría y las herramientas de registro del acceso, la modificación y el borrado no autorizados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final) · §5.1.3: los usuarios no deben poder renombrar, borrar ni hacer otras operaciones sobre los archivos de registro (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
| Respuesta mínima al origen | `código de motivo` | Regla de correlación SIEM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para corregir, sin revelar información que pueda explotarse, y mostrarlos solo a quien corresponda (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V13 |
| Agrupación por cuenta y por origen | `dos agrupaciones y 5 cuentas por origen` | Regla de correlación SIEM | [MITRE ATT&CK, subtécnica T1110.003](https://attack.mitre.org/techniques/T1110/003/) · la pulverización de contraseñas prueba una sola contraseña, o una lista corta de contraseñas comunes, contra muchas cuentas para evitar los bloqueos que provocaría la fuerza bruta contra una sola cuenta (contrastada con el texto del documento, leído el 2026-12-26); [Sigma (SigmaHQ), correlaciones](https://sigmahq.io/docs/meta/correlations.html) · value_count cuenta los valores distintos de un campo y sirve para detectar una cantidad alta o baja de entidades únicas; la documentación incluye un ejemplo que cuenta los grupos privilegiados distintos que enumera un mismo sujeto en 15 minutos (contrastada con el texto de la página, leída el 2026-12-26; apoyo parcial: el ejemplo trata de la enumeración de grupos privilegiados, no de pulverización de contraseñas) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V14 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

El catálogo OSCAL 5.2.0 (copia local) se leyó el 2026-12-26 para SI-4, AU-6, CM-3, AU-3, AU-5, AU-8, AU-9, AU-12, CA-2 y SI-11. Se extrajo el texto del PDF de NIST SP 800-92 (2006) y del NIST CSF 2.0 (CSWP 29, febrero de 2024) y se leyeron los pasajes citados; el estado vigente de SP 800-92 no se verificó porque la página de csrc.nist.gov exige JavaScript. De Sigma se leyeron la página de reglas y la de correlaciones de sigmahq.io, y de MITRE ATT&CK las páginas de T1110 y T1110.003. No se leyó SP 800-61 ni el detalle de otras subtécnicas de T1110. Las citas dicen qué texto se leyó y qué no cubre.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Umbral y ventana desde línea base | SI-4 y AU-6 piden analizar eventos y ajustar la vigilancia según el riesgo; Sigma describe la correlación event_count con un período, y su ejemplo es un conjunto de fallos de inicio de sesión de un usuario en 5 minutos; Sigma pide una línea base para las reglas de nivel high. **Hipótesis (valor):** los 5 fallos en 300 s son del laboratorio; ninguna fuente fija un número |
| Pruebas positivas y negativas obligatorias | CA-2 pide evaluar si los controles operan como se espera. **Hipótesis:** ninguna fuente exige pruebas positivas y negativas de una regla de detección antes de desplegarla |
| Regla versionada | CM-3 pide revisar y aprobar los cambios sujetos a control, y Sigma pide un identificador único por regla y un estado. **Parcial:** Sigma no define versiones de una regla ni que la alerta las indique |
| Datos excluidos del registro | AU-3 dice qué debe contener un registro; SP 800-92 §5.1.3 pide evitar registrar datos sensibles innecesarios. **Parcial:** ninguna enumera credenciales, tokens y contenido de sesión; esa lista es del patrón |
| Vigilancia de la fuente silenciosa | AU-5 pide avisar de un fallo del proceso de registro, y Sigma usa event_count también para la fiabilidad de una fuente cuando cae su volumen. **Hipótesis (valor):** los 900 s son del laboratorio; AU-5 no trata de fuentes que dejan de enviar sin error |
| Umbral por criticidad de la cuenta | SI-4 y AU-6 piden ajustar la vigilancia cuando cambia el riesgo; ATT&CK T1110 trata del bloqueo de cuentas y advierte que una política demasiado estricta puede causar una denegación de servicio. **Hipótesis (valor):** los umbrales 3 y 5 son del laboratorio, y ninguna fuente dice que una cuenta privilegiada deba tener un umbral menor |
| Exclusiones justificadas con vencimiento | Sigma explica que para filtrar eventos se usa un filtro en la condición y que los falsos positivos conocidos solo ayudan a quien analiza. **Hipótesis:** el vencimiento y el dueño de una exclusión son criterio del patrón |
| Hora normalizada en UTC | AU-8 pide sellos de tiempo en UTC o con el desfase explícito; SP 800-92 §2.3.1 y §5.5 tratan de relojes inexactos y de sincronizarlos. **Parcial:** ninguna dice que un evento sin zona deba rechazarse |
| La falta de contexto sube la prioridad | CSF 2.0 DE.AE-07 pide integrar la información de contexto en el análisis. **Hipótesis:** ninguna dice qué prioridad dar a una alerta cuando falta el contexto |
| Una alerta por cuenta y ventana | **Hipótesis sin cita:** el README ya describía el problema de miles de alertas diarias; la supresión de duplicados es criterio del patrón. OSA trata la fatiga de alertas como amenaza (SP-031, T-SMR-008) pero no fija una regla |
| Campos del evento de detección | AU-3 y AU-12 dicen qué debe contener un registro y que se genere. **Hipótesis (valor):** los ocho campos son criterio del patrón |
| Registro de solo anexar | AU-9 y SP 800-92 §5.1.3 piden proteger los registros de modificaciones y borrados. **Parcial:** «solo anexar» sale de SP 800-92 para archivos de registro, no para un registro de alertas |
| Respuesta mínima al origen | SI-11 pide mensajes de error sin información explotable y mostrados solo a quien corresponda. **Parcial:** no trata de reglas de detección |
| Agrupación por cuenta y por origen | ATT&CK T1110.003 describe la pulverización de contraseñas contra muchas cuentas para evitar bloqueos; Sigma value_count cuenta valores distintos. **Hipótesis (valor):** los 5 por origen son del laboratorio; el ejemplo de Sigma trata de otra actividad |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Umbral y ventana desde línea base | `5 en 300 s (laboratorio)` | el umbral y la ventana salen de una línea base de la fuente; la regla agrupa por cuenta y cuenta los fallos dentro de la ventana | Un umbral alto o una ventana larga dejan pasar un ataque, o dejan que fallos de una semana se sumen en una alerta. | Un umbral bajo o una ventana corta saturan al SOC con errores de contraseña normales. Los valores son del laboratorio: ninguna fuente fija un número. | V01 |
| Pruebas positivas y negativas obligatorias | `obligatorias` | una regla se despliega solo con una prueba positiva (dispara con el umbral) y una negativa (no dispara por debajo) | Una regla sin pruebas se despliega con un error que no se ve hasta un incidente. | Exigir las dos pruebas retrasa reglas urgentes. CA-2 trata de evaluar controles; ninguna fuente exige pruebas positivas y negativas de una regla. | V02 |
| Regla versionada | `versionada` | cada cambio de la regla genera una versión nueva y la alerta indica la versión que la disparó | No se sabe qué versión de la regla alertó ni qué cambió. | Versionar cada ajuste agrega trabajo al ingeniero de detección. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido de sesión | El registro de detección se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con una referencia a la evidencia. | V04 |
| Vigilancia de la fuente silenciosa | `silencio máximo de 900 s` | una fuente que no envía eventos durante más del silencio máximo genera una alerta; el silencio no se trata como normalidad | La fuente se cae, la regla se calla y nadie lo nota. | Un silencio máximo corto alerta por fuentes que envían poco de noche. El valor es del laboratorio. AU-5 trata de fallos del proceso de registro, no de cualquier fuente. | V05 |
| Umbral por criticidad de la cuenta | `3 para privilegiadas, 5 para las demás` | una cuenta privilegiada alerta con un umbral menor que una cuenta común | Un ataque contra una cuenta privilegiada tarda tanto en verse como contra una común. | Un umbral muy bajo en cuentas privilegiadas alerta por errores de tipeo. Los valores 3 y 5 son del laboratorio. | V06 |
| Exclusiones justificadas con vencimiento | `motivo, dueño y vencimiento` | una exclusión exige motivo, dueño y fecha de vencimiento, y deja de aplicar al vencer | Una exclusión sin motivo ni fecha silencia para siempre la detección de una cuenta, incluso si la toma un atacante. | Exigir vencimiento obliga a renovar exclusiones legítimas, por ejemplo cuentas de servicio. | V07 |
| Hora normalizada en UTC | `UTC con desfase explícito` | el evento trae la hora con zona o desfase y la regla la lleva a UTC; un evento sin zona se rechaza | Los eventos de varios orígenes caen en ventanas equivocadas y la regla no dispara. | Rechazar eventos sin zona descarta registros de fuentes antiguas; se corrige en la fuente. | V08 |
| La falta de contexto sube la prioridad | `prioridad alta sin contexto` | una alerta sobre una cuenta sin contexto disponible (dispositivo, geografía, rol) sale con prioridad alta, no baja | Una alerta sin contexto se trata como rutinaria y un ataque real queda en la cola. | Subir la prioridad sin contexto aumenta la carga del SOC cuando falla el enriquecimiento. DE.AE-07 trata de integrar contexto, no de qué prioridad dar si falta. | V09 |
| Una alerta por cuenta y ventana | `supresión de duplicados` | los fallos adicionales de la misma cuenta dentro de la ventana actualizan el conteo de la alerta abierta y no crean otra | Cada intento adicional abre otra alerta y el SOC deja de mirarlas. | Suprimir demasiado oculta que el ataque continúa; el conteo actualizado lo muestra. | V10 |
| Campos del evento de detección | `ocho campos` | cada decisión de la regla deja un evento con sello de tiempo, correlación, sujeto, decisión, motivo, versión de política, identificador y versión de la regla | Sin esos campos no se reconstruye qué regla decidió qué. | Más campos exigen más cuidado para no registrar valores del evento. AU-3 no fija ocho campos. | V11 |
| Registro de solo anexar | `solo anexar` | el registro de alertas y de decisiones solo admite anexar; modificar o borrar una entrada se rechaza | Una alerta incómoda se borra o se reescribe y no queda rastro. | Corregir un error exige una entrada nueva que referencie la anterior. | V12 |
| Respuesta mínima al origen | `código de motivo` | el origen recibe la decisión y un código de motivo; el detalle va al registro | La respuesta enseña por qué un evento se rechazó y cómo evitarlo. | Menos información para quien opera la fuente; el ingeniero de detección consulta el registro. | V13 |
| Agrupación por cuenta y por origen | `dos agrupaciones y 5 cuentas por origen` | además de agrupar por cuenta, la regla agrupa por origen y alerta cuando un origen falla contra 5 cuentas distintas en la ventana | Un atacante reparte pocos intentos entre muchas cuentas y ninguna llega al umbral. | Un umbral bajo por origen alerta por una red compartida (por ejemplo una oficina). El valor 5 es del laboratorio. | V14 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Regla de correlación SIEM | [Parámetros del componente](config.yaml) | [Umbral y ventana desde línea base](Validacion.md#v01)<br>[Pruebas positivas y negativas obligatorias](Validacion.md#v02)<br>[Regla versionada](Validacion.md#v03)<br>[Vigilancia de la fuente silenciosa](Validacion.md#v05)<br>[Umbral por criticidad de la cuenta](Validacion.md#v06)<br>[Exclusiones justificadas con vencimiento](Validacion.md#v07)<br>[Hora normalizada en UTC](Validacion.md#v08)<br>[Una alerta por cuenta y ventana](Validacion.md#v10)<br>[Respuesta mínima al origen](Validacion.md#v13)<br>[Agrupación por cuenta y por origen](Validacion.md#v14) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del evento de detección](Validacion.md#v11)<br>[Registro de solo anexar](Validacion.md#v12) |
| Triage SOC | [Parámetros del componente](config.yaml) | [La falta de contexto sube la prioridad](Validacion.md#v09) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_deteccion_simulada.py`](pruebas/test_deteccion_simulada.py) | Criterio de V01 a V14 contra un motor de reglas simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), con eventos, cuentas y contexto sintéticos en memoria, y contra variantes defectuosas de `config.yaml`. No hay SIEM, proveedor de identidad ni usuarios reales, y ninguna prueba ataca ni adivina contraseñas. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1 y datos en memoria
```

## Operación y escenarios de fallo

- Fuente silenciosa: alerta al SOC a los 900 s sin eventos; no se trata como normalidad.
- Regla ruidosa: ajustar con la línea base y probar antes; una alerta por cuenta y ventana limita el ruido.
- Evasión conocida (reparto entre cuentas): la agrupación por origen es la regla complementaria; los orígenes compartidos requieren excepciones con vencimiento.
- Sin contexto de la cuenta: la prioridad sube hasta recuperar el enriquecimiento.
- Exclusión vencida: deja de aplicar y la cuenta vuelve a alertar; renovar exige justificar de nuevo.
- Alerta mal registrada: se anexa una entrada que referencia la anterior; no se edita.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; SP 800-92 y CSF 2.0 con su PDF; Sigma y ATT&CK con su página. OWASP API Security no aplica a este patrón, que no es una API.
- **MITRE ATT&CK:** se leyeron la técnica T1110 (versión 2.8) y la subtécnica T1110.003 (versión 1.8) en su estado del 2026-12-26. El patrón no fija una versión de ATT&CK; quien arma la regla lo decide.
- **SP 800-92:** es de 2006; el estado vigente no se verificó. Sus recomendaciones se usan como criterio de ingeniería, no como requisito.
- **Valores:** los de `config.yaml` (5 fallos, 300 s, 3 para privilegiadas, 5 cuentas por origen, 900 s de silencio) son hipótesis de laboratorio. Los fija el dueño según el riesgo y los requisitos aplicables.
- **Bloqueo de cuentas:** el patrón detecta; no bloquea ni contiene. T1110 señala que un bloqueo demasiado estricto puede causar denegación de servicio; esa decisión queda fuera de alcance.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real. El simulador comprueba que `config.yaml` active las reglas del patrón, no que un SIEM real las cumpla. Quedan manuales la línea base real (V01), las pruebas reales de la regla (V02), el control de cambios (V03), el registro real (V04, V11), la salud real de las fuentes (V05), la clasificación de cuentas (V06), la aprobación y renovación de exclusiones (V07), la sincronización de relojes (V08), la fuente de contexto (V09), la carga del SOC (V10), la protección del almacenamiento (V12), los mensajes de error reales (V13) y el comportamiento de redes compartidas (V14).
- **Dependencia con SIEM y SOC (dominios 02 y 12):** la regla se despliega en un SIEM y el SOC atiende las alertas; la carga, la gestión de casos y la retención dependen de esas capacidades. Solo se registra; no se editó.
- **Dependencia con Threat Hunting:** una búsqueda reproducible puede proponer una regla (F08 del patrón de búsqueda); este patrón define cómo se despliega y se prueba. Solo se registra.
- **Citas:** no tuvieron revisión independiente.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`. La fila anterior `baseline_tuning: required` era un marcador genérico sin clave en `config.yaml`; se retiró al derivar los archivos. El ajuste de la regla lo cubren los parámetros `lab_threshold`, `lab_window_seconds`, `privileged_threshold` y `spray_threshold`.

## Adopción

1. Medir la línea base de fallos por cuenta y por origen.
2. Escribir las pruebas positiva y negativa de la regla.
3. Versionar las reglas y las exclusiones, con dueño y vencimiento.
4. Normalizar la hora a UTC en cada fuente.
5. Definir qué cuentas son privilegiadas y qué contexto se usa.
6. Alertar cuando una fuente se calla y acordar quién la atiende.
7. Guardar las decisiones en un registro de solo anexar, con los ocho campos y sin valores del evento.
8. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-4, AU-6, CM-3, AU-3, AU-5, AU-8, AU-9, AU-12, CA-2 y SI-11. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-26; la página de csrc.nist.gov no se leyó.
- [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final): §2.3.1, §5.1.3 y §5.5. Se leyeron los pasajes citados del PDF el 2026-12-26; el estado vigente no se verificó.
- [NIST CSF 2.0](https://www.nist.gov/publications/nist-cybersecurity-framework-csf-20): DE.AE-07. Se leyó el PDF CSWP 29 (nvlpubs.nist.gov) el 2026-12-26; el enlace apunta a la página de la publicación en nist.gov (host registrado).
- [Sigma, documentación de reglas](https://sigmahq.io/docs/basics/rules.html) y [Sigma, correlaciones](https://sigmahq.io/docs/meta/correlations.html): campos de identificador, estado, falsos positivos y nivel, y los tipos event_count y value_count. Se leyeron el 2026-12-26 (host registrado).
- [MITRE ATT&CK T1110](https://attack.mitre.org/techniques/T1110/) y [T1110.003](https://attack.mitre.org/techniques/T1110/003/): fuerza bruta y pulverización de contraseñas. Se leyeron el 2026-12-26 (host registrado).
- [OSA SP-031 Security Monitoring and Response](../../../../osa/patterns/sp-031.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-031/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)) y [OSA SP-025 Advanced Monitoring and Detection](../../../../osa/patterns/sp-025.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-025/), misma licencia): se leyeron las tarjetas locales. No hay un patrón de OSA equivalente: ninguno trata de ingeniería de una regla de detección. SP-031 trae T-SMR-005 (robo de credenciales y toma de cuenta; AU-02, AC-07, IA-05, SI-04), T-SMR-007 (alteración de registros; AU-09) y T-SMR-008 (fatiga de alertas); SP-025 trae T-MD-003 (ataques basados en credenciales; AC-02, AU-06, SI-04, AC-04). Coinciden en SI-4 y AU-6.
- Los demás valores (5 fallos, 300 s, 3 y 5, 900 s, los ocho campos) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
