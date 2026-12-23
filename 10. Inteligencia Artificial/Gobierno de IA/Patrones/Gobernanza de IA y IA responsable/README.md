# Gobernanza de IA y IA responsable

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Un sistema de IA no llega a producción sin clasificación de riesgo, evidencia y aprobación, y se vigila después. Adaptación del patrón SP-045 de Open Security Architecture (CC BY-SA 4.0).

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-23, citas de NIST SP 800-53 (catálogo OSCAL 5.2.0) y de la hoja de Logging de OWASP leídas contra su texto por un agente (ola 3, tanda 1); las cláusulas del NIST AI RMF 1.0 se leyeron en el AI RMF Knowledge Base (airc.nist.gov, fuente no registrada) y quedan como propuesta, sin contrastar con una fuente registrada; el Reglamento (UE) 2024/1689 no se pudo leer en eur-lex.europa.eu y ISO/IEC 42001 es una norma de pago: ambos siguen sin contrastar; sin revisión humana ni revisión independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Puerta de aprobación previa al despliegue, gobierno de los datos de entrenamiento, supervisión humana y monitoreo posterior de un sistema de IA |
| Fuera de alcance | Seguridad técnica del modelo (inyección de instrucciones, extracción), integración con herramientas (MCP) y evaluación jurídica de cada normativa |

## Aplicabilidad

**Úsalo cuando:** una organización pone en producción sistemas de IA que afectan decisiones sobre personas o procesos relevantes y necesita decidir quién aprueba, con qué evidencia y cómo se vigila después.

**No lo uses (o adáptalo) cuando:** el uso es de bajo impacto y personal (asistente de redacción sin datos sensibles), o ya existe un sistema de gestión de IA certificado que cubre estos puntos (adaptar en lugar de duplicar).

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un equipo entrena un modelo que prioriza solicitudes de clientes y lo despliega un viernes. Nadie evaluó el sesgo, la procedencia de los datos no está documentada y no hay quien pueda detenerlo si falla. Meses después las decisiones empiezan a discriminar a un grupo y nadie lo detecta, porque tampoco se vigila la deriva. Cuando llega la pregunta de un auditor, no existe un expediente.

**La idea.** El sistema recorre cinco etapas con una pregunta cada una: clasificar el riesgo, gobernar los datos, validar antes de salir, aprobar con evidencia y monitorear después. La aprobación es una puerta registrada, no una conversación, y siempre hay una persona que puede detener la decisión automatizada.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se solicita y se clasifica**

El dueño plantea el caso de uso; el riesgo determina los requisitos.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph NEG["Negocio<br/>&nbsp;"]
  D(["🧑‍💼 Dueño del caso de uso"])
 end
 subgraph GOB["Gobierno<br/>&nbsp;"]
  R["⚖️ Evaluación de riesgo<br/>nivel y requisitos"]
 end
 D -->|"F01 · solicitud con caso de uso"| R
 style NEG fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style GOB fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Dueño del caso de uso → Evaluación de riesgo | Solicitud | propósito, datos, impacto | 🔒 interno | Sin caso de uso no hay evaluación |

**2. Se construye el expediente**

Pruebas, evidencia y documentación según el nivel de riesgo.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph GOB["Gobierno<br/>&nbsp;"]
  R["⚖️ Evaluación de riesgo<br/>nivel y requisitos"]
  G{{"✅ Puerta de aprobación"}}
 end
 subgraph DEV["Datos y desarrollo<br/>&nbsp;"]
  T["🧪 Equipo de datos y desarrollo"]
 end
 R -->|"F02 · requisitos según el nivel"| T
 T -->|"F03 · expediente de evidencia 🔒"| G
 style GOB fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style DEV fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Evaluación de riesgo → Equipo de datos y desarrollo | Requisitos | nivel, pruebas | 🔒 interno | Más riesgo, más requisitos |
| F03 | Equipo de datos y desarrollo → Puerta de aprobación | Expediente | evidencia, pruebas | 🔒 interno | Incompleto no avanza |

**3. Se aprueba, se opera y se supervisa**

Producción se autoriza con puerta formal; la deriva activa revisión humana.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph GOB["Gobierno<br/>&nbsp;"]
  G{{"✅ Puerta de aprobación"}}
 end
 subgraph PRO["Producción<br/>&nbsp;"]
  P["🤖 Sistema de IA en producción"]
 end
 subgraph OPS["Monitoreo y supervisión<br/>&nbsp;"]
  M[("📈 Monitoreo de deriva y equidad")]
  H(["🧑‍⚖️ Revisión humana"])
 end
 subgraph REG["Registro de auditoría<br/>&nbsp;"]
  L["🗄 Registro de auditoría<br/>referencias, sin datos personales"]
 end
 G -->|"F04 · autorización de despliegue"| P
 P -.->|"F05 · métricas de deriva y equidad"| M
 M -.->|"F06 · alerta de revisión"| H
 G -.->|"F07 · aprobación y evidencia"| L
 H -.->|"F08 · suspensión registrada"| L
 style GOB fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style PRO fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 style REG fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
 linkStyle 3 stroke:#d97706,stroke-width:1.6px
 linkStyle 4 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F04 | Puerta de aprobación → Sistema de IA en producción | Autorización | versión, condiciones | ✅ integridad crítica | Solo con aprobación formal |
| F05 | Sistema de IA en producción → Monitoreo de deriva y equidad | Telemetría | métricas | 🔒 interno | Umbrales definidos |
| F06 | Monitoreo de deriva y equidad → Revisión humana | Alerta | métrica, umbral | 🔒 interno | Decide una persona |
| F07 | Puerta de aprobación → Registro de auditoría | Canal de auditoría aprobado | timestamp, system_id, risk_tier, approver_role, decision, evidence_ref, policy_version | 🔒 interno | El evento lleva referencias a la evidencia, no la evidencia; sin datos personales ni de entrenamiento; se conserva durante el período definido. |
| F08 | Revisión humana → Registro de auditoría | Canal de auditoría aprobado | timestamp, system_id, approver_role (rol de quien suspende), decision, evidence_ref, policy_version | 🔒 interno | Toda suspensión queda con quién la hizo, cuándo y sobre qué sistema. |

_Zonas: 🟧 Borde · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F08 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 actor n_D as 🧑‍💼 Dueño del caso de uso
 participant n_R as ⚖️ Evaluación de riesgo<br/>nivel y requisitos
 participant n_G as ✅ Puerta de aprobación
 participant n_T as 🧪 Equipo de datos y desarrollo
 participant n_P as 🤖 Sistema de IA en producción
 participant n_M as 📈 Monitoreo de deriva y equidad
 actor n_H as 🧑‍⚖️ Revisión humana
 participant n_L as 🗄 Registro de auditoría<br/>referencias, sin datos personales
 rect rgb(224,242,254)
 Note over n_D,n_R: 1. Se solicita y se clasifica
 n_D->>n_R: F01 · solicitud con caso de uso
 end
 rect rgb(236,253,245)
 Note over n_R,n_T: 2. Se construye el expediente
 n_R->>n_T: F02 · requisitos según el nivel
 n_T->>n_G: F03 · expediente de evidencia 🔒
 end
 rect rgb(255,244,229)
 Note over n_G,n_L: 3. Se aprueba, se opera y se supervisa
 n_G->>n_P: F04 · autorización de despliegue
 n_P-->>n_M: F05 · métricas de deriva y equidad
 n_M-->>n_H: F06 · alerta de revisión
 n_G-->>n_L: F07 · aprobación y evidencia
 n_H-->>n_L: F08 · suspensión registrada
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una petición

Un equipo quiere poner un sistema de IA en producción. El dueño lo solicita con su caso de uso; sin dueño y sin registro el sistema no avanza. La evaluación le asigna un nivel de riesgo y exige una evaluación de impacto, y según el nivel se piden los requisitos. El equipo de datos arma el expediente con la procedencia de los datos, la base de uso y la minimización si hay datos personales, y las pruebas de sesgo y de robustez; la puerta lo rechaza si falta algo o si las pruebas de sesgo son más viejas que el intervalo. Con el expediente aceptado se aprueba: una persona en riesgo bajo, dos personas distintas en riesgo alto. Sin aprobación registrada no hay despliegue. En producción la deriva se mide de forma continua; sobre el umbral, la alerta llega a una persona, que puede suspender la decisión automatizada. Aprobaciones, suspensiones y alertas quedan en un registro con siete campos mínimos, sin datos personales ni contenido de entrenamiento, durante el período de retención. Los controles de cada etapa:

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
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
  c2_2["Base de uso y minimización de datos personales"]:::ctl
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
  c4_3["Evento con los campos mínimos"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3
 end
 subgraph S5["5 · Monitorear y supervisar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Umbral de deriva"]:::ctl
  c5_2["Supervisión humana"]:::ctl
  c5_3["Registro sin datos sensibles"]:::ctl
  c5_4["Retención del registro"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c5_4 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v09" "Abrir en el repositorio" _blank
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
  g1_3["Datos personales sin base de uso"]:::amen
  g1_4["Deriva no detectada"]:::amen
  g1_5["Supervisión humana insuficiente"]:::amen
  g1_6["Evidencia que se pierde o se filtra"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6
 end
 subgraph G2["Fundamentos (NIST SP 800-53 con cláusulas leídas; AI RMF propuesto, fuente no registrada; UE e ISO sin contrastar)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST AI RMF · Govern, Map, Measure, Manage"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AU-11"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · PT-2"]:::fund
  g2_6["ISO/IEC 42001 (sin contrastar)"]:::fund
  g2_7["Reglamento (UE) 2024/1689 (sin contrastar)"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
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
|  | Base de uso y minimización de datos personales | [Validacion.md#v10](Validacion.md#v10) |
| 3 · Validar antes de salir | Pruebas de sesgo | [Validacion.md#v03](Validacion.md#v03) |
|  | Pruebas de robustez | [Validacion.md#v11](Validacion.md#v11) |
| 4 · Aprobar con evidencia | Puerta de aprobación | [Validacion.md#v04](Validacion.md#v04) |
|  | Doble aprobación en riesgo alto | [Validacion.md#v05](Validacion.md#v05) |
|  | Evento con los campos mínimos | [Validacion.md#v12](Validacion.md#v12) |
| 5 · Monitorear y supervisar | Umbral de deriva | [Validacion.md#v06](Validacion.md#v06) |
|  | Supervisión humana | [Validacion.md#v08](Validacion.md#v08) |
|  | Registro sin datos sensibles | [Validacion.md#v07](Validacion.md#v07) |
|  | Retención del registro | [Validacion.md#v09](Validacion.md#v09) |

**Riesgos cubiertos:** [Despliegue sin evaluación ni aprobación](Validacion.md#v04) · [Sesgo y datos sin procedencia](Validacion.md#v03) · [Datos personales sin base de uso](Validacion.md#v10) · [Deriva no detectada](Validacion.md#v06) · [Supervisión humana insuficiente](Validacion.md#v08) · [Evidencia que se pierde o se filtra](Validacion.md#v09)

**Fundamentos (NIST SP 800-53 con cláusulas leídas; AI RMF propuesto, fuente no registrada; UE e ISO sin contrastar):** [NIST AI RMF · Govern, Map, Measure, Manage](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PT-2](README.md#estándares-y-fundamentos-técnicos) · [ISO/IEC 42001 (sin contrastar)](README.md#estándares-y-fundamentos-técnicos) · [Reglamento (UE) 2024/1689 (sin contrastar)](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | R · Repudio | La solicitud llega sin un dueño identificable y su propósito, sus datos y su impacto no se pueden atribuir a nadie | Registro obligatorio con dueño: sin dueño no se registra el sistema | Registro obligatorio | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | Los requisitos que recibe el equipo no corresponden al nivel de riesgo evaluado: se emiten sin nivel asignado o sin evaluación de impacto | La evaluación no avanza sin nivel de riesgo ni evaluación de impacto, así que no se emiten requisitos sin un nivel asignado | Nivel de riesgo y evaluación de impacto | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F03 | T · Manipulación | Expediente alterado o incompleto | Evidencia versionada y verificada por la puerta | Procedencia de los datos; Pruebas de sesgo | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | Datos de entrenamiento o personales copiados al expediente | El expediente referencia la evidencia, no la copia | Datos excluidos del registro de auditoría | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | Datos personales entran al entrenamiento sin base de uso registrada ni minimización | Registrar la base de uso y minimizar los datos personales antes de aceptar el expediente | Base de uso y minimización de datos personales | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F03 | T · Manipulación | Un modelo frágil llega a la puerta porque el expediente no incluye pruebas de robustez | La puerta rechaza el expediente sin pruebas de robustez | Pruebas de robustez | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F04 | E · Elevación de privilegios | Despliegue sin pasar por la puerta | Puerta obligatoria y registrada | Puerta de aprobación | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | R · Repudio | Un despliegue de riesgo alto queda aprobado por una sola persona y nadie más puede dar fe de la decisión | Dos aprobadores distintos en riesgo alto, cada uno registrado | Doble aprobación en riesgo alto | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F05 | T · Manipulación | Las métricas de deriva no llegan o llegan alteradas al monitoreo y la degradación de exactitud y equidad no se detecta | Monitoreo continuo con un umbral definido sobre las métricas recibidas; la integridad de esas métricas queda como riesgo residual | Umbral de deriva | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F06 | D · Denegación de servicio | La alerta de deriva no llega a una persona con capacidad de suspender y la decisión automatizada dañina sigue en producción | La alerta va a revisión humana y esa persona puede suspender la decisión | Supervisión humana | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F07 | R · Repudio | No se puede reconstruir quién aprobó qué, con qué nivel de riesgo y con qué evidencia | Cada evento lleva los siete campos mínimos | Campos del registro de auditoría | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F07 | I · Divulgación de información | El registro copia datos personales o contenido de entrenamiento | Excluir ese contenido del registro; guardar solo referencias a la evidencia | Datos excluidos del registro de auditoría | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F07 | R · Repudio | La evidencia de una aprobación ya no existe cuando llega una auditoría | Conservar el registro durante el período de retención definido | Retención del registro | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F08 | R · Repudio | Una persona suspende una decisión automatizada y no queda quién lo hizo ni por qué | La suspensión genera un evento con los campos mínimos | Supervisión humana; Campos del registro de auditoría | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) por flujo.** Los ocho flujos tienen filas STRIDE y ninguno se declara sin análisis. F01 (solicitud), F02 (requisitos), F03 (expediente), F04 (autorización de despliegue), F05 (métricas) y F07 y F08 (eventos al registro) cruzan zonas; F03 lleva datos de entrenamiento y personales, y F04 es la acción administrativa que habilita producción. F06 (alerta al revisor) tiene ambos extremos en la zona «Monitoreo y supervisión»: se analiza porque dispara la decisión humana de suspender, una acción administrativa sobre un sistema en producción.

**Filas redactadas de nuevo.** Cinco filas heredadas del patrón base describían riesgos de proceso rotulados con una letra de STRIDE que no era la del flujo. Ahora cada una describe la amenaza del flujo al que está asignada: F01 R (solicitud sin dueño identificable, V01), F02 T (requisitos que no corresponden al nivel evaluado, V02; «se despliega sin clasificar» es la amenaza de F04 y la prueba V02 cubre la evaluación que la precede), F04 R (aprobación de una sola persona en riesgo alto, que es lo que prueba V05; el registro del aprobador es F07, V12), F05 T (métricas que no llegan o llegan alteradas, V06) y F06 D (alerta que no llega a quien puede suspender, V08). No se agregaron ni se quitaron filas.

**Filas que comparten parámetro.** «Procedencia de los datos» y «Pruebas de sesgo» respaldan la misma fila T de F03 (V03); las pruebas de robustez (V11) y la base de uso de los datos personales (V10) tienen su propia fila en F03 porque el caso que las prueba es distinto. «Datos excluidos del registro de auditoría» (V07) respalda la fila I de F03 (el expediente referencia la evidencia, no la copia) y la fila I de F07 (el registro no copia datos). «Supervisión humana» (V08) respalda F06 D y F08 R. F07 y F08 son flujos nuevos, agregados porque el registro de auditoría tenía parámetros («Datos excluidos», «Retención») pero ningún nodo ni flujo que lo representara.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Dueño del caso de uso → Evaluación de riesgo | Solicitud | propósito, datos, impacto | 🔒 interno | Sin caso de uso no hay evaluación |
| F02 | Evaluación de riesgo → Equipo de datos y desarrollo | Requisitos | nivel, pruebas | 🔒 interno | Más riesgo, más requisitos |
| F03 | Equipo de datos y desarrollo → Puerta de aprobación | Expediente | evidencia, pruebas | 🔒 interno | Incompleto no avanza |
| F04 | Puerta de aprobación → Sistema de IA en producción | Autorización | versión, condiciones | ✅ integridad crítica | Solo con aprobación formal |
| F05 | Sistema de IA en producción → Monitoreo de deriva y equidad | Telemetría | métricas | 🔒 interno | Umbrales definidos |
| F06 | Monitoreo de deriva y equidad → Revisión humana | Alerta | métrica, umbral | 🔒 interno | Decide una persona |
| F07 | Puerta de aprobación → Registro de auditoría | Canal de auditoría aprobado | timestamp, system_id, risk_tier, approver_role, decision, evidence_ref, policy_version | 🔒 interno | El evento lleva referencias a la evidencia, no la evidencia; sin datos personales ni de entrenamiento; se conserva durante el período definido. |
| F08 | Revisión humana → Registro de auditoría | Canal de auditoría aprobado | timestamp, system_id, approver_role (rol de quien suspende), decision, evidence_ref, policy_version | 🔒 interno | Toda suspensión queda con quién la hizo, cuándo y sobre qué sistema. |
<!-- /atlas:interfaces -->

Ejemplo sintético del expediente que viaja a la puerta de aprobación (los valores son ficticios):

```json
{"system_id": "ai-sys-001", "use_case": "priorizacion-solicitudes", "risk_tier": "alto", "data_provenance": "documentada", "bias_test": "2026-11-30", "approver": "<rol-redacted>"}
```

Ejemplo sintético del evento que F07 y F08 llevan al registro (sin datos personales ni contenido de entrenamiento):

```json
{"timestamp": "2030-01-01T00:00:00Z", "system_id": "ai-sys-001", "risk_tier": "alto", "approver_role": "comite-ia", "decision": "approved", "evidence_ref": "exp-ai-sys-001", "policy_version": "lab-v1"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Registro obligatorio | `dueño y caso de uso` | Evaluación de riesgo | [NIST AI RMF 1.0 · Govern 1.6](https://www.nist.gov/itl/ai-risk-management-framework) · existen mecanismos para inventariar los sistemas de IA, dotados de recursos según las prioridades de riesgo de la organización (propuesta, fuente no registrada: el texto del Core se leyó en airc.nist.gov, prefijo pendiente de aprobación del usuario; sin contrastar con una fuente registrada, y el enlace lleva a la página general del AI RMF, que no contiene la cláusula); [NIST AI RMF 1.0 · Govern 2.1](https://www.nist.gov/itl/ai-risk-management-framework) · los roles, las responsabilidades y las líneas de comunicación para mapear, medir y gestionar los riesgos de IA están documentados y son claros para las personas y los equipos. Cobertura parcial: no dice que cada sistema deba tener un dueño nombrado (propuesta, fuente no registrada: el texto del Core se leyó en airc.nist.gov, prefijo pendiente de aprobación del usuario; sin contrastar con una fuente registrada, y el enlace lleva a la página general del AI RMF, que no contiene la cláusula); [NIST AI RMF 1.0 · Map 1.1](https://www.nist.gov/itl/ai-risk-management-framework) · los propósitos previstos y los contextos de uso se entienden y se documentan (propuesta, fuente no registrada: el texto del Core se leyó en airc.nist.gov, prefijo pendiente de aprobación del usuario; sin contrastar con una fuente registrada, y el enlace lleva a la página general del AI RMF, que no contiene la cláusula) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V01 |
| Nivel de riesgo y evaluación de impacto | `obligatorios antes del despliegue` | Evaluación de riesgo | [NIST AI RMF 1.0 · Govern 1.3](https://www.nist.gov/itl/ai-risk-management-framework) · hay procesos para determinar el nivel de actividades de gestión de riesgo que hace falta según la tolerancia al riesgo de la organización (propuesta, fuente no registrada: el texto del Core se leyó en airc.nist.gov, prefijo pendiente de aprobación del usuario; sin contrastar con una fuente registrada, y el enlace lleva a la página general del AI RMF, que no contiene la cláusula); [NIST AI RMF 1.0 · Map 5.1](https://www.nist.gov/itl/ai-risk-management-framework) · se determinan la probabilidad y la magnitud de cada impacto identificado, beneficioso o dañino, según el uso previsto y los usos pasados de sistemas similares. Cobertura parcial: no define niveles de riesgo; los define la organización (propuesta, fuente no registrada: el texto del Core se leyó en airc.nist.gov, prefijo pendiente de aprobación del usuario; sin contrastar con una fuente registrada, y el enlace lleva a la página general del AI RMF, que no contiene la cláusula); [Reglamento (UE) 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/oj) · gestión de riesgo (artículo sin contrastar: eur-lex.europa.eu no devolvió contenido legible desde el entorno de redacción el 2026-12-23; la aplicabilidad depende del caso); [ISO/IEC 42001:2023](https://www.iso.org/standard/81230.html) · evaluación de impacto (cláusula sin contrastar: norma de pago, no se leyó su texto) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V02 |
| Procedencia de los datos | `documentada y revisada` | Datos y desarrollo | [NIST AI RMF 1.0 · Map 2.3](https://www.nist.gov/itl/ai-risk-management-framework) · se identifican y documentan consideraciones de integridad científica y de pruebas, entre ellas la recolección y selección de datos (disponibilidad, representatividad, idoneidad). Cobertura parcial: no pide documentar el origen y la base de uso de cada conjunto (propuesta, fuente no registrada: el texto del Core se leyó en airc.nist.gov, prefijo pendiente de aprobación del usuario; sin contrastar con una fuente registrada, y el enlace lleva a la página general del AI RMF, que no contiene la cláusula); [NIST AI RMF 1.0 · Map 4.1](https://www.nist.gov/itl/ai-risk-management-framework) · se aplican y documentan enfoques para mapear los riesgos tecnológicos y legales de los componentes, incluido el uso de datos de terceros (propuesta, fuente no registrada: el texto del Core se leyó en airc.nist.gov, prefijo pendiente de aprobación del usuario; sin contrastar con una fuente registrada, y el enlace lleva a la página general del AI RMF, que no contiene la cláusula); [Reglamento (UE) 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/oj) · gobernanza de datos (artículo sin contrastar: eur-lex.europa.eu no devolvió contenido legible desde el entorno de redacción el 2026-12-23; la aplicabilidad depende del caso) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V03 |
| Pruebas de sesgo | `antes del despliegue y cada 90 días` | Datos y desarrollo | [NIST AI RMF 1.0 · Measure 2.11](https://www.nist.gov/itl/ai-risk-management-framework) · la equidad y el sesgo, según se identificaron en la función Map, se evalúan y los resultados se documentan. Cobertura parcial: no fija una frecuencia; cada 90 días es hipótesis de laboratorio (propuesta, fuente no registrada: el texto del Core se leyó en airc.nist.gov, prefijo pendiente de aprobación del usuario; sin contrastar con una fuente registrada, y el enlace lleva a la página general del AI RMF, que no contiene la cláusula) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V03 |
| Puerta de aprobación | `obligatoria y registrada` | Puerta de aprobación | [NIST AI RMF 1.0 · Manage 1.1](https://www.nist.gov/itl/ai-risk-management-framework) · se determina si el sistema de IA cumple sus propósitos y objetivos y si su desarrollo o despliegue debe continuar (propuesta, fuente no registrada: el texto del Core se leyó en airc.nist.gov, prefijo pendiente de aprobación del usuario; sin contrastar con una fuente registrada, y el enlace lleva a la página general del AI RMF, que no contiene la cláusula); [NIST AI RMF 1.0 · Govern 2.3](https://www.nist.gov/itl/ai-risk-management-framework) · la dirección ejecutiva de la organización asume la responsabilidad de las decisiones sobre los riesgos del desarrollo y el despliegue de sistemas de IA. Cobertura parcial: no habla de una puerta con registro; que sea obligatoria y registrada es criterio del patrón (propuesta, fuente no registrada: el texto del Core se leyó en airc.nist.gov, prefijo pendiente de aprobación del usuario; sin contrastar con una fuente registrada, y el enlace lleva a la página general del AI RMF, que no contiene la cláusula) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V04 |
| Doble aprobación en riesgo alto | `activa` | Puerta de aprobación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: identificar y documentar las funciones que deben separarse y definir las autorizaciones de acceso que respalden esa separación; la guía dice que reduce el riesgo de actividad maliciosa sin colusión. Cobertura parcial: no habla de aprobar sistemas de IA ni fija dos personas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Umbral de deriva | `PSI 0,2` | Monitoreo y supervisión | [NIST AI RMF 1.0 · Measure 2.4](https://www.nist.gov/itl/ai-risk-management-framework) · el funcionamiento y el comportamiento del sistema de IA y sus componentes se monitorean cuando está en producción (propuesta, fuente no registrada: el texto del Core se leyó en airc.nist.gov, prefijo pendiente de aprobación del usuario; sin contrastar con una fuente registrada, y el enlace lleva a la página general del AI RMF, que no contiene la cláusula); [NIST AI RMF 1.0 · Measure 3.1](https://www.nist.gov/itl/ai-risk-management-framework) · hay enfoques, personal y documentación para identificar y seguir de forma regular los riesgos existentes, no previstos y emergentes. Cobertura parcial: no da una métrica ni un umbral; PSI 0,2 es una heurística de industria y hipótesis de laboratorio (propuesta, fuente no registrada: el texto del Core se leyó en airc.nist.gov, prefijo pendiente de aprobación del usuario; sin contrastar con una fuente registrada, y el enlace lleva a la página general del AI RMF, que no contiene la cláusula) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Supervisión humana | `capacidad de suspender` | Monitoreo y supervisión | [NIST AI RMF 1.0 · Map 3.5](https://www.nist.gov/itl/ai-risk-management-framework) · los procesos de supervisión humana se definen, evalúan y documentan según las políticas de la función Govern (propuesta, fuente no registrada: el texto del Core se leyó en airc.nist.gov, prefijo pendiente de aprobación del usuario; sin contrastar con una fuente registrada, y el enlace lleva a la página general del AI RMF, que no contiene la cláusula); [NIST AI RMF 1.0 · Manage 2.4](https://www.nist.gov/itl/ai-risk-management-framework) · hay mecanismos y responsabilidades asignadas para reemplazar, desconectar o desactivar los sistemas de IA que muestren un desempeño o unos resultados incoherentes con el uso previsto (propuesta, fuente no registrada: el texto del Core se leyó en airc.nist.gov, prefijo pendiente de aprobación del usuario; sin contrastar con una fuente registrada, y el enlace lleva a la página general del AI RMF, que no contiene la cláusula); [Reglamento (UE) 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/oj) · supervisión humana (artículo sin contrastar: eur-lex.europa.eu no devolvió contenido legible desde el entorno de redacción el 2026-12-23; la aplicabilidad depende del caso) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Datos excluidos del registro de auditoría | `contenido de entrenamiento y datos personales` | Registro de auditoría | [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · sección Data to exclude: por lo general no deberían registrarse directamente los datos personales sensibles ni la información comercialmente sensible, sino eliminarse, enmascararse, aplicarles hash o cifrarse. Cobertura parcial: no nombra el contenido de los conjuntos de entrenamiento; uso de la hoja sujeto a ADR-009 (contrastada con la hoja leída el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Retención del registro | `365 días` | Registro de auditoría | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-11: conservar los registros de auditoría durante un período definido por la organización para apoyar investigaciones posteriores y cumplir los requisitos de conservación. Cobertura parcial: no da un valor; 365 días es hipótesis de laboratorio (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Pruebas de robustez | `antes del despliegue` | Datos y desarrollo | [NIST AI RMF 1.0 · Measure 2.5](https://www.nist.gov/itl/ai-risk-management-framework) · se demuestra que el sistema que se va a desplegar es válido y confiable, y se documentan las limitaciones de generalización más allá de las condiciones en que se desarrolló (propuesta, fuente no registrada: el texto del Core se leyó en airc.nist.gov, prefijo pendiente de aprobación del usuario; sin contrastar con una fuente registrada, y el enlace lleva a la página general del AI RMF, que no contiene la cláusula); [NIST AI RMF 1.0 · Measure 2.6](https://www.nist.gov/itl/ai-risk-management-framework) · el sistema se evalúa de forma regular en cuanto a riesgos de seguridad y se demuestra que es seguro. Cobertura parcial: no nombra pruebas de robustez ni fija su alcance (propuesta, fuente no registrada: el texto del Core se leyó en airc.nist.gov, prefijo pendiente de aprobación del usuario; sin contrastar con una fuente registrada, y el enlace lleva a la página general del AI RMF, que no contiene la cláusula) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Base de uso y minimización de datos personales | `base registrada y datos mínimos` | Datos y desarrollo | [NIST AI RMF 1.0 · Measure 2.10](https://www.nist.gov/itl/ai-risk-management-framework) · el riesgo de privacidad del sistema de IA, según se identificó en la función Map, se examina y se documenta (propuesta, fuente no registrada: el texto del Core se leyó en airc.nist.gov, prefijo pendiente de aprobación del usuario; sin contrastar con una fuente registrada, y el enlace lleva a la página general del AI RMF, que no contiene la cláusula); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PT-2: determinar y documentar la autoridad que permite el tratamiento de datos personales y restringir el tratamiento a lo autorizado. Cobertura parcial: no habla de datos de entrenamiento ni de minimizar (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | identificada, sin contrastar con la cláusula | V10 |
| Campos del registro de auditoría | `timestamp, system_id, risk_tier, approver_role, decision, evidence_ref y policy_version` | Registro de auditoría | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros deben permitir establecer qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad asociada. Cobertura parcial: no nombra el nivel de riesgo, la referencia a la evidencia ni la versión de política (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Las referencias al NIST AI RMF 1.0 (Govern, Map, Measure y Manage) de esta tabla son propuestas con fuente no registrada: el texto del Core se leyó en `airc.nist.gov`, un prefijo que no está en `sources.json` y cuyo registro decide el usuario (ADR-006). Ninguna se marca «contrastada», el enlace lleva a la página general del AI RMF (que no contiene la cláusula) y los parámetros que descansan solo en ellas figuran como hipótesis; los que además citan SP 800-53 o la hoja de Logging quedan «identificada». Los parámetros apoyados solo en SP 800-53 o en la hoja de Logging (doble aprobación, retención, campos del registro, datos excluidos) conservan su cláusula contrastada.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Registro obligatorio | El AI RMF (Govern 1.6) pide mecanismos para inventariar los sistemas de IA y (Govern 2.1) roles y responsabilidades documentados. No dice que cada sistema deba tener un dueño nombrado ni que un sistema sin registro no pueda desplegarse; eso es criterio del patrón |
| Nivel de riesgo y evaluación de impacto | **Parcial.** Govern 1.3 pide determinar el nivel de actividades de gestión de riesgo según la tolerancia, y Map 5.1 pide determinar probabilidad y magnitud de los impactos; ninguno define niveles. El artículo del Reglamento (UE) 2024/1689 y la cláusula de ISO/IEC 42001 siguen sin contrastar (eur-lex.europa.eu no devolvió contenido; ISO es de pago) |
| Procedencia de los datos | Map 2.3 menciona la recolección y selección de datos (disponibilidad, representatividad, idoneidad) y Map 4.1 los datos de terceros; ninguno pide documentar el origen y la base de uso de cada conjunto. El artículo de gobernanza de datos de la UE sigue sin contrastar |
| Pruebas de sesgo | Measure 2.11 pide evaluar la equidad y el sesgo y documentar los resultados. No fija frecuencia: cada 90 días es hipótesis de laboratorio |
| Puerta de aprobación | Manage 1.1 pide determinar si el desarrollo o el despliegue debe continuar y Govern 2.3 que la dirección asuma esas decisiones. No habla de una puerta con registro; que sea obligatoria y registrada es criterio del patrón |
| Doble aprobación en riesgo alto | AC-5 pide identificar las funciones que deben separarse y definir las autorizaciones que respalden esa separación. No habla de sistemas de IA ni fija dos personas: los dos aprobadores distintos son criterio del patrón |
| Umbral de deriva | Measure 2.4 pide monitorear el sistema en producción y Measure 3.1 seguir de forma regular los riesgos emergentes. No da métrica ni umbral: PSI 0,2 es una heurística de la industria y hipótesis de laboratorio |
| Supervisión humana | Map 3.5 pide procesos de supervisión humana definidos y documentados y Manage 2.4 mecanismos para desactivar sistemas cuyo desempeño no coincide con el uso previsto. El artículo de supervisión humana de la UE sigue sin contrastar |
| Datos excluidos del registro de auditoría | La hoja de Logging nombra los datos personales sensibles y la información comercialmente sensible; no nombra el contenido de los conjuntos de entrenamiento. Uso de la hoja sujeto a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md) |
| Retención del registro | AU-11 pide conservar los registros durante un período que define la organización; no da un valor. 365 días es hipótesis de laboratorio |
| Pruebas de robustez | Measure 2.5 pide demostrar que el sistema es válido y confiable y documentar sus límites, y Measure 2.6 evaluar de forma regular los riesgos de seguridad. Ninguno nombra pruebas de robustez; exigirlas en el expediente es criterio del patrón |
| Base de uso y minimización de datos personales | Measure 2.10 pide examinar y documentar el riesgo de privacidad y PT-2 determinar y documentar la autoridad para tratar datos personales y restringir el tratamiento a lo autorizado. No hablan de datos de entrenamiento: minimizar es criterio del patrón |
| Campos del registro de auditoría | AU-3 pide qué, cuándo, dónde, fuente, resultado e identidad; no nombra el nivel de riesgo, la referencia a la evidencia ni la versión de política |

Los parámetros «Nivel de riesgo y evaluación de impacto», «Procedencia de los datos» y «Supervisión humana» descansan solo en cláusulas del AI RMF sin fuente registrada y en una cita sin leer (Reglamento (UE) 2024/1689 o ISO/IEC 42001), así que quedan como «hipótesis» (ADR-004, punto 1): una fuente registrada que tampoco se leyó no cuenta como respaldo. Además de ellos, quedan como hipótesis los valores numéricos (90 días, PSI 0,2, 365 días), que siguen siendo hipótesis de laboratorio.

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
| Retención del registro | `365 días` | según requisitos aplicables y riesgo (criterio a resolver por el responsable) | Se pierde la evidencia antes de una auditoría. | Retener de más amplía la exposición de datos. | V09 |
| Pruebas de robustez | `antes del despliegue` | la puerta exige pruebas de robustez en el expediente antes de aprobar | Un modelo frágil llega a producción y falla ante entradas fuera de lo visto. | Exigir un conjunto de pruebas amplio para casos de bajo impacto frena proyectos pequeños. | V11 |
| Base de uso y minimización de datos personales | `base registrada y datos mínimos` | si el entrenamiento usa datos personales, el expediente registra la base de uso y demuestra que solo se usan los datos necesarios | Datos personales sin base de uso ni minimización entran al entrenamiento. | Exigir la base de uso aun para datos anonimizados demora el expediente sin reducir el riesgo. | V10 |
| Campos del registro de auditoría | `timestamp, system_id, risk_tier, approver_role, decision, evidence_ref y policy_version` | cada aprobación, despliegue y suspensión lleva los siete campos mínimos | No se puede reconstruir quién aprobó qué ni con qué evidencia. | Más campos aumentan el volumen y la sensibilidad del registro. | V12 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Evaluación de riesgo | [Requisitos de ingreso](config.yaml) | [Sistema sin registro](Validacion.md#v01)<br>[Sin nivel de riesgo](Validacion.md#v02) |
| Datos y desarrollo | [Gobierno de datos y validación](config.yaml) | [Expediente incompleto](Validacion.md#v03)<br>[Datos personales sin base](Validacion.md#v10)<br>[Sin pruebas de robustez](Validacion.md#v11) |
| Puerta de aprobación | [Parámetros de aprobación](config.yaml) | [Despliegue sin aprobación](Validacion.md#v04)<br>[Doble aprobación en riesgo alto](Validacion.md#v05) |
| Monitoreo y supervisión | [Deriva y supervisión humana](config.yaml) | [Alerta por deriva](Validacion.md#v06)<br>[Suspensión por una persona](Validacion.md#v08) |
| Registro de auditoría | [Campos y exclusiones](config.yaml) | [Auditoría sin datos sensibles](Validacion.md#v07)<br>[Retención del registro](Validacion.md#v09)<br>[Campos del registro](Validacion.md#v12) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado. El script define 38 verificaciones (21 reglas, 13 de parámetro a caso y 4 de coherencia); se prevé que cada copia con un valor relajado, una por regla, haga fallar una regla (21 de 21). |
| [`pruebas/test_gobierno_simulado.py`](pruebas/test_gobierno_simulado.py) | Escrito a mano, no generado. Levanta un servicio de gobierno simulado en 127.0.0.1 (registro de sistemas, puerta de aprobación, despliegue, monitoreo, suspensión y registro de auditoría) que lee `config.yaml`; el expediente es un diccionario con lo que la puerta mira, el PSI lo envía la prueba y el reloj es un número de días que la prueba mueve. Comprueba por HTTP el criterio de V01 a V12; cada prueba exige que las variantes defectuosas (registro sin dueño, sin nivel de riesgo ni evaluación de impacto, sin procedencia, sin pruebas de sesgo o con un intervalo sin tope, sin puerta o sin registro de la aprobación, sin doble aprobación, umbral de deriva sin efecto, registro con datos sensibles, sin forma de suspender, retención demasiado corta o sin fin, sin base de uso o sin minimización, sin pruebas de robustez, evento sin campos) incumplan el criterio. | Propuesto, sintético, no ejecutado. El script define el conjunto conforme, que debe cumplir el criterio de cada caso, y 22 variantes defectuosas, cada una de las cuales debe incumplirlo, más la comprobación de que el servicio escucha solo en 127.0.0.1. No evalúa ningún modelo, no calcula PSI y no prueba ninguna herramienta de gestión de IA ni de registro real. |

Casos que siguen en parte manuales contra un entorno real (modo «Parcial»): el inventario real de lo que corre en producción (V01), el pipeline real de despliegue (V04), la cadena real de aprobadores (V05), las métricas reales de deriva y a quién llega la alerta (V06), el almacén real del registro y su retención (V07 y V09) y la intervención de una persona sobre un sistema real (V08). En V02, V03, V10, V11 y V12 queda manual la revisión de un expediente real y de su evidencia. No se ejecutó nada contra un entorno real.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_gobierno_simulado.py -v   # offline, servicio simulado en 127.0.0.1
```

## Operación y escenarios de fallo

- Falta el aprobador: el despliegue queda pendiente, nunca se omite la puerta (V04 y V05).
- Deriva sobre el umbral: se alerta a revisión humana; en decisiones de alto impacto, se puede suspender la decisión automatizada (V06 y V08).
- Cambio del modelo o de los datos: vuelve a la puerta de aprobación; no hay actualizaciones silenciosas. Ningún parámetro ni caso lo prueba hoy (ver «Riesgo residual y límites»).
- Pérdida de la evidencia: sin expediente, el sistema deja de considerarse aprobado; el registro conserva las referencias durante el período de retención (V09).
- Pruebas de sesgo vencidas: el expediente se rechaza hasta repetirlas (V03).

## Riesgo residual y límites

- **Alcance de la seguridad:** el patrón gobierna decisiones y evidencia; no protege al modelo de ataques técnicos (otro patrón).
- **Marcos sin contrastar:** el Reglamento (UE) 2024/1689 no se pudo leer desde el entorno (eur-lex.europa.eu devolvió una respuesta vacía el 2026-12-23) e ISO/IEC 42001 es una norma de pago. Sus citas siguen «sin contrastar» y no se afirma cumplimiento ni se publica ninguna «brecha ISO».
- **Integridad de las métricas:** el patrón fija un umbral de deriva, pero no modela que las métricas que llegan al monitoreo (F05) puedan omitirse o alterarse; el simulador recibe el PSI de la prueba.
- **Niveles de riesgo:** el AI RMF no define niveles; los define la organización. El patrón no dice qué es «riesgo alto».
- **Cambio del modelo o de los datos:** la operación dice que vuelve a la puerta, pero el patrón no tiene parámetro ni caso para ello. OSA lo lista como amenaza de versionado de modelos (T-AIG-008).
- **Transparencia hacia las personas afectadas y explicabilidad:** no se parametrizan (OSA T-AIG-010 y T-AIG-002).
- **Cifras:** 90 días, PSI 0,2 y 365 días son hipótesis de laboratorio; las cláusulas leídas piden evaluar, monitorear y conservar, no dan valores.
- **Supuestos:** existe un dueño por sistema, un responsable competente que aprueba y una forma de detener la decisión automatizada.
- **Valores:** ninguna prueba se ejecutó contra un entorno real; los casos son de revisión de proceso y de evidencia, y el servicio simulado es un modelo.
- **`Baseline.md` y `contrato.json`:** son el material original; `contrato.json` numera sus flujos y pruebas con otro criterio que `arquitectura.json` y `casos.json`. No se alinearon para no romper sus enlaces e IDs.

## Adopción

1. Inventariar los sistemas de IA en uso o en desarrollo y asignar un dueño.
2. Definir los niveles de riesgo y qué evidencia exige cada uno.
3. Crear la puerta de aprobación con registro y un responsable competente; en riesgo alto, dos personas distintas.
4. Documentar la procedencia de los datos, la base de uso y la minimización de datos personales, y la frecuencia de pruebas de sesgo y de robustez.
5. Definir qué métrica de deriva se vigila, con qué umbral y quién responde.
6. Definir el registro de auditoría: campos mínimos, exclusiones y retención.
7. Ejecutar los casos de `Validacion.md` sobre un sistema piloto y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST AI RMF 1.0](https://www.nist.gov/itl/ai-risk-management-framework): funciones Govern, Map, Measure y Manage. Propuesta, fuente no registrada: Govern 1.3, 1.6, 2.1 y 2.3; Map 1.1, 2.3, 3.5, 4.1 y 5.1; Measure 2.4, 2.5, 2.6, 2.10, 2.11 y 3.1; Manage 1.1 y 2.4 se leyeron el 2026-12-23 en el texto del Core publicado en el AI RMF Knowledge Base del NIST (`airc.nist.gov`, que no es un prefijo registrado) y no se marcan contrastadas. La página del NIST enlazada no contiene el texto de las cláusulas. Para contrastarlas hace falta que el usuario apruebe el prefijo `https://airc.nist.gov/`.
- [ISO/IEC 42001:2023](https://www.iso.org/standard/81230.html): sistema de gestión de IA. Norma de pago: no se leyó su texto, las cláusulas no se contrastaron y no se afirma conformidad.
- [Reglamento (UE) 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/oj): gestión de riesgo, gobernanza de datos y supervisión humana. No se pudo leer desde el entorno (respuesta vacía de eur-lex.europa.eu); artículos sin contrastar y aplicabilidad según cada caso.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-5, AU-3, AU-11 y PT-2. Texto y guía contrastados con el catálogo OSCAL 5.2.0.
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): «Data to exclude». Uso sujeto a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md).
- [OSA SP-045 AI Governance and Responsible AI](../../../../osa/patterns/sp-045.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-045/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)), fuente de la adaptación. La tarjeta lista amenazas con sus controles NIST, sin cláusulas. Correspondencia: T-AIG-004 (despliegue sin evaluación de impacto ni puerta de aprobación; RA-08, CM-03, AC-05) con «Puerta de aprobación» (V04), «Doble aprobación en riesgo alto» (V05; AC-05 es el control que cita el parámetro) y «Nivel de riesgo y evaluación de impacto» (V02); T-AIG-001 (sesgo de los datos de entrenamiento; SI-10, SA-11, CA-07) con «Pruebas de sesgo» (V03); T-AIG-003 (envenenamiento de datos; SI-10, SA-03, CM-02) con «Procedencia de los datos» (V03); T-AIG-005 (deriva; CA-07, SI-04, CM-04) con «Umbral de deriva» (V06); T-AIG-009 (supervisión humana insuficiente; AC-05, AT-02, PS-06) con «Supervisión humana» (V08); T-AIG-006 (datos personales sin base; PT-02, PT-04, PM-25) con «Base de uso y minimización de datos personales» (V10; PT-2 es el control que cita el parámetro); T-AIG-002 (decisiones opacas; PT-05, AU-02, AU-03) con «Campos del registro de auditoría» (V12) y T-AIG-011 (incumplimiento regulatorio; RA-08, RA-03, PM-09) con «Nivel de riesgo y evaluación de impacto» (V02). Todas en parte. Ninguna de las amenazas leídas en la tarjeta corresponde a «Registro obligatorio» (V01), «Pruebas de robustez» (V11), «Datos excluidos del registro de auditoría» (V07) ni «Retención del registro» (V09). T-AIG-008 (versionado de modelos) y T-AIG-010 (no informar del uso de IA) no tienen parámetro. Correspondencias orientativas.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Current/Target/GAP corporativos no establecidos.
