# Due diligence de SaaS crítico

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. El proveedor es un tercero fuera del límite de confianza: la profundidad de su evaluación depende de la criticidad, con evidencia vigente, independiente y del alcance del servicio, y las condiciones se verifican antes de adjudicar.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-23, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Clasificación por criticidad, evidencia vigente, independencia de la evidencia, aprobación delegada y condiciones antes de la adjudicación |
| Alcance ampliado (versión 0.2) | Canal autenticado del proveedor, evidencia del alcance del servicio, resguardo de la evidencia con huella y versión, subencargados declarados, evidencia de recuperación y excepciones acotadas con motivo y vencimiento |
| Fuera de alcance | Gestión continua del proveedor tras la contratación, el riesgo de concentración, las cláusulas del contrato, la evidencia técnica de la seguridad del producto (dominio 07) y los sistemas reales de compras y de evidencia |

## Aplicabilidad

**Úsalo cuando:** se va a contratar un servicio SaaS que tratará datos o soportará procesos críticos y hay que decidir con base en evidencia.

**No lo uses (o adáptalo) cuando:** el servicio no trata datos ni soporta procesos relevantes.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Se contrata un SaaS crítico con un cuestionario autocompletado por el proveedor. Un año después falla durante dos días y nadie sabe si existe un plan de recuperación; el informe de seguridad que presentó tenía tres años de antigüedad.

**La idea.** El proveedor, autenticado, aporta cuestionario y evidencia con acceso restringido, y el listado de sus subencargados. El evaluador fija la profundidad según la criticidad, verifica vigencia, independencia, alcance y responsabilidad compartida, y guarda la evidencia con huella y versión. El informe de condiciones llega a Compras, que comprueba que se cumplan antes de adjudicar; solo el rol que corresponde a la criticidad aprueba y toda excepción lleva motivo y vencimiento.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El proveedor aporta evidencia**

El proveedor, autenticado, aporta cuestionario y evidencia con acceso restringido, más el listado de subencargados; recibe un resultado mínimo.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SOL["Solicitante y proveedor<br/>&nbsp;"]
  A["👤 Solicitante y proveedor<br/>aportan evidencia"]
 end
 subgraph EVA["Evaluación de terceros<br/>&nbsp;"]
  B["🛡 Evaluador de terceros<br/>criticidad, vigencia, independencia"]
 end
 subgraph CON["Contratación<br/>&nbsp;"]
  SUB[/"🔗 Subencargados declarados"/]
 end
 A -->|"F05 · declarar subencargados"| SUB
 A -->|"F01 · evidencia del proveedor 🔒"| B
 B -->|"F03 · resultado"| A
 style SOL fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style EVA fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style CON fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Solicitante y proveedor → Subencargados declarados | Declaración | subprocessor_ref, país, servicio | 🔒 interno | Se exige el listado completo, con país y servicio de cada subencargado |
| F01 | Solicitante y proveedor → Evaluador de terceros | Cuestionario y evidencias con acceso restringido | vendor_id, service_id, data_class, subprocessor_ref, evidence_id, emisor, fecha_emisión, tipo_evidencia, alcance | 🔒 confidencial (informes bajo confidencialidad) | El evaluador verifica el canal autenticado, el alcance, la vigencia, la independencia de la evidencia y la responsabilidad compartida. |
| F03 | Evaluador de terceros → Solicitante y proveedor | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se evalúa según la criticidad**

El evaluador fija la profundidad, verifica vigencia, independencia y alcance de la evidencia y la guarda con huella y versión.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph EVA["Evaluación de terceros<br/>&nbsp;"]
  B["🛡 Evaluador de terceros<br/>criticidad, vigencia, independencia"]
  TIE{{"🏷 Nivel por criticidad"}}
  EVI[/"📎 Evidencia vigente e independiente"/]
 end
 subgraph CON["Contratación<br/>&nbsp;"]
  REP[("📁 Repositorio de evidencia<br/>acceso restringido")]
 end
 B -->|"F06 · clasificar por criticidad"| TIE
 B -->|"F07 · verificar vigencia de evidencia"| EVI
 B -->|"F08 · guardar y consultar evidencia 🔒"| REP
 style EVA fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style CON fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Evaluador de terceros → Nivel por criticidad | Clasificación | data_class, impacto en el negocio | 🔒 interno | El nivel fija la profundidad de la evaluación y lo determinan la clase de dato y el impacto, no lo que pida el solicitante |
| F07 | Evaluador de terceros → Evidencia vigente e independiente | Revisión de evidencia | informe, fecha, emisor | 🔒 interno | Se rechaza evidencia vencida o no independiente |
| F08 | Evaluador de terceros → Repositorio de evidencia | Repositorio con acceso restringido | evidence_id, versión, huella, vendor_id, rol | 🔒 confidencial (informes bajo confidencialidad) | Solo el evaluador y el auditor leen la evidencia; reemplazarla exige una versión nueva con su huella. |

**3. Se condiciona la adjudicación**

Las condiciones se verifican antes de adjudicar, aprueba el rol que corresponde a la criticidad y toda excepción lleva motivo y vencimiento; todo queda registrado.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph EVA["Evaluación de terceros<br/>&nbsp;"]
  B["🛡 Evaluador de terceros<br/>criticidad, vigencia, independencia"]
 end
 subgraph AUTZ["Aprobación delegada<br/>&nbsp;"]
  APR{{"✅ Aprobador delegado<br/>según la criticidad"}}
 end
 subgraph CON["Contratación<br/>&nbsp;"]
  C[("⚙ Decisión de contratación<br/>condiciones antes de adjudicar")]
  L[("🗄 Registro protegido")]
 end
 B -.->|"F09 · solicitar aprobación por criticidad"| APR
 B -->|"F02 · condiciones y adjudicación"| C
 APR -->|"F10 · aprobación extraordinaria con plazo"| C
 B -.->|"F04 · decisión y correlación"| L
 style EVA fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style AUTZ fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style CON fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#0891b2,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F09 | Evaluador de terceros → Aprobador delegado | Solicitud de aprobación | vendor_id, nivel, condiciones_pendientes, solicitante_ref | 🔒 interno | Aprueba el rol que corresponde a la criticidad; el solicitante no se aprueba a sí mismo. |
| F02 | Evaluador de terceros → Decisión de contratación | Informe de condiciones | vendor_id, risk_id, condition, status | 🔒 interno | Compras verifica las condiciones antes de adjudicar. |
| F10 | Aprobador delegado → Decisión de contratación | Excepción aprobada | vendor_id, motivo, aprobador_ref, vence_dia | 🔒 interno | Solo el comité la da, con motivo y vencimiento; vencida, vuelven las condiciones. |
| F04 | Evaluador de terceros → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟨 Gobierno y decisión · 🟦 Identidad · 🟪 Datos. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Solicitante y proveedor<br/>aportan evidencia
 participant n_B as 🛡 Evaluador de terceros<br/>criticidad, vigencia, independencia
 participant n_TIE as 🏷 Nivel por criticidad
 participant n_EVI as 📎 Evidencia vigente e independiente
 participant n_APR as ✅ Aprobador delegado<br/>según la criticidad
 participant n_C as ⚙ Decisión de contratación<br/>condiciones antes de adjudicar
 participant n_L as 🗄 Registro protegido
 participant n_SUB as 🔗 Subencargados declarados
 participant n_REP as 📁 Repositorio de evidencia<br/>acceso restringido
 rect rgb(224,242,254)
 Note over n_A,n_SUB: 1. El proveedor aporta evidencia
 n_A->>n_SUB: F05 · declarar subencargados
 n_A->>n_B: F01 · evidencia del proveedor 🔒
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_REP: 2. Se evalúa según la criticidad
 n_B->>n_TIE: F06 · clasificar por criticidad
 n_B->>n_EVI: F07 · verificar vigencia de evidencia
 n_B->>n_REP: F08 · guardar y consultar evidencia 🔒
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se condiciona la adjudicación
 n_B-->>n_APR: F09 · solicitar aprobación por criticidad
 n_B->>n_C: F02 · condiciones y adjudicación
 n_APR->>n_C: F10 · aprobación extraordinaria con plazo
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una evaluación

El proveedor entra con una cuenta nominal y declara a sus subencargados con país y servicio (F05). Aporta el cuestionario y la evidencia (F01): el evaluador rechaza la evidencia vencida, la de otro alcance y, para un servicio crítico, la autodeclarada. El evaluador fija el nivel de revisión con la clase de dato y el impacto, no con lo que pida el solicitante (F06), revisa la evidencia (F07) y la guarda con huella y versión, donde solo la leen el evaluador y el auditor (F08). El proveedor recibe un resultado mínimo (F03).

El informe de condiciones llega a Compras (F02). Si el servicio es crítico y no hay evidencia de recuperación, queda una condición pendiente y no se adjudica. Aprueba el rol que corresponde a la criticidad (F09). Ante una urgencia comercial, el comité puede dar una aprobación extraordinaria con motivo y vencimiento (F10); vencida, vuelven las condiciones. Cada decisión deja un evento sin credenciales ni tokens (F04).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Clasificar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Nivel por criticidad"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Pedir evidencia"]
  direction TB
  sp2[" "]:::sep
  c2_1["Canal autenticado del proveedor"]:::ctl
  c2_2["Vigencia de la evidencia"]:::ctl
  c2_3["Independencia de la evidencia"]:::ctl
  c2_4["Alcance de la evidencia"]:::ctl
  c2_5["Listado de subencargados"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3 ~~~ c2_4 ~~~ c2_5
 end
 subgraph S3["3 · Resguardar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Acceso restringido a la evidencia"]:::ctl
  c3_2["Integridad de la evidencia guardada"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Condicionar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Evidencia de recuperación del servicio crítico"]:::ctl
  c4_2["Aprobación delegada"]:::ctl
  c4_3["Vencimiento de la aprobación extraordinaria"]:::ctl
  c4_4["Motivo de la aprobación extraordinaria"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3 ~~~ c4_4
 end
 subgraph S5["5 · Adjudicar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Datos excluidos del registro"]:::ctl
  c5_2["Campos del evento de decisión"]:::ctl
  c5_3["Respuesta mínima al solicitante y proveedor"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c2_4 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c2_5 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v12" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["La evidencia es antigua"]:::amen
  g1_2["La evidencia es una autodeclaración que se presenta como independiente"]:::amen
  g1_3["La evidencia describe otro alcance"]:::amen
  g1_4["Alguien se hace pasar por el proveedor"]:::amen
  g1_5["Se evalúa a todos con la misma profundidad"]:::amen
  g1_6["Un rol sin necesidad lee los informes del proveedor"]:::amen
  g1_7["El informe guardado se sustituye después de decidir"]:::amen
  g1_8["El proveedor omite subencargados"]:::amen
  g1_9["Se adjudica sin cumplir las condiciones"]:::amen
  g1_10["No hay evidencia de recuperación del servicio crítico"]:::amen
  g1_11["Una excepción sin vencimiento es un permiso permanente"]:::amen
  g1_12["Una excepción sin motivo ni aprobador"]:::amen
  g1_13["La respuesta revela el motivo detallado al proveedor"]:::amen
  g1_14["El registro guarda credenciales o tokens"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-161, CSF 2.0, DORA, NIS2, EBA, CSA y OSA con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SR-6"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · RA-3(1)"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · RA-9"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · SA-9"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · SA-4"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · RA-7"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · IA-8"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · SI-7"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_14["NIST SP 800-161 Rev.1 · SR-6 (guía C-SCRM)"]:::fund
  g2_15["NIST CSF 2.0 · GV.SC-04 e ID.RA-10"]:::fund
  g2_16["DORA · artículos 28 y 29"]:::fund
  g2_17["NIS2 · artículo 21"]:::fund
  g2_18["EBA GL/2019/02 · apartados 64 a 72"]:::fund
  g2_19["CSA CCM y STAR"]:::fund
  g2_20["OSA SP-042"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14 ~~~ g2_15 ~~~ g2_16 ~~~ g2_17 ~~~ g2_18 ~~~ g2_19 ~~~ g2_20
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_15 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_16 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_17 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_18 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_19 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_20 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Clasificar** — _¿Qué tan crítico es?_<br>Si falla: evaluaciones inadecuadas.
- **2 · Pedir evidencia** — _¿De quién, vigente, independiente y de qué alcance?_<br>Si falla: evidencia ajena, vencida o autodeclarada.
- **3 · Resguardar** — _¿Quién la lee y se puede cambiar?_<br>Si falla: informes expuestos o sustituidos.
- **4 · Condicionar** — _¿Qué falta y quién lo aprueba?_<br>Si falla: riesgos ignorados.
- **5 · Adjudicar** — _¿Se cumplió y queda registro?_<br>Si falla: contratar sin condiciones.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Clasificar | Nivel por criticidad | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Pedir evidencia | Canal autenticado del proveedor | [Validacion.md#v07](Validacion.md#v07) |
|  | Vigencia de la evidencia | [Validacion.md#v02](Validacion.md#v02) |
|  | Independencia de la evidencia | [Validacion.md#v05](Validacion.md#v05) |
|  | Alcance de la evidencia | [Validacion.md#v06](Validacion.md#v06) |
|  | Listado de subencargados | [Validacion.md#v10](Validacion.md#v10) |
| 3 · Resguardar | Acceso restringido a la evidencia | [Validacion.md#v08](Validacion.md#v08) |
|  | Integridad de la evidencia guardada | [Validacion.md#v09](Validacion.md#v09) |
| 4 · Condicionar | Evidencia de recuperación del servicio crítico | [Validacion.md#v11](Validacion.md#v11) |
|  | Aprobación delegada | [Validacion.md#v03](Validacion.md#v03) |
|  | Vencimiento de la aprobación extraordinaria | [Validacion.md#v13](Validacion.md#v13) |
|  | Motivo de la aprobación extraordinaria | [Validacion.md#v14](Validacion.md#v14) |
| 5 · Adjudicar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
|  | Campos del evento de decisión | [Validacion.md#v15](Validacion.md#v15) |
|  | Respuesta mínima al solicitante y proveedor | [Validacion.md#v12](Validacion.md#v12) |

**Riesgos cubiertos:** [La evidencia es antigua](Validacion.md#v02) · [La evidencia es una autodeclaración que se presenta como independiente](Validacion.md#v05) · [La evidencia describe otro alcance](Validacion.md#v06) · [Alguien se hace pasar por el proveedor](Validacion.md#v07) · [Se evalúa a todos con la misma profundidad](Validacion.md#v01) · [Un rol sin necesidad lee los informes del proveedor](Validacion.md#v08) · [El informe guardado se sustituye después de decidir](Validacion.md#v09) · [El proveedor omite subencargados](Validacion.md#v10) · [Se adjudica sin cumplir las condiciones](Validacion.md#v03) · [No hay evidencia de recuperación del servicio crítico](Validacion.md#v11) · [Una excepción sin vencimiento es un permiso permanente](Validacion.md#v13) · [Una excepción sin motivo ni aprobador](Validacion.md#v14) · [La respuesta revela el motivo detallado al proveedor](Validacion.md#v12) · [El registro guarda credenciales o tokens](Validacion.md#v04)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-161, CSF 2.0, DORA, NIS2, EBA, CSA y OSA con su texto):** [NIST SP 800-53 Rev.5 · SR-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · RA-3(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · RA-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · RA-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-161 Rev.1 · SR-6 (guía C-SCRM)](README.md#estándares-y-fundamentos-técnicos) · [NIST CSF 2.0 · GV.SC-04 e ID.RA-10](README.md#estándares-y-fundamentos-técnicos) · [DORA · artículos 28 y 29](README.md#estándares-y-fundamentos-técnicos) · [NIS2 · artículo 21](README.md#estándares-y-fundamentos-técnicos) · [EBA GL/2019/02 · apartados 64 a 72](README.md#estándares-y-fundamentos-técnicos) · [CSA CCM y STAR](README.md#estándares-y-fundamentos-técnicos) · [OSA SP-042](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | T · Manipulación | El proveedor omite subencargados o los declara sin país ni servicio | Exigir el listado completo con país y servicio por subencargado | Listado de subencargados | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Alguien se hace pasar por el proveedor al aportar cuestionario o evidencia | Canal autenticado con cuenta nominal del proveedor | Canal autenticado del proveedor | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | La evidencia es antigua | Vigencia máxima de la evidencia según la criticidad | Vigencia de la evidencia | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | La evidencia es una autodeclaración que se presenta como independiente | Evidencia de un tercero independiente para un servicio crítico | Independencia de la evidencia | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | La evidencia describe otro alcance y se acepta como respaldo del servicio | Verificar que el alcance sea el del servicio contratado | Alcance de la evidencia | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela al proveedor el motivo detallado de la decisión y los hallazgos internos de riesgo | Mensaje mínimo al solicitante y proveedor; motivo detallado solo en el registro | Respuesta mínima al solicitante y proveedor | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F06 | T · Manipulación | Se evalúa a todos con la misma profundidad o se rebaja la criticidad, y el proveedor crítico recibe una revisión básica | El evaluador fija el nivel según la clase de dato y el impacto | Nivel por criticidad | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F08 | I · Divulgación de información | Un rol sin necesidad lee los informes de seguridad del proveedor | Acceso solo para quien necesita la evidencia | Acceso restringido a la evidencia | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | El informe guardado se sustituye después de decidir, sin dejar rastro | Huella y versión por informe; reemplazar deja la decisión por revisar | Integridad de la evidencia guardada | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F09 | E · Elevación de privilegios | Aprueba un rol sin autoridad para esa criticidad | Aprobación por el rol que corresponde a la criticidad | Aprobación delegada | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Se adjudica sin cumplir las condiciones | Condiciones verificadas antes de adjudicar | Aprobación delegada | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | R · Repudio | No hay evidencia de recuperación del servicio crítico | Evidencia de recuperación exigida: sin ella queda una condición pendiente | Evidencia de recuperación del servicio crítico | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F10 | E · Elevación de privilegios | Una excepción sin vencimiento se convierte en un permiso permanente | Vencimiento máximo; vencida, no se adjudica con condiciones pendientes | Vencimiento de la aprobación extraordinaria | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F10 | R · Repudio | Se aprueba una excepción sin motivo y después no se sabe quién la dio ni por qué | Exigir motivo y registrar a quien aprueba | Motivo de la aprobación extraordinaria | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión, con los nueve campos | Campos del evento de decisión | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio.** Se analizan los flujos que cruzan el límite de confianza del proveedor, un tercero fuera del control de la organización (F01, F05 y F03), los que llevan evidencia confidencial o su resguardo (F01 y F08), los que tocan la identidad o la autoridad (F01, F09 y F10), los administrativos que deciden la adjudicación (F02 y F10) y el registro (F04). F06 va dentro de la zona del evaluador y se analiza porque de ella depende la profundidad de toda la evaluación y es donde se rebaja la criticidad.

**Etiquetas STRIDE.** Las filas de F01 sobre evidencia antigua, autodeclarada o de otro alcance, y la de F06 sobre la criticidad rebajada, se etiquetan como manipulación: se aporta o se decide con algo que no describe el estado real del proveedor. La fila de F10 «Una excepción sin vencimiento se convierte en un permiso permanente» sigue el criterio de otros patrones de ATLAS para las excepciones sin vencimiento y se etiqueta como elevación.

**Filas reasignadas y nuevas.** La fila de F01 «Se evalúa a todos con la misma profundidad» (V01) estaba etiquetada como divulgación de información, que no es lo que describe; pasó a F06, el flujo donde se fija el nivel, como manipulación. La fila de F01 «La evidencia es antigua o no independiente» (V02) se dividió: la antigüedad queda en V02 y la independencia pasó a «Independencia de la evidencia» (V05). La fila de F02 «No hay evidencia de recuperación del servicio crítico» citaba «Vigencia de la evidencia» (V02) y ahora cita «Evidencia de recuperación del servicio crítico» (V11). Las filas de F03 y F04 citaban «Datos excluidos del registro» (V04) para tres amenazas distintas: la respuesta con detalle pasó a «Respuesta mínima al solicitante y proveedor» (V12) y la falta de rastro de la decisión a «Campos del evento de decisión» (V15); V04 queda con las credenciales y los tokens. Son nuevas las filas de S, T y de alcance de F01, la de F05, las de F08, la de F09 y las de F10.

### Flujos sin análisis STRIDE

**F07 (Evaluador de terceros → Evidencia vigente e independiente, «verificar vigencia de evidencia»).** La revisión viaja entre dos componentes de la misma zona («Evaluación de terceros»): no cruza un límite de confianza, no lleva secretos ni datos sensibles y no es una operación administrativa. Lo que importa de esta revisión, que la evidencia esté vigente, sea independiente y cubra el servicio, se analiza donde la evidencia entra, en F01, que cruza el límite del proveedor (V02, V05 y V06), y su resguardo en F08 (V08 y V09). **Riesgo residual:** un evaluador que acepta evidencia vencida o ajena pasaría la revisión sin un control en este flujo; F02 deja el resultado y sus condiciones en el informe que Compras verifica, pero ningún caso prueba el juicio del evaluador sobre la evidencia real.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Solicitante y proveedor → Subencargados declarados | Declaración | subprocessor_ref, país, servicio | 🔒 interno | Se exige el listado completo, con país y servicio de cada subencargado |
| F01 | Solicitante y proveedor → Evaluador de terceros | Cuestionario y evidencias con acceso restringido | vendor_id, service_id, data_class, subprocessor_ref, evidence_id, emisor, fecha_emisión, tipo_evidencia, alcance | 🔒 confidencial (informes bajo confidencialidad) | El evaluador verifica el canal autenticado, el alcance, la vigencia, la independencia de la evidencia y la responsabilidad compartida. |
| F03 | Evaluador de terceros → Solicitante y proveedor | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F06 | Evaluador de terceros → Nivel por criticidad | Clasificación | data_class, impacto en el negocio | 🔒 interno | El nivel fija la profundidad de la evaluación y lo determinan la clase de dato y el impacto, no lo que pida el solicitante |
| F07 | Evaluador de terceros → Evidencia vigente e independiente | Revisión de evidencia | informe, fecha, emisor | 🔒 interno | Se rechaza evidencia vencida o no independiente |
| F08 | Evaluador de terceros → Repositorio de evidencia | Repositorio con acceso restringido | evidence_id, versión, huella, vendor_id, rol | 🔒 confidencial (informes bajo confidencialidad) | Solo el evaluador y el auditor leen la evidencia; reemplazarla exige una versión nueva con su huella. |
| F09 | Evaluador de terceros → Aprobador delegado | Solicitud de aprobación | vendor_id, nivel, condiciones_pendientes, solicitante_ref | 🔒 interno | Aprueba el rol que corresponde a la criticidad; el solicitante no se aprueba a sí mismo. |
| F02 | Evaluador de terceros → Decisión de contratación | Informe de condiciones | vendor_id, risk_id, condition, status | 🔒 interno | Compras verifica las condiciones antes de adjudicar. |
| F10 | Aprobador delegado → Decisión de contratación | Excepción aprobada | vendor_id, motivo, aprobador_ref, vence_dia | 🔒 interno | Solo el comité la da, con motivo y vencimiento; vencida, vuelven las condiciones. |
| F04 | Evaluador de terceros → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"vendor_id": "V-01", "service_id": "S-01", "data_class": "confidencial", "subprocessor_ref": "SP-01", "risk_id": "R-01", "condition": "plan de recuperación", "status": "pendiente"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos (365 días de antigüedad máxima de la evidencia de un servicio crítico, 90 días de vencimiento de una aprobación extraordinaria y los topes de 730 y 180 días que usan las pruebas) son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Nivel por criticidad | `por criticidad` | Evaluador de terceros | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-6: evaluar y revisar los riesgos de la cadena de suministro asociados a los proveedores y al servicio que prestan; la guía dice que la revisión puede hacerla la organización o un tercero independiente. Cobertura parcial: no fija niveles de profundidad (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-9: identificar los componentes y las funciones críticos con un análisis de criticidad; la guía dice que no todos los componentes o servicios necesitan protecciones significativas y que el análisis prioriza las actividades de protección. Cobertura parcial: trata de componentes y funciones del sistema, no de la profundidad con que se evalúa a un proveedor (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-3(1): evaluar los riesgos de la cadena de suministro y actualizar la evaluación ante cambios significativos. Cobertura parcial: no habla de niveles de evaluación (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST CSF 2.0](https://www.nist.gov/cyberframework) · GV.SC-04 e ID.RA-10: los proveedores se conocen y se priorizan por criticidad, y los proveedores críticos se evalúan antes de la adquisición (contrastada con el texto de NIST CSWP 29, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [NIS2 (Directiva (UE) 2022/2555)](https://eur-lex.europa.eu/eli/dir/2022/2555/oj) · Artículo 21, apartados 2, letra d, y 3: las medidas de seguridad de la cadena de suministro tienen en cuenta las vulnerabilidades específicas de cada proveedor y la calidad de sus productos y prácticas de ciberseguridad. Cobertura parcial: no fija niveles de evaluación (contrastada con el texto en español, leído el 2026-12-23 en EUR-Lex; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json; aplica a entidades esenciales e importantes); [DORA (Reglamento (UE) 2022/2554)](https://eur-lex.europa.eu/eli/reg/2022/2554/oj) · Artículo 28, apartados 1 y 4: la gestión del riesgo de terceros sigue el principio de proporcionalidad según la importancia del servicio, y antes de contratar la entidad evalúa si el servicio sustenta una función esencial o importante (contrastada con el texto en español, leído el 2026-12-23 en EUR-Lex; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json; aplica a entidades financieras) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Vigencia de la evidencia | `según criticidad; 365 días para un servicio crítico` | Evaluador de terceros | [NIST SP 800-161 Rev.1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) · SR-6 (guía C-SCRM): aplicar la información del proveedor con un conjunto uniforme de factores base y criterios, para comparar entre proveedores y en el tiempo; considerar la calidad de la información (relevancia, completitud, exactitud) y documentar las fuentes de referencia. Cobertura parcial: no fija una antigüedad máxima (contrastada con el texto del PDF de SP 800-161 Rev. 1 Upd. 1, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-3(1): actualizar la evaluación de riesgos de la cadena de suministro cuando haya cambios significativos en la cadena o en el sistema. Cobertura parcial: no dice cuánto puede envejecer la evidencia; los 365 días y el tope de 730 son del laboratorio (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V02 |
| Aprobación delegada | `por criticidad; condiciones cumplidas antes de adjudicar` | Decisión de contratación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-4: incluir en el contrato de adquisición los requisitos de seguridad, la asignación de responsabilidades y los criterios de aceptación. Cobertura parcial: trata del contenido del contrato, no de quién aprueba la adjudicación según la criticidad (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-7: responder a los hallazgos según la tolerancia al riesgo de la organización; la guía admite aceptar el riesgo con la justificación adecuada. Cobertura parcial: no dice quién aprueba (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [DORA (Reglamento (UE) 2022/2554)](https://eur-lex.europa.eu/eli/reg/2022/2554/oj) · Artículo 28, apartado 2: el órgano de dirección revisa periódicamente los riesgos detectados en los acuerdos que sustentan funciones esenciales o importantes. Cobertura parcial: no fija quién aprueba cada adjudicación (contrastada con el texto en español, leído el 2026-12-23 en EUR-Lex; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json; aplica a entidades financieras) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros de auditoría establecen qué evento ocurrió, cuándo, dónde, su origen, su resultado y la identidad de los sujetos u objetos asociados; la guía pide considerar los riesgos de privacidad que puede revelar el registro. Cobertura parcial: dice qué debe contener un registro, no qué excluir (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Independencia de la evidencia | `de un tercero independiente para un servicio crítico` | Evaluador de terceros | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-6: la guía dice que la revisión puede hacerla la organización o un tercero independiente y que considera procesos y controles documentados. Cobertura parcial: permite la revisión independiente; no la exige para los servicios críticos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [CSA CCM y STAR](https://cloudsecurityalliance.org/research/cloud-controls-matrix) · el formulario STAR Nivel 1 es una autoevaluación del proveedor, y STAR distingue la autoevaluación del aseguramiento independiente de un tercero. Cobertura parcial: describe la diferencia, no exige uno u otro (contrastada con las páginas públicas del CCM y de STAR, leídas el 2026-12-23; no se descargó el CCM ni el texto de sus controles); [OSA SP-042 Third Party Risk Management](https://www.opensecurityarchitecture.org/patterns/sp-042/) · T-42-005, cuestionario de apariencia: las respuestas describen la intención de la política y no la realidad operativa, y crean una falsa seguridad (CA-02, CA-07, SR-06) (contrastada con la tarjeta local osa/patterns/sp-042.md, licencia CC BY-SA 4.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Alcance de la evidencia | `el del servicio contratado` | Evaluador de terceros | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-9: definir y documentar la supervisión de la organización y los roles y responsabilidades de usuario respecto de los servicios externos; la guía incluye los roles de seguridad y los acuerdos de nivel de servicio. Cobertura parcial: no dice que la evidencia deba cubrir el servicio contratado (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [CSA CCM y STAR](https://cloudsecurityalliance.org/research/cloud-controls-matrix) · el CCM define los roles de seguridad entre el proveedor de nube y el cliente, para entender y asignar responsabilidades (responsabilidad compartida). Cobertura parcial: no trata del alcance de un informe (contrastada con las páginas públicas del CCM y de STAR, leídas el 2026-12-23; no se descargó el CCM ni el texto de sus controles) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Canal autenticado del proveedor | `obligatorio` | Evaluador de terceros | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-8: identificar y autenticar de forma única a los usuarios no organizacionales o a los procesos que actúan en su nombre. Cobertura parcial: el control trata de accesos a los sistemas de la organización; exigir una cuenta nominal del proveedor para aportar evidencia es la aplicación del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Acceso restringido a la evidencia | `solo quien la necesita` | Repositorio de evidencia | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el mínimo privilegio: solo los accesos autorizados que las personas necesitan para sus tareas. Cobertura parcial: el control es sobre los sistemas de la organización; aplicarlo a los informes del proveedor es la lectura del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema. Cobertura parcial: no habla de informes de proveedores (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Integridad de la evidencia guardada | `huella y versión` | Repositorio de evidencia | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7: emplear herramientas de verificación de integridad para detectar cambios no autorizados en la información; la guía menciona las sumas criptográficas. Cobertura parcial: no habla de versiones ni de la evidencia de proveedores (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Listado de subencargados | `completo, con país y servicio` | Evaluador de terceros | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-6: la guía incluye, entre lo que se evalúa del proveedor, su capacidad para evaluar a sus proveedores y contratistas subordinados de segundo y tercer nivel. Cobertura parcial: no pide un listado de subencargados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [EBA GL/2019/02 (externalización)](https://www.eba.europa.eu/regulation-and-policy/internal-governance/guidelines-on-outsourcing-arrangements) · Apartado 67: si el proveedor puede subexternalizar funciones críticas, considerar sus riesgos, incluido el subcontratista en un tercer país, y que las cadenas largas reducen la capacidad de supervisión. Cobertura parcial: describe qué considerar, no un listado (contrastada con el texto del informe final en PDF, leído el 2026-12-23; fuente no registrada: eba.europa.eu no figura en sources.json; aplica a entidades de crédito y de pago); [DORA (Reglamento (UE) 2022/2554)](https://eur-lex.europa.eu/eli/reg/2022/2554/oj) · Artículo 29, apartado 2: ponderar los riesgos de la posible subcontratación de servicios que sustentan funciones esenciales o importantes, en particular con un subcontratista en un tercer país. Cobertura parcial: no fija el contenido del listado (contrastada con el texto en español, leído el 2026-12-23 en EUR-Lex; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json; aplica a entidades financieras) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Evidencia de recuperación del servicio crítico | `exigida para un servicio crítico` | Evaluador de terceros | [DORA (Reglamento (UE) 2022/2554)](https://eur-lex.europa.eu/eli/reg/2022/2554/oj) · Artículo 28, apartado 8 y artículo 29, apartado 2: para servicios que sustentan funciones esenciales o importantes, la entidad define estrategias de salida y planes de transición, y pondera la insolvencia del proveedor y la recuperación urgente de sus datos. Cobertura parcial: trata de la salida de la entidad, no de la evidencia de recuperación que el proveedor aporta (contrastada con el texto en español, leído el 2026-12-23 en EUR-Lex; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json; aplica a entidades financieras); [EBA GL/2019/02 (externalización)](https://www.eba.europa.eu/regulation-and-policy/internal-governance/guidelines-on-outsourcing-arrangements) · Apartado 68, letra e: definir el nivel adecuado de protección de la confidencialidad de los datos, de la continuidad de las actividades externalizadas y de la integridad y trazabilidad de datos y sistemas. Cobertura parcial: no pide evidencia de recuperación (contrastada con el texto del informe final en PDF, leído el 2026-12-23; fuente no registrada: eba.europa.eu no figura en sources.json; aplica a entidades de crédito y de pago) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Respuesta mínima al solicitante y proveedor | `correlation_id, decisión y reason_code` | Evaluador de terceros | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para corregir sin revelar información que se pueda explotar, y revelarlos solo a quien se defina. Cobertura parcial: no habla de evaluaciones de proveedores; el canal de respuesta mínimo es una decisión de diseño (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Vencimiento de la aprobación extraordinaria | `90 días; tope de 180` | Aprobador delegado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-7: responder según la tolerancia al riesgo de la organización y aceptar el riesgo con la justificación adecuada. Cobertura parcial: no pide que una aceptación venza; los 90 días y el tope de 180 son del laboratorio (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
| Motivo de la aprobación extraordinaria | `obligatorio` | Aprobador delegado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-7: aceptar el riesgo con la justificación o el fundamento adecuados. Respalda que la excepción lleve un motivo; el control no fija su contenido (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V14 |
| Campos del evento de decisión | `nueve campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué evento ocurrió, cuándo, dónde, su origen, su resultado y la identidad de los sujetos u objetos asociados. Cobertura parcial: los nueve campos son un criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría para los tipos de evento definidos, con el contenido que fija AU-3. Cobertura parcial: qué decisiones se auditan es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V15 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov de SP 800-53 no se leyó. De NIST SP 800-161 Rev. 1 Upd. 1 se leyó el PDF en nvlpubs.nist.gov (la página de csrc.nist.gov solo trae la ficha) en lo que dice de SR-6, RA-9, SA-4 y SA-9, y del CSF 2.0 (NIST CSWP 29, también en nvlpubs.nist.gov) el texto de GV.SC y de ID.RA-10; nvlpubs.nist.gov no figura en `sources.json`, y las cláusulas lo dicen. DORA (artículos 28 y 29) y NIS2 (artículo 21) se leyeron en español en EUR-Lex, y las directrices de la EBA sobre externalización (EBA/GL/2019/02, apartados 64 a 73) en el PDF del informe final; esos enlaces tampoco están en `sources.json`. DORA y las directrices de la EBA aplican a entidades financieras y NIS2 a entidades esenciales e importantes: no son un requisito general. De CSA se leyeron las páginas públicas del CCM y de STAR, no el texto de sus controles ni el del CAIQ. ISO/IEC 27036 es una norma de pago: no se leyó y no se marca como contrastada. SR-5 (estrategias de adquisición) se retiró de «Aprobación delegada»: trata de compras filtradas, embalaje y distribución controlada, no de quién aprueba. SA-4 se conserva con cobertura parcial: trata del contenido del contrato. PS-7 (personal externo) se leyó y no se usa: trata de los requisitos de seguridad del personal del proveedor y del aviso de bajas de quien tiene credenciales, que corresponde al contrato y a la identidad.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Nivel por criticidad | CSF GV.SC-04 pide priorizar a los proveedores por criticidad e ID.RA-10 evaluar a los críticos antes de la adquisición; RA-9 dice que no todo componente necesita protecciones significativas; NIS2 21(3) pide tener en cuenta las vulnerabilidades de cada proveedor. Ninguna fija niveles de profundidad ni que el evaluador, y no el solicitante, determine la criticidad: esa parte es el diseño del patrón |
| Vigencia de la evidencia | **Hipótesis (valor).** La guía C-SCRM de SR-6 pide un conjunto uniforme de factores y considerar la calidad y las fuentes de la información; RA-3(1) pide actualizar la evaluación ante cambios. Ninguna fuente leída fija una antigüedad máxima. Los 365 días (el doble para un servicio no crítico) y el tope de 730 son del laboratorio |
| Aprobación delegada | **Hipótesis.** SA-4 trata del contenido del contrato, RA-7 de responder según la tolerancia al riesgo y DORA 28(2) de la revisión periódica por el órgano de dirección; ninguna dice quién aprueba cada adjudicación según la criticidad |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe contener un registro y menciona los riesgos de privacidad del registro, no qué excluir |
| Independencia de la evidencia | **Hipótesis.** SR-6 permite que la revisión la haga un tercero independiente; CSA distingue la autoevaluación de STAR Nivel 1 del aseguramiento de un tercero; OSA describe el cuestionario de apariencia. Ninguna exige un tercero para los servicios críticos |
| Alcance de la evidencia | **Hipótesis.** SA-9 pide documentar roles y responsabilidades sobre los servicios externos y CSA habla de responsabilidad compartida; ninguna trata de que el informe cubra el servicio contratado |
| Canal autenticado del proveedor | **Parcial.** IA-8 pide identificar y autenticar de forma única a los usuarios no organizacionales; el control es sobre los accesos a los sistemas, y la cuenta del proveedor para aportar evidencia es la aplicación del patrón |
| Acceso restringido a la evidencia | **Parcial.** AC-6 y AC-3 piden mínimo privilegio y hacer cumplir las autorizaciones; aplicarlos a los informes del proveedor es la lectura del patrón |
| Integridad de la evidencia guardada | **Hipótesis.** SI-7 pide verificar la integridad de la información y menciona las sumas criptográficas; no habla de versiones ni de evidencia de proveedores |
| Listado de subencargados | **Hipótesis.** SR-6 incluye la capacidad del proveedor de evaluar a sus subordinados, EBA 67 y DORA 29(2) piden ponderar la subcontratación; ninguna pide un listado con país y servicio |
| Evidencia de recuperación del servicio crítico | **Hipótesis.** DORA 28(8) y 29(2) piden estrategias de salida y ponderar la recuperación de datos tras una insolvencia, y EBA 68(e) definir el nivel de continuidad; ninguna pide que el proveedor aporte evidencia de su recuperación |
| Respuesta mínima al solicitante y proveedor | **Hipótesis.** SI-11 pide mensajes de error sin información explotable; no habla de evaluaciones de proveedores |
| Vencimiento de la aprobación extraordinaria | **Hipótesis (valor).** RA-7 admite aceptar el riesgo con justificación; ninguna fuente leída pide que la aceptación venza. Los 90 días y el tope de 180 son del laboratorio |
| Motivo de la aprobación extraordinaria | RA-7 incluye aceptar el riesgo con la justificación o el fundamento adecuados. Respalda que la excepción lleve un motivo; el contenido del motivo es de la organización |
| Campos del evento de decisión | **Hipótesis (valor).** AU-3 y AU-12 dicen qué debe contener un registro y que se genere; los nueve campos y qué decisiones auditar son criterio del patrón |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Nivel por criticidad | `por criticidad` | la profundidad de la evaluación depende de la criticidad del servicio y de los datos, y la fija el evaluador con la clase de dato y el impacto, no el solicitante | Un proveedor crítico recibe una revisión básica, o todos reciben la misma, y los riesgos del servicio crítico quedan sin ver. | Una clasificación demasiado alta lleva a todos al nivel profundo, satura al evaluador y empuja a la gente a saltarse la evaluación. | V01 |
| Vigencia de la evidencia | `según criticidad; 365 días para un servicio crítico` | la evidencia está vigente según la criticidad: para un servicio crítico, no más antigua que el máximo fijado; para uno menor, el doble | Se decide con un informe que ya no describe al proveedor, como el de tres años de antigüedad del relato. | Exigir evidencia muy reciente puede ser impracticable para proveedores que se auditan una vez al año. | V02 |
| Aprobación delegada | `por criticidad; condiciones cumplidas antes de adjudicar` | la aprobación sigue la criticidad: compras aprueba un servicio no crítico y el comité uno crítico; las condiciones se verifican antes de adjudicar | Se contrata sin autoridad o sin condiciones cumplidas. | Una aprobación muy alta retrasa contratos de bajo riesgo y empuja a fraccionar o a esquivar el proceso. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido de sesión ni de los informes del proveedor | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Independencia de la evidencia | `de un tercero independiente para un servicio crítico` | para un servicio crítico la evidencia procede de un tercero independiente; una autodeclaración del proveedor no basta | Un cuestionario autocompletado se acepta como si fuera una verificación. | Exigir un informe independiente a todos excluye a proveedores pequeños sin auditoría; por eso solo rige para un servicio crítico. | V05 |
| Alcance de la evidencia | `el del servicio contratado` | la evidencia cubre el servicio, la región y los datos que se contratan; la de otro servicio o de otro alcance no sirve | Un informe de otro producto del proveedor respalda un servicio que nadie evaluó. | Rechazar todo informe con un alcance parcial detiene evaluaciones; se compensa con una condición de ampliar el alcance. | V06 |
| Canal autenticado del proveedor | `obligatorio` | el proveedor aporta cuestionario y evidencia con una cuenta nominal y autenticada, no por correo ni por un enlace anónimo | Alguien se hace pasar por el proveedor y aporta o altera evidencia. | Obligar a cuentas nominales retrasa a proveedores que ya responden por otro canal; se compensa con una cuenta de laboratorio por proveedor. | V07 |
| Acceso restringido a la evidencia | `solo quien la necesita` | los informes y cuestionarios solo los leen el evaluador y el auditor; el resto del solicitante ve el resultado, no la evidencia | Los informes de seguridad del proveedor, que suelen estar bajo confidencialidad, los lee quien no debe. | Un acceso demasiado cerrado impide que Compras o Legal vean una condición; se compensa con el resultado y las condiciones, sin la evidencia. | V08 |
| Integridad de la evidencia guardada | `huella y versión` | cada informe guardado lleva una huella y una versión; reemplazarlo exige una versión nueva y deja la decisión por revisar | Se sustituye el informe después de decidir y la decisión queda apoyada en un documento distinto. | Exigir una versión nueva por cada corrección menor añade trabajo; se compensa con una versión por cada reemplazo y no por cada lectura. | V09 |
| Listado de subencargados | `completo, con país y servicio` | el proveedor declara a todos sus subencargados con su referencia, su país y el servicio que prestan | Un subencargado desconocido trata los datos sin que nadie lo haya evaluado. | Un listado muy detallado, hasta el último componente, es inviable y el proveedor deja de actualizarlo. | V10 |
| Evidencia de recuperación del servicio crítico | `exigida para un servicio crítico` | un servicio crítico sin evidencia de recuperación queda con una condición pendiente y no se adjudica hasta cerrarla | Se contrata un servicio que, si falla dos días, nadie sabe cómo se recupera. | Exigir una prueba de recuperación a cualquier servicio frena contratos que no la necesitan; por eso rige solo para un servicio crítico. | V11 |
| Respuesta mínima al solicitante y proveedor | `correlation_id, decisión y reason_code` | la respuesta al solicitante y al proveedor trae solo el identificador de correlación, la decisión y el código de motivo; el detalle va al registro | El proveedor conoce los criterios y los hallazgos internos del evaluador y adapta la evidencia a ellos. | Una respuesta demasiado parca obliga al proveedor a pedir aclaraciones; se compensa con un código de motivo y una consulta al evaluador. | V12 |
| Vencimiento de la aprobación extraordinaria | `90 días; tope de 180` | la aprobación extraordinaria lleva un vencimiento; vencida, vuelven las condiciones y no se puede adjudicar con ellas pendientes | Una excepción sin plazo se convierte en un permiso permanente para contratar con condiciones sin cumplir. | Un plazo muy corto obliga a renovar la excepción a cada rato y se vuelve un trámite sin lectura. | V13 |
| Motivo de la aprobación extraordinaria | `obligatorio` | la aprobación extraordinaria lleva un motivo y queda registrada la persona que la aprobó | Se aprueba una excepción sin saber después quién la dio ni por qué. | Pedir un motivo largo se llena con texto de relleno; se compensa con un motivo corto y verificable. | V14 |
| Campos del evento de decisión | `nueve campos` | cada decisión deja un evento con sello de tiempo, correlación, sujeto, decisión, motivo, versión de política, operación y objeto, y con el aprobador cuando lo hay | No se puede demostrar qué decisión se tomó, quién la tomó ni por qué. | Más campos aumentan el volumen y el riesgo de guardar datos sensibles; los nueve son identificadores y no contenido. | V15 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Evaluador de terceros | [Parámetros del componente](config.yaml) | [Nivel por criticidad](Validacion.md#v01)<br>[Vigencia de la evidencia](Validacion.md#v02)<br>[Independencia de la evidencia](Validacion.md#v05)<br>[Alcance de la evidencia](Validacion.md#v06)<br>[Canal autenticado del proveedor](Validacion.md#v07)<br>[Listado de subencargados](Validacion.md#v10)<br>[Evidencia de recuperación del servicio crítico](Validacion.md#v11)<br>[Respuesta mínima al solicitante y proveedor](Validacion.md#v12) |
| Repositorio de evidencia | [Parámetros del componente](config.yaml) | [Acceso restringido a la evidencia](Validacion.md#v08)<br>[Integridad de la evidencia guardada](Validacion.md#v09) |
| Decisión de contratación | [Parámetros del componente](config.yaml) | [Aprobación delegada](Validacion.md#v03) |
| Aprobador delegado | [Parámetros del componente](config.yaml) | [Vencimiento de la aprobación extraordinaria](Validacion.md#v13)<br>[Motivo de la aprobación extraordinaria](Validacion.md#v14) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del evento de decisión](Validacion.md#v15) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_due_diligence_simulado.py`](pruebas/test_due_diligence_simulado.py) | Criterio de V01 a V15 contra un evaluador de terceros simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), y contra variantes defectuosas de `config.yaml`. Los proveedores, las evidencias, los roles y los días son diccionarios y números en memoria con nombres sintéticos; no hay proveedor, SaaS, portal, informe ni persona reales, y ninguna prueba contacta a un proveedor. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1
```

## Operación y escenarios de fallo

- Proveedor que se niega a compartir evidencia: se escala el riesgo y no se adjudica sin un tratamiento aprobado.
- Subencargado desconocido: se pide el listado completo; uno que aparece después en un informe se evalúa de nuevo.
- Urgencia comercial: aprobación extraordinaria del comité con motivo y vencimiento; vencida, vuelven las condiciones.
- Evidencia vencida o autodeclarada en un servicio crítico: se rechaza y se pide una vigente o de un tercero independiente.
- Informe reemplazado después de decidir: la decisión queda por revisar hasta evaluar la versión nueva.
- Servicio crítico sin evidencia de recuperación: queda una condición pendiente y no se adjudica hasta cerrarla.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; SP 800-161, el CSF 2.0, DORA, NIS2 y las directrices de la EBA con su texto (leído en hosts que no figuran en `sources.json`); CSA solo con sus páginas públicas. ISO/IEC 27036 no se leyó. OWASP API Security no aplica a este patrón, que no es una API.
- **Aplicabilidad:** DORA y las directrices de la EBA aplican a entidades financieras y NIS2 a entidades esenciales e importantes; fuera de ellas son contexto, no requisito. Las citas dicen qué texto se leyó; no afirman que el patrón cumpla esas normas.
- **Valores:** los 365 días de antigüedad de la evidencia, los 90 días de vencimiento de la excepción, sus topes y todos los valores de `config.yaml` son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo y no toca ningún proveedor.
- **Lo que declara el proveedor:** el patrón no puede comprobar desde dentro que el listado de subencargados esté completo ni que un informe sea auténtico; V05, V06 y V10 prueban que el control exista, y leer los informes reales y contrastar al proveedor sigue siendo manual.
- **Dependencias:** la evidencia técnica de la seguridad del producto (pruebas de seguridad, SBOM, ciclo de desarrollo seguro) pertenece al dominio 07 y no se modela; el riesgo de concentración, las cláusulas del contrato y la gestión continua del proveedor son de otros patrones de este dominio; la identidad real del proveedor, del dominio 04, y la delegación del comité, del dominio 01, quedan fuera.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.
- **OSA:** SP-042 se leyó; ver «Estándares y fundamentos técnicos».
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Clasificar los servicios por criticidad (clase de dato e impacto) y fijar quién la determina.
2. Definir la antigüedad máxima de la evidencia, qué se acepta como evidencia independiente y cómo se verifica el alcance.
3. Dar al proveedor una cuenta nominal para aportar la evidencia y restringir quién la lee.
4. Integrar con Compras las condiciones antes de adjudicar, el rol que aprueba por criticidad y la excepción con motivo y vencimiento.
5. Definir la respuesta mínima al proveedor y los nueve campos del evento, sin credenciales ni tokens.
6. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SR-6, RA-3(1), RA-9, SA-9, SA-4, RA-7, IA-8, AC-6, AC-3, SI-7, SI-11, AU-3 y AU-12. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov no se leyó. SR-5 se retiró de los parámetros (trata de estrategias de adquisición, no de aprobar) y PS-7 se leyó y no se usa.
- [NIST SP 800-161 Rev. 1 Upd. 1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final): se leyó el PDF en nvlpubs.nist.gov (host no registrado en `sources.json`) en la guía C-SCRM de SR-6, RA-9, SA-4 y SA-9.
- [NIST CSF 2.0](https://www.nist.gov/cyberframework): se leyó el texto de GV.SC-01 a GV.SC-10 e ID.RA-10 en el PDF de NIST CSWP 29 (nvlpubs.nist.gov, host no registrado).
- [DORA, Reglamento (UE) 2022/2554](https://eur-lex.europa.eu/eli/reg/2022/2554/oj): artículos 28 y 29, leídos en español en EUR-Lex (fuente no registrada). Aplica a entidades financieras.
- [NIS2, Directiva (UE) 2022/2555](https://eur-lex.europa.eu/eli/dir/2022/2555/oj): artículo 21, apartados 2 y 3, leídos en español en EUR-Lex (fuente no registrada). Aplica a entidades esenciales e importantes.
- [EBA GL/2019/02 sobre externalización](https://www.eba.europa.eu/regulation-and-policy/internal-governance/guidelines-on-outsourcing-arrangements): apartados 64 a 73 (evaluación del riesgo y diligencia debida), leídos en el PDF del informe final (fuente no registrada). Aplica a entidades de crédito y de pago.
- [CSA CCM y STAR](https://cloudsecurityalliance.org/research/cloud-controls-matrix): se leyeron las páginas públicas del CCM y de STAR; no se leyó el CAIQ ni el texto de los controles. `cloudsecurityalliance.org` sí figura en `sources.json`.
- [OSA SP-042 Third Party Risk Management](../../../../osa/patterns/sp-042.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-042/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta local. Correspondencia: T-42-005 (cuestionario de apariencia; CA-02, CA-07, SR-06) con «Independencia de la evidencia» (V05) y «Vigencia de la evidencia» (V02); T-42-009 (cambio de subencargado sin aviso; SR-03, SR-05, SA-09) con «Listado de subencargados» (V10), que solo cubre la declaración inicial y no el aviso de cambios; T-42-011 (incumplimiento de certificaciones; CA-07, SR-06, SA-04) con V02; T-42-004 (insolvencia o salida del proveedor; CP-02, SA-04, PM-09) con V11, solo en la parte de recuperación. SP-042 también trata el monitoreo continuo, el contrato, el aviso de incidentes y la salida: quedan fuera de este patrón. SP-042 trae AC-03 y AC-06 para el acceso excesivo del tercero a los sistemas (T-42-008), no para el acceso a su evidencia, y no trae RA-07, RA-09, IA-08, SI-07, SI-11, AU-03 ni AU-12; así que el nivel por criticidad por clase de dato, el canal del proveedor, el resguardo de la evidencia y la excepción con vencimiento no tienen contraparte en OSA.
- Los demás valores (plazos, vencimientos, nivel de revisión y campos del evento) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
