# Detección y aislamiento autorizado

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. El agente de detección reporta su estado y el aislamiento de un equipo exige aprobación proporcional al impacto, preservando siempre el canal de gestión.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Telemetría del agente, salud del sensor, aprobación del aislamiento y preservación del canal de gestión |
| Fuera de alcance | Respuesta completa a incidentes y análisis forense |

## Aplicabilidad

**Úsalo cuando:** los endpoints tienen agentes de detección y se necesita aislar equipos con rapidez sin que el aislamiento sea abusado o se pierda el control.

**No lo uses (o adáptalo) cuando:** los endpoints no tienen agentes.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un analista aísla por error el servidor de producción que ejecutaba la facturación: el aislamiento cortó también el canal de gestión y nadie puede revertirlo. Otro día, un sensor deja de reportar por una falla y nadie lo nota; el equipo no se ve protegido ni observado.

**La idea.** El agente envía telemetría por un canal autenticado y la consola vigila la salud de cada sensor. Aislar un equipo exige una aprobación proporcional al impacto del activo y mantiene siempre el canal de gestión para poder revertir. Un sensor silencioso es una alerta, no una ausencia de problemas.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El agente detecta y envía telemetría**

El agente EDR envía eventos con la identidad del host a la consola.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph END["Endpoint administrado<br/>&nbsp;"]
  A["👤 Agente EDR<br/>emite telemetría"]
 end
 subgraph CON["Consola y SOC<br/>&nbsp;"]
  B["🛡️ Consola y SOC<br/>salud del sensor, aprobación"]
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
| F01 | Agente EDR → Consola y SOC | Canal autenticado de telemetría | device_id, event_id, event_type, process_hash | 🔒 interno | La consola verifica identidad, frescura y salud del sensor; el SOC confirma el alcance. |
| F03 | Consola y SOC → Agente EDR | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. El SOC valida y autoriza**

El analista confirma la detección y, si corresponde, el aislamiento se autoriza.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CON["Consola y SOC<br/>&nbsp;"]
  B["🛡️ Consola y SOC<br/>salud del sensor, aprobación"]
  APR["✅ Autorización de aislamiento"]
  SOC(["🧑‍💻 Analista SOC"])
 end
 B -->|"F05 · alerta para triage"| SOC
 SOC -->|"F06 · pedir autorización de aislamiento"| APR
 style CON fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Consola y SOC → Analista SOC | Alerta | alert_id, host, evidencia | 🔒 interno | El analista valida antes de actuar |
| F06 | Analista SOC → Autorización de aislamiento | Solicitud de autorización | host, motivo | 🔒 interno | El alcance se limita al host del caso |

**3. Se aísla y se verifica**

El comando de aislamiento llega firmado, se aplica conservando el canal de gestión y se verifica.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph END["Endpoint administrado<br/>&nbsp;"]
  C[("⚙️ Endpoint administrado<br/>aislamiento con canal de gestión")]
 end
 subgraph CON["Consola y SOC<br/>&nbsp;"]
  B["🛡️ Consola y SOC<br/>salud del sensor, aprobación"]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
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
| F02 | Consola y SOC → Endpoint administrado | API de acción de la consola | device_id, action, case_id, approval_ref | 🔒 confidencial | El agente aplica el aislamiento permitido y confirma el canal de gestión; el SOC verifica el alcance. |
| F04 | Consola y SOC → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟩 Aplicación · 🟧 Borde · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_C as ⚙️ Endpoint administrado<br/>aislamiento con canal de gestión
 participant n_A as 👤 Agente EDR<br/>emite telemetría
 participant n_B as 🛡️ Consola y SOC<br/>salud del sensor, aprobación
 participant n_APR as ✅ Autorización de aislamiento
 actor n_SOC as 🧑‍💻 Analista SOC
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. El agente detecta y envía telemetría
 n_A->>n_B: F01 · telemetría del agente
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_SOC: 2. El SOC valida y autoriza
 n_B->>n_SOC: F05 · alerta para triage
 n_SOC->>n_APR: F06 · pedir autorización de aislamiento
 end
 rect rgb(255,244,229)
 Note over n_C,n_L: 3. Se aísla y se verifica
 n_B->>n_C: F02 · acción de aislamiento 🔒
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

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
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Decidir"]
  direction TB
  sp2[" "]:::sep
  c2_1["Aprobación según impacto"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Aislar sin perder el control"]
  direction TB
  sp3[" "]:::sep
  c3_1["Canal de gestión preservado"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Datos excluidos del registro"]:::ctl
  sp4 ~~~ c4_1
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v04" "Abrir en el repositorio" _blank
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
  g1_3["Se aísla un equipo crítico sin aprobación"]:::amen
  g1_4["El aislamiento corta el canal de gestión"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SI-4"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SI-4(2)"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · IR-4"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Observar** — _¿El sensor reporta?_<br>Si falla: puntos ciegos.
- **2 · Decidir** — _¿Quién aprueba?_<br>Si falla: aislamientos erróneos.
- **3 · Aislar sin perder el control** — _¿Se puede revertir?_<br>Si falla: equipo inaccesible.
- **4 · Registrar** — _¿Quién aisló qué y por qué?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Observar | Salud del sensor monitoreada | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Decidir | Aprobación según impacto | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Aislar sin perder el control | Canal de gestión preservado | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [El sensor deja de reportar y nadie lo nota](Validacion.md#v01) · [Telemetría falsa de un agente suplantado](Validacion.md#v01) · [Se aísla un equipo crítico sin aprobación](Validacion.md#v02) · [El aislamiento corta el canal de gestión](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SI-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-4(2)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-4](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | D · Denegación de servicio | El sensor deja de reportar y nadie lo nota | Monitorear la salud del sensor | Salud del sensor monitoreada | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | S · Suplantación | Telemetría falsa de un agente suplantado | Canal autenticado | Salud del sensor monitoreada | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Se aísla un equipo crítico sin aprobación | Aprobación según el impacto | Aprobación según impacto | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | El aislamiento corta el canal de gestión | Preservar el canal de gestión | Canal de gestión preservado | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Agente EDR → Consola y SOC | Canal autenticado de telemetría | device_id, event_id, event_type, process_hash | 🔒 interno | La consola verifica identidad, frescura y salud del sensor; el SOC confirma el alcance. |
| F05 | Consola y SOC → Analista SOC | Alerta | alert_id, host, evidencia | 🔒 interno | El analista valida antes de actuar |
| F06 | Analista SOC → Autorización de aislamiento | Solicitud de autorización | host, motivo | 🔒 interno | El alcance se limita al host del caso |
| F02 | Consola y SOC → Endpoint administrado | API de acción de la consola | device_id, action, case_id, approval_ref | 🔒 confidencial | El agente aplica el aislamiento permitido y confirma el canal de gestión; el SOC verifica el alcance. |
| F03 | Consola y SOC → Agente EDR | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Consola y SOC → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"device_id": "dev-01", "event_id": "EV-01", "action": "isolate", "case_id": "C-01", "approval_ref": "AP-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Salud del sensor monitoreada | `monitoreada` | Consola y SOC | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-4: System Monitoring; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-4(2): Automated Tools and Mechanisms for Real-time Analysis | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Aprobación según impacto | `según el activo` | Consola y SOC | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: Incident Handling | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Canal de gestión preservado | `preservado` | Endpoint administrado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: Incident Handling | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Salud del sensor monitoreada | `monitoreada` | alertar cuando un sensor no reporta dentro del intervalo definido | Un equipo sin protección pasa por protegido. | Intervalos muy cortos generan alertas por redes inestables. | V01 |
| Aprobación según impacto | `según el activo` | los equipos críticos exigen aprobación previa; los de bajo impacto permiten aislamiento inmediato | Se aísla un servicio crítico por error. | Exigir aprobación en todo retrasa la contención de un incidente real. | V02 |
| Canal de gestión preservado | `preservado` | el aislamiento deja siempre el canal de gestión para revertirlo | El equipo queda aislado sin forma de recuperarlo. | Mantener el canal abre una superficie mínima. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Consola y SOC | [Parámetros del componente](config.yaml) | [Salud del sensor monitoreada](Validacion.md#v01)<br>[Aprobación según impacto](Validacion.md#v02) |
| Endpoint administrado | [Parámetros del componente](config.yaml) | [Canal de gestión preservado](Validacion.md#v03) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado: pasa; se comprobó que falla si se relaja un valor. |


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Consola no disponible: el agente mantiene sus protecciones locales.
- Aislamiento erróneo: se revierte y se revisa el proceso.
- Sensor comprometido: tratar el equipo como sospechoso.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Monitorear la salud de los sensores.
2. Definir aprobaciones por impacto.
3. Probar la reversión del aislamiento.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-4: System Monitoring. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-4(2): Automated Tools and Mechanisms for Real-time Analysis. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IR-4: Incident Handling. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
