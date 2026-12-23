# Verificación de modelo antes de carga

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Un modelo descargado solo se carga si su origen, firma, digest y formato fueron verificados y se evalúa en un entorno acotado.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-23, citas de NIST SP 800-53 (catálogo OSCAL 5.2.0), OWASP Top 10 para LLM 2025 (LLM03 y LLM04), SLSA v1.0 (verificación de artefactos) y las hojas de Logging y Error Handling de OWASP leídas contra su texto por un agente (ola 3, tanda 2); sin revisión humana ni revisión independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Orígenes permitidos, digest aprobado de antemano, firma del publicador, formato verificado por contenido, análisis en un sandbox sin red ni secretos, carga por digest verificado, red restringida en el runtime y registro de decisiones |
| Fuera de alcance | Evaluación de calidad y de comportamiento del modelo, seguridad de los datos de entrenamiento y modelos ya cargados |

## Aplicabilidad

**Úsalo cuando:** se descargan modelos de repositorios públicos o de terceros y se cargan directamente en producción.

**No lo uses (o adáptalo) cuando:** los modelos se entrenan y almacenan completamente dentro de la organización con controles equivalentes.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un equipo descarga un modelo popular de un repositorio público y lo carga. El archivo usa un formato que ejecuta código al deserializarse, y contiene una puerta trasera que envía los datos de entrada a un servidor externo. Nadie comparó el digest con el publicado ni limitó la red del entorno.

**La idea.** El verificador descarga el artefacto de un origen permitido y comprueba su digest y formato (rechazando los que ejecutan código al cargar). El modelo se prueba en un entorno sin red hacia el exterior antes de promoverse; el runtime solo carga artefactos identificados y aprobados.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se descarga el modelo con su firma**

El registro entrega el modelo con hash y firma del publicador.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph REG["Registro de modelos<br/>&nbsp;"]
  A["👤 Registro de modelos<br/>origen del artefacto"]
  FIR[("✍️ Firma y hash del modelo")]
 end
 subgraph VER["Verificador y sandbox<br/>&nbsp;"]
  B["🛡 Verificador y sandbox<br/>origen, firma, digest y formato"]
 end
 A -->|"F05 · descargar con hash y firma"| FIR
 A -->|"F01 · descarga del artefacto"| B
 B -->|"F03 · resultado"| A
 style REG fill:#f5f5f4,stroke:#78716c,stroke-width:1.5px,color:#1f2937
 style VER fill:#f0fdfa,stroke:#0d9488,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Registro de modelos → Firma y hash del modelo | Descarga | modelo, sha256, firma | 🔒 interno | Se verifica el publicador y el hash |
| F01 | Registro de modelos → Verificador y sandbox | Descarga autenticada de artefacto | model_id, version, digest, format, license_ref | 🔒 interno | El verificador comprueba origen, firma, digest y formato, y evalúa riesgos antes de cargar. |
| F03 | Verificador y sandbox → Registro de modelos | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se verifica antes de cargarlo**

El verificador comprueba firma y hash, exige un formato sin ejecución de código y lo analiza en un sandbox.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph VER["Verificador y sandbox<br/>&nbsp;"]
  B["🛡 Verificador y sandbox<br/>origen, firma, digest y formato"]
  FMT[/"📄 Formato seguro<br/>safetensors, sin código"/]
  SBX{{"🧪 Sandbox de análisis"}}
 end
 B -->|"F06 · validar formato sin código"| FMT
 B -->|"F07 · probar en aislamiento"| SBX
 style VER fill:#f0fdfa,stroke:#0d9488,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Verificador y sandbox → Formato seguro | Análisis de formato | extensión, contenido | 🔒 interno | Se rechaza pickle y formatos ejecutables |
| F07 | Verificador y sandbox → Sandbox de análisis | Ejecución en sandbox | modelo, entradas de prueba | 🔒 interno | El sandbox no tiene red ni secretos |

**3. Solo se carga lo verificado**

El runtime carga únicamente modelos aprobados y su procedencia queda registrada.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph VER["Verificador y sandbox<br/>&nbsp;"]
  B["🛡 Verificador y sandbox<br/>origen, firma, digest y formato"]
 end
 subgraph RUN["Runtime de inferencia<br/>&nbsp;"]
  C[("⚙️ Runtime de inferencia<br/>solo artefacto aprobado")]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · promoción del artefacto"| C
 B -.->|"F04 · decisión y correlación"| L
 style VER fill:#f0fdfa,stroke:#0d9488,stroke-width:1.5px,color:#1f2937
 style RUN fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Verificador y sandbox → Runtime de inferencia | Promoción de artefacto identificado | model_ref, verified_digest, approval_ref | 🔒 interno | El runtime carga solo el artefacto permitido en un entorno acotado; un formato seguro no garantiza un modelo benigno. |
| F04 | Verificador y sandbox → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟫 Terceros · 🧪 Aislado / recuperación · 🟩 Aplicación. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F07 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Registro de modelos<br/>origen del artefacto
 participant n_FIR as ✍️ Firma y hash del modelo
 participant n_B as 🛡 Verificador y sandbox<br/>origen, firma, digest y formato
 participant n_FMT as 📄 Formato seguro<br/>safetensors, sin código
 participant n_SBX as 🧪 Sandbox de análisis
 participant n_C as ⚙️ Runtime de inferencia<br/>solo artefacto aprobado
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se descarga el modelo con su firma
 n_A->>n_FIR: F05 · descargar con hash y firma
 n_A->>n_B: F01 · descarga del artefacto
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_SBX: 2. Se verifica antes de cargarlo
 n_B->>n_FMT: F06 · validar formato sin código
 n_B->>n_SBX: F07 · probar en aislamiento
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Solo se carga lo verificado
 n_B->>n_C: F02 · promoción del artefacto
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una petición

Un equipo quiere cargar `modelo-a`, publicado en un registro de terceros. El verificador comprueba que el origen esté en la lista, exige la firma de una identidad de publicador fijada de antemano y recalcula el digest del archivo descargado para compararlo con el que se registró al aprobar el modelo, no con el que publica el origen. Identifica el formato por el contenido del archivo y rechaza lo que ejecuta código al cargarse, sea cual sea su extensión. El análisis corre en un sandbox sin red ni secretos. Si todo pasa, la promoción entrega al runtime el digest verificado; el runtime carga solo un artefacto con ese digest y no tiene salida a la red. A quien entregó el modelo solo le llega un rechazo con el `correlation_id`; el motivo y los ocho campos del evento quedan en el registro, sin credenciales ni tokens. Los controles de cada etapa:

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Elegir el origen"]
  direction TB
  sp1[" "]:::sep
  c1_1["Orígenes permitidos explícitos"]:::ctl
  c1_2["Firma del publicador verificada"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Comprobar el artefacto"]
  direction TB
  sp2[" "]:::sep
  c2_1["Digest aprobado registrado"]:::ctl
  c2_2["Formato verificado por contenido"]:::ctl
  c2_3["Deserialización insegura denegada"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3
 end
 subgraph S3["3 · Analizar en aislamiento"]
  direction TB
  sp3[" "]:::sep
  c3_1["Sandbox sin red ni secretos"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Cargar lo verificado"]
  direction TB
  sp4[" "]:::sep
  c4_1["Carga por digest verificado"]:::ctl
  c4_2["Red restringida"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["El modelo descargado no coincide con el aprobado"]:::amen
  g1_2["Un formato ejecuta código al deserializarse"]:::amen
  g1_3["El modelo envía datos de entrada al exterior"]:::amen
  g1_4["Se carga un modelo de un origen no aprobado"]:::amen
  g1_5["Un publicador suplantado entrega un modelo firmado"]:::amen
  g1_6["El análisis exfiltra datos o secretos"]:::amen
  g1_7["Extensión de formato seguro con contenido que ejecuta código"]:::amen
  g1_8["El artefacto cambia entre la verificación y la carga"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP LLM03 y LLM04, SLSA y hojas de OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["OWASP Top 10 para LLM · LLM03 Supply Chain"]:::fund
  g2_2["OWASP Top 10 para LLM · LLM04 Data and Model Poisoning"]:::fund
  g2_3["SLSA v1.0 · verificación de artefactos"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · SR-3"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · SI-7"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · SI-10"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · CM-7"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · SC-7"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · CM-14"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Elegir el origen** — _¿De dónde viene y quién lo publicó?_<br>Si falla: un modelo suplantado o de un origen no previsto entra al proceso.
- **2 · Comprobar el artefacto** — _¿Es el aprobado y su formato es solo de datos?_<br>Si falla: se acepta un artefacto alterado o con código dentro.
- **3 · Analizar en aislamiento** — _¿Qué puede hacer el análisis?_<br>Si falla: el artefacto malicioso exfiltra datos o roba secretos del verificador.
- **4 · Cargar lo verificado** — _¿El runtime carga exactamente lo verificado y sin salida?_<br>Si falla: se carga otro artefacto o el modelo sale a la red.
- **5 · Responder y registrar** — _¿Qué se dice a quien entrega y qué queda escrito?_<br>Si falla: se aprenden las comprobaciones y no hay trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Elegir el origen | Orígenes permitidos explícitos | [Validacion.md#v05](Validacion.md#v05) |
|  | Firma del publicador verificada | [Validacion.md#v06](Validacion.md#v06) |
| 2 · Comprobar el artefacto | Digest aprobado registrado | [Validacion.md#v01](Validacion.md#v01) |
|  | Formato verificado por contenido | [Validacion.md#v08](Validacion.md#v08) |
|  | Deserialización insegura denegada | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Analizar en aislamiento | Sandbox sin red ni secretos | [Validacion.md#v07](Validacion.md#v07) |
| 4 · Cargar lo verificado | Carga por digest verificado | [Validacion.md#v09](Validacion.md#v09) |
|  | Red restringida | [Validacion.md#v03](Validacion.md#v03) |
| 5 · Responder y registrar | Respuesta de rechazo genérica | [Validacion.md#v11](Validacion.md#v11) |
|  | Campos del evento de decisión | [Validacion.md#v10](Validacion.md#v10) |
|  | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [El modelo descargado no coincide con el aprobado](Validacion.md#v01) · [Un formato ejecuta código al deserializarse](Validacion.md#v02) · [El modelo envía datos de entrada al exterior](Validacion.md#v03) · [Se carga un modelo de un origen no aprobado](Validacion.md#v05) · [Un publicador suplantado entrega un modelo firmado](Validacion.md#v06) · [El análisis exfiltra datos o secretos](Validacion.md#v07) · [Extensión de formato seguro con contenido que ejecuta código](Validacion.md#v08) · [El artefacto cambia entre la verificación y la carga](Validacion.md#v09)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP LLM03 y LLM04, SLSA y hojas de OWASP con su texto):** [OWASP Top 10 para LLM · LLM03 Supply Chain](README.md#estándares-y-fundamentos-técnicos) · [OWASP Top 10 para LLM · LLM04 Data and Model Poisoning](README.md#estándares-y-fundamentos-técnicos) · [SLSA v1.0 · verificación de artefactos](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SR-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-14](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | S · Suplantación | Un publicador suplantado entrega un modelo firmado con su propia clave | Verificar la firma contra una identidad de publicador fijada de antemano | Firma del publicador verificada | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | El modelo descargado no coincide con el aprobado, y el origen comprometido publica un hash que coincide con lo alterado | Comparar el digest con el aprobado de antemano, registrado fuera del origen | Digest aprobado registrado | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Un formato ejecuta código al deserializarse | Rechazar formatos con deserialización insegura | Deserialización insegura denegada | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Un archivo con extensión de formato seguro contiene un formato que ejecuta código al cargarlo | Identificar el formato por su contenido y rechazar lo que no sea un formato permitido | Formato verificado por contenido | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F07 | I · Divulgación de información | El modelo analizado se conecta al exterior o lee credenciales del verificador durante el análisis | Sandbox sin red y sin secretos montados | Sandbox sin red ni secretos | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F02 | I · Divulgación de información | El modelo envía datos de entrada al exterior | Red restringida en el entorno de evaluación y de ejecución | Red restringida | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | S · Suplantación | Se carga un modelo de un origen no aprobado | Orígenes permitidos explícitos | Orígenes permitidos explícitos | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | El artefacto cambia entre la verificación y la carga | El runtime carga solo el digest verificado | Carga por digest verificado | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta de rechazo genérica | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión con los campos mínimos | Campos del evento de decisión | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) por flujo.** Cinco flujos llevan análisis STRIDE y dos se declaran «sin análisis» con su razón (campo `sin_stride` de `arquitectura.json`). F01 cruza de la zona del registro de terceros, no confiable, al verificador, y allí se analizan la suplantación del publicador (V06), el digest (V01) y los formatos que ejecutan código (V02 y V08). F07 no cruza una zona (el verificador y el sandbox están en la zona del verificador), pero se analiza porque ahí corre un artefacto no confiable. F02 promueve el artefacto al runtime; F03 devuelve la respuesta al origen; F04 lleva datos al registro. F05 (el registro entrega su firma y su hash) ocurre dentro de la zona del registro y F06 (validación de formato) dentro del verificador, sin identidad ni secretos que cruzar: sus amenazas se analizan en F01. Riesgo residual de esas dos declaraciones: si en una implementación real F05 o F06 se separaran en componentes con otra identidad, habría que volver a analizarlos.

**Filas que comparten parámetro.** «Firma del publicador verificada» (V06) y «Formato verificado por contenido» (V08) respaldan ahora filas de F01 (antes de F05 y F06). «Orígenes permitidos explícitos» (V05) respalda ahora F02 S; antes la fila de F01 T y la de F02 S apuntaban a V01. F01 T pasa a «Digest aprobado registrado» (V01). «Respuesta de rechazo genérica» (V11) respalda F03 I; antes lo hacía «Datos excluidos del registro», que ahora solo respalda la fila I de F04. «Campos del evento de decisión» (V10) respalda F04 R.

### Flujos sin análisis STRIDE

| Flujo | Razón declarada en `arquitectura.json` | Riesgo residual |
|---|---|---|
| F05 · descargar con hash y firma | El flujo ocurre dentro de la zona del registro de terceros, que ya es no confiable: el registro entrega su propia firma y su propio hash, sin secretos ni credenciales del verificador. La identidad que declara el publicador solo se puede comprobar al cruzar al verificador, así que la suplantación del publicador se analiza en F01 (V06). | Si en una implementación real la firma y el hash se entregaran por un canal distinto del artefacto, hay que volver a analizar el flujo; hoy el registro es una sola zona no confiable |
| F06 · validar formato sin código | El flujo ocurre dentro del verificador, entre dos componentes de la misma zona, sobre el artefacto que ya cruzó en F01; no lleva identidad, secretos ni datos sensibles y no es administrativo. La amenaza de un formato disfrazado se analiza en F01 (V08). | La comprobación del formato solo vale lo que valga el lector de formatos; el patrón no parametriza qué formatos acepta |

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Registro de modelos → Firma y hash del modelo | Descarga | modelo, sha256, firma | 🔒 interno | Se verifica el publicador y el hash |
| F01 | Registro de modelos → Verificador y sandbox | Descarga autenticada de artefacto | model_id, version, digest, format, license_ref | 🔒 interno | El verificador comprueba origen, firma, digest y formato, y evalúa riesgos antes de cargar. |
| F06 | Verificador y sandbox → Formato seguro | Análisis de formato | extensión, contenido | 🔒 interno | Se rechaza pickle y formatos ejecutables |
| F07 | Verificador y sandbox → Sandbox de análisis | Ejecución en sandbox | modelo, entradas de prueba | 🔒 interno | El sandbox no tiene red ni secretos |
| F02 | Verificador y sandbox → Runtime de inferencia | Promoción de artefacto identificado | model_ref, verified_digest, approval_ref | 🔒 interno | El runtime carga solo el artefacto permitido en un entorno acotado; un formato seguro no garantiza un modelo benigno. |
| F03 | Verificador y sandbox → Registro de modelos | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Verificador y sandbox → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"model_id": "m-01", "version": "1.0", "digest": "sha256:<redacted>", "format": "safetensors", "license_ref": "lic-01", "approval_ref": "AP-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Orígenes permitidos explícitos | `lista explícita` | Verificador y sandbox | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-3: establecer procesos para identificar y atender debilidades de la cadena de suministro y emplear los controles que protejan contra sus riesgos. Cobertura parcial: no habla de modelos de IA; la lista de orígenes es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7: emplear herramientas de verificación de integridad para detectar cambios no autorizados en el software, el firmware y la información que defina la organización, y tomar las acciones definidas cuando se detecten. Cobertura parcial: no nombra orígenes (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Top 10 para LLM 2025 · LLM03](https://genai.owasp.org/llmrisk/llm032025-supply-chain/) · usar solo modelos de fuentes verificables y usar comprobaciones de integridad de terceros con firmas y hashes de archivo para compensar la falta de procedencia sólida de los modelos publicados (contrastada con el texto de la entrada leído el 2026-12-23); [SLSA v1.0 · verificación de artefactos](https://slsa.dev/spec/v1.0/verifying-artifacts) · la verificación del consumidor cubre el compromiso del registro y del paquete en tránsito. SLSA no cubre que se engañe al consumidor para usar un paquete no previsto, como el typosquatting. Cobertura parcial: habla de artefactos con procedencia SLSA, que los modelos publicados no suelen traer; la lista explícita del patrón es la defensa contra el nombre parecido (contrastada con la página leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Deserialización insegura denegada | `denegar` | Verificador y sandbox | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-10: comprobar la validez de las entradas de información que defina la organización. Cobertura parcial: no habla de formatos de modelo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-7: configurar el sistema para que provea solo las capacidades esenciales definidas y prohibir o restringir las funciones, puertos, protocolos, software y servicios definidos. Cobertura parcial: no nombra la deserialización (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Top 10 para LLM 2025 · LLM04](https://genai.owasp.org/llmrisk/llm042025-data-and-model-poisoning/) · los modelos distribuidos por repositorios compartidos pueden llevar malware con técnicas como el pickle malicioso, que ejecuta código dañino al cargar el modelo (contrastada con el texto de la entrada leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Red restringida | `sin salida externa` | Runtime de inferencia | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7: monitorear y controlar las comunicaciones en las interfaces externas gestionadas del sistema y en las internas clave, y conectarse a redes externas solo mediante interfaces gestionadas. Cobertura parcial: no habla de modelos; restringir la salida del runtime es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Top 10 para LLM 2025 · LLM04](https://genai.owasp.org/llmrisk/llm042025-data-and-model-poisoning/) · implementar sandboxing estricto para limitar la exposición del modelo a fuentes de datos no verificadas. Cobertura parcial: habla de datos de entrada, no de la salida del modelo hacia el exterior (contrastada con el texto de la entrada leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros de auditoría deben permitir establecer qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad asociada. Cobertura parcial: no dice qué excluir; la exclusión sale de la hoja de Logging (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · por lo general no deberían registrarse directamente los tokens de acceso, los valores de identificación de sesión, las contraseñas ni las claves y otros secretos primarios, sino eliminarse, enmascararse, aplicarles hash o cifrarse. Cobertura parcial: no habla de verificadores de modelos; uso de la hoja sujeto a ADR-009 (contrastada con la hoja leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Digest aprobado registrado | `digest fijado antes de la descarga, fuera del origen` | Verificador y sandbox | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7: emplear herramientas de verificación de integridad para detectar cambios no autorizados en el software, el firmware y la información que defina la organización, y tomar las acciones definidas cuando se detecten. Cobertura parcial: no dice dónde se guarda el digest esperado; que esté fuera del origen es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Top 10 para LLM 2025 · LLM03](https://genai.owasp.org/llmrisk/llm032025-supply-chain/) · usar comprobaciones de integridad de terceros con firmas y hashes de archivo para compensar la falta de procedencia sólida de los modelos publicados (contrastada con el texto de la entrada leído el 2026-12-23); [SLSA v1.0 · verificación de artefactos](https://slsa.dev/spec/v1.0/verifying-artifacts) · comparar la procedencia con valores esperados que el consumidor conoce de antemano (la comparación debería cubrir al menos el constructor, el repositorio, el tipo de compilación y los `externalParameters`); los `externalParameters` no reconocidos deberían hacer fallar la verificación. Cobertura parcial: habla de procedencia de compilación, no de un digest de modelo (contrastada con la página leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Firma del publicador verificada | `firma válida de una identidad fijada` | Verificador y sandbox | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-14: impedir la instalación de los componentes que defina la organización sin verificar que están firmados digitalmente con un certificado reconocido y aprobado por la organización. Cobertura parcial: habla de componentes de software, firmware e información instalables; aplicarlo a modelos es una extensión del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7: emplear herramientas de verificación de integridad para detectar cambios no autorizados en el software, el firmware y la información que defina la organización, y tomar las acciones definidas cuando se detecten. Cobertura parcial: no habla de firmas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [SLSA v1.0 · verificación de artefactos](https://slsa.dev/spec/v1.0/verifying-artifacts) · la verificación comprueba que la identidad del constructor esté entre las de confianza y verifica la firma del sobre de la procedencia. Cobertura parcial: describe la procedencia de compilación, no la firma de un modelo; los modelos suelen publicarse sin ella (contrastada con la página leído el 2026-12-23); [OWASP Top 10 para LLM 2025 · LLM03](https://genai.owasp.org/llmrisk/llm032025-supply-chain/) · un atacante puede comprometer la cuenta de un proveedor en un repositorio de modelos o crear uno parecido y combinarlo con ingeniería social para comprometer la cadena de suministro. Cobertura parcial: no recomienda una forma concreta de firma (contrastada con el texto de la entrada leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Formato verificado por contenido | `el contenido decide, no la extensión` | Verificador y sandbox | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-10: comprobar la validez de las entradas de información que defina la organización. Cobertura parcial: no habla de formatos de modelo; comprobar el contenido y no el nombre es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Top 10 para LLM 2025 · LLM04](https://genai.owasp.org/llmrisk/llm042025-data-and-model-poisoning/) · los modelos de repositorios compartidos pueden llevar malware con técnicas como el pickle malicioso, que ejecuta código dañino al cargar el modelo. Cobertura parcial: no dice cómo reconocer el formato (contrastada con el texto de la entrada leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Sandbox sin red ni secretos | `sin red y sin secretos montados` | Verificador y sandbox | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7: monitorear y controlar las comunicaciones en las interfaces externas gestionadas del sistema y en las internas clave, y conectarse a redes externas solo mediante interfaces gestionadas. Cobertura parcial: no habla de sandboxes de análisis (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Top 10 para LLM 2025 · LLM04](https://genai.owasp.org/llmrisk/llm042025-data-and-model-poisoning/) · implementar sandboxing estricto para limitar la exposición del modelo a fuentes de datos no verificadas. Cobertura parcial: habla de datos de entrada del modelo, no del análisis de un artefacto (contrastada con el texto de la entrada leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Carga por digest verificado | `el runtime carga solo el digest verificado` | Runtime de inferencia | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7: emplear herramientas de verificación de integridad para detectar cambios no autorizados en el software, el firmware y la información que defina la organización, y tomar las acciones definidas cuando se detecten. Cobertura parcial: no habla de la carga de modelos; cargar por digest y no por nombre es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [SLSA v1.0 · verificación de artefactos](https://slsa.dev/spec/v1.0/verifying-artifacts) · la verificación debe comprobar que el sujeto de la declaración coincide con el digest del artefacto en cuestión. Cobertura parcial: habla de artefactos con procedencia (contrastada con la página leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Campos del evento de decisión | `timestamp, correlation_id, subject_ref, model_ref, digest, decision, reason_code y policy_version` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros de auditoría deben permitir establecer qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad asociada. Cobertura parcial: no nombra la referencia al modelo ni su digest (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · cada evento debe registrar cuándo, dónde, quién y qué, y un identificador de interacción que enlace los eventos de una misma interacción. Cobertura parcial: no habla de decisiones de un verificador de modelos (contrastada con la hoja leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Respuesta de rechazo genérica | `código y correlation_id, sin el motivo` | Verificador y sandbox | [OWASP Error Handling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html) · ante un error inesperado la aplicación devuelve una respuesta genérica y los detalles del error se registran en el servidor para su investigación, sin devolverlos a quien llama. Cobertura parcial: habla de errores de aplicaciones web y de APIs; aplicarlo a los rechazos de un verificador es una extensión del patrón (contrastada con la hoja leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Orígenes permitidos explícitos | **Parcial.** SR-3 pide procesos para atender las debilidades de la cadena de suministro y SI-7 verificar la integridad; ninguno habla de modelos. LLM03 pide usar solo modelos de fuentes verificables. SLSA aclara que no cubre que se engañe al consumidor con un paquete no previsto (typosquatting): para eso está la lista explícita, que es criterio del patrón |
| Deserialización insegura denegada | SI-10 pide validar entradas y CM-7 funcionalidad mínima; ninguno nombra la deserialización. LLM04 describe el pickle malicioso en modelos de repositorios compartidos, que ejecuta código al cargarlos. Rechazar esos formatos es criterio del patrón |
| Red restringida | **Parcial.** SC-7 pide controlar las comunicaciones en las interfaces gestionadas; LLM04 recomienda sandboxing estricto frente a fuentes de datos no verificadas, que es la entrada del modelo y no su salida. Restringir la salida del runtime es criterio del patrón |
| Datos excluidos del registro | AU-3 dice qué debe contener un registro, no qué excluir. La hoja de Logging lista tokens de acceso, identificadores de sesión, contraseñas y claves entre lo que por lo general no debe registrarse directamente. Uso de la hoja sujeto a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md) |
| Digest aprobado registrado | **Parcial.** SI-7 pide verificar la integridad; LLM03 pide comprobaciones de integridad de terceros con firmas y hashes para compensar la falta de procedencia sólida; SLSA pide comparar la procedencia con valores esperados y fallar ante parámetros no reconocidos, pero habla de procedencia de compilación y no de un digest de modelo. Que el digest esperado se fije al aprobar y viva fuera del origen es criterio del patrón |
| Firma del publicador verificada | **Parcial.** CM-14 pide impedir la instalación de componentes sin firma de un certificado aprobado, y SLSA verificar la firma de la procedencia y que la identidad del constructor sea de confianza; ninguno habla de modelos, que suelen publicarse sin firma. LLM03 advierte que un atacante puede comprometer la cuenta de un proveedor o crear uno parecido. No recomienda una forma concreta de firma: fijar la identidad del publicador es criterio del patrón |
| Formato verificado por contenido | SI-10 pide validar entradas; LLM04 describe el pickle malicioso. Ninguno dice cómo reconocer el formato: decidir por la estructura y no por la extensión es criterio del patrón |
| Sandbox sin red ni secretos | **Parcial.** SC-7 pide controlar las comunicaciones y LLM04 recomienda sandboxing estricto; ninguno habla del análisis de un artefacto. Que el sandbox no tenga red ni secretos del verificador es criterio del patrón |
| Carga por digest verificado | **Parcial.** SI-7 pide verificar la integridad; SLSA pide comprobar que el sujeto de la declaración coincide con el digest del artefacto. Ninguno habla de la carga de modelos: cargar por digest y no por nombre ni por etiqueta es criterio del patrón |
| Campos del evento de decisión | AU-3 pide qué, cuándo, dónde, fuente, resultado e identidad; no nombra la referencia al modelo ni su digest. La hoja de Logging pide un identificador de interacción que enlace los eventos |
| Respuesta de rechazo genérica | La hoja de Error Handling pide una respuesta genérica y registrar el detalle en el servidor. Habla de aplicaciones web y de APIs, no de verificadores: aplicarlo a los rechazos del verificador es una extensión del patrón |

Ningún parámetro queda como hipótesis sin fuente. El patrón no fija ningún valor numérico; el Reglamento (UE) 2024/1689 y ISO/IEC 42001 no se citan. El patrón tiene 11 parámetros y 11 casos, uno menos que el estándar de profundidad: no se encontró otra amenaza real que derive en un parámetro propio y no se agregó relleno.


### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Orígenes permitidos explícitos | `lista explícita` | descargar solo de orígenes de una lista aprobada, con digest registrado | Un modelo suplantado o manipulado se acepta. | Una lista rígida retrasa probar modelos nuevos. | V05 |
| Deserialización insegura denegada | `denegar` | rechazar formatos que ejecutan código al cargar; preferir formatos solo de datos | Cargar el modelo ejecuta código del atacante. | Algunos modelos solo existen en formatos inseguros; se convierten en un entorno aislado. | V02 |
| Red restringida | `sin salida externa` | evaluar y ejecutar el modelo sin acceso de red hacia el exterior, salvo lo estrictamente necesario | Un modelo con puerta trasera exfiltra los datos. | Un modelo que necesita recursos externos requiere una excepción acotada. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Digest aprobado registrado | `digest fijado antes de la descarga, fuera del origen` | el digest esperado de cada modelo y versión se registra al aprobarlo y la descarga se compara con ese registro, no con lo que publica el origen | Un origen comprometido sustituye el modelo y su hash publicado a la vez, y la comparación da por bueno lo alterado. | Cada modelo nuevo o actualizado necesita un paso de aprobación antes de descargarse. | V01 |
| Firma del publicador verificada | `firma válida de una identidad fijada` | el modelo debe traer una firma válida de la identidad de publicador fijada de antemano; sin firma o con otra identidad, se rechaza | Un publicador suplantado firma el modelo con su propia clave y se acepta. | Muchos modelos públicos no vienen firmados; exigirlo los deja fuera hasta que se firmen internamente. | V06 |
| Formato verificado por contenido | `el contenido decide, no la extensión` | el verificador identifica el formato por la estructura del archivo y rechaza lo que no sea un formato permitido, sea cual sea su extensión | Un archivo con extensión de formato seguro lleva dentro un formato que ejecuta código. | Analizar la estructura de cada archivo grande suma tiempo a la verificación. | V08 |
| Sandbox sin red ni secretos | `sin red y sin secretos montados` | el análisis del artefacto corre en un sandbox sin red y sin credenciales ni secretos del verificador | Un modelo con código malicioso exfiltra datos o roba credenciales durante el análisis. | Algunas pruebas de comportamiento necesitan descargar dependencias; se resuelve con una imagen preparada. | V07 |
| Carga por digest verificado | `el runtime carga solo el digest verificado` | la promoción entrega al runtime el digest verificado y el runtime rechaza cualquier artefacto cuyo digest sea otro | El artefacto cambia entre la verificación y la carga, y se carga uno distinto del verificado. | Cargar por digest impide usar etiquetas móviles como latest. | V09 |
| Campos del evento de decisión | `timestamp, correlation_id, subject_ref, model_ref, digest, decision, reason_code y policy_version` | cada verificación deja un evento con los ocho campos, enlazado por correlation_id | No se puede reconstruir qué modelo se aprobó, con qué digest y por qué. | Más campos aumentan el volumen del registro y el cuidado con lo que contienen. | V10 |
| Respuesta de rechazo genérica | `código y correlation_id, sin el motivo` | a quien entrega el modelo solo le llega el rechazo y el correlation_id; el motivo detallado queda en el registro | Quien prepara un artefacto malicioso aprende qué comprobación lo detuvo y la esquiva. | Un rechazo opaco dificulta depurar; el motivo está en el registro con el correlation_id. | V11 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Verificador y sandbox | [Parámetros del componente](config.yaml) | [Orígenes permitidos explícitos](Validacion.md#v05)<br>[Deserialización insegura denegada](Validacion.md#v02)<br>[Digest aprobado registrado](Validacion.md#v01)<br>[Firma del publicador verificada](Validacion.md#v06)<br>[Formato verificado por contenido](Validacion.md#v08)<br>[Sandbox sin red ni secretos](Validacion.md#v07)<br>[Respuesta de rechazo genérica](Validacion.md#v11) |
| Runtime de inferencia | [Parámetros del componente](config.yaml) | [Red restringida](Validacion.md#v03)<br>[Carga por digest verificado](Validacion.md#v09) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del evento de decisión](Validacion.md#v10) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado. El script define 29 verificaciones (14 reglas, 11 de parámetro a caso y 4 de coherencia); se prevé que cada copia con un valor relajado, una por regla, haga fallar una regla (14 de 14). |
| [`pruebas/test_verificador_simulado.py`](pruebas/test_verificador_simulado.py) | Escrito a mano, no generado. Levanta un verificador, un sandbox y un runtime simulados en 127.0.0.1 que leen `config.yaml`; un «artefacto» es un diccionario con un texto como contenido (el prefijo dice el formato y las marcas INTENTA_RED y LEE_SECRETO representan a un modelo malicioso), el sandbox y el runtime interpretan esas marcas y deciden por su cuenta (destino de la conexión, secreto montado), y la firma es un HMAC-SHA256 con una clave sintética por publicador que el verificador recalcula (no es Sigstore ni X.509). Comprueba por HTTP el criterio de V01 a V11; cada prueba exige que las variantes defectuosas (digest tomado de lo que publica el origen, formato inseguro permitido, red abierta, registro con tokens o credenciales, orígenes sin lista, sin firma, sin identidad fijada o con firma sin comprobar, sandbox con red o con secretos, runtime con salida hacia cualquier destino, formato decidido por la extensión, carga por nombre, evento sin campos, rechazo con motivo) incumplan el criterio. | Propuesto, sintético, no ejecutado. El script define el conjunto conforme, que debe cumplir el criterio de cada caso, y 18 variantes defectuosas, cada una de las cuales debe incumplirlo, más la comprobación de que el servicio escucha solo en 127.0.0.1. No se carga ningún modelo, no se deserializa nada y no hay repositorio de modelos, firma ni runtime reales. |

Casos que siguen en parte manuales contra un entorno real (modo «Parcial»): el origen y la firma reales de un modelo (V05 y V06), el formato real de un archivo grande (V02 y V08), el aislamiento real del sandbox y del runtime (V03 y V07), el flujo real de promoción y de carga (V01 y V09) y el almacén real del registro (V04, V10 y V11). No se ejecutó nada contra un entorno real.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_verificador_simulado.py -v   # offline, simulador en 127.0.0.1
```

## Operación y escenarios de fallo

- Digest no coincide: el modelo no se carga y se investiga el origen (V01).
- Sin firma o con otra identidad de publicador: se rechaza hasta que el equipo del modelo lo resuelva (V06).
- Modelo necesario en formato inseguro: conversión en un entorno aislado y nueva verificación completa (V02 y V08).
- Artefacto cambiado entre la verificación y la carga: el runtime rechaza la carga (V09).
- Modelo comprometido ya cargado: retirar y revisar la salida de datos; el runtime no tiene salida a la red (V03).

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; OWASP LLM03 y LLM04 2025, SLSA v1.0 (verificación de artefactos) y las hojas de Logging y de Error Handling se leyeron el 2026-12-23. SLSA describe la procedencia de compilación, que los modelos publicados no suelen traer: se usa por analogía y con cobertura parcial.
- **Formato seguro no es modelo benigno:** un formato solo de datos no garantiza que el modelo no tenga una puerta trasera. LLM03 y LLM04 piden además pruebas de adversario y de robustez, que quedan fuera de este patrón.
- **Confianza en la identidad del publicador:** el patrón pide fijarla de antemano, pero no dice cómo se establece esa confianza (por ejemplo, con firma de artefactos o atestaciones). Las herramientas posibles no están en las fuentes registradas y se proponen en las notas.
- **Licencias:** el manifiesto lleva `license_ref`, pero ningún parámetro ni caso verifica la licencia.
- **Modelos derivados:** adaptadores (LoRA), fusiones y modelos en dispositivo, que LLM03 menciona, no se tratan.
- **Cifras:** el patrón no fija ningún valor numérico.
- **Valores y ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo.
- **Parámetros compartidos con otros patrones:** «Respuesta de rechazo genérica», «Campos del evento de decisión» y «Datos excluidos del registro» se repiten, con el mismo valor, en varios patrones y aportan 3 de los 11 parámetros de este; los otros 8 son propios del patrón. Cada uno tiene su amenaza, su flujo y su caso aquí, pero la hoja de Error Handling y la de Logging de OWASP hablan de aplicaciones web y de registros en general, y su uso como fuente sigue abierto en ADR-009; hasta que se decida, esos parámetros no deben leerse como profundidad propia del patrón.
- **`Baseline.md` y `contrato.json`:** son el material original; `contrato.json` numera sus flujos y pruebas con otro criterio que `arquitectura.json` y `casos.json`. No se alinearon para no romper sus enlaces e IDs.

## Adopción

1. Inventariar los modelos en uso y los orígenes de los que vienen.
2. Definir los orígenes permitidos y la identidad de publicador de cada uno.
3. Registrar el digest de cada modelo al aprobarlo, fuera del origen.
4. Verificar el formato por contenido y analizar el artefacto en un sandbox sin red ni secretos.
5. Cargar por digest verificado y aislar el runtime de la red.
6. Definir los campos del evento de decisión y la respuesta de rechazo genérica.
7. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [OWASP Top 10 para aplicaciones con LLM 2025](https://genai.owasp.org/llm-top-10/): [LLM03 Supply Chain](https://genai.owasp.org/llmrisk/llm032025-supply-chain/) y [LLM04 Data and Model Poisoning](https://genai.owasp.org/llmrisk/llm042025-data-and-model-poisoning/), leídas el 2026-12-23.
- [SLSA v1.0, verificación de artefactos](https://slsa.dev/spec/v1.0/verifying-artifacts): pasos de verificación, expectativas y límites, leída el 2026-12-23.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AU-3, CM-7, CM-14, SC-7, SI-7, SI-10 y SR-3. Texto y guía contrastados con el catálogo OSCAL 5.2.0.
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): «Data to exclude» y atributos del evento. Uso sujeto a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md).
- [OWASP Error Handling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html): respuesta genérica ante un error, con el detalle en el registro del servidor.
- [OSA SP-028 Secure DevOps Pipeline](../../../../osa/patterns/sp-028.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-028/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)) y [OSA SP-047 Secure Agentic AI Frameworks](../../../../osa/patterns/sp-047.md): las tarjetas listan amenazas con sus controles NIST, sin cláusulas. Correspondencia: T-DSO-004 (alteración de artefactos entre la compilación y el despliegue; SI-07, CM-14, SR-04, SC-08) con «Digest aprobado registrado» (V01), «Firma del publicador verificada» (V06; CM-14 es el control que cita el parámetro) y «Carga por digest verificado» (V09); T-DSO-001 (compromiso de una dependencia; SR-03, SR-04, SI-07, SA-11) y T-DSO-011 (confusión de dependencias y typosquatting; SR-03, SR-04, CM-07, SI-07) con «Orígenes permitidos explícitos» (V05); y, de SP-047, T-AAF-009 (acceso externo no autorizado; SC-07, CM-07, AC-04, SI-04) con «Red restringida» (V03) y «Sandbox sin red ni secretos» (V07). Todas por analogía y en parte: hablan de dependencias y artefactos de software o de agentes, no de modelos. Ninguna de las amenazas leídas en esas tarjetas corresponde a «Deserialización insegura denegada» (V02), «Formato verificado por contenido» (V08), «Campos del evento de decisión» (V10), «Respuesta de rechazo genérica» (V11) ni «Datos excluidos del registro» (V04). Correspondencias orientativas.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Current/Target/GAP corporativos no establecidos.

