# Revisión de nuevo flujo de datos sensibles

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Un cambio que agrega un flujo de datos sensibles o cruza un límite de confianza se revisa antes de construirse y deja sus decisiones en el backlog.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-22, citas leídas contra la fuente por un agente y revisión independiente de las citas aprobada; sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Revisión independiente de citas por agente: aprobada el 2026-12-22 (tanda 3 de la ola 1, [informe](../../../../.atlas/decisiones/evidencia/ola-07/revisiones/2026-12-22-021601-review.md)); revisión humana pendiente |
| Alcance | Disparo de la revisión, diagrama del flujo, decisión de diseño y traslado de criterios de aceptación al backlog |
| Fuera de alcance | Pruebas de seguridad de la implementación y respuesta a incidentes |

## Aplicabilidad

**Úsalo cuando:** los cambios que mueven datos sensibles a nuevos destinos se descubren al auditar o tras un incidente.

**No lo uses (o adáptalo) cuando:** los cambios son menores, sin datos sensibles ni límites nuevos.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un equipo agrega un proveedor externo de análisis para «mejorar la experiencia» y le envía el correo y el documento del cliente. Nadie de seguridad lo revisó: el proveedor no tenía contrato de tratamiento de datos y la transferencia solo se descubrió un año después en una auditoría.

**La idea.** Un cambio que cruza un límite de confianza o agrega datos sensibles dispara una revisión. El equipo presenta un diagrama versionado; el arquitecto valida destinatario, propósito, autenticación y minimización, y las decisiones quedan como una decisión de arquitectura con criterios de aceptación que entran al backlog.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se solicita la revisión del flujo**

El product owner describe el flujo con un DFD y la clasificación de los datos.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph PO["Product owner<br/>&nbsp;"]
  A["👤 Product owner<br/>cambio aún no revisado"]
  DFD[/"🧭 Diagrama de flujo de datos"/]
 end
 subgraph SEG["Arquitectura de seguridad<br/>&nbsp;"]
  B["🛡️ Arquitecto de seguridad<br/>destino, propósito, minimización"]
 end
 A -->|"F05 · adjuntar DFD"| DFD
 A -->|"F01 · propuesta de cambio con diagrama"| B
 B -->|"F03 · resultado"| A
 style PO fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style SEG fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Product owner → Diagrama de flujo de datos | Entrega de diseño | dfd_ref, límites | 🔒 interno | Se exige el DFD con límites de confianza |
| F01 | Product owner → Arquitecto de seguridad | Diagrama de flujo y propuesta versionados | change_id, asset, boundary, classification | 🔒 interno | El arquitecto valida destinatario, propósito, flujo, autenticación y minimización antes de aprobar. |
| F03 | Arquitecto de seguridad → Product owner | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Seguridad revisa límites y controles**

Se revisan límites de confianza, cifrado, acceso y retención del nuevo flujo.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SEG["Arquitectura de seguridad<br/>&nbsp;"]
  B["🛡️ Arquitecto de seguridad<br/>destino, propósito, minimización"]
  CLA[("🏷️ Clasificación de los datos")]
 end
 B -->|"F06 · confirmar la clasificación"| CLA
 style SEG fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Arquitecto de seguridad → Clasificación de los datos | Consulta de clasificación | data_class | 🔒 interno | La clasificación la define el dueño de los datos |

**3. Se decide y se registra en el backlog**

Los controles exigidos pasan al backlog; la aceptación de riesgo la hace la autoridad.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SEG["Arquitectura de seguridad<br/>&nbsp;"]
  B["🛡️ Arquitecto de seguridad<br/>destino, propósito, minimización"]
  AUT{{"✅ Autoridad de aceptación"}}
 end
 subgraph BAC["Backlog y decisión<br/>&nbsp;"]
  C[("⚙️ Backlog y decisión<br/>criterios de aceptación")]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F07 · riesgo residual a aceptar"| AUT
 B -->|"F02 · decisión y criterios"| C
 B -.->|"F04 · decisión y correlación"| L
 style SEG fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style BAC fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Arquitecto de seguridad → Autoridad de aceptación | Solicitud de decisión | riesgo, tratamiento | 🔒 interno | Solo la autoridad acepta |
| F02 | Arquitecto de seguridad → Backlog y decisión | Decisión de arquitectura y criterios de aceptación | adr_id, control_ref, test_ref, owner | 🔒 interno | El dueño comprueba que los criterios entran al backlog con pruebas asociadas. |
| F04 | Arquitecto de seguridad → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟨 Gobierno y decisión · 🟪 Datos · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F07 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Product owner<br/>cambio aún no revisado
 participant n_DFD as 🧭 Diagrama de flujo de datos
 participant n_B as 🛡️ Arquitecto de seguridad<br/>destino, propósito, minimización
 participant n_CLA as 🏷️ Clasificación de los datos
 participant n_AUT as ✅ Autoridad de aceptación
 participant n_C as ⚙️ Backlog y decisión<br/>criterios de aceptación
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se solicita la revisión del flujo
 n_A->>n_DFD: F05 · adjuntar DFD
 n_A->>n_B: F01 · propuesta de cambio con diagrama
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_CLA: 2. Seguridad revisa límites y controles
 n_B->>n_CLA: F06 · confirmar la clasificación
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se decide y se registra en el backlog
 n_B->>n_AUT: F07 · riesgo residual a aceptar
 n_B->>n_C: F02 · decisión y criterios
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
 subgraph S1["1 · Detectar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Disparador de revisión"]:::ctl
  c1_2["DFD con límites en la propuesta"]:::ctl
  c1_3["Clasificación confirmada por el dueño del dato"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3
 end
 subgraph S2["2 · Documentar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Evidencia de diseño"]:::ctl
  c2_2["Criterios de la revisión del destino"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Excepciones"]
  direction TB
  sp3[" "]:::sep
  c3_1["Excepciones autorizadas"]:::ctl
  c3_2["Aceptación del riesgo residual por la autoridad"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Datos sensibles enviados a un tercero sin base"]:::amen
  g1_2["Cambios aprobados sin dejar rastro de la decisión"]:::amen
  g1_3["La decisión no se implementa"]:::amen
  g1_4["Excepción sin autorización que salta la revisión"]:::amen
  g1_5["El diagrama omite al destinatario o un límite"]:::amen
  g1_6["Un dato sensible se declara con una clase menor"]:::amen
  g1_7["Alguien sin autoridad acepta el riesgo residual"]:::amen
  g1_8["La revisión aprueba sin comprobar el destino"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SA-8"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · RA-3"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SA-17"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · PL-8"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · RA-2"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · CA-5"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · CA-6"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · SA-9"]:::fund
  g2_9["OWASP Cheat Sheet Series · Threat Modeling"]:::fund
  g2_10["OWASP Cheat Sheet Series · Logging"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Detectar** — _¿El cambio cruza un límite o mueve datos sensibles?_<br>Si falla: cambios sin revisar.
- **2 · Documentar** — _¿Hay diagrama y decisión?_<br>Si falla: decisiones sin rastro.
- **3 · Excepciones** — _¿Quién acepta el riesgo?_<br>Si falla: excepciones informales.
- **4 · Registrar** — _¿Queda trazabilidad?_<br>Si falla: no se puede auditar.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Detectar | Disparador de revisión | [Validacion.md#v01](Validacion.md#v01) |
|  | DFD con límites en la propuesta | [Validacion.md#v05](Validacion.md#v05) |
|  | Clasificación confirmada por el dueño del dato | [Validacion.md#v06](Validacion.md#v06) |
| 2 · Documentar | Evidencia de diseño | [Validacion.md#v02](Validacion.md#v02) |
|  | Criterios de la revisión del destino | [Validacion.md#v08](Validacion.md#v08) |
| 3 · Excepciones | Excepciones autorizadas | [Validacion.md#v03](Validacion.md#v03) |
|  | Aceptación del riesgo residual por la autoridad | [Validacion.md#v07](Validacion.md#v07) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Datos sensibles enviados a un tercero sin base](Validacion.md#v01) · [Cambios aprobados sin dejar rastro de la decisión](Validacion.md#v02) · [La decisión no se implementa](Validacion.md#v02) · [Excepción sin autorización que salta la revisión](Validacion.md#v03) · [El diagrama omite al destinatario o un límite](Validacion.md#v05) · [Un dato sensible se declara con una clase menor](Validacion.md#v06) · [Alguien sin autoridad acepta el riesgo residual](Validacion.md#v07) · [La revisión aprueba sin comprobar el destino](Validacion.md#v08)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SA-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · RA-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-17](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PL-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · RA-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-9](README.md#estándares-y-fundamentos-técnicos) · [OWASP Cheat Sheet Series · Threat Modeling](README.md#estándares-y-fundamentos-técnicos) · [OWASP Cheat Sheet Series · Logging](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | T · Manipulación | El diagrama de la propuesta omite al destinatario externo o un límite y la revisión parte de un modelo incompleto | Sin diagrama con límites no se abre la revisión y el arquitecto lo compara con el cambio | DFD con límites en la propuesta | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F01 | I · Divulgación de información | Datos sensibles enviados a un tercero sin base | Revisión obligatoria ante un límite nuevo | Disparador de revisión | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | R · Repudio | Cambios aprobados sin dejar rastro de la decisión | Decisión y diagrama versionados | Evidencia de diseño | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F01 | I · Divulgación de información | La revisión se abre y aprueba el flujo sin comprobar al destinatario, el propósito, la autenticación ni la minimización | La decisión registra una respuesta para cada criterio | Criterios de la revisión del destino | [V08](Validacion.md#v08) | guía manual, no ejecutado |
| F06 | T · Manipulación | Un dato sensible se declara con una clase menor y no dispara la revisión | La clase la confirma el dueño del dato y los cambios de clase se registran | Clasificación confirmada por el dueño del dato | [V06](Validacion.md#v06) | guía manual, no ejecutado |
| F07 | E · Elevación de privilegios | Alguien sin autoridad acepta el riesgo residual de un cambio | Solo la autoridad designada acepta y deja su identidad, fecha y motivo | Aceptación del riesgo residual por la autoridad | [V07](Validacion.md#v07) | guía manual, no ejecutado |
| F02 | R · Repudio | La decisión no se implementa | Criterios con responsable y prueba | Evidencia de diseño | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Excepción sin autorización que salta la revisión | Excepciones autorizadas y registradas | Excepciones autorizadas | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

Todos los flujos tienen al menos una fila STRIDE. La fila de F03 («la respuesta revela por qué falló la validación») es el texto de la plantilla común que comparten 79 patrones de la biblioteca; no se modificó y su relación con la revisión de un flujo es débil.

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) de las filas nuevas.**

| Flujo | Criterio | Razón |
|---|---|---|
| F01 · propuesta de cambio con diagrama (fila I nueva) | Cruza un límite de confianza y toca datos sensibles | Va del product owner (zona no confiable para la revisión) al arquitecto. La fila nueva trata lo que la revisión comprueba, no solo que se dispare. |
| F05 · adjuntar DFD | Toca datos sensibles (lectura del patrón) | Ambos extremos están en la zona «Product owner», así que el diagrama no muestra un límite. El DFD es la única descripción de adónde van los datos sensibles; si omite un destinatario, la revisión no lo ve. |
| F06 · confirmar la clasificación | Toca datos sensibles | Ambos extremos están en la zona «Arquitectura de seguridad». La clase del dato decide si el cambio dispara la revisión. |
| F07 · riesgo residual a aceptar | Administrativo y toca identidad | Ambos extremos están en la zona «Arquitectura de seguridad». Quién acepta el riesgo residual define quién responde por él. |

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Product owner → Diagrama de flujo de datos | Entrega de diseño | dfd_ref, límites | 🔒 interno | Se exige el DFD con límites de confianza |
| F01 | Product owner → Arquitecto de seguridad | Diagrama de flujo y propuesta versionados | change_id, asset, boundary, classification | 🔒 interno | El arquitecto valida destinatario, propósito, flujo, autenticación y minimización antes de aprobar. |
| F06 | Arquitecto de seguridad → Clasificación de los datos | Consulta de clasificación | data_class | 🔒 interno | La clasificación la define el dueño de los datos |
| F07 | Arquitecto de seguridad → Autoridad de aceptación | Solicitud de decisión | riesgo, tratamiento | 🔒 interno | Solo la autoridad acepta |
| F02 | Arquitecto de seguridad → Backlog y decisión | Decisión de arquitectura y criterios de aceptación | adr_id, control_ref, test_ref, owner | 🔒 interno | El dueño comprueba que los criterios entran al backlog con pruebas asociadas. |
| F03 | Arquitecto de seguridad → Product owner | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Arquitecto de seguridad → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"change_id": "CH-01", "asset": "datos-cliente", "boundary": "nuevo-tercero", "classification": "confidencial", "adr_id": "ADR-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Disparador de revisión | `nuevo límite de confianza o dato sensible` | Arquitecto de seguridad | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-8 Security and Privacy Engineering Principles, guía: entre los principios, «delineating physical and logical security boundaries»; el control no dice cuándo debe dispararse una revisión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-3 Risk Assessment: pide actualizar la evaluación de riesgos «or when there are significant changes to the system, its environment of operation, or other conditions that may impact the security or privacy state of the system»; no menciona límites de confianza ni destinatarios externos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Evidencia de diseño | `diagrama y decisión versionados` | Arquitecto de seguridad | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-17 Developer Security and Privacy Architecture and Design: pide una especificación y una arquitectura que describan «Accurately and completely» la funcionalidad de seguridad y privacidad requerida y la asignación de controles; la guía dice que SA-17 se dirige a desarrolladores externos y que PL-8 se dirige a los internos. El control no habla de versionar ni de decisiones de arquitectura (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Cheat Sheet Series, Threat Modeling](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html) · «Document each threat's response and turn agreed mitigations into actionable security requirements. Record how the team will implement each mitigation and why it accepts any remaining risk.»; la hoja no habla de versionar ni de ADR; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Excepciones autorizadas | `con responsable y vencimiento` | Arquitecto de seguridad | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-5 Plan of Action and Milestones: pide documentar las acciones de remediación planificadas con hitos; no trata excepciones a una revisión ni quién las autoriza, de modo que la cobertura es parcial (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Cheat Sheet Series, Threat Modeling](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html) · al transferir un riesgo, «document who owns the remaining controls and residual risk»; la hoja no pide un plazo: el vencimiento es criterio del patrón; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [OWASP Cheat Sheet Series, Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · «Data to exclude»: «The following should usually not be recorded directly in the logs, but instead should be removed, masked, sanitized, hashed, or encrypted», con access tokens, authentication passwords, database connection strings y encryption keys and other primary secrets entre los datos listados; la hoja dice «usually» y el patrón lo exige siempre; contrastada con el texto fuente de OWASP; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3 Content of Audit Records: define qué debe contener un registro de auditoría; no trata la exclusión de credenciales (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| DFD con límites en la propuesta | `obligatorio` | Diagrama de flujo de datos | [OWASP Cheat Sheet Series, Threat Modeling](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html) · «it is important that the solution provides a clear view of trust boundaries, data flows, data stores, processes, and the external entities which may interact with the system» y «save them in a form the team can update»; contrastada con el texto fuente de OWASP; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PL-8 Security and Privacy Architectures, guía: las arquitecturas incluyen «information being exchanged across the interfaces, and the protection mechanisms associated with each interface» (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Clasificación confirmada por el dueño del dato | `dueño del dato` | Clasificación de los datos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-2 Security Categorization: pide «Verify that the authorizing official or authorizing official designated representative reviews and approves the security categorization decision», y la guía dice que la categorización se hace con la participación de «information owners or stewards». El control habla de categorizar el sistema y su información; no dice que el dueño de cada dato confirme una clase (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Aceptación del riesgo residual por la autoridad | `solo la autoridad designada` | Autoridad de aceptación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-6 Authorization: pide asignar un funcionario superior como autoridad de autorización, y la guía dice que las autorizaciones incluyen «explicitly accept the risk»; el control trata la autorización de un sistema, no la aceptación del riesgo residual de un cambio (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Cheat Sheet Series, Threat Modeling](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html) · «Record how the team will implement each mitigation and why it accepts any remaining risk.»; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Criterios de la revisión del destino | `destinatario, propósito, autenticación y minimización` | Arquitecto de seguridad | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-9 External System Services: pide exigir que los proveedores de servicios externos «comply with organizational security and privacy requirements»; la guía dice que la relación se documenta y que la responsabilidad de gestionar el riesgo sigue con los «authorizing officials» (funcionarios autorizantes). El control no nombra los cuatro criterios del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PL-8 Security and Privacy Architectures: pide describir «the requirements and approach to be taken for processing personally identifiable information to minimize privacy risk to individuals» (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
<!-- /atlas:parametros -->

### Parámetros sin fundamento normativo

| Parámetro | Valor | Qué se buscó y qué falta |
|---|---|---|
| Disparador de revisión | `nuevo límite de confianza o dato sensible` | RA-3 pide actualizar la evaluación ante cambios significativos y SA-8 habla de delimitar los límites. Ninguna define qué cambio dispara una revisión; que sea un nuevo límite, un destinatario externo o una clase de dato sensible es criterio del patrón |
| Evidencia de diseño | `diagrama y decisión versionados` | SA-17 pide una arquitectura completa y la hoja de Threat Modeling pide registrar cada mitigación y por qué se acepta el riesgo restante. Ninguna pide versionar el diagrama ni una decisión de arquitectura (ADR) |
| Excepciones autorizadas | `con responsable y vencimiento` | CA-5 documenta acciones con hitos; la hoja pide dejar dicho quién es dueño del riesgo al transferirlo. Ninguna trata excepciones a una revisión ni fija un vencimiento |
| DFD con límites en la propuesta | `obligatorio` | La hoja de Threat Modeling pide una vista clara de los límites, flujos y entidades externas y PL-8 habla de la información que cruza las interfaces. Ninguna exige que una propuesta de cambio no se abra sin diagrama |
| Clasificación confirmada por el dueño del dato | `dueño del dato` | RA-2 pide aprobar la categorización y su guía menciona a los dueños de la información. No dice que el dueño de cada dato confirme una clase ni que se registren los cambios de clase |
| Aceptación del riesgo residual por la autoridad | `solo la autoridad designada` | CA-6 asigna una autoridad de autorización de un sistema y la hoja pide registrar por qué se acepta el riesgo restante. Ninguna fija una autoridad para el riesgo residual de un cambio |
| Criterios de la revisión del destino | `destinatario, propósito, autenticación y minimización` | SA-9 pide que los proveedores externos cumplan requisitos de la organización y PL-8 habla de minimizar el riesgo de privacidad. Ninguna nombra los cuatro criterios; la lista es criterio del patrón |

Para el resto, la cláusula contrastada respalda el parámetro como práctica; el valor concreto sigue siendo criterio del patrón.

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Disparador de revisión | `nuevo límite de confianza o dato sensible` | la revisión se dispara por cada nuevo límite de confianza, destinatario externo o clase de dato sensible | Cambios riesgosos que nadie revisa. | Revisar todo cambio satura al equipo de arquitectura y retrasa las entregas. | V01 |
| Evidencia de diseño | `diagrama y decisión versionados` | cada revisión deja un diagrama de flujo y una decisión de arquitectura versionados | Las decisiones solo viven en la memoria de las personas. | Documentar demasiado enlentece; se limita a lo necesario para decidir y auditar. | V02 |
| Excepciones autorizadas | `con responsable y vencimiento` | toda excepción la autoriza quien acepta el riesgo, con motivo y fecha límite | Excepciones informales y permanentes. | Exigir autorización formal retrasa cambios urgentes; se prevé una vía rápida con revisión posterior. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| DFD con límites en la propuesta | `obligatorio` | una propuesta sin diagrama que muestre cada destinatario, dato sensible y límite de confianza no abre la revisión; el arquitecto compara el diagrama con el cambio | La propuesta omite al destinatario externo o un límite en el diagrama y la revisión parte de un modelo incompleto. | Exigir el diagrama completo a cambios pequeños retrasa la propuesta; se acota a los cambios que activan el disparador. | V05 |
| Clasificación confirmada por el dueño del dato | `dueño del dato` | la clase de cada dato del flujo la confirma el dueño del dato y un cambio de clase queda registrado con su identidad | Un dato sensible se declara no sensible, no dispara la revisión y llega a un tercero. | Esperar la confirmación del dueño retrasa la revisión; se fija un plazo de respuesta. | V06 |
| Aceptación del riesgo residual por la autoridad | `solo la autoridad designada` | solo la autoridad designada acepta un riesgo residual y el registro guarda su identidad, la fecha y el motivo | El arquitecto o el product owner aceptan un riesgo que no les corresponde y no hay quien responda. | La autoridad se convierte en cuello de botella; se delega por nivel de riesgo con un suplente. | V07 |
| Criterios de la revisión del destino | `destinatario, propósito, autenticación y minimización` | la decisión registra una respuesta para cada criterio: destinatario (con su contrato o base), propósito, autenticación del canal y minimización de los datos enviados | La revisión se abre y aprueba el flujo sin comprobar al destinatario ni qué datos se envían. | Cuatro respuestas por cambio alargan la revisión; se acotan a los cambios que activan el disparador. | V08 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Arquitecto de seguridad | [Parámetros del componente](config.yaml) | [Disparador de revisión](Validacion.md#v01)<br>[Evidencia de diseño](Validacion.md#v02)<br>[Excepciones autorizadas](Validacion.md#v03)<br>[Criterios de la revisión del destino](Validacion.md#v08) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04) |
| Diagrama de flujo de datos | [Parámetros del componente](config.yaml) | [DFD con límites en la propuesta](Validacion.md#v05) |
| Clasificación de los datos | [Parámetros del componente](config.yaml) | [Clasificación confirmada por el dueño del dato](Validacion.md#v06) |
| Autoridad de aceptación | [Parámetros del componente](config.yaml) | [Aceptación del riesgo residual por la autoridad](Validacion.md#v07) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado sin conexión el 2026-12-22: 21 verificaciones pasan. En una copia con ocho valores relajados (`review.trigger`, `evidence`, `exception`, `dfd_with_trust_boundaries`, `classification_confirmed_by`, `risk_acceptance`, `criteria` y `audit.exclude`), una regla falla por cada valor, ocho en total. |


Los ocho casos de [Validacion.md](Validacion.md) son guías manuales en un laboratorio autorizado. Ninguno se escribió como prueba automática: dependen del sistema de cambios, del backlog y de las personas que revisan, y el patrón no los define. No se ejecutó nada contra un entorno real.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Revisión pendiente al llegar la fecha de entrega: el cambio no sale con datos sensibles sin decisión; se ofrece una alternativa sin ese dato.
- Cambio ya desplegado sin revisión: revisión retroactiva y decisión de mantener, ajustar o retirar.
- Desacuerdo entre producto y seguridad: escalar a quien acepta el riesgo.

## Riesgo residual y límites

- **Calidad de la revisión:** el patrón comprueba que cada criterio tenga respuesta registrada; no mide si la respuesta es correcta (por ejemplo, si el contrato del destinatario cubre el tratamiento de datos).
- **Disparador:** depende de que el equipo declare el cambio. Un cambio que nadie propone como revisable no se detecta; el patrón no incluye un control automático que lo descubra.
- **Cambio ya desplegado sin revisión:** «Operación» pide una revisión retroactiva. El patrón no tiene parámetro ni caso para eso.
- **Cobertura de la clasificación:** el patrón supone que existe una clasificación de datos y un dueño para cada dato; no la define.
- **Uso del OWASP Cheat Sheet Series como fuente:** decisión abierta del programa ([ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md)). Lo usan «DFD con límites en la propuesta», «Evidencia de diseño», «Excepciones autorizadas», «Aceptación del riesgo residual por la autoridad» y «Datos excluidos del registro». Sin su aprobación, los cuatro primeros quedan apoyados en NIST con cobertura parcial y «Datos excluidos del registro» queda apoyado solo en AU-3, que no cubre la exclusión.
- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y las hojas de Threat Modeling y de Logging de OWASP con su texto, el 2026-12-22. OWASP API Security no aplica a este patrón, que no es una API. Una revisión independiente de las citas fue aprobada el 2026-12-22 ([informe](../../../../.atlas/decisiones/evidencia/ola-07/revisiones/2026-12-22-021601-review.md)); la revisión humana sigue pendiente.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real.

## Adopción

1. Definir los disparadores de revisión.
2. Usar una plantilla de diagrama y decisión.
3. Medir cambios sin revisar descubiertos después.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SA-8, RA-3, SA-17, PL-8, RA-2, CA-5, CA-6, SA-9 y AU-3. Texto y guía contrastados con el catálogo OSCAL 5.2.0. Ninguno define un disparador de revisión, un ADR, una excepción a una revisión ni los cuatro criterios del destino; AU-3 no cubre la exclusión de credenciales. Cobertura parcial dicha en cada cita.
- [OWASP Cheat Sheet Series, Threat Modeling](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html): diagrama con límites de confianza, registro de mitigaciones y del riesgo aceptado, dueño del riesgo al transferirlo. Leída el 2026-12-22.
- [OWASP Cheat Sheet Series, Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): datos que no deben registrarse.
- [OSA SP-013 Data Security Pattern](../../../../osa/patterns/sp-013.md): amenazas T-DS-005 (clasificación errónea que lleva a una protección insuficiente; RA-02, AC-15, AC-16, AT-02) y T-DS-007 (pérdida de datos hacia sistemas externos no controlados; AC-20, SC-07, AC-04). Correspondencia: T-DS-005 con «Clasificación confirmada por el dueño del dato» (V06); T-DS-007 con «Disparador de revisión» (V01) y «Criterios de la revisión del destino» (V08).
- [OSA SP-042 Third Party Risk Management](../../../../osa/patterns/sp-042.md): amenazas T-42-006 (relaciones con proveedores fuera del proceso; PM-09, SR-02, AC-03) y T-42-002 (filtración de datos por un tercero; SA-09, SC-08, SC-28, AC-06). Correspondencia: T-42-006 con «Disparador de revisión» (V01) y «Excepciones autorizadas» (V03); T-42-002 con «Criterios de la revisión del destino» (V08), por SA-09. OSA no trata el diagrama obligatorio en la propuesta, la aceptación por una autoridad designada ni la evidencia versionada de la decisión; esos tres parámetros no tienen respaldo en OSA. Los controles AC-16, PM-09 y SR-02 de OSA no se usan como parámetros.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
