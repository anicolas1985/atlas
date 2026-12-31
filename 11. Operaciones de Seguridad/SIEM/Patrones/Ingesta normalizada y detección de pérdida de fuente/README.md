# Ingesta normalizada y detección de pérdida de fuente

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Los eventos se reciben por canales autenticados, se normalizan y se detecta cuándo una fuente deja de reportar.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-27, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Autenticación de la fuente, validación de esquema y reloj, normalización, detección de fuentes ausentes y retención |
| Alcance ampliado (versión 0.2) | Identidad de la fuente coincidente con la declarada, hora en UTC y desfase máximo del reloj, cuarentena de eventos inválidos, descarte de duplicados, latencia máxima de ingesta, inventario de fuentes esperadas con cambios aprobados (aprobación independiente, de un solo uso y con vencimiento), lectura restringida del evento original, registro de solo anexar, ocho campos del evento y respuesta mínima |
| Fuera de alcance | Reglas de detección y respuesta |
| Fuera de alcance ampliado (versión 0.2) | El SIEM, el colector y los agentes reales; la sincronización real del reloj del colector; la limitación de tasa y la protección frente a la inundación de eventos únicos; el protocolo concreto de transporte (syslog, HTTPS); la atención de la alerta por el SOC |

## Aplicabilidad

**Úsalo cuando:** el SIEM recibe eventos de muchas fuentes y no sabe cuándo una deja de reportar, ni si el contenido es confiable.

**No lo uses (o adáptalo) cuando:** hay pocas fuentes y supervisión manual con evidencia.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un servidor crítico deja de enviar registros por un cambio de configuración. Durante un mes, el SIEM no muestra eventos de ese servidor y nadie lo interpreta como un problema: no hay alertas porque no hay datos. Cuando ocurre un incidente, no hay registros.

**La idea.** El colector autentica el origen, valida el esquema y el reloj, aísla lo inválido y conserva la referencia al registro original. El SIEM comprueba la cobertura, la latencia y los duplicados, y genera una alerta cuando una fuente esperada no reporta dentro de su intervalo; el inventario de fuentes esperadas cambia solo con una aprobación independiente; los campos con credenciales se excluyen.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Los agentes envían eventos**

Cada agente firma o autentica su envío.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph AGE["Agente de logs<br/>&nbsp;"]
  A["👤 Agente de logs<br/>envía eventos"]
 end
 subgraph COL["Colector y normalizador<br/>&nbsp;"]
  B["🛡️ Colector y normalizador<br/>origen, esquema, reloj"]
 end
 A -->|"F01 · evento enviado"| B
 B -->|"F03 · resultado"| A
 style AGE fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style COL fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Agente de logs → Colector y normalizador | Syslog TLS o HTTPS según la fuente | event_id, source_id, event_time, action, src_ref | 🔒 interno | El colector autentica el origen, valida esquema y reloj; el normalizador conserva la referencia al evento original. |
| F03 | Colector y normalizador → Agente de logs | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. El colector normaliza**

Convierte al esquema común; lo que no cumple se aísla.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph COL["Colector y normalizador<br/>&nbsp;"]
  B["🛡️ Colector y normalizador<br/>origen, esquema, reloj"]
  ESQ[/"📐 Esquema común<br/>campos normalizados"/]
  CUA[("🚧 Cuarentena de eventos inválidos")]
  RAW[("🧾 Evento original conservado<br/>acceso restringido")]
 end
 subgraph SIE["Motor SIEM<br/>&nbsp;"]
  C[("⚙️ Motor SIEM<br/>cobertura y latencia")]
 end
 B -->|"F05 · normalizar al esquema"| ESQ
 B -->|"F09 · evento inválido a cuarentena"| CUA
 B -.->|"F10 · conservar el evento original 🔒"| RAW
 B -->|"F02 · evento normalizado"| C
 style COL fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style SIE fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Colector y normalizador → Esquema común | Transformación | campos, tipos, hora | 🔒 interno | Evento inválido va a cuarentena |
| F09 | Colector y normalizador → Cuarentena de eventos inválidos | Cuarentena | source_id, reason_code, campos permitidos | 🔒 interno | La cuarentena conserva el motivo y el conteo, sin campos con credenciales. |
| F10 | Colector y normalizador → Evento original conservado | Almacén del original | event_id, source_id, raw_ref, retention_until | 🔒 evidencia sensible | El original se conserva sin campos con credenciales, con acceso solo del rol de análisis y con retención aprobada. |
| F02 | Colector y normalizador → Motor SIEM | Evento normalizado | event_id, event_type, ingest_time, source_id | 🔒 interno | El SIEM comprueba cobertura, latencia y duplicados, y alerta cuando falta una fuente. |

**3. Se detecta la pérdida de una fuente**

Si una fuente deja de enviar su latido, se alerta; el silencio no se confunde con normalidad.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph COL["Colector y normalizador<br/>&nbsp;"]
  B["🛡️ Colector y normalizador<br/>origen, esquema, reloj"]
  LAT{{"💓 Latido por fuente"}}
 end
 subgraph SIE["Motor SIEM<br/>&nbsp;"]
  SIL{{"🔕 Alerta de fuente silenciosa"}}
  L[("🗄️ Registro protegido")]
 end
 subgraph OPE["Operación de fuentes<br/>&nbsp;"]
  SOC(["🧑‍💻 SOC<br/>recibe la alerta"])
 end
 B -->|"F06 · registrar latido"| LAT
 LAT -->|"F07 · alerta de fuente silenciosa"| SIL
 SIL -->|"F11 · aviso al SOC"| SOC
 B -.->|"F04 · decisión y correlación"| L
 style COL fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style SIE fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPE fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Colector y normalizador → Latido por fuente | Seguimiento de fuente | source, último evento | 🔒 interno | Sin latido en el plazo, alerta |
| F07 | Latido por fuente → Alerta de fuente silenciosa | Alerta | source, tiempo sin datos | 🔒 interno | El silencio se trata como incidente |
| F11 | Alerta de fuente silenciosa → SOC | Alerta interna | source_id, silence_seconds, reason_code | 🔒 interno | El SOC recibe la alerta con la fuente y el tiempo de silencio. |
| F04 | Colector y normalizador → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, source_id, event_id | 🔒 interno | El registro valida identidad, integridad y minimización. |

**4. Se gobierna el inventario de fuentes**

Las fuentes esperadas y sus intervalos cambian solo con una aprobación independiente, de un solo uso y vigente.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph COL["Colector y normalizador<br/>&nbsp;"]
  LAT{{"💓 Latido por fuente"}}
 end
 subgraph OPE["Operación de fuentes<br/>&nbsp;"]
  INV[/"📋 Inventario de fuentes esperadas<br/>propietario e intervalo"/]
 end
 INV -.->|"F08 · fuentes esperadas e intervalos"| LAT
 style COL fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style OPE fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Inventario de fuentes esperadas → Latido por fuente | Inventario aprobado | source_id, owner_ref, expected_interval_seconds, approval_id | 🔒 interno | Un alta, un cambio de intervalo o una baja exigen una aprobación de una persona distinta, de un solo uso y vigente. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación · 🟨 Gobierno y decisión. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F11 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Agente de logs<br/>envía eventos
 participant n_B as 🛡️ Colector y normalizador<br/>origen, esquema, reloj
 participant n_ESQ as 📐 Esquema común<br/>campos normalizados
 participant n_LAT as 💓 Latido por fuente
 participant n_CUA as 🚧 Cuarentena de eventos inválidos
 participant n_RAW as 🧾 Evento original conservado<br/>acceso restringido
 participant n_C as ⚙️ Motor SIEM<br/>cobertura y latencia
 participant n_SIL as 🔕 Alerta de fuente silenciosa
 participant n_L as 🗄️ Registro protegido
 participant n_INV as 📋 Inventario de fuentes esperadas<br/>propietario e intervalo
 actor n_SOC as 🧑‍💻 SOC<br/>recibe la alerta
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Los agentes envían eventos
 n_A->>n_B: F01 · evento enviado
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_C: 2. El colector normaliza
 n_B->>n_ESQ: F05 · normalizar al esquema
 n_B->>n_CUA: F09 · evento inválido a cuarentena
 n_B-->>n_RAW: F10 · conservar el evento original 🔒
 n_B->>n_C: F02 · evento normalizado
 end
 rect rgb(255,244,229)
 Note over n_B,n_SOC: 3. Se detecta la pérdida de una fuente
 n_B->>n_LAT: F06 · registrar latido
 n_LAT->>n_SIL: F07 · alerta de fuente silenciosa
 n_SIL->>n_SOC: F11 · aviso al SOC
 n_B-->>n_L: F04 · decisión y correlación
 end
 rect rgb(245,243,255)
 Note over n_LAT,n_INV: 4. Se gobierna el inventario de fuentes
 n_INV-->>n_LAT: F08 · fuentes esperadas e intervalos
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una ingesta

Un agente envía un evento a un colector (F01). El colector comprueba que la fuente se autentique y que su identidad coincida con el identificador que el evento declara (V05), quita los campos con credenciales (V03) y lleva la hora a UTC: un evento sin zona o con la hora adelantada más del desfase máximo no entra al SIEM y se aísla en cuarentena (F09, V06, V07), igual que uno que no cumple el esquema (V08). Un evento ya recibido de la misma fuente se descarta y se cuenta (V09). El colector conserva el original, sin los campos con credenciales y con lectura solo del rol de análisis (F10, V02, V12), y entrega el evento normalizado al motor (F02), que mide la latencia (V10) y anota la hora del último evento de cada fuente (F06). El inventario de fuentes esperadas decide qué fuentes se vigilan (F08): una baja o un cambio de intervalo exige una aprobación de una persona distinta, de un solo uso y vigente (V11). Si una fuente inventariada no envía eventos durante más del silencio máximo, el motor genera una alerta (F07, V01) y avisa al SOC (F11). El origen recibe la decisión y un código de motivo (F03, V15), y cada decisión deja un evento de ocho campos en un registro de solo anexar (F04, V13, V14).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Autenticar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Origen autenticado"]:::ctl
  c1_2["Campos con credenciales excluidos"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Normalizar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Hora normalizada en UTC"]:::ctl
  c2_2["Desfase máximo del reloj de la fuente"]:::ctl
  c2_3["Cuarentena de eventos inválidos"]:::ctl
  c2_4["Descarte de duplicados"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3 ~~~ c2_4
 end
 subgraph S3["3 · Vigilar la fuente"]
  direction TB
  sp3[" "]:::sep
  c3_1["Verificación de latido de fuente"]:::ctl
  c3_2["Latencia máxima de ingesta"]:::ctl
  c3_3["Cambios del inventario con aprobación independiente"]:::ctl
  c3_4["Aprobación de un solo uso y con vencimiento"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3 ~~~ c3_4
 end
 subgraph S4["4 · Conservar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Retención del registro original aprobada"]:::ctl
  c4_2["Acceso restringido al evento original"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 subgraph S5["5 · Registrar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Datos excluidos del registro"]:::ctl
  c5_2["Campos del evento de ingesta"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c2_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c3_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c5_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v15" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un origen falso inyecta eventos"]:::amen
  g1_2["Credenciales en los campos del evento"]:::amen
  g1_3["Un evento con la hora sin zona se ubica en una ventana equivocada"]:::amen
  g1_4["Un evento con la hora adelantada se ordena mal y oculta actividad"]:::amen
  g1_5["La cuarentena conserva credenciales de los eventos rechazados"]:::amen
  g1_6["El evento original, con datos de la fuente, lo lee cualquiera"]:::amen
  g1_7["Una fuente deja de reportar sin que se note"]:::amen
  g1_8["Se descarta el evento original y no se puede reconstruir"]:::amen
  g1_9["Los reenvíos de un mismo evento inflan los conteos y entierran los eventos reales"]:::amen
  g1_10["Los eventos llegan tarde y las reglas miran una ventana ya cerrada"]:::amen
  g1_11["Se da de baja una fuente o se alarga su intervalo sin aprobación y su silencio deja de alertar"]:::amen
  g1_12["Una aprobación usada o vencida se reutiliza para otro cambio"]:::amen
  g1_13["La respuesta revela por qué falló la validación"]:::amen
  g1_14["No se puede demostrar qué decisión se tomó y por qué"]:::amen
  g1_15["El registro guarda credenciales o tokens"]:::amen
  g1_16["Se modifica o borra una entrada ya registrada"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14 ~~~ g1_15 ~~~ g1_16
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-92, CSF 2.0 y Sigma con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · AU-5"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AU-11"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AU-4"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · AU-8"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · AU-9"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · SI-10"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · IA-3"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · CM-8"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_14["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v15" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_15 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_16 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Autenticar** — _¿Quién envía?_<br>Si falla: eventos falsos o con secretos.
- **2 · Normalizar** — _¿El evento es confiable?_<br>Si falla: horas equivocadas, eventos mal formados y duplicados.
- **3 · Vigilar la fuente** — _¿Sigue reportando?_<br>Si falla: puntos ciegos.
- **4 · Conservar** — _¿Se puede reconstruir?_<br>Si falla: sin evidencia.
- **5 · Registrar** — _¿Qué se recibió?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Autenticar | Origen autenticado | [Validacion.md#v05](Validacion.md#v05) |
|  | Campos con credenciales excluidos | [Validacion.md#v03](Validacion.md#v03) |
| 2 · Normalizar | Hora normalizada en UTC | [Validacion.md#v06](Validacion.md#v06) |
|  | Desfase máximo del reloj de la fuente | [Validacion.md#v07](Validacion.md#v07) |
|  | Cuarentena de eventos inválidos | [Validacion.md#v08](Validacion.md#v08) |
|  | Descarte de duplicados | [Validacion.md#v09](Validacion.md#v09) |
| 3 · Vigilar la fuente | Verificación de latido de fuente | [Validacion.md#v01](Validacion.md#v01) |
|  | Latencia máxima de ingesta | [Validacion.md#v10](Validacion.md#v10) |
|  | Cambios del inventario con aprobación independiente | [Validacion.md#v11](Validacion.md#v11) |
|  | Aprobación de un solo uso y con vencimiento | [Validacion.md#v11](Validacion.md#v11) |
| 4 · Conservar | Retención del registro original aprobada | [Validacion.md#v02](Validacion.md#v02) |
|  | Acceso restringido al evento original | [Validacion.md#v12](Validacion.md#v12) |
| 5 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
|  | Campos del evento de ingesta | [Validacion.md#v14](Validacion.md#v14) |
|  | Registro de solo anexar | [Validacion.md#v13](Validacion.md#v13) |
|  | Respuesta mínima al origen | [Validacion.md#v15](Validacion.md#v15) |

**Riesgos cubiertos:** [Un origen falso inyecta eventos](Validacion.md#v05) · [Credenciales en los campos del evento](Validacion.md#v03) · [Un evento con la hora sin zona se ubica en una ventana equivocada](Validacion.md#v06) · [Un evento con la hora adelantada se ordena mal y oculta actividad](Validacion.md#v07) · [La cuarentena conserva credenciales de los eventos rechazados](Validacion.md#v08) · [El evento original, con datos de la fuente, lo lee cualquiera](Validacion.md#v12) · [Una fuente deja de reportar sin que se note](Validacion.md#v01) · [Se descarta el evento original y no se puede reconstruir](Validacion.md#v02) · [Los reenvíos de un mismo evento inflan los conteos y entierran los eventos reales](Validacion.md#v09) · [Los eventos llegan tarde y las reglas miran una ventana ya cerrada](Validacion.md#v10) · [Se da de baja una fuente o se alarga su intervalo sin aprobación y su silencio deja de alertar](Validacion.md#v11) · [Una aprobación usada o vencida se reutiliza para otro cambio](Validacion.md#v11) · [La respuesta revela por qué falló la validación](Validacion.md#v15) · [No se puede demostrar qué decisión se tomó y por qué](Validacion.md#v14) · [El registro guarda credenciales o tokens](Validacion.md#v04) · [Se modifica o borra una entrada ya registrada](Validacion.md#v13)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-92, CSF 2.0 y Sigma con su texto):** [NIST SP 800-53 Rev.5 · AU-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | S · Suplantación | Un origen falso inyecta eventos | Autenticar la fuente y exigir que su identidad coincida con el identificador que declara, para que no se haga pasar por otra | Origen autenticado | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F01 | I · Divulgación de información | Credenciales en los campos del evento | Excluir campos con credenciales | Campos con credenciales excluidos | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Un evento con la hora sin zona se ubica en una ventana equivocada | Llevar la hora a UTC y enviar a cuarentena el evento sin zona | Hora normalizada en UTC | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Un evento con la hora adelantada se ordena mal y oculta actividad | Cuarentena del evento con desfase mayor que el máximo | Desfase máximo del reloj de la fuente | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F09 | I · Divulgación de información | La cuarentena conserva credenciales de los eventos rechazados | Quitar los campos con credenciales antes de guardar el evento en cuarentena | Cuarentena de eventos inválidos | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F09 | I · Divulgación de información | El SIEM se convierte en un almacén de credenciales. | Campos con credenciales excluidos | Campos con credenciales excluidos | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F10 | I · Divulgación de información | El evento original, con datos de la fuente, lo lee cualquiera | Lectura solo del rol de análisis | Acceso restringido al evento original | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | Una fuente deja de reportar sin que se note | Latido por fuente y alerta por ausencia | Verificación de latido de fuente | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F02 | R · Repudio | Se descarta el evento original y no se puede reconstruir | Retención del registro original aprobada | Retención del registro original aprobada | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | Los reenvíos de un mismo evento inflan los conteos y entierran los eventos reales | Descartar y contabilizar los duplicados por fuente e identificador | Descarte de duplicados | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | Los eventos llegan tarde y las reglas miran una ventana ya cerrada | Medir la latencia y alertar por encima del máximo | Latencia máxima de ingesta | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | Se da de baja una fuente o se alarga su intervalo sin aprobación y su silencio deja de alertar | Exigir una aprobación de una persona distinta del solicitante | Cambios del inventario con aprobación independiente | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | Una aprobación usada o vencida se reutiliza para otro cambio | La aprobación sirve una vez y vence | Aprobación de un solo uso y con vencimiento | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al origen | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión, con la fuente y el identificador del evento | Campos del evento de ingesta | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | T · Manipulación | Se modifica o borra una entrada ya registrada | Registro de solo anexar | Registro de solo anexar | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Etiquetas STRIDE.** Un origen falso o que se hace pasar por otra fuente (F01) es suplantación. Los eventos con la hora sin zona o adelantada (F01), los reenvíos que inflan los conteos (F02), el inventario que cambia sin aprobación o con una aprobación reutilizada (F08) y el registro que se modifica (F04) afectan la integridad de lo que ve la detección, es decir manipulación. «No se puede demostrar qué se decidió» y «se descarta el original» (F04, F02) son repudio. Las credenciales en los campos, en la cuarentena y en el registro, la lectura abierta del original y la respuesta con detalle (F01, F09, F10, F04, F03) son divulgación. La fuente que se calla y los eventos que llegan tarde (F02) son denegación de servicio sobre la detección.

**Riesgos de proceso.** Varias filas no encajan del todo en la categoría STRIDE con que se etiquetan y se declaran aquí como riesgos de calidad de la ingesta, no como ataques: las filas T de F01 (hora sin zona y reloj adelantado, que suelen ser errores de configuración de la fuente, aunque un atacante puede falsearlas), la fila T de F02 (los reenvíos suelen ser reintentos de un agente) y la segunda fila T de F08 (la aprobación reutilizada es un defecto de ciclo de vida de la aprobación). Las filas D de F02 (la fuente que se calla y los eventos tardíos) describen la pérdida de utilidad de la detección, no una denegación de servicio en sentido estricto. Se mantienen con esa etiqueta porque cada una tiene mitigación, parámetro y caso.

**Filas reasignadas y nuevas.** La fila S de F01 «Un origen falso inyecta eventos» citaba «Verificación de latido de fuente» (V01), que prueba otra cosa: ahora cita «Origen autenticado» (V05). La fila I de F03 citaba «Datos excluidos del registro» (V04) para una respuesta con detalle: ahora cita «Respuesta mínima al origen» (V15). La fila R de F04 citaba V04 para la falta de evidencia: ahora cita «Campos del evento de ingesta» (V14). La fila I de F04 conserva V04. Se conservan las demás filas existentes: F01 I con V03, F02 D con V01 y F02 R con V02. Son nuevas las demás filas, los flujos F08, F09, F10 y F11 y los nodos «Cuarentena de eventos inválidos», «Evento original conservado», «Inventario de fuentes esperadas» y «SOC».

### Flujos sin análisis STRIDE

Cuatro flujos, con razón declarada ([ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) y [ADR-010](../../../../.atlas/decisiones/ADR-010-lectura-de-flujos-sin-stride.md)):

- **F05 (normalizar al esquema):** transformación dentro del colector, sin identidades ni secretos nuevos. Riesgo residual: un mapeo de campos equivocado que no invalida el evento; V08 cubre el evento inválido, no el mapeo erróneo.
- **F06 (registrar latido):** la hora del último evento de cada fuente, dentro de la misma zona. Riesgo residual: que el seguimiento falle junto con la fuente, que acota el silencio máximo (V01).
- **F07 (alerta de fuente silenciosa):** alerta interna que pasa de la zona del colector (borde) a la del motor SIEM (aplicación), ambas bajo el mismo operador y dentro de la organización, por lo que el cruce de zona no cambia quién emite ni quién recibe; lleva el nombre de la fuente y el tiempo de silencio. Riesgo residual: que la alerta no llegue, que cubre V01 en parte.
- **F11 (aviso al SOC):** aviso interno que pasa de la zona del motor SIEM (aplicación) a la de operación de fuentes (gobierno), ambas dentro de la organización y bajo el mismo operador, por lo que el cruce de zona no cambia quién emite ni quién recibe; lleva el nombre de la fuente y el tiempo de silencio. Riesgo residual: que el SOC no lo atienda, que es operación del SOC (otra capacidad) y solo se registra aquí.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Agente de logs → Colector y normalizador | Syslog TLS o HTTPS según la fuente | event_id, source_id, event_time, action, src_ref | 🔒 interno | El colector autentica el origen, valida esquema y reloj; el normalizador conserva la referencia al evento original. |
| F05 | Colector y normalizador → Esquema común | Transformación | campos, tipos, hora | 🔒 interno | Evento inválido va a cuarentena |
| F09 | Colector y normalizador → Cuarentena de eventos inválidos | Cuarentena | source_id, reason_code, campos permitidos | 🔒 interno | La cuarentena conserva el motivo y el conteo, sin campos con credenciales. |
| F10 | Colector y normalizador → Evento original conservado | Almacén del original | event_id, source_id, raw_ref, retention_until | 🔒 evidencia sensible | El original se conserva sin campos con credenciales, con acceso solo del rol de análisis y con retención aprobada. |
| F02 | Colector y normalizador → Motor SIEM | Evento normalizado | event_id, event_type, ingest_time, source_id | 🔒 interno | El SIEM comprueba cobertura, latencia y duplicados, y alerta cuando falta una fuente. |
| F06 | Colector y normalizador → Latido por fuente | Seguimiento de fuente | source, último evento | 🔒 interno | Sin latido en el plazo, alerta |
| F08 | Inventario de fuentes esperadas → Latido por fuente | Inventario aprobado | source_id, owner_ref, expected_interval_seconds, approval_id | 🔒 interno | Un alta, un cambio de intervalo o una baja exigen una aprobación de una persona distinta, de un solo uso y vigente. |
| F07 | Latido por fuente → Alerta de fuente silenciosa | Alerta | source, tiempo sin datos | 🔒 interno | El silencio se trata como incidente |
| F11 | Alerta de fuente silenciosa → SOC | Alerta interna | source_id, silence_seconds, reason_code | 🔒 interno | El SOC recibe la alerta con la fuente y el tiempo de silencio. |
| F03 | Colector y normalizador → Agente de logs | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Colector y normalizador → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, source_id, event_id | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"event_id": "EV-01", "source_id": "src-01", "event_time": "2030-01-01T10:00:00Z", "ingest_time": "2030-01-01T10:00:05Z", "event_type": "login"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Verificación de latido de fuente | `silencio máximo de 900 s por fuente (laboratorio)` | Motor SIEM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-5: avisar a los roles definidos, dentro de un plazo definido, cuando falla el proceso de registro de auditoría; la guía incluye entre los fallos los de los mecanismos que capturan los registros (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [Sigma (SigmaHQ), correlaciones](https://sigmahq.io/docs/meta/correlations.html) · event_count también sirve para detectar problemas de fiabilidad de una fuente de registros, cuando la cantidad de eventos cae por debajo de un umbral (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final) · §4.1: entre las tareas de quien administra la infraestructura de gestión de registros está vigilar su estado, incluidos los fallos de los sistemas locales al transferir sus registros, y responder cuando hay problemas (contrastada con el texto del documento, leído el 2026-12-27); [NIST CSF 2.0 (CSWP 29)](https://www.nist.gov/publications/nist-cybersecurity-framework-csf-20) · DE.CM-01 y DE.CM-09: se monitorean las redes y servicios de red, y el hardware, el software, los entornos de ejecución y sus datos, para encontrar eventos potencialmente adversos (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V01 |
| Retención del registro original aprobada | `aprobada, 90 días en el laboratorio` | Colector y normalizador | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-11: retener los registros de auditoría el tiempo definido para apoyar investigaciones posteriores de incidentes (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-4: asignar capacidad de almacenamiento de los registros de auditoría; la guía dice que una capacidad suficiente reduce la probabilidad de excederla y de perder o reducir la capacidad de registro (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V02 |
| Campos con credenciales excluidos | `excluidos` | Colector y normalizador | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final) · §5.1.3: evitar registrar datos sensibles innecesarios, como contraseñas; cuando sea posible, configurar el registro para no guardarlos (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final) · §5.1.3: evitar registrar datos sensibles innecesarios, como contraseñas; cuando sea posible, configurar el registro para no guardarlos (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Origen autenticado | `solo fuentes autenticadas y con identidad coincidente` | Colector y normalizador | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-3: identificar y autenticar de forma única los dispositivos definidos antes de establecer una conexión; la guía admite información compartida conocida o soluciones de autenticación de la organización (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final) · §3.3.2: la mayoría de las implementaciones de syslog no controlan el acceso, de modo que cualquier equipo puede enviar mensajes al servidor salvo que se tomen otras medidas, y un atacante puede inundar el servidor con datos falsos, lo que hace pasar inadvertidas entradas importantes o causa una denegación de servicio (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final) · §3.4: en los SIEM, los agentes y los servidores pueden tener que presentarse credenciales y autenticarse entre sí antes de transferir datos (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final) · §2.1.4: las fuentes de registros que no están bien protegidas, incluidos los transportes inseguros, son más susceptibles a cambios de configuración y a la alteración de los registros (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Hora normalizada en UTC | `UTC con desfase explícito` | Colector y normalizador | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-8: registrar sellos de tiempo de los registros de auditoría que usen el Tiempo Universal Coordinado (UTC), un desfase local fijo respecto de UTC o que incluyan el desfase local en el propio sello (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final) · §3.2: la normalización convierte cada campo del registro a una representación común, y uno de sus usos más habituales es guardar fechas y horas en un solo formato; la nota 24 pide usar tecnologías de sincronización como NTP para que los relojes de las fuentes sean coherentes entre sí (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final) · §5.5: sincronizar el reloj de cada sistema con una fuente de tiempo común para que sus marcas coincidan con las de otros sistemas (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Desfase máximo del reloj de la fuente | `300 s hacia el futuro (laboratorio)` | Colector y normalizador | [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final) · §2.3.1: los relojes inexactos de cada equipo producen marcas de tiempo inexactas y dificultan el análisis de registros de varios equipos (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-8: registrar sellos de tiempo de los registros de auditoría que usen el Tiempo Universal Coordinado (UTC), un desfase local fijo respecto de UTC o que incluyan el desfase local en el propio sello (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Cuarentena de eventos inválidos | `cuarentena con conteo` | Colector y normalizador | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-10: comprobar la validez de las entradas definidas; la guía menciona la sintaxis y la semántica, y que las entradas no válidas no se aceptan (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Descarte de duplicados | `por fuente e identificador de evento` | Colector y normalizador | [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final) · §3.2: el filtrado de eventos suprime entradas que es poco probable que tengan información de interés, por ejemplo las duplicadas, y normalmente no altera los archivos de registro originales (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Latencia máxima de ingesta | `60 s (laboratorio)` | Motor SIEM | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Cambios del inventario con aprobación independiente | `aprobación de quien no solicita` | Gestión del inventario de fuentes | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: revisar los cambios propuestos sujetos a control de configuración y aprobarlos o rechazarlos considerando su impacto en seguridad y privacidad, documentar la decisión e implementar solo los cambios aprobados; la guía incluye entre estos cambios los que remedian vulnerabilidades (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-8: mantener un inventario de componentes que refleje el sistema con exactitud, incluya todos sus componentes, no cuente dos veces ninguno y tenga la información necesaria para rendir cuentas de cada componente; revisarlo y actualizarlo con la frecuencia definida (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: dividir funciones entre personas o roles distintos para reducir el riesgo de abuso de privilegios sin colusión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Aprobación de un solo uso y con vencimiento | `un uso y 3600 s (laboratorio)` | Gestión del inventario de fuentes | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Acceso restringido al evento original | `solo el rol de análisis` | Colector y normalizador | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el mínimo privilegio, con solo los accesos autorizados que sean necesarios para las tareas asignadas, también a procesos que actúan en nombre de usuarios (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final) · §5.1.3: limitar el acceso a los archivos de registro; quienes necesitan crear entradas deberían tener solo privilegios de anexar y, si es posible, ningún acceso de lectura, y no deberían poder renombrar ni borrar archivos de registro (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final) · §5.1.3: proteger los archivos de registro archivados, por ejemplo con resúmenes criptográficos protegidos y cifrado (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
| Registro de solo anexar | `solo anexar` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría y las herramientas de registro del acceso, la modificación y el borrado no autorizados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final) · §5.1.3: limitar el acceso a los archivos de registro; quienes necesitan crear entradas deberían tener solo privilegios de anexar y, si es posible, ningún acceso de lectura, y no deberían poder renombrar ni borrar archivos de registro (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V13 |
| Campos del evento de ingesta | `ocho campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría con el contenido definido en AU-3 para los tipos de evento definidos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V14 |
| Respuesta mínima al origen | `código de motivo` | Colector y normalizador | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para corregir, sin revelar información que pueda explotarse, y mostrarlos solo a quien corresponda (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V15 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

El catálogo OSCAL 5.2.0 (copia local) se leyó el 2026-12-27 para AU-3, AU-4, AU-5, AU-8, AU-9, AU-11, AU-12, SI-10, SI-11, IA-3, CM-3, CM-8, AC-5 y AC-6. Se extrajo el texto del PDF de NIST SP 800-92 (2006) y del NIST CSF 2.0 (CSWP 29, febrero de 2024) y se leyeron los pasajes citados; el estado vigente de SP 800-92 no se verificó porque la página de csrc.nist.gov exige JavaScript. De Sigma se leyó la página de correlaciones de sigmahq.io. No se leyó SP 800-61 ni el RFC 5424 (syslog); el RFC 3195 se menciona solo porque SP 800-92 lo cita. Las citas dicen qué texto se leyó y qué no cubre.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Verificación de latido de fuente | AU-5 pide avisar de un fallo del proceso de registro, incluidos los mecanismos que capturan los registros; SP 800-92 §4.1 pide vigilar los fallos de los sistemas locales al transferir sus registros; Sigma usa event_count también para la fiabilidad de una fuente cuando cae su volumen; CSF DE.CM-01 y DE.CM-09 piden monitorear redes y software. **Hipótesis (valor):** los 900 s son del laboratorio, y ninguna fuente trata de una fuente que se calla sin error |
| Retención del registro original aprobada | AU-11 pide retener los registros para investigar incidentes y AU-4 asignar capacidad de almacenamiento. **Hipótesis (valor):** los 90 días son del laboratorio; el plazo lo fija el requisito aplicable, y ninguna fuente dice que el original deba poder recuperarse a partir del normalizado |
| Campos con credenciales excluidos | SP 800-92 §5.1.3 pide evitar registrar datos sensibles innecesarios, como contraseñas, y AU-3 dice qué contiene un registro. **Parcial:** ninguna trata de campos de eventos de terceros ni de la cuarentena; esa extensión es del patrón |
| Datos excluidos del registro | AU-3 y SP 800-92 §5.1.3. **Parcial:** ninguna enumera credenciales, tokens y contenido de sesión; esa lista es del patrón |
| Origen autenticado | IA-3 pide identificar y autenticar dispositivos antes de conectar; SP 800-92 §3.3.2 advierte que casi ningún syslog controla quién envía y que se puede inundar el servidor con datos falsos; §3.4 dice que en un SIEM agentes y servidores pueden autenticarse; §2.1.4 advierte de fuentes y transportes inseguros. **Parcial:** que la identidad autenticada deba coincidir con el identificador declarado en el evento es criterio del patrón |
| Hora normalizada en UTC | AU-8 pide sellos de tiempo en UTC o con el desfase explícito; SP 800-92 §3.2 dice que la normalización unifica fechas y horas y recomienda NTP; §5.5 pide sincronizar relojes. **Parcial:** ninguna dice que un evento sin zona deba ir a cuarentena |
| Desfase máximo del reloj de la fuente | SP 800-92 §2.3.1 explica que un reloj inexacto produce marcas inexactas y dificulta el análisis; AU-8 trata de sellos de tiempo. **Hipótesis (valor):** los 300 s hacia el futuro son del laboratorio; ninguna fuente fija un desfase ni pide rechazar eventos adelantados |
| Cuarentena de eventos inválidos | SI-10 pide comprobar la validez de las entradas y que las no válidas no se acepten. **Hipótesis:** la cuarentena, su conteo y quitarle las credenciales son criterio del patrón; SI-10 no habla de cuarentena |
| Descarte de duplicados | SP 800-92 §3.2 describe el filtrado de eventos, con las entradas duplicadas como ejemplo. **Hipótesis:** descartar por fuente e identificador del evento y contabilizarlo es criterio del patrón; la fuente no define la clave |
| Latencia máxima de ingesta | **Hipótesis sin cita:** el README ya describía la medición de latencia; el valor de 60 s es del laboratorio y ninguna fuente leída fija un máximo |
| Cambios del inventario con aprobación independiente | CM-3 pide revisar y aprobar o rechazar los cambios sujetos a control y documentar la decisión; CM-8 pide un inventario que refleje el sistema y se actualice; AC-5 pide dividir funciones para reducir el abuso. **Hipótesis:** tratar el inventario de fuentes esperadas como elemento controlado y exigir un aprobador distinto del solicitante es criterio del patrón |
| Aprobación de un solo uso y con vencimiento | **Hipótesis sin cita:** ninguna fuente leída exige que una aprobación sirva una vez ni fija su vencimiento; los 3600 s son del laboratorio |
| Acceso restringido al evento original | AC-6 pide el mínimo privilegio; SP 800-92 §5.1.3 pide limitar el acceso a los registros y proteger los archivados. **Parcial:** el rol de análisis como único lector es criterio del patrón |
| Registro de solo anexar | AU-9 pide proteger la información de auditoría de modificación y borrado; SP 800-92 §5.1.3 pide privilegios de solo anexar y que no se pueda renombrar ni borrar. **Parcial:** el texto trata de archivos de registro, no de un registro de decisiones de ingesta |
| Campos del evento de ingesta | AU-3 y AU-12 dicen qué debe contener un registro y que se genere. **Hipótesis (valor):** los ocho campos son criterio del patrón; AU-3 no fija ocho |
| Respuesta mínima al origen | SI-11 pide mensajes de error sin información explotable y mostrados solo a quien corresponda. **Parcial:** no trata de colectores de eventos |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Verificación de latido de fuente | `silencio máximo de 900 s por fuente (laboratorio)` | cada fuente inventariada tiene un intervalo esperado y una fuente que no envía eventos durante más del silencio máximo genera una alerta; el silencio no se trata como normalidad | Una fuente caída pasa por normalidad y el SIEM no tiene datos cuando ocurre un incidente. | Un silencio máximo corto alerta por fallos transitorios o por fuentes que envían poco de noche. Los 900 s son del laboratorio. AU-5 trata de fallos del proceso de registro, no de cualquier fuente que se calla. | V01 |
| Retención del registro original aprobada | `aprobada, 90 días en el laboratorio` | el evento original se conserva el tiempo aprobado para investigar, se puede recuperar a partir del evento normalizado y se elimina al vencer la retención | No se puede reconstruir un incidente con el evento original. | Retener mucho genera costo de almacenamiento y riesgo de privacidad. Los 90 días son del laboratorio; el plazo lo fija el responsable según el requisito aplicable. | V02 |
| Campos con credenciales excluidos | `excluidos` | los campos con contraseñas, tokens o claves se excluyen o se enmascaran en la ingesta, antes de normalizar, guardar el original o poner el evento en cuarentena | El SIEM se convierte en un almacén de credenciales. | Menos detalle para investigar; se compensa con referencias al evento original protegido. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido de sesión | El registro de la ingesta se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Origen autenticado | `solo fuentes autenticadas y con identidad coincidente` | el colector acepta eventos solo de una fuente autenticada y la identidad autenticada coincide con el identificador de fuente que declara el evento | Cualquiera que llegue al colector inyecta eventos falsos o se hace pasar por otra fuente, e inunda el SIEM con datos falsos. | Autenticar cada fuente exige gestionar credenciales de las fuentes y rechaza a las que aún no se han dado de alta. | V05 |
| Hora normalizada en UTC | `UTC con desfase explícito` | el evento trae la hora con zona o desfase y el colector la lleva a UTC; un evento sin zona no entra al SIEM y va a cuarentena | Los eventos de varios orígenes caen en horas equivocadas y no se pueden correlacionar. | Rechazar eventos sin zona deja fuera registros de fuentes antiguas hasta que se corrijan en el origen. Ninguna fuente dice que un evento sin zona deba ir a cuarentena: es criterio del patrón. | V06 |
| Desfase máximo del reloj de la fuente | `300 s hacia el futuro (laboratorio)` | un evento con hora posterior a la de recepción en más del desfase máximo va a cuarentena con el motivo reloj_desfasado | Un reloj adelantado ordena mal los eventos y puede ocultar actividad en una ventana equivocada. | Un desfase corto rechaza eventos de fuentes con relojes ligeramente adelantados. Los 300 s son del laboratorio. La sincronización real del reloj del colector queda fuera. | V07 |
| Cuarentena de eventos inválidos | `cuarentena con conteo` | un evento que no cumple el esquema común no entra al SIEM: se aísla en cuarentena sin sus campos con credenciales y se cuenta | Eventos mal formados contaminan la correlación o se descartan sin que nadie lo sepa. | Una cuarentena sin dueño crece sin límite; hace falta revisarla. SI-10 trata de validar entradas, no de cuarentena. | V08 |
| Descarte de duplicados | `por fuente e identificador de evento` | un evento con la misma fuente y el mismo identificador de evento que uno ya recibido se descarta y se contabiliza; el mismo identificador desde otra fuente no es duplicado | Los reenvíos inflan los conteos de las reglas y entierran los eventos reales. | Descartar por identificador puede perder un evento distinto con un identificador reutilizado por error en la fuente. | V09 |
| Latencia máxima de ingesta | `60 s (laboratorio)` | se mide la diferencia entre la hora del evento y la de recepción y se alerta cuando supera el máximo | Eventos que llegan tarde hacen que las reglas de correlación miren una ventana ya cerrada. | Un máximo corto alerta por lotes legítimos de fuentes que envían por tandas. Los 60 s son del laboratorio. | V10 |
| Cambios del inventario con aprobación independiente | `aprobación de quien no solicita` | el alta, el cambio de intervalo y la baja de una fuente esperada exigen una aprobación de una persona distinta de quien los solicita | Quitar una fuente del inventario o alargar su intervalo silencia la alerta de pérdida de esa fuente. | Exigir una persona distinta retrasa los cambios urgentes. El inventario de fuentes esperadas es criterio del patrón; CM-3 y AC-5 tratan de otros cambios y separación de funciones. | V11 |
| Aprobación de un solo uso y con vencimiento | `un uso y 3600 s (laboratorio)` | cada aprobación sirve para un solo cambio y vence; una aprobación usada o vencida se rechaza | Una aprobación antigua se reutiliza para otro cambio que nadie aprobó. | Un vencimiento corto obliga a repetir la aprobación si el cambio se retrasa. Los 3600 s son del laboratorio; ninguna fuente fija el vencimiento. | V11 |
| Acceso restringido al evento original | `solo el rol de análisis` | solo el rol de análisis puede leer el evento original conservado; el resto recibe una denegación | El evento original, con datos de la fuente, lo lee cualquiera. | Restringir la lectura demora a quien investiga si el rol no está bien definido. | V12 |
| Registro de solo anexar | `solo anexar` | el registro de la ingesta solo admite anexar; modificar o borrar una entrada se rechaza | Una decisión incómoda se borra o se reescribe y no queda rastro. | Corregir un error exige una entrada nueva que referencie la anterior. | V13 |
| Campos del evento de ingesta | `ocho campos` | cada decisión de la ingesta deja un evento con sello de tiempo, correlación, sujeto, decisión, motivo, versión de política, fuente e identificador del evento | Sin esos campos no se reconstruye qué se aceptó, qué se puso en cuarentena y por qué. | Más campos exigen cuidado para no registrar valores del evento. AU-3 no fija ocho campos. | V14 |
| Respuesta mínima al origen | `código de motivo` | el origen recibe la decisión y un código de motivo; el detalle va al registro | La respuesta enseña por qué un evento se rechazó y cómo evitarlo. | Menos información para quien opera la fuente; quien administra consulta el registro. | V15 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Motor SIEM | [Parámetros del componente](config.yaml) | [Verificación de latido de fuente](Validacion.md#v01)<br>[Latencia máxima de ingesta](Validacion.md#v10) |
| Colector y normalizador | [Parámetros del componente](config.yaml) | [Retención del registro original aprobada](Validacion.md#v02)<br>[Campos con credenciales excluidos](Validacion.md#v03)<br>[Origen autenticado](Validacion.md#v05)<br>[Hora normalizada en UTC](Validacion.md#v06)<br>[Desfase máximo del reloj de la fuente](Validacion.md#v07)<br>[Cuarentena de eventos inválidos](Validacion.md#v08)<br>[Descarte de duplicados](Validacion.md#v09)<br>[Acceso restringido al evento original](Validacion.md#v12)<br>[Respuesta mínima al origen](Validacion.md#v15) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Registro de solo anexar](Validacion.md#v13)<br>[Campos del evento de ingesta](Validacion.md#v14) |
| Gestión del inventario de fuentes | [Parámetros del componente](config.yaml) | [Cambios del inventario con aprobación independiente](Validacion.md#v11)<br>[Aprobación de un solo uso y con vencimiento](Validacion.md#v11) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_ingesta_simulada.py`](pruebas/test_ingesta_simulada.py) | Criterio de V01 a V15 contra un colector simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), con fuentes, credenciales de fuente, eventos y aprobaciones sintéticos en memoria, y contra variantes defectuosas de `config.yaml`. No hay SIEM, agente ni colector reales. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1 y datos en memoria
```

## Operación y escenarios de fallo

- Fuente silenciosa: alerta a los 900 s sin eventos, una sola vez por fuente; no se asume normalidad.
- Retraso de ingesta: se mide la latencia y se alerta por encima de 60 s.
- Duplicados: se descartan por fuente e identificador del evento y se contabilizan.
- Evento inválido, sin zona u horario adelantado: va a cuarentena sin los campos con credenciales; la cuarentena necesita un dueño que la revise.
- Baja de una fuente: exige una aprobación de otra persona, de un solo uso y vigente; sin ella la fuente sigue vigilada.
- Entrada mal registrada: se anexa una entrada que referencia la anterior; no se edita.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; SP 800-92 y CSF 2.0 con su PDF; Sigma con su página. OWASP API Security no aplica a este patrón, que no es una API.
- **SP 800-92:** es de 2006; el estado vigente no se verificó. Sus recomendaciones se usan como criterio de ingeniería, no como requisito. El RFC 3195 y el RFC 5424 no se leyeron; el patrón no fija un protocolo de transporte.
- **Valores:** los de `config.yaml` (900 s de silencio, 90 días de retención, 300 s de desfase, 60 s de latencia, 3600 s de vigencia de la aprobación) son hipótesis de laboratorio. Los fija el dueño según el riesgo y los requisitos aplicables.
- **Reloj del colector:** el patrón mide el desfase de la fuente contra la hora de recepción del colector y no modela la sincronización de ese reloj; si el reloj del colector se desvía, V07, V10 y el silencio máximo se desvían con él. Queda manual y se declara en V07 de `Validacion.md` y de `casos.json`.
- **Inundación:** descartar duplicados no frena a un origen autenticado que envía eventos únicos en gran cantidad; la limitación de tasa queda fuera de alcance (SP 800-92 §3.3.2 describe su costo: puede perder datos durante un evento adverso).
- **Aprobaciones:** el modelo comprueba que la aprobación exista, no se haya usado, no haya vencido y no sea del solicitante; que quien aprueba sea quien dice ser queda manual (V11).
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real. El simulador comprueba que `config.yaml` active las reglas del patrón, no que un colector real las cumpla. V01 lee `siem.source_heartbeat` (con un valor distinto de `contextual` el simulador no vigila el silencio) además de `siem.max_silence_seconds`. Quedan manuales la señal real de cada fuente (V01), la retención y eliminación reales (V02), los campos reales con secretos (V03), el registro real (V04, V14), la autenticación real de cada canal (V05), los formatos y zonas reales (V06), la sincronización del reloj (V07), la revisión de la cuarentena (V08), los reintentos de los agentes (V09), la medición real de la latencia (V10), la aprobación real (V11), los permisos reales (V12, V13) y los mensajes de error reales (V15).
- **Dependencia con Detection Engineering y con el SOC:** las reglas que consumen estos eventos y la atención de la alerta de fuente silenciosa son de otras capacidades (el SOC se apoya en los dominios 02 y 12). Solo se registra; no se editó.
- **Citas:** no tuvieron revisión independiente.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.

## Adopción

1. Inventariar las fuentes esperadas, con propietario e intervalo.
2. Autenticar cada fuente y comprobar que su identidad coincida con la que declara.
3. Normalizar la hora a UTC en cada fuente y acordar el desfase máximo.
4. Excluir credenciales en la ingesta, también de la cuarentena y del original.
5. Definir quién revisa la cuarentena y cómo se aprueban los cambios del inventario.
6. Acordar la retención del original y quién puede leerlo.
7. Guardar las decisiones en un registro de solo anexar, con los ocho campos y sin valores del evento.
8. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AU-3, AU-4, AU-5, AU-8, AU-9, AU-11, AU-12, SI-10, SI-11, IA-3, CM-3, CM-8, AC-5 y AC-6. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-27; la página de csrc.nist.gov no se leyó.
- [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final): §2.1.4, §2.3.1, §3.2, §3.3.2, §3.4, §4.1, §5.1.3 y §5.5. Se leyeron los pasajes citados del PDF el 2026-12-27; el estado vigente no se verificó.
- [NIST CSF 2.0](https://www.nist.gov/publications/nist-cybersecurity-framework-csf-20): DE.CM-01 y DE.CM-09. Se leyó el PDF CSWP 29 (nvlpubs.nist.gov) el 2026-12-27; el enlace apunta a la página de la publicación en nist.gov (host registrado).
- [Sigma, correlaciones](https://sigmahq.io/docs/meta/correlations.html): el tipo event_count y su uso para la fiabilidad de una fuente. Se leyó el 2026-12-27 (host registrado).
- [OSA SP-031 Security Monitoring and Response](../../../../osa/patterns/sp-031.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-031/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)) y [OSA SP-025 Advanced Monitoring and Detection](../../../../osa/patterns/sp-025.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-025/), misma licencia): se leyeron las tarjetas locales. No hay un patrón de OSA equivalente: ninguno trata de la ingesta normalizada ni de la pérdida de una fuente. SP-031 trae T-SMR-007 (alteración de registros y destrucción de evidencia; AU-09, AU-05, SI-07, AU-04), que coincide con AU-4, AU-5 y AU-9 de este patrón.
- Los demás valores (900 s, 90 días, 300 s, 60 s, 3600 s, los ocho campos) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
