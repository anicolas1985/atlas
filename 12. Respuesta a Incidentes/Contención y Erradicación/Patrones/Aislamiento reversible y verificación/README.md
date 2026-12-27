# Aislamiento reversible y verificación

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. El aislamiento de un activo afectado se hace con autorización, alcance acotado y reversión definida, y se verifica que el daño cesó.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-27, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Orden autorizada, alcance por caso, reversión predefinida y verificación de que la propagación cesa y la gestión sigue disponible |
| Alcance ampliado (versión 0.2) | Orden de contención firmada, vigente y de un solo uso, alcance por incidente, acuerdo del responsable del servicio para activos críticos, aislamiento de red en lugar de apagado para no destruir evidencia volátil, canal de gestión preservado, reversión predefinida, duración y vencimiento de cada medida, retiro solo con orden expresa y verificación, verificación de la erradicación en todos los activos afectados y contención automática acotada |
| Fuera de alcance | Detección y análisis forense |
| Fuera de alcance ampliado (versión 0.2) | Las herramientas reales de aislamiento, de detección y respuesta y de red; el aislamiento de red real y la red de remediación (dominio 06); el aislamiento y la respuesta en endpoints (dominio 05); la deshabilitación de cuentas y la identidad del coordinador (dominio 04); las herramientas de orquestación y respuesta automática del SOC (dominio 11); la recuperación de los servicios afectados y la resiliencia ante ransomware (dominio 13); la captura y custodia de la evidencia (patrones Cadena de custodia con hash y acceso registrado y Adquisición y análisis de copia verificada); la declaración y la coordinación del incidente |

## Aplicabilidad

**Úsalo cuando:** hay que detener la propagación de un incidente sin causar una interrupción mayor que el propio incidente.

**No lo uses (o adáptalo) cuando:** no hay incidentes activos ni activos aislables.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un equipo aísla de la red el servidor de bases de datos de producción creyendo que es el origen del incidente. El servicio de facturación cae. Como el aislamiento cortó también el canal de gestión, nadie puede revertirlo sin ir al centro de datos.

**La idea.** El coordinador autoriza una acción por caso, con una orden firmada y vigente y con alcance definido. El operador verifica la identidad del activo, el impacto (con el acuerdo del responsable del servicio si es crítico) y la autorización; aísla de la red en lugar de apagar, para no destruir la evidencia volátil, preservando el canal de gestión y con una reversión predefinida. Cada medida tiene su fecha de revisión. Después se verifica que la propagación cesó, el aislamiento se retira solo con una orden expresa y el incidente se declara erradicado solo cuando cada activo afectado se verificó limpio.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El coordinador autoriza la acción**

La orden indica activo, alcance y plan de reversión, va firmada y vigente, y el responsable del servicio acuerda el impacto.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORI["Coordinación del incidente<br/>&nbsp;"]
  A["👤 Coordinador de incidente<br/>autoriza la acción"]
 end
 subgraph OWN["Responsable del servicio<br/>&nbsp;"]
  OWN1["🧑💼 Responsable del servicio<br/>acuerda el impacto"]
 end
 subgraph OPE["Operador de contención<br/>&nbsp;"]
  B["🛡 Operador de contención"]
  IMP{{"📏 Evaluación de impacto y alcance"}}
 end
 A -->|"F01 · orden de contención"| B
 B -->|"F05 · evaluar impacto y alcance"| IMP
 OWN1 -.->|"F07 · acuerdo de impacto"| B
 style ORI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style OWN fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPE fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Coordinador de incidente → Operador de contención | Orden autorizada y firmada | incident_id, asset_id, action, approval_ref, rollback_ref, expires_at, signature | 🔒 interno | El operador verifica la firma, la vigencia, la identidad del activo, el impacto, el alcance y la autorización. |
| F05 | Operador de contención → Evaluación de impacto y alcance | Evaluación | activo, dependencias | 🔒 interno | Se documenta qué se interrumpe y de qué activos depende el servicio. |
| F07 | Responsable del servicio → Operador de contención | Acuerdo del responsable del servicio | asset_id, service, approver_ref, decision | 🔒 interno | El operador verifica que quien acuerda es el responsable del servicio del activo. |

**2. Se aísla y se verifica**

El operador aísla la red sin destruir la evidencia, preserva la gestión, confirma que el aislamiento es efectivo y alerta si la medida vence.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph AUZ["Automatización de contención<br/>&nbsp;"]
  AUT["🤖 Automatización de contención<br/>acciones de una lista"]
 end
 subgraph OPE["Operador de contención<br/>&nbsp;"]
  B["🛡 Operador de contención"]
 end
 subgraph ACT["Activo afectado<br/>&nbsp;"]
  C[("💻 Activo aislado<br/>con gestión preservada")]
 end
 subgraph OPS["Evidencia protegida<br/>&nbsp;"]
  L[("🗄 Registro protegido")]
  ALR["🔔 Alerta de medida vencida"]
 end
 AUT -.->|"F09 · contención automática"| B
 B -->|"F02 · aislamiento y verificación"| C
 B -.->|"F11 · medida vencida"| ALR
 B -.->|"F04 · decisión y correlación"| L
 style AUZ fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style OPE fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style ACT fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#0891b2,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
 linkStyle 3 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F09 | Automatización de contención → Operador de contención | Acción automática de una lista aprobada | alert_id, asset_id, action | 🔒 interno | El operador acepta solo acciones de la lista sobre activos no críticos y notifica al coordinador. |
| F02 | Operador de contención → Activo aislado | API de control y verificación | asset_id, isolation_state, action_id, management_channel | 🔒 interno | El equipo verifica que la propagación cesó y que el canal de gestión funciona; apagar exige evidencia preservada o una decisión registrada. |
| F11 | Operador de contención → Alerta de medida vencida | Alerta de medida vencida | medida_id, asset_id, tipo, vencida_desde | 🔒 interno | Toda medida que pasa su fecha de revisión genera una alerta una sola vez. |
| F04 | Operador de contención → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

**3. Se revierte con control**

El aislamiento se retira solo con orden expresa y verificación posterior.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORI["Coordinación del incidente<br/>&nbsp;"]
  A["👤 Coordinador de incidente<br/>autoriza la acción"]
 end
 subgraph OPE["Operador de contención<br/>&nbsp;"]
  B["🛡 Operador de contención"]
  REV[/"↩ Plan de reversión"/]
 end
 subgraph ACT["Activo afectado<br/>&nbsp;"]
  C[("💻 Activo aislado<br/>con gestión preservada")]
 end
 B -->|"F06 · registrar plan de reversión"| REV
 B -->|"F08 · retirar aislamiento"| C
 B -->|"F03 · resultado"| A
 style ORI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style OPE fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style ACT fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Operador de contención → Plan de reversión | Plan | pasos, responsable | 🔒 interno | Toda contención se puede revertir |
| F08 | Operador de contención → Activo aislado | Retiro con orden expresa y verificación | medida_id, orden_expresa, verificación | 🔒 interno | El operador retira el aislamiento solo con la orden expresa del coordinador y la verificación completa. |
| F03 | Operador de contención → Coordinador de incidente | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**4. Se erradica y se verifica**

El incidente se declara erradicado solo cuando cada activo afectado se verificó limpio y sin persistencia.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph OPE["Operador de contención<br/>&nbsp;"]
  B["🛡 Operador de contención"]
  ERA{{"🧹 Verificación de erradicación"}}
 end
 B -->|"F10 · verificar erradicación"| ERA
 style OPE fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F10 | Operador de contención → Verificación de erradicación | Verificación de erradicación | incident_id, activos_verificados, persistencia | 🔒 interno | El incidente se declara erradicado solo si cada activo afectado se verificó limpio y no queda persistencia conocida. |

_Zonas: 🟥 Zona no confiable · 🟩 Aplicación · 🟦 Identidad · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F11 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Coordinador de incidente<br/>autoriza la acción
 participant n_OWN1 as 🧑💼 Responsable del servicio<br/>acuerda el impacto
 participant n_AUT as 🤖 Automatización de contención<br/>acciones de una lista
 participant n_B as 🛡 Operador de contención
 participant n_IMP as 📏 Evaluación de impacto y alcance
 participant n_REV as ↩ Plan de reversión
 participant n_ERA as 🧹 Verificación de erradicación
 participant n_C as 💻 Activo aislado<br/>con gestión preservada
 participant n_L as 🗄 Registro protegido
 participant n_ALR as 🔔 Alerta de medida vencida
 rect rgb(224,242,254)
 Note over n_A,n_IMP: 1. El coordinador autoriza la acción
 n_A->>n_B: F01 · orden de contención
 n_B->>n_IMP: F05 · evaluar impacto y alcance
 n_OWN1-->>n_B: F07 · acuerdo de impacto
 end
 rect rgb(236,253,245)
 Note over n_AUT,n_ALR: 2. Se aísla y se verifica
 n_AUT-->>n_B: F09 · contención automática
 n_B->>n_C: F02 · aislamiento y verificación
 n_B-->>n_ALR: F11 · medida vencida
 n_B-->>n_L: F04 · decisión y correlación
 end
 rect rgb(255,244,229)
 Note over n_A,n_C: 3. Se revierte con control
 n_B->>n_REV: F06 · registrar plan de reversión
 n_B->>n_C: F08 · retirar aislamiento
 n_B->>n_A: F03 · resultado
 end
 rect rgb(245,243,255)
 Note over n_B,n_ERA: 4. Se erradica y se verifica
 n_B->>n_ERA: F10 · verificar erradicación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una contención

El coordinador emite una orden de contención firmada que nombra el incidente, el activo y la acción, con vigencia y de un solo uso (F01). El operador verifica la firma, que el activo pertenezca al incidente, que el plan de reversión exista y, si el activo es crítico, que su responsable haya aceptado el impacto (F05 y F07). Prefiere aislar de la red a apagar: apagar o cortar la energía exige haber preservado la evidencia volátil o dejar una decisión registrada de priorizar la contención. El aislamiento deja un canal de gestión separado para verificar y revertir (F02). La automatización puede ejecutar por sí sola solo acciones de una lista sobre activos no críticos y notifica (F09). Cada medida lleva su tipo y su fecha de revisión; si vence, se alerta una vez (F11). Antes de retirar el aislamiento hace falta la orden expresa del coordinador y la verificación de que la propagación cesó y de que el servicio está sano (F08). El incidente se declara erradicado solo cuando cada activo afectado se verificó limpio y no queda persistencia conocida (F10). El coordinador recibe solo la decisión y un código de motivo (F03), y el registro guarda cada decisión sin credenciales ni tokens (F04).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Autorizar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Alcance autorizado por caso"]:::ctl
  c1_2["Orden autorizada y vigente"]:::ctl
  c1_3["Impacto acordado antes de aislar"]:::ctl
  c1_4["Contención automática acotada"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3 ~~~ c1_4
 end
 subgraph S2["2 · Poder volver"]
  direction TB
  sp2[" "]:::sep
  c2_1["Reversión predefinida"]:::ctl
  c2_2["Canal de gestión preservado"]:::ctl
  c2_3["Aislar sin destruir la evidencia volátil"]:::ctl
  c2_4["Duración y vencimiento de la medida"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3 ~~~ c2_4
 end
 subgraph S3["3 · Comprobar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Salida verificada"]:::ctl
  c3_2["Retiro del aislamiento con orden expresa"]:::ctl
  c3_3["Erradicación verificada en todos los activos afectados"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c1_4 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c2_4 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Se aísla un activo fuera del alcance autorizado"]:::amen
  g1_2["Se interrumpe un servicio crítico sin acuerdo"]:::amen
  g1_3["Una orden falsa, vencida o repetida aísla activos para provocar una interrupción"]:::amen
  g1_4["La evaluación omite las dependencias del activo y se aísla algo que otro servicio necesita"]:::amen
  g1_5["Acepta el impacto alguien sin autoridad sobre el servicio"]:::amen
  g1_6["Una alerta falsa dispara una contención automática"]:::amen
  g1_7["Una contención automática desproporcionada interrumpe un servicio crítico"]:::amen
  g1_8["El aislamiento corta la gestión y no se puede revertir"]:::amen
  g1_9["Se declara contenido sin comprobarlo"]:::amen
  g1_10["El aislamiento corta el canal de gestión y nadie puede verificar ni revertir"]:::amen
  g1_11["Se apaga el activo y se destruye la evidencia volátil"]:::amen
  g1_12["Una medida de emergencia queda aplicada más allá de su plazo y degrada el servicio"]:::amen
  g1_13["Se altera o queda desactualizado el plan de reversión y revertir rompe el activo"]:::amen
  g1_14["Alguien retira un aislamiento activo sin orden y reabre un activo comprometido"]:::amen
  g1_15["Se declara erradicado un incidente que persiste en un activo afectado que no se revisó"]:::amen
  g1_16["La respuesta revela por qué falló la validación"]:::amen
  g1_17["No se puede demostrar qué decisión se tomó y por qué"]:::amen
  g1_18["El registro guarda credenciales o tokens"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14 ~~~ g1_15 ~~~ g1_16 ~~~ g1_17 ~~~ g1_18
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-61 Rev.3, SP 800-86 y RFC 3227 con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AU-9"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CP-10"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · IR-4"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · IR-4(1)"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · IR-4(3)"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · IR-5"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · SC-7(20)"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · SC-7(21)"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_15 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_16 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_17 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_18 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Autorizar** — _¿Qué activo y por qué?_<br>Si falla: aislar lo que no corresponde o interrumpir un servicio crítico.
- **2 · Poder volver** — _¿Hay reversión y se conserva la gestión y la evidencia?_<br>Si falla: interrupciones irreversibles o evidencia destruida.
- **3 · Comprobar** — _¿Cesó la propagación y se erradicó en todo activo?_<br>Si falla: declarar éxito sin verificar.
- **4 · Registrar** — _¿Quién hizo qué?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Autorizar | Alcance autorizado por caso | [Validacion.md#v01](Validacion.md#v01) |
|  | Orden autorizada y vigente | [Validacion.md#v05](Validacion.md#v05) |
|  | Impacto acordado antes de aislar | [Validacion.md#v06](Validacion.md#v06) |
|  | Contención automática acotada | [Validacion.md#v12](Validacion.md#v12) |
| 2 · Poder volver | Reversión predefinida | [Validacion.md#v02](Validacion.md#v02) |
|  | Canal de gestión preservado | [Validacion.md#v08](Validacion.md#v08) |
|  | Aislar sin destruir la evidencia volátil | [Validacion.md#v07](Validacion.md#v07) |
|  | Duración y vencimiento de la medida | [Validacion.md#v09](Validacion.md#v09) |
| 3 · Comprobar | Salida verificada | [Validacion.md#v03](Validacion.md#v03) |
|  | Retiro del aislamiento con orden expresa | [Validacion.md#v10](Validacion.md#v10) |
|  | Erradicación verificada en todos los activos afectados | [Validacion.md#v11](Validacion.md#v11) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Se aísla un activo fuera del alcance autorizado](Validacion.md#v01) · [Se interrumpe un servicio crítico sin acuerdo](Validacion.md#v06) · [Una orden falsa, vencida o repetida aísla activos para provocar una interrupción](Validacion.md#v05) · [La evaluación omite las dependencias del activo y se aísla algo que otro servicio necesita](Validacion.md#v06) · [Acepta el impacto alguien sin autoridad sobre el servicio](Validacion.md#v06) · [Una alerta falsa dispara una contención automática](Validacion.md#v12) · [Una contención automática desproporcionada interrumpe un servicio crítico](Validacion.md#v12) · [El aislamiento corta la gestión y no se puede revertir](Validacion.md#v02) · [Se declara contenido sin comprobarlo](Validacion.md#v03) · [El aislamiento corta el canal de gestión y nadie puede verificar ni revertir](Validacion.md#v08) · [Se apaga el activo y se destruye la evidencia volátil](Validacion.md#v07) · [Una medida de emergencia queda aplicada más allá de su plazo y degrada el servicio](Validacion.md#v09) · [Se altera o queda desactualizado el plan de reversión y revertir rompe el activo](Validacion.md#v02) · [Alguien retira un aislamiento activo sin orden y reabre un activo comprometido](Validacion.md#v10) · [Se declara erradicado un incidente que persiste en un activo afectado que no se revisó](Validacion.md#v11) · [La respuesta revela por qué falló la validación](Validacion.md#v04) · [No se puede demostrar qué decisión se tomó y por qué](Validacion.md#v04) · [El registro guarda credenciales o tokens](Validacion.md#v04)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-61 Rev.3, SP 800-86 y RFC 3227 con su texto):** [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-4(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-4(3)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-7(20)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-7(21)](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Se aísla un activo fuera del alcance autorizado | Alcance autorizado por caso | Alcance autorizado por caso | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | D · Denegación de servicio | Se interrumpe un servicio crítico sin acuerdo | Acuerdo del responsable del servicio antes de aislar | Impacto acordado antes de aislar | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Una orden falsa, vencida o repetida aísla activos para provocar una interrupción | Orden firmada por el coordinador, con vigencia y de un solo uso | Orden autorizada y vigente | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F05 | T · Manipulación | La evaluación omite las dependencias del activo y se aísla algo que otro servicio necesita | Evaluación de dependencias y acuerdo del responsable | Impacto acordado antes de aislar | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | Acepta el impacto alguien sin autoridad sobre el servicio | El acuerdo lo da el responsable del servicio del activo | Impacto acordado antes de aislar | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F09 | S · Suplantación | Una alerta falsa dispara una contención automática | Acciones de una lista aprobada, con notificación | Contención automática acotada | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F09 | D · Denegación de servicio | Una contención automática desproporcionada interrumpe un servicio crítico | La automatización no actúa sobre activos críticos | Contención automática acotada | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | El aislamiento corta la gestión y no se puede revertir | Reversión predefinida | Reversión predefinida | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F02 | R · Repudio | Se declara contenido sin comprobarlo | Salida solo tras verificación | Salida verificada | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | El aislamiento corta el canal de gestión y nadie puede verificar ni revertir | Canal de gestión separado que sobrevive al aislamiento | Canal de gestión preservado | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | Se apaga el activo y se destruye la evidencia volátil | Aislar de la red en lugar de apagar, o preservar la evidencia antes | Aislar sin destruir la evidencia volátil | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F11 | D · Denegación de servicio | Una medida de emergencia queda aplicada más allá de su plazo y degrada el servicio | Fecha de revisión por medida y alerta al vencer | Duración y vencimiento de la medida | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F06 | T · Manipulación | Se altera o queda desactualizado el plan de reversión y revertir rompe el activo | Plan de reversión definido y probado antes de ejecutar la acción | Reversión predefinida | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F08 | E · Elevación de privilegios | Alguien retira un aislamiento activo sin orden y reabre un activo comprometido | Retiro solo con la orden expresa del coordinador | Retiro del aislamiento con orden expresa | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F10 | T · Manipulación | Se declara erradicado un incidente que persiste en un activo afectado que no se revisó | Verificar cada activo afectado y la persistencia antes de cerrar | Erradicación verificada en todos los activos afectados | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Etiquetas STRIDE.** Una orden falsa, vencida o repetida (F01) y una alerta falsa que dispara la contención automática (F09) son suplantación. Un activo aislado fuera del alcance (F01), quien acepta el impacto sin ser el responsable (F07) y quien retira un aislamiento sin orden (F08) son elevación de privilegios. La evaluación que omite dependencias (F05), el apagado que destruye evidencia volátil (F02) y la erradicación declarada sin revisar un activo (F10) son manipulación. Interrumpir un servicio crítico sin acuerdo (F01), la contención automática desmedida (F09), el aislamiento que corta la gestión (F02) y la medida de emergencia que no vence (F11) son denegación de servicio. Declarar contenido sin comprobarlo (F02) y no poder demostrar qué se decidió (F04) son repudio. La respuesta con detalle (F03) y el registro con credenciales (F04) son divulgación. **Por qué F06 tiene una fila STRIDE:** el plan se guarda dentro del operador y no lleva secretos, pero un plan alterado o desactualizado convierte la reversión en otra interrupción; sin esa razón no habría fila.

**Qué es nuevo y qué se conservó.** Se conservaron los flujos F01 a F06, las seis filas STRIDE, los casos V01 a V04 con sus ids, las tres vistas (más una cuarta, «err»), las cuatro etapas por nombre y los nombres de las zonas y los nodos. Hay una corrección: la fila de F01 «Se interrumpe un servicio crítico sin acuerdo» citaba «Reversión predefinida» (V02), que prueba otra cosa; ahora cita «Impacto acordado antes de aislar» (V06). F05 y F06, que no tenían análisis STRIDE ni razón, ahora lo tienen. Son nuevos los flujos F07 a F11, las zonas «Responsable del servicio» y «Automatización de contención», los nodos «Verificación de erradicación» y «Alerta de medida vencida» y las demás filas.

Ningún flujo queda sin análisis STRIDE.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Coordinador de incidente → Operador de contención | Orden autorizada y firmada | incident_id, asset_id, action, approval_ref, rollback_ref, expires_at, signature | 🔒 interno | El operador verifica la firma, la vigencia, la identidad del activo, el impacto, el alcance y la autorización. |
| F05 | Operador de contención → Evaluación de impacto y alcance | Evaluación | activo, dependencias | 🔒 interno | Se documenta qué se interrumpe y de qué activos depende el servicio. |
| F07 | Responsable del servicio → Operador de contención | Acuerdo del responsable del servicio | asset_id, service, approver_ref, decision | 🔒 interno | El operador verifica que quien acuerda es el responsable del servicio del activo. |
| F09 | Automatización de contención → Operador de contención | Acción automática de una lista aprobada | alert_id, asset_id, action | 🔒 interno | El operador acepta solo acciones de la lista sobre activos no críticos y notifica al coordinador. |
| F02 | Operador de contención → Activo aislado | API de control y verificación | asset_id, isolation_state, action_id, management_channel | 🔒 interno | El equipo verifica que la propagación cesó y que el canal de gestión funciona; apagar exige evidencia preservada o una decisión registrada. |
| F11 | Operador de contención → Alerta de medida vencida | Alerta de medida vencida | medida_id, asset_id, tipo, vencida_desde | 🔒 interno | Toda medida que pasa su fecha de revisión genera una alerta una sola vez. |
| F06 | Operador de contención → Plan de reversión | Plan | pasos, responsable | 🔒 interno | Toda contención se puede revertir |
| F08 | Operador de contención → Activo aislado | Retiro con orden expresa y verificación | medida_id, orden_expresa, verificación | 🔒 interno | El operador retira el aislamiento solo con la orden expresa del coordinador y la verificación completa. |
| F10 | Operador de contención → Verificación de erradicación | Verificación de erradicación | incident_id, activos_verificados, persistencia | 🔒 interno | El incidente se declara erradicado solo si cada activo afectado se verificó limpio y no queda persistencia conocida. |
| F03 | Operador de contención → Coordinador de incidente | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Operador de contención → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"incident_id": "INC-01", "asset_id": "asset-01", "action": "isolate_network", "approval_ref": "AP-01", "rollback_ref": "RB-01", "expires_at": "2030-01-01T00:00:00Z", "management_channel": "preserved"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Alcance autorizado por caso | `por caso` | Operador de contención | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: implementar una capacidad de manejo de incidentes que cubra la preparación, la detección y el análisis, la contención, la erradicación y la recuperación, y coordinarla con la planificación de contingencia (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-86](https://csrc.nist.gov/pubs/sp/800/86/final) · §3.1.3: la decisión de contención se basa en las políticas y procedimientos de contención existentes y en la evaluación del equipo sobre el riesgo del incidente, para que la estrategia elegida mitigue el riesgo sin dejar de proteger la integridad de la posible evidencia (contrastada con el texto del documento (2006), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Reversión predefinida | `definida y probada antes de aislar` | Operador de contención | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: implementar una capacidad de manejo de incidentes que cubra la preparación, la detección y el análisis, la contención, la erradicación y la recuperación, y coordinarla con la planificación de contingencia (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-10: recuperar y reconstituir el sistema a un estado conocido tras una interrupción, compromiso o falla; la guía dice que la reconstitución incluye desactivar las capacidades provisionales usadas durante la recuperación y evaluar las capacidades ya restauradas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MI (N1): conviene tener criterios y procedimientos para elegir las acciones de contención y de erradicación, y tener en cuenta la duración de la medida, por ejemplo una solución de emergencia que debe retirarse en horas, una temporal que se retira en dos semanas o una permanente (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Salida verificada | `verificada` | Activo afectado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: implementar una capacidad de manejo de incidentes que cubra la preparación, la detección y el análisis, la contención, la erradicación y la recuperación, y coordinarla con la planificación de contingencia (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-5: rastrear y documentar los incidentes; la guía dice que los registros incluyen el estado del incidente y la información necesaria para el análisis forense (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MI-01 (N1): la contención busca impedir la expansión de un incidente; RS.AN-08 (R1): buscar indicadores de compromiso y de persistencia tanto en los activos conocidos como en otros posibles objetivos, porque omitirlo puede subestimar el alcance y dejar que el incidente siga en otros activos (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría y las herramientas de registro contra el acceso, la modificación y el borrado no autorizados, y alertar si se detectan (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.AN-06 (R1 y N2): proteger la confidencialidad y la integridad de los registros de la respuesta y dejar el acceso solo a personal autorizado, porque pueden contener información sensible (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Orden autorizada y vigente | `orden firmada por el coordinador, ligada a incidente, activo y acción, con vigencia y de un solo uso` | Operador de contención | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: implementar una capacidad de manejo de incidentes que cubra la preparación, la detección y el análisis, la contención, la erradicación y la recuperación, y coordinarla con la planificación de contingencia (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MI-01 (R1): permitir que quienes manejan el incidente elijan y ejecuten a mano las acciones de contención, además de las automáticas o en lugar de ellas (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Impacto acordado antes de aislar | `el responsable del servicio acepta el impacto de aislar un activo crítico` | Operador de contención | [NIST SP 800-86](https://csrc.nist.gov/pubs/sp/800/86/final) · §3.1.3: conviene considerar de antemano el efecto de cada estrategia de contención sobre la operación, por ejemplo que sacar de línea un sistema crítico durante horas puede causar pérdidas, y minimizar las interrupciones (contrastada con el texto del documento (2006), leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4(3): identificar las clases de incidentes y las acciones que aseguran la continuidad de las funciones de la misión, como la degradación ordenada, el apagado o el modo manual (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MI (N1): los criterios para elegir las acciones pueden considerar el tipo de incidente, por ejemplo una vulneración de servicios en la nube o un ransomware en un equipo de usuario, y factores de evaluación del riesgo (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Aislar sin destruir la evidencia volátil | `apagar o cortar la energía solo con la evidencia preservada o con una decisión registrada de priorizar la contención` | Operador de contención | [NIST SP 800-86](https://csrc.nist.gov/pubs/sp/800/86/final) · §3.1.3: la decisión de contención debe mitigar el riesgo manteniendo, siempre que sea posible, la integridad de la posible evidencia; §8.1: ante un gusano las organizaciones pueden optar por desconectar de inmediato los sistemas infectados en lugar de recolectar primero, con el costo de perder actividad de red y parte del estado del equipo (contrastada con el texto del documento (2006), leído el 2026-12-27); [RFC 3227](https://www.rfc-editor.org/rfc/rfc3227) · §2.2: no apagar hasta terminar la recolección de evidencia, porque se puede perder mucha y el atacante pudo alterar los scripts de apagado; desconectar o filtrar la red puede activar mecanismos que borran evidencia al detectar que el equipo quedó fuera de la red (contrastada con el texto del RFC, leído el 2026-12-27; fuente no registrada en sources.json); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MI (R1): redirigir al atacante a una trampa para observarlo y reunir más evidencia retrasa la contención y la erradicación, y el equipo debe consultarlo antes con el área legal porque el retraso puede ser peligroso (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Canal de gestión preservado | `el aislamiento deja un canal de gestión y verificación separado` | Operador de contención | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7(20): poder aislar de forma dinámica componentes definidos del resto del sistema; la guía dice que así se reduce la superficie de ataque y se limita el daño de un ataque exitoso (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7(21): aislar con mecanismos de protección de frontera los componentes definidos que sustentan funciones definidas; la guía dice que el grado de aislamiento depende de los mecanismos elegidos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MI-01 (C1): conviene considerar configurar las tecnologías de seguridad para que ejecuten acciones de contención automáticas, como poner en cuarentena un equipo, pasar un equipo comprometido a una red aislada de remediación o detener un contenedor infectado (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Duración y vencimiento de la medida | `emergencia: revisión a las 24 horas; temporal: revisión a los 14 días` | Operador de contención | [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MI (N1): otro factor para elegir las acciones es la duración de la medida de contención, por ejemplo una solución de emergencia que debe retirarse en horas, una temporal que se retira en dos semanas o una permanente; la duración de la erradicación puede evaluarse igual (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-10: recuperar y reconstituir el sistema a un estado conocido tras una interrupción, compromiso o falla; la guía dice que la reconstitución incluye desactivar las capacidades provisionales usadas durante la recuperación y evaluar las capacidades ya restauradas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Retiro del aislamiento con orden expresa | `solo con la orden expresa del coordinador y después de la verificación` | Operador de contención | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: implementar una capacidad de manejo de incidentes que cubra la preparación, la detección y el análisis, la contención, la erradicación y la recuperación, y coordinarla con la planificación de contingencia (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Erradicación verificada en todos los activos afectados | `erradicado solo cuando cada activo afectado se verificó limpio y sin persistencia` | Operador de contención | [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MI-02 (N1 y R1): la erradicación busca eliminar los mecanismos de persistencia y los puntos de entrada, por ejemplo borrar malware, deshabilitar cuentas vulneradas y mitigar las vulnerabilidades explotadas, e identificar todos los equipos y servicios afectados para corregir todas las fallas (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.AN-08 (R1): buscar indicadores de compromiso y de persistencia en los activos conocidos y en otros posibles objetivos, porque una búsqueda superficial subestima el alcance (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: implementar una capacidad de manejo de incidentes que cubra la preparación, la detección y el análisis, la contención, la erradicación y la recuperación, y coordinarla con la planificación de contingencia (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
| Contención automática acotada | `automatización limitada a una lista de acciones y a activos no críticos` | Automatización de contención | [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MI-01 (C1, C2 y R1): conviene considerar configurar tecnologías (antivirus, sistemas operativos, equipos de red) para que ejecuten ciertas acciones de contención, autorizar a terceros a contener ciertos incidentes, y permitir que quienes manejan el incidente elijan a mano las acciones además de las automáticas (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4(1): apoyar el manejo de incidentes con mecanismos automatizados; la guía menciona herramientas que recogen datos de respuesta en vivo, capturan paquetes y apoyan el análisis forense (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

El catálogo OSCAL 5.2.0 (copia local) se leyó el 2026-12-27 para AC-3, AU-3, AU-9, CP-10, IR-4, IR-4(1), IR-4(3), IR-5, SC-7(20) y SC-7(21). Se extrajo el texto de los PDF de NIST SP 800-61 Rev. 3 (2025) y SP 800-86 (2006) y del texto de RFC 3227 (2002) y se leyeron los pasajes citados. No se leyeron ISO/IEC 27035 ni ISO 22320 (de pago), ni las guías de ENISA o CISA sobre contención. RFC 3227 no está registrado en `sources.json`: se propone como fuente nueva. Las citas dicen qué texto se leyó y qué no cubre. Convención de lectura: SP 800-61 Rev. 3 enuncia recomendaciones y consideraciones («R», «C» y «N»), no requisitos; cuando una cita dice «conviene» o «puede», la fuente usa «consider» o «may», y en SP 800-86 y RFC 3227 «conviene» recoge «should».

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Alcance autorizado por caso | IR-4 incluye la contención en el manejo del incidente, AC-3 pide hacer cumplir las autorizaciones y SP 800-86 §3.1.3 pide basar la decisión de contención en las políticas y en la evaluación del riesgo. **Parcial:** ninguna define el alcance por incidente; es del patrón |
| Reversión predefinida | IR-4 incluye la recuperación, CP-10 dice que la reconstitución desactiva las capacidades provisionales y SP 800-61 Rev. 3 (RS.MI, N1) considera la duración de la medida. **Parcial:** ninguna pide una reversión por cada acción |
| Salida verificada | RS.MI-01 define la contención como impedir la expansión y RS.AN-08 pide buscar indicadores y persistencia también en otros posibles objetivos; IR-4 e IR-5 piden manejar y registrar el incidente. **Parcial:** ninguna define el criterio de salida |
| Datos excluidos del registro | AU-3 dice qué contiene un registro, AU-9 pide protegerlo y RS.AN-06 de SP 800-61 Rev. 3 pide proteger los registros de respuesta. **Parcial:** ninguna enumera las exclusiones |
| Orden autorizada y vigente | RS.MI-01 (R1) permite elegir las acciones a mano; IR-4 y AC-3 piden manejar el incidente y hacer cumplir las autorizaciones. **Hipótesis:** ninguna pide firmar, vencer ni usar una sola vez la orden; es del patrón |
| Impacto acordado antes de aislar | SP 800-86 §3.1.3 pide considerar de antemano el efecto de cada estrategia sobre la operación; IR-4(3) trata las acciones que aseguran la continuidad de las funciones; RS.MI (N1) considera el tipo de incidente. **Parcial:** ninguna dice que el responsable del servicio deba aceptar el impacto |
| Aislar sin destruir la evidencia volátil | SP 800-86 §3.1.3 pide mitigar el riesgo manteniendo la integridad de la evidencia siempre que sea posible, y §8.1 admite desconectar de inmediato ante un gusano; RFC 3227 §2.2 pide no apagar hasta terminar de recolectar y advierte que desconectar puede activar mecanismos de borrado; RS.MI (R1) pide consultar al área legal antes de retrasar la contención para observar al atacante. **Discrepancia:** RFC 3227 y SP 800-61 Rev. 3 tiran en sentidos opuestos entre preservar y contener; el patrón deja la decisión al coordinador y exige que quede registrada |
| Canal de gestión preservado | SC-7(20) y SC-7(21) tratan el aislamiento dinámico y de componentes; RS.MI-01 (C1) menciona pasar un equipo comprometido a una red aislada de remediación. **Hipótesis:** ninguna pide un canal de gestión que sobreviva al aislamiento; es del patrón |
| Duración y vencimiento de la medida | RS.MI (N1) da como ejemplos una medida de emergencia que se retira en horas, una temporal en dos semanas y una permanente; CP-10 habla de desactivar lo provisional. **Parcial:** son ejemplos, no requisitos; las 24 horas y los 14 días son del laboratorio |
| Retiro del aislamiento con orden expresa | IR-4 y AC-3. **Hipótesis:** ninguna dice quién retira una contención; es del patrón |
| Erradicación verificada en todos los activos afectados | RS.MI-02 define la erradicación (eliminar persistencia y puntos de entrada) y pide identificar todos los equipos y servicios afectados; RS.AN-08 (R1) pide buscar persistencia también en otros objetivos. **Parcial:** ninguna fija el criterio de cierre. OSA SP-036 (T-IR-011) recoge el riesgo de una erradicación incompleta |
| Contención automática acotada | RS.MI-01 (C1, C2 y R1) pide considerar la contención automática y permite la manual; IR-4(1) menciona los mecanismos automatizados. **Parcial:** ninguna acota la automatización a una lista ni excluye activos críticos; es del patrón |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Alcance autorizado por caso | `por caso` | cada acción se limita al incidente y a los activos autorizados en la orden | Se aíslan sistemas ajenos al incidente. | Un alcance estrecho puede dejar fuera activos afectados; se compensa con ampliar el alcance con una orden nueva. Ninguna fuente define el alcance por caso: es del patrón. | V01 |
| Reversión predefinida | `definida y probada antes de aislar` | toda acción de contención tiene su reversión definida antes de ejecutarla y se puede probar | Un aislamiento errado no se puede deshacer. | Preparar reversiones antes de un incidente requiere esfuerzo. Ninguna fuente pide una reversión por cada acción: CP-10 habla de desactivar capacidades provisionales al reconstituir y SP 800-61 de la duración de la medida. | V02 |
| Salida verificada | `verificada` | la salida del estado de contención exige comprobar que no hay propagación y que el servicio vuelve sano | Se reabre un sistema todavía comprometido. | Verificar retrasa la recuperación. Ninguna fuente define el criterio de salida: es del patrón. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. Ninguna fuente enumera las exclusiones. | V04 |
| Orden autorizada y vigente | `orden firmada por el coordinador, ligada a incidente, activo y acción, con vigencia y de un solo uso` | el operador ejecuta solo una orden firmada por el coordinador autorizado, que nombra el incidente, el activo y la acción, no está vencida y no se usó antes | Una orden falsa o repetida aísla activos y provoca la interrupción que el atacante busca. | Firmar y vencer las órdenes agrega pasos en una emergencia; se compensa con una orden de plantilla. **Hipótesis:** las fuentes hablan de elegir acciones y de autorizaciones, no de firmar, vencer ni de un solo uso; son del patrón. | V05 |
| Impacto acordado antes de aislar | `el responsable del servicio acepta el impacto de aislar un activo crítico` | aislar un activo crítico exige que el responsable del servicio acepte el impacto antes; sin su acuerdo la orden se detiene | Se interrumpe un servicio crítico sin que su responsable lo sepa. | Pedir acuerdo demora la contención de un activo crítico que sí está comprometido; se compensa con aprobadores suplentes. Ninguna fuente define el acuerdo del responsable: SP 800-86 pide considerar el impacto de antemano. | V06 |
| Aislar sin destruir la evidencia volátil | `apagar o cortar la energía solo con la evidencia preservada o con una decisión registrada de priorizar la contención` | se prefiere aislar de la red a apagar; apagar o cortar la energía exige haber preservado la evidencia volátil o una decisión registrada de priorizar la contención | Se destruye la evidencia volátil y no se puede determinar qué pasó. | Esperar a preservar la evidencia retrasa la contención y el incidente se propaga. Cuándo conviene contener primero lo decide el coordinador; SP 800-86 §8.1 lo admite ante un gusano. La preservación de la evidencia es del patrón de Gestión de Evidencias. | V07 |
| Canal de gestión preservado | `el aislamiento deja un canal de gestión y verificación separado` | el aislamiento corta la comunicación con la red del servicio pero deja un canal de gestión separado para verificar y revertir | El aislamiento corta también la gestión y no se puede verificar ni revertir sin acceso físico. | Un canal de gestión abierto es una vía que el atacante puede usar; se compensa con una red de remediación aislada. **Hipótesis:** las fuentes hablan de aislar y de una red aislada de remediación, no de exigir un canal de gestión; es del patrón. | V08 |
| Duración y vencimiento de la medida | `emergencia: revisión a las 24 horas; temporal: revisión a los 14 días` | toda medida lleva su tipo y su fecha de revisión; una medida vencida genera una alerta y se renueva con una orden o se retira | Una medida de emergencia queda aplicada durante meses y degrada el servicio. | Plazos cortos obligan a renovar a menudo. **Parcial:** SP 800-61 da horas y dos semanas como ejemplos, no como requisitos; las 24 horas y los 14 días son del laboratorio. | V09 |
| Retiro del aislamiento con orden expresa | `solo con la orden expresa del coordinador y después de la verificación` | retirar un aislamiento exige la orden expresa del coordinador y deja un evento | Quien retira un aislamiento sin orden reabre un activo comprometido. | Exigir la orden demora la vuelta a la operación. **Hipótesis:** las fuentes dicen que el manejo del incidente incluye la recuperación y que las autorizaciones se hacen cumplir, no quién retira una contención; es del patrón. | V10 |
| Erradicación verificada en todos los activos afectados | `erradicado solo cuando cada activo afectado se verificó limpio y sin persistencia` | un incidente solo se declara erradicado si cada activo afectado se verificó limpio y no queda un mecanismo de persistencia conocido | Se declara erradicado un incidente que persiste en un activo no revisado y el atacante vuelve. | Verificar todos los activos retrasa el cierre. Ninguna fuente define el criterio de cierre: SP 800-61 pide identificar todos los afectados. | V11 |
| Contención automática acotada | `automatización limitada a una lista de acciones y a activos no críticos` | la automatización ejecuta solo acciones de una lista aprobada sobre activos no críticos y notifica; el resto lo decide el coordinador | Una alerta falsa dispara una contención automática desproporcionada sobre un servicio crítico. | Limitar la automatización retrasa la contención de un ataque rápido. **Parcial:** SP 800-61 dice que conviene considerar la contención automática; la lista de acciones y la exclusión de activos críticos son del patrón. | V12 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Operador de contención | [Parámetros del componente](config.yaml) | [Alcance autorizado por caso](Validacion.md#v01)<br>[Reversión predefinida](Validacion.md#v02)<br>[Orden autorizada y vigente](Validacion.md#v05)<br>[Impacto acordado antes de aislar](Validacion.md#v06)<br>[Aislar sin destruir la evidencia volátil](Validacion.md#v07)<br>[Canal de gestión preservado](Validacion.md#v08)<br>[Duración y vencimiento de la medida](Validacion.md#v09)<br>[Retiro del aislamiento con orden expresa](Validacion.md#v10)<br>[Erradicación verificada en todos los activos afectados](Validacion.md#v11) |
| Activo afectado | [Parámetros del componente](config.yaml) | [Salida verificada](Validacion.md#v03) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04) |
| Automatización de contención | [Parámetros del componente](config.yaml) | [Contención automática acotada](Validacion.md#v12) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_contencion_simulada.py`](pruebas/test_contencion_simulada.py) | Criterio de V01 a V12 contra un operador de contención simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), con activos, incidentes, responsables, claves y alertas sintéticos y efímeros en memoria, y contra variantes defectuosas de `config.yaml`. No hay activo, red, herramienta de aislamiento ni cuenta reales: ninguna prueba aísla, apaga, contiene ni erradica nada real, ni notifica a nadie. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1 y datos en memoria
```

## Operación y escenarios de fallo

- Servicio crítico afectado: el operador se detiene hasta que el responsable acepte el impacto; si no responde, escala a la decisión de negocio del coordinador.
- Activo que no responde: contención por una red alternativa, sin cortar el canal de gestión.
- Orden dudosa o repetida: no se ejecuta; se confirma con el coordinador por un canal independiente.
- Evidencia volátil en riesgo: se prefiere aislar de la red; si hay que apagar para frenar una propagación rápida, queda registrada la decisión de priorizar la contención.
- Medida vencida: se renueva con una orden expresa o se retira con la verificación.
- Automatización que se equivoca: no actúa sobre activos críticos y toda acción se notifica; el coordinador puede revertirla con el plan.
- Reinfección: reabrir el caso y verificar de nuevo todos los activos afectados.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; SP 800-61 Rev. 3, SP 800-86 y RFC 3227 con su texto. OWASP no aplica: el patrón no es una API ni una aplicación. ISO/IEC 27035 e ISO 22320 son de pago y no se contrastaron; las guías de ENISA y de CISA no se leyeron. RFC 3227 es una fuente no registrada en `sources.json`.
- **Valores:** las 24 horas de revisión de una medida de emergencia y los 14 días de una temporal son hipótesis de laboratorio; SP 800-61 Rev. 3 da horas y dos semanas solo como ejemplos. Los fija el dueño con base en el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real. El simulador comprueba que `config.yaml` active las reglas del patrón, no que un operador real las cumpla. Quedan manuales la herramienta de aislamiento (V01), la reversión real (V02), la verificación real de la propagación (V03), el registro real (V04), la emisión de las órdenes (V05), el mapa de dependencias y los aprobadores (V06), la captura de la evidencia (V07), la red de remediación (V08), el calendario y quién renueva (V09), la autenticación del coordinador (V10), la verificación de cada activo (V11) y la herramienta de detección y respuesta (V12).
- **No modelado:** la contención de identidades y cuentas (deshabilitar cuentas), la contención en la nube y en servicios de terceros (RS.MI-01 C2), la comunicación con terceros y con las autoridades, y el criterio de cuándo conviene observar al atacante en lugar de contener (RS.MI R1), que SP 800-61 Rev. 3 deja al área legal.
- **Dependencia con el dominio 13:** la recuperación de los servicios afectados y la resiliencia ante ransomware (recuperación limpia, restauración ordenada) siguen a la erradicación. Solo se registra.
- **Dependencia con el dominio 06:** el aislamiento de red y la red de remediación. Solo se registra.
- **Dependencia con el dominio 05:** el aislamiento y la respuesta en los endpoints. Solo se registra.
- **Dependencia con el dominio 04:** la identidad del coordinador y de los aprobadores y la deshabilitación de cuentas. Solo se registra.
- **Dependencia con el dominio 11:** las herramientas de detección y respuesta y la orquestación automática. Solo se registra.
- **Relación con otros patrones del dominio 12:** Cadena de custodia con hash y acceso registrado custodia la evidencia que este patrón debe preservar, y Adquisición y análisis de copia verificada la adquiere.
- **Citas:** no tuvieron revisión independiente.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.

## Adopción

1. Definir las acciones de contención por tipo de incidente, con su reversión.
2. Definir quién emite las órdenes, cómo se firman y cuánto duran.
3. Acordar con los responsables de los servicios críticos quién acepta el impacto y quién lo suple.
4. Acordar la regla para apagar frente a aislar y cómo se registra la excepción.
5. Preparar el canal de gestión y la red de remediación.
6. Definir la lista de acciones automáticas y excluir los activos críticos.
7. Probar con un ejercicio, incluido el retiro del aislamiento y la verificación de la erradicación.
8. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-3, AU-3, AU-9, CP-10, IR-4, IR-4(1), IR-4(3), IR-5, SC-7(20) y SC-7(21). Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-27; la página de csrc.nist.gov no se leyó.
- [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final): RS.MI, RS.MI-01, RS.MI-02, RS.AN-06 y RS.AN-08. Se leyeron los pasajes citados del PDF el 2026-12-27.
- [NIST SP 800-86](https://csrc.nist.gov/pubs/sp/800/86/final) (2006): §3.1.3 y §8.1. Se leyeron los pasajes citados del PDF el 2026-12-27.
- [RFC 3227](https://www.rfc-editor.org/rfc/rfc3227) (Evidence Collection and Archiving, 2002; fuente no registrada en sources.json): §2.2. Se leyó el texto el 2026-12-27.
- [OSA SP-036 Incident Response](../../../../osa/patterns/sp-036.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-036/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta local. Es el equivalente más cercano: trata de la respuesta a incidentes de punta a punta, no solo de la contención. Trae T-IR-001 (ransomware que exige contención inmediata; IR-04, SC-07, CP-10, IR-08), T-IR-009 (destrucción de evidencia por acciones de contención prematuras; AU-09, IR-04, IR-02, AT-03) y T-IR-011 (reincidencia por una erradicación incompleta; IR-04, SI-07, CM-02, RA-05). Coinciden con este patrón en IR-4, SC-7, CP-10 y AU-9.
- Los demás valores (la orden firmada y de un solo uso, el acuerdo del responsable, el canal de gestión, las 24 horas y los 14 días, la orden expresa de retiro y la lista de acciones automáticas) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
