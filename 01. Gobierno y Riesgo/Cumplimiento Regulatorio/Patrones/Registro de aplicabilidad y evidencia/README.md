# Registro de aplicabilidad y evidencia

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Cada norma o requisito se decide si aplica, a qué, con qué justificación y con qué evidencia; no emite opinión jurídica ni afirma cumplimiento.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Registro de requisitos regulatorios y contractuales, decisión de aplicabilidad con responsable, vínculo con controles y evidencia, y revisión periódica |
| Fuera de alcance | Asesoría jurídica, interpretación de normas, certificaciones y auditorías externas |

## Aplicabilidad

**Úsalo cuando:** la organización debe responder a varias normas o contratos y necesita dejar claro qué aplica, quién lo decidió y con qué evidencia se sostiene.

**No lo uses (o adáptalo) cuando:** el requisito es único y trivial, o ya existe un sistema de gestión de cumplimiento con registro de aplicabilidad vigente (adaptar en lugar de duplicar).

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un auditor pregunta por qué una norma de protección de datos «no aplica» al servicio de reportes. Nadie recuerda quién lo decidió ni por qué; la evidencia está en tres hojas de cálculo y dos correos. La organización no puede probar que la decisión fue deliberada.

**La idea.** Cada requisito entra a un registro con una decisión de aplicabilidad firmada por un responsable competente, la justificación, el alcance, los controles que lo sostienen y la evidencia con fecha y dueño. El registro se revisa en fechas fijas y cuando cambia la norma o el negocio.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Entra un requisito nuevo o cambia uno**

La fuente externa se registra con su alcance y vigencia.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph FNT["Fuentes de requisitos<br/>&nbsp;"]
  F[/"📜 Normas, contratos y regulación"/]
 end
 subgraph REG["Registro de aplicabilidad<br/>&nbsp;"]
  R[("🗂️ Registro de requisitos")]
 end
 F -->|"F01 · nuevo requisito o cambio"| R
 style FNT fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style REG fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Normas, contratos y regulación → Registro de requisitos | Alta de requisito | fuente, alcance, vigencia | 🔒 interno | Sin fuente identificable no se registra |

**2. Un responsable decide aplicabilidad**

Se decide si aplica, con justificación, y se asignan controles y dueños.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph REG["Registro de aplicabilidad<br/>&nbsp;"]
  R[("🗂️ Registro de requisitos")]
  L[("🗄️ Registro de decisiones")]
 end
 subgraph RSP["Responsabilidad<br/>&nbsp;"]
  C{{"⚖️ Responsable competente"}}
  K(["🧑‍🔧 Controles y dueños"])
 end
 R -->|"F02 · solicitar decisión"| C
 C -->|"F03 · asignar controles y dueños"| K
 C -.->|"F06 · decisión con justificación"| L
 style REG fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style RSP fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Registro de requisitos → Responsable competente | Solicitud de decisión | requisito, contexto | 🔒 interno | Decide solo el responsable competente |
| F03 | Responsable competente → Controles y dueños | Asignación | control, dueño | 🔒 interno | Cada control tiene un dueño |
| F06 | Responsable competente → Registro de decisiones | Registro de decisión | decisión, motivo | 🔒 interno | Sin motivo no es válida |

**3. Se reúne evidencia referenciada**

Cada control apunta a evidencia con fecha y dueño; la decisión queda registrada.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph REG["Registro de aplicabilidad<br/>&nbsp;"]
  L[("🗄️ Registro de decisiones")]
 end
 subgraph RSP["Responsabilidad<br/>&nbsp;"]
  K(["🧑‍🔧 Controles y dueños"])
 end
 subgraph EVI["Evidencia<br/>&nbsp;"]
  E[("📎 Evidencia referenciada<br/>con fecha y dueño")]
 end
 K -->|"F04 · reunir evidencia con fecha y dueño 🔒"| E
 E -.->|"F05 · referencia de evidencia"| L
 style REG fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style RSP fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style EVI fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F04 | Controles y dueños → Evidencia referenciada | Carga de evidencia | referencia, fecha | 🔒 evidencia sensible | La evidencia es referenciada, no copiada |
| F05 | Evidencia referenciada → Registro de decisiones | Registro | evidencia_id | 🔒 interno | Queda trazable |

_Zonas: 🟥 Zona no confiable · 🟩 Aplicación · 🟦 Identidad · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F06 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_F as 📜 Normas, contratos y regulación
 participant n_R as 🗂️ Registro de requisitos
 participant n_L as 🗄️ Registro de decisiones
 participant n_C as ⚖️ Responsable competente
 actor n_K as 🧑‍🔧 Controles y dueños
 participant n_E as 📎 Evidencia referenciada<br/>con fecha y dueño
 rect rgb(224,242,254)
 Note over n_F,n_R: 1. Entra un requisito nuevo o cambia uno
 n_F->>n_R: F01 · nuevo requisito o cambio
 end
 rect rgb(236,253,245)
 Note over n_R,n_K: 2. Un responsable decide aplicabilidad
 n_R->>n_C: F02 · solicitar decisión
 n_C->>n_K: F03 · asignar controles y dueños
 n_C-->>n_L: F06 · decisión con justificación
 end
 rect rgb(255,244,229)
 Note over n_L,n_E: 3. Se reúne evidencia referenciada
 n_K->>n_E: F04 · reunir evidencia con fecha y dueño 🔒
 n_E-->>n_L: F05 · referencia de evidencia
 end
```
<!-- /atlas:secuencia -->

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Registrar el requisito"]
  direction TB
  sp1[" "]:::sep
  c1_1["Versión de la fuente registrada"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Decidir la aplicabilidad"]
  direction TB
  sp2[" "]:::sep
  c2_1["Decisión por responsable competente"]:::ctl
  c2_2["Justificación obligatoria"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Asignar controles"]
  direction TB
  sp3[" "]:::sep
  c3_1["Controles y dueño obligatorios"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Sostener con evidencia"]
  direction TB
  sp4[" "]:::sep
  c4_1["Vigencia de la evidencia"]:::ctl
  c4_2["Evidencia por referencia"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 subgraph S5["5 · Revisar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Revisión periódica"]:::ctl
  sp5 ~~~ c5_1
 end
 S1 --> S2 --> S3 --> S4 --> S5
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S5 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v06" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Decisiones sin responsable"]:::amen
  g1_2["Requisitos sin controles"]:::amen
  g1_3["Evidencia vencida"]:::amen
  g1_4["Decisiones que envejecen"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (por tema, sin contrastar)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["ISO/IEC 27001 · requisitos aplicables"]:::fund
  g2_2["NIST SP 800-53 · PM y CA"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Registrar el requisito** — _¿Qué norma o contrato, en qué versión?_<br>Si falla: se trabaja con versiones desactualizadas.
- **2 · Decidir la aplicabilidad** — _¿Quién decide si aplica y por qué?_<br>Si falla: decisiones que nadie puede defender.
- **3 · Asignar controles** — _¿Qué controles y qué dueño sostienen el requisito?_<br>Si falla: un requisito que aplica queda sin ejecución.
- **4 · Sostener con evidencia** — _¿Qué evidencia hay, de cuándo y de quién?_<br>Si falla: evidencia vencida presentada como vigente.
- **5 · Revisar** — _¿Cuándo se vuelve a mirar la decisión?_<br>Si falla: las decisiones envejecen sin revisión.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Registrar el requisito | Versión de la fuente registrada | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Decidir la aplicabilidad | Decisión por responsable competente | [Validacion.md#v02](Validacion.md#v02) |
|  | Justificación obligatoria | [Validacion.md#v06](Validacion.md#v06) |
| 3 · Asignar controles | Controles y dueño obligatorios | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Sostener con evidencia | Vigencia de la evidencia | [Validacion.md#v04](Validacion.md#v04) |
|  | Evidencia por referencia | [Validacion.md#v05](Validacion.md#v05) |
| 5 · Revisar | Revisión periódica | [Validacion.md#v06](Validacion.md#v06) |

**Riesgos cubiertos:** [Decisiones sin responsable](Validacion.md#v02) · [Requisitos sin controles](Validacion.md#v03) · [Evidencia vencida](Validacion.md#v04) · [Decisiones que envejecen](Validacion.md#v06)

**Fundamentos (por tema, sin contrastar):** [ISO/IEC 27001 · requisitos aplicables](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 · PM y CA](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Se trabaja con una versión desactualizada de la norma | Registrar la versión de la fuente y revisar ante cambios | Versión de la fuente registrada | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | R · Repudio | Decisiones de aplicabilidad sin responsable identificable | Decisión firmada por un responsable competente | Decisión por responsable competente | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F03 | E · Elevación de privilegios | Un requisito que aplica queda sin controles ni dueño | Asignación obligatoria al aplicar | Controles y dueño obligatorios | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F04 | T · Manipulación | Evidencia vencida o sin fecha presentada como vigente | Evidencia fechada con vigencia | Vigencia de la evidencia | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | Copias de evidencia con datos sensibles en el registro | Referencia en lugar de copia | Evidencia por referencia | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F05 | R · Repudio | Decisiones sin evidencia trazable | Referencia obligatoria en cada entrada que aplica | Evidencia por referencia | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F06 | R · Repudio | Un «no aplica» sin justificación que nadie puede defender | Justificación y fecha de revisión obligatorias | Justificación obligatoria; Revisión periódica | [V06](Validacion.md#v06) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Normas, contratos y regulación → Registro de requisitos | Alta de requisito | fuente, alcance, vigencia | 🔒 interno | Sin fuente identificable no se registra |
| F02 | Registro de requisitos → Responsable competente | Solicitud de decisión | requisito, contexto | 🔒 interno | Decide solo el responsable competente |
| F03 | Responsable competente → Controles y dueños | Asignación | control, dueño | 🔒 interno | Cada control tiene un dueño |
| F04 | Controles y dueños → Evidencia referenciada | Carga de evidencia | referencia, fecha | 🔒 evidencia sensible | La evidencia es referenciada, no copiada |
| F05 | Evidencia referenciada → Registro de decisiones | Registro | evidencia_id | 🔒 interno | Queda trazable |
| F06 | Responsable competente → Registro de decisiones | Registro de decisión | decisión, motivo | 🔒 interno | Sin motivo no es válida |
<!-- /atlas:interfaces -->

Ejemplo sintético de una entrada del registro (los valores son ficticios):

```json
{"requirement_id": "req-001", "source": "<norma-redacted>", "applies": "si", "scope": ["servicio-reportes"], "decided_by": "<rol-redacted>", "review_date": "2027-06-30", "evidence_ref": "ev-014"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Versión de la fuente registrada | `obligatoria` | Registro de requisitos | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V01 |
| Decisión por responsable competente | `obligatoria` | Decisión y justificación | [ISO/IEC 27001](https://www.iso.org/standard/27001) · requisitos legales y contractuales aplicables (cláusula sin contrastar) | sugerido | identificada, sin contrastar con la cláusula | V02 |
| Justificación obligatoria | `también en «no aplica»` | Decisión y justificación | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Controles y dueño obligatorios | `al aplicar` | Controles y evidencia | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM Program Management; CA Assessment, Authorization, and Monitoring (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Vigencia de la evidencia | `365 días` | Controles y evidencia | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V04 |
| Evidencia por referencia | `referencia, no copia` | Controles y evidencia | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Revisión periódica | `cada 180 días` | Decisión y justificación | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Escalamiento de revisiones vencidas | `activo` | Decisión y justificación | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Versión de la fuente registrada | `obligatoria` | cada requisito guarda la versión de la norma o contrato de la que viene | Se decide sobre una versión que ya cambió. | Más mantenimiento al cambiar las normas. | V01 |
| Decisión por responsable competente | `obligatoria` | la decide un responsable competente; el patrón la registra y no la sustituye | Decisiones informales que nadie respalda. | Cuello de botella si hay un solo responsable. | V02 |
| Justificación obligatoria | `también en «no aplica»` | toda decisión, incluida «no aplica», lleva justificación y alcance | Una exclusión que no se puede defender ante una auditoría. | Más carga documental. | V06 |
| Controles y dueño obligatorios | `al aplicar` | un requisito que aplica tiene controles y un dueño asignados | Requisitos que aplican pero nadie ejecuta. | Requiere un catálogo de controles y de dueños actualizado. | V03 |
| Vigencia de la evidencia | `365 días` | la evidencia tiene fecha y vigencia; el plazo lo fija el responsable según el requisito (hipótesis) | Evidencia vencida se presenta como vigente. | Renovar con frecuencia consume tiempo. | V04 |
| Evidencia por referencia | `referencia, no copia` | el registro apunta a la evidencia; no la copia | El registro se vuelve otro repositorio de datos sensibles. | Si el repositorio de origen cambia, la referencia puede romperse. | V05 |
| Revisión periódica | `cada 180 días` | revisión en fechas fijas y ante cambios de la fuente; el plazo es criterio del responsable (hipótesis) | Las decisiones envejecen sin que nadie las revise. | Revisiones muy frecuentes pierden profundidad. | V06 |
| Escalamiento de revisiones vencidas | `activo` | las revisiones vencidas se señalan y escalan | Las revisiones vencidas pasan desapercibidas. | Más avisos si los plazos están mal calibrados. | V07 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Registro de requisitos | [Campos obligatorios y versión de la fuente](config.yaml) | [Versión de la fuente](Validacion.md#v01) |
| Decisión y justificación | [Reglas de decisión](config.yaml) | [Decisión por responsable](Validacion.md#v02)<br>[Justificación y revisión](Validacion.md#v06) |
| Controles y evidencia | [Vínculo, evidencia y vigencia](config.yaml) | [Controles y dueño](Validacion.md#v03)<br>[Evidencia vigente](Validacion.md#v04)<br>[Evidencia por referencia](Validacion.md#v05) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado: pasa; se comprobó que falla si se relaja un valor. |


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Cambio de una norma: dispara una revisión de las decisiones que dependen de ella.
- Evidencia vencida: la entrada pasa a «sin evidencia vigente»; no se considera sostenida.
- Responsable ausente: la decisión queda pendiente hasta que otro responsable competente la tome.
- Revisión periódica incumplida: se señala en el registro y se escala.

## Riesgo residual y límites

- **No es asesoría jurídica:** la decisión de aplicabilidad corresponde a un responsable competente; este patrón la registra, no la sustituye.
- **Sin afirmación de cumplimiento:** que haya evidencia no significa que se cumpla; el patrón no lo declara.
- **Frecuencias:** las fechas de revisión y la vigencia de la evidencia son hipótesis de laboratorio.
- **Alcance:** no cubre auditorías externas ni certificaciones.
- **Supuestos:** existe un responsable competente por norma y una fuente confiable de las versiones vigentes de cada norma.

## Adopción

1. Inventariar las normas y contratos con obligaciones de seguridad.
2. Definir quién decide la aplicabilidad de cada una (responsable competente).
3. Crear el registro con los campos mínimos y la plantilla de justificación.
4. Vincular cada requisito que aplica con controles y evidencia, con dueño y fecha.
5. Establecer revisiones periódicas y disparadores de cambio.
6. Ejecutar los casos de `Validacion.md` sobre un conjunto piloto y guardar la evidencia.

## Estándares y fundamentos técnicos

- [ISO/IEC 27001](https://www.iso.org/standard/27001): identificación de requisitos legales y contractuales aplicables. Cláusula sin contrastar; no se afirma conformidad.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): familias PM y CA (gestión de programa y evaluación). Familias contrastadas con el catálogo OSCAL de NIST (Rev. 5.2.0).
- Normativa aplicable de cada jurisdicción: fuente primaria de cada requisito, a contrastar por el responsable competente.

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
