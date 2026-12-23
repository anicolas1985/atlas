# Detección y aislamiento autorizado

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. El agente de detección reporta por un canal autenticado, el aislamiento de un equipo exige evidencia reciente, una autorización para ese host y una aprobación proporcional al impacto, y se aplica sin perder el canal de gestión ni la evidencia. En este patrón el aislamiento solo se modela: ninguna prueba aísla, apaga ni reconfigura un equipo real.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-23, controles NIST SP 800-53 contrastados con el catálogo OSCAL 5.2.0; NIST SP 800-83 Rev. 1 y SP 800-61 Rev. 3 contrastadas con el PDF que enlazan las páginas de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en `sources.json`); tarjetas OSA SP-031, SP-036 y SP-001 leídas por un agente (ola 5, tanda 2); sin revisión humana ni revisión independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Telemetría autenticada del agente, salud del sensor, frescura de la evidencia, alcance de la autorización, aprobación por impacto de otra persona y de un solo uso, orden firmada, preservación del canal de gestión y de la evidencia, vencimiento y reversión del aislamiento |
| Cobertura de la ola 5 | Además del alcance original: identidad del agente, frescura de la evidencia, alcance limitado al host del caso, aprobador distinto del solicitante, aprobación de un solo uso y con vencimiento, orden firmada, duración del aislamiento, evidencia preservada, respuesta mínima y campos del evento |
| Fuera de alcance | Respuesta completa a incidentes y análisis forense, la erradicación y la recuperación del equipo, el contenido de las reglas de detección, la defensa contra amenazas móviles y la implementación de un EDR concreto |

## Aplicabilidad

**Úsalo cuando:** los endpoints tienen agentes de detección y se necesita aislar equipos con rapidez sin que el aislamiento sea abusado o se pierda el control.

**No lo uses (o adáptalo) cuando:** los endpoints no tienen agentes.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un analista aísla por error el servidor de producción que ejecutaba la facturación: el aislamiento cortó también el canal de gestión y nadie puede revertirlo. Otro día, un sensor deja de reportar por una falla y nadie lo nota; el equipo no se ve protegido ni observado.

**La idea.** El agente envía telemetría por un canal autenticado y la consola vigila la salud de cada sensor. Aislar un equipo exige evidencia reciente, una autorización para ese host y una aprobación proporcional al impacto del activo, de otra persona y de un solo uso. La orden llega firmada, corta la red sin apagar el equipo, mantiene el canal de gestión para poder revertirlo y vence si nadie la renueva. Un sensor silencioso es una alerta, no una ausencia de problemas.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El agente detecta y envía telemetría**

El agente EDR envía eventos autenticados con la identidad del host a la consola, que vigila también su salud.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph END["Endpoint administrado<br/>&nbsp;"]
  A["👤 Agente EDR<br/>emite telemetría"]
 end
 subgraph CON["Consola y SOC<br/>&nbsp;"]
  B["🛡 Consola y SOC<br/>salud del sensor, aprobación"]
 end
 A -->|"F01 · telemetría del agente"| B
 B -->|"F03 · resultado"| A
 style END fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style CON fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Agente EDR → Consola y SOC | Canal autenticado de telemetría | device_id, event_id, event_type, process_hash, firma_agente | 🔒 interno | La consola verifica la identidad del agente, la frescura y la salud del sensor; el SOC confirma el alcance. |
| F03 | Consola y SOC → Agente EDR | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. El SOC valida y autoriza**

El analista confirma la detección con evidencia reciente y pide la autorización de aislamiento para el host del caso; otra persona la aprueba.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CON["Consola y SOC<br/>&nbsp;"]
  B["🛡 Consola y SOC<br/>salud del sensor, aprobación"]
  APR["✅ Autorización de aislamiento"]
  SOC(["🧑‍💻 Analista SOC"])
 end
 B -->|"F05 · alerta para triage"| SOC
 SOC -.->|"F06 · pedir autorización de aislamiento"| APR
 APR -.->|"F07 · aprobación emitida 🔒"| B
 style CON fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#0891b2,stroke-width:1.6px
 linkStyle 2 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Consola y SOC → Analista SOC | Alerta | alert_id, host, evidencia, evidencia_t | 🔒 interno | El analista valida antes de actuar; una alerta con evidencia vieja se revalida. |
| F06 | Analista SOC → Autorización de aislamiento | Solicitud de autorización | host, motivo, caso_id, solicitante_ref | 🔒 identidad | El alcance se limita al host del caso. |
| F07 | Autorización de aislamiento → Consola y SOC | Aprobación de aislamiento | approval_ref, caso_id, host, aprobador_ref, vence | 🔒 identidad | La aprobación la emite una persona distinta de quien solicitó, vale para un caso y un host, una sola vez y dentro de un plazo. |

**3. Se aísla y se verifica**

La orden de aislamiento llega firmada, se aplica a la red sin apagar el equipo y conservando el canal de gestión, vence si nadie la renueva y se registra.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph END["Endpoint administrado<br/>&nbsp;"]
  C[("⚙ Endpoint administrado<br/>aislamiento con canal de gestión")]
 end
 subgraph CON["Consola y SOC<br/>&nbsp;"]
  B["🛡 Consola y SOC<br/>salud del sensor, aprobación"]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄 Registro protegido")]
 end
 B -->|"F02 · acción de aislamiento 🔒"| C
 B -.->|"F04 · decisión y correlación"| L
 style END fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style CON fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Consola y SOC → Endpoint administrado | API de acción de la consola | device_id, action, case_id, approval_ref, firma | 🔒 confidencial | La consola aísla solo con un caso autorizado para ese equipo (un equipo no registrado cuenta como de impacto alto) y el agente aplica solo una orden firmada y ligada al equipo y al caso, aísla la red sin apagar el equipo, confirma el canal de gestión y el SOC verifica el alcance. |
| F04 | Consola y SOC → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, subject_ref, decisión, reason_code, versión de política, device_id, case_id, approver_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟩 Aplicación · 🟧 Borde · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F07 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_C as ⚙ Endpoint administrado<br/>aislamiento con canal de gestión
 participant n_A as 👤 Agente EDR<br/>emite telemetría
 participant n_B as 🛡 Consola y SOC<br/>salud del sensor, aprobación
 participant n_APR as ✅ Autorización de aislamiento
 actor n_SOC as 🧑‍💻 Analista SOC
 participant n_L as 🗄 Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. El agente detecta y envía telemetría
 n_A->>n_B: F01 · telemetría del agente
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_SOC: 2. El SOC valida y autoriza
 n_B->>n_SOC: F05 · alerta para triage
 n_SOC-->>n_APR: F06 · pedir autorización de aislamiento
 n_APR-->>n_B: F07 · aprobación emitida 🔒
 end
 rect rgb(255,244,229)
 Note over n_C,n_L: 3. Se aísla y se verifica
 n_B->>n_C: F02 · acción de aislamiento 🔒
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de un aislamiento

El agente envía eventos con su identidad autenticada y la consola solo los acepta si la firma del agente es válida; un sensor que deja de reportar dentro del plazo genera una alerta de cobertura (F01). La consola pasa al analista del SOC una alerta con su evidencia; si la evidencia es más vieja que el plazo, se revalida antes de actuar (F05). El analista pide la autorización de aislamiento para el host del caso y solo para ese host (F06), y otra persona la aprueba: la aprobación vale para un caso y un host, una sola vez y dentro de un plazo (F07). Para un equipo de impacto alto, la consola emite la orden de aislamiento firmada solo con una aprobación válida; para uno de impacto bajo permite aislar de inmediato. El agente descarta una orden sin firma válida, corta la red sin apagar, reiniciar ni borrar el equipo, mantiene el canal de gestión y fija un vencimiento; vencido, el aislamiento queda marcado para revisión y no se levanta solo (F02). El rechazo vuelve solo con un identificador de correlación, la decisión y un código de motivo (F03); el registro guarda el detalle con nueve campos y sin credenciales ni tokens (F04).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Observar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Salud del sensor monitoreada"]:::ctl
  c1_2["Telemetría con identidad de agente"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Validar y pedir"]
  direction TB
  sp2[" "]:::sep
  c2_1["Frescura de la evidencia antes de aislar"]:::ctl
  c2_2["Alcance del aislamiento limitado al host del caso"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Decidir"]
  direction TB
  sp3[" "]:::sep
  c3_1["Aprobación según impacto"]:::ctl
  c3_2["Aprobador distinto del solicitante"]:::ctl
  c3_3["Aprobación de un solo uso y con vencimiento"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
 end
 subgraph S4["4 · Aislar sin perder el control"]
  direction TB
  sp4[" "]:::sep
  c4_1["Orden de aislamiento firmada y ligada al caso"]:::ctl
  c4_2["Canal de gestión preservado"]:::ctl
  c4_3["Evidencia preservada al aislar"]:::ctl
  c4_4["Duración y reversión del aislamiento"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3 ~~~ c4_4
 end
 subgraph S5["5 · Registrar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Respuesta mínima al origen"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["El sensor deja de reportar y nadie lo nota"]:::amen
  g1_2["Telemetría falsa de un agente suplantado"]:::amen
  g1_3["Una alerta vieja lleva a aislar un equipo sano"]:::amen
  g1_4["Una autorización para un equipo aísla a otros"]:::amen
  g1_5["Se aísla un equipo crítico sin aprobación"]:::amen
  g1_6["Quien solicita se aprueba a sí mismo"]:::amen
  g1_7["Una aprobación vieja se reutiliza"]:::amen
  g1_8["Una orden de aislamiento inyectada se aplica"]:::amen
  g1_9["El aislamiento corta el canal de gestión"]:::amen
  g1_10["El aislamiento no tiene fin"]:::amen
  g1_11["El aislamiento destruye la evidencia"]:::amen
  g1_12["La respuesta revela por qué falló la validación"]:::amen
  g1_13["No se puede demostrar quién aisló qué"]:::amen
  g1_14["El registro guarda credenciales o tokens"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-83 Rev. 1 y SP 800-61 Rev. 3 con el texto del PDF)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · IA-3"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · IA-9"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · IR-4"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · IR-4(2)"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · SI-4"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · SI-4(2)"]:::fund
  g2_11["NIST SP 800-83 Rev. 1"]:::fund
  g2_12["NIST SP 800-61 Rev. 3"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Observar** — _¿El sensor reporta y quién lo dice?_<br>Si falla: puntos ciegos o telemetría falsa.
- **2 · Validar y pedir** — _¿La evidencia es reciente y el alcance es un host?_<br>Si falla: aislamientos por datos viejos o que se amplían.
- **3 · Decidir** — _¿Quién aprueba y por cuánto tiempo vale?_<br>Si falla: aislamientos erróneos, autoaprobados o con aprobaciones recicladas.
- **4 · Aislar sin perder el control** — _¿Se puede revertir y se conserva la evidencia?_<br>Si falla: equipo inaccesible, órdenes falsas, aislamientos eternos o evidencia destruida.
- **5 · Registrar** — _¿Quién aisló qué y por qué?_<br>Si falla: sin trazabilidad o con secretos en el registro.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Observar | Salud del sensor monitoreada | [Validacion.md#v01](Validacion.md#v01) |
|  | Telemetría con identidad de agente | [Validacion.md#v05](Validacion.md#v05) |
| 2 · Validar y pedir | Frescura de la evidencia antes de aislar | [Validacion.md#v06](Validacion.md#v06) |
|  | Alcance del aislamiento limitado al host del caso | [Validacion.md#v07](Validacion.md#v07) |
| 3 · Decidir | Aprobación según impacto | [Validacion.md#v02](Validacion.md#v02) |
|  | Aprobador distinto del solicitante | [Validacion.md#v08](Validacion.md#v08) |
|  | Aprobación de un solo uso y con vencimiento | [Validacion.md#v09](Validacion.md#v09) |
| 4 · Aislar sin perder el control | Orden de aislamiento firmada y ligada al caso | [Validacion.md#v10](Validacion.md#v10) |
|  | Canal de gestión preservado | [Validacion.md#v03](Validacion.md#v03) |
|  | Evidencia preservada al aislar | [Validacion.md#v12](Validacion.md#v12) |
|  | Duración y reversión del aislamiento | [Validacion.md#v11](Validacion.md#v11) |
| 5 · Registrar | Respuesta mínima al origen | [Validacion.md#v13](Validacion.md#v13) |
|  | Campos del evento de decisión | [Validacion.md#v14](Validacion.md#v14) |
|  | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [El sensor deja de reportar y nadie lo nota](Validacion.md#v01) · [Telemetría falsa de un agente suplantado](Validacion.md#v05) · [Una alerta vieja lleva a aislar un equipo sano](Validacion.md#v06) · [Una autorización para un equipo aísla a otros](Validacion.md#v07) · [Se aísla un equipo crítico sin aprobación](Validacion.md#v02) · [Quien solicita se aprueba a sí mismo](Validacion.md#v08) · [Una aprobación vieja se reutiliza](Validacion.md#v09) · [Una orden de aislamiento inyectada se aplica](Validacion.md#v10) · [El aislamiento corta el canal de gestión](Validacion.md#v03) · [El aislamiento no tiene fin](Validacion.md#v11) · [El aislamiento destruye la evidencia](Validacion.md#v12) · [La respuesta revela por qué falló la validación](Validacion.md#v13) · [No se puede demostrar quién aisló qué](Validacion.md#v14) · [El registro guarda credenciales o tokens](Validacion.md#v04)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-83 Rev. 1 y SP 800-61 Rev. 3 con el texto del PDF):** [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-4(2)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-4(2)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-83 Rev. 1](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-61 Rev. 3](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | D · Denegación de servicio | El sensor deja de reportar y nadie lo nota | Monitorear la salud del sensor | Salud del sensor monitoreada | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Telemetría falsa de un agente suplantado | Aceptar solo eventos de un agente autenticado | Telemetría con identidad de agente | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F05 | T · Manipulación | La evidencia vieja de una alerta se presenta como actual y lleva a aislar un equipo sano o a dejar libre uno comprometido | Revalidar la evidencia más vieja que el plazo antes de actuar | Frescura de la evidencia antes de aislar | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F06 | E · Elevación de privilegios | Una autorización para un equipo se usa para aislar a otros | Limitar la autorización al host del caso | Alcance del aislamiento limitado al host del caso | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | Quien solicita el aislamiento se lo aprueba | Exigir que el aprobador sea distinto del solicitante | Aprobador distinto del solicitante | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | Una aprobación vieja o de otro caso se reutiliza | Aprobación de un solo uso, ligada al caso y al host y con vencimiento | Aprobación de un solo uso y con vencimiento | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Se aísla un equipo crítico sin aprobación | Aprobación según el impacto | Aprobación según impacto | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | El aislamiento corta el canal de gestión | Preservar el canal de gestión | Canal de gestión preservado | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | Una orden de aislamiento alterada o inyectada se aplica | Aplicar solo órdenes firmadas por la consola y ligadas al equipo y al caso | Orden de aislamiento firmada y ligada al caso | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | El aislamiento dura más de lo necesario y deja el equipo fuera de servicio | Vencimiento con revisión y reversión explícita | Duración y reversión del aislamiento | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F02 | R · Repudio | El aislamiento apaga o borra el equipo y no se puede reconstruir el incidente | Aislar la red sin apagar, reiniciar ni borrar | Evidencia preservada al aislar | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al origen | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar quién aisló qué, con qué aprobación y por qué | Evento correlacionado por decisión con nueve campos | Campos del evento de decisión | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Clasificación de F06 y F07.** Criterio: un flujo que lleva la identidad de una persona se clasifica «identidad». F06 lleva la identidad de quien solicita y F07 la del aprobador, así que ambos son «identidad» y de tipo «identidad». Solo F07 es además confidencial, porque lleva la referencia de la aprobación, que habilita un aislamiento si se roba; F06 solo pide la autorización y no habilita nada por sí misma. F02 ya era confidencial (lleva la referencia de aprobación y la firma).

**Correcciones de la revisión v1 de la tanda 2.** Las etiquetas STRIDE de dos filas se ajustaron al mecanismo: «Quien solicita el aislamiento se lo aprueba» pasa de Suplantación a Elevación de privilegios (es separación de funciones, nadie suplanta a nadie), y la fila de F05 describe ahora una evidencia vieja que se presenta como actual. El simulador cierra los huecos que la revisión encontró: aislar exige un caso con autorización registrada para ese equipo y el equipo no registrado se trata como de impacto alto; revertir lo hace solo el rol «soc» con el caso del aislamiento (el modelo no representa una identidad real, el rol viaja en la petición y eso es una simplificación declarada); el aprobador del evento sale de la aprobación registrada y no de la petición; aprobar sin solicitud o con un caso inexistente se rechaza con 409; `salud` lista también los equipos registrados que nunca reportaron. La orden firmada se liga al equipo y al caso (en el simulador, el campo `firmada_para`). La comparación del host de la aprobación con el equipo queda como defensa en profundidad: la comprobación del caso ya la cubre y ninguna prueba puede distinguirlas.

**Filas reasignadas y nuevas.** La fila de F01 «Telemetría falsa de un agente suplantado» citaba «Salud del sensor monitoreada» (V01), que mide el silencio y no la autenticidad; ahora la sostiene «Telemetría con identidad de agente» (V05). La fila de F02 «Se aísla un equipo crítico sin aprobación» (V02) sigue igual, pero el flujo F07 (nuevo) lleva ahora la aprobación misma, porque antes el diagrama no mostraba de dónde venía la aprobación de la que dependía F02. Las filas de F03 y F04 citaban «Datos excluidos del registro» (V04) para la respuesta y para la trazabilidad; ahora las sostienen «Respuesta mínima al origen» (V13) y «Campos del evento de decisión» (V14), y V04 queda con la fila de credenciales y tokens. F05 y F06 no tenían análisis y ahora lo tienen. La vista «3. Se aísla y se verifica» decía que el comando llegaba firmado, pero ningún parámetro lo sostenía; ahora es V10. Los IDs de flujos F01 a F06, de nodos, de vistas, de parámetros y de V01 a V04 se conservaron.

### Flujos sin análisis STRIDE

Ninguno. F05 y F06 estaban sin análisis en la versión anterior y ahora lo tienen: F05 decide si la evidencia justifica actuar y F06 delimita el alcance de una acción que corta la red.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Agente EDR → Consola y SOC | Canal autenticado de telemetría | device_id, event_id, event_type, process_hash, firma_agente | 🔒 interno | La consola verifica la identidad del agente, la frescura y la salud del sensor; el SOC confirma el alcance. |
| F05 | Consola y SOC → Analista SOC | Alerta | alert_id, host, evidencia, evidencia_t | 🔒 interno | El analista valida antes de actuar; una alerta con evidencia vieja se revalida. |
| F06 | Analista SOC → Autorización de aislamiento | Solicitud de autorización | host, motivo, caso_id, solicitante_ref | 🔒 identidad | El alcance se limita al host del caso. |
| F07 | Autorización de aislamiento → Consola y SOC | Aprobación de aislamiento | approval_ref, caso_id, host, aprobador_ref, vence | 🔒 identidad | La aprobación la emite una persona distinta de quien solicitó, vale para un caso y un host, una sola vez y dentro de un plazo. |
| F02 | Consola y SOC → Endpoint administrado | API de acción de la consola | device_id, action, case_id, approval_ref, firma | 🔒 confidencial | La consola aísla solo con un caso autorizado para ese equipo (un equipo no registrado cuenta como de impacto alto) y el agente aplica solo una orden firmada y ligada al equipo y al caso, aísla la red sin apagar el equipo, confirma el canal de gestión y el SOC verifica el alcance. |
| F03 | Consola y SOC → Agente EDR | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Consola y SOC → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, subject_ref, decisión, reason_code, versión de política, device_id, case_id, approver_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"device_id": "e-01", "action": "isolate-network", "case_id": "c-01", "approval_ref": "ap-0001", "firma": "valida"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Salud del sensor monitoreada | `monitoreada, silencio máximo de 15 minutos` | Consola y SOC | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-4: monitorear el sistema para detectar ataques e indicios de ataque y los accesos no autorizados, y analizar los eventos detectados. Cobertura parcial: no habla de la salud del propio sensor ni de qué hacer cuando un sensor deja de reportar; tratar el silencio como alerta es la lectura del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-4(2): emplear herramientas y mecanismos automatizados para apoyar el análisis casi en tiempo real de los eventos. Cobertura parcial: no habla del silencio de un sensor (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V01 |
| Aprobación según impacto | `según el activo` | Consola y SOC | [NIST SP 800-83 Rev. 1](https://csrc.nist.gov/pubs/sp/800/83/r1/final) · Una organización puede decidir que los hosts infectados que cumplen funciones críticas no se desconecten ni se apaguen si el daño probable de que esas funciones no estén disponibles es mayor que el riesgo de seguridad de no aislarlos (sección 4.3). Las organizaciones deberían tener políticas que digan con claridad quién tiene autoridad para tomar las decisiones de contención importantes y en qué circunstancias (sección 4.3.5). Cobertura parcial: es una guía de malware para equipos de escritorio y portátiles; no define qué es un activo crítico ni qué aprobación exige cada nivel (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: implementar una capacidad de manejo de incidentes que incluya preparación, detección y análisis, contención, erradicación y recuperación. Cobertura parcial: no habla de aprobaciones por impacto (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Canal de gestión preservado | `preservado` | Endpoint administrado | [NIST SP 800-83 Rev. 1](https://csrc.nist.gov/pubs/sp/800/83/r1/final) · Un diseño con una VLAN separada para los hosts infectados permite entregarles actualizaciones de firmas y parches mientras se restringe con severidad lo que pueden hacer; sin ella, la organización podría tener que quitarles todo acceso a la red y aplicar las actualizaciones a mano (sección 4.3.4). Cobertura parcial: habla de redes de remediación y no de un canal de gestión del agente (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · Se puede configurar las tecnologías de seguridad para que realicen automáticamente algunas acciones de contención, como pasar un endpoint comprometido a una red de remediación aislada (RS.MI-01, consideración C1). Cobertura parcial: es una consideración, no una exigencia (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4(2): incluir los tipos de reconfiguración dinámica que defina la organización para los componentes que defina como parte de la capacidad de respuesta a incidentes. Cobertura parcial: no dice que el aislamiento deba conservar un canal de gestión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: implementar una capacidad de manejo de incidentes que incluya contención, erradicación y recuperación. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros de auditoría deben contener qué ocurrió, cuándo, dónde, su origen, su resultado y la identidad de los sujetos u objetos asociados. Cobertura parcial: dice qué debe contener un registro, no qué excluir; excluir credenciales y tokens es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Telemetría con identidad de agente | `agente autenticado` | Consola y SOC | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-3: identificar y autenticar de forma única los dispositivos definidos antes de establecer una conexión. Cobertura parcial: no habla de agentes de detección; que cada evento lleve la identidad autenticada del agente es la lectura del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-4: monitorear el sistema para detectar ataques e indicios de ataque. Cobertura parcial: no dice cómo se protege la autenticidad de la telemetría (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Frescura de la evidencia antes de aislar | `15 minutos como máximo` | Consola y SOC | [NIST SP 800-83 Rev. 1](https://csrc.nist.gov/pubs/sp/800/83/r1/final) · Los datos forenses ya recolectados pueden ser la forma más eficaz de identificar hosts infectados, pero la información de los eventos puede quedar desactualizada con rapidez, de modo que hosts no infectados se contengan sin necesidad y hosts infectados eludan la contención (sección 4.2.2.1). Cobertura parcial: no fija un plazo; los 15 minutos son del laboratorio (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Alcance del aislamiento limitado al host del caso | `un host por autorización` | Consola y SOC | [NIST SP 800-83 Rev. 1](https://csrc.nist.gov/pubs/sp/800/83/r1/final) · El paso de contención más drástico es cortar a propósito la conectividad que hace falta a hosts no infectados, lo que puede dejar sin red a grupos de hosts; se acepta solo cuando la actividad del malware ya causa interrupciones graves o ataca a otras organizaciones, y la pérdida de conectividad casi siempre afecta muchas funciones (sección 4.3.4). Cobertura parcial: no habla de la autorización por host (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: implementar una capacidad de manejo de incidentes que incluya contención. Cobertura parcial: no habla del alcance de una orden de aislamiento (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Aprobador distinto del solicitante | `distinto` | Consola y SOC | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: identificar y documentar los deberes de las personas que requieren separación y definir las autorizaciones de acceso que la apoyen. Cobertura parcial: no dice que quien pide una acción no pueda aprobarla (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-83 Rev. 1](https://csrc.nist.gov/pubs/sp/800/83/r1/final) · Las organizaciones deberían tener políticas que digan con claridad quién tiene autoridad para tomar las decisiones de contención importantes (sección 4.3.5). Cobertura parcial: no habla de que el aprobador sea otra persona (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Aprobación de un solo uso y con vencimiento | `un solo uso, 30 minutos` | Consola y SOC | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: implementar una capacidad de manejo de incidentes que incluya contención. Cobertura parcial: no habla de la vigencia ni del uso único de una aprobación (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Orden de aislamiento firmada y ligada al caso | `firmada, con equipo y caso` | Endpoint administrado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-9: identificar y autenticar de forma única los servicios definidos antes de establecer comunicaciones con dispositivos, usuarios u otros servicios o aplicaciones. Cobertura parcial: habla de autenticar servicios en general y no de firmar órdenes de aislamiento (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-3: identificar y autenticar de forma única los dispositivos definidos antes de establecer una conexión. Cobertura parcial: no habla del sentido consola a agente (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Duración y reversión del aislamiento | `vence a las 24 horas salvo renovación` | Consola y SOC | [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · Entre los factores para elegir las acciones de contención está la duración de la medida: una solución de emergencia que debe quitarse en horas, una temporal que se quita en dos semanas o una permanente (RS.MI, nota N1). Cobertura parcial: no fija una duración (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-83 Rev. 1](https://csrc.nist.gov/pubs/sp/800/83/r1/final) · Los equipos de respuesta deberían procurar mantener las medidas de contención hasta que el número estimado de hosts infectados y vulnerables sea suficientemente bajo, y la gerencia es quien debe decidir cuándo quitarlas según las recomendaciones del equipo (sección 4.5); la pérdida amplia de conectividad normalmente debe restablecerse lo antes posible (sección 4.3.4). Cobertura parcial: habla de medidas amplias como suspender servicios o conectividad y no de una orden por equipo; el vencimiento con revisión es la decisión del patrón (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Evidencia preservada al aislar | `aislar la red sin apagar ni borrar` | Endpoint administrado | [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · El resultado esperado es que los datos del incidente y sus metadatos se recolecten y que se preserven su integridad y su procedencia; la recomendación R1 es recolectar y conservar la evidencia según los procedimientos de preservación de evidencia y las políticas de retención de la organización (RS.AN-07). Cobertura parcial: no habla de aislar sin apagar (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-83 Rev. 1](https://csrc.nist.gov/pubs/sp/800/83/r1/final) · Detener la propagación del malware no necesariamente evita más daño al host; el malware puede seguir exfiltrando datos, reemplazar archivos del sistema o causar otros daños, y algunos casos se diseñan para dañar más cuando se pierde la conectividad (sección 4.3). Cobertura parcial: no dice que aislar deba hacerse sin apagar el equipo; es la decisión del patrón para conservar evidencia volátil (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Respuesta mínima al origen | `solo identificador, decisión y código de motivo` | Consola y SOC | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para las acciones correctivas sin revelar información que pueda explotarse, y mostrarlos solo al personal definido. Cobertura parcial: no habla de consolas de EDR; el canal de respuesta es una decisión de diseño (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
| Campos del evento de decisión | `nueve campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros de auditoría deben contener qué ocurrió, cuándo, dónde, su origen, su resultado y la identidad de los sujetos u objetos asociados. Cobertura parcial: no fija una lista de campos para este patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría con el contenido de AU-3 para los tipos de evento definidos. Cobertura parcial: no dice qué decisiones de aislamiento se auditan (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V14 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; no se leyó la página de csrc.nist.gov de SP 800-53. De las otras dos publicaciones, la página de csrc.nist.gov solo trae el resumen y la ficha; el texto completo se leyó en el PDF que cada página enlaza, alojado en nvlpubs.nist.gov. Ese host no figura en `sources.json` (registra el prefijo `https://csrc.nist.gov/`), así que cada cláusula dice dónde se leyó y los enlaces apuntan a csrc.nist.gov. Se leyeron: NIST SP 800-83 Rev. 1 (julio de 2013, guía para equipos de escritorio y portátiles; el patrón no se limita a esos equipos), las secciones 4.2.2.1, 4.3 a 4.5 y el resumen ejecutivo; y NIST SP 800-61 Rev. 3 (abril de 2025, que reemplaza a la Rev. 2), las filas RS.AN-07, RS.MI y RS.MI-01 del perfil de respuesta. SP 800-83 trata el malware y la contención en general: **no habla de agentes EDR, de la salud de un sensor ni de órdenes firmadas**; esos mecanismos son del patrón y están marcados como hipótesis. Donde la fuente dice «should» o «must», la cláusula lo conserva («debería», «debe»). Los parámetros con valor numérico o con un mecanismo propio del patrón llevan la etiqueta «hipótesis» aunque la cláusula respalde la parte cualitativa.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Salud del sensor monitoreada | **Hipótesis (valor).** SI-4 y SI-4(2) piden monitorear y analizar casi en tiempo real; ninguna fuente leída habla de qué hacer cuando un sensor se silencia. Los 15 minutos son del laboratorio |
| Aprobación según impacto | **Parcial.** SP 800-83 (4.3) admite no aislar hosts críticos si el daño de que dejen de funcionar es mayor, y (4.3.5) pide políticas que digan quién decide; no define niveles de impacto ni qué aprobación exige cada uno. IR-4 no habla de aprobaciones |
| Canal de gestión preservado | **Parcial.** SP 800-83 (4.3.4) y SP 800-61 Rev. 3 (RS.MI-01, C1) respaldan mover un equipo a una red de remediación en lugar de quitarle toda la red; IR-4(2) cubre la reconfiguración dinámica. Ninguna dice que el canal de gestión deba conservarse siempre |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe contener un registro, no qué excluir |
| Telemetría con identidad de agente | **Parcial.** IA-3 identifica y autentica dispositivos antes de una conexión; que cada evento lleve la identidad autenticada del agente es la lectura del patrón |
| Frescura de la evidencia antes de aislar | **Hipótesis (valor).** SP 800-83 (4.2.2.1) advierte que la información de los eventos queda desactualizada con rapidez y puede causar contención innecesaria; los 15 minutos son del laboratorio |
| Alcance del aislamiento limitado al host del caso | **Hipótesis.** SP 800-83 (4.3.4) describe cortar la conectividad de hosts no infectados como el paso más drástico y de uso breve; limitar cada autorización a un host es criterio del patrón |
| Aprobador distinto del solicitante | **Hipótesis.** AC-5 pide identificar y documentar los deberes que requieren separación y SP 800-83 (4.3.5) que haya claridad sobre quién decide; ninguna dice que quien pide no pueda aprobar |
| Aprobación de un solo uso y con vencimiento | **Hipótesis (valor).** IR-4 no habla de la vigencia de una aprobación; el uso único y los 30 minutos son del laboratorio |
| Orden de aislamiento firmada y ligada al caso | **Hipótesis.** IA-9 e IA-3 hablan de autenticar servicios y dispositivos; firmar la orden y ligarla al equipo y al caso es criterio del patrón |
| Duración y reversión del aislamiento | **Hipótesis (valor).** SP 800-61 Rev. 3 (RS.MI, N1) menciona la duración de la medida como un factor, y SP 800-83 (4.3.4 y 4.5) pide restablecer la conectividad amplia lo antes posible y que la gerencia decida cuándo quitar la contención; las 24 horas y la marca de revisión son del laboratorio |
| Evidencia preservada al aislar | **Hipótesis.** SP 800-61 Rev. 3 (RS.AN-07) pide preservar la integridad y procedencia de los datos del incidente; SP 800-83 (4.3) advierte que cortar la red no detiene todo el daño. «Aislar la red sin apagar» es la decisión del patrón |
| Respuesta mínima al origen | **Hipótesis.** SI-11 pide mensajes sin información explotable, pero no habla de consolas de EDR |
| Campos del evento de decisión | **Hipótesis (valor).** AU-3 y AU-12 dicen qué debe contener un registro y que se genere; los nueve campos son criterio |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Salud del sensor monitoreada | `monitoreada, silencio máximo de 15 minutos` | alertar cuando un sensor no reporta dentro del intervalo definido; el silencio es una alerta de cobertura, no ausencia de problemas | Un equipo sin protección pasa por protegido. | Intervalos muy cortos generan alertas por redes inestables. | V01 |
| Aprobación según impacto | `según el activo` | los equipos críticos exigen aprobación previa; los de bajo impacto permiten aislamiento inmediato | Se aísla un servicio crítico por error. | Exigir aprobación en todo retrasa la contención de un incidente real. | V02 |
| Canal de gestión preservado | `preservado` | el aislamiento deja siempre el canal de gestión para revertirlo y remediar | El equipo queda aislado sin forma de recuperarlo. | Mantener el canal abre una superficie mínima. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Telemetría con identidad de agente | `agente autenticado` | la consola solo acepta eventos de un agente autenticado y los atribuye a su equipo | Un atacante inyecta eventos falsos o silencia un equipo ajeno. | Rotar o revocar las identidades de los agentes añade operación. | V05 |
| Frescura de la evidencia antes de aislar | `15 minutos como máximo` | una alerta con evidencia más vieja que el plazo no justifica aislar: se revalida antes de actuar | Se aísla un equipo sano por una alerta vieja o se deja libre uno que ya cambió de estado. | Un plazo corto obliga a revalidar con frecuencia y retrasa la contención. | V06 |
| Alcance del aislamiento limitado al host del caso | `un host por autorización` | una autorización cubre el host del caso; aislar otros equipos o un lote exige una aprobación propia | Una autorización para un equipo aísla un grupo y corta funciones del negocio. | Autorizar host por host retrasa la contención de un brote extendido; para esos casos hace falta un procedimiento de excepción aprobado. | V07 |
| Aprobador distinto del solicitante | `distinto` | quien solicita el aislamiento de un equipo crítico no es quien lo aprueba | Un solo analista decide y aprueba un aislamiento de alto impacto. | Con un equipo de guardia mínimo, esperar a otra persona retrasa la respuesta. | V08 |
| Aprobación de un solo uso y con vencimiento | `un solo uso, 30 minutos` | la aprobación sirve para un caso y un host, una sola vez y dentro de un plazo; vencida o usada, se pide de nuevo | Una aprobación vieja o de otro caso se reutiliza para aislar sin que nadie la renueve. | Un plazo corto obliga a repetir la aprobación si la ventana de cambio se retrasa. | V09 |
| Orden de aislamiento firmada y ligada al caso | `firmada, con equipo y caso` | el agente aplica solo una orden firmada por la consola y ligada a su equipo y al caso; una orden sin firma válida se descarta | Un atacante en la red ordena aislar equipos o deja de aislar uno comprometido. | Gestionar las claves de firma añade operación; una clave revocada bloquea órdenes legítimas. | V10 |
| Duración y reversión del aislamiento | `vence a las 24 horas salvo renovación` | todo aislamiento tiene un vencimiento; vencido, queda marcado para revisión y renovación o reversión explícita | Un equipo queda aislado por semanas porque nadie se acuerda de revisarlo. | Un vencimiento corto obliga a renovar en incidentes largos. | V11 |
| Evidencia preservada al aislar | `aislar la red sin apagar ni borrar` | el aislamiento corta la red y no apaga, reinicia ni borra el equipo, para conservar la evidencia | Se pierde evidencia volátil y no se puede reconstruir el incidente. | Un equipo infectado y encendido puede seguir dañando datos locales mientras se espera el análisis. | V12 |
| Respuesta mínima al origen | `solo identificador, decisión y código de motivo` | el rechazo vuelve al agente o a la persona solo con el identificador de correlación, la decisión y un código de motivo; el detalle queda en el registro | La respuesta enseña a un atacante qué regla lo detuvo. | Un mensaje genérico dificulta que el SOC entienda por qué falló una orden; se compensa con códigos documentados. | V13 |
| Campos del evento de decisión | `nueve campos` | cada decisión deja un evento con marca de tiempo, correlación, sujeto, decisión, motivo, versión de política, equipo, caso y aprobador | No se puede reconstruir quién aisló qué, con qué aprobación y por qué. | Más campos, más volumen y más datos de personas en el registro; los nueve son los mínimos del laboratorio. | V14 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Consola y SOC | [Parámetros del componente](config.yaml) | [Salud del sensor monitoreada](Validacion.md#v01)<br>[Aprobación según impacto](Validacion.md#v02)<br>[Telemetría con identidad de agente](Validacion.md#v05)<br>[Frescura de la evidencia antes de aislar](Validacion.md#v06)<br>[Alcance del aislamiento limitado al host del caso](Validacion.md#v07)<br>[Aprobador distinto del solicitante](Validacion.md#v08)<br>[Aprobación de un solo uso y con vencimiento](Validacion.md#v09)<br>[Duración y reversión del aislamiento](Validacion.md#v11)<br>[Respuesta mínima al origen](Validacion.md#v13) |
| Endpoint administrado | [Parámetros del componente](config.yaml) | [Canal de gestión preservado](Validacion.md#v03)<br>[Orden de aislamiento firmada y ligada al caso](Validacion.md#v10)<br>[Evidencia preservada al aislar](Validacion.md#v12) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del evento de decisión](Validacion.md#v14) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado. El script define las verificaciones de las reglas, de parámetro a caso y de coherencia. |
| [`pruebas/test_aislamiento_simulado.py`](pruebas/test_aislamiento_simulado.py) | Escrito a mano, no generado. Levanta una consola de detección y aislamiento simulada en 127.0.0.1 que lee `config.yaml`: autentica al agente por una firma que es solo un texto, lista los sensores silenciosos (también los registrados que nunca reportaron), rechaza la evidencia vieja, limita la autorización al host del caso, exige una solicitud previa y un aprobador distinto, de un solo uso, con vencimiento y ligado al caso y al equipo, descarta la orden sin firma o firmada para otro equipo o caso, exige un caso con autorización para ese equipo, trata el equipo no registrado como de impacto alto, exige la aprobación para el impacto alto, toma el aprobador del evento de la aprobación, deja revertir solo al rol del SOC con el caso del aislamiento, rechaza apagar el equipo, conserva el canal de gestión, fija un vencimiento y deja un evento de decisión. Los equipos, agentes, firmas, personas y reloj son inventados y viven en memoria, y el «aislamiento» es un campo de un diccionario. Comprueba por HTTP el criterio de V01 a V14; cada prueba exige que las variantes defectuosas (sensor sin vigilar o con silencio sin límite, aislamiento sin aprobación, canal de gestión cortado, exclusiones del registro quitadas, telemetría sin autenticar, evidencia sin límite de edad, autorización por lote, autoaprobación, aprobación reutilizable o sin vencimiento, orden sin firma, aislamiento sin fin, apagado del equipo, respuesta con detalle y eventos con campos de menos) incumplan el criterio del caso. | Propuesto, sintético, no ejecutado. Es un modelo de comportamiento, no un EDR ni una consola. Ninguna prueba aísla, apaga, borra ni reconfigura un equipo real. |

Casos que siguen en parte manuales contra un entorno real (modo «Parcial»): detener un agente real y el reloj real (V01, V06 y V11), la clasificación real de activos críticos y el aislamiento real (V02 y V03), la autenticación y la firma reales (V05 y V10), el procedimiento real para un brote extendido (V07), la identidad real de las personas (V08), el almacén de aprobaciones (V09), la captura real de evidencia volátil y su cadena de custodia (V12) y el registro y la respuesta reales (V04, V13 y V14). No se ejecutó nada contra un entorno real.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_aislamiento_simulado.py -v   # offline, simulador en 127.0.0.1
```

## Operación y escenarios de fallo

- Consola no disponible: el agente mantiene sus protecciones locales; las órdenes de aislamiento no se emiten y el SOC usa el procedimiento de contingencia que defina el dueño.
- Aislamiento erróneo: se revierte por el canal de gestión y se revisa el proceso (V03).
- Aislamiento vencido sin revisión: queda marcado y no se levanta solo; la renovación o la reversión es una decisión explícita (V11).
- Sensor comprometido: tratar el equipo como sospechoso; la telemetría de un agente que no se autentica no se acepta (V05).
- Brote extendido: la autorización por host retrasa la contención; hace falta un procedimiento aprobado para un lote que este patrón no modela (V07).

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; NIST SP 800-83 Rev. 1 y SP 800-61 Rev. 3 con el PDF que enlaza cada página de csrc.nist.gov, alojado en nvlpubs.nist.gov (host no registrado en `sources.json`; ver «Qué respalda cada cita y qué falta»). SP 800-83 es una guía de malware para equipos de escritorio y portátiles y no trata los EDR. OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** los 15 minutos de silencio y de edad de la evidencia, los 30 minutos de la aprobación, las 24 horas de aislamiento y todos los valores de `config.yaml` son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo y no aísla ningún equipo. La «firma» del simulador es un texto, no criptografía.
- **Validar antes de actuar:** SP 800-83 (4.2) indica que, si no se puede confirmar que el incidente es malware, suele ser mejor responder como si lo fuera, porque esperar una evidencia concluyente puede aumentar el daño. El patrón pide evidencia reciente y, para impacto alto, una aprobación; para impacto bajo permite aislar de inmediato. Es un equilibrio, no la única lectura posible.
- **Aislar no es contener todo:** cortar la red no detiene el daño local ni exfiltración previa (SP 800-83, 4.3); el patrón no cubre erradicación ni recuperación.
- **Ventana de aprobación:** dentro de los 30 minutos, una aprobación válida sirve para un caso y un host, una vez; no cubre un cambio de circunstancias posterior.
- **Dependencia de otros dominios:** la identidad real de analistas y aprobadores (dominio 04), la segmentación y la red de remediación (dominio 06), la operación del SOC y el SIEM (dominio 11) y el plan de respuesta a incidentes y la custodia de evidencia (dominio 12) no se modelan aquí.
- **OSA:** ver «Estándares y fundamentos técnicos».
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Autenticar a cada agente y monitorear la salud de los sensores con un silencio máximo definido.
2. Definir qué equipos son de impacto alto y quién puede aprobar un aislamiento.
3. Limitar cada autorización al host del caso y definir el procedimiento aparte para un brote extendido.
4. Firmar las órdenes de aislamiento y ligarlas al equipo y al caso; aislar la red sin apagar el equipo.
5. Probar la reversión del aislamiento en un laboratorio y definir quién revisa un aislamiento vencido.
6. Definir la respuesta al origen y los nueve campos del evento, sin credenciales ni tokens.
7. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-5, AU-12, AU-3, IA-3, IA-9, IR-4, IR-4(2), SI-11, SI-4 y SI-4(2). Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov no se leyó.
- [NIST SP 800-83 Rev. 1](https://csrc.nist.gov/pubs/sp/800/83/r1/final): Guide to Malware Incident Prevention and Handling for Desktops and Laptops (julio de 2013). La página de csrc.nist.gov se leyó (resumen); el texto de las secciones 4.2.2.1, 4.3 a 4.5 y del resumen ejecutivo se leyó en el PDF que enlaza, alojado en nvlpubs.nist.gov (host no registrado). No se verificó si existe una revisión posterior.
- [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final): Incident Response Recommendations and Considerations for Cyber Risk Management (abril de 2025; reemplaza a la Rev. 2). La página de csrc.nist.gov no se leyó; el texto de las filas RS.AN-07, RS.MI y RS.MI-01 se leyó en el PDF alojado en nvlpubs.nist.gov (host no registrado).
- [OSA SP-036 Incident Response](../../../../osa/patterns/sp-036.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-036/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)), [SP-031 Security Monitoring and Response](../../../../osa/patterns/sp-031.md) y [SP-001 Client Module](../../../../osa/patterns/sp-001.md): no hay una tarjeta de OSA sobre aislamiento de endpoints; estas tres listan amenazas con controles NIST, sin cláusulas. Correspondencia: SP-036 T-IR-009 (destrucción de evidencia por acciones de contención prematuras; AU-09, IR-04, IR-02, AT-03) con «Evidencia preservada al aislar» (V12); SP-036 T-IR-001 (ransomware que exige contención inmediata; IR-04, SC-07, CP-10, IR-08) con «Aprobación según impacto» (V02), que admite aislar de inmediato un equipo de bajo impacto; SP-031 T-SMR-011 (movimiento lateral; SI-04, SC-07, AU-06, IR-04) con el aislamiento mismo (V03, V07) y T-SMR-008 (fatiga de alertas) con «Salud del sensor monitoreada» (V01), solo en parte; SP-031 T-SMR-007 (alteración del registro y destrucción de evidencia; AU-09, AU-05, SI-07, AU-04) con «Campos del evento de decisión» (V14) y «Datos excluidos del registro» (V04), solo en parte; SP-001 T-CM-006 (actividad no autorizada de personas internas; AU-02, AU-03, SI-04, AC-06) con «Aprobador distinto del solicitante» (V08), solo en parte. Sin correspondencia con V05, V06, V09, V10, V11 y V13.
- Los demás valores (silencio del sensor, edad de la evidencia, vigencia de la aprobación, duración del aislamiento, campos del evento) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
