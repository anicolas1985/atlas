# Laboratorio de hardening con rúbrica

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. La formación práctica ocurre en un laboratorio aislado con datos sintéticos; la evalúa una persona distinta del aprendiz con una rúbrica versionada, reproduciendo el resultado, y la calificación se guarda como dato personal de un empleado, con acceso mínimo y retención limitada.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-23, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Red aislada con intentos de salida registrados, datos sintéticos, imagen verificada por digest, aprendiz autenticado, rúbrica versionada, reproducción del resultado, evaluación independiente y registro de formación con acceso mínimo, retención y corrección con segunda persona |
| Fuera de alcance | Formación teórica o de concientización, el contenido de los ejercicios, el sistema de gestión del aprendizaje real y la gestión del desempeño de las personas |

## Aplicabilidad

**Úsalo cuando:** se quiere formar y evaluar competencias técnicas de endurecimiento sin poner en riesgo producción ni datos reales.

**No lo uses (o adáptalo) cuando:** no se puede aislar el entorno de práctica.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Para practicar hardening, un instructor usa una copia de un servidor de producción con datos reales. Un aprendiz deja un servicio abierto en la red y la copia queda alcanzable desde producción; además, los datos de clientes quedaron en manos de todos los asistentes.

**La idea.** El instructor prepara un laboratorio aislado con datos sintéticos y una imagen de origen conocido. El aprendiz, autenticado, entrega los cambios; una persona distinta reproduce las pruebas en la misma versión y califica con una rúbrica versionada. La calificación se guarda con una referencia seudónima, con acceso mínimo y con retención limitada, y el laboratorio se destruye al terminar.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se prepara el laboratorio sintético**

El instructor publica una imagen de origen conocido, con datos sintéticos, y arma con ella un laboratorio en una red aislada.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph INS["Instructor<br/>&nbsp;"]
  A["👤 Instructor<br/>prepara el ejercicio"]
  IMG[/"📦 Imagen sintética verificada<br/>digest conocido"/]
 end
 subgraph LAB["Laboratorio aislado (sin red a producción)<br/>&nbsp;"]
  B["🛡 Laboratorio aislado<br/>sin red a producción, datos sintéticos"]
 end
 A -->|"F05 · publicar imagen sintética"| IMG
 A -->|"F01 · preparación del laboratorio"| B
 style INS fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style LAB fill:#f0fdfa,stroke:#0d9488,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Instructor → Imagen sintética verificada | Publicación de imagen | image_digest, origen | 🔒 interno | Se compara el digest con el aprobado y se verifica la ausencia de datos reales |
| F01 | Instructor → Laboratorio aislado | Repositorio de ejercicio sintético | lab_id, image_digest, goal | 🔒 interno | El instructor verifica aislamiento, origen de la imagen e inexistencia de datos reales. |

**2. El aprendiz aplica los cambios**

El aprendiz, autenticado, endurece el sistema dentro del laboratorio; no hay conectividad hacia producción y cada intento de salida se registra.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph INS["Instructor<br/>&nbsp;"]
  A["👤 Instructor<br/>prepara el ejercicio"]
 end
 subgraph LAB["Laboratorio aislado (sin red a producción)<br/>&nbsp;"]
  B["🛡 Laboratorio aislado<br/>sin red a producción, datos sintéticos"]
  APR(["🧑🎓 Aprendiz<br/>aplica cambios"])
  SEG{{"🧱 Aislamiento de red"}}
 end
 SEG -->|"F06 · red aislada hacia producción: ninguna"| B
 APR -.->|"F07 · cambios de hardening"| B
 B -->|"F03 · resultado"| A
 style INS fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style LAB fill:#f0fdfa,stroke:#0d9488,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#0891b2,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Aislamiento de red → Laboratorio aislado | Regla de red | destino bloqueado, registro | 🔒 interno | Todo intento de salida se bloquea y se registra |
| F07 | Aprendiz → Laboratorio aislado | Entrega de cambios | lab_id, aprendiz_ref, cambios | 🔒 interno | Los cambios se aplican solo en el laboratorio y solo con una sesión del aprendiz autenticada |
| F03 | Laboratorio aislado → Instructor | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Se evalúa con rúbrica, se reproduce y se registra**

Una persona distinta del aprendiz reproduce las pruebas en la misma versión y califica con una rúbrica versionada; la calificación se guarda con una referencia seudónima y acceso mínimo.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph LAB["Laboratorio aislado (sin red a producción)<br/>&nbsp;"]
  B["🛡 Laboratorio aislado<br/>sin red a producción, datos sintéticos"]
 end
 subgraph EVA["Evaluación<br/>&nbsp;"]
  C[("⚙ Evaluador de competencia<br/>reproduce y califica")]
  RUB[/"📐 Rúbrica versionada"/]
 end
 subgraph REG["Registro de formación<br/>&nbsp;"]
  CAL[("🗂 Registro de formación<br/>calificaciones con referencia seudónima")]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄 Registro protegido")]
 end
 B -->|"F02 · entrega y evaluación"| C
 C -->|"F08 · aplicar rúbrica"| RUB
 C -->|"F09 · registrar la calificación 🔒"| CAL
 B -.->|"F04 · decisión y correlación"| L
 style LAB fill:#f0fdfa,stroke:#0d9488,stroke-width:1.5px,color:#1f2937
 style EVA fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style REG fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Laboratorio aislado → Evaluador de competencia | Entrega de cambios y resultado | lab_id, test_id, result, evidence_ref | 🔒 interno | El evaluador reproduce la prueba en la misma versión antes de aceptar, y no es el aprendiz evaluado. |
| F08 | Evaluador de competencia → Rúbrica versionada | Lectura de rúbrica | rubric_version, criterios | 🔒 interno | Se rechaza un resultado sin versión de rúbrica |
| F09 | Evaluador de competencia → Registro de formación | Alta y consulta del registro de formación | learner_ref, lab_id, rubric_version, resultado, evaluador_ref | 🔒 datos personales de empleados | El registro solo lo lee quien lo necesita, guarda la referencia seudónima, se purga al vencer su retención y toda corrección lleva motivo y segunda persona. |
| F04 | Laboratorio aislado → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, subject_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🧪 Aislado / recuperación · 🟨 Gobierno y decisión · 🟪 Datos · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F09 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Instructor<br/>prepara el ejercicio
 participant n_IMG as 📦 Imagen sintética verificada<br/>digest conocido
 participant n_B as 🛡 Laboratorio aislado<br/>sin red a producción, datos sintéticos
 actor n_APR as 🧑🎓 Aprendiz<br/>aplica cambios
 participant n_SEG as 🧱 Aislamiento de red
 participant n_C as ⚙ Evaluador de competencia<br/>reproduce y califica
 participant n_RUB as 📐 Rúbrica versionada
 participant n_CAL as 🗂 Registro de formación<br/>calificaciones con referencia seudónima
 participant n_L as 🗄 Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se prepara el laboratorio sintético
 n_A->>n_IMG: F05 · publicar imagen sintética
 n_A->>n_B: F01 · preparación del laboratorio
 end
 rect rgb(236,253,245)
 Note over n_A,n_SEG: 2. El aprendiz aplica los cambios
 n_SEG->>n_B: F06 · red aislada hacia producción: ninguna
 n_APR-->>n_B: F07 · cambios de hardening
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se evalúa con rúbrica, se reproduce y se registra
 n_B->>n_C: F02 · entrega y evaluación
 n_C->>n_RUB: F08 · aplicar rúbrica
 n_C->>n_CAL: F09 · registrar la calificación 🔒
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de un ejercicio

El instructor publica una imagen y el repositorio compara su digest con el aprobado (F05). Con esa imagen arma el laboratorio y comprueba que no contenga datos marcados como reales (F01). El aprendiz entra con su cuenta de laboratorio y entrega sus cambios; sin sesión, la entrega se rechaza (F07). Cualquier intento de salir hacia producción se bloquea y deja un evento (F06). Al terminar el ejercicio, o a las 8 horas, el laboratorio y sus credenciales se destruyen (F07).

Una persona distinta del aprendiz reproduce la prueba en la misma versión y la califica con la rúbrica versionada; sin reproducción, sin versión o con el aprendiz como evaluador, el resultado no se acepta (F02, F08). La calificación se guarda con una referencia seudónima, la lee solo quien la necesita, se purga al vencer su retención y solo se corrige con motivo y la aprobación de otra persona (F09). El instructor recibe una respuesta mínima (F03) y el detalle de cada decisión queda en el registro, sin credenciales ni tokens ni el nombre del aprendiz (F04).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Preparar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Imagen verificada por digest"]:::ctl
  c1_2["Datos sintéticos"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Aislar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Red aislada del laboratorio"]:::ctl
  c2_2["Intentos de salida registrados"]:::ctl
  c2_3["Destrucción del laboratorio al terminar"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3
 end
 subgraph S3["3 · Practicar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Aprendiz autenticado"]:::ctl
  c3_2["Respuesta mínima al origen"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Evaluar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Rúbrica versionada"]:::ctl
  c4_2["Reproducción antes de aceptar"]:::ctl
  c4_3["Evaluación independiente"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3
 end
 subgraph S5["5 · Registrar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Datos excluidos del registro"]:::ctl
  c5_2["Campos del evento de decisión"]:::ctl
  c5_3["Referencia seudónima del aprendiz"]:::ctl
  sp5 ~~~ c5_1 ~~~ c5_2 ~~~ c5_3
 end
 subgraph S6["6 · Conservar"]
  direction TB
  sp6[" "]:::sep
  c6_1["Registro de formación con acceso mínimo"]:::ctl
  c6_2["Retención del registro de formación"]:::ctl
  c6_3["Calificación corregida con segunda revisión"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v16" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c6_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c6_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c6_3 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v14" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["El entorno de práctica alcanza producción"]:::amen
  g1_2["Se usan datos reales en el ejercicio"]:::amen
  g1_3["Se acepta un resultado sin reproducirlo"]:::amen
  g1_4["Se cambia la rúbrica para aprobar"]:::amen
  g1_5["El aprendiz califica su propio resultado"]:::amen
  g1_6["Una imagen distinta de la verificada llega al laboratorio"]:::amen
  g1_7["Un empleado sin necesidad lee las calificaciones de otro"]:::amen
  g1_8["Una calificación se cambia sin motivo ni segunda persona"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-50 Rev. 1 y 800-181 Rev. 1 con el texto del PDF)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SC-7"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AT-3"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AT-4"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · SA-3(2)"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · SI-12"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · SI-12(1)"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · SI-12(2)"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · SI-12(3)"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · SI-7"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · IA-2"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_14["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_15["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_16["NIST SP 800-50 Rev. 1 · 2.7.2, 3.1.2.4 y 2.4.1"]:::fund
  g2_17["NIST SP 800-181 Rev. 1 · 2.3 y 3.3"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14 ~~~ g2_15 ~~~ g2_16 ~~~ g2_17
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_15 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_16 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_17 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Preparar** — _¿La imagen y los datos son los aprobados?_<br>Si falla: datos reales o imagen ajena.
- **2 · Aislar** — _¿Alcanza producción?_<br>Si falla: daño real.
- **3 · Practicar** — _¿Quién entrega y qué se le responde?_<br>Si falla: entrega ajena o pistas para esquivar.
- **4 · Evaluar** — _¿Con qué criterio y quién califica?_<br>Si falla: evaluación arbitraria o autoaprobada.
- **5 · Registrar** — _¿Qué se demostró?_<br>Si falla: sin evidencia o con secretos y nombres.
- **6 · Conservar** — _¿Quién lo lee, cuánto se guarda y quién lo corrige?_<br>Si falla: datos de empleados expuestos o alterados.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Preparar | Imagen verificada por digest | [Validacion.md#v05](Validacion.md#v05) |
|  | Datos sintéticos | [Validacion.md#v02](Validacion.md#v02) |
| 2 · Aislar | Red aislada del laboratorio | [Validacion.md#v01](Validacion.md#v01) |
|  | Intentos de salida registrados | [Validacion.md#v06](Validacion.md#v06) |
|  | Destrucción del laboratorio al terminar | [Validacion.md#v11](Validacion.md#v11) |
| 3 · Practicar | Aprendiz autenticado | [Validacion.md#v09](Validacion.md#v09) |
|  | Respuesta mínima al origen | [Validacion.md#v15](Validacion.md#v15) |
| 4 · Evaluar | Rúbrica versionada | [Validacion.md#v03](Validacion.md#v03) |
|  | Reproducción antes de aceptar | [Validacion.md#v07](Validacion.md#v07) |
|  | Evaluación independiente | [Validacion.md#v08](Validacion.md#v08) |
| 5 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
|  | Campos del evento de decisión | [Validacion.md#v16](Validacion.md#v16) |
|  | Referencia seudónima del aprendiz | [Validacion.md#v10](Validacion.md#v10) |
| 6 · Conservar | Registro de formación con acceso mínimo | [Validacion.md#v12](Validacion.md#v12) |
|  | Retención del registro de formación | [Validacion.md#v13](Validacion.md#v13) |
|  | Calificación corregida con segunda revisión | [Validacion.md#v14](Validacion.md#v14) |

**Riesgos cubiertos:** [El entorno de práctica alcanza producción](Validacion.md#v01) · [Se usan datos reales en el ejercicio](Validacion.md#v02) · [Se acepta un resultado sin reproducirlo](Validacion.md#v07) · [Se cambia la rúbrica para aprobar](Validacion.md#v03) · [El aprendiz califica su propio resultado](Validacion.md#v08) · [Una imagen distinta de la verificada llega al laboratorio](Validacion.md#v05) · [Un empleado sin necesidad lee las calificaciones de otro](Validacion.md#v12) · [Una calificación se cambia sin motivo ni segunda persona](Validacion.md#v14)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-50 Rev. 1 y 800-181 Rev. 1 con el texto del PDF):** [NIST SP 800-53 Rev.5 · SC-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AT-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AT-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-3(2)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-12(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-12(2)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-12(3)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-50 Rev. 1 · 2.7.2, 3.1.2.4 y 2.4.1](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-181 Rev. 1 · 2.3 y 3.3](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | T · Manipulación | Se publica o se sustituye una imagen distinta de la verificada | Comparar el digest con el aprobado antes de publicar | Imagen verificada por digest | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F01 | I · Divulgación de información | Se usan datos reales en el ejercicio | Datos sintéticos | Datos sintéticos | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | El laboratorio se arma con una imagen que no es la publicada | Comparar el digest de la imagen con el publicado al preparar | Imagen verificada por digest | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F06 | E · Elevación de privilegios | El entorno de práctica alcanza producción | Red aislada | Red aislada del laboratorio | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F06 | R · Repudio | Un intento de salida no queda registrado y no se puede reconstruir | Registrar cada intento de salida bloqueado | Intentos de salida registrados | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F07 | S · Suplantación | Otra persona entrega cambios en nombre del aprendiz | Exigir la autenticación del aprendiz con su cuenta de laboratorio | Aprendiz autenticado | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F07 | I · Divulgación de información | Los cambios y las credenciales del ejercicio quedan en un laboratorio que se reutiliza | Destruir el laboratorio al terminar o al vencer su plazo | Destrucción del laboratorio al terminar | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F02 | R · Repudio | Se acepta un resultado sin reproducirlo | Reproducción obligatoria | Reproducción antes de aceptar | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | El aprendiz califica su propio resultado | El evaluador es una persona distinta del aprendiz | Evaluación independiente | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | Se cambia la rúbrica para aprobar | Rúbrica versionada | Rúbrica versionada | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F09 | I · Divulgación de información | Un compañero o un jefe sin necesidad lee las calificaciones de un empleado | Acceso mínimo al registro | Registro de formación con acceso mínimo | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F09 | I · Divulgación de información | Los registros de formación de un empleado se conservan sin límite | Purgar el registro al vencer la retención | Retención del registro de formación | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F09 | T · Manipulación | Una calificación se cambia sin motivo ni segunda persona | Corrección con motivo y segunda revisión | Calificación corregida con segunda revisión | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al origen | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Campos del evento de decisión | [V16](Validacion.md#v16) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro identifica al aprendiz con su nombre y lo expone a quien lee los registros | Referencia seudónima en lugar del nombre | Referencia seudónima del aprendiz | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio.** Se analizan los flujos que cruzan un límite de confianza (instructor hacia imagen y laboratorio, aprendiz hacia laboratorio, laboratorio hacia producción), los que tocan la identidad del aprendiz, los que llevan datos personales de empleados (F09, F04) los administrativos (la publicación de la imagen) y los que protegen la integridad de un artefacto del que depende la calificación (la rúbrica que lee el evaluador, F08).

**Filas reasignadas y nuevas.** La fila de F01 «El entorno de práctica alcanza producción» (V01) se movió a F06, que es el flujo donde la red decide qué sale. La fila de F02 «Se cambia la rúbrica para aprobar» se movió a F08, que es donde se lee la rúbrica, y sigue en V03. La fila de F02 «Se acepta un resultado sin reproducirlo» citaba «Rúbrica versionada» (V03), que verifica otra cosa; ahora la sostiene «Reproducción antes de aceptar» (V07). Las filas de F03 y F04 citaban «Datos excluidos del registro» (V04) para tres amenazas distintas: la respuesta con detalle pasó a «Respuesta mínima al origen» (V15) y la falta de rastro de la decisión a «Campos del evento de decisión» (V16); V04 queda con las credenciales y los tokens. Son nuevas las filas de F05 (imagen alterada), F06 (intento de salida sin registro), F07 (suplantación y laboratorio que se reutiliza), F02 (autoevaluación), F04 (nombre del aprendiz en el registro) y las tres de F09 (acceso, retención y corrección del registro de formación).

### Flujos sin análisis STRIDE

Ninguno. F05, F06, F07 y F08 estaban sin análisis en la versión anterior y ahora lo tienen: F05 es una publicación administrativa de la que depende todo el laboratorio, F06 es el límite hacia producción, F07 lleva la identidad del aprendiz y F08 es una lectura, no una operación administrativa: se analiza por la integridad de la rúbrica (amenaza T), porque una rúbrica alterada decide la calificación. F09 es nuevo y lleva datos personales de empleados.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Instructor → Imagen sintética verificada | Publicación de imagen | image_digest, origen | 🔒 interno | Se compara el digest con el aprobado y se verifica la ausencia de datos reales |
| F01 | Instructor → Laboratorio aislado | Repositorio de ejercicio sintético | lab_id, image_digest, goal | 🔒 interno | El instructor verifica aislamiento, origen de la imagen e inexistencia de datos reales. |
| F06 | Aislamiento de red → Laboratorio aislado | Regla de red | destino bloqueado, registro | 🔒 interno | Todo intento de salida se bloquea y se registra |
| F07 | Aprendiz → Laboratorio aislado | Entrega de cambios | lab_id, aprendiz_ref, cambios | 🔒 interno | Los cambios se aplican solo en el laboratorio y solo con una sesión del aprendiz autenticada |
| F02 | Laboratorio aislado → Evaluador de competencia | Entrega de cambios y resultado | lab_id, test_id, result, evidence_ref | 🔒 interno | El evaluador reproduce la prueba en la misma versión antes de aceptar, y no es el aprendiz evaluado. |
| F08 | Evaluador de competencia → Rúbrica versionada | Lectura de rúbrica | rubric_version, criterios | 🔒 interno | Se rechaza un resultado sin versión de rúbrica |
| F09 | Evaluador de competencia → Registro de formación | Alta y consulta del registro de formación | learner_ref, lab_id, rubric_version, resultado, evaluador_ref | 🔒 datos personales de empleados | El registro solo lo lee quien lo necesita, guarda la referencia seudónima, se purga al vencer su retención y toda corrección lleva motivo y segunda persona. |
| F03 | Laboratorio aislado → Instructor | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Laboratorio aislado → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, subject_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios; el aprendiz aparece solo con su referencia seudónima):

```json
{"lab_id": "L-01", "image_digest": "sha256:<redacted>", "goal": "hardening", "test_id": "T-01", "result": "pass", "evidence_ref": "EV-01", "learner_ref": "u-3f9a1c", "rubric_version": "r1"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos (8 horas del laboratorio, 365 días de retención, tope de 730) son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Red aislada del laboratorio | `aislada` | Laboratorio aislado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7: monitorear y controlar las comunicaciones en las interfaces externas gestionadas del sistema y en las internas clave, y conectarse a redes externas solo por interfaces gestionadas. Cobertura parcial: habla de protección de límites en general; aplicarlo a un laboratorio de práctica sin ruta a producción es la lectura del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-50 Rev. 1](https://csrc.nist.gov/pubs/sp/800/50/r1/final) · Un cyber range es un entorno seguro («sandbox») donde se ofrece formación práctica realista (Apéndice B, glosario), y las prácticas incluyen ejercicios de laboratorio virtual y escenarios de ataque y defensa en cyber ranges (2.7.2). Cobertura parcial: describe el entorno de práctica como seguro, no exige el aislamiento de la red ni sin ruta a producción (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Datos sintéticos | `sintéticos` | Laboratorio aislado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-3(2): aprobar, documentar y controlar el uso de datos reales en entornos de preproducción y protegerlos al mismo nivel que esos datos; la guía añade que el uso de información personal en pruebas, investigación y formación aumenta el riesgo de divulgación o uso indebido (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12(2): usar técnicas para minimizar el uso de información personal en investigación, pruebas o formación; la guía menciona la desidentificación y los datos sintéticos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Rúbrica versionada | `versionada` | Evaluador de competencia | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AT-3: dar formación por roles antes de autorizar el acceso o las funciones, y actualizar su contenido. Cobertura parcial: no habla de evaluar con una rúbrica ni de versionarla (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-50 Rev. 1](https://csrc.nist.gov/pubs/sp/800/50/r1/final) · El documento de diseño de la formación incluye los tipos de evaluación (participación, cuestionario con nota mínima, evaluación de habilidades basada en desempeño) y las medidas y métricas requeridas (3.2.1.1). Cobertura parcial: pide definir el tipo de evaluación, no versionar el criterio (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-181 Rev. 1](https://csrc.nist.gov/pubs/sp/800/181/r1/final) · Los Competencies («competencias») se definen con un nombre, una descripción, un método de evaluación y un grupo de enunciados de tareas, conocimientos y habilidades (3.3), y una habilidad es la capacidad de ejecutar una acción observable (2.3). Cobertura parcial: respalda que el criterio se escriba de forma observable; versionarlo es criterio del patrón (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros de auditoría establecen qué evento ocurrió, cuándo, dónde, su origen, su resultado y la identidad de las personas, sujetos u objetos asociados. Cobertura parcial: dice qué debe contener un registro, no qué excluir (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Imagen verificada por digest | `digest aprobado` | Imagen sintética verificada | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7: emplear herramientas de verificación de integridad para detectar cambios no autorizados en el software, el firmware y la información. Cobertura parcial: habla de integridad en general; comparar el digest de la imagen con el aprobado es la aplicación del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Intentos de salida registrados | `registrados` | Aislamiento de red | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7: monitorear y controlar las comunicaciones en las interfaces gestionadas. Cobertura parcial: pide monitorear, no fija registrar cada intento bloqueado (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría para los tipos de evento definidos, con el contenido que fija AU-3. Cobertura parcial: qué eventos se auditan es decisión de la organización; registrar el intento de salida es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Reproducción antes de aceptar | `obligatoria` | Evaluador de competencia | [NIST SP 800-50 Rev. 1](https://csrc.nist.gov/pubs/sp/800/50/r1/final) · Entre los métodos para conocer las habilidades existentes figura conducir evaluaciones basadas en desempeño para evaluar y validar capacidades (3.1.2.4). Cobertura parcial: pide evaluar el desempeño, no repetir la prueba antes de aceptar el resultado (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Evaluación independiente | `evaluador distinto del aprendiz` | Evaluador de competencia | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: identificar y documentar las funciones que se separan y definir las autorizaciones de acceso que sostengan esa separación; la guía habla de dividir las funciones entre personas distintas para reducir el abuso. Cobertura parcial: trata de las funciones del sistema, no de calificar un ejercicio (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Aprendiz autenticado | `obligatoria` | Laboratorio aislado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-2: identificar y autenticar de forma única a los usuarios de la organización y asociar esa identificación con los procesos que actúan en su nombre. Cobertura parcial: el control es sobre los sistemas de la organización; usar una cuenta nominal en el laboratorio es la aplicación del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Referencia seudónima del aprendiz | `seudónimo` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12(1): limitar la información personal que se procesa durante su ciclo de vida a los elementos definidos; la guía dice que limitarla cuando no se necesita para fines operativos reduce el riesgo de privacidad. Cobertura parcial: no habla de seudonimización ni de registros de formación (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Destrucción del laboratorio al terminar | `al terminar o a las 8 horas` | Laboratorio aislado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12(3): usar técnicas para eliminar, destruir o borrar la información al terminar su retención; la guía recomienda eliminar la información que ya no se necesita. Cobertura parcial: habla de información tras su retención, no de entornos efímeros; las 8 horas son del laboratorio (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Registro de formación con acceso mínimo | `mínimo privilegio` | Registro de formación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AT-4: documentar y monitorear las actividades de formación y conservar los registros individuales de formación. Cobertura parcial: no dice quién puede leerlos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el mínimo privilegio, permitiendo solo los accesos autorizados necesarios para las tareas asignadas. Cobertura parcial: principio general; aplicarlo al registro de formación es la lectura del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-50 Rev. 1](https://csrc.nist.gov/pubs/sp/800/50/r1/final) · Los datos de empleados pueden tener una sensibilidad mayor por el contexto: los registros de formación suelen formar parte de los registros de empleo o de contrato y pueden vincularse con evaluaciones de desempeño o tener consecuencias si no se cumple una formación obligatoria; quienes administran la formación deben identificar y gestionar los riesgos de seguridad y privacidad de procesar esos datos (2.4.1) (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
| Retención del registro de formación | `365 días` | Registro de formación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AT-4: conservar los registros individuales de formación durante el período que defina la organización. Cobertura parcial: el período lo fija la organización; los 365 días son del laboratorio (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12: gestionar y conservar la información según las leyes, directivas, regulaciones, políticas, normas y requisitos operativos aplicables (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
| Calificación corregida con segunda revisión | `motivo y segunda persona` | Registro de formación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AT-4: documentar y monitorear las actividades de formación. Cobertura parcial: no habla de correcciones de calificaciones (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V14 |
| Respuesta mínima al origen | `correlation_id, decisión y reason_code` | Laboratorio aislado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para corregir sin revelar información que se pueda explotar, y revelarlos solo a quien se defina. Cobertura parcial: no habla de laboratorios; el canal de respuesta mínimo es decisión de diseño (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V15 |
| Campos del evento de decisión | `ocho campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué evento ocurrió, cuándo, dónde, su origen, su resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría para los tipos de evento definidos, con el contenido que fija AU-3. Cobertura parcial: qué decisiones se auditan y los ocho campos son criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V16 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; no se leyó la página de csrc.nist.gov de SP 800-53. De las otras dos publicaciones, la página de csrc.nist.gov solo trae el resumen y la ficha; el texto se leyó en el PDF que cada página enlaza, alojado en nvlpubs.nist.gov. Ese host no figura en `sources.json` (registra el prefijo `https://csrc.nist.gov/`), así que cada cláusula dice dónde se leyó y los enlaces apuntan a csrc.nist.gov. Se leyeron: NIST SP 800-50 Rev. 1 (septiembre de 2024; secciones 2.4.1, 2.7.2, 3.1.2.4 y 3.2.1.1 y el glosario del Apéndice B) y NIST SP 800-181 Rev. 1 (noviembre de 2020; secciones 2.3 y 3.3). El Reglamento General de Protección de Datos (EUR-Lex) no se pudo leer desde el entorno de redacción (la página devolvió contenido vacío), por eso el patrón no lo cita: la minimización y la retención de datos personales de empleados se sostienen con NIST SI-12 y sus mejoras, y la base legal queda para el responsable de privacidad.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Red aislada del laboratorio | **Parcial.** SC-7 pide controlar las comunicaciones en los límites del sistema; SP 800-50 Rev. 1 (2.7.2 y glosario) describe el cyber range como un entorno seguro («sandbox») para la práctica. Ninguna dice que el laboratorio no tenga ruta a producción; es el criterio del patrón |
| Datos sintéticos | SA-3(2) trata el uso de datos reales en preproducción y su guía incluye la formación; SI-12(2) pide minimizar la información personal en formación y menciona los datos sintéticos. Respalda el valor. Qué es «dato real» y cómo se detecta es de la organización |
| Rúbrica versionada | **Hipótesis.** AT-3 y SP 800-50 Rev. 1 (3.2.1.1) piden formación por roles y definir cómo se evalúa; SP 800-181 Rev. 1 (3.3) describe cada competencia con un método de evaluación. Ninguna pide versionar la rúbrica ni comparar cohortes |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe contener un registro, no qué excluir |
| Imagen verificada por digest | **Hipótesis.** SI-7 pide verificar la integridad de software e información; comparar el digest de una imagen con el aprobado es la aplicación del patrón |
| Intentos de salida registrados | **Hipótesis.** SC-7 pide monitorear y AU-12 generar registros de los eventos que la organización defina; registrar cada salida bloqueada es criterio del patrón |
| Reproducción antes de aceptar | **Hipótesis.** SP 800-50 Rev. 1 (3.1.2.4) menciona las evaluaciones basadas en desempeño; ninguna fuente leída pide repetir la prueba antes de aceptar un resultado |
| Evaluación independiente | **Hipótesis.** AC-5 trata de separar funciones entre personas en un sistema, no de calificar ejercicios; que el evaluador no sea el aprendiz es criterio |
| Aprendiz autenticado | **Parcial.** IA-2 pide identificar y autenticar de forma única a los usuarios de la organización; el control es sobre los sistemas, no sobre un laboratorio de formación |
| Referencia seudónima del aprendiz | **Hipótesis.** SI-12(1) pide limitar la información personal a los elementos necesarios; no habla de seudónimos ni de registros de formación |
| Destrucción del laboratorio al terminar | **Hipótesis (valor).** SI-12(3) trata de eliminar la información al vencer su retención; no habla de entornos efímeros. Las 8 horas son del laboratorio |
| Registro de formación con acceso mínimo | AT-4 pide documentar y conservar los registros de formación, AC-6 el mínimo privilegio, y SP 800-50 Rev. 1 (2.4.1) advierte que los registros de formación pueden vincularse con evaluaciones de desempeño o tener consecuencias. Respalda el principio; qué roles leen es decisión de la organización |
| Retención del registro de formación | **Hipótesis (valor).** AT-4 deja el período a la organización y SI-12 remite a las leyes y requisitos aplicables; los 365 días y el tope de 730 son del laboratorio |
| Calificación corregida con segunda revisión | **Hipótesis.** AT-4 pide documentar la formación; ninguna fuente leída dice cómo se corrige una calificación |
| Respuesta mínima al origen | **Hipótesis.** SI-11 pide mensajes de error sin información explotable, pero no habla de laboratorios; el canal de respuesta es decisión de diseño |
| Campos del evento de decisión | **Hipótesis (valor).** AU-3 y AU-12 dicen qué debe contener un registro y que se genere; los ocho campos y qué decisiones auditar son criterio del patrón |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Red aislada del laboratorio | `aislada` | el laboratorio no tiene conectividad hacia producción ni hacia datos reales | Un ejercicio alcanza sistemas reales. | El aislamiento total impide practicar integraciones reales. | V01 |
| Datos sintéticos | `sintéticos` | el laboratorio solo contiene datos generados | Datos reales de personas o de clientes quedan en manos de todos los asistentes. | Los datos sintéticos pueden ser menos realistas. | V02 |
| Rúbrica versionada | `versionada` | la rúbrica tiene versión y la evaluación se reproduce con ella | Evaluaciones inconsistentes y no comparables. | Cambiar la rúbrica a menudo impide comparar cohortes. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Imagen verificada por digest | `digest aprobado` | el laboratorio solo se arma con la imagen cuyo digest coincide con el aprobado | Una imagen alterada o ajena llega al laboratorio y puede traer datos reales o una puerta trasera. | Cada actualización de la imagen exige una aprobación nueva del digest. | V05 |
| Intentos de salida registrados | `registrados` | cada intento de salida bloqueado deja un evento con destino y decisión | Un aprendiz o una imagen que intenta salir no deja rastro y el aislamiento no se puede auditar. | Un laboratorio con mucho tráfico bloqueado genera ruido; se compensa agrupando por destino. | V06 |
| Reproducción antes de aceptar | `obligatoria` | un resultado se acepta solo si el evaluador lo reproduce en la misma versión del laboratorio | Se aprueba un resultado que el aprendiz no obtuvo o que depende de un estado que no se puede repetir. | Reproducir cada prueba aumenta el tiempo de evaluación. | V07 |
| Evaluación independiente | `evaluador distinto del aprendiz` | quien califica un ejercicio es una persona distinta de quien lo hizo | El aprendiz aprueba su propio ejercicio y la calificación pierde valor como evidencia de competencia. | En equipos chicos faltan evaluadores; se compensa con evaluación cruzada entre pares. | V08 |
| Aprendiz autenticado | `obligatoria` | cada aprendiz entra al laboratorio con una cuenta propia y la entrega queda atada a ella | Otra persona entrega cambios en nombre del aprendiz o no se sabe quién hizo qué. | Una cuenta por aprendiz exige alta y baja en cada cohorte. | V09 |
| Referencia seudónima del aprendiz | `seudónimo` | el registro y los eventos identifican al aprendiz con una referencia seudónima; la tabla de equivalencias la guarda otro responsable | Cualquiera que lea el registro asocia cada resultado con una persona concreta. | Investigar un incidente exige pedir la equivalencia al responsable de la tabla. | V10 |
| Destrucción del laboratorio al terminar | `al terminar o a las 8 horas` | el laboratorio se destruye al terminar el ejercicio o, como máximo, a las 8 horas de abierto | Un laboratorio reutilizado conserva cambios, credenciales y datos de la cohorte anterior. | Un plazo corto corta el ejercicio de quien no termina. | V11 |
| Registro de formación con acceso mínimo | `mínimo privilegio` | solo el evaluador y el responsable de formación leen las calificaciones de un empleado | Compañeros o jefes sin necesidad leen calificaciones y las usan en una evaluación de desempeño. | Un acceso muy cerrado dificulta que el empleado consulte su propio historial; se resuelve con una vista propia. | V12 |
| Retención del registro de formación | `365 días` | el registro se purga al vencer la retención definida; el máximo del laboratorio es de 730 días | Los datos de formación de un empleado se conservan sin límite y sin base. | Una retención corta impide demostrar la formación en una auditoría posterior. | V13 |
| Calificación corregida con segunda revisión | `motivo y segunda persona` | toda corrección de una calificación lleva motivo y la aprueba una persona distinta del evaluador | Una calificación se cambia en silencio, a pedido o por presión, y el registro deja de ser evidencia. | Cada corrección exige a una segunda persona y demora el cierre de las evaluaciones discutidas. | V14 |
| Respuesta mínima al origen | `correlation_id, decisión y reason_code` | la respuesta trae solo el identificador de correlación, la decisión y el código de motivo | La respuesta describe qué comprobación falló y enseña a esquivarla. | El aprendiz recibe menos pistas; el detalle está en el registro. | V15 |
| Campos del evento de decisión | `ocho campos` | cada decisión deja sello de tiempo, correlación, sujeto, decisión, motivo, versión de política, operación y objeto | No se puede reconstruir quién decidió qué ni por qué. | Más campos aumentan el volumen y el riesgo de guardar datos de más. | V16 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Laboratorio aislado | [Parámetros del componente](config.yaml) | [Red aislada del laboratorio](Validacion.md#v01)<br>[Datos sintéticos](Validacion.md#v02)<br>[Aprendiz autenticado](Validacion.md#v09)<br>[Destrucción del laboratorio al terminar](Validacion.md#v11)<br>[Respuesta mínima al origen](Validacion.md#v15) |
| Evaluador de competencia | [Parámetros del componente](config.yaml) | [Rúbrica versionada](Validacion.md#v03)<br>[Reproducción antes de aceptar](Validacion.md#v07)<br>[Evaluación independiente](Validacion.md#v08) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Referencia seudónima del aprendiz](Validacion.md#v10)<br>[Campos del evento de decisión](Validacion.md#v16) |
| Imagen sintética verificada | [Parámetros del componente](config.yaml) | [Imagen verificada por digest](Validacion.md#v05) |
| Aislamiento de red | [Parámetros del componente](config.yaml) | [Intentos de salida registrados](Validacion.md#v06) |
| Registro de formación | [Parámetros del componente](config.yaml) | [Registro de formación con acceso mínimo](Validacion.md#v12)<br>[Retención del registro de formación](Validacion.md#v13)<br>[Calificación corregida con segunda revisión](Validacion.md#v14) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_laboratorio_simulado.py`](pruebas/test_laboratorio_simulado.py) | Criterio de V01 a V16 contra un laboratorio y evaluador simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), y contra variantes defectuosas de `config.yaml`. Los laboratorios, aprendices y registros son diccionarios en memoria con nombres sintéticos; no hay correo, mensajería, máquinas, red ni personas reales. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1
```

## Operación y escenarios de fallo

- Aprendiz rompe el laboratorio: se destruye y se reconstruye desde la imagen verificada; no se repara.
- Imagen desactualizada: se publica una nueva con su digest aprobado; no se arma con un digest no publicado.
- Evaluación discutida: corrección con motivo y segunda persona (V14); la calificación original queda en el registro.
- Intento de salida bloqueado: se registra; si es repetido, el instructor revisa la imagen y el ejercicio antes de continuar.
- Laboratorio abierto más allá del plazo: se destruye aunque el aprendiz no haya terminado; el ejercicio se retoma en uno nuevo.
- Evaluador no disponible: otra persona califica; el aprendiz nunca lo hace.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; NIST SP 800-50 Rev. 1 y SP 800-181 Rev. 1 con el PDF que enlazan sus páginas de csrc.nist.gov, alojado en nvlpubs.nist.gov (host no registrado en `sources.json`; ver «Qué respalda cada cita y qué falta»). El RGPD no se pudo leer y no se cita. CIS Controls v8.1, la referencia de `contrato.json`, solo tiene página pública sin el texto de los safeguards. OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** el plazo de 8 horas del laboratorio, los 365 días de retención, el tope de 730 días de retención, el tope de 24 horas de plazo del laboratorio que exige la prueba V11 (`MAX_PLAZO_H`) y todos los valores de `config.yaml` son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo y no toca ninguna máquina ni a ninguna persona.
- **Contenido de los ejercicios:** el patrón no define qué se practica ni la rúbrica; usa «rúbrica versionada» como contenedor. Una rúbrica mal hecha mide mal aunque esté versionada.
- **Qué prueba el aislamiento:** el simulador solo comprueba que la configuración lo active; que la red real del laboratorio no tenga ruta a producción (por ejemplo por un recurso compartido o una credencial reutilizada) se verifica con la regla de red real (V01 y V06).
- **Digest e integridad del contenido:** comparar el digest garantiza que la imagen es la aprobada, no que la imagen aprobada esté libre de defectos o de datos reales; eso lo cubre la revisión previa a la aprobación.
- **Datos personales de empleados:** las calificaciones y su relación con una persona son datos personales y pueden afectar a su evaluación laboral (SP 800-50 Rev. 1, 2.4.1). El patrón usa seudónimos, acceso mínimo y retención limitada, pero quién guarda la tabla de equivalencias, la base legal y los derechos de las personas quedan para el responsable de privacidad y no se modelan.
- **Dependencia de otros dominios:** la identidad real de los aprendices y evaluadores (dominio 04), la clasificación y protección de los datos de formación (dominio 08) y la línea base de sistema operativo que se practica (dominio 05) no se modelan aquí.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`; `contrato.json` conserva su fuente (CIS Controls v8.1) sin cláusulas leídas.
- **OSA:** SP-014 se leyó; ver «Estándares y fundamentos técnicos».
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Preparar la imagen del laboratorio, con datos sintéticos, y aprobar su digest.
2. Versionar la rúbrica y definir quién evalúa, distinto del aprendiz.
3. Verificar el aislamiento de la red y que cada intento de salida deje un evento.
4. Definir la cuenta de laboratorio por aprendiz, el plazo del laboratorio y su destrucción.
5. Definir la referencia seudónima, quién guarda la equivalencia, quién lee el registro de formación y cuánto se conserva.
6. Definir la respuesta al instructor y los ocho campos del evento, sin credenciales ni tokens.
7. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-7, AT-3, AT-4, SA-3(2), SI-12, SI-12(1), SI-12(2), SI-12(3), SI-7, AC-5, AC-6, IA-2, AU-3, AU-12 y SI-11. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov no se leyó. AT-3(3) (ejercicios prácticos) se leyó y respalda el tema del patrón, pero no se cita en ningún parámetro porque no sostiene ningún valor.
- [NIST SP 800-50 Rev. 1](https://csrc.nist.gov/pubs/sp/800/50/r1/final): Building a Cybersecurity and Privacy Learning Program (septiembre de 2024). La página de csrc.nist.gov se leyó (resumen); el texto de las secciones 2.4.1, 2.7.2, 3.1.2.4 y 3.2.1.1 y el glosario (Apéndice B) se leyó en el PDF que enlaza, alojado en nvlpubs.nist.gov; las demás secciones no se leyeron completas.
- [NIST SP 800-181 Rev. 1](https://csrc.nist.gov/pubs/sp/800/181/r1/final): Workforce Framework for Cybersecurity, NICE Framework (noviembre de 2020). La página de csrc.nist.gov se leyó (resumen); el texto de las secciones 2.3 y 3.3 se leyó en el PDF que enlaza, alojado en nvlpubs.nist.gov. Los enunciados de tareas, conocimientos y habilidades actuales viven en el centro de recursos NICE, que no se leyó.
- [OSA SP-014 Awareness and Training Pattern](../../../../osa/patterns/sp-014.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-014/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta local. Correspondencia: AT-03 (formación por roles, control crítico de OSA) y AT-04 (registros de formación) con «Rúbrica versionada» (V03), «Registro de formación con acceso mínimo» (V12) y «Retención del registro de formación» (V13). OSA es un patrón de programa de concientización y formación, no de laboratorios técnicos: no trae SC-7, SA-3(2), SI-12 ni AC-5, de modo que el aislamiento, los datos sintéticos, la destrucción del laboratorio y la evaluación independiente no tienen contraparte en OSA. Sí tiene amenazas que este patrón no modela (T-AT-001, ingeniería social y suplantación; T-AT-009, continuidad por personal sin formación); pertenecen a los patrones de concientización.
- Los demás valores (plazo del laboratorio, retención, campos del evento) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las páginas de csrc.nist.gov de SP 800-50 y 800-181 (resumen) y el catálogo OSCAL local. Current/Target/GAP corporativos no establecidos.

