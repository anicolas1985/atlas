# Triage y escalamiento de alerta

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Una alerta pasa por enriquecimiento, clasificación, plazos y escalamiento hasta una decisión registrada; no prescribe una plataforma de SIEM o SOAR.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Recepción, enriquecimiento, clasificación, plazos de atención, escalamiento y cierre de alertas de seguridad en un SOC |
| Fuera de alcance | Detección (reglas y analítica), respuesta técnica a un incidente confirmado y comunicación de crisis |

## Aplicabilidad

**Úsalo cuando:** un SOC recibe más alertas de las que puede revisar y necesita criterios comunes de prioridad, plazos y escalamiento.

**No lo uses (o adáptalo) cuando:** el volumen es muy bajo y lo gestiona una sola persona con un registro simple, o el proceso ya está cubierto por un servicio gestionado con acuerdos de servicio propios.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Llega una alerta de inicio de sesión desde un país inusual un viernes por la tarde. El analista de turno la deja «para después» porque hay otras cincuenta; no hay un plazo ni a quién subirla. El lunes se descubre que era una cuenta de administración comprometida y que el atacante estuvo tres días dentro.

**La idea.** Cada alerta se enriquece con contexto, se clasifica por impacto y confianza y recibe un plazo de atención según su prioridad. Si el plazo vence o la prioridad es alta, escala a una persona concreta, y toda decisión (incluido «falso positivo») queda registrada con su motivo.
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
 style TRI fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style ANA fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Cola de triage → Enriquecimiento | Consulta de contexto | activo, usuario | 🔒 interno | Sin contexto sube la prioridad |
| F03 | Cola de triage → Analista | Asignación | caso, prioridad, plazo | 🔒 interno | El plazo es obligatorio |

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
 A -->|"F04 · escalamiento con evidencia"| X
 X -.->|"F05 · decisión y responsable"| L
 A -.->|"F06 · cierre con motivo"| L
 style ANA fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F04 | Analista → Escalamiento y guardia | Escalamiento | caso, evidencia | 🔒 interno | La evidencia acompaña al caso |
| F05 | Escalamiento y guardia → Registro de casos | Registro | decisión, responsable | 🔒 interno | Todo escalamiento queda trazado |
| F06 | Analista → Registro de casos | Registro | motivo de cierre | 🔒 interno | Sin motivo no se cierra |

_Zonas: 🟥 Zona no confiable · 🟩 Aplicación · 🟦 Identidad · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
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
 rect rgb(224,242,254)
 Note over n_D,n_T: 1. Llega la alerta
 n_D->>n_T: F01 · alerta
 end
 rect rgb(236,253,245)
 Note over n_T,n_A: 2. Se enriquece y se prioriza
 n_T->>n_E: F02 · contexto del activo y del usuario
 n_T->>n_A: F03 · alerta enriquecida con prioridad y plazo
 end
 rect rgb(255,244,229)
 Note over n_A,n_L: 3. Se analiza, se escala o se cierra
 n_A->>n_X: F04 · escalamiento con evidencia
 n_X-->>n_L: F05 · decisión y responsable
 n_A-->>n_L: F06 · cierre con motivo
 end
```
<!-- /atlas:secuencia -->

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
  sp1 ~~~ c1_1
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
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Escalar a una persona"]
  direction TB
  sp4[" "]:::sep
  c4_1["Escalamiento automático"]:::ctl
  c4_2["Responsable nombrado y guardia"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 subgraph S5["5 · Cerrar con motivo"]
  direction TB
  sp5[" "]:::sep
  c5_1["Motivo de cierre obligatorio"]:::ctl
  c5_2["Registro sin datos sensibles"]:::ctl
  sp5 ~~~ c5_1 ~~~ c5_2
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
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v07" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Alertas ignoradas o perdidas"]:::amen
  g1_2["Prioridad mal asignada"]:::amen
  g1_3["Plazos vencidos sin escalar"]:::amen
  g1_4["Decisiones sin registro"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (por tema, sin contrastar)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-61 · respuesta a incidentes"]:::fund
  g2_2["NIST SP 800-53 · IR-4, IR-5"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Recibir con dueño** — _¿Toda alerta queda en la cola y con un responsable?_<br>Si falla: alertas perdidas o ignoradas.
- **2 · Enriquecer** — _¿Qué activo, qué usuario y qué historial hay detrás?_<br>Si falla: se prioriza a ciegas.
- **3 · Priorizar con plazo** — _¿Cuál es el impacto, la confianza y cuánto tiempo hay?_<br>Si falla: lo crítico espera detrás de lo trivial.
- **4 · Escalar a una persona** — _¿Quién sigue si el plazo vence o la prioridad es alta?_<br>Si falla: nadie actúa a tiempo.
- **5 · Cerrar con motivo** — _¿La decisión queda registrada y mejora la detección?_<br>Si falla: no se aprende ni se audita.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Recibir con dueño | Alerta sin dueño no permitida | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Enriquecer | Enriquecimiento previo al triage | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Priorizar con plazo | Plazos por prioridad | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Escalar a una persona | Escalamiento automático | [Validacion.md#v04](Validacion.md#v04) |
|  | Responsable nombrado y guardia | [Validacion.md#v05](Validacion.md#v05) |
| 5 · Cerrar con motivo | Motivo de cierre obligatorio | [Validacion.md#v06](Validacion.md#v06) |
|  | Registro sin datos sensibles | [Validacion.md#v07](Validacion.md#v07) |

**Riesgos cubiertos:** [Alertas ignoradas o perdidas](Validacion.md#v01) · [Prioridad mal asignada](Validacion.md#v03) · [Plazos vencidos sin escalar](Validacion.md#v04) · [Decisiones sin registro](Validacion.md#v07)

**Fundamentos (por tema, sin contrastar):** [NIST SP 800-61 · respuesta a incidentes](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 · IR-4, IR-5](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | R · Repudio | Alertas perdidas o sin dueño | Toda alerta entra a la cola con dueño | Alerta sin dueño no permitida | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | T · Manipulación | Prioridad baja por falta de contexto | Enriquecimiento previo a la prioridad; falta de contexto se marca | Enriquecimiento previo al triage | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F03 | D · Denegación de servicio | Una alerta crítica espera detrás de otras de baja prioridad | Prioridad por impacto y confianza con plazo por nivel | Plazos por prioridad | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F04 | D · Denegación de servicio | El plazo vence y nadie escala | Escalamiento automático al vencer el plazo | Escalamiento automático | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | Escalamiento sin persona responsable | Responsable nombrado y guardia | Responsable nombrado y guardia | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F05 | R · Repudio | Decisiones sin registro | Registro de la decisión con responsable | Datos excluidos del registro | [V07](Validacion.md#v07) | guía manual, no ejecutado |
| F06 | R · Repudio | Cierres sin motivo que impiden mejorar la detección | Motivo obligatorio y retroalimentación | Motivo de cierre obligatorio | [V06](Validacion.md#v06) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Fuente de detección → Cola de triage | Alerta | regla, activo, hora | 🔒 dato no confiable | Es dato no confiable |
| F02 | Cola de triage → Enriquecimiento | Consulta de contexto | activo, usuario | 🔒 interno | Sin contexto sube la prioridad |
| F03 | Cola de triage → Analista | Asignación | caso, prioridad, plazo | 🔒 interno | El plazo es obligatorio |
| F04 | Analista → Escalamiento y guardia | Escalamiento | caso, evidencia | 🔒 interno | La evidencia acompaña al caso |
| F05 | Escalamiento y guardia → Registro de casos | Registro | decisión, responsable | 🔒 interno | Todo escalamiento queda trazado |
| F06 | Analista → Registro de casos | Registro | motivo de cierre | 🔒 interno | Sin motivo no se cierra |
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
| Alerta sin dueño no permitida | `toda alerta con dueño` | Cola de triage | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V01 |
| Enriquecimiento previo al triage | `obligatorio` | Cola de triage | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V02 |
| Plazos por prioridad | `P1 15 min, P2 60 min, P3 8 h, P4 24 h` | Cola de triage | [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · priorización y plazos (sin contrastar la sección) | sugerido | identificada, sin contrastar con la cláusula | V03 |
| Escalamiento automático | `al vencer el plazo` | Escalamiento | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V04 |
| Responsable nombrado y guardia | `requerido` | Escalamiento | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4 Incident Handling (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Motivo de cierre obligatorio | `requerido` | Registro de casos | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Notificación a la dirección en P1 | `activa` | Escalamiento | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Datos excluidos del registro | `credenciales y carga completa` | Registro de casos | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Alerta sin dueño no permitida | `toda alerta con dueño` | toda alerta entra a la cola y tiene un responsable asignado | Alertas que nadie atiende. | Asignar a todo exige capacidad; puede requerir agrupar alertas repetitivas. | V01 |
| Enriquecimiento previo al triage | `obligatorio` | enriquecer con criticidad del activo y rol del usuario antes de priorizar; si falta, se marca | Se priorizan alertas sin contexto. | Depende de inventarios y directorios actualizados. | V02 |
| Plazos por prioridad | `P1 15 min, P2 60 min, P3 8 h, P4 24 h` | un plazo de atención por nivel; los valores son hipótesis de laboratorio y deben alinearse con el riesgo y los acuerdos de servicio | Alertas críticas esperan demasiado. | Plazos agresivos sin capacidad se incumplen y pierden credibilidad. | V03 |
| Escalamiento automático | `al vencer el plazo` | escalar de forma automática a la siguiente persona al vencer el plazo | Un plazo vencido pasa desapercibido. | Escalamientos excesivos si los plazos están mal calibrados. | V04 |
| Responsable nombrado y guardia | `requerido` | cada escalamiento nombra a una persona y existe una guardia efectiva fuera de horario | Nadie actúa fuera de horario. | Costo de la guardia y fatiga del equipo. | V05 |
| Motivo de cierre obligatorio | `requerido` | todo cierre, incluido el falso positivo, lleva su motivo y retroalimenta a detección | El ruido de la detección nunca mejora. | Fricción al cerrar rápido; compensar con motivos predefinidos. | V06 |
| Notificación a la dirección en P1 | `activa` | los P1 se comunican a la dirección con el canal acordado | La dirección se entera tarde de un incidente grave. | Demasiados avisos desgastan el canal. | V08 |
| Datos excluidos del registro | `credenciales y carga completa` | referenciar la evidencia, no copiarla; nunca credenciales ni datos personales completos | El registro se vuelve otra copia de datos sensibles. | Menos detalle en el caso: se compensa con referencias a la evidencia. | V07 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Cola de triage | [Prioridades y plazos](config.yaml) | [Alerta sin dueño](Validacion.md#v01)<br>[Prioridad con contexto](Validacion.md#v02)<br>[Plazo por prioridad](Validacion.md#v03) |
| Escalamiento | [Guardia y escalamiento](config.yaml) | [Escalamiento por plazo](Validacion.md#v04)<br>[Responsable nombrado](Validacion.md#v05) |
| Registro de casos | [Cierre y campos](config.yaml) | [Cierre con motivo](Validacion.md#v06)<br>[Registro sin datos sensibles](Validacion.md#v07) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado: pasa; se comprobó que falla si se relaja un valor. |


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Cola saturada: se aplica la prioridad; lo de prioridad alta no espera detrás de lo de baja.
- Falta de contexto: la alerta se atiende con la información disponible y se marca; no se descarta.
- Plazo vencido sin atención: escala de forma automática a la persona siguiente.
- Fuera de horario: debe existir un responsable de guardia; sin él, el plazo no es creíble.

## Riesgo residual y límites

- **Calidad de la detección:** el triage no corrige reglas que generan demasiado ruido; hay que retroalimentar a detección.
- **Plazos:** los plazos por prioridad son hipótesis de laboratorio; deben alinearse con el riesgo y los acuerdos de servicio de la organización.
- **Alcance:** no cubre la respuesta técnica a un incidente confirmado.
- **Referencias:** las guías de respuesta a incidentes se citan por tema, sin contraste de cláusulas; ninguna prueba se ejecutó.
- **Supuestos:** hay una guardia efectiva, un registro de casos y acceso a contexto de activos y usuarios.

## Adopción

1. Definir los niveles de prioridad y los criterios de impacto y confianza.
2. Fijar plazos de atención y cadena de escalamiento por prioridad, con guardia.
3. Conectar el enriquecimiento con el inventario de activos y el directorio.
4. Registrar toda decisión con su motivo, incluidos los falsos positivos.
5. Medir el cumplimiento de plazos y el ruido por regla, y retroalimentar a detección.
6. Ejecutar los casos de `Validacion.md` en un ejercicio de mesa y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final): respuesta a incidentes (detección, análisis y priorización). Correspondencia temática, sin contrastar.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IR-4, IR-5 y SI-4. Controles contrastados con el catálogo OSCAL de NIST (Rev. 5.2.0).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
