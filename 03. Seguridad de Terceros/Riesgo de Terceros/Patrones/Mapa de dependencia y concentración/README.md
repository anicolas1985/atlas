# Mapa de dependencia y concentración

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Los servicios y sus proveedores se modelan como un grafo de dependencias, incluidos los subencargados, para ver concentraciones y alternativas. El proveedor es un tercero fuera del límite de confianza: lo que declara entra como declarado, cada plataforma se resuelve a un identificador canónico, una alternativa solo cuenta con una prueba vigente y sobre otra plataforma, y una concentración solo se acepta con motivo, responsable y vencimiento.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-23, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Inventario contractual, relaciones con subencargados, concentración de proveedores, alternativas con evidencia y revisión ante cambios |
| Alcance ampliado (versión 0.2) | Origen de cada relación (declarada o verificada), identificador canónico de plataforma, umbral de concentración y vencimiento de su aceptación, prueba vigente e independencia de la alternativa, antigüedad máxima del mapa, propietario por dependencia, acceso al mapa y edición del inventario, respuesta mínima y ocho campos del evento |
| Fuera de alcance | Evaluación individual de cada proveedor |
| Fuera de alcance ampliado (versión 0.2) | La continuidad y la recuperación reales (dominio 13, patrones de resiliencia), la evaluación de cada proveedor (patrón «Due diligence de SaaS crítico»), el aviso de cambio de subencargados y las cláusulas del contrato (patrón «Requisitos de seguridad en contratación») y los sistemas reales de inventario, de registro de plataformas y de gestión de riesgos |

## Aplicabilidad

**Úsalo cuando:** varios servicios dependen sin saberlo de la misma plataforma y la organización no ha visto la concentración de riesgo.

**No lo uses (o adáptalo) cuando:** no hay inventario contractual de servicios ni proveedores.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Dos proveedores críticos parecían independientes. Cuando una nube de la que ambos dependían falló, los dos cayeron a la vez y la alternativa prevista nunca se había probado: el mapa no incluía a los subencargados y la misma nube figuraba con dos nombres.

**La idea.** El inventario contractual se importa a un motor que verifica identificadores, relaciones, propietario y origen de cada relación, sin asumir independencia. La declaración de subencargados del proveedor, un tercero fuera del límite de confianza, entra como declarada hasta que se verifica. Cada plataforma se resuelve a un identificador canónico y el grafo muestra qué servicios críticos caen juntos; una concentración solo se acepta con motivo, responsable y vencimiento. Una alternativa solo cuenta con una prueba vigente y sobre otra plataforma, el mapa se revisa ante cambios y vence si no se toca, y solo lo leen quienes lo necesitan.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se importa el inventario contractual**

Servicios, proveedores y relaciones, con identificador, propietario y origen; el proveedor declara sus subencargados y esa declaración no se da por verificada.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph PRV["Proveedores y subencargados (terceros)<br/>&nbsp;"]
  DEC[/"📄 Declaración de subencargados del proveedor"/]
 end
 subgraph INV["Inventario contractual<br/>&nbsp;"]
  A["👤 Inventario contractual<br/>servicios y proveedores"]
 end
 subgraph MOT["Motor de relaciones<br/>&nbsp;"]
  B["🛡 Motor de relaciones<br/>identificadores, relaciones"]
 end
 A -->|"F01 · importación de servicios"| B
 DEC -->|"F08 · declaración de subencargados"| B
 B -->|"F03 · resultado"| A
 style PRV fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style INV fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 style MOT fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Inventario contractual → Motor de relaciones | Importación estructurada de servicios | vendor_id, service_id, depends_on, criticality, owner_ref | 🔒 interno | El motor verifica identificadores, relaciones, subencargados y propietario; no asume independencia. |
| F08 | Declaración de subencargados del proveedor → Motor de relaciones | Declaración del proveedor | vendor_id, subencargados, origen, declared_at | 🔒 interno | La relación se guarda como declarada hasta que la organización la verifica; el mapa muestra el origen. |
| F03 | Motor de relaciones → Inventario contractual | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se construye el grafo**

El motor resuelve cada plataforma a un identificador canónico, une subencargados y plataformas y detecta quién cae junto.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph MOT["Motor de relaciones<br/>&nbsp;"]
  B["🛡 Motor de relaciones<br/>identificadores, relaciones"]
  SUB[("🔗 Subencargados y plataformas")]
  CON{{"⚠ Detección de concentración"}}
 end
 subgraph RIE["Gestión de riesgos<br/>&nbsp;"]
  C[("⚙ Gestión de riesgos<br/>dependencias y alternativas")]
 end
 B -->|"F05 · resolver subencargados"| SUB
 SUB -->|"F06 · relaciones y plataformas comunes"| CON
 CON -->|"F11 · concentración detectada"| C
 style MOT fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style RIE fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Motor de relaciones → Subencargados y plataformas | Resolución de relaciones | vendor_id, depends_on, platform_id | 🔒 interno | No se asume independencia entre proveedores; cada plataforma se resuelve a su identificador canónico. |
| F06 | Subencargados y plataformas → Detección de concentración | Cálculo de grafo | dependency_id, affected_services | 🔒 interno | Dos servicios críticos sobre la misma plataforma se agrupan para su evaluación. |
| F11 | Detección de concentración → Gestión de riesgos | Concentración y aceptación | dependency_id, affected_services, accepted_by, expires_at | 🔒 interno | Más de un servicio crítico sobre la misma plataforma se marca; una aceptación lleva motivo, responsable y vencimiento. |

**3. Se evalúa la recuperabilidad**

El dueño confirma cada dependencia y si existe una alternativa con evidencia de prueba vigente y sobre otra plataforma; el mapa se revisa ante cambios y vence si no se toca.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph MOT["Motor de relaciones<br/>&nbsp;"]
  B["🛡 Motor de relaciones<br/>identificadores, relaciones"]
 end
 subgraph RIE["Gestión de riesgos<br/>&nbsp;"]
  C[("⚙ Gestión de riesgos<br/>dependencias y alternativas")]
  ALT[/"🛟 Alternativa con evidencia de prueba"/]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄 Registro protegido")]
 end
 B -->|"F02 · grafo y riesgo"| C
 C -->|"F07 · exigir alternativa probada"| ALT
 B -.->|"F04 · decisión y correlación"| L
 style MOT fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style RIE fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Motor de relaciones → Gestión de riesgos | Grafo de dependencias y riesgo | dependency_id, affected_services, alternative_status | 🔒 interno | El dueño confirma la dependencia y la recuperabilidad. |
| F07 | Gestión de riesgos → Alternativa con evidencia de prueba | Consulta de alternativa | alternative_status, evidencia, platform_id | 🔒 interno | Una alternativa sin prueba vigente o sobre la misma plataforma no cuenta. |
| F04 | Motor de relaciones → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

**4. Se consulta y se edita el mapa**

Solo los roles que lo necesitan leen el mapa y solo el dueño del servicio edita el inventario.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph INV["Inventario contractual<br/>&nbsp;"]
  A["👤 Inventario contractual<br/>servicios y proveedores"]
 end
 subgraph RIE["Gestión de riesgos<br/>&nbsp;"]
  C[("⚙ Gestión de riesgos<br/>dependencias y alternativas")]
 end
 subgraph ACC["Consulta y edición<br/>&nbsp;"]
  LEC["👤 Lector del mapa<br/>riesgos, soporte"]
  OWN["👤 Dueño del servicio"]
 end
 LEC -.->|"F09 · consulta del mapa 🔒"| C
 OWN -.->|"F10 · alta o cambio de dependencias 🔒"| A
 style INV fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 style RIE fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style ACC fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#0891b2,stroke-width:1.6px
 linkStyle 1 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F09 | Lector del mapa → Gestión de riesgos | Consulta autorizada | actor_ref, rol, consulta | 🔒 confidencial | Solo gestión de riesgos y el dueño del servicio leen el mapa. |
| F10 | Dueño del servicio → Inventario contractual | Edición del inventario | actor_ref, service_id, criticality, cambio | 🔒 confidencial | Solo el dueño del servicio edita dependencias y criticidad; el evento guarda quién lo hizo. |

_Zonas: 🟥 Zona no confiable · 🟪 Datos · 🟧 Borde · 🟨 Gobierno y decisión · 🟦 Identidad · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F11 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_DEC as 📄 Declaración de subencargados del proveedor
 participant n_A as 👤 Inventario contractual<br/>servicios y proveedores
 participant n_B as 🛡 Motor de relaciones<br/>identificadores, relaciones
 participant n_SUB as 🔗 Subencargados y plataformas
 participant n_CON as ⚠ Detección de concentración
 participant n_C as ⚙ Gestión de riesgos<br/>dependencias y alternativas
 participant n_ALT as 🛟 Alternativa con evidencia de prueba
 participant n_LEC as 👤 Lector del mapa<br/>riesgos, soporte
 participant n_OWN as 👤 Dueño del servicio
 participant n_L as 🗄 Registro protegido
 rect rgb(224,242,254)
 Note over n_DEC,n_B: 1. Se importa el inventario contractual
 n_A->>n_B: F01 · importación de servicios
 n_DEC->>n_B: F08 · declaración de subencargados
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_C: 2. Se construye el grafo
 n_B->>n_SUB: F05 · resolver subencargados
 n_SUB->>n_CON: F06 · relaciones y plataformas comunes
 n_CON->>n_C: F11 · concentración detectada
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se evalúa la recuperabilidad
 n_B->>n_C: F02 · grafo y riesgo
 n_C->>n_ALT: F07 · exigir alternativa probada
 n_B-->>n_L: F04 · decisión y correlación
 end
 rect rgb(245,243,255)
 Note over n_A,n_OWN: 4. Se consulta y se edita el mapa
 n_LEC-->>n_C: F09 · consulta del mapa 🔒
 n_OWN-->>n_A: F10 · alta o cambio de dependencias 🔒
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una dependencia

El inventario contractual entrega un servicio con su proveedor, su criticidad y su propietario (F01). Si es crítico, tiene que traer la lista de subencargados; el proveedor, un tercero fuera del límite de confianza, la declara (F08) y cada relación se guarda con su origen, declarada o verificada. El motor resuelve cada plataforma a un identificador canónico (F05): un nombre que no está en el registro se rechaza y no se cuenta aparte, porque la misma nube con dos nombres ocultaría la concentración.

El cálculo del grafo (F06) agrupa los servicios críticos por plataforma, directa o por un subencargado. Si más de uno comparte plataforma, se marca y llega a gestión de riesgos (F11). Quien la acepta lo hace con motivo, nombre y vencimiento; al vencer, la concentración vuelve a marcarse.

Gestión de riesgos confirma con el dueño cada dependencia (F02). Un cambio de proveedor deja el servicio con la revisión pendiente y un mapa sin revisar más allá de su antigüedad máxima vence. Una alternativa solo cuenta si tiene una prueba vigente y está sobre otra plataforma (F07). El mapa lo leen solo quienes lo necesitan (F09), solo el dueño del servicio edita el inventario (F10), al origen vuelve solo un código de motivo (F03) y cada decisión deja un evento sin credenciales ni tokens (F04).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Inventariar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Profundidad incluyendo subencargados"]:::ctl
  c1_2["Propietario por dependencia"]:::ctl
  c1_3["Origen de la relación"]:::ctl
  c1_4["Edición del inventario"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3 ~~~ c1_4
 end
 subgraph S2["2 · Relacionar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Identificador canónico de plataforma"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Detectar concentración"]
  direction TB
  sp3[" "]:::sep
  c3_1["Umbral de concentración"]:::ctl
  c3_2["Vencimiento de la aceptación de una concentración"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Comprobar alternativas"]
  direction TB
  sp4[" "]:::sep
  c4_1["Evidencia de alternativa exigida"]:::ctl
  c4_2["Antigüedad máxima de la prueba de la alternativa"]:::ctl
  c4_3["Independencia de la alternativa"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3
 end
 subgraph S5["5 · Mantener vigente"]
  direction TB
  sp5[" "]:::sep
  c5_1["Revisión ante cambios"]:::ctl
  c5_2["Antigüedad máxima del mapa"]:::ctl
  c5_3["Acceso al mapa"]:::ctl
  sp5 ~~~ c5_1 ~~~ c5_2 ~~~ c5_3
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c1_4 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v16" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c6_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c6_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c6_3 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Se asume independencia entre proveedores"]:::amen
  g1_2["Faltan los subencargados del mapa"]:::amen
  g1_3["La misma plataforma con dos nombres cuenta como dos"]:::amen
  g1_4["Dos proveedores dependen de la misma plataforma"]:::amen
  g1_5["Una concentración se acepta y se olvida"]:::amen
  g1_6["La alternativa nunca se probó"]:::amen
  g1_7["La prueba de la alternativa es antigua"]:::amen
  g1_8["La alternativa comparte la plataforma del servicio"]:::amen
  g1_9["Una relación declarada se toma por verificada"]:::amen
  g1_10["El mapa no refleja un cambio"]:::amen
  g1_11["El mapa pasa meses sin revisarse"]:::amen
  g1_12["Un rol sin necesidad lee el mapa"]:::amen
  g1_13["Quien no es dueño cambia la criticidad"]:::amen
  g1_14["El registro guarda credenciales o tokens"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-161, CSF 2.0, DORA, NIS2, EBA y OSA con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SR-6"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SR-3(1)"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SR-2"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · RA-3(1)"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · CP-2(7)"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · CP-4"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · CP-7(1)"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · CP-8(2)"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · SA-9"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · PM-30"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · CM-8"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_14["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_15["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_16["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_17["NIST SP 800-161 Rev.1 · guía C-SCRM de SR-3(1) y SR-6"]:::fund
  g2_18["NIST CSF 2.0 · GV.SC-02, GV.SC-07 e ID.AM-04"]:::fund
  g2_19["DORA · artículos 28 y 29"]:::fund
  g2_20["NIS2 · artículo 21"]:::fund
  g2_21["EBA GL/2019/02 · apartados 54 a 55, 66, 102, 103 y 107"]:::fund
  g2_22["OSA SP-042 · T-42-003, T-42-005 y T-42-009"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14 ~~~ g2_15 ~~~ g2_16 ~~~ g2_17 ~~~ g2_18 ~~~ g2_19 ~~~ g2_20 ~~~ g2_21 ~~~ g2_22
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v15" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v16" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_15 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_16 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_17 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_18 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_19 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_20 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_21 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_22 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Inventariar** — _¿Qué servicios y proveedores, y quién responde por cada uno?_<br>Si falla: mapa incompleto o sin dueño.
- **2 · Relacionar** — _¿De quién depende, de verdad?_<br>Si falla: independencia asumida.
- **3 · Detectar concentración** — _¿Quién cae junto y quién lo aceptó?_<br>Si falla: fallas en cascada o aceptaciones olvidadas.
- **4 · Comprobar alternativas** — _¿Funcionan y son independientes?_<br>Si falla: alternativas ilusorias.
- **5 · Mantener vigente** — _¿Sigue siendo cierto y lo ve quien debe?_<br>Si falla: mapa obsoleto o expuesto.
- **6 · Registrar** — _¿Quién decidió qué y cuándo?_<br>Si falla: sin trazabilidad o con secretos en el registro.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Inventariar | Profundidad incluyendo subencargados | [Validacion.md#v01](Validacion.md#v01) |
|  | Propietario por dependencia | [Validacion.md#v09](Validacion.md#v09) |
|  | Origen de la relación | [Validacion.md#v10](Validacion.md#v10) |
|  | Edición del inventario | [Validacion.md#v14](Validacion.md#v14) |
| 2 · Relacionar | Identificador canónico de plataforma | [Validacion.md#v05](Validacion.md#v05) |
| 3 · Detectar concentración | Umbral de concentración | [Validacion.md#v06](Validacion.md#v06) |
|  | Vencimiento de la aceptación de una concentración | [Validacion.md#v15](Validacion.md#v15) |
| 4 · Comprobar alternativas | Evidencia de alternativa exigida | [Validacion.md#v03](Validacion.md#v03) |
|  | Antigüedad máxima de la prueba de la alternativa | [Validacion.md#v07](Validacion.md#v07) |
|  | Independencia de la alternativa | [Validacion.md#v08](Validacion.md#v08) |
| 5 · Mantener vigente | Revisión ante cambios | [Validacion.md#v02](Validacion.md#v02) |
|  | Antigüedad máxima del mapa | [Validacion.md#v16](Validacion.md#v16) |
|  | Acceso al mapa | [Validacion.md#v13](Validacion.md#v13) |
| 6 · Registrar | Respuesta mínima al origen | [Validacion.md#v11](Validacion.md#v11) |
|  | Campos del registro | [Validacion.md#v12](Validacion.md#v12) |
|  | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Se asume independencia entre proveedores](Validacion.md#v01) · [Faltan los subencargados del mapa](Validacion.md#v01) · [La misma plataforma con dos nombres cuenta como dos](Validacion.md#v05) · [Dos proveedores dependen de la misma plataforma](Validacion.md#v06) · [Una concentración se acepta y se olvida](Validacion.md#v15) · [La alternativa nunca se probó](Validacion.md#v03) · [La prueba de la alternativa es antigua](Validacion.md#v07) · [La alternativa comparte la plataforma del servicio](Validacion.md#v08) · [Una relación declarada se toma por verificada](Validacion.md#v10) · [El mapa no refleja un cambio](Validacion.md#v02) · [El mapa pasa meses sin revisarse](Validacion.md#v16) · [Un rol sin necesidad lee el mapa](Validacion.md#v13) · [Quien no es dueño cambia la criticidad](Validacion.md#v14) · [El registro guarda credenciales o tokens](Validacion.md#v04)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-161, CSF 2.0, DORA, NIS2, EBA y OSA con su texto):** [NIST SP 800-53 Rev.5 · SR-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SR-3(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SR-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · RA-3(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-2(7)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-7(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-8(2)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PM-30](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-161 Rev.1 · guía C-SCRM de SR-3(1) y SR-6](README.md#estándares-y-fundamentos-técnicos) · [NIST CSF 2.0 · GV.SC-02, GV.SC-07 e ID.AM-04](README.md#estándares-y-fundamentos-técnicos) · [DORA · artículos 28 y 29](README.md#estándares-y-fundamentos-técnicos) · [NIS2 · artículo 21](README.md#estándares-y-fundamentos-técnicos) · [EBA GL/2019/02 · apartados 54 a 55, 66, 102, 103 y 107](README.md#estándares-y-fundamentos-técnicos) · [OSA SP-042 · T-42-003, T-42-005 y T-42-009](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Se asume independencia entre proveedores | Modelar relaciones, no asumir independencia | Profundidad incluyendo subencargados | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Faltan los subencargados del mapa | Rechazar un servicio crítico que llega sin la lista de subencargados | Profundidad incluyendo subencargados | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | R · Repudio | Una dependencia queda sin propietario y nadie responde por ella | Exigir un propietario nombrado para importar la dependencia | Propietario por dependencia | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | El proveedor declara menos subencargados de los que usa, o una relación declarada se toma por verificada | Guardar el origen de cada relación y mostrarlo en el mapa | Origen de la relación | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F08 | R · Repudio | No se puede demostrar quién declaró una relación ni cuándo | Registrar la declaración con los campos del evento | Campos del registro | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F05 | T · Manipulación | La misma plataforma con dos nombres cuenta como dos y la concentración no se detecta | Resolver cada plataforma a un identificador canónico y rechazar el nombre que no está en el registro | Identificador canónico de plataforma | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F11 | D · Denegación de servicio | Dos proveedores dependen de la misma plataforma y caen juntos | Detección de concentración sobre el grafo con un umbral fijo | Umbral de concentración | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F11 | R · Repudio | Una concentración se acepta sin motivo, sin responsable o sin vencimiento | La aceptación exige motivo, responsable y un vencimiento máximo, y al vencer vuelve a marcarse | Vencimiento de la aceptación de una concentración | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | El mapa no refleja un cambio de proveedor, contrato o arquitectura | Un cambio deja el servicio con la revisión pendiente | Revisión ante cambios | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | El mapa pasa meses sin revisarse y da falsa tranquilidad | El mapa vence si supera su antigüedad máxima | Antigüedad máxima del mapa | [V16](Validacion.md#v16) | escrito en parte, no ejecutado |
| F07 | D · Denegación de servicio | La alternativa nunca se probó | Evidencia de alternativa exigida | Evidencia de alternativa exigida | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F07 | D · Denegación de servicio | La prueba de la alternativa es tan antigua que ya no demuestra nada | Antigüedad máxima de la prueba | Antigüedad máxima de la prueba de la alternativa | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F07 | D · Denegación de servicio | La alternativa depende de la misma plataforma que el servicio y cae junto con él | La alternativa no puede compartir plataforma, directa o por un subencargado | Independencia de la alternativa | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación o qué plataformas se conocen | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al origen | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F09 | I · Divulgación de información | Un rol sin necesidad lee el mapa, que revela puntos únicos de falla y relaciones con proveedores | Acceso al mapa según la necesidad del rol | Acceso al mapa | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F10 | E · Elevación de privilegios | Quien no es dueño del servicio cambia su criticidad o sus dependencias | Solo el dueño del servicio edita y el evento guarda quién | Edición del inventario | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F10 | R · Repudio | Un cambio del inventario queda sin registro de quién lo hizo | Evento con los ocho campos por cada cambio | Campos del registro | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión con los ocho campos | Campos del registro | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio.** Se analizan diez de los once flujos. Cruza el límite de confianza del proveedor, un tercero fuera del control de la organización, F08 (su declaración de subencargados). Llevan identidad o son administrativos F09 (consulta del mapa) y F10 (alta o cambio de dependencias). F03 devuelve una respuesta al origen y F04 deja un registro que podría recibir secretos. Un flujo interno lleva análisis solo si decide un parámetro que cambia la exigencia sobre terceros: F01 decide qué servicio entra al mapa, F05 qué plataformas son la misma, F11 qué concentración se marca y se acepta, F02 cuándo el mapa deja de valer y F07 qué alternativa cuenta. F06, que solo calcula, queda sin análisis.

**Filas reasignadas y nuevas.** La fila de F01 «Faltan los subencargados del mapa» estaba etiquetada como divulgación de información; es una omisión que afecta la integridad del mapa y pasa a manipulación (T), con la misma cita (V01). La fila de F02 «Dos proveedores dependen de la misma plataforma» citaba «Revisión ante cambios» (V02), que no la sostiene: pasó a F11, donde se aplica el umbral, y cita «Umbral de concentración» (V06). La fila de F02 «La alternativa nunca se probó» (V03) pasó a F07, el flujo de la alternativa. La fila de F03 citaba «Datos excluidos del registro» (V04) para una respuesta con detalle y ahora cita «Respuesta mínima al origen» (V11). La fila de F04 «No se puede demostrar qué decisión se tomó» citaba V04 y ahora cita «Campos del registro» (V12); V04 conserva las credenciales y los tokens. Son nuevas las filas de F01 sobre el propietario (V09), de F08, de F05, de F11 sobre la aceptación (V15), de F02 sobre la antigüedad del mapa (V16), de F07 sobre la prueba y la independencia (V07 y V08), de F09 y de F10. Todo caso conserva su identificador (V01 a V04) y se agregan V05 a V16.

### Flujos sin análisis STRIDE

Uno: F06 (relaciones y plataformas comunes). Viaja entre dos componentes de la zona «Motor de relaciones»: no cruza un límite de confianza, no lleva identidad, secretos ni datos sensibles y no decide ningún parámetro; el umbral que decide qué se marca se aplica en F11. **Riesgo residual:** el cálculo del grafo no tiene un control propio en este flujo; V05 y V06 prueban la resolución de plataformas y el umbral, y ningún caso prueba el cálculo con un grafo real. **Riesgo residual del modelo:** F08 depende de lo que el proveedor declara, que el patrón no puede comprobar desde dentro (V10 prueba que el origen se registre, no que la declaración sea completa), y F11 y F07 dependen de decisiones de personas (aceptar una concentración, dar por buena una prueba) que ningún caso prueba con personas reales.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Inventario contractual → Motor de relaciones | Importación estructurada de servicios | vendor_id, service_id, depends_on, criticality, owner_ref | 🔒 interno | El motor verifica identificadores, relaciones, subencargados y propietario; no asume independencia. |
| F08 | Declaración de subencargados del proveedor → Motor de relaciones | Declaración del proveedor | vendor_id, subencargados, origen, declared_at | 🔒 interno | La relación se guarda como declarada hasta que la organización la verifica; el mapa muestra el origen. |
| F05 | Motor de relaciones → Subencargados y plataformas | Resolución de relaciones | vendor_id, depends_on, platform_id | 🔒 interno | No se asume independencia entre proveedores; cada plataforma se resuelve a su identificador canónico. |
| F06 | Subencargados y plataformas → Detección de concentración | Cálculo de grafo | dependency_id, affected_services | 🔒 interno | Dos servicios críticos sobre la misma plataforma se agrupan para su evaluación. |
| F11 | Detección de concentración → Gestión de riesgos | Concentración y aceptación | dependency_id, affected_services, accepted_by, expires_at | 🔒 interno | Más de un servicio crítico sobre la misma plataforma se marca; una aceptación lleva motivo, responsable y vencimiento. |
| F02 | Motor de relaciones → Gestión de riesgos | Grafo de dependencias y riesgo | dependency_id, affected_services, alternative_status | 🔒 interno | El dueño confirma la dependencia y la recuperabilidad. |
| F07 | Gestión de riesgos → Alternativa con evidencia de prueba | Consulta de alternativa | alternative_status, evidencia, platform_id | 🔒 interno | Una alternativa sin prueba vigente o sobre la misma plataforma no cuenta. |
| F03 | Motor de relaciones → Inventario contractual | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F09 | Lector del mapa → Gestión de riesgos | Consulta autorizada | actor_ref, rol, consulta | 🔒 confidencial | Solo gestión de riesgos y el dueño del servicio leen el mapa. |
| F10 | Dueño del servicio → Inventario contractual | Edición del inventario | actor_ref, service_id, criticality, cambio | 🔒 confidencial | Solo el dueño del servicio edita dependencias y criticidad; el evento guarda quién lo hizo. |
| F04 | Motor de relaciones → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"vendor_id": "V-01", "service_id": "S-01", "depends_on": "V-02", "criticality": "alta", "dependency_id": "D-01", "affected_services": ["S-01", "S-02"], "alternative_status": "probada"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Profundidad incluyendo subencargados | `incluye subencargados` | Motor de relaciones | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-6: la revisión de un proveedor incluye la capacidad del proveedor de evaluar a sus proveedores y contratistas subordinados de segundo y tercer nivel. Cobertura parcial: no pide mapear a los subencargados de cada servicio (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-161 Rev.1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) · SR-3(1) (guía C-SCRM): la empresa debería diversificar su base de proveedores, en especial para los productos y servicios críticos de TIC y de tecnología operativa, e intentar identificar los puntos únicos de falla y de riesgo entre los proveedores principales y las entidades de nivel inferior. Cobertura parcial: no fija hasta qué nivel mapear (contrastada con el texto del PDF de SP 800-161 Rev. 1 Upd. 1, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [NIST CSF 2.0](https://www.nist.gov/cyberframework) · ID.AM-04: se mantienen inventarios de los servicios que prestan los proveedores. Cobertura parcial: no habla de subencargados (contrastada con el texto de NIST CSWP 29, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [DORA (Reglamento (UE) 2022/2554)](https://eur-lex.europa.eu/eli/reg/2022/2554/oj) · Artículo 29, apartado 2: ante una posible subcontratación de servicios de TIC que sustentan funciones esenciales o importantes, la entidad pondera sus beneficios y riesgos y evalúa si las cadenas de subcontratación largas o complejas afectan a su capacidad de seguimiento. Cobertura parcial: pondera, no ordena mapear (contrastada con el texto en español, leído el 2026-12-23 en EUR-Lex; aplica a entidades financieras; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json); [EBA GL/2019/02 (externalización)](https://www.eba.europa.eu/regulation-and-policy/internal-governance/guidelines-on-outsourcing-arrangements) · apartado 55(g): el registro de una función crítica o importante incluye, cuando proceda, los nombres de los subcontratistas a los que se subexternalizan partes materiales de la función, con su país. Cobertura parcial: se refiere a partes materiales y al registro de la entidad (contrastada con el texto del informe final en PDF, leído el 2026-12-23; aplica a entidades de crédito y de pago; fuente no registrada: eba.europa.eu no figura en sources.json); [NIS2 (Directiva (UE) 2022/2555)](https://eur-lex.europa.eu/eli/dir/2022/2555/oj) · Artículo 21, apartado 2, letra d: la seguridad de la cadena de suministro incluye las relaciones de cada entidad con sus proveedores o prestadores de servicios directos. Cobertura parcial: habla de proveedores directos; llegar a los subencargados es una extensión del patrón (contrastada con el texto en español, leído el 2026-12-23 en EUR-Lex; aplica a entidades esenciales e importantes; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Revisión ante cambios | `ante cambios` | Gestión de riesgos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-2: el plan de gestión del riesgo de la cadena de suministro se revisa y actualiza con la frecuencia definida o cuando se requiera para atender cambios de amenaza, de la organización o del entorno. Cobertura parcial: habla del plan y no del mapa de dependencias (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-3(1): actualizar la evaluación del riesgo de la cadena de suministro cuando haya cambios significativos en la cadena relevante o cambios del sistema, el entorno u otras condiciones que lo requieran. Cobertura parcial: no dice qué eventos disparan la revisión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST CSF 2.0](https://www.nist.gov/cyberframework) · GV.SC-07: los riesgos que plantean un proveedor, sus productos y servicios y otros terceros se comprenden, registran, priorizan, evalúan, responden y monitorean durante la relación. Cobertura parcial: no fija eventos (contrastada con el texto de NIST CSWP 29, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Evidencia de alternativa exigida | `requerida` | Gestión de riesgos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-4: probar el plan de contingencia con las pruebas definidas, revisar los resultados e iniciar acciones correctivas; la guía menciona listas de verificación, ejercicios de mesa, simulaciones y ejercicios completos. Cobertura parcial: habla del plan de contingencia y no de una alternativa de proveedor (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-2(7): coordinar el plan de contingencia con los planes de contingencia de los proveedores externos de servicios para que se cumplan los requisitos de contingencia. Cobertura parcial: no pide evidencia de prueba (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [DORA (Reglamento (UE) 2022/2554)](https://eur-lex.europa.eu/eli/reg/2022/2554/oj) · Artículo 28, apartado 8: para los servicios de TIC que sustentan funciones esenciales o importantes, los planes de salida serán globales, estarán documentados y se someterán a suficientes pruebas y a revisión periódica; la entidad hallará soluciones alternativas y planes de transición hacia proveedores alternativos. Cobertura parcial: trata de la salida (contrastada con el texto en español, leído el 2026-12-23 en EUR-Lex; aplica a entidades financieras; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json); [EBA GL/2019/02 (externalización)](https://www.eba.europa.eu/regulation-and-policy/internal-governance/guidelines-on-outsourcing-arrangements) · apartado 107: los planes de salida deberían ser exhaustivos, estar documentados y, cuando proceda, estar suficientemente probados, y deberían identificarse soluciones alternativas y planes de transición para trasladar la función a otros proveedores o reincorporarla de manera controlada y suficientemente probada. Cobertura parcial: trata de planes de salida y usa el modal «where appropriate» del original en inglés (contrastada con el texto del informe final en PDF, leído el 2026-12-23; aplica a entidades de crédito y de pago; fuente no registrada: eba.europa.eu no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros de auditoría establecen qué tipo de evento ocurrió, cuándo, dónde, su origen, su resultado y la identidad de los sujetos u objetos asociados; la guía pide considerar los riesgos de privacidad que puede revelar el registro. Cobertura parcial: dice qué debe contener un registro, no qué excluir (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-161 Rev.1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) · AU-3 (guía C-SCRM): los registros de un evento de la cadena de suministro deberían manejarse de forma segura, preservando la integridad de los hallazgos y la confidencialidad de la información del registro y de sus fuentes. Cobertura parcial: no dice qué excluir (contrastada con el texto del PDF de SP 800-161 Rev. 1 Upd. 1, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Identificador canónico de plataforma | `requerido` | Motor de relaciones | [DORA (Reglamento (UE) 2022/2554)](https://eur-lex.europa.eu/eli/reg/2022/2554/oj) · Artículo 29, apartado 1, letra b: al evaluar un contrato para servicios de TIC que sustentan funciones esenciales o importantes, la entidad considera si coexistirían varios acuerdos con el mismo proveedor o con proveedores estrechamente relacionados. Cobertura parcial: no dice cómo reconocer que dos nombres son la misma plataforma (contrastada con el texto en español, leído el 2026-12-23 en EUR-Lex; aplica a entidades financieras; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json); [EBA GL/2019/02 (externalización)](https://www.eba.europa.eu/regulation-and-policy/internal-governance/guidelines-on-outsourcing-arrangements) · apartado 66(a): la evaluación de riesgos considera los riesgos de concentración, entre ellos los de externalizar a un proveedor dominante que no es fácilmente sustituible y los de varios acuerdos con el mismo proveedor o con proveedores estrechamente conectados. Cobertura parcial: no habla de identificadores (contrastada con el texto del informe final en PDF, leído el 2026-12-23; aplica a entidades de crédito y de pago; fuente no registrada: eba.europa.eu no figura en sources.json); [OSA SP-042 Third Party Risk Management](https://www.opensecurityarchitecture.org/patterns/sp-042/) · T-42-003: fallo de concentración de cuartas partes: varios proveedores críticos dependen de la misma infraestructura subyacente, con un riesgo de falla correlacionada invisible en la evaluación del proveedor directo (SR-03, SR-05, CP-02). Cobertura parcial: describe la amenaza, no el identificador (contrastada con la tarjeta local osa/patterns/sp-042.md, licencia CC BY-SA 4.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Umbral de concentración | `más de 1 servicio crítico por plataforma` | Motor de relaciones | [NIST SP 800-161 Rev.1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) · SR-3(1) (guía C-SCRM): diversificar la base de proveedores y buscar puntos únicos de falla. Cobertura parcial: no fija un umbral (contrastada con el texto del PDF de SP 800-161 Rev. 1 Upd. 1, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [NIST SP 800-161 Rev.1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) · sección «Vulnerabilities» (p. 261 del PDF): entre las condiciones de la cadena de suministro que vuelven vulnerable a la empresa en el nivel 1 se cita la concentración de productos o servicios de un solo proveedor. Cobertura parcial: la nombra como vulnerabilidad, no como umbral (contrastada con el texto del PDF de SP 800-161 Rev. 1 Upd. 1, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [DORA (Reglamento (UE) 2022/2554)](https://eur-lex.europa.eu/eli/reg/2022/2554/oj) · Artículo 29, apartado 1: la entidad considera si un contrato la llevaría a depender de un proveedor que no es fácilmente sustituible o a varios acuerdos con el mismo proveedor, y pondera los beneficios y los costos de soluciones alternativas. Cobertura parcial: no da un número (contrastada con el texto en español, leído el 2026-12-23 en EUR-Lex; aplica a entidades financieras; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json); [EBA GL/2019/02 (externalización)](https://www.eba.europa.eu/regulation-and-policy/internal-governance/guidelines-on-outsourcing-arrangements) · apartado 103: las instituciones deberían vigilar y gestionar sus riesgos internos de concentración causados por externalizaciones. Cobertura parcial: no da un número (contrastada con el texto del informe final en PDF, leído el 2026-12-23; aplica a entidades de crédito y de pago; fuente no registrada: eba.europa.eu no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Antigüedad máxima de la prueba de la alternativa | `365 días` | Gestión de riesgos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-4: probar el plan de contingencia con la frecuencia que defina la organización. Cobertura parcial: la frecuencia la define la organización y el texto no da un valor (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [DORA (Reglamento (UE) 2022/2554)](https://eur-lex.europa.eu/eli/reg/2022/2554/oj) · Artículo 28, apartado 8: los planes de salida se someterán a suficientes pruebas y se revisarán periódicamente. Cobertura parcial: no dice cada cuánto (contrastada con el texto en español, leído el 2026-12-23 en EUR-Lex; aplica a entidades financieras; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Independencia de la alternativa | `requerida` | Gestión de riesgos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-8(2): obtener servicios de telecomunicaciones alternativos para reducir la probabilidad de compartir un punto único de falla con los servicios primarios. Cobertura parcial: trata de telecomunicaciones (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-7(1): identificar un sitio alterno de procesamiento suficientemente separado del primario para reducir la susceptibilidad a las mismas amenazas. Cobertura parcial: trata de sitios de procesamiento (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-161 Rev.1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) · SR-3(1) (guía C-SCRM): buscar puntos únicos de falla entre los proveedores principales y las entidades de nivel inferior. Cobertura parcial: no habla de alternativas (contrastada con el texto del PDF de SP 800-161 Rev. 1 Upd. 1, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [DORA (Reglamento (UE) 2022/2554)](https://eur-lex.europa.eu/eli/reg/2022/2554/oj) · Artículo 29, apartado 1, letra a: la entidad considera si el contrato sería con un proveedor que no es fácilmente sustituible. Cobertura parcial: no dice qué debe cumplir la alternativa (contrastada con el texto en español, leído el 2026-12-23 en EUR-Lex; aplica a entidades financieras; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Propietario por dependencia | `requerido` | Motor de relaciones | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-9: definir y documentar la supervisión de la organización y los roles y responsabilidades de los usuarios respecto de los servicios externos de sistemas. Cobertura parcial: no pide un propietario por dependencia (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST CSF 2.0](https://www.nist.gov/cyberframework) · GV.SC-02: se establecen, comunican y coordinan, interna y externamente, los roles y responsabilidades de ciberseguridad de proveedores, clientes y socios. Cobertura parcial: no habla del mapa (contrastada con el texto de NIST CSWP 29, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Origen de la relación | `declarada o verificada, siempre registrada` | Motor de relaciones | [NIST SP 800-161 Rev.1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) · SR-6 (guía C-SCRM): la calidad de la información usada en una evaluación (relevancia, completitud, exactitud) es una consideración importante y las fuentes de la información deberían documentarse. Cobertura parcial: habla de evaluaciones de proveedores (contrastada con el texto del PDF de SP 800-161 Rev. 1 Upd. 1, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [OSA SP-042 Third Party Risk Management](https://www.opensecurityarchitecture.org/patterns/sp-042/) · T-42-005: teatro de cuestionarios: el proveedor responde con la intención de su política y no con la realidad operativa, y crea una falsa seguridad (CA-02, CA-07, SR-06). Cobertura parcial: describe la amenaza, no el registro del origen (contrastada con la tarjeta local osa/patterns/sp-042.md, licencia CC BY-SA 4.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Respuesta mínima al origen | `solo código de motivo` | Motor de relaciones | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error que den la información necesaria para corregir sin revelar información que pueda explotarse. Cobertura parcial: trata de mensajes de error de un sistema, no de un motor de relaciones (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Campos del registro | `ocho campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: el registro contiene qué ocurrió, cuándo, dónde, el origen, el resultado y la identidad de los sujetos u objetos asociados. Cobertura parcial: no fija los ocho campos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría para los eventos definidos con el contenido definido en AU-3. Cobertura parcial: no dice qué decisiones auditar (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Acceso al mapa | `solo quien lo necesita` | Motor de relaciones | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el principio de mínimo privilegio. Cobertura parcial: no habla del mapa (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema. Cobertura parcial: no dice quién necesita el mapa (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-2: proteger el plan de gestión del riesgo de la cadena de suministro contra la divulgación y la modificación no autorizadas. Cobertura parcial: habla del plan; aplicarlo al mapa es la lectura del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V13 |
| Edición del inventario | `solo el dueño del servicio` | Inventario contractual | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el principio de mínimo privilegio. Cobertura parcial: no dice quién edita un inventario de proveedores (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas. Cobertura parcial: no dice quién cambia la criticidad de un servicio (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V14 |
| Vencimiento de la aceptación de una concentración | `180 días` | Gestión de riesgos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-30: la estrategia de riesgo de la cadena de suministro incluye una expresión inequívoca del apetito y la tolerancia al riesgo, y se revisa con la frecuencia definida o cuando cambie la organización. Cobertura parcial: no habla de aceptar una concentración ni de un vencimiento (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST CSF 2.0](https://www.nist.gov/cyberframework) · GV.SC-07: los riesgos del proveedor se comprenden, registran, priorizan, evalúan, responden y monitorean durante la relación. Cobertura parcial: no fija un vencimiento (contrastada con el texto de NIST CSWP 29, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [EBA GL/2019/02 (externalización)](https://www.eba.europa.eu/regulation-and-policy/internal-governance/guidelines-on-outsourcing-arrangements) · apartado 102: las instituciones deberían actualizar con regularidad su evaluación de riesgos e informar periódicamente al órgano de dirección sobre los riesgos de la externalización de funciones críticas o importantes. Cobertura parcial: no fija un plazo (contrastada con el texto del informe final en PDF, leído el 2026-12-23; aplica a entidades de crédito y de pago; fuente no registrada: eba.europa.eu no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V15 |
| Antigüedad máxima del mapa | `90 días` | Gestión de riesgos | [NIST CSF 2.0](https://www.nist.gov/cyberframework) · ID.AM-04: se mantienen inventarios de los servicios que prestan los proveedores. Cobertura parcial: no dice cada cuánto (contrastada con el texto de NIST CSWP 29, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json); [DORA (Reglamento (UE) 2022/2554)](https://eur-lex.europa.eu/eli/reg/2022/2554/oj) · Artículo 28, apartado 3: la entidad mantiene y actualiza un registro de información de todos los acuerdos contractuales sobre el uso de servicios de TIC prestados por terceros. Cobertura parcial: no fija una frecuencia (contrastada con el texto en español, leído el 2026-12-23 en EUR-Lex; aplica a entidades financieras; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-8: revisar y actualizar el inventario de componentes del sistema con la frecuencia definida. Cobertura parcial: trata de componentes del sistema y no de servicios de proveedores (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V16 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov de SP 800-53 no se leyó. De NIST SP 800-161 Rev. 1 Upd. 1 se leyó el PDF en nvlpubs.nist.gov (la página de csrc.nist.gov solo trae la ficha) en la guía C-SCRM de SR-3(1), SR-6 y AU-3 y en la sección sobre vulnerabilidades, y del CSF 2.0 (NIST CSWP 29, también en nvlpubs.nist.gov) el texto de GV.SC-02, GV.SC-07 e ID.AM-04; nvlpubs.nist.gov no figura en `sources.json`, y las cláusulas lo dicen con la fórmula «fuente no registrada: nvlpubs.nist.gov no figura en sources.json» (para EUR-Lex, «ese enlace de eur-lex.europa.eu no figura en sources.json»; para las directrices de la EBA, «eba.europa.eu no figura en sources.json»). DORA (artículos 28 y 29) y NIS2 (artículo 21) se leyeron en español en EUR-Lex, y las directrices de la EBA sobre externalización (EBA/GL/2019/02, apartados 54 y 55, 66, 102, 103 y 107) en el PDF del informe final; esos enlaces tampoco están en `sources.json`. DORA y las directrices de la EBA aplican a entidades financieras y NIS2 a entidades esenciales e importantes: no son un requisito general. De CSA se leyó la página pública del CCM, sin el texto de sus controles ni el CAIQ. ISO/IEC 27036 es una norma de pago y no se leyó. La columna «Revisión» de la parametría dice «revisada» cuando alguna cláusula sostiene el principio, siempre con cobertura parcial declarada, e «hipótesis» cuando ninguna fija el valor o la regla. Las citas no tuvieron revisión independiente.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Profundidad incluyendo subencargados | **Parcial.** SR-6 incluye la capacidad del proveedor de evaluar a sus proveedores de segundo y tercer nivel, la guía de SR-3(1) pide buscar puntos únicos de falla entre los proveedores principales y los de nivel inferior, ID.AM-04 pide inventarios de servicios de proveedores, DORA 29(2) pide ponderar la subcontratación y la EBA 55(g) registrar a los subcontratistas de partes materiales. NIS2 21(2)(d) habla de proveedores directos. Ninguna dice hasta qué nivel mapear: pedir los subencargados de los servicios críticos es el diseño del patrón |
| Revisión ante cambios | **Parcial.** SR-2 pide revisar el plan de gestión del riesgo de la cadena cuando se requiera para atender cambios, RA-3(1) actualizar la evaluación ante cambios significativos en la cadena y GV.SC-07 monitorear durante la relación. Hablan del plan y de la evaluación, no del mapa, y no listan los eventos |
| Evidencia de alternativa exigida | **Parcial.** CP-4 pide probar el plan de contingencia, CP-2(7) coordinarlo con el de los proveedores, DORA 28(8) que los planes de salida se sometan a suficientes pruebas y la EBA 107 que estén probados cuando proceda. Ninguna habla de una alternativa que solo cuenta si tiene evidencia: esa regla es del patrón |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe contener un registro y menciona los riesgos de privacidad, y su guía C-SCRM pide preservar la confidencialidad del registro; ninguna dice qué excluir |
| Identificador canónico de plataforma | **Hipótesis.** DORA 29(1)(b) y EBA 66(a) piden considerar varios acuerdos con el mismo proveedor o con proveedores estrechamente relacionados, y OSA T-42-003 describe la falla correlacionada. Ninguna habla de un identificador ni de rechazar un nombre desconocido |
| Umbral de concentración | **Hipótesis (valor).** La guía de SR-3(1), la sección de vulnerabilidades de SP 800-161, DORA 29(1) y EBA 66(a) y 103 piden considerar y gestionar la concentración; ninguna fija un número. El 1 y el tope de 3 son del laboratorio |
| Antigüedad máxima de la prueba de la alternativa | **Hipótesis (valor).** CP-4 deja la frecuencia a la organización y DORA 28(8) pide pruebas y revisión periódicas; ninguna dice cada cuánto. Los 365 días y el tope de 730 son del laboratorio |
| Independencia de la alternativa | **Parcial.** CP-8(2) pide evitar compartir un punto único de falla en las telecomunicaciones, CP-7(1) separar el sitio alterno del primario y DORA 29(1)(a) considerar si el proveedor es fácilmente sustituible. Tratan de telecomunicaciones, de sitios y de sustitución, no de plataformas de un proveedor; aplicarlo a la plataforma del servicio es la lectura del patrón |
| Propietario por dependencia | **Parcial.** SA-9 pide documentar la supervisión y los roles respecto de los servicios externos y GV.SC-02 establecer los roles y responsabilidades con los proveedores; ninguna pide un propietario por dependencia |
| Origen de la relación | **Hipótesis.** La guía de SR-6 pide considerar la calidad de la información de una evaluación y documentar sus fuentes, y OSA T-42-005 describe el cuestionario que refleja la política y no la realidad; ninguna habla de registrar si una relación es declarada o verificada |
| Respuesta mínima al origen | **Hipótesis.** SI-11 pide mensajes de error sin información explotable; ninguna habla de la respuesta de un motor de relaciones |
| Campos del registro | **Hipótesis (valor).** AU-3 y AU-12 dicen qué debe contener un registro y que se genere; los ocho campos y qué decisiones auditar son criterio del patrón |
| Acceso al mapa | **Parcial.** AC-6 y AC-3 piden mínimo privilegio y hacer cumplir las autorizaciones, y SR-2 proteger el plan de gestión del riesgo de la cadena contra la divulgación y la modificación; aplicarlos al mapa es la lectura del patrón |
| Edición del inventario | **Hipótesis.** AC-6 y AC-3 piden mínimo privilegio y hacer cumplir las autorizaciones; ninguna dice quién edita un inventario de proveedores ni su criticidad |
| Vencimiento de la aceptación de una concentración | **Hipótesis (valor).** PM-30 pide expresar el apetito y la tolerancia al riesgo, GV.SC-07 registrar y responder a los riesgos del proveedor y la EBA 102 actualizar la evaluación con regularidad; ninguna habla de aceptar una concentración ni fija un vencimiento. Los 180 días y el tope de 365 son del laboratorio |
| Antigüedad máxima del mapa | **Hipótesis (valor).** ID.AM-04 pide mantener inventarios de servicios de proveedores, DORA 28(3) mantener y actualizar el registro de acuerdos y CM-8 revisar el inventario de componentes con la frecuencia definida; ninguna dice cada cuánto revisar un mapa de dependencias. Los 90 días y el tope de 180 son del laboratorio |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Profundidad incluyendo subencargados | `incluye subencargados` | el mapa incluye al menos los subencargados de los servicios críticos; un servicio crítico sin la lista de subencargados no se importa | Concentraciones invisibles: dos servicios dependen de la misma plataforma a través de un subencargado que no figura. | Mapear más niveles aumenta el esfuerzo y la incertidumbre, y el proveedor puede no declarar a sus propios subencargados. | V01 |
| Revisión ante cambios | `ante cambios` | el mapa se revisa ante cambios de proveedor, contrato o arquitectura; un cambio de proveedor deja el servicio con revisión pendiente | Un mapa obsoleto da falsa tranquilidad. | Revisar de más genera ruido; de menos, ceguera. | V02 |
| Evidencia de alternativa exigida | `requerida` | una alternativa solo cuenta si tiene evidencia de haberse probado; sin evidencia no se considera | Alternativas teóricas que no funcionan el día de la falla. | Probar alternativas es costoso y no siempre posible. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido de sesión | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Identificador canónico de plataforma | `requerido` | cada plataforma se resuelve a un identificador canónico antes de calcular la concentración; un nombre que no está en el registro se rechaza en vez de contarse aparte | La misma plataforma con dos nombres cuenta como dos y la concentración no se detecta. | Mantener el registro de plataformas y sus alias exige un dueño y trabajo continuo. | V05 |
| Umbral de concentración | `más de 1 servicio crítico por plataforma` | más de un servicio crítico sobre la misma plataforma, directa o por un subencargado, se marca como concentración (valor de laboratorio 1; tope 3) | Con un umbral alto, servicios críticos que caen juntos no se marcan. | Con un umbral bajo todo se marca y la señal se pierde; la plataforma común puede ser inevitable. | V06 |
| Antigüedad máxima de la prueba de la alternativa | `365 días` | la prueba de una alternativa tiene como máximo 365 días de antigüedad (tope de laboratorio 730); una prueba más antigua deja la alternativa sin valor hasta repetirla | Una prueba antigua da por buena una alternativa que ya no funciona. | Repetir pruebas con frecuencia cuesta tiempo del proveedor y del equipo. | V07 |
| Independencia de la alternativa | `requerida` | una alternativa no cuenta si comparte plataforma, directa o por un subencargado, con el servicio que debe reemplazar | La alternativa cae junto con el servicio y la falla se duplica. | Hallar una alternativa sin plataforma común puede ser imposible en un mercado concentrado; entonces se acepta la concentración con motivo y vencimiento (V15). | V08 |
| Propietario por dependencia | `requerido` | cada servicio y dependencia del mapa tiene un propietario nombrado; sin propietario no se importa | Nadie confirma la dependencia ni la recuperabilidad. | Exigir un propietario puede frenar la carga inicial del inventario. | V09 |
| Origen de la relación | `declarada o verificada, siempre registrada` | cada relación se guarda con su origen, declarada por el proveedor o verificada por la organización; la declarada se ve como tal en el mapa y no se presenta como verificada | Una declaración incompleta del proveedor se toma por el mapa real. | Verificar cada relación es costoso; con el origen registrado se prioriza qué verificar. | V10 |
| Respuesta mínima al origen | `solo código de motivo` | al origen vuelven solo correlation_id, decisión y reason_code; el motivo detallado queda en el registro | La respuesta revela por qué falló la validación y qué plataformas o proveedores se conocen. | El origen necesita más contexto para corregir; se compensa con el código de motivo y la consulta autorizada. | V11 |
| Campos del registro | `ocho campos` | cada decisión del motor deja un evento con timestamp, correlation_id, subject_ref, decision, reason_code, policy_version, operation y object_ref | No se puede demostrar quién declaró, cambió o aceptó una dependencia ni cuándo. | Más campos, más datos que proteger y retener. | V12 |
| Acceso al mapa | `solo quien lo necesita` | solo los roles que lo necesitan (gestión de riesgos y dueño del servicio) leen el mapa; soporte y otros reciben un rechazo | El mapa revela los puntos únicos de falla y las relaciones con proveedores a quien no lo necesita. | Menos gente con visibilidad de las dependencias puede ocultar un riesgo al equipo que lo sufre. | V13 |
| Edición del inventario | `solo el dueño del servicio` | solo el dueño del servicio da de alta o cambia dependencias y criticidad, y el evento guarda quién lo hizo | Quien no responde por el servicio baja su criticidad y la concentración deja de marcarse. | Un solo editor puede demorar los cambios; se acota con una delegación registrada. | V14 |
| Vencimiento de la aceptación de una concentración | `180 días` | una concentración solo se acepta con motivo, responsable y un vencimiento de como máximo 180 días (tope de laboratorio 365); al vencer vuelve a marcarse | Una aceptación sin vencimiento se olvida y la concentración queda tolerada para siempre. | Reaceptar con frecuencia cansa a quien decide; en un mercado concentrado puede ser siempre el mismo resultado. | V15 |
| Antigüedad máxima del mapa | `90 días` | un servicio con el mapa sin revisar más de 90 días (tope de laboratorio 180) queda vencido hasta que se revise | Un mapa sin tocar durante meses deja de reflejar a los proveedores y a sus subencargados. | Una revisión demasiado frecuente se vuelve trámite y deja de ser una revisión. | V16 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Motor de relaciones | [Parámetros del componente](config.yaml) | [Profundidad incluyendo subencargados](Validacion.md#v01)<br>[Identificador canónico de plataforma](Validacion.md#v05)<br>[Umbral de concentración](Validacion.md#v06)<br>[Propietario por dependencia](Validacion.md#v09)<br>[Origen de la relación](Validacion.md#v10)<br>[Respuesta mínima al origen](Validacion.md#v11)<br>[Acceso al mapa](Validacion.md#v13) |
| Gestión de riesgos | [Parámetros del componente](config.yaml) | [Revisión ante cambios](Validacion.md#v02)<br>[Evidencia de alternativa exigida](Validacion.md#v03)<br>[Antigüedad máxima de la prueba de la alternativa](Validacion.md#v07)<br>[Independencia de la alternativa](Validacion.md#v08)<br>[Vencimiento de la aceptación de una concentración](Validacion.md#v15)<br>[Antigüedad máxima del mapa](Validacion.md#v16) |
| Inventario contractual | [Parámetros del componente](config.yaml) | [Edición del inventario](Validacion.md#v14) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del registro](Validacion.md#v12) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_mapa_dependencia_simulado.py`](pruebas/test_mapa_dependencia_simulado.py) | Criterio de V01 a V16 contra un motor de relaciones simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), y contra variantes defectuosas de `config.yaml`. Los servicios, los proveedores, las plataformas, las pruebas de alternativa y los días son diccionarios y números en memoria con nombres sintéticos; no hay proveedor, nube, inventario ni persona reales, y ninguna prueba contacta a un proveedor. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1
```

## Operación y escenarios de fallo

- Subencargado que no declara el proveedor: se solicita por contrato; mientras tanto la relación queda sin verificar y un servicio crítico sin la lista no entra al mapa.
- Plataforma que no está en el registro: se rechaza con un código; el dueño del registro agrega el alias o la plataforma y se vuelve a importar.
- Proveedor global con un único punto de falla: se marca la concentración y se acepta solo con motivo, responsable y vencimiento; al vencer vuelve a marcarse.
- Alternativa sin prueba, con una prueba vencida o sobre la misma plataforma: no cuenta; el servicio sigue marcado como sin alternativa.
- Cambio de proveedor, de contrato o de arquitectura: el servicio queda con la revisión pendiente hasta que el dueño revise el mapa.
- Mapa sin revisar más allá de su antigüedad máxima: figura como vencido y se revisa con el dueño.
- Rol sin necesidad que pide el mapa: recibe un rechazo y el intento queda en el registro.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; SP 800-161, el CSF 2.0, DORA, NIS2 y las directrices de la EBA con su texto (leído en hosts que no figuran en `sources.json`); CSA solo con su página pública y OSA con la tarjeta local. ISO/IEC 27036 no se leyó. OWASP API Security no aplica a este patrón, que no es una API.
- **Aplicabilidad:** DORA y las directrices de la EBA aplican a entidades financieras y NIS2 a entidades esenciales e importantes; fuera de ellas son contexto, no requisito. Las citas dicen qué texto se leyó; no afirman que el patrón cumpla esas normas. NIS2 21(2)(d) habla de proveedores directos; llegar a los subencargados es una extensión de este patrón.
- **Valores:** el umbral de 1 servicio crítico por plataforma, los 365 días de la prueba de la alternativa, los 180 días de la aceptación, los 90 días del mapa, sus topes y todos los valores de `config.yaml` son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo y no toca ningún proveedor. El registro de alias de plataformas del simulador es una tabla sintética.
- **Lo que declara el proveedor:** el patrón no puede comprobar desde dentro que la lista de subencargados sea completa ni que dos plataformas distintas no compartan infraestructura; V10 prueba que el origen se registre, y contrastar con el proveedor sigue siendo manual.
- **Qué es crítico y qué se acepta:** la criticidad de un servicio y la decisión de aceptar una concentración son juicios de personas; el patrón exige que queden registrados, no los toma.
- **Dependencias:** la recuperación y la continuidad reales pertenecen al dominio 13 y solo se registran; la evaluación de cada proveedor es del patrón «Due diligence de SaaS crítico», y el aviso de cambio de subencargados y las cláusulas del contrato, del patrón «Requisitos de seguridad en contratación».
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.
- **OSA:** SP-042 se leyó; ver «Estándares y fundamentos técnicos».
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Importar el inventario contractual con el propietario de cada servicio y la criticidad.
2. Pedir los subencargados de cada servicio crítico y registrar el origen de cada relación.
3. Mantener un registro de plataformas con sus alias y un dueño.
4. Fijar el umbral de concentración, quién acepta una concentración y su vencimiento máximo.
5. Probar las alternativas críticas, con evidencia y sobre otra plataforma, y fijar cuánto vale una prueba.
6. Fijar la antigüedad máxima del mapa, quién lo lee y quién edita el inventario.
7. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SR-6, SR-3(1), SR-2, RA-3(1), CP-2(7), CP-4, CP-7(1), CP-8(2), SA-9, PM-30, CM-8, AC-6, AC-3, SI-11, AU-3 y AU-12. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov no se leyó. SR-3 (base) se leyó y se retiró de los parámetros: pide un proceso para identificar y atender debilidades de la cadena, sin tratar de mapas ni de concentración; antes se citaba para la profundidad. CP-2 (base) se leyó y se retiró: trata del plan de contingencia y no de la prueba de una alternativa. RA-9 (análisis de criticidad) se leyó y no se usa.
- [NIST SP 800-161 Rev. 1 Upd. 1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final): se leyó el PDF en nvlpubs.nist.gov (host no registrado en `sources.json`) en la guía C-SCRM de SR-3(1), SR-3(3), SR-6 y AU-3, en el pasaje de debida diligencia sobre la concentración de mercado y en la sección sobre vulnerabilidades. La guía de SR-3(1) pide diversificar la base de proveedores e identificar puntos únicos de falla; la de SR-3(3) pide trasladar los requisitos a los subcontratistas de nivel inferior y no se usa en los parámetros.
- [NIST CSF 2.0](https://www.nist.gov/cyberframework): se leyó el texto de GV.SC-01 a GV.SC-10 y de ID.AM-04 en el PDF de NIST CSWP 29 (nvlpubs.nist.gov, host no registrado); se usan GV.SC-02, GV.SC-07 e ID.AM-04.
- [DORA, Reglamento (UE) 2022/2554](https://eur-lex.europa.eu/eli/reg/2022/2554/oj): artículos 28 y 29 y el comienzo del 30, leídos en español en EUR-Lex (fuente no registrada). El artículo 28(3) trata del registro de acuerdos, el 28(4)(c) del riesgo de concentración antes de contratar, el 28(8) de las estrategias de salida y sus pruebas y el 29 de la evaluación preliminar del riesgo de concentración y de la subcontratación. Aplica a entidades financieras.
- [NIS2, Directiva (UE) 2022/2555](https://eur-lex.europa.eu/eli/dir/2022/2555/oj): artículo 21, apartados 2 (letra d) y 3, leídos en español en EUR-Lex (fuente no registrada). Trata de la seguridad de la cadena de suministro respecto de los proveedores directos. Aplica a entidades esenciales e importantes.
- [EBA GL/2019/02 sobre externalización](https://www.eba.europa.eu/regulation-and-policy/internal-governance/guidelines-on-outsourcing-arrangements): apartados 54 y 55 (registro), 66 y 67 (riesgo de concentración y subexternalización), 102 y 103 (seguimiento) y 106 a 108 (estrategias de salida), leídos en el PDF del informe final (fuente no registrada). Aplica a entidades de crédito y de pago.
- [CSA CCM y STAR](https://cloudsecurityalliance.org/research/cloud-controls-matrix): se leyó la página pública del CCM; no se leyó el texto de sus controles ni el CAIQ. `cloudsecurityalliance.org` sí figura en `sources.json`. No se usa en los parámetros.
- [OSA SP-042 Third Party Risk Management](../../../../osa/patterns/sp-042.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-042/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta local. Correspondencia: T-42-003 (falla de concentración de cuartas partes; SR-03, SR-05, CP-02) con el identificador canónico y el umbral (V05 y V06), que cubren la detección y no la mitigación; T-42-005 (teatro de cuestionarios; CA-02, CA-07, SR-06) con el origen de la relación (V10); T-42-009 (cambio de subencargado sin aviso; SR-03, SR-05, SA-09) queda fuera de este patrón y se trata en «Requisitos de seguridad en contratación»; T-42-004 (salida o insolvencia del proveedor) queda en el dominio 13. SP-042 no trae un parámetro de concentración ni de vencimiento.
- ISO/IEC 27036 (norma de pago): no se leyó ni se marca contrastada.
- Los demás valores (umbral, antigüedades, vencimientos, campos del evento y roles) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
