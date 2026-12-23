# Requisitos de seguridad en contratación

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Los requisitos de seguridad se traducen en cláusulas exigibles, con una matriz cláusula-requisito y verificación de que la versión final las conserva. El proveedor es un tercero fuera del límite de confianza: su contrapropuesta solo se aparta del catálogo con motivo y con la aprobación de legal y de seguridad, la firma exige la aprobación que corresponde a la criticidad y una renovación o un cambio de alcance reabren la revisión.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-23, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Plazos de notificación, derechos de auditoría, plan de salida, exigibilidad legal y verificación de la versión final |
| Alcance ampliado (versión 0.2) | Plazo máximo de notificación, condiciones de subcontratación, ubicación de datos, requisitos de seguridad de datos y sistemas, acceso y devolución de datos, asistencia en incidentes, derechos de terminación, requisitos de personal externo, desviación del catálogo, aprobación de la firma, acceso al expediente, edición del catálogo, revisión en renovación, respuesta mínima y ocho campos del evento |
| Fuera de alcance | Operación del proveedor tras la firma |
| Fuera de alcance ampliado (versión 0.2) | El aviso operativo de un cambio de subencargado y su vínculo con la debida diligencia y el mapa de dependencia (patrones «Due diligence de SaaS crítico» y «Mapa de dependencia y concentración»), la gestión de un incidente real (patrón «Gestión de incidente de proveedor»), la continuidad y la prueba del plan de salida (dominio 13), el seguro del proveedor, la cooperación con las autoridades y la asesoría jurídica sobre el texto de cada cláusula |

## Aplicabilidad

**Úsalo cuando:** un contrato firmado debe respaldar legalmente los requisitos de seguridad, sin depender de promesas informales.

**No lo uses (o adáptalo) cuando:** el servicio es de bajo riesgo y se usa un contrato estándar sin negociación.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Se negocia un contrato con una cláusula de notificación de incidentes en 24 horas. En la versión final, tras varios intercambios, Legal elimina la cláusula de salida y suaviza la notificación. Al ocurrir un incidente, el proveedor avisa en diez días y no hay forma de migrar.

**La idea.** Seguridad y Legal acuerdan requisitos y los traducen en cláusulas con cambios controlados, a partir de un catálogo que solo edita el responsable legal. Legal valida exigibilidad y seguridad valida cobertura. La contrapropuesta del proveedor, un tercero fuera del límite de confianza, solo se aparta del catálogo con motivo y con la aprobación de legal y de seguridad. Una matriz cláusula-requisito acompaña el expediente y Compras comprueba que la versión final las conserve antes de la firma, que exige la aprobación que corresponde a la criticidad. Una renovación o un cambio de alcance reabren la revisión y solo lee el expediente quien lo necesita.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se redactan las cláusulas**

Seguridad y Legal parten del catálogo, que solo edita el responsable legal, y definen plazos, auditoría, subcontratación, ubicación, datos, asistencia, terminación, personal y salida.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SEG["Seguridad y legal<br/>&nbsp;"]
  A["👤 Seguridad y legal<br/>fijan requisitos"]
  CAT[/"📚 Catálogo de cláusulas"/]
 end
 subgraph REV["Revisión de cláusulas<br/>&nbsp;"]
  B["🛡 Revisión de cláusulas<br/>exigibilidad y cobertura"]
 end
 subgraph ACC["Consulta, edición y aprobación<br/>&nbsp;"]
  LEG["👤 Responsable legal<br/>del catálogo"]
 end
 A -->|"F05 · tomar cláusulas del catálogo"| CAT
 LEG -.->|"F10 · edición del catálogo 🔒"| CAT
 A -->|"F01 · redacción de cláusulas"| B
 style SEG fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style REV fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style ACC fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#0891b2,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Seguridad y legal → Catálogo de cláusulas | Lectura de catálogo | requirement_id, cláusula tipo | 🔒 interno | Se parte de cláusulas aprobadas |
| F10 | Responsable legal → Catálogo de cláusulas | Edición del catálogo | actor_ref, clause_id, version, cambio | 🔒 confidencial | Solo el responsable legal edita una cláusula aprobada; cada cambio crea una versión y el evento guarda quién lo hizo. |
| F01 | Seguridad y legal → Revisión de cláusulas | Documento con cambios controlados | contract_id, requirement_id, topic, service_scope | 🔒 interno | Legal valida la exigibilidad; seguridad valida cobertura y evidencia técnica. |

**2. Se negocia con el proveedor**

El proveedor, un tercero fuera del límite de confianza, devuelve una contrapropuesta; una cláusula distinta del catálogo solo entra con motivo y con la aprobación de legal y de seguridad.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph PRV["Proveedor (tercero)<br/>&nbsp;"]
  PCO[/"📄 Contrapropuesta del proveedor"/]
 end
 subgraph REV["Revisión de cláusulas<br/>&nbsp;"]
  B["🛡 Revisión de cláusulas<br/>exigibilidad y cobertura"]
 end
 PCO -->|"F08 · contrapropuesta de cláusulas"| B
 style PRV fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style REV fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Contrapropuesta del proveedor → Revisión de cláusulas | Contrapropuesta del proveedor | contract_id, clause_id, texto, motivo_desviación | 🔒 interno | Una cláusula distinta del catálogo solo entra con motivo y con la aprobación de legal y de seguridad. |

**3. Se revisa exigibilidad y cobertura**

Legal valida que sea exigible; seguridad, que cubra el requisito. Un requisito sin cláusula se señala.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SEG["Seguridad y legal<br/>&nbsp;"]
  A["👤 Seguridad y legal<br/>fijan requisitos"]
 end
 subgraph REV["Revisión de cláusulas<br/>&nbsp;"]
  B["🛡 Revisión de cláusulas<br/>exigibilidad y cobertura"]
  COB{{"🧾 Cobertura de requisitos"}}
 end
 subgraph EXP["Expediente de contrato<br/>&nbsp;"]
  C[("⚙ Expediente de contrato<br/>matriz y versión final")]
 end
 B -->|"F06 · contrastar con requisitos"| COB
 B -->|"F02 · matriz y versión final"| C
 B -->|"F03 · resultado"| A
 style SEG fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style REV fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style EXP fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Revisión de cláusulas → Cobertura de requisitos | Matriz de cobertura | requirement_id, clause_ref | 🔒 interno | Un requisito sin cláusula se señala |
| F02 | Revisión de cláusulas → Expediente de contrato | Matriz cláusula-requisito | contract_id, clause_ref, owner, status | 🔒 interno | Compras comprueba la versión final y la aprobación. |
| F03 | Revisión de cláusulas → Seguridad y legal | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**4. Se verifica la versión final y se firma**

Compras comprueba que la versión final conserve cada cláusula de la matriz y la firma exige la aprobación que corresponde a la criticidad.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph REV["Revisión de cláusulas<br/>&nbsp;"]
  B["🛡 Revisión de cláusulas<br/>exigibilidad y cobertura"]
 end
 subgraph EXP["Expediente de contrato<br/>&nbsp;"]
  C[("⚙ Expediente de contrato<br/>matriz y versión final")]
  FIN{{"🔎 Verificación de versión final"}}
  FIR{{"✍ Habilitación de la firma"}}
 end
 subgraph ACC["Consulta, edición y aprobación<br/>&nbsp;"]
  APR["👤 Aprobador de la firma<br/>legal, seguridad, dueño"]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄 Registro protegido")]
 end
 C -->|"F07 · comparar versión final con la matriz"| FIN
 APR -.->|"F09 · aprobación de la firma 🔒"| FIR
 B -.->|"F04 · decisión y correlación"| L
 style REV fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style EXP fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 style ACC fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#0891b2,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Expediente de contrato → Verificación de versión final | Verificación | contract_id, versión | 🔒 interno | Una cláusula eliminada bloquea la firma |
| F09 | Aprobador de la firma → Habilitación de la firma | Aprobación de la firma | actor_ref, contract_id, versión, rol, decisión | 🔒 confidencial | La firma exige la aprobación de legal y de seguridad, y la del dueño del servicio si es crítico, sobre una versión final verificada. |
| F04 | Revisión de cláusulas → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

**5. Se mantiene vigente**

Una renovación o un cambio de alcance deja la revisión de requisitos pendiente.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph EXP["Expediente de contrato<br/>&nbsp;"]
  C[("⚙ Expediente de contrato<br/>matriz y versión final")]
  REN{{"🔁 Revisión en renovación o cambio de alcance"}}
 end
 C -->|"F12 · renovación o cambio de alcance"| REN
 style EXP fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F12 | Expediente de contrato → Revisión en renovación o cambio de alcance | Revisión de requisitos | contract_id, evento, versión | 🔒 interno | Una renovación o un cambio de alcance deja la revisión de requisitos pendiente hasta que seguridad y legal la hagan. |

**6. Se consulta el expediente**

Solo los roles que lo necesitan leen contratos y matrices.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph EXP["Expediente de contrato<br/>&nbsp;"]
  C[("⚙ Expediente de contrato<br/>matriz y versión final")]
 end
 subgraph ACC["Consulta, edición y aprobación<br/>&nbsp;"]
  LEC["👤 Lector del expediente<br/>legal, seguridad, compras, auditoría"]
 end
 LEC -.->|"F11 · consulta del expediente 🔒"| C
 style EXP fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 style ACC fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F11 | Lector del expediente → Expediente de contrato | Consulta autorizada | actor_ref, rol, consulta | 🔒 confidencial | Solo legal, seguridad, compras y auditoría leen el expediente. |

_Zonas: 🟨 Gobierno y decisión · 🟥 Zona no confiable · 🟧 Borde · 🟪 Datos · 🟦 Identidad · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F12 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Seguridad y legal<br/>fijan requisitos
 participant n_CAT as 📚 Catálogo de cláusulas
 participant n_PCO as 📄 Contrapropuesta del proveedor
 participant n_B as 🛡 Revisión de cláusulas<br/>exigibilidad y cobertura
 participant n_COB as 🧾 Cobertura de requisitos
 participant n_C as ⚙ Expediente de contrato<br/>matriz y versión final
 participant n_FIN as 🔎 Verificación de versión final
 participant n_FIR as ✍ Habilitación de la firma
 participant n_REN as 🔁 Revisión en renovación o cambio de alcance
 participant n_LEC as 👤 Lector del expediente<br/>legal, seguridad, compras, auditoría
 participant n_LEG as 👤 Responsable legal<br/>del catálogo
 participant n_APR as 👤 Aprobador de la firma<br/>legal, seguridad, dueño
 participant n_L as 🗄 Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_LEG: 1. Se redactan las cláusulas
 n_A->>n_CAT: F05 · tomar cláusulas del catálogo
 n_LEG-->>n_CAT: F10 · edición del catálogo 🔒
 n_A->>n_B: F01 · redacción de cláusulas
 end
 rect rgb(236,253,245)
 Note over n_PCO,n_B: 2. Se negocia con el proveedor
 n_PCO->>n_B: F08 · contrapropuesta de cláusulas
 end
 rect rgb(255,244,229)
 Note over n_A,n_C: 3. Se revisa exigibilidad y cobertura
 n_B->>n_COB: F06 · contrastar con requisitos
 n_B->>n_C: F02 · matriz y versión final
 n_B->>n_A: F03 · resultado
 end
 rect rgb(245,243,255)
 Note over n_B,n_L: 4. Se verifica la versión final y se firma
 n_C->>n_FIN: F07 · comparar versión final con la matriz
 n_APR-->>n_FIR: F09 · aprobación de la firma 🔒
 n_B-->>n_L: F04 · decisión y correlación
 end
 rect rgb(241,245,249)
 Note over n_C,n_REN: 5. Se mantiene vigente
 n_C->>n_REN: F12 · renovación o cambio de alcance
 end
 rect rgb(224,242,254)
 Note over n_C,n_LEC: 6. Se consulta el expediente
 n_LEC-->>n_C: F11 · consulta del expediente 🔒
 end
```
<!-- /atlas:secuencia -->

## El recorrido de un contrato

Seguridad y legal parten del catálogo de cláusulas (F05), que solo edita el responsable legal y cada cambio crea una versión (F10). Redactan las cláusulas del contrato (F01) con plazo de notificación y máximo de horas, derecho de auditoría o evidencia equivalente, condiciones de subcontratación, ubicación de datos, requisitos de seguridad, asistencia en incidentes, requisitos de personal externo y, si el servicio es crítico, plan de salida.

El proveedor, un tercero fuera del límite de confianza, devuelve una contrapropuesta (F08). Una cláusula distinta del catálogo no entra sola: lleva un motivo y la aprobación de legal y de seguridad, y queda registrada. La revisión contrasta el contrato con los requisitos (F06) y señala el requisito sin cláusula; la matriz cláusula-requisito va al expediente (F02), con la garantía de devolución de datos y los derechos de terminación.

Antes de firmar, Compras compara la versión final con la matriz (F07): una cláusula eliminada bloquea la firma. La firma exige la aprobación de legal y de seguridad y, si el servicio es crítico, la del dueño (F09). Una renovación o un cambio de alcance dejan la revisión de requisitos pendiente (F12). Solo los roles que lo necesitan leen el expediente (F11), al origen vuelve solo un código de motivo (F03) y cada decisión deja un evento sin credenciales ni tokens (F04).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Definir requisitos"]
  direction TB
  sp1[" "]:::sep
  c1_1["Plazo de notificación definido en el contrato"]:::ctl
  c1_2["Plazo máximo de notificación del proveedor"]:::ctl
  c1_3["Edición del catálogo"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3
 end
 subgraph S2["2 · Redactar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Derechos de auditoría revisados"]:::ctl
  c2_2["Condiciones de subcontratación"]:::ctl
  c2_3["Ubicación de datos y servicios"]:::ctl
  c2_4["Requisitos de seguridad de datos y sistemas"]:::ctl
  c2_5["Asistencia del proveedor en incidentes"]:::ctl
  c2_6["Requisitos de personal externo"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3 ~~~ c2_4 ~~~ c2_5 ~~~ c2_6
 end
 subgraph S3["3 · Negociar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Plan de salida exigido si es crítico"]:::ctl
  c3_2["Acceso y devolución de datos al terminar"]:::ctl
  c3_3["Derechos de terminación"]:::ctl
  c3_4["Desviación del catálogo"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3 ~~~ c3_4
 end
 subgraph S4["4 · Verificar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Verificación de la versión final"]:::ctl
  c4_2["Aprobación de la firma"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 subgraph S5["5 · Mantener vigente"]
  direction TB
  sp5[" "]:::sep
  c5_1["Revisión en renovación o cambio de alcance"]:::ctl
  c5_2["Acceso al expediente"]:::ctl
  sp5 ~~~ c5_1 ~~~ c5_2
 end
 subgraph S6["6 · Registrar"]
  direction TB
  sp6[" "]:::sep
  c6_1["Respuesta mínima al origen"]:::ctl
  c6_2["Campos del registro"]:::ctl
  c6_3["Datos excluidos del registro"]:::ctl
  sp6 ~~~ c6_1 ~~~ c6_2 ~~~ c6_3
 end
 S1 --> S2 --> S3 --> S4 --> S5 --> S6
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S5 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S6 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v17" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c2_4 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c2_5 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c2_6 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c3_4 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v18" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v16" "Abrir en el repositorio" _blank
 click c6_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v19" "Abrir en el repositorio" _blank
 click c6_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v20" "Abrir en el repositorio" _blank
 click c6_3 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un plazo de notificación ambiguo no es exigible"]:::amen
  g1_2["Un plazo de notificación sin máximo no se puede exigir"]:::amen
  g1_3["No hay derecho de auditar al proveedor"]:::amen
  g1_4["El contrato final elimina la cláusula de salida"]:::amen
  g1_5["No hay forma de salir del proveedor"]:::amen
  g1_6["El proveedor cambia de subencargado sin aviso"]:::amen
  g1_7["Los datos se tratan en un país no pactado"]:::amen
  g1_8["Sin requisitos de seguridad exigibles"]:::amen
  g1_9["No se recuperan los datos al terminar"]:::amen
  g1_10["El proveedor no asiste en un incidente"]:::amen
  g1_11["No se puede terminar ante un incumplimiento"]:::amen
  g1_12["Personal del proveedor conserva privilegios"]:::amen
  g1_13["La versión final pierde una cláusula"]:::amen
  g1_14["Se firma sin la aprobación que corresponde"]:::amen
  g1_15["Una cláusula suavizada entra sin aprobación"]:::amen
  g1_16["Un rol sin necesidad lee el expediente"]:::amen
  g1_17["Quien no es responsable edita el catálogo"]:::amen
  g1_18["El contrato renovado no cubre el servicio"]:::amen
  g1_19["El registro guarda credenciales o tokens"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14 ~~~ g1_15 ~~~ g1_16 ~~~ g1_17 ~~~ g1_18 ~~~ g1_19
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-161, CSF 2.0, DORA, NIS2, EBA y OSA con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SR-8"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SA-4"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SA-9"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · SA-9(1)"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · SA-9(5)"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · SR-3(3)"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · SR-5"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · SR-6"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · SR-2"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · RA-3(1)"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · IR-6(3)"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · PS-7"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_14["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_15["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_16["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_17["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_18["NIST SP 800-161 Rev.1 · guía C-SCRM de SA-4, SA-9(3), SR-3(3), SR-8, IR-6(3), PS-7 y AU-3"]:::fund
  g2_19["NIST CSF 2.0 · GV.SC-05, GV.SC-06, GV.SC-07 y GV.SC-10"]:::fund
  g2_20["DORA · artículo 30"]:::fund
  g2_21["NIS2 · artículos 21 y 23"]:::fund
  g2_22["EBA GL/2019/02 · apartados 75, 78, 79, 82, 83, 87, 92, 98, 99 y 100"]:::fund
  g2_23["OSA SP-042 · T-42-004, T-42-007, T-42-009 y T-42-010"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14 ~~~ g2_15 ~~~ g2_16 ~~~ g2_17 ~~~ g2_18 ~~~ g2_19 ~~~ g2_20 ~~~ g2_21 ~~~ g2_22 ~~~ g2_23
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_15 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v15" "Abrir en el repositorio" _blank
 click g1_16 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v16" "Abrir en el repositorio" _blank
 click g1_17 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v17" "Abrir en el repositorio" _blank
 click g1_18 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v18" "Abrir en el repositorio" _blank
 click g1_19 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_15 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_16 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_17 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_18 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_19 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_20 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_21 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_22 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_23 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Definir requisitos** — _¿Qué se exige?_<br>Si falla: requisitos vagos.
- **2 · Redactar** — _¿Es exigible?_<br>Si falla: cláusulas inaplicables.
- **3 · Negociar** — _¿Qué se pierde?_<br>Si falla: cláusulas eliminadas o suavizadas.
- **4 · Verificar** — _¿Se conserva en la versión final y quién firma?_<br>Si falla: firma sin revisar.
- **5 · Mantener vigente** — _¿Sigue cubriendo el servicio y lo ve quien debe?_<br>Si falla: contrato desfasado o expuesto.
- **6 · Registrar** — _¿Quién decidió qué y cuándo?_<br>Si falla: sin trazabilidad o con secretos en el registro.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Definir requisitos | Plazo de notificación definido en el contrato | [Validacion.md#v01](Validacion.md#v01) |
|  | Plazo máximo de notificación del proveedor | [Validacion.md#v05](Validacion.md#v05) |
|  | Edición del catálogo | [Validacion.md#v17](Validacion.md#v17) |
| 2 · Redactar | Derechos de auditoría revisados | [Validacion.md#v02](Validacion.md#v02) |
|  | Condiciones de subcontratación | [Validacion.md#v06](Validacion.md#v06) |
|  | Ubicación de datos y servicios | [Validacion.md#v07](Validacion.md#v07) |
|  | Requisitos de seguridad de datos y sistemas | [Validacion.md#v08](Validacion.md#v08) |
|  | Asistencia del proveedor en incidentes | [Validacion.md#v10](Validacion.md#v10) |
|  | Requisitos de personal externo | [Validacion.md#v12](Validacion.md#v12) |
| 3 · Negociar | Plan de salida exigido si es crítico | [Validacion.md#v03](Validacion.md#v03) |
|  | Acceso y devolución de datos al terminar | [Validacion.md#v09](Validacion.md#v09) |
|  | Derechos de terminación | [Validacion.md#v11](Validacion.md#v11) |
|  | Desviación del catálogo | [Validacion.md#v15](Validacion.md#v15) |
| 4 · Verificar | Verificación de la versión final | [Validacion.md#v13](Validacion.md#v13) |
|  | Aprobación de la firma | [Validacion.md#v14](Validacion.md#v14) |
| 5 · Mantener vigente | Revisión en renovación o cambio de alcance | [Validacion.md#v18](Validacion.md#v18) |
|  | Acceso al expediente | [Validacion.md#v16](Validacion.md#v16) |
| 6 · Registrar | Respuesta mínima al origen | [Validacion.md#v19](Validacion.md#v19) |
|  | Campos del registro | [Validacion.md#v20](Validacion.md#v20) |
|  | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Un plazo de notificación ambiguo no es exigible](Validacion.md#v01) · [Un plazo de notificación sin máximo no se puede exigir](Validacion.md#v05) · [No hay derecho de auditar al proveedor](Validacion.md#v02) · [El contrato final elimina la cláusula de salida](Validacion.md#v03) · [No hay forma de salir del proveedor](Validacion.md#v03) · [El proveedor cambia de subencargado sin aviso](Validacion.md#v06) · [Los datos se tratan en un país no pactado](Validacion.md#v07) · [Sin requisitos de seguridad exigibles](Validacion.md#v08) · [No se recuperan los datos al terminar](Validacion.md#v09) · [El proveedor no asiste en un incidente](Validacion.md#v10) · [No se puede terminar ante un incumplimiento](Validacion.md#v11) · [Personal del proveedor conserva privilegios](Validacion.md#v12) · [La versión final pierde una cláusula](Validacion.md#v13) · [Se firma sin la aprobación que corresponde](Validacion.md#v14) · [Una cláusula suavizada entra sin aprobación](Validacion.md#v15) · [Un rol sin necesidad lee el expediente](Validacion.md#v16) · [Quien no es responsable edita el catálogo](Validacion.md#v17) · [El contrato renovado no cubre el servicio](Validacion.md#v18) · [El registro guarda credenciales o tokens](Validacion.md#v04)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-161, CSF 2.0, DORA, NIS2, EBA y OSA con su texto):** [NIST SP 800-53 Rev.5 · SR-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-9(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-9(5)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SR-3(3)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SR-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SR-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SR-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · RA-3(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-6(3)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PS-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-161 Rev.1 · guía C-SCRM de SA-4, SA-9(3), SR-3(3), SR-8, IR-6(3), PS-7 y AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST CSF 2.0 · GV.SC-05, GV.SC-06, GV.SC-07 y GV.SC-10](README.md#estándares-y-fundamentos-técnicos) · [DORA · artículo 30](README.md#estándares-y-fundamentos-técnicos) · [NIS2 · artículos 21 y 23](README.md#estándares-y-fundamentos-técnicos) · [EBA GL/2019/02 · apartados 75, 78, 79, 82, 83, 87, 92, 98, 99 y 100](README.md#estándares-y-fundamentos-técnicos) · [OSA SP-042 · T-42-004, T-42-007, T-42-009 y T-42-010](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F10 | E · Elevación de privilegios | Quien no es responsable legal edita una cláusula aprobada del catálogo | Solo el responsable legal edita y el evento guarda quién | Edición del catálogo | [V17](Validacion.md#v17) | escrito en parte, no ejecutado |
| F10 | R · Repudio | Un cambio del catálogo queda sin registro de quién lo hizo ni de qué versión | Evento con los ocho campos por cada cambio | Campos del registro | [V20](Validacion.md#v20) | escrito en parte, no ejecutado |
| F01 | R · Repudio | Un plazo de notificación ambiguo no es exigible | Plazo de notificación definido en el contrato | Plazo de notificación definido en el contrato | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | No hay derecho de auditar al proveedor | Derechos de auditoría revisados | Derechos de auditoría revisados | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | R · Repudio | Un plazo de notificación sin máximo numérico no se puede exigir ni medir | El plazo lleva un máximo de horas y un plazo mayor se rechaza | Plazo máximo de notificación del proveedor | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | El proveedor devuelve el texto con una cláusula suavizada o eliminada y la desviación entra sin aprobación | Una desviación del catálogo exige motivo y la aprobación de legal y de seguridad | Desviación del catálogo | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F08 | R · Repudio | No se puede demostrar quién aceptó una desviación ni con qué motivo | Registrar la decisión con los campos del evento | Campos del registro | [V20](Validacion.md#v20) | escrito en parte, no ejecutado |
| F06 | T · Manipulación | Un subcontratista cambia sin aviso y los requisitos de seguridad no llegan hasta él | Señalar el contrato sin condiciones de subcontratación ni traslado de requisitos | Condiciones de subcontratación | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F06 | I · Divulgación de información | Los datos se tratan o se guardan en un país no pactado | Señalar el contrato sin ubicación de datos ni aviso de cambio | Ubicación de datos y servicios | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F06 | I · Divulgación de información | Sin requisitos de seguridad exigibles, los datos y sistemas quedan sin protección contractual | Señalar el contrato sin requisitos de seguridad de datos y sistemas | Requisitos de seguridad de datos y sistemas | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F06 | D · Denegación de servicio | En un incidente el proveedor no asiste o cobra la asistencia | Señalar el contrato sin obligación de asistencia en incidentes | Asistencia del proveedor en incidentes | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F06 | D · Denegación de servicio | La organización no puede terminar el contrato ante un incumplimiento de seguridad | Señalar el contrato sin derechos de terminación | Derechos de terminación | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F06 | E · Elevación de privilegios | Personal del proveedor conserva credenciales o privilegios tras dejar su puesto | Señalar el contrato sin requisitos de personal externo cuando hay acceso | Requisitos de personal externo | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | El contrato final elimina la cláusula de salida | Verificar la versión final contra la matriz | Plan de salida exigido si es crítico | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | No hay forma de salir del proveedor | Plan de salida | Plan de salida exigido si es crítico | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | La organización no puede acceder a sus datos ni recuperarlos al terminar el contrato | Garantía contractual de acceso y devolución de datos | Acceso y devolución de datos al terminar | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación o qué cláusulas se aceptarían | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al origen | [V19](Validacion.md#v19) | escrito en parte, no ejecutado |
| F07 | T · Manipulación | La versión final pierde una cláusula en la última ronda y nadie lo advierte | Comparar la versión final con la matriz antes de la firma | Verificación de la versión final | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F09 | E · Elevación de privilegios | Se firma sin la aprobación que corresponde a la criticidad del servicio | La firma exige legal y seguridad, y el dueño del servicio si es crítico | Aprobación de la firma | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F09 | R · Repudio | No se puede demostrar quién aprobó la firma ni con qué versión | Evento con los ocho campos por cada aprobación | Campos del registro | [V20](Validacion.md#v20) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión con los ocho campos | Campos del registro | [V20](Validacion.md#v20) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F12 | T · Manipulación | El contrato se renueva o cambia de alcance sin revisar los requisitos | Una renovación o un cambio de alcance deja la revisión pendiente | Revisión en renovación o cambio de alcance | [V18](Validacion.md#v18) | escrito en parte, no ejecutado |
| F11 | I · Divulgación de información | Un rol sin necesidad lee contratos y matrices, que muestran qué exige la organización, qué falta y qué plazos pactó | Acceso al expediente según la necesidad del rol | Acceso al expediente | [V16](Validacion.md#v16) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio.** Se analizan once de los doce flujos. Cruza el límite de confianza del proveedor, un tercero fuera del control de la organización, F08 (su contrapropuesta). Llevan identidad o son administrativos F09 (aprobación de la firma), F10 (edición del catálogo) y F11 (consulta del expediente). F03 devuelve una respuesta al origen y F04 deja un registro que podría recibir secretos. Un flujo interno lleva análisis solo si decide un parámetro que cambia la exigencia sobre terceros: F01 decide qué cláusulas se redactan y con qué plazo, F06 qué requisito sin cláusula se señala, F02 qué se archiva en el expediente, F07 qué versión final se acepta y F12 cuándo se revisan los requisitos. F05, que solo lee el catálogo, queda sin análisis.

**Filas reasignadas y nuevas.** La fila de F01 sobre el plazo ambiguo (V01) y la de auditoría (V02) y las de F02 sobre la cláusula de salida (V03) se conservan. La fila de F03 citaba «Datos excluidos del registro» (V04) para una respuesta con detalle y ahora cita «Respuesta mínima al origen» (V19). La fila de F04 «No se puede demostrar qué decisión se tomó» citaba V04 y ahora cita «Campos del registro» (V20); V04 conserva las credenciales y los tokens. Son nuevas la fila de F01 sobre el máximo de horas (V05), las seis de F06 (V06, V07, V08, V10, V11 y V12), la de F02 sobre la devolución de datos (V09), las de F07, F08, F09, F10, F11 y F12. Todo caso conserva su identificador (V01 a V04) y se agregan V05 a V20.

### Flujos sin análisis STRIDE

Uno: F05 (tomar cláusulas del catálogo). Viaja entre dos componentes de la zona «Seguridad y legal»: no cruza un límite de confianza, no lleva identidad, secretos ni datos sensibles y no decide ningún parámetro; quién edita el catálogo se trata en F10 y qué se aparta de él, en F08. **Riesgo residual:** la lectura no tiene un control propio; V15 y V17 prueban la desviación y la edición, y ningún caso prueba que el contrato parta de la versión vigente del catálogo. **Riesgo residual del modelo:** F08 depende de lo que el proveedor propone, que el patrón no puede interpretar desde dentro (V15 prueba que una desviación declarada exija aprobación, no que se detecte una cláusula debilitada sin declarar), y F09 y F01 dependen de decisiones de personas (aprobar la firma, redactar un plazo) que ningún caso prueba con personas reales.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Seguridad y legal → Catálogo de cláusulas | Lectura de catálogo | requirement_id, cláusula tipo | 🔒 interno | Se parte de cláusulas aprobadas |
| F10 | Responsable legal → Catálogo de cláusulas | Edición del catálogo | actor_ref, clause_id, version, cambio | 🔒 confidencial | Solo el responsable legal edita una cláusula aprobada; cada cambio crea una versión y el evento guarda quién lo hizo. |
| F01 | Seguridad y legal → Revisión de cláusulas | Documento con cambios controlados | contract_id, requirement_id, topic, service_scope | 🔒 interno | Legal valida la exigibilidad; seguridad valida cobertura y evidencia técnica. |
| F08 | Contrapropuesta del proveedor → Revisión de cláusulas | Contrapropuesta del proveedor | contract_id, clause_id, texto, motivo_desviación | 🔒 interno | Una cláusula distinta del catálogo solo entra con motivo y con la aprobación de legal y de seguridad. |
| F06 | Revisión de cláusulas → Cobertura de requisitos | Matriz de cobertura | requirement_id, clause_ref | 🔒 interno | Un requisito sin cláusula se señala |
| F02 | Revisión de cláusulas → Expediente de contrato | Matriz cláusula-requisito | contract_id, clause_ref, owner, status | 🔒 interno | Compras comprueba la versión final y la aprobación. |
| F03 | Revisión de cláusulas → Seguridad y legal | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F07 | Expediente de contrato → Verificación de versión final | Verificación | contract_id, versión | 🔒 interno | Una cláusula eliminada bloquea la firma |
| F09 | Aprobador de la firma → Habilitación de la firma | Aprobación de la firma | actor_ref, contract_id, versión, rol, decisión | 🔒 confidencial | La firma exige la aprobación de legal y de seguridad, y la del dueño del servicio si es crítico, sobre una versión final verificada. |
| F04 | Revisión de cláusulas → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F12 | Expediente de contrato → Revisión en renovación o cambio de alcance | Revisión de requisitos | contract_id, evento, versión | 🔒 interno | Una renovación o un cambio de alcance deja la revisión de requisitos pendiente hasta que seguridad y legal la hagan. |
| F11 | Lector del expediente → Expediente de contrato | Consulta autorizada | actor_ref, rol, consulta | 🔒 confidencial | Solo legal, seguridad, compras y auditoría leen el expediente. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"contract_id": "CT-01", "requirement_id": "REQ-01", "topic": "notificación", "service_scope": "SaaS", "clause_ref": "CL-12", "owner": "<rol>", "status": "final"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Plazo de notificación definido en el contrato | `definido en el contrato` | Revisión de cláusulas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-8: establecer acuerdos y procedimientos con las entidades de la cadena de suministro para las notificaciones que defina la organización; la guía dice que la notificación temprana de compromisos es esencial para responder. Cobertura parcial: no fija un plazo ni un canal (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-161 Rev.1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) · SR-8 (guía C-SCRM): como mínimo, las empresas deberían exigir a sus proveedores que establezcan acuerdos de notificación con las entidades de su cadena que tengan un papel o una responsabilidad respecto del servicio o producto crítico. Cobertura parcial: trata de los acuerdos del proveedor con su propia cadena (contrastada con el texto del PDF de SP 800-161 Rev. 1 Upd. 1, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [NIST CSF 2.0](https://www.nist.gov/cyberframework) · GV.SC-05: los requisitos para abordar los riesgos de ciberseguridad en las cadenas de suministro se establecen, priorizan e integran en los contratos y otros tipos de acuerdos con proveedores y otros terceros relevantes. Cobertura parcial: es general y no habla de plazos (contrastada con el texto de NIST CSWP 29, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [DORA (Reglamento (UE) 2022/2554)](https://eur-lex.europa.eu/eli/reg/2022/2554/oj) · Artículo 30, apartado 3, letra b: los acuerdos contractuales sobre servicios de TIC que sustenten funciones esenciales o importantes incluirán por lo menos plazos de notificación y obligaciones de información del proveedor a la entidad, incluida la notificación de cualquier hecho que pueda afectar considerablemente a su capacidad de prestar el servicio. Cobertura parcial: obliga a pactar plazos, no fija su duración (contrastada con el texto en español, leído el 2026-12-23 en EUR-Lex; aplica a entidades financieras; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json); [EBA GL/2019/02 (externalización)](https://www.eba.europa.eu/regulation-and-policy/internal-governance/guidelines-on-outsourcing-arrangements) · apartado 75(j): el acuerdo de externalización de funciones críticas o importantes debería fijar como mínimo las obligaciones de información del proveedor, incluida la comunicación de cualquier hecho que pueda tener un impacto material en su capacidad de prestar la función. Cobertura parcial: no fija un plazo (contrastada con el texto del informe final en PDF, leído el 2026-12-23; aplica a entidades de crédito y de pago; fuente no registrada: eba.europa.eu no figura en sources.json); [OSA SP-042 Third Party Risk Management](https://www.opensecurityarchitecture.org/patterns/sp-042/) · T-42-007: notificación tardía de incidentes: el proveedor sufre un incidente que afecta a los datos de la organización y avisa fuera de los plazos regulatorios (controles IR-06, IR-08 y SA-09). Cobertura parcial: describe la amenaza, no una cláusula (contrastada con la tarjeta local osa/patterns/sp-042.md, licencia CC BY-SA 4.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Derechos de auditoría revisados | `revisados` | Revisión de cláusulas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-9: exigir que los proveedores de servicios externos cumplan los requisitos de seguridad de la organización y monitorear de forma continua el cumplimiento de los controles; la guía dice que los acuerdos de nivel de servicio describen resultados medibles e identifican remedios y requisitos de respuesta ante el incumplimiento. Cobertura parcial: no menciona un derecho de auditar (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-161 Rev.1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) · SA-4 (guía C-SCRM): asegurar que el contrato aborde el monitoreo de los sistemas de información de los proveedores ubicados en la infraestructura de la cadena de suministro y evaluar los procesos y productos de trabajo adquiridos. Cobertura parcial: habla de monitoreo y no de derechos de auditoría concretos (contrastada con el texto del PDF de SP 800-161 Rev. 1 Upd. 1, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-6: la revisión de un proveedor puede hacerla la organización o un tercero independiente y considera procesos y controles documentados e información pública. Cobertura parcial: no exige un derecho contractual de auditar (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [DORA (Reglamento (UE) 2022/2554)](https://eur-lex.europa.eu/eli/reg/2022/2554/oj) · Artículo 30, apartado 3, letra e: para servicios que sustenten funciones esenciales o importantes, los acuerdos incluirán por lo menos el derecho a realizar un seguimiento continuo de la actuación del proveedor, con derechos ilimitados de acceso, inspección y auditoría de la entidad o de un tercero designado y de la autoridad competente. Cobertura parcial: aplica a funciones esenciales o importantes y admite, para una microempresa, delegar esos derechos en un tercero independiente designado por el proveedor (contrastada con el texto en español, leído el 2026-12-23 en EUR-Lex; aplica a entidades financieras; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json); [EBA GL/2019/02 (externalización)](https://www.eba.europa.eu/regulation-and-policy/internal-governance/guidelines-on-outsourcing-arrangements) · apartado 87 y 92: para funciones críticas o importantes, el acuerdo debería garantizar a la entidad y a sus autoridades acceso completo a las instalaciones, dispositivos, sistemas, redes, información y datos relevantes y derechos ilimitados de inspección y auditoría (87), y la entidad debería evaluar si las certificaciones de terceros y los informes de auditoría que ofrece el proveedor son adecuados y suficientes y no debería confiar únicamente en ellos con el tiempo (92). Cobertura parcial: aplica a funciones críticas o importantes y la evidencia equivalente se respalda solo con ese límite (contrastada con el texto del informe final en PDF, leído el 2026-12-23; aplica a entidades de crédito y de pago; fuente no registrada: eba.europa.eu no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Plan de salida exigido si es crítico | `requerido si es crítico` | Expediente de contrato | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-4: incluir en el contrato de adquisición, explícitamente o por referencia, los requisitos de seguridad, la asignación de responsabilidades y los criterios de aceptación. Cobertura parcial: no habla de salida ni de terminación (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-161 Rev.1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) · SA-9(3) (guía C-SCRM): los requisitos detallan la finalización del contrato de servicio y qué define el fin de la relación, y se establecen acuerdos negociados para la terminación que garanticen una terminación segura, como eliminar los datos de los entornos en la nube. Cobertura parcial: es guía de una mejora de SA-9 y no fija el contenido de un plan (contrastada con el texto del PDF de SP 800-161 Rev. 1 Upd. 1, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [NIST CSF 2.0](https://www.nist.gov/cyberframework) · GV.SC-10: los planes de gestión del riesgo de la cadena de suministro incluyen disposiciones para las actividades posteriores a la conclusión de una asociación o acuerdo de servicio. Cobertura parcial: habla del plan de gestión y no del contrato (contrastada con el texto de NIST CSWP 29, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [DORA (Reglamento (UE) 2022/2554)](https://eur-lex.europa.eu/eli/reg/2022/2554/oj) · Artículo 30, apartado 3, letra f: los acuerdos sobre servicios de TIC que sustenten funciones esenciales o importantes incluirán por lo menos estrategias de salida, en particular un período transitorio obligatorio suficiente durante el cual el proveedor siga prestando el servicio y que permita a la entidad migrar a otro proveedor o adoptar soluciones internas. Cobertura parcial: aplica a funciones esenciales o importantes (contrastada con el texto en español, leído el 2026-12-23 en EUR-Lex; aplica a entidades financieras; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json); [EBA GL/2019/02 (externalización)](https://www.eba.europa.eu/regulation-and-policy/internal-governance/guidelines-on-outsourcing-arrangements) · apartado 99: el acuerdo de externalización debería facilitar el traslado de la función a otro proveedor o su reincorporación y, para ello, fijar las obligaciones del proveedor actual, incluido el tratamiento de los datos, un período de transición apropiado y la obligación de apoyar el traslado ordenado. Cobertura parcial: aplica a la externalización regulada (contrastada con el texto del informe final en PDF, leído el 2026-12-23; aplica a entidades de crédito y de pago; fuente no registrada: eba.europa.eu no figura en sources.json); [OSA SP-042 Third Party Risk Management](https://www.opensecurityarchitecture.org/patterns/sp-042/) · T-42-004: salida o insolvencia del proveedor: un proveedor crítico cesa sus operaciones o termina la relación y la organización no puede acceder a sus datos ni mantener servicios críticos (controles CP-02, SA-04 y PM-09). Cobertura parcial: describe la amenaza, no una cláusula (contrastada con la tarjeta local osa/patterns/sp-042.md, licencia CC BY-SA 4.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: el registro contiene qué ocurrió, cuándo, dónde, el origen, el resultado y la identidad de los sujetos u objetos asociados; la guía pide considerar cómo el registro puede revelar información sobre las personas. Cobertura parcial: no dice qué excluir (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-161 Rev.1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) · AU-3 (guía C-SCRM): los registros de auditoría de un evento de la cadena de suministro deberían manejarse de forma segura, preservando la integridad de los hallazgos y, según corresponda, la confidencialidad de la información del registro y de sus fuentes. Cobertura parcial: no dice qué excluir (contrastada con el texto del PDF de SP 800-161 Rev. 1 Upd. 1, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Plazo máximo de notificación del proveedor | `24 horas` | Revisión de cláusulas | [DORA (Reglamento (UE) 2022/2554)](https://eur-lex.europa.eu/eli/reg/2022/2554/oj) · Artículo 30, apartado 3, letra b: los acuerdos sobre servicios de TIC que sustenten funciones esenciales o importantes incluirán plazos de notificación y obligaciones de información del proveedor. Cobertura parcial: obliga a pactar plazos y no dice cuántas horas (contrastada con el texto en español, leído el 2026-12-23 en EUR-Lex; aplica a entidades financieras; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json); [NIS2 (Directiva (UE) 2022/2555)](https://eur-lex.europa.eu/eli/dir/2022/2555/oj) · Artículo 23, apartado 4, letras a y b: la entidad envía una alerta temprana en 24 horas y una notificación del incidente en 72 horas desde que tuvo constancia del incidente significativo. Cobertura parcial: es la obligación de la entidad ante su CSIRT, no del proveedor ante la entidad; el aviso tardío del proveedor consume ese plazo (contrastada con el texto en español, leído el 2026-12-23 en EUR-Lex; aplica a entidades esenciales e importantes; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-8: la guía dice que la notificación temprana de compromisos es esencial para responder. Cobertura parcial: no fija un plazo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Condiciones de subcontratación | `autorización o aviso previo y traslado de requisitos` | Revisión de cláusulas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-3(3): asegurar que los controles incluidos en los contratos de los contratistas principales también se incluyan en los contratos de los subcontratistas. Cobertura parcial: trata del traslado de controles y no del aviso ni de la autorización (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-161 Rev.1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) · SR-3(3) (guía C-SCRM): las empresas deberían exigir a sus contratistas principales que implementen el control y lo trasladen a los subcontratistas relevantes, e incluir en los requisitos de adquisición que los proveedores trasladen los controles a los subcontratistas. Cobertura parcial: no habla del aviso de un cambio (contrastada con el texto del PDF de SP 800-161 Rev. 1 Upd. 1, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [DORA (Reglamento (UE) 2022/2554)](https://eur-lex.europa.eu/eli/reg/2022/2554/oj) · Artículo 30, apartado 2, letra a: los acuerdos incluirán, como mínimo, una descripción clara y completa de los servicios de TIC en la que se indique si está permitida la subcontratación de un servicio que sustente una función esencial o importante, o partes sustanciales de ella, y, en caso afirmativo, las condiciones aplicables. Cobertura parcial: no fija un plazo de aviso (contrastada con el texto en español, leído el 2026-12-23 en EUR-Lex; aplica a entidades financieras; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json); [EBA GL/2019/02 (externalización)](https://www.eba.europa.eu/regulation-and-policy/internal-governance/guidelines-on-outsourcing-arrangements) · apartado 78, letras e y g, y 79: si se permite subexternalizar funciones críticas o importantes, el acuerdo escrito debería obligar al proveedor a informar de la subexternalización planificada o de sus cambios materiales con un plazo que permita al menos evaluar el riesgo y oponerse antes de que entren en vigor, y reconocer el derecho de terminar el acuerdo ante una subexternalización indebida; además, la entidad debería aceptar la subexternalización solo si el subcontratista se compromete a cumplir las leyes, los requisitos regulatorios y las obligaciones contractuales y a conceder los mismos derechos de acceso y auditoría que el proveedor. Cobertura parcial: no fija un número de días (contrastada con el texto del informe final en PDF, leído el 2026-12-23; aplica a entidades de crédito y de pago; fuente no registrada: eba.europa.eu no figura en sources.json); [OSA SP-042 Third Party Risk Management](https://www.opensecurityarchitecture.org/patterns/sp-042/) · T-42-009: cambio de subencargado sin aviso: el proveedor cambia un subencargado material, como un alojamiento o un encargado del tratamiento, sin notificarlo e introduce un riesgo de cuarta parte no evaluado (controles SR-03, SR-05 y SA-09). Cobertura parcial: describe la amenaza, no una cláusula (contrastada con la tarjeta local osa/patterns/sp-042.md, licencia CC BY-SA 4.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Ubicación de datos y servicios | `especificada, con aviso de cambio` | Revisión de cláusulas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-9(5): restringir la ubicación del procesamiento de información, del almacenamiento de datos o de los servicios a las ubicaciones que defina la organización; la guía dice que, si el proveedor controla la ubicación, sus criterios pueden diferir de los de la organización y las leyes del lugar pueden afectar a la respuesta a incidentes. Cobertura parcial: restringe la ubicación y no pide un aviso de cambio (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [DORA (Reglamento (UE) 2022/2554)](https://eur-lex.europa.eu/eli/reg/2022/2554/oj) · Artículo 30, apartado 2, letra b: los acuerdos incluirán, como mínimo, los lugares (regiones o países) en que se prestarán los servicios y se tratarán los datos, incluido el lugar de almacenamiento, y el requisito de que el proveedor notifique por adelantado cualquier cambio previsto de esos lugares. Cobertura parcial: aplica a entidades financieras (contrastada con el texto en español, leído el 2026-12-23 en EUR-Lex; aplica a entidades financieras; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json); [EBA GL/2019/02 (externalización)](https://www.eba.europa.eu/regulation-and-policy/internal-governance/guidelines-on-outsourcing-arrangements) · apartado 75(f) y 83: el acuerdo de funciones críticas o importantes debería fijar como mínimo los lugares (regiones o países) donde se prestará la función o se guardarán y tratarán los datos, y las condiciones, incluido el requisito de notificar si el proveedor propone cambiarlos (75(f)); en la externalización a proveedores de nube y en otras que impliquen datos personales o confidenciales, la entidad debería adoptar un enfoque basado en el riesgo sobre las ubicaciones de almacenamiento y tratamiento (83). Cobertura parcial: aplica a la externalización regulada y no dice qué países son aceptables (contrastada con el texto del informe final en PDF, leído el 2026-12-23; aplica a entidades de crédito y de pago; fuente no registrada: eba.europa.eu no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Requisitos de seguridad de datos y sistemas | `requeridos` | Revisión de cláusulas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-4: incluir en el contrato los requisitos funcionales y de aseguramiento de seguridad y privacidad, los controles necesarios, los requisitos de documentación y la asignación de responsabilidades. Cobertura parcial: describe el contenido de una adquisición de sistemas y no un contrato de servicio (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-9: exigir que los proveedores de servicios externos cumplan los requisitos de seguridad y privacidad de la organización y empleen los controles definidos. Cobertura parcial: no dice cómo se redacta la exigencia (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-161 Rev.1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) · SA-9(3) (guía C-SCRM): los requisitos de integridad, confidencialidad y disponibilidad de los datos y la información de la empresa se definen y se comparten con los proveedores, y se definen y documentan las consecuencias del incumplimiento de los requisitos de C-SCRM y de seguridad de los sistemas de información. Cobertura parcial: es guía de una mejora de SA-9 (contrastada con el texto del PDF de SP 800-161 Rev. 1 Upd. 1, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [DORA (Reglamento (UE) 2022/2554)](https://eur-lex.europa.eu/eli/reg/2022/2554/oj) · Artículo 30, apartado 2, letra c: los acuerdos incluirán, como mínimo, disposiciones sobre disponibilidad, autenticidad, integridad y confidencialidad en relación con la protección de los datos, incluidos los datos personales. Cobertura parcial: no dice qué controles (contrastada con el texto en español, leído el 2026-12-23 en EUR-Lex; aplica a entidades financieras; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json); [NIS2 (Directiva (UE) 2022/2555)](https://eur-lex.europa.eu/eli/dir/2022/2555/oj) · Artículo 21, apartado 2, letra d: la seguridad de la cadena de suministro incluye los aspectos de seguridad relativos a las relaciones entre cada entidad y sus proveedores o prestadores de servicios directos. Cobertura parcial: habla de proveedores directos y no de cláusulas (contrastada con el texto en español, leído el 2026-12-23 en EUR-Lex; aplica a entidades esenciales e importantes; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json); [EBA GL/2019/02 (externalización)](https://www.eba.europa.eu/regulation-and-policy/internal-governance/guidelines-on-outsourcing-arrangements) · apartado 82: cuando proceda, por ejemplo en la nube u otra externalización de TIC, la entidad debería definir los requisitos de seguridad de datos y sistemas en el acuerdo y supervisar su cumplimiento de forma continua. Cobertura parcial: usa el modal «where relevant» del original en inglés (contrastada con el texto del informe final en PDF, leído el 2026-12-23; aplica a entidades de crédito y de pago; fuente no registrada: eba.europa.eu no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Acceso y devolución de datos al terminar | `requeridos` | Expediente de contrato | [NIST SP 800-161 Rev.1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) · SA-9(3) (guía C-SCRM): se establecen acuerdos negociados para la terminación de la relación que garanticen una terminación segura, como eliminar los datos de los entornos en la nube. Cobertura parcial: es guía de una mejora de SA-9 (contrastada con el texto del PDF de SP 800-161 Rev. 1 Upd. 1, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [DORA (Reglamento (UE) 2022/2554)](https://eur-lex.europa.eu/eli/reg/2022/2554/oj) · Artículo 30, apartado 2, letra d: los acuerdos incluirán, como mínimo, disposiciones sobre las garantías de que la entidad pueda acceder a los datos personales y no personales tratados, recuperarlos y que le sean devueltos en un formato fácilmente accesible en caso de insolvencia, resolución o interrupción de las operaciones del proveedor o de terminación de los acuerdos. Cobertura parcial: no menciona la eliminación posterior (contrastada con el texto en español, leído el 2026-12-23 en EUR-Lex; aplica a entidades financieras; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json); [EBA GL/2019/02 (externalización)](https://www.eba.europa.eu/regulation-and-policy/internal-governance/guidelines-on-outsourcing-arrangements) · apartado 75(m): el acuerdo debería incluir disposiciones que garanticen que se pueda acceder a los datos propiedad de la entidad en caso de insolvencia, resolución o cese de las operaciones del proveedor. Cobertura parcial: habla del acceso y no de la devolución ni de la eliminación (contrastada con el texto del informe final en PDF, leído el 2026-12-23; aplica a entidades de crédito y de pago; fuente no registrada: eba.europa.eu no figura en sources.json); [OSA SP-042 Third Party Risk Management](https://www.opensecurityarchitecture.org/patterns/sp-042/) · T-42-010: dependencia de datos y falta de portabilidad: el proveedor guarda los datos en formatos propietarios sin un mecanismo viable de exportación y la salida es imposible sin perderlos (controles CP-02, SA-04 y SC-28). Cobertura parcial: describe la amenaza, no una cláusula (contrastada con la tarjeta local osa/patterns/sp-042.md, licencia CC BY-SA 4.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Asistencia del proveedor en incidentes | `requerida` | Revisión de cláusulas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-6(3): proporcionar la información del incidente al proveedor del producto o servicio y a otras organizaciones de la cadena de suministro; la organización decide qué información compartir. Cobertura parcial: describe lo que la organización comparte con el proveedor y no la asistencia que el proveedor debe prestar (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-161 Rev.1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) · IR-6(3) (guía C-SCRM): las comunicaciones de información de incidentes entre la empresa y los proveedores, en ambos sentidos, requieren protección; cualquier escalamiento o excepción respecto de ese reporte debería definirse claramente en el acuerdo. Cobertura parcial: trata de proteger la comunicación y no de la asistencia (contrastada con el texto del PDF de SP 800-161 Rev. 1 Upd. 1, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [NIST SP 800-161 Rev.1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) · SA-4 (guía C-SCRM): trabajar con los proveedores para identificar y definir procesos aceptables de respuesta a incidentes y de intercambio de información. Cobertura parcial: no habla del costo de la asistencia (contrastada con el texto del PDF de SP 800-161 Rev. 1 Upd. 1, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [DORA (Reglamento (UE) 2022/2554)](https://eur-lex.europa.eu/eli/reg/2022/2554/oj) · Artículo 30, apartado 2, letra f: los acuerdos incluirán, como mínimo, la obligación del proveedor de prestar asistencia a la entidad, sin coste adicional o a un coste determinado con anterioridad, cuando se produzca un incidente de TIC relacionado con el servicio. Cobertura parcial: aplica a entidades financieras (contrastada con el texto en español, leído el 2026-12-23 en EUR-Lex; aplica a entidades financieras; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json); [OSA SP-042 Third Party Risk Management](https://www.opensecurityarchitecture.org/patterns/sp-042/) · T-42-007: notificación tardía de incidentes: el proveedor sufre un incidente que afecta a los datos de la organización y avisa fuera de plazo (controles IR-06, IR-08 y SA-09). Cobertura parcial: describe la amenaza y no la asistencia (contrastada con la tarjeta local osa/patterns/sp-042.md, licencia CC BY-SA 4.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Derechos de terminación | `requeridos` | Expediente de contrato | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-9: la guía dice que los acuerdos de nivel de servicio identifican remedios y requisitos de respuesta ante el incumplimiento. Cobertura parcial: no habla de terminar el contrato (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-161 Rev.1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) · SA-9(3) (guía C-SCRM): las consecuencias del incumplimiento de los requisitos de C-SCRM y de seguridad de los sistemas de información se definen y documentan. Cobertura parcial: no menciona el derecho de terminar (contrastada con el texto del PDF de SP 800-161 Rev. 1 Upd. 1, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [DORA (Reglamento (UE) 2022/2554)](https://eur-lex.europa.eu/eli/reg/2022/2554/oj) · Artículo 30, apartado 2, letra h: los acuerdos incluirán, como mínimo, los derechos de terminación y los plazos mínimos de notificación de la terminación, conforme a las expectativas de las autoridades competentes. Cobertura parcial: no dice en qué supuestos (contrastada con el texto en español, leído el 2026-12-23 en EUR-Lex; aplica a entidades financieras; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json); [EBA GL/2019/02 (externalización)](https://www.eba.europa.eu/regulation-and-policy/internal-governance/guidelines-on-outsourcing-arrangements) · apartado 98: el acuerdo debería permitir expresamente terminarlo, conforme a la ley aplicable, en situaciones como el incumplimiento de la ley o del contrato por el proveedor, los cambios materiales (por ejemplo, de subcontratistas), las debilidades en la gestión y seguridad de datos confidenciales o personales y las instrucciones de la autoridad competente. Cobertura parcial: aplica a la externalización regulada (contrastada con el texto del informe final en PDF, leído el 2026-12-23; aplica a entidades de crédito y de pago; fuente no registrada: eba.europa.eu no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
| Requisitos de personal externo | `requeridos si el personal tiene acceso` | Revisión de cláusulas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PS-7: establecer requisitos de seguridad de personal para los proveedores externos, exigirles cumplir las políticas de personal de la organización y notificar los traslados o terminaciones de su personal con credenciales, insignias o privilegios, y monitorear su cumplimiento; la guía dice que se incluyan estos requisitos en los documentos de adquisición. Cobertura parcial: a quién se notifica y en qué plazo lo define la organización (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-161 Rev.1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) · PS-7 (guía C-SCRM): el personal de terceros con acceso a los sistemas y redes de la empresa debe cumplir los mismos requisitos de seguridad de personal que el de la empresa. Cobertura parcial: no habla de cláusulas (contrastada con el texto del PDF de SP 800-161 Rev. 1 Upd. 1, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
| Verificación de la versión final | `requerida antes de la firma` | Expediente de contrato | [NIST CSF 2.0](https://www.nist.gov/cyberframework) · GV.SC-05: los requisitos de ciberseguridad de la cadena de suministro se establecen, priorizan e integran en los contratos y otros acuerdos. Cobertura parcial: no dice cómo comprobar que el texto final los conserva (contrastada con el texto de NIST CSWP 29, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-4: incluir en el contrato los criterios de aceptación. Cobertura parcial: son los de aceptación de lo adquirido y no una verificación del texto del contrato (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-161 Rev.1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) · SA-4 (guía C-SCRM): establecer y mantener procedimientos de verificación y criterios de aceptación para los productos y servicios entregados. Cobertura parcial: habla de lo entregado y no de la versión firmada del contrato (contrastada con el texto del PDF de SP 800-161 Rev. 1 Upd. 1, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
| Aprobación de la firma | `legal y seguridad; el dueño del servicio si es crítico` | Expediente de contrato | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-9: la guía dice que la responsabilidad de gestionar los riesgos del uso de servicios externos sigue en manos de los funcionarios autorizadores. Cobertura parcial: no dice quién aprueba un contrato (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-9(1): verificar que la adquisición o externalización de servicios dedicados de seguridad de la información la aprueba quien defina la organización. Cobertura parcial: aplica solo a servicios dedicados de seguridad de la información (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST CSF 2.0](https://www.nist.gov/cyberframework) · GV.SC-06: se realizan la planificación y la debida diligencia para reducir los riesgos antes de entrar en relaciones formales con proveedores y otros terceros. Cobertura parcial: no dice quién aprueba la firma (contrastada con el texto de NIST CSWP 29, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V14 |
| Desviación del catálogo | `aprobada con motivo` | Catálogo de cláusulas | [NIST CSF 2.0](https://www.nist.gov/cyberframework) · GV.SC-05: los requisitos de ciberseguridad de la cadena de suministro se establecen, priorizan e integran en los contratos. Cobertura parcial: no habla de apartarse de un texto aprobado (contrastada con el texto de NIST CSWP 29, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [NIST SP 800-161 Rev.1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) · SA-4 (guía C-SCRM): establecer requisitos de C-SCRM de base y adaptables para incorporarlos a los acuerdos contractuales al contratar con proveedores. Cobertura parcial: respalda tener un texto base con variaciones y no dice quién aprueba una desviación (contrastada con el texto del PDF de SP 800-161 Rev. 1 Upd. 1, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-5: emplear las estrategias de adquisición, las herramientas contractuales y los métodos de contratación que defina la organización para protegerse de los riesgos de la cadena de suministro. Cobertura parcial: no habla de desviaciones de una cláusula tipo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V15 |
| Acceso al expediente | `según la necesidad del rol` | Expediente de contrato | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el principio de mínimo privilegio, de modo que solo se permitan los accesos autorizados necesarios para las tareas asignadas. Cobertura parcial: no dice quién lee un expediente de contrato (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema. Cobertura parcial: no dice qué roles necesitan los contratos y las matrices (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-5: la guía dice que los contratos pueden especificar requisitos de protección de la documentación. Cobertura parcial: trata de la documentación del desarrollo y no del expediente del contrato (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V16 |
| Edición del catálogo | `responsable legal` | Catálogo de cláusulas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el principio de mínimo privilegio, de modo que solo se permitan los accesos autorizados necesarios para las tareas asignadas. Cobertura parcial: no dice quién edita un catálogo de cláusulas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema. Cobertura parcial: no dice quién cambia una cláusula aprobada (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V17 |
| Revisión en renovación o cambio de alcance | `en renovación o cambio de alcance` | Expediente de contrato | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-2: el plan de gestión del riesgo de la cadena de suministro se revisa y actualiza con la frecuencia definida o cuando se requiera para atender cambios de amenaza, de la organización o del entorno. Cobertura parcial: habla del plan y no de un contrato (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-3(1): actualizar la evaluación del riesgo de la cadena de suministro cuando haya cambios significativos en la cadena relevante o cambios del sistema, del entorno u otras condiciones que lo requieran. Cobertura parcial: no dice qué eventos disparan la revisión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST CSF 2.0](https://www.nist.gov/cyberframework) · GV.SC-07: los riesgos que plantean un proveedor, sus productos y servicios y otros terceros se comprenden, registran, priorizan, evalúan, responden y monitorean durante la relación. Cobertura parcial: no fija eventos (contrastada con el texto de NIST CSWP 29, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [EBA GL/2019/02 (externalización)](https://www.eba.europa.eu/regulation-and-policy/internal-governance/guidelines-on-outsourcing-arrangements) · apartado 100: cuando el riesgo, la naturaleza o la escala de una función externalizada haya cambiado materialmente, la entidad debería volver a evaluar su criticidad o importancia. Cobertura parcial: habla de la criticidad y no de los requisitos contractuales (contrastada con el texto del informe final en PDF, leído el 2026-12-23; aplica a entidades de crédito y de pago; fuente no registrada: eba.europa.eu no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V18 |
| Respuesta mínima al origen | `solo un código de motivo` | Revisión de cláusulas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error que den la información necesaria para corregir sin revelar información que pueda explotarse. Cobertura parcial: trata de mensajes de error de un sistema y no de una revisión de cláusulas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V19 |
| Campos del registro | `ocho campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: el registro contiene qué ocurrió, cuándo, dónde, el origen, el resultado y la identidad de los sujetos u objetos asociados. Cobertura parcial: no fija los ocho campos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría para los eventos definidos con el contenido definido en AU-3. Cobertura parcial: no dice qué decisiones auditar (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V20 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov de SP 800-53 no se leyó. De NIST SP 800-161 Rev. 1 Upd. 1 se leyó el PDF en nvlpubs.nist.gov (la página de csrc.nist.gov solo trae la ficha) en la guía C-SCRM de SA-4, SA-9(3), SR-3(3), SR-8, IR-6(3), PS-7 y AU-3, y del CSF 2.0 (NIST CSWP 29, también en nvlpubs.nist.gov) el texto de GV.SC-05, GV.SC-06, GV.SC-07 y GV.SC-10; nvlpubs.nist.gov no figura en `sources.json`, y las cláusulas lo dicen con la fórmula «fuente no registrada: nvlpubs.nist.gov no figura en sources.json» (para EUR-Lex, «ese enlace de eur-lex.europa.eu no figura en sources.json»; para las directrices de la EBA, «eba.europa.eu no figura en sources.json»). DORA (artículo 30 completo, además de los artículos 28 y 29) y NIS2 (artículos 21 y 23) se leyeron en español en EUR-Lex, y las directrices de la EBA sobre externalización (EBA/GL/2019/02, apartados 75, 78, 79, 82, 83, 87, 92, 98, 99 y 100) en el PDF del informe final; esos enlaces tampoco están en `sources.json`. DORA y las directrices de la EBA aplican a entidades financieras y NIS2 a entidades esenciales e importantes: no son un requisito general. De CSA se leyó la página pública del CCM, sin el texto de sus controles ni el CAIQ. ISO/IEC 27036 es una norma de pago y no se leyó. La columna «Revisión» de la parametría dice «revisada» cuando alguna cláusula sostiene el principio, siempre con cobertura parcial declarada, e «hipótesis» cuando ninguna fija el valor o la regla. Las citas no tuvieron revisión independiente.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Plazo de notificación definido en el contrato | **Parcial.** SR-8 pide acuerdos y procedimientos de notificación con la cadena, la guía de SP 800-161 pide exigir al proveedor acuerdos con su propia cadena, GV.SC-05 integrar los requisitos en los contratos, DORA 30(3)(b) pactar plazos de notificación para funciones esenciales o importantes y la EBA 75(j) fijar las obligaciones de información del proveedor. Ninguna fija el plazo ni el canal |
| Plazo máximo de notificación del proveedor | **Hipótesis (valor).** DORA 30(3)(b) pide pactar el plazo sin dar un número, y NIS2 23(4) fija 24 y 72 horas para la entidad ante su CSIRT, no para el proveedor. Las 24 horas y el tope de 72 son del laboratorio, alineados con el patrón «Gestión de incidente de proveedor» |
| Derechos de auditoría revisados | **Parcial.** SA-9 pide monitorear el cumplimiento del proveedor, la guía de SA-4 que el contrato aborde el monitoreo de sus sistemas, SR-6 que la revisión pueda hacerla un tercero independiente, DORA 30(3)(e) y la EBA 87 acceso, inspección y auditoría ilimitados para funciones esenciales o críticas y la EBA 92 evaluar la evidencia de terceros sin confiar solo en ella. Ninguna dice qué derecho mínimo exigir a un servicio que no es crítico |
| Plan de salida exigido si es crítico | **Parcial.** SA-4 pide requisitos de seguridad en el contrato sin hablar de salida; la guía de SA-9(3) pide acuerdos de terminación segura, GV.SC-10 disposiciones posteriores a la conclusión, DORA 30(3)(f) un período transitorio obligatorio y la EBA 99 un período de transición y apoyo al traslado. Qué servicio es crítico lo decide la organización |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe contener un registro y menciona los riesgos de privacidad, y su guía C-SCRM pide manejar los registros con seguridad; ninguna dice qué excluir |
| Condiciones de subcontratación | **Parcial.** SR-3(3) y su guía piden trasladar los controles a los subcontratistas, DORA 30(2)(a) indicar si se permite subcontratar y con qué condiciones, y la EBA 78 y 79 un aviso con plazo para evaluar y oponerse, el derecho a terminar ante una subexternalización indebida y los mismos derechos de acceso y auditoría. Ninguna fija los días del aviso; el aviso operativo de un cambio de subencargado queda en otros patrones |
| Ubicación de datos y servicios | **Parcial.** SA-9(5) pide restringir la ubicación, DORA 30(2)(b) y la EBA 75(f) incluir las ubicaciones y el aviso previo de un cambio y la EBA 83 un enfoque basado en el riesgo. Ninguna fija qué países son aceptables |
| Requisitos de seguridad de datos y sistemas | **Parcial.** SA-4 y SA-9 piden incluir requisitos de seguridad en la adquisición, la guía de SA-9(3) definir los requisitos de integridad, confidencialidad y disponibilidad y las consecuencias de no cumplirlos, DORA 30(2)(c) disposiciones sobre protección de datos, la EBA 82 definirlos cuando proceda (where relevant en el original) y NIS2 21(2)(d) la seguridad de la cadena con proveedores directos. Ninguna dice qué controles exigir |
| Acceso y devolución de datos al terminar | **Parcial.** La guía de SA-9(3) pide una terminación segura, como eliminar los datos de la nube, DORA 30(2)(d) garantías de acceso, recuperación y devolución en un formato accesible y la EBA 75(m) acceso en caso de insolvencia. Ninguna fija el formato ni los plazos; la eliminación posterior sale de la guía de SA-9(3) |
| Asistencia del proveedor en incidentes | **Parcial.** IR-6(3) y su guía tratan de lo que la organización comparte con el proveedor y de proteger esa comunicación, la guía de SA-4 pide definir procesos de respuesta e intercambio y DORA 30(2)(f) la asistencia sin coste adicional o a un coste determinado con anterioridad. Es una cláusula de entidades financieras y su extensión a otros sectores es de este patrón |
| Derechos de terminación | **Parcial.** SA-9 y su guía piden remedios ante el incumplimiento, DORA 30(2)(h) derechos de terminación y plazos de aviso y la EBA 98 los supuestos en que debería poder terminarse. Ninguna dice cuándo la organización debe ejercerlos |
| Requisitos de personal externo | **Parcial.** PS-7 pide requisitos de personal para los proveedores y que notifiquen traslados y terminaciones del personal con credenciales o privilegios, y su guía C-SCRM que cumplan los mismos requisitos que el personal propio. A quién avisar y en qué plazo lo define la organización |
| Verificación de la versión final | **Hipótesis.** GV.SC-05 pide integrar los requisitos en los contratos y SA-4 incluir criterios de aceptación y verificar lo entregado. Ninguna dice cómo comprobar que el texto firmado conserva la matriz |
| Aprobación de la firma | **Hipótesis.** SA-9 dice que la responsabilidad sobre los servicios externos sigue en manos de los funcionarios autorizadores, SA-9(1) pide la aprobación de la organización solo para los servicios dedicados de seguridad y GV.SC-06 la debida diligencia antes de la relación. Ninguna dice quién aprueba la firma |
| Desviación del catálogo | **Hipótesis.** GV.SC-05 y SR-5 piden integrar los requisitos mediante herramientas contractuales y la guía de SA-4 requisitos base y adaptables. Ninguna dice quién aprueba apartarse de un texto aprobado |
| Acceso al expediente | **Hipótesis.** AC-6 y AC-3 piden mínimo privilegio y hacer cumplir las autorizaciones, y SR-5 menciona la protección de documentación en los contratos; ninguna dice quién lee un expediente de contrato |
| Edición del catálogo | **Hipótesis.** AC-6 y AC-3 piden mínimo privilegio y hacer cumplir las autorizaciones; ninguna dice quién edita un catálogo de cláusulas |
| Revisión en renovación o cambio de alcance | **Parcial.** SR-2 pide revisar el plan cuando se requiera para atender cambios, RA-3(1) actualizar la evaluación ante cambios significativos, GV.SC-07 monitorear durante la relación y la EBA 100 reevaluar la criticidad si cambió el riesgo, la naturaleza o la escala. Ninguna lista los eventos ni habla de la renovación de un contrato |
| Respuesta mínima al origen | **Hipótesis.** SI-11 pide mensajes de error sin información explotable; ninguna habla de la respuesta de una revisión de cláusulas |
| Campos del registro | **Hipótesis (valor).** AU-3 y AU-12 dicen qué debe contener un registro y que se genere; los ocho campos y qué decisiones auditar son criterio del patrón |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Plazo de notificación definido en el contrato | `definido en el contrato` | el contrato fija el plazo y el canal de notificación de incidentes; un contrato sin plazo de notificación no pasa la revisión | Un proveedor avisa tarde o por un canal impreciso y la organización no puede exigirlo. | Plazos muy cortos pueden ser inalcanzables o encarecer el servicio. | V01 |
| Derechos de auditoría revisados | `revisados` | el contrato incluye el derecho de auditar o el de recibir evidencia equivalente; un contrato sin ninguno de los dos no pasa la revisión | No se puede verificar lo que el proveedor promete. | Cláusulas amplias de auditoría pueden resistir la negociación y encarecer el servicio. | V02 |
| Plan de salida exigido si es crítico | `requerido si es crítico` | los servicios críticos exigen en el contrato un plan de salida con período de transición, devolución y eliminación de datos; un contrato crítico sin plan de salida se bloquea | No se puede dejar al proveedor sin una crisis. | Un plan de salida detallado tiene costo para ambas partes. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible del contrato | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Plazo máximo de notificación del proveedor | `24 horas` | el contrato fija un máximo numérico de horas, de 24 como valor de laboratorio y con tope de 72, desde que el proveedor tiene constancia del incidente hasta que avisa; un plazo sin cifra o mayor que el máximo no pasa la revisión | Un plazo sin cifra o de varios días deja a la organización sin margen para sus propias obligaciones de aviso. | Un plazo muy corto puede ser inalcanzable para el proveedor, encarecer el servicio o producir avisos sin información útil. | V05 |
| Condiciones de subcontratación | `autorización o aviso previo y traslado de requisitos` | el contrato dice si se permite subcontratar, con qué condiciones, exige aviso previo o autorización de los cambios y traslada a los subcontratistas los requisitos de seguridad y los derechos de auditoría | El proveedor cambia de subencargado sin avisar y el riesgo de cuarta parte llega sin evaluar. | Exigir autorización para cada cambio frena al proveedor y encarece el servicio. | V06 |
| Ubicación de datos y servicios | `especificada, con aviso de cambio` | el contrato especifica los países o regiones donde se prestan los servicios y se tratan y guardan los datos, e incluye el aviso previo de cualquier cambio de ubicación | El proveedor traslada los datos a otra jurisdicción y la organización se entera después. | Fijar ubicaciones cierra opciones de operación y puede encarecer el servicio. | V07 |
| Requisitos de seguridad de datos y sistemas | `requeridos` | el contrato define los requisitos de seguridad de datos y sistemas que el proveedor debe cumplir y las consecuencias de no cumplirlos; un contrato sin ellos no pasa la revisión | La seguridad queda en promesas y no se puede exigir ni reclamar. | Requisitos muy detallados se desactualizan y obligan a renegociar cada cambio técnico. | V08 |
| Acceso y devolución de datos al terminar | `requeridos` | el contrato garantiza el acceso, la recuperación y la devolución de los datos en un formato accesible al terminar o ante la insolvencia del proveedor, y fija su eliminación posterior; un contrato sin esa garantía no pasa la revisión | La organización no recupera sus datos o los recupera en un formato que no puede usar. | Exigir formatos y plazos de devolución concretos puede encarecer el servicio. | V09 |
| Asistencia del proveedor en incidentes | `requerida` | el contrato obliga al proveedor a prestar asistencia en un incidente relacionado con el servicio, con el costo definido de antemano; un contrato sin esa obligación no pasa la revisión | En un incidente el proveedor cobra la asistencia o la niega y la organización negocia en plena crisis. | Una asistencia ilimitada y gratuita puede trasladarse al precio del servicio. | V10 |
| Derechos de terminación | `requeridos` | el contrato reconoce el derecho de terminar ante un incumplimiento de seguridad, un cambio material de subcontratistas o una debilidad en la protección de los datos, con plazos de aviso definidos | La organización queda atada a un proveedor que incumple. | Causas de terminación muy amplias aumentan el precio y la resistencia del proveedor. | V11 |
| Requisitos de personal externo | `requeridos si el personal tiene acceso` | si el personal del proveedor tiene credenciales o privilegios, el contrato le exige cumplir la política de personal de la organización y avisar de sus traslados o bajas | Personal del proveedor que ya no trabaja allí conserva credenciales o privilegios. | Exigir la política de personal propia a un proveedor con muchos clientes puede resultar inviable. | V12 |
| Verificación de la versión final | `requerida antes de la firma` | antes de la firma, la versión final se compara con la matriz cláusula-requisito; una cláusula eliminada o debilitada bloquea la firma hasta que se apruebe la desviación | Una ronda de negociación elimina una cláusula y nadie lo advierte hasta el incidente. | Comparar cada versión retrasa las rondas de negociación. | V13 |
| Aprobación de la firma | `legal y seguridad; el dueño del servicio si es crítico` | la firma exige la aprobación de legal y de seguridad, y la del dueño del servicio si el servicio es crítico, sobre la versión final verificada | Se firma un contrato sin que quien responde del riesgo lo haya visto. | Exigir más aprobaciones retrasa contratos de bajo riesgo. | V14 |
| Desviación del catálogo | `aprobada con motivo` | una cláusula que se aparta del catálogo aprobado, por ejemplo porque el proveedor la suaviza en su contrapropuesta, solo entra con motivo y con la aprobación de legal y de seguridad, y queda registrada | La negociación debilita cláusulas sin que nadie lo apruebe ni lo registre. | Exigir aprobación para cada cambio de redacción satura a legal y a seguridad. | V15 |
| Acceso al expediente | `según la necesidad del rol` | solo los roles que lo necesitan leen el expediente, que muestra qué exige la organización, qué falta y qué plazos pactó | Un rol sin necesidad conoce las cláusulas que faltan y los plazos pactados, que sirven a un atacante o a un competidor. | Restringir de más obliga a pedir permisos para cada consulta y empuja a copiar los contratos. | V16 |
| Edición del catálogo | `responsable legal` | solo el responsable legal edita el catálogo, cada cambio crea una versión y el evento guarda quién lo hizo | Una cláusula aprobada cambia sin versión ni responsable y los contratos nuevos heredan el cambio. | Concentrar la edición en un rol crea un cuello de botella. | V17 |
| Revisión en renovación o cambio de alcance | `en renovación o cambio de alcance` | una renovación o un cambio de alcance del servicio deja el contrato con la revisión de requisitos pendiente hasta que seguridad y legal la hagan | Un contrato renovado conserva requisitos que ya no cubren el servicio. | Revisar cada ajuste menor genera ruido y se acaba ignorando. | V18 |
| Respuesta mínima al origen | `solo un código de motivo` | al origen vuelve la decisión y un código de motivo; el detalle de qué cláusula falló queda solo en el registro y en la matriz de cobertura | La respuesta revela la estrategia de negociación o qué cláusulas se aceptarían. | Menos detalle en la respuesta obliga a consultar la matriz para corregir. | V19 |
| Campos del registro | `ocho campos` | cada decisión deja un evento con marca de tiempo, correlación, sujeto, decisión, motivo, versión de política, operación y objeto | No se puede demostrar quién aprobó una desviación ni con qué versión del contrato. | Más campos aumentan el volumen y el riesgo de guardar datos sensibles. | V20 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Revisión de cláusulas | [Parámetros del componente](config.yaml) | [Plazo de notificación definido en el contrato](Validacion.md#v01)<br>[Derechos de auditoría revisados](Validacion.md#v02)<br>[Plazo máximo de notificación del proveedor](Validacion.md#v05)<br>[Condiciones de subcontratación](Validacion.md#v06)<br>[Ubicación de datos y servicios](Validacion.md#v07)<br>[Requisitos de seguridad de datos y sistemas](Validacion.md#v08)<br>[Asistencia del proveedor en incidentes](Validacion.md#v10)<br>[Requisitos de personal externo](Validacion.md#v12)<br>[Respuesta mínima al origen](Validacion.md#v19) |
| Expediente de contrato | [Parámetros del componente](config.yaml) | [Plan de salida exigido si es crítico](Validacion.md#v03)<br>[Acceso y devolución de datos al terminar](Validacion.md#v09)<br>[Derechos de terminación](Validacion.md#v11)<br>[Verificación de la versión final](Validacion.md#v13)<br>[Aprobación de la firma](Validacion.md#v14)<br>[Acceso al expediente](Validacion.md#v16)<br>[Revisión en renovación o cambio de alcance](Validacion.md#v18) |
| Catálogo de cláusulas | [Parámetros del componente](config.yaml) | [Desviación del catálogo](Validacion.md#v15)<br>[Edición del catálogo](Validacion.md#v17) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del registro](Validacion.md#v20) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_contratacion_simulado.py`](pruebas/test_contratacion_simulado.py) | Criterio de V01 a V20 contra un revisor de contratos simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), y contra variantes defectuosas de `config.yaml`. Los contratos, las cláusulas y los roles son diccionarios en memoria con nombres sintéticos; no hay proveedor, contrato, documento ni persona reales, y ninguna prueba contacta a un proveedor. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1
```

## Operación y escenarios de fallo

- Proveedor se niega a una cláusula: se evalúa la aceptación del riesgo; la desviación entra solo con motivo y con la aprobación de legal y de seguridad, y queda registrada.
- Cláusula ambigua: Legal reformula; un plazo sin cifra o mayor que el máximo no pasa la revisión.
- Contrato crítico sin plan de salida o sin garantía de devolución de datos: se bloquea hasta que se agregue o se acepte el riesgo por quien corresponde.
- Versión final que pierde una cláusula de la matriz: se bloquea la firma y se devuelve a la negociación.
- Firma sin la aprobación que corresponde a la criticidad: se rechaza y el intento queda en el registro.
- Renovación o cambio de alcance: el contrato queda con la revisión pendiente hasta que seguridad y legal revisen los requisitos.
- Rol sin necesidad que pide el expediente o edita el catálogo: recibe un rechazo y el intento queda en el registro.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; SP 800-161, el CSF 2.0, DORA, NIS2 y las directrices de la EBA con su texto (leído en hosts que no figuran en `sources.json`); CSA solo con su página pública y OSA con la tarjeta local. ISO/IEC 27036 no se leyó. OWASP API Security no aplica a este patrón, que no es una API.
- **Aplicabilidad:** DORA y las directrices de la EBA aplican a entidades financieras y NIS2 a entidades esenciales e importantes; fuera de ellas son contexto, no requisito. Las citas dicen qué texto se leyó; no afirman que el patrón cumpla esas normas. Los artículos de DORA y los apartados de la EBA piden esas cláusulas como mínimo para funciones esenciales o críticas; aplicarlas a cualquier contrato crítico es una extensión de este patrón.
- **Valores:** las 24 horas del máximo de notificación (tope 72) y todos los valores de `config.yaml` son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo y no toca ningún proveedor. Los contratos del simulador son diccionarios sintéticos.
- **Texto real del contrato:** el patrón no puede comprobar desde dentro que una cláusula declarada sea exigible ni que una cláusula presente no esté debilitada; V13 y V15 prueban referencias de cláusula y aprobaciones, y la lectura jurídica sigue siendo manual.
- **Qué es crítico y quién firma:** la criticidad de un servicio, la aceptación del riesgo de una desviación y la autoridad de firma son juicios de personas; el patrón exige que queden registrados, no los toma.
- **Dependencias:** el aviso de cambio de subencargados y su vínculo con la debida diligencia y el mapa de dependencia, la asistencia real ante un incidente y la prueba de la salida pertenecen a otros patrones y al dominio 13 y solo se registran. El seguro del proveedor (OSA T-42-012, EBA 75(k)) y la cooperación con las autoridades (DORA 30(2)(g), EBA 75(n)) no se modelan.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.
- **OSA:** SP-042 se leyó; ver «Estándares y fundamentos técnicos».
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Definir un catálogo de cláusulas con un responsable legal y versiones.
2. Fijar los requisitos mínimos por tema (plazo y máximo de notificación, auditoría, subcontratación, ubicación, seguridad de datos, devolución de datos, asistencia, terminación y personal) y crear la matriz.
3. Fijar qué servicios son críticos y quién aprueba la firma según la criticidad.
4. Exigir motivo y la aprobación de legal y de seguridad para apartarse del catálogo.
5. Verificar la versión final contra la matriz antes de firmar.
6. Revisar los requisitos en cada renovación o cambio de alcance y limitar quién lee el expediente.
7. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SR-8, SA-4, SA-9, SA-9(1), SA-9(5), SR-3(3), SR-5, SR-6, SR-2, RA-3(1), IR-6(3), PS-7, AC-6, AC-3, SI-11, AU-3 y AU-12. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov no se leyó. IR-6 (base) se leyó y se retiró del plazo de notificación: trata del reporte de incidentes del personal propio y no del aviso de un proveedor; antes se citaba. SR-3 (base) se leyó y no se usa. SR-6 se mantiene en los derechos de auditoría con cobertura parcial, porque habla de la revisión y no del derecho contractual.
- [NIST SP 800-161 Rev. 1 Upd. 1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final): se leyó el PDF en nvlpubs.nist.gov (host no registrado en `sources.json`) en la guía C-SCRM de SA-4 (requisitos base y adaptables, monitoreo en el contrato, procesos de respuesta a incidentes), SA-9(3) (requisitos de datos, consecuencias del incumplimiento, fin de la relación y terminación segura), SR-3(3), SR-8, IR-6(3), PS-7 y AU-3.
- [NIST CSF 2.0](https://www.nist.gov/cyberframework): se leyó el texto de GV.SC-05, GV.SC-06, GV.SC-07 y GV.SC-10 en el PDF de NIST CSWP 29 (nvlpubs.nist.gov, host no registrado).
- [DORA, Reglamento (UE) 2022/2554](https://eur-lex.europa.eu/eli/reg/2022/2554/oj): artículo 30 completo (apartados 1 a 5), leído en español en EUR-Lex (fuente no registrada). El apartado 2 fija las cláusulas mínimas de todo contrato de TIC y el apartado 3 las adicionales para funciones esenciales o importantes (niveles de servicio, notificación, planes de contingencia, pruebas de penetración, auditoría y estrategias de salida). El apartado 4 menciona las cláusulas contractuales tipo. Aplica a entidades financieras.
- [NIS2, Directiva (UE) 2022/2555](https://eur-lex.europa.eu/eli/dir/2022/2555/oj): artículo 21, apartado 2 (letra d), y artículo 23, apartado 4, leídos en español en EUR-Lex (fuente no registrada). Trata de la seguridad de la cadena de suministro respecto de los proveedores directos y de los plazos de la entidad ante su CSIRT. Aplica a entidades esenciales e importantes.
- [EBA GL/2019/02 sobre externalización](https://www.eba.europa.eu/regulation-and-policy/internal-governance/guidelines-on-outsourcing-arrangements): apartados 75 (contenido mínimo del acuerdo), 76 a 80 (subexternalización), 82 a 84 (seguridad de datos y sistemas), 85 a 97 (derechos de acceso, información y auditoría), 98 y 99 (terminación y salida) y 100 (supervisión), leídos en el PDF del informe final (fuente no registrada). Aplica a entidades de crédito y de pago.
- [CSA CCM y STAR](https://cloudsecurityalliance.org/research/cloud-controls-matrix): se leyó la página pública del CCM; no se leyó el texto de sus controles ni el CAIQ. `cloudsecurityalliance.org` sí figura en `sources.json`. No se usa en los parámetros.
- [OSA SP-042 Third Party Risk Management](../../../../osa/patterns/sp-042.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-042/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta local. Correspondencia: T-42-007 (notificación tardía de incidentes; IR-06, IR-08, SA-09) con el plazo y el máximo de notificación y la asistencia (V01, V05 y V10); T-42-009 (cambio de subencargado sin aviso; SR-03, SR-05, SA-09) con las condiciones de subcontratación (V06), cuyo aviso operativo queda fuera del patrón; T-42-004 (salida o insolvencia del proveedor; CP-02, SA-04, PM-09) y T-42-010 (dependencia de datos; CP-02, SA-04, SC-28) con el plan de salida y la devolución de datos (V03 y V09), que cubren la cláusula y no la prueba de la salida (dominio 13). T-42-011 (incumplimiento regulatorio a través del proveedor) y T-42-012 (seguro del proveedor) no se modelan. SP-042 no trae un parámetro de plazo ni de aprobación de la firma.
- ISO/IEC 27036 (norma de pago): no se leyó ni se marca contrastada.
- Los demás valores (máximo de horas, roles y campos del evento) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
