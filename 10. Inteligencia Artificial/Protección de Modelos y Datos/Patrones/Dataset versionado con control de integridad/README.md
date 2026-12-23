# Dataset versionado con control de integridad

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Los datasets usados para entrenar o consultar un modelo están versionados, autorizados y protegidos contra alteraciones desde su aprobación.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-23, citas de NIST SP 800-53 (catálogo OSCAL 5.2.0), OWASP Top 10 para LLM 2025 (LLM04) y las hojas de Logging y Error Handling de OWASP leídas contra su texto por un agente (ola 3, tanda 2); sin revisión humana ni revisión independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Manifiesto con digest recalculado, versiones inmutables, clasificación, control de acceso, linaje, controles de calidad, fijación de versión por ejecución, retención por propósito y registro de decisiones |
| Fuera de alcance | Calidad estadística de los datos, privacidad diferencial y base de uso de datos personales (gobierno de IA) |

## Aplicabilidad

**Úsalo cuando:** los datos de entrenamiento cambian sin control y un dato manipulado podría alterar el comportamiento del modelo.

**No lo uses (o adáptalo) cuando:** los modelos no se entrenan ni se ajustan con datos propios.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Alguien con acceso de escritura al almacenamiento modifica silenciosamente una parte del dataset de entrenamiento para introducir un sesgo. El siguiente entrenamiento usa el dataset «actual» sin comprobar nada y produce un modelo manipulado. Nadie sabe qué versión de los datos produjo qué modelo.

**La idea.** Cada dataset tiene un manifiesto con propósito, clasificación y digest, y una versión inmutable. El pipeline verifica autorización, integridad, procedencia y esquema antes de usarlo; el entrenamiento fija la versión exacta y el acceso queda limitado por propósito y registrado.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El dueño entrega una versión del dataset**

Cada versión tiene hash, procedencia y dueño.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph DUE["Dueño de datos<br/>&nbsp;"]
  A["👤 Dueño de datos<br/>origen y propósito"]
 end
 subgraph PIP["Pipeline de preparación<br/>&nbsp;"]
  B["🛡️ Pipeline de preparación<br/>autorización, integridad, procedencia"]
  VER[("🏷️ Versión y hash del dataset")]
 end
 A -->|"F05 · versionar y calcular hash"| VER
 A -->|"F01 · manifiesto del dataset 🔒"| B
 B -->|"F03 · resultado"| A
 style DUE fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style PIP fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Dueño de datos → Versión y hash del dataset | Registro de versión | dataset_id, versión, sha256 | 🔒 interno | Sin hash no se acepta |
| F01 | Dueño de datos → Pipeline de preparación | Manifiesto de dataset y lectura autorizada | dataset_id, version, digest, purpose, classification | 🔒 confidencial | El pipeline comprueba autorización, integridad, procedencia, minimización y esquema. |
| F03 | Pipeline de preparación → Dueño de datos | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. El pipeline prepara y valida**

Controla calidad y anomalías, y conserva el linaje de cada transformación.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph PIP["Pipeline de preparación<br/>&nbsp;"]
  B["🛡️ Pipeline de preparación<br/>autorización, integridad, procedencia"]
  PRO[/"🧬 Procedencia y linaje"/]
  CAL{{"📊 Controles de calidad<br/>y anomalías"}}
 end
 B -->|"F06 · registrar linaje"| PRO
 B -->|"F07 · controles de calidad"| CAL
 style PIP fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Pipeline de preparación → Procedencia y linaje | Registro de linaje | origen, transformaciones | 🔒 interno | Cada transformación deja traza |
| F07 | Pipeline de preparación → Controles de calidad | Validación | distribución, valores atípicos | 🔒 interno | Una anomalía detiene la versión |

**3. Solo se usan versiones aprobadas**

El entrenamiento registra qué versión usó para poder reproducirlo o retirarlo.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph PIP["Pipeline de preparación<br/>&nbsp;"]
  B["🛡️ Pipeline de preparación<br/>autorización, integridad, procedencia"]
 end
 subgraph USO["Entrenamiento o inferencia<br/>&nbsp;"]
  C[("⚙️ Entrenamiento o inferencia<br/>versión exacta")]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · dataset aprobado 🔒"| C
 B -.->|"F04 · decisión y correlación"| L
 style PIP fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style USO fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Pipeline de preparación → Entrenamiento o inferencia | Dataset aprobado y versión de ejecución | dataset_ref, run_id, model_ref, digest | 🔒 confidencial | El entrenamiento verifica la versión exacta; el consumidor limita el acceso y monitorea los usos. |
| F04 | Pipeline de preparación → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F07 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Dueño de datos<br/>origen y propósito
 participant n_B as 🛡️ Pipeline de preparación<br/>autorización, integridad, procedencia
 participant n_VER as 🏷️ Versión y hash del dataset
 participant n_PRO as 🧬 Procedencia y linaje
 participant n_CAL as 📊 Controles de calidad<br/>y anomalías
 participant n_C as ⚙️ Entrenamiento o inferencia<br/>versión exacta
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_VER: 1. El dueño entrega una versión del dataset
 n_A->>n_VER: F05 · versionar y calcular hash
 n_A->>n_B: F01 · manifiesto del dataset 🔒
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_CAL: 2. El pipeline prepara y valida
 n_B->>n_PRO: F06 · registrar linaje
 n_B->>n_CAL: F07 · controles de calidad
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Solo se usan versiones aprobadas
 n_B->>n_C: F02 · dataset aprobado 🔒
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una petición

Un dueño de datos entrega la versión `v1` de un dataset con su manifiesto: identificador, versión, digest, propósito y clasificación. El pipeline no confía en el digest declarado: lo recalcula sobre lo que recibió, rechaza el identificador de una versión que ya existe con otro contenido y exige la clasificación. Cada transformación deja traza en el linaje, y los controles de calidad detienen la versión si encuentran una anomalía. La lista de lectores define quién la lee. Al entrenar, la ejecución verifica el digest de la versión exacta antes de empezar, aunque el almacenamiento haya cambiado, y anota qué dataset y qué digest usó. Cuando el propósito se cumple, la retención programa el retiro. A quien entrega o pide solo le llega un rechazo con el `correlation_id`; el motivo y los ocho campos del evento quedan en el registro, sin credenciales ni tokens. Los controles de cada etapa:

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Versionar y fijar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Versiones inmutables"]:::ctl
  c1_2["Digest recalculado en el pipeline"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Autorizar y clasificar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Lista de control de acceso obligatoria"]:::ctl
  c2_2["Clasificación en el manifiesto"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Preparar y validar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Procedencia y linaje registrados"]:::ctl
  c3_2["Controles de calidad y anomalías"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Usar la versión exacta"]
  direction TB
  sp4[" "]:::sep
  c4_1["Versión fijada del dataset"]:::ctl
  c4_2["Versión registrada por ejecución"]:::ctl
  c4_3["Retención definida por propósito"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3
 end
 subgraph S5["5 · Responder y registrar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Respuesta de rechazo genérica"]:::ctl
  c5_2["Campos del evento de decisión"]:::ctl
  c5_3["Datos excluidos del registro"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Acceso al dataset sin autorización"]:::amen
  g1_2["Alteración del dataset tras la aprobación"]:::amen
  g1_3["Los datos se conservan más allá de su propósito"]:::amen
  g1_4["Versión sobrescrita con otro contenido"]:::amen
  g1_5["Digest declarado distinto del contenido"]:::amen
  g1_6["Dato envenenado sin rastro"]:::amen
  g1_7["Datos anómalos en la versión aprobada"]:::amen
  g1_8["No se sabe qué datos produjeron qué modelo"]:::amen
  g1_9["Dataset sensible sin clasificar"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP LLM04 y hojas de OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["OWASP Top 10 para LLM · LLM04 Data and Model Poisoning"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · SI-7"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · SI-12"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · SR-4"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · SI-10"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · RA-2"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Versionar y fijar** — _¿Esta versión es inmutable y su digest es el del contenido?_<br>Si falla: un contenido distinto del aprobado se hace pasar por la versión.
- **2 · Autorizar y clasificar** — _¿Quién puede leerlo y de qué clase es?_<br>Si falla: lecturas no autorizadas o datos sensibles con permisos de datos públicos.
- **3 · Preparar y validar** — _¿Qué le pasó al dato y se ve normal?_<br>Si falla: datos envenenados sin rastro ni detección.
- **4 · Usar la versión exacta** — _¿Se entrena con lo aprobado y queda constancia?_<br>Si falla: se entrena con datos distintos y no se sabe con cuáles.
- **5 · Responder y registrar** — _¿Qué se dice a quien pide y qué queda escrito?_<br>Si falla: se aprenden las comprobaciones y no hay trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Versionar y fijar | Versiones inmutables | [Validacion.md#v05](Validacion.md#v05) |
|  | Digest recalculado en el pipeline | [Validacion.md#v06](Validacion.md#v06) |
| 2 · Autorizar y clasificar | Lista de control de acceso obligatoria | [Validacion.md#v01](Validacion.md#v01) |
|  | Clasificación en el manifiesto | [Validacion.md#v10](Validacion.md#v10) |
| 3 · Preparar y validar | Procedencia y linaje registrados | [Validacion.md#v07](Validacion.md#v07) |
|  | Controles de calidad y anomalías | [Validacion.md#v08](Validacion.md#v08) |
| 4 · Usar la versión exacta | Versión fijada del dataset | [Validacion.md#v02](Validacion.md#v02) |
|  | Versión registrada por ejecución | [Validacion.md#v09](Validacion.md#v09) |
|  | Retención definida por propósito | [Validacion.md#v03](Validacion.md#v03) |
| 5 · Responder y registrar | Respuesta de rechazo genérica | [Validacion.md#v12](Validacion.md#v12) |
|  | Campos del evento de decisión | [Validacion.md#v11](Validacion.md#v11) |
|  | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Acceso al dataset sin autorización](Validacion.md#v01) · [Alteración del dataset tras la aprobación](Validacion.md#v02) · [Los datos se conservan más allá de su propósito](Validacion.md#v03) · [Versión sobrescrita con otro contenido](Validacion.md#v05) · [Digest declarado distinto del contenido](Validacion.md#v06) · [Dato envenenado sin rastro](Validacion.md#v07) · [Datos anómalos en la versión aprobada](Validacion.md#v08) · [No se sabe qué datos produjeron qué modelo](Validacion.md#v09) · [Dataset sensible sin clasificar](Validacion.md#v10)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP LLM04 y hojas de OWASP con su texto):** [OWASP Top 10 para LLM · LLM04 Data and Model Poisoning](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SR-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · RA-2](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | T · Manipulación | Se publica de nuevo el identificador de una versión con otro contenido | Versiones inmutables: un cambio es una versión nueva con otro digest | Versiones inmutables | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Alteración del dataset tras la aprobación | Verificar el digest antes de usarlo | Versión fijada del dataset | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Acceso al dataset sin autorización | Lista de acceso obligatoria | Lista de control de acceso obligatoria | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | El manifiesto declara un digest que no corresponde al contenido entregado | El pipeline recalcula el digest sobre lo que recibe | Digest recalculado en el pipeline | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F01 | I · Divulgación de información | Un dataset con datos sensibles entra sin clasificación y se lee con la misma lista que uno público | Clasificación obligatoria en el manifiesto | Clasificación en el manifiesto | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Datos envenenados o alterados pasan a la versión aprobada | Controles de calidad y anomalías antes de aprobar | Controles de calidad y anomalías | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F02 | R · Repudio | No se puede rastrear de dónde vino un dato envenenado ni qué transformaciones lo tocaron | Linaje registrado en cada transformación | Procedencia y linaje registrados | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F02 | R · Repudio | No se sabe qué datos produjeron qué modelo | Registrar la versión y el digest usados por ejecución | Versión registrada por ejecución | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F02 | I · Divulgación de información | Los datos se conservan más allá de su propósito | Retención por propósito | Retención definida por propósito | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | El entrenamiento usa un dataset distinto del aprobado | Verificar la versión exacta y su digest antes de empezar | Versión fijada del dataset | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta de rechazo genérica | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión con los campos mínimos | Campos del evento de decisión | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) por flujo.** Cinco flujos llevan análisis STRIDE y dos se declaran «sin análisis» con su razón (campo `sin_stride` de `arquitectura.json`). F05 y F01 cruzan de la zona del dueño, no confiable, al pipeline: el nodo de versión y hash está en el pipeline porque es el pipeline quien impone la inmutabilidad y recalcula el digest (F01 lleva además datos confidenciales y la amenaza de datos envenenados que pasan a la versión aprobada, V08). F02 lleva el dataset aprobado al entrenamiento y allí se analiza la falta de linaje (V07). F03 devuelve la respuesta al dueño; F04 lleva datos al registro. F06 (linaje) y F07 (controles de calidad) ocurren dentro del pipeline, con clasificación interna y sin identidad ni secretos: se declaran sin análisis y sus amenazas se analizan en F02 y F01. Riesgo residual: el control de calidad (V08) y el linaje (V07) dependen de lo que el pipeline sepa detectar y registrar, y no se analizan como flujos propios.

**Filas que comparten parámetro.** «Versión fijada del dataset» (V02) respalda F01 T (alteración tras la aprobación) y F02 T (el entrenamiento usa otro dataset). «Versión registrada por ejecución» (V09) respalda ahora F02 R; antes lo hacía «Versión fijada del dataset». «Respuesta de rechazo genérica» (V12) respalda F03 I; antes lo hacía «Datos excluidos del registro», que ahora solo respalda la fila I de F04. «Campos del evento de decisión» (V11) respalda F04 R.

### Flujos sin análisis STRIDE

| Flujo | Razón declarada en `arquitectura.json` | Riesgo residual |
|---|---|---|
| F06 · registrar linaje | El flujo ocurre dentro del pipeline, entre dos componentes de la misma zona, con clasificación interna: lleva origen y transformaciones, sin identidad, secretos ni datos sensibles, y no es administrativo. El riesgo de no poder rastrear un dato envenenado se analiza en F02, donde el dataset aprobado llega al entrenamiento y hace falta su linaje (V07). | El linaje solo cubre lo que el pipeline registra; una transformación fuera del pipeline no deja traza |
| F07 · controles de calidad | El flujo ocurre dentro del pipeline, con clasificación interna: lleva estadísticas de distribución y valores atípicos, sin identidad ni secretos, y no es administrativo. La amenaza de datos envenenados que pasan a la versión aprobada se analiza en F01, donde el contenido no confiable entra al pipeline (V08). | Los controles de calidad detectan lo que saben detectar; el patrón no define umbrales ni técnicas |

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Dueño de datos → Versión y hash del dataset | Registro de versión | dataset_id, versión, sha256 | 🔒 interno | Sin hash no se acepta |
| F01 | Dueño de datos → Pipeline de preparación | Manifiesto de dataset y lectura autorizada | dataset_id, version, digest, purpose, classification | 🔒 confidencial | El pipeline comprueba autorización, integridad, procedencia, minimización y esquema. |
| F06 | Pipeline de preparación → Procedencia y linaje | Registro de linaje | origen, transformaciones | 🔒 interno | Cada transformación deja traza |
| F07 | Pipeline de preparación → Controles de calidad | Validación | distribución, valores atípicos | 🔒 interno | Una anomalía detiene la versión |
| F02 | Pipeline de preparación → Entrenamiento o inferencia | Dataset aprobado y versión de ejecución | dataset_ref, run_id, model_ref, digest | 🔒 confidencial | El entrenamiento verifica la versión exacta; el consumidor limita el acceso y monitorea los usos. |
| F03 | Pipeline de preparación → Dueño de datos | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Pipeline de preparación → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"dataset_id": "ds-01", "version": "3", "digest": "sha256:<redacted>", "purpose": "entrenamiento", "classification": "interno", "run_id": "run-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Lista de control de acceso obligatoria | `obligatoria` | Pipeline de preparación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema. Cobertura parcial: no habla de datasets ni de propósito de uso (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el principio de mínimo privilegio: permitir solo los accesos autorizados que las personas, o los procesos que actúan en su nombre, necesitan para sus tareas. Cobertura parcial: no dice que la lista se ligue a un propósito; eso es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Top 10 para LLM 2025 · LLM04](https://genai.owasp.org/llmrisk/llm042025-data-and-model-poisoning/) · asegurar controles de infraestructura suficientes para impedir que el modelo acceda a fuentes de datos no previstas. Cobertura parcial: habla del acceso del modelo, no de la lista de lectores de cada dataset (contrastada con el texto de la entrada leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Versión fijada del dataset | `fijada por digest` | Entrenamiento o inferencia | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7: emplear herramientas de verificación de integridad para detectar cambios no autorizados en el software, el firmware y la información que defina la organización, y tomar las acciones definidas cuando se detecten. Cobertura parcial: no nombra datasets ni entrenamientos; verificar el digest antes de empezar es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: determinar y documentar los tipos de cambio sujetos a control de configuración, revisar y aprobar o rechazar los cambios propuestos con atención al impacto de seguridad y privacidad, y conservar los registros de esos cambios. Cobertura parcial: habla de cambios de configuración del sistema, no de versiones de datos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Top 10 para LLM 2025 · LLM04](https://genai.owasp.org/llmrisk/llm042025-data-and-model-poisoning/) · usar control de versiones de datos (DVC) para rastrear los cambios en los datasets y detectar manipulación; el versionado es clave para mantener la integridad del modelo (contrastada con el texto de la entrada leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Retención definida por propósito | `por propósito` | Pipeline de preparación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12: gestionar y conservar la información del sistema y la que este produce según las leyes, políticas, normas y requisitos operativos aplicables. Cobertura parcial: no fija plazos; el plazo ligado al propósito es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros de auditoría deben permitir establecer qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad asociada. Cobertura parcial: no dice qué excluir; la exclusión sale de la hoja de Logging (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · por lo general no deberían registrarse directamente los tokens de acceso, los valores de identificación de sesión, las contraseñas ni las claves y otros secretos primarios, sino eliminarse, enmascararse, aplicarles hash o cifrarse. Cobertura parcial: no habla de pipelines de datos; uso de la hoja sujeto a ADR-009 (contrastada con la hoja leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Versiones inmutables | `una versión publicada no se sobrescribe` | Pipeline de preparación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7: emplear herramientas de verificación de integridad para detectar cambios no autorizados en el software, el firmware y la información que defina la organización, y tomar las acciones definidas cuando se detecten. Cobertura parcial: no habla de versiones de datos; la inmutabilidad de lo ya publicado es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Top 10 para LLM 2025 · LLM04](https://genai.owasp.org/llmrisk/llm042025-data-and-model-poisoning/) · usar control de versiones de datos (DVC) para rastrear los cambios en los datasets y detectar manipulación. Cobertura parcial: no dice que una versión publicada sea inmutable (contrastada con el texto de la entrada leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Digest recalculado en el pipeline | `calculado por el pipeline sobre lo recibido` | Pipeline de preparación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7: emplear herramientas de verificación de integridad para detectar cambios no autorizados en el software, el firmware y la información que defina la organización, y tomar las acciones definidas cuando se detecten. Cobertura parcial: no dice quién calcula el digest; que lo recalcule el pipeline y no el dueño es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Top 10 para LLM 2025 · LLM04](https://genai.owasp.org/llmrisk/llm042025-data-and-model-poisoning/) · verificar la legitimidad de los datos en todas las etapas del desarrollo del modelo. Cobertura parcial: no habla de digests (contrastada con el texto de la entrada leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Procedencia y linaje registrados | `origen y cada transformación` | Pipeline de preparación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-4: documentar, monitorear y mantener la procedencia válida de los sistemas, los componentes y los datos asociados que defina la organización. Cobertura parcial: habla de componentes y datos asociados de un sistema, no de linaje de datasets de entrenamiento (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Top 10 para LLM 2025 · LLM04](https://genai.owasp.org/llmrisk/llm042025-data-and-model-poisoning/) · rastrear los orígenes y las transformaciones de los datos con herramientas como CycloneDX o ML-BOM y verificar la legitimidad de los datos en todas las etapas. Cobertura parcial: no fija qué campos lleva el linaje (contrastada con el texto de la entrada leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Controles de calidad y anomalías | `bloquear la versión ante una anomalía` | Pipeline de preparación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-10: comprobar la validez de las entradas de información que defina la organización. Cobertura parcial: habla de entradas de un sistema, no de datos de entrenamiento; la detección de anomalías es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Top 10 para LLM 2025 · LLM04](https://genai.owasp.org/llmrisk/llm042025-data-and-model-poisoning/) · aplicar técnicas de detección de anomalías para filtrar datos adversarios y limitar con sandboxing la exposición del modelo a fuentes de datos no verificadas. Cobertura parcial: no define umbrales ni qué es una anomalía (contrastada con el texto de la entrada leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Versión registrada por ejecución | `dataset, digest y ejecución` | Entrenamiento o inferencia | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros de auditoría deben permitir establecer qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad asociada. Cobertura parcial: no nombra datasets ni ejecuciones de entrenamiento (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Top 10 para LLM 2025 · LLM04](https://genai.owasp.org/llmrisk/llm042025-data-and-model-poisoning/) · rastrear los orígenes y las transformaciones de los datos y usar el control de versiones para detectar manipulación. Cobertura parcial: no habla de ligar cada ejecución a su versión (contrastada con el texto de la entrada leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Clasificación en el manifiesto | `obligatoria antes de aprobar` | Pipeline de preparación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-2: categorizar el sistema y la información que procesa, almacena y transmite, y documentar el resultado y su justificación. Cobertura parcial: habla de categorizar sistemas, no datasets; clasificar cada dataset en su manifiesto es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Campos del evento de decisión | `timestamp, correlation_id, subject_ref, dataset_ref, digest, decision, reason_code y policy_version` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros de auditoría deben permitir establecer qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad asociada. Cobertura parcial: no nombra la referencia al dataset ni su digest (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · cada evento debe registrar cuándo, dónde, quién y qué, y un identificador de interacción que enlace los eventos de una misma interacción. Cobertura parcial: no habla de decisiones de un pipeline de datos (contrastada con la hoja leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
| Respuesta de rechazo genérica | `código y correlation_id, sin el motivo` | Pipeline de preparación | [OWASP Error Handling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html) · ante un error inesperado la aplicación devuelve una respuesta genérica y los detalles del error se registran en el servidor para su investigación, sin devolverlos a quien llama. Cobertura parcial: habla de errores de aplicaciones web y de APIs; aplicarlo a los rechazos de un pipeline es una extensión del patrón (contrastada con la hoja leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Lista de control de acceso obligatoria | AC-3 pide hacer cumplir las autorizaciones aprobadas y AC-6 el mínimo privilegio; ninguno habla de datasets ni de propósito. LLM04 pide controles de infraestructura para que el modelo no acceda a fuentes no previstas, que es otro asunto (el acceso del modelo, no la lista de lectores). Ligar la lista a un propósito es criterio del patrón |
| Versión fijada del dataset | **Parcial.** SI-7 pide verificar la integridad de la información y CM-3 controlar los cambios de configuración (no de datos). LLM04 recomienda el control de versiones de datos (DVC) para rastrear cambios y detectar manipulación. Ninguno dice que cada ejecución verifique el digest antes de empezar: es criterio del patrón |
| Retención definida por propósito | SI-12 pide gestionar y conservar la información según las leyes, políticas y requisitos aplicables; no fija plazos. El plazo ligado al propósito es criterio del patrón |
| Datos excluidos del registro | AU-3 dice qué debe contener un registro, no qué excluir. La hoja de Logging lista tokens de acceso, identificadores de sesión, contraseñas y claves entre lo que por lo general no debe registrarse directamente. Uso de la hoja sujeto a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md) |
| Versiones inmutables | SI-7 pide detectar cambios no autorizados en la información y LLM04 usar el control de versiones para detectar manipulación. Ninguno dice que una versión publicada sea inmutable: que un cambio sea siempre una versión nueva con otro digest es criterio del patrón |
| Digest recalculado en el pipeline | SI-7 pide herramientas de verificación de integridad y LLM04 verificar la legitimidad de los datos en todas las etapas. No dicen quién calcula el digest: que lo recalcule el pipeline y no el dueño es criterio del patrón |
| Procedencia y linaje registrados | **Parcial.** SR-4 pide documentar y mantener la procedencia de sistemas, componentes y datos asociados; LLM04 rastrear orígenes y transformaciones con herramientas como CycloneDX o ML-BOM. Ninguno fija qué campos lleva el linaje ni que una transformación sin traza detenga la versión |
| Controles de calidad y anomalías | **Parcial.** SI-10 habla de validar entradas de un sistema, no datos de entrenamiento; LLM04 recomienda detección de anomalías para filtrar datos adversarios y sandboxing. Ninguno define umbrales ni qué es una anomalía: el simulador usa un valor fijo y no hay estadística real |
| Versión registrada por ejecución | AU-3 pide qué, cuándo, dónde, fuente, resultado e identidad; no nombra datasets ni ejecuciones. LLM04 pide rastrear orígenes y transformaciones. Ligar cada ejecución a su versión y su digest es criterio del patrón |
| Clasificación en el manifiesto | **Parcial.** RA-2 pide categorizar el sistema y la información que procesa y documentar el resultado; habla de sistemas, no de datasets. Clasificar cada dataset en su manifiesto y definir la lista de lectores según la clase es criterio del patrón |
| Campos del evento de decisión | AU-3 pide qué, cuándo, dónde, fuente, resultado e identidad; no nombra la referencia al dataset ni su digest. La hoja de Logging pide un identificador de interacción que enlace los eventos |
| Respuesta de rechazo genérica | La hoja de Error Handling pide una respuesta genérica y registrar el detalle en el servidor. Habla de aplicaciones web y de APIs, no de pipelines de datos: aplicarlo a los rechazos del pipeline es una extensión del patrón |

Ningún parámetro queda como hipótesis sin fuente. El patrón no fija ningún valor numérico; el Reglamento (UE) 2024/1689 y ISO/IEC 42001 no se citan.


### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Lista de control de acceso obligatoria | `obligatoria` | cada dataset tiene una lista de quién puede leerlo y para qué propósito | Cualquiera con acceso al almacenamiento modifica o lee los datos. | Listas granulares aumentan la administración. | V01 |
| Versión fijada del dataset | `fijada por digest` | cada ejecución usa una versión exacta con su digest, que se verifica antes de empezar | Se entrena con datos distintos a los aprobados. | Fijar la versión exige un proceso de promoción de datos. | V02 |
| Retención definida por propósito | `por propósito` | cada dataset tiene un plazo de retención ligado a su propósito | Datos conservados sin motivo, con riesgo para la privacidad. | Un plazo corto impide reproducir un entrenamiento antiguo. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Versiones inmutables | `una versión publicada no se sobrescribe` | un cambio de contenido crea una versión nueva con otro digest; el identificador de una versión publicada nunca apunta a otro contenido | Se reemplaza el contenido de una versión aprobada y quien la usa no lo nota. | Cada corrección obliga a publicar una versión nueva y a promoverla. | V05 |
| Digest recalculado en el pipeline | `calculado por el pipeline sobre lo recibido` | el pipeline calcula el digest del contenido que recibe y lo compara con el del manifiesto; no acepta el declarado sin comprobarlo | El manifiesto declara un digest que no corresponde al contenido y la comprobación posterior da por bueno lo alterado. | Recalcular sobre datasets grandes consume tiempo y almacenamiento de paso. | V06 |
| Procedencia y linaje registrados | `origen y cada transformación` | cada versión registra su origen y cada transformación que la produjo; una transformación sin traza detiene la versión | No se puede rastrear de dónde vino un dato envenenado ni qué lo tocó. | Registrar cada transformación añade trabajo a los pipelines y almacenamiento de metadatos. | V07 |
| Controles de calidad y anomalías | `bloquear la versión ante una anomalía` | las comprobaciones de distribución y valores atípicos corren antes de aprobar la versión y una anomalía la detiene | Datos envenenados o con sesgos pasan a la versión aprobada. | Un umbral muy sensible bloquea versiones legítimas y genera revisiones manuales. | V08 |
| Versión registrada por ejecución | `dataset, digest y ejecución` | cada ejecución registra la referencia del dataset, su digest y la ejecución, para saber qué datos produjeron qué modelo | No se puede saber qué datos produjeron un modelo ni retirar los afectados por una versión mala. | El registro por ejecución añade metadatos a cada trabajo de entrenamiento. | V09 |
| Clasificación en el manifiesto | `obligatoria antes de aprobar` | el manifiesto trae la clasificación del dataset y la lista de lectores se define según ella | Un dataset con datos sensibles se lee con la misma lista que uno público. | Pedir clasificación a cada dataset retrasa los experimentos pequeños. | V10 |
| Campos del evento de decisión | `timestamp, correlation_id, subject_ref, dataset_ref, digest, decision, reason_code y policy_version` | cada decisión del pipeline deja un evento con los ocho campos, enlazado por correlation_id | No se puede reconstruir quién aprobó o rechazó qué versión. | Más campos aumentan el volumen del registro y el cuidado con lo que contienen. | V11 |
| Respuesta de rechazo genérica | `código y correlation_id, sin el motivo` | a quien entrega o pide el dataset solo le llega el rechazo y el correlation_id; el motivo detallado queda en el registro | Quien intenta colar datos aprende qué comprobación lo detuvo y la esquiva. | Un rechazo opaco dificulta depurar; el motivo está en el registro con el correlation_id. | V12 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Pipeline de preparación | [Parámetros del componente](config.yaml) | [Lista de control de acceso obligatoria](Validacion.md#v01)<br>[Retención definida por propósito](Validacion.md#v03)<br>[Versiones inmutables](Validacion.md#v05)<br>[Digest recalculado en el pipeline](Validacion.md#v06)<br>[Procedencia y linaje registrados](Validacion.md#v07)<br>[Controles de calidad y anomalías](Validacion.md#v08)<br>[Clasificación en el manifiesto](Validacion.md#v10)<br>[Respuesta de rechazo genérica](Validacion.md#v12) |
| Entrenamiento o inferencia | [Parámetros del componente](config.yaml) | [Versión fijada del dataset](Validacion.md#v02)<br>[Versión registrada por ejecución](Validacion.md#v09) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del evento de decisión](Validacion.md#v11) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado. El script define 30 verificaciones (14 reglas, 12 de parámetro a caso y 4 de coherencia); se prevé que cada copia con un valor relajado, una por regla, haga fallar una regla (14 de 14). |
| [`pruebas/test_dataset_simulado.py`](pruebas/test_dataset_simulado.py) | Escrito a mano, no generado. Levanta un pipeline de datos simulado en 127.0.0.1 (publicación de versiones, lectura con lista de acceso, entrenamiento con versión fijada, revisión de retención y registro de decisiones) que lee `config.yaml`; los datasets son listas cortas de números inventados, la «anomalía» es un valor fuera de un rango fijo, el entrenamiento solo verifica la versión y anota la ejecución, y la revisión de retención compara la fecha de vencimiento de cada dataset con un reloj que mueve la prueba y programa el retiro solo de los vencidos. Comprueba por HTTP el criterio de V01 a V12; cada prueba exige que las variantes defectuosas (lista de acceso ausente, versión sin fijar, retención sin fin, registro con tokens o credenciales, versión sobrescribible, digest tomado del manifiesto, transformación sin traza, sin comprobación de anomalías o sin detener la versión, ejecución sin digest, manifiesto sin clasificación, evento sin campos, rechazo con motivo) incumplan el criterio. | Propuesto, sintético, no ejecutado. El script define el conjunto conforme, que debe cumplir el criterio de cada caso, y 16 variantes defectuosas, cada una de las cuales debe incumplirlo, más la comprobación de que el servicio escucha solo en 127.0.0.1. No hay almacén de datos, herramienta de versionado ni pipeline reales. |

Casos que siguen en parte manuales contra un entorno real (modo «Parcial»): la lista real de lectores y su administración (V01), el almacenamiento real y su verificación (V02, V05 y V06), el programador real de retiros y la decisión sobre el propósito (V03), los controles de calidad con datos reales (V08), la clasificación acordada con el dueño (V10) y el almacén real del registro (V04, V11 y V12). En V07 y V09 queda manual la revisión del linaje y de las ejecuciones reales. No se ejecutó nada contra un entorno real.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_dataset_simulado.py -v   # offline, simulador en 127.0.0.1
```

## Operación y escenarios de fallo

- Dataset alterado: no se usa; se investiga y se restaura la versión aprobada (V02).
- Digest declarado distinto del contenido o versión ya existente con otro contenido: se rechaza y no se registra (V05 y V06).
- Anomalía o transformación sin traza: la versión se detiene hasta resolverla (V07 y V08).
- Dato personal descubierto: tratamiento según privacidad antes de seguir; la clasificación y la lista de lectores se revisan (V10).
- Reentrenamiento urgente: solo con versiones aprobadas, con su digest verificado y anotado (V02 y V09).
- Propósito cumplido: se programa el retiro del dataset (V03).

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; OWASP LLM04 2025 y las hojas de Logging y de Error Handling se leyeron el 2026-12-23. LLM04 menciona herramientas (DVC, CycloneDX, ML-BOM) sin exigirlas; el patrón no prescribe ninguna.
- **Lo que el digest no prueba:** el digest prueba que el contenido no cambió desde que se aprobó, no que sea bueno. Un dueño comprometido que entrega datos envenenados antes de la aprobación solo lo frenan los controles de calidad y el linaje, que dependen de lo que sepan detectar.
- **Anomalías:** el patrón no define umbrales ni técnicas; el simulador usa un valor fijo.
- **Promoción de versiones:** quién aprueba una versión y si debe ser alguien distinto del dueño no se modela ni se parametriza.
- **Retención:** el plazo lo define cada propósito; ninguna fuente leída da un valor.
- **Datos personales:** el patrón pide clasificar; la base de uso y la minimización son del patrón de gobernanza de IA, y la privacidad diferencial queda fuera.
- **Valores y ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo.
- **Parámetros compartidos con otros patrones:** «Respuesta de rechazo genérica», «Campos del evento de decisión» y «Datos excluidos del registro» se repiten, con el mismo valor, en varios patrones y aportan 3 de los 12 parámetros de este; los otros 9 son propios del patrón. Cada uno tiene su amenaza, su flujo y su caso aquí, pero la hoja de Error Handling y la de Logging de OWASP hablan de aplicaciones web y de registros en general, y su uso como fuente sigue abierto en ADR-009; hasta que se decida, esos parámetros no deben leerse como profundidad propia del patrón.
- **`Baseline.md` y `contrato.json`:** son el material original; `contrato.json` numera sus flujos y pruebas con otro criterio que `arquitectura.json` y `casos.json`. No se alinearon para no romper sus enlaces e IDs.

## Adopción

1. Versionar los datasets de forma inmutable y fijar el digest de cada versión.
2. Hacer que el pipeline recalcule el digest y exigir clasificación y lista de lectores en el manifiesto.
3. Registrar el linaje de cada transformación y definir las comprobaciones de calidad y de anomalías.
4. Registrar la versión y el digest usados por ejecución.
5. Definir la retención de cada dataset según su propósito.
6. Definir los campos del evento de decisión y la respuesta de rechazo genérica.
7. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [OWASP Top 10 para aplicaciones con LLM 2025](https://genai.owasp.org/llm-top-10/): [LLM04 Data and Model Poisoning](https://genai.owasp.org/llmrisk/llm042025-data-and-model-poisoning/), leída el 2026-12-23.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-3, AC-6, AU-3, CM-3, RA-2, SI-7, SI-10, SI-12 y SR-4. Texto y guía contrastados con el catálogo OSCAL 5.2.0.
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): «Data to exclude» y atributos del evento. Uso sujeto a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md).
- [OWASP Error Handling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html): respuesta genérica ante un error, con el detalle en el registro del servidor.
- [OSA SP-045 AI Governance and Responsible AI](../../../../osa/patterns/sp-045.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-045/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)) y [OSA SP-028 Secure DevOps Pipeline](../../../../osa/patterns/sp-028.md): las tarjetas listan amenazas con sus controles NIST, sin cláusulas. Correspondencia: T-AIG-003 (envenenamiento de datos de entrenamiento; SI-10, SA-03, CM-02) con «Controles de calidad y anomalías» (V08) y «Procedencia y linaje registrados» (V07); T-AIG-008 (falla de versionado de modelos; CM-02, SA-10, CM-03) con «Versión fijada del dataset» (V02) y «Versión registrada por ejecución» (V09), por analogía: habla de modelos y no de datos; T-AIG-006 (datos personales sin base; PT-02, PT-04, PM-25) con «Clasificación en el manifiesto» (V10), solo en parte; y, de SP-028, T-DSO-004 (alteración de artefactos entre la compilación y el despliegue; SI-07, CM-14, SR-04, SC-08) con «Versiones inmutables» (V05), «Digest recalculado en el pipeline» (V06) y «Versión fijada del dataset» (V02), por analogía: habla de artefactos de software. Todas en parte. Ninguna de las amenazas leídas en esas tarjetas corresponde a «Lista de control de acceso obligatoria» (V01), «Retención definida por propósito» (V03), «Campos del evento de decisión» (V11), «Respuesta de rechazo genérica» (V12) ni «Datos excluidos del registro» (V04). Correspondencias orientativas.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Current/Target/GAP corporativos no establecidos.

