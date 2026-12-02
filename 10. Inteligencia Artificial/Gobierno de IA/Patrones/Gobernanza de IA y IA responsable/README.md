# Gobernanza de IA y IA responsable

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Un sistema de IA no llega a producción sin clasificación de riesgo, evidencia y aprobación, y se vigila después. Adaptación del patrón SP-045 de Open Security Architecture (CC BY-SA 4.0).

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Puerta de aprobación previa al despliegue, gobierno de los datos de entrenamiento, supervisión humana y monitoreo posterior de un sistema de IA |
| Fuera de alcance | Seguridad técnica del modelo (inyección de instrucciones, extracción), integración con herramientas (MCP) y evaluación jurídica de cada normativa |

## Aplicabilidad

**Úsalo cuando:** una organización pone en producción sistemas de IA que afectan decisiones sobre personas o procesos relevantes y necesita decidir quién aprueba, con qué evidencia y cómo se vigila después.

**No lo uses (o adáptalo) cuando:** el uso es de bajo impacto y personal (asistente de redacción sin datos sensibles), o ya existe un sistema de gestión de IA certificado que cubre estos puntos (adaptar en lugar de duplicar).

## El recorrido de un sistema de IA

<!-- atlas:diagrama -->
**El problema.** Un equipo entrena un modelo que prioriza solicitudes de clientes y lo despliega un viernes. Nadie evaluó el sesgo, la procedencia de los datos no está documentada y no hay quien pueda detenerlo si falla. Meses después las decisiones empiezan a discriminar a un grupo y nadie lo detecta, porque tampoco se vigila la deriva. Cuando llega la pregunta de un auditor, no existe un expediente.

**La idea.** El sistema recorre cinco etapas con una pregunta cada una: clasificar el riesgo, gobernar los datos, validar antes de salir, aprobar con evidencia y monitorear después. La aprobación es una puerta registrada, no una conversación, y siempre hay una persona que puede detener la decisión automatizada.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Clasificar el riesgo"]
  direction TB
  sp1[" "]:::sep
  c1_1["Registro con dueño"]:::ctl
  c1_2["Nivel de riesgo y evaluación de impacto"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Gobernar los datos"]
  direction TB
  sp2[" "]:::sep
  c2_1["Procedencia documentada"]:::ctl
  c2_2["Base de consentimiento registrada"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Validar antes de salir"]
  direction TB
  sp3[" "]:::sep
  c3_1["Pruebas de sesgo"]:::ctl
  c3_2["Pruebas de robustez"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Aprobar con evidencia"]
  direction TB
  sp4[" "]:::sep
  c4_1["Puerta de aprobación"]:::ctl
  c4_2["Doble aprobación en riesgo alto"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 subgraph S5["5 · Monitorear y supervisar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Umbral de deriva"]:::ctl
  c5_2["Supervisión humana"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v08" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Despliegue sin evaluación ni aprobación"]:::amen
  g1_2["Sesgo y datos sin procedencia"]:::amen
  g1_3["Deriva no detectada"]:::amen
  g1_4["Supervisión humana insuficiente"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (por tema, sin contrastar)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST AI RMF · Govern, Map, Measure, Manage"]:::fund
  g2_2["ISO/IEC 42001"]:::fund
  g2_3["Reglamento (UE) 2024/1689"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Clasificar el riesgo** — _¿Qué impacto puede tener este sistema y quién responde por él?_<br>Si falla: no se sabe qué evidencia exigir; se despliega sin evaluación.
- **2 · Gobernar los datos** — _¿De dónde vienen los datos y hay base para usarlos?_<br>Si falla: sesgo, envenenamiento o tratamiento ilícito de datos personales.
- **3 · Validar antes de salir** — _¿Se probaron el sesgo y la robustez?_<br>Si falla: decisiones discriminatorias o frágiles llegan a producción.
- **4 · Aprobar con evidencia** — _¿Quién aprueba, con qué expediente y queda registrado?_<br>Si falla: despliegue sin puerta o sin responsable.
- **5 · Monitorear y supervisar** — _¿Se detecta la deriva y una persona puede detener la decisión?_<br>Si falla: el sistema se degrada o daña sin que nadie lo note.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Clasificar el riesgo | Registro con dueño | [Validacion.md#v01](Validacion.md#v01) |
|  | Nivel de riesgo y evaluación de impacto | [Validacion.md#v02](Validacion.md#v02) |
| 2 · Gobernar los datos | Procedencia documentada | [Validacion.md#v03](Validacion.md#v03) |
|  | Base de consentimiento registrada | [Validacion.md#v03](Validacion.md#v03) |
| 3 · Validar antes de salir | Pruebas de sesgo | [Validacion.md#v03](Validacion.md#v03) |
|  | Pruebas de robustez | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Aprobar con evidencia | Puerta de aprobación | [Validacion.md#v04](Validacion.md#v04) |
|  | Doble aprobación en riesgo alto | [Validacion.md#v05](Validacion.md#v05) |
| 5 · Monitorear y supervisar | Umbral de deriva | [Validacion.md#v06](Validacion.md#v06) |
|  | Supervisión humana | [Validacion.md#v08](Validacion.md#v08) |

**Riesgos cubiertos:** [Despliegue sin evaluación ni aprobación](Validacion.md#v04) · [Sesgo y datos sin procedencia](Validacion.md#v03) · [Deriva no detectada](Validacion.md#v06) · [Supervisión humana insuficiente](Validacion.md#v08)

**Fundamentos (por tema, sin contrastar):** [NIST AI RMF · Govern, Map, Measure, Manage](README.md#estándares-y-fundamentos-técnicos) · [ISO/IEC 42001](README.md#estándares-y-fundamentos-técnicos) · [Reglamento (UE) 2024/1689](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Arquitectura

El mismo recorrido, visto por zonas de responsabilidad. Aquí los «flujos» son traspasos de información y decisión entre equipos y sistemas.

<!-- atlas:arquitectura -->
**1. De la idea a la aprobación**

El dueño registra el caso de uso (F01); se asigna un nivel de riesgo y se fijan los requisitos (F02); el equipo reúne el expediente (F03) y la puerta decide y registra (F04).

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph NEG["Negocio<br/>&nbsp;"]
  D(["🧑‍💼 Dueño del caso de uso"])
 end
 subgraph GOB["Gobierno<br/>&nbsp;"]
  R["⚖️ Evaluación de riesgo"]
  G{{"✅ Puerta de aprobación"}}
 end
 subgraph DEV["Datos y desarrollo<br/>&nbsp;"]
  T["🧪 Equipo de datos y desarrollo"]
 end
 subgraph PRO["Producción<br/>&nbsp;"]
  P["🤖 Sistema de IA en producción"]
 end
 D -->|"F01 · solicitud con caso de uso"| R
 R -->|"F02 · requisitos según el nivel"| T
 T -->|"F03 · expediente de evidencia 🔒"| G
 G -->|"F04 · autorización de despliegue"| P
 style NEG fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style GOB fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style DEV fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style PRO fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Dueño del caso de uso → Evaluación de riesgo | Registro de caso de uso | system_id, use_case, datos previstos, responsable | 🔒 interno | Sin dueño, caso de uso y datos identificados, no se evalúa. |
| F02 | Evaluación de riesgo → Equipo de datos y desarrollo | Expediente de requisitos | risk_tier, evaluación de impacto, pruebas exigidas | 🔒 interno | El nivel de riesgo se asigna antes de desarrollar y decide la evidencia exigida. |
| F03 | Equipo de datos y desarrollo → Puerta de aprobación | Expediente de aprobación | procedencia de datos, consentimiento, pruebas de sesgo y robustez | 🔒 interno | Evidencia completa y verificable; no se aprueba con promesas. |
| F04 | Puerta de aprobación → Sistema de IA en producción | Aprobación registrada | system_id, decisión, aprobador (rol), evidencia, versión | ✅ integridad crítica | Solo se despliega con aprobación registrada; riesgo alto exige doble aprobación. |

**2. Después del despliegue**

En producción, el monitoreo mide deriva y equidad (F05) y alerta a una persona que puede suspender la decisión (F06).

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph PRO["Producción<br/>&nbsp;"]
  P["🤖 Sistema de IA en producción"]
 end
 subgraph OPS["Monitoreo y supervisión<br/>&nbsp;"]
  M[("📈 Monitoreo de deriva y equidad")]
  H(["🧑‍⚖️ Revisión humana"])
 end
 P -.->|"F05 · métricas de deriva y equidad"| M
 M -.->|"F06 · alerta de revisión"| H
 style PRO fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#d97706,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Sistema de IA en producción → Monitoreo de deriva y equidad | Métricas y eventos de modelo | system_id, drift_score, fairness_metric | 🔒 interno | Medición continua con umbral definido por el dueño. |
| F06 | Monitoreo de deriva y equidad → Revisión humana | Alerta a persona responsable | system_id, métrica, umbral superado | 🔒 interno | Una persona recibe la alerta y puede suspender la decisión automatizada. |

_Zonas: 🟧 Borde · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

```mermaid
sequenceDiagram
 participant D as Dueño del caso de uso
 participant R as Evaluación de riesgo
 participant T as Equipo de datos y desarrollo
 participant G as Puerta de aprobación
 participant P as Producción
 participant M as Monitoreo
 participant H as Revisión humana
 D->>R: F01 solicitud con caso de uso y datos
 R->>R: Asignar nivel de riesgo y evaluar impacto
 R->>T: F02 requisitos según el nivel
 T->>G: F03 expediente con procedencia, pruebas de sesgo y robustez
 alt Evidencia incompleta
 G-->>T: Rechazo, falta evidencia
 else Aprobado y registrado
 G->>P: F04 autorización de despliegue
 end
 P->>M: F05 métricas de deriva y equidad
 alt Deriva o degradación sobre el umbral
 M->>H: F06 alerta de revisión
 H-->>P: Suspender o ajustar
 end
```

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | R · Repudio | Sistemas de IA en uso sin dueño ni registro | Registro obligatorio con dueño | Registro obligatorio | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Se despliega sin clasificar el riesgo | Nivel de riesgo asignado antes del despliegue | Nivel de riesgo y evaluación de impacto | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F03 | T · Manipulación | Expediente alterado o incompleto | Evidencia versionada y verificada por la puerta | Procedencia de los datos; Pruebas de sesgo | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | Datos de entrenamiento o personales copiados al expediente | El expediente referencia la evidencia, no la copia | Datos excluidos del registro de auditoría | [V07](Validacion.md#v07) | guía manual, no ejecutado |
| F04 | E · Elevación de privilegios | Despliegue sin pasar por la puerta | Puerta obligatoria y registrada | Puerta de aprobación | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | Aprobación sin responsable identificable | Aprobador y evidencia en el registro | Doble aprobación en riesgo alto | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F05 | T · Manipulación | Deriva que degrada exactitud y equidad sin ser detectada | Monitoreo continuo con umbral | Umbral de deriva | [V06](Validacion.md#v06) | guía manual, no ejecutado |
| F06 | D · Denegación de servicio | Nadie puede detener una decisión automatizada dañina | Supervisión humana con capacidad de suspender | Supervisión humana | [V08](Validacion.md#v08) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Dueño del caso de uso → Evaluación de riesgo | Registro de caso de uso | system_id, use_case, datos previstos, responsable | 🔒 interno | Sin dueño, caso de uso y datos identificados, no se evalúa. |
| F02 | Evaluación de riesgo → Equipo de datos y desarrollo | Expediente de requisitos | risk_tier, evaluación de impacto, pruebas exigidas | 🔒 interno | El nivel de riesgo se asigna antes de desarrollar y decide la evidencia exigida. |
| F03 | Equipo de datos y desarrollo → Puerta de aprobación | Expediente de aprobación | procedencia de datos, consentimiento, pruebas de sesgo y robustez | 🔒 interno | Evidencia completa y verificable; no se aprueba con promesas. |
| F04 | Puerta de aprobación → Sistema de IA en producción | Aprobación registrada | system_id, decisión, aprobador (rol), evidencia, versión | ✅ integridad crítica | Solo se despliega con aprobación registrada; riesgo alto exige doble aprobación. |
| F05 | Sistema de IA en producción → Monitoreo de deriva y equidad | Métricas y eventos de modelo | system_id, drift_score, fairness_metric | 🔒 interno | Medición continua con umbral definido por el dueño. |
| F06 | Monitoreo de deriva y equidad → Revisión humana | Alerta a persona responsable | system_id, métrica, umbral superado | 🔒 interno | Una persona recibe la alerta y puede suspender la decisión automatizada. |
<!-- /atlas:interfaces -->

Ejemplo sintético del expediente que viaja a la puerta de aprobación (los valores son ficticios):

```json
{"system_id": "ai-sys-001", "use_case": "priorizacion-solicitudes", "risk_tier": "alto", "data_provenance": "documentada", "bias_test": "2026-11-30", "approver": "<rol-redacted>"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Registro obligatorio | `dueño y caso de uso` | Evaluación de riesgo | [NIST AI RMF 1.0](https://www.nist.gov/itl/ai-risk-management-framework) · función Govern (correspondencia temática, sin contrastar) | sugerido | identificada, sin contrastar con la cláusula | V01 |
| Nivel de riesgo y evaluación de impacto | `obligatorios antes del despliegue` | Evaluación de riesgo | [Reglamento (UE) 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/oj) · gestión de riesgo (artículo sin contrastar; la aplicabilidad depende del caso); [ISO/IEC 42001:2023](https://www.iso.org/standard/81230.html) · evaluación de impacto (cláusula sin contrastar) | sugerido | identificada, sin contrastar con la cláusula | V02 |
| Procedencia de los datos | `documentada y revisada` | Datos y desarrollo | [Reglamento (UE) 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/oj) · gobernanza de datos (artículo sin contrastar) | sugerido | identificada, sin contrastar con la cláusula | V03 |
| Pruebas de sesgo | `antes del despliegue y cada 90 días` | Datos y desarrollo | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V03 |
| Puerta de aprobación | `obligatoria y registrada` | Puerta de aprobación | [NIST AI RMF 1.0](https://www.nist.gov/itl/ai-risk-management-framework) · funciones Govern y Manage (sin contrastar) | sugerido | identificada, sin contrastar con la cláusula | V04 |
| Doble aprobación en riesgo alto | `activa` | Puerta de aprobación | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Umbral de deriva | `PSI 0,2` | Monitoreo y supervisión | [NIST AI RMF 1.0](https://www.nist.gov/itl/ai-risk-management-framework) · función Measure (sin contrastar) | sugerido | identificada, sin contrastar con la cláusula | V06 |
| Supervisión humana | `capacidad de suspender` | Monitoreo y supervisión | [Reglamento (UE) 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/oj) · supervisión humana (artículo sin contrastar) | sugerido | identificada, sin contrastar con la cláusula | V08 |
| Datos excluidos del registro de auditoría | `contenido de entrenamiento y datos personales` | Registro de auditoría | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Retención del registro | `365 días` | Registro de auditoría | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | — |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Registro obligatorio | `dueño y caso de uso` | todo sistema de IA se registra con un dueño antes de evaluarse | Sistemas sin registro operan fuera de gobierno. | Fricción para pruebas de concepto: puede exigirse un registro ligero. | V01 |
| Nivel de riesgo y evaluación de impacto | `obligatorios antes del despliegue` | asignar nivel de riesgo y evaluar impacto antes de desplegar; los niveles los define la organización | Se despliega sin conocer el impacto. | Un nivel demasiado detallado retrasa casos de bajo riesgo. | V02 |
| Procedencia de los datos | `documentada y revisada` | documentar el origen, la base de uso y los cambios de los datos de entrenamiento | Datos sesgados, envenenados o ilícitos pasan sin detectarse. | Documentar todo con el máximo detalle ralentiza los equipos. | V03 |
| Pruebas de sesgo | `antes del despliegue y cada 90 días` | previas al despliegue y periódicas; la frecuencia es criterio del dueño (hipótesis de laboratorio) | Un sesgo nuevo opera meses sin detectarse. | Pruebas muy frecuentes consumen capacidad y producen ruido. | V03 |
| Puerta de aprobación | `obligatoria y registrada` | ningún despliegue sin aprobación registrada con evidencia | Despliegues informales sin responsable. | Una puerta lenta empuja a eludirla; definir plazos. | V04 |
| Doble aprobación en riesgo alto | `activa` | los sistemas de riesgo alto requieren que aprueben dos personas independientes | Un solo actor aprueba un sistema de alto impacto. | Demora cuando faltan aprobadores. | V05 |
| Umbral de deriva | `PSI 0,2` | umbral definido por el dueño según el sistema; 0,2 es una heurística habitual de industria, no un requisito normativo (hipótesis) | La degradación se detecta tarde. | Un umbral muy bajo genera alertas constantes y se ignora. | V06 |
| Supervisión humana | `capacidad de suspender` | en decisiones de alto impacto, una persona puede intervenir y suspender | Nadie detiene una decisión automatizada dañina. | Intervención humana en cada caso elimina el beneficio de automatizar. | V08 |
| Datos excluidos del registro de auditoría | `contenido de entrenamiento y datos personales` | el registro guarda referencias a la evidencia, no los datos | El registro se vuelve otra copia de datos sensibles. | Menos detalle forense: se compensa con referencias a la evidencia. | V07 |
| Retención del registro | `365 días` | según requisitos aplicables y riesgo (criterio a resolver por el responsable) | Se pierde la evidencia antes de una auditoría. | Retener de más amplía la exposición de datos. | — |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Evaluación de riesgo | [Requisitos de ingreso](config.yaml) | [Registro con dueño](Validacion.md#v01)<br>[Nivel de riesgo asignado](Validacion.md#v02) |
| Datos y desarrollo | [Gobierno de datos y validación](config.yaml) | [Expediente completo](Validacion.md#v03) |
| Puerta de aprobación | [Parámetros de aprobación](config.yaml) | [Despliegue sin aprobación](Validacion.md#v04)<br>[Doble aprobación](Validacion.md#v05) |
| Monitoreo y supervisión | [Deriva y supervisión humana](config.yaml) | [Alerta por deriva](Validacion.md#v06)<br>[Suspensión por una persona](Validacion.md#v08) |
| Registro de auditoría | [Campos y exclusiones](config.yaml) | [Auditoría sin datos sensibles](Validacion.md#v07) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado: pasa; se comprobó que falla si se relaja un valor. |
| [`pruebas/lab/test_casos.py`](pruebas/lab/test_casos.py) | Ejecuta los casos con peticiones de [`casos.json`](casos.json) contra un endpoint de laboratorio autorizado (variables `LAB_*`). | Escrito, **no ejecutado** contra ningún entorno. |
| [`pruebas/postman/`](pruebas/postman/coleccion.postman_collection.json) | Colección de Postman generada desde `casos.json`, con entorno de ejemplo de variables **vacías**. | Escrita, **no ejecutada** contra ningún entorno real. |

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
LAB_BASE_URL=... python3 -m pytest pruebas/lab -v   # solo laboratorio autorizado
```

## Operación y escenarios de fallo

- Falta el aprobador: el despliegue queda pendiente, nunca se omite la puerta.
- Deriva sobre el umbral: se alerta a revisión humana; en decisiones de alto impacto, se puede suspender la decisión automatizada.
- Cambio del modelo o de los datos: vuelve a la puerta de aprobación; no hay actualizaciones silenciosas.
- Pérdida de la evidencia: sin expediente, el sistema deja de considerarse aprobado.

## Riesgo residual y límites

- **Alcance de la seguridad:** el patrón gobierna decisiones y evidencia; no protege al modelo de ataques técnicos (otro patrón).
- **Cifras:** los umbrales (deriva, frecuencia de pruebas, retención) son hipótesis de laboratorio sin fuente normativa; no se publica ninguna «brecha ISO» porque no hay base para calcularla.
- **Marcos:** ISO/IEC 42001, EU AI Act y NIST AI RMF se citan por tema; no hay contraste con el texto de cláusulas ni se afirma cumplimiento.
- **Supuestos:** existe un dueño por sistema, un responsable competente que aprueba y una forma de detener la decisión automatizada.
- **Valores:** ninguna prueba se ejecutó; los casos son de revisión de proceso y de evidencia.

## Adopción

1. Inventariar los sistemas de IA en uso o en desarrollo y asignar un dueño.
2. Definir los niveles de riesgo y qué evidencia exige cada uno.
3. Crear la puerta de aprobación con registro y un responsable competente.
4. Documentar la procedencia de los datos y la frecuencia de pruebas de sesgo.
5. Definir qué métrica de deriva se vigila, con qué umbral y quién responde.
6. Ejecutar los casos de `Validacion.md` sobre un sistema piloto y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST AI RMF 1.0](https://www.nist.gov/itl/ai-risk-management-framework) (funciones Govern, Map, Measure y Manage). Correspondencia temática, sin contrastar.
- [ISO/IEC 42001:2023](https://www.iso.org/standard/81230.html): sistema de gestión de IA. Cláusulas no revisadas; no se afirma conformidad.
- [Reglamento (UE) 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/oj): gestión de riesgo, gobernanza de datos y supervisión humana. Artículos no contrastados; la aplicabilidad depende de cada caso.
- [OSA SP-045](https://www.opensecurityarchitecture.org/patterns/sp-045/) (CC BY-SA 4.0), fuente de la adaptación. Licencia: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
