# Adquisición y análisis de copia verificada

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. La evidencia se adquiere con autorización, se verifica por hash y se analiza siempre sobre una copia de trabajo en un entorno aislado.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-27, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Autorización escrita con alcance, adquisición con bloqueo de escritura, primero lo volátil y método documentado, hash del original antes y después, huellas en un almacén de escritura única, original en solo lectura, copia maestra y copias de trabajo, verificación del hash antes de cada análisis, entorno de análisis aislado, herramientas aprobadas y versionadas y reproducción del hallazgo por un revisor independiente |
| Fuera de alcance | Respuesta técnica y contención del incidente |
| Fuera de alcance ampliado (versión 0.2) | Los discos, la memoria, los bloqueadores de escritura, las herramientas forenses y el entorno de análisis reales; el aislamiento de red del entorno (dominio 06); la adquisición en endpoints concretos (dominio 05); la identidad de los analistas y de los revisores (dominio 04); el algoritmo de hash y la clasificación de la evidencia (dominio 08); la custodia posterior de la evidencia (patrón Cadena de custodia con hash y acceso registrado); el análisis forense de la nube y de dispositivos móviles; el informe pericial y su validez en una jurisdicción concreta |

## Aplicabilidad

**Úsalo cuando:** se necesita analizar un equipo o una imagen sin alterar la evidencia ni perder su valor probatorio.

**No lo uses (o adáptalo) cuando:** no hay una necesidad de evidencia con valor probatorio.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un analista inicia el análisis directamente sobre el disco original del servidor afectado. Los accesos que realiza alteran las marcas de tiempo y ejecuta una herramienta que escribe en el disco. Después no puede demostrar que el contenido original no cambió: la evidencia pierde su valor.

**La idea.** El custodio verifica la autorización escrita y el alcance, adquiere primero lo volátil con bloqueo de escritura y deja registrados el método y la herramienta; calcula el hash del original antes y después, guarda las huellas en un almacén de escritura única y protege el original en solo lectura. Guarda una copia maestra intacta y deriva de ella una copia de trabajo. El análisis se hace sobre la copia de trabajo en un entorno aislado, con herramientas aprobadas; antes de empezar se verifica que el hash coincida con el manifiesto, y un revisor distinto del analista reproduce el hallazgo con el método registrado antes de informarlo.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se autoriza la adquisición**

Sin autorización escrita y alcance no se toca el activo.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CUS["Custodio de evidencia<br/>&nbsp;"]
  B["🛡️ Custodio<br/>autorización, hash, manifiesto"]
  AUT{{"✅ Autorización de adquisición"}}
 end
 B -->|"F05 · verificar autorización"| AUT
 style CUS fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Custodio → Autorización de adquisición | Verificación | caso, alcance, firmante | 🔒 interno | Sin autorización escrita y alcance no se adquiere. |

**2. Se adquiere con hash y manifiesto**

La imagen se toma con bloqueo de escritura, primero lo volátil y con el método registrado; su hash se calcula en origen y destino y se guarda en un almacén de escritura única.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORI["Activo de origen<br/>&nbsp;"]
  A["💻 Activo de laboratorio<br/>origen de la evidencia"]
 end
 subgraph CUS["Custodio de evidencia<br/>&nbsp;"]
  B["🛡️ Custodio<br/>autorización, hash, manifiesto"]
  HSH[("#️⃣ Hash de origen y de copia")]
  MST[("🗃 Copia maestra<br/>no se analiza")]
 end
 A -->|"F01 · adquisición y manifiesto 🔒"| B
 B -->|"F06 · calcular hash de origen y copia"| HSH
 B -->|"F07 · guardar copia maestra 🔒"| MST
 B -->|"F03 · resultado"| A
 style ORI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style CUS fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Activo de laboratorio → Custodio | Adquisición autorizada y manifiesto | case_id, asset_id, image_ref, sha256, acquired_at, method, tool, tool_version, medium_serial, write_blocker, plan | 🔒 confidencial | El custodio verifica autorización, método, orden de volatilidad, bloqueo de escritura, hash y cadena de custodia, y protege el original. |
| F06 | Custodio → Hash de origen y de copia | Cálculo de hash | sha256, hora | 🔒 interno | Los dos hashes deben coincidir y se guardan en un almacén de escritura única. |
| F07 | Custodio → Copia maestra | Almacenamiento de la copia maestra | image_ref, sha256 | 🔒 confidencial | La copia maestra queda intacta y solo sirve para derivar copias de trabajo. |
| F03 | Custodio → Activo de laboratorio | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Se analiza solo la copia**

El análisis ocurre en un entorno aislado, con herramientas aprobadas, sobre una copia de trabajo derivada de la maestra; el original queda intacto.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CUS["Custodio de evidencia<br/>&nbsp;"]
  B["🛡️ Custodio<br/>autorización, hash, manifiesto"]
 end
 subgraph TLZ["Herramientas de confianza<br/>&nbsp;"]
  TOL[("🧰 Herramientas aprobadas<br/>medio de solo lectura")]
 end
 subgraph FOR["Entorno forense aislado<br/>&nbsp;"]
  C[("🔬 Copia de trabajo aislada")]
 end
 subgraph OPS["Evidencia protegida<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · copia de trabajo 🔒"| C
 TOL -.->|"F08 · herramientas versionadas"| C
 B -.->|"F04 · decisión y correlación"| L
 style CUS fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style TLZ fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style FOR fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#0891b2,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Custodio → Copia de trabajo aislada | Copia de trabajo y resultado | copy_ref, source_ref, hash_verified, tool_version | 🔒 confidencial | El analista verifica la copia y registra el método; un revisor reproduce el hallazgo. |
| F08 | Herramientas aprobadas → Copia de trabajo aislada | Herramientas de una lista aprobada | tool, version, sha256 | 🔒 interno | El entorno ejecuta solo herramientas de la lista cuyo hash coincide con el registrado. |
| F04 | Custodio → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

**4. Se reproduce el hallazgo**

Un revisor distinto del analista reproduce el hallazgo con el método registrado antes de informarlo.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph FOR["Entorno forense aislado<br/>&nbsp;"]
  C[("🔬 Copia de trabajo aislada")]
 end
 subgraph RVZ["Revisor independiente<br/>&nbsp;"]
  REV["🧑⚖ Revisor independiente<br/>reproduce el hallazgo"]
 end
 C -->|"F09 · hallazgo y método 🔒"| REV
 style FOR fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style RVZ fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F09 | Copia de trabajo aislada → Revisor independiente | Hallazgo con método registrado | finding_id, copy_ref, method, tool_version, result | 🔒 confidencial | El revisor reproduce el hallazgo con el método registrado; si no coincide, queda como no reproducible. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F09 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 💻 Activo de laboratorio<br/>origen de la evidencia
 participant n_B as 🛡️ Custodio<br/>autorización, hash, manifiesto
 participant n_AUT as ✅ Autorización de adquisición
 participant n_HSH as #️⃣ Hash de origen y de copia
 participant n_MST as 🗃 Copia maestra<br/>no se analiza
 participant n_TOL as 🧰 Herramientas aprobadas<br/>medio de solo lectura
 participant n_C as 🔬 Copia de trabajo aislada
 participant n_REV as 🧑⚖ Revisor independiente<br/>reproduce el hallazgo
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_B,n_AUT: 1. Se autoriza la adquisición
 n_B->>n_AUT: F05 · verificar autorización
 end
 rect rgb(236,253,245)
 Note over n_A,n_MST: 2. Se adquiere con hash y manifiesto
 n_A->>n_B: F01 · adquisición y manifiesto 🔒
 n_B->>n_HSH: F06 · calcular hash de origen y copia
 n_B->>n_MST: F07 · guardar copia maestra 🔒
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se analiza solo la copia
 n_B->>n_C: F02 · copia de trabajo 🔒
 n_TOL-->>n_C: F08 · herramientas versionadas
 n_B-->>n_L: F04 · decisión y correlación
 end
 rect rgb(245,243,255)
 Note over n_C,n_REV: 4. Se reproduce el hallazgo
 n_C->>n_REV: F09 · hallazgo y método 🔒
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una adquisición

El custodio verifica que exista una autorización escrita que nombre el caso y el activo (F05). Adquiere con un plan que pone primero lo volátil, con bloqueo de escritura y con el método, la herramienta, su versión y los datos del medio en el manifiesto (F01). Calcula el hash del original antes y después de la imagen y el de la copia, y los compara; si el del original cambió, descarta la adquisición. Las huellas se guardan en un almacén de escritura única (F06) y la copia maestra queda intacta (F07). Para analizar, deriva una copia de trabajo de la maestra, verifica que su hash coincida con la huella registrada y la entrega al entorno forense aislado (F02), que solo ejecuta herramientas de una lista aprobada cuyo hash coincide con el registrado (F08) y no tiene salida de red. El analista registra el método y la herramienta con el hallazgo, y un revisor distinto lo reproduce antes de informarlo como firme (F09). El origen recibe solo la decisión y un código de motivo (F03), y el registro guarda cada decisión sin credenciales ni tokens (F04).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Autorizar y adquirir"]
  direction TB
  sp1[" "]:::sep
  c1_1["Autorización escrita y alcance de la adquisición"]:::ctl
  c1_2["Orden de volatilidad"]:::ctl
  c1_3["Método de adquisición documentado"]:::ctl
  c1_4["Verificación de hash"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3 ~~~ c1_4
 end
 subgraph S2["2 · Proteger el original"]
  direction TB
  sp2[" "]:::sep
  c2_1["Original en solo lectura"]:::ctl
  c2_2["Bloqueo de escritura y hash del original antes y después"]:::ctl
  c2_3["Copia maestra y copia de trabajo"]:::ctl
  c2_4["Huellas en un medio de escritura única"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3 ~~~ c2_4
 end
 subgraph S3["3 · Analizar aislado"]
  direction TB
  sp3[" "]:::sep
  c3_1["Análisis en entorno aislado"]:::ctl
  c3_2["Herramientas de confianza y versionadas"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Hallazgo reproducible por un revisor"]:::ctl
  c4_2["Datos excluidos del registro"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c1_4 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c2_4 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Se adquiere un activo sin autorización escrita o fuera de su alcance"]:::amen
  g1_2["Se captura información personal ajena al caso"]:::amen
  g1_3["El original se altera durante la adquisición"]:::amen
  g1_4["No se puede demostrar quién adquirió qué"]:::amen
  g1_5["La adquisición sin bloqueo de escritura altera el original sin que se note"]:::amen
  g1_6["No se puede reproducir ni defender cómo se adquirió"]:::amen
  g1_7["Se pierde la evidencia volátil al adquirir primero el disco"]:::amen
  g1_8["Se reemplaza una huella para que una copia alterada coincida"]:::amen
  g1_9["La copia maestra se analiza o se altera y no queda una copia íntegra"]:::amen
  g1_10["La copia de trabajo difiere de la adquirida"]:::amen
  g1_11["El análisis filtra datos o toca la red"]:::amen
  g1_12["Se usa una herramienta alterada o desconocida que falsea el hallazgo o modifica la copia"]:::amen
  g1_13["Un hallazgo que nadie puede reproducir se informa como firme"]:::amen
  g1_14["La respuesta revela por qué falló la validación"]:::amen
  g1_15["No se puede demostrar qué decisión se tomó y por qué"]:::amen
  g1_16["El registro guarda credenciales o tokens"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14 ~~~ g1_15 ~~~ g1_16
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-86, SP 800-61 Rev.3 y RFC 3227 con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AU-9"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AU-9(3)"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · IR-4"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · SC-7"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · SC-7(21)"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · SI-7"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_15 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_16 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Autorizar y adquirir** — _¿Con qué método?_<br>Si falla: adquisiciones sin respaldo.
- **2 · Proteger el original** — _¿Se puede alterar?_<br>Si falla: evidencia sin valor.
- **3 · Analizar aislado** — _¿Dónde se analiza?_<br>Si falla: contaminación.
- **4 · Registrar** — _¿Se puede reproducir?_<br>Si falla: hallazgos sin respaldo.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Autorizar y adquirir | Autorización escrita y alcance de la adquisición | [Validacion.md#v05](Validacion.md#v05) |
|  | Orden de volatilidad | [Validacion.md#v09](Validacion.md#v09) |
|  | Método de adquisición documentado | [Validacion.md#v08](Validacion.md#v08) |
|  | Verificación de hash | [Validacion.md#v02](Validacion.md#v02) |
| 2 · Proteger el original | Original en solo lectura | [Validacion.md#v01](Validacion.md#v01) |
|  | Bloqueo de escritura y hash del original antes y después | [Validacion.md#v06](Validacion.md#v06) |
|  | Copia maestra y copia de trabajo | [Validacion.md#v07](Validacion.md#v07) |
|  | Huellas en un medio de escritura única | [Validacion.md#v10](Validacion.md#v10) |
| 3 · Analizar aislado | Análisis en entorno aislado | [Validacion.md#v03](Validacion.md#v03) |
|  | Herramientas de confianza y versionadas | [Validacion.md#v11](Validacion.md#v11) |
| 4 · Registrar | Hallazgo reproducible por un revisor | [Validacion.md#v12](Validacion.md#v12) |
|  | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Se adquiere un activo sin autorización escrita o fuera de su alcance](Validacion.md#v05) · [Se captura información personal ajena al caso](Validacion.md#v05) · [El original se altera durante la adquisición](Validacion.md#v01) · [No se puede demostrar quién adquirió qué](Validacion.md#v02) · [La adquisición sin bloqueo de escritura altera el original sin que se note](Validacion.md#v06) · [No se puede reproducir ni defender cómo se adquirió](Validacion.md#v08) · [Se pierde la evidencia volátil al adquirir primero el disco](Validacion.md#v09) · [Se reemplaza una huella para que una copia alterada coincida](Validacion.md#v10) · [La copia maestra se analiza o se altera y no queda una copia íntegra](Validacion.md#v07) · [La copia de trabajo difiere de la adquirida](Validacion.md#v02) · [El análisis filtra datos o toca la red](Validacion.md#v03) · [Se usa una herramienta alterada o desconocida que falsea el hallazgo o modifica la copia](Validacion.md#v11) · [Un hallazgo que nadie puede reproducir se informa como firme](Validacion.md#v12) · [La respuesta revela por qué falló la validación](Validacion.md#v04) · [No se puede demostrar qué decisión se tomó y por qué](Validacion.md#v04) · [El registro guarda credenciales o tokens](Validacion.md#v04)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-86, SP 800-61 Rev.3 y RFC 3227 con su texto):** [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9(3)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-7(21)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-7](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | E · Elevación de privilegios | Se adquiere un activo sin autorización escrita o fuera de su alcance | Autorización escrita que nombra el caso y el activo | Autorización escrita y alcance de la adquisición | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F05 | I · Divulgación de información | Se captura información personal ajena al caso | Alcance limitado a los activos autorizados | Autorización escrita y alcance de la adquisición | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | El original se altera durante la adquisición | Original en solo lectura | Original en solo lectura | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | R · Repudio | No se puede demostrar quién adquirió qué | Manifiesto con hash y custodia | Verificación de hash | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | La adquisición sin bloqueo de escritura altera el original sin que se note | Bloqueo de escritura y hash del original antes y después | Bloqueo de escritura y hash del original antes y después | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F01 | R · Repudio | No se puede reproducir ni defender cómo se adquirió | Método, herramienta y datos del medio en el manifiesto | Método de adquisición documentado | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F01 | D · Denegación de servicio | Se pierde la evidencia volátil al adquirir primero el disco | Plan que adquiere primero lo volátil | Orden de volatilidad | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F06 | T · Manipulación | Se reemplaza una huella para que una copia alterada coincida | Almacén de escritura única para las huellas | Huellas en un medio de escritura única | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F07 | T · Manipulación | La copia maestra se analiza o se altera y no queda una copia íntegra | La maestra no se analiza; las copias de trabajo se derivan de ella | Copia maestra y copia de trabajo | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | La copia de trabajo difiere de la adquirida | Verificar el hash antes de analizar | Verificación de hash | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F02 | I · Divulgación de información | El análisis filtra datos o toca la red | Entorno de análisis aislado | Análisis en entorno aislado | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | Se usa una herramienta alterada o desconocida que falsea el hallazgo o modifica la copia | Lista de herramientas aprobadas con su versión y su hash | Herramientas de confianza y versionadas | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F09 | R · Repudio | Un hallazgo que nadie puede reproducir se informa como firme | Reproducción por un revisor distinto del analista antes de informar | Hallazgo reproducible por un revisor | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Etiquetas STRIDE.** El original que se altera durante la adquisición (F01), la copia de trabajo que difiere de la adquirida (F02), una huella reemplazada (F06), la copia maestra alterada o analizada (F07) y una herramienta alterada (F08) son manipulación. Adquirir sin autorización escrita o fuera del alcance (F05) es elevación de privilegios. La captura de información personal ajena al caso (F05), el análisis que filtra datos o toca la red (F02), la respuesta con detalle (F03) y el registro con credenciales (F04) son divulgación. Perder la evidencia volátil al adquirir primero el disco (F01) es denegación de servicio. No poder demostrar quién adquirió qué o cómo (F01), un hallazgo que nadie reproduce (F09) y no poder demostrar qué se decidió (F04) son repudio. **Por qué F06 y F07 tienen filas STRIDE:** son flujos internos del custodio, pero la huella y la copia maestra son el activo que el patrón protege; sin esa razón no habría fila.

**Qué es nuevo y qué se conservó.** Se conservaron los flujos F01 a F06, las siete filas STRIDE, los casos V01 a V04 con sus ids, las cuatro etapas por nombre, las tres vistas (más una cuarta, «rev») y los nombres de las zonas y los nodos. Hay una corrección de cita: «Original en solo lectura» citaba AU-9 (protección de la información de auditoría) e IR-4 (manejo del incidente), que no tratan de proteger una imagen de disco; ahora cita SP 800-86 y RFC 3227. «Verificación de hash» conserva SI-7 y agrega SP 800-86, y «Análisis en entorno aislado» conserva SC-7 y agrega SC-7(21) y RFC 3227. Los flujos F05 y F06, que no tenían análisis STRIDE ni razón, ahora lo tienen. Son nuevos los flujos F07 a F09, las zonas «Herramientas de confianza» y «Revisor independiente», el nodo «Copia maestra» y las demás filas.

Todo flujo tiene análisis STRIDE; ninguno declara `sin_stride`.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Custodio → Autorización de adquisición | Verificación | caso, alcance, firmante | 🔒 interno | Sin autorización escrita y alcance no se adquiere. |
| F01 | Activo de laboratorio → Custodio | Adquisición autorizada y manifiesto | case_id, asset_id, image_ref, sha256, acquired_at, method, tool, tool_version, medium_serial, write_blocker, plan | 🔒 confidencial | El custodio verifica autorización, método, orden de volatilidad, bloqueo de escritura, hash y cadena de custodia, y protege el original. |
| F06 | Custodio → Hash de origen y de copia | Cálculo de hash | sha256, hora | 🔒 interno | Los dos hashes deben coincidir y se guardan en un almacén de escritura única. |
| F07 | Custodio → Copia maestra | Almacenamiento de la copia maestra | image_ref, sha256 | 🔒 confidencial | La copia maestra queda intacta y solo sirve para derivar copias de trabajo. |
| F02 | Custodio → Copia de trabajo aislada | Copia de trabajo y resultado | copy_ref, source_ref, hash_verified, tool_version | 🔒 confidencial | El analista verifica la copia y registra el método; un revisor reproduce el hallazgo. |
| F08 | Herramientas aprobadas → Copia de trabajo aislada | Herramientas de una lista aprobada | tool, version, sha256 | 🔒 interno | El entorno ejecuta solo herramientas de la lista cuyo hash coincide con el registrado. |
| F09 | Copia de trabajo aislada → Revisor independiente | Hallazgo con método registrado | finding_id, copy_ref, method, tool_version, result | 🔒 confidencial | El revisor reproduce el hallazgo con el método registrado; si no coincide, queda como no reproducible. |
| F03 | Custodio → Activo de laboratorio | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Custodio → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"case_id": "C-01", "asset_id": "asset-01", "image_ref": "IMG-01", "sha256": "<synthetic>", "acquired_at": "2030-01-01T00:00:00Z", "method": "bit-stream", "tool": "imager", "tool_version": "1.0", "write_blocker": true, "plan": ["memory", "disk"]}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Original en solo lectura | `solo lectura; el análisis nunca se hace sobre el original` | Custodio de evidencia | [NIST SP 800-86](https://csrc.nist.gov/pubs/sp/800/86/final) · §4.2.1: si la evidencia puede servir para un proceso judicial o disciplinario, conviene obtener una imagen bit a bit del medio original, rotular el original y guardarlo de forma segura como evidencia, y hacer todo el análisis posterior sobre la copia para no modificar el original y poder recrear la copia (contrastada con el texto del documento (2006), leído el 2026-12-27); [NIST SP 800-86](https://csrc.nist.gov/pubs/sp/800/86/final) · §4.3: los datos de una imagen o de una restauración se acceden solo en modo de lectura, para que no se modifiquen y den resultados consistentes en corridas sucesivas (contrastada con el texto del documento (2006), leído el 2026-12-27); [RFC 3227](https://www.rfc-editor.org/rfc/rfc3227) · §2: conviene hacer una copia a nivel de bits de los medios y, para el análisis forense, una copia de esa copia, porque el análisis casi seguro altera los tiempos de acceso; conviene evitar el análisis forense sobre la copia de evidencia (contrastada con el texto del RFC, leído el 2026-12-27; fuente no registrada en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Verificación de hash | `SHA-256 (ejemplo); se verifica antes de cada análisis` | Custodio de evidencia | [NIST SP 800-86](https://csrc.nist.gov/pubs/sp/800/86/final) · §3.1.2: tras adquirir los datos hay que verificar su integridad, y para ello se calcula el resumen (message digest) del original y de la copia y se comparan para comprobar que son iguales (contrastada con el texto del documento (2006), leído el 2026-12-27); [NIST SP 800-86](https://csrc.nist.gov/pubs/sp/800/86/final) · §4.2.2: el resumen del original se calcula y se registra antes de la imagen, el de la copia se calcula y se compara después, y el del original se vuelve a calcular para comprobar que la imagen no lo alteró (contrastada con el texto del documento (2006), leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7: emplear herramientas de verificación de integridad para detectar cambios no autorizados en el software, el firmware y la información, y actuar cuando se detecten; la guía incluye sumas de verificación y hashes criptográficos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Análisis en entorno aislado | `aislado, sin salida hacia producción ni hacia internet` | Entorno forense aislado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7: vigilar y controlar las comunicaciones en las interfaces externas y en las internas clave, y conectarse a redes externas solo mediante interfaces gestionadas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7(21): aislar con mecanismos de protección de frontera los componentes definidos que sustentan funciones definidas; la guía dice que el grado de aislamiento depende de los mecanismos elegidos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [RFC 3227](https://www.rfc-editor.org/rfc/rfc3227) · §2: conviene retirar las vías externas de cambio, y §5: tener los programas de recolección y de análisis en medios de solo lectura, preparados de antemano (contrastada con el texto del RFC, leído el 2026-12-27; fuente no registrada en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría y las herramientas de registro contra el acceso, la modificación y el borrado no autorizados, y alertar si se detectan (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.AN-06 (R1 y N2): proteger la confidencialidad y la integridad de los registros de la respuesta y dejar el acceso solo a personal autorizado, porque pueden contener información sensible (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Autorización escrita y alcance de la adquisición | `autorización escrita que nombra el caso y los activos` | Custodio de evidencia | [NIST SP 800-86](https://csrc.nist.gov/pubs/sp/800/86/final) · §3.1.2: antes de recolectar datos, el analista o la dirección, según las políticas y los asesores legales, decide si hay que recolectar y preservar la evidencia para un uso legal o disciplinario futuro; y puede capturarse sin querer información sensible ajena a la investigación, por ejemplo historiales médicos o financieros (contrastada con el texto del documento (2006), leído el 2026-12-27); [RFC 3227](https://www.rfc-editor.org/rfc/rfc3227) · §2 y §2.3: adherir a la política de seguridad del sitio e involucrar al personal de manejo de incidentes y de las autoridades; respetar la privacidad y no recolectar información de áreas a las que normalmente no se tiene motivo de acceder, salvo que haya indicios suficientes de un incidente real (contrastada con el texto del RFC, leído el 2026-12-27; fuente no registrada en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: implementar una capacidad de manejo de incidentes que cubra la preparación, la detección y el análisis, la contención, la erradicación y la recuperación, y coordinarla con la planificación de contingencia (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Bloqueo de escritura y hash del original antes y después | `bloqueo de escritura activo y hash del original igual antes y después` | Custodio de evidencia | [NIST SP 800-86](https://csrc.nist.gov/pubs/sp/800/86/final) · §4.2.2: para que la copia o la imagen no altere los datos del medio original, el analista puede usar un bloqueador de escritura (por hardware o software), y es importante que el bloqueo esté activado en todos los dispositivos conectados (contrastada con el texto del documento (2006), leído el 2026-12-27); [NIST SP 800-86](https://csrc.nist.gov/pubs/sp/800/86/final) · §4.2.2: el resumen del original se calcula antes de la imagen y se vuelve a calcular después, para comprobar que el proceso no lo alteró, y se documentan los resultados (contrastada con el texto del documento (2006), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Copia maestra y copia de trabajo | `una copia maestra intacta y una o más copias de trabajo derivadas de ella` | Custodio de evidencia | [NIST SP 800-86](https://csrc.nist.gov/pubs/sp/800/86/final) · §4.2: durante la recolección conviene hacer varias copias de los archivos o sistemas de archivos relevantes, normalmente una copia maestra y una copia de trabajo, y usar la de trabajo sin afectar el original ni la maestra; la maestra sirve para generar otras copias de trabajo si la primera ya no se puede usar (contrastada con el texto del documento (2006), leído el 2026-12-27); [RFC 3227](https://www.rfc-editor.org/rfc/rfc3227) · §2: para el análisis forense conviene hacer una copia a nivel de bits de la copia de evidencia, porque el análisis casi seguro altera los tiempos de acceso (contrastada con el texto del RFC, leído el 2026-12-27; fuente no registrada en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Método de adquisición documentado | `método, herramienta, versión y datos del medio registrados en el manifiesto` | Custodio de evidencia | [NIST SP 800-86](https://csrc.nist.gov/pubs/sp/800/86/final) · §4.2.1: conviene documentar todos los pasos de la imagen para que otro analista pueda producir un duplicado exacto y para demostrar que la evidencia no se manejó mal, e incluir datos como el modelo y el número de serie del disco, su capacidad y el nombre y la versión de la herramienta (contrastada con el texto del documento (2006), leído el 2026-12-27); [RFC 3227](https://www.rfc-editor.org/rfc/rfc3227) · §3.1: los métodos para recolectar evidencia deberían ser transparentes y reproducibles, y poder repetirse con exactitud y someterse a expertos independientes; §2: llevar notas detalladas con fechas y horas (contrastada con el texto del RFC, leído el 2026-12-27; fuente no registrada en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Orden de volatilidad | `primero lo volátil, después el disco` | Custodio de evidencia | [RFC 3227](https://www.rfc-editor.org/rfc/rfc3227) · §2.1: al recolectar evidencia conviene ir de lo más volátil a lo menos volátil; el ejemplo de orden va de registros y caché a tabla de rutas, memoria, archivos temporales, disco, registros remotos, configuración física y medios de archivo (contrastada con el texto del RFC, leído el 2026-12-27; fuente no registrada en sources.json); [NIST SP 800-86](https://csrc.nist.gov/pubs/sp/800/86/final) · §3.1.2: el plan de adquisición prioriza las fuentes por su valor probable, su volatilidad y el esfuerzo; en muchos casos conviene dar prioridad a los datos volátiles sobre los no volátiles, aunque los no volátiles también pueden ser dinámicos (contrastada con el texto del documento (2006), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Huellas en un medio de escritura única | `las huellas se guardan en un almacén de escritura única` | Custodio de evidencia | [NIST SP 800-86](https://csrc.nist.gov/pubs/sp/800/86/final) · §4.2.2: los resúmenes creados para asegurar la integridad de los datos conviene guardarlos en medios de solo lectura o de escritura única, o imprimirlos, y asegurarlos en un lugar adecuado (contrastada con el texto del documento (2006), leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9(3): usar mecanismos criptográficos para proteger la integridad de la información y de las herramientas de auditoría; la guía menciona funciones hash firmadas con criptografía asimétrica (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Herramientas de confianza y versionadas | `herramientas de una lista aprobada, con su versión y su hash verificados` | Entorno forense aislado | [RFC 3227](https://www.rfc-editor.org/rfc/rfc3227) · §2.2 y §5: no confiar en los programas del sistema y ejecutar las herramientas de recolección desde medios protegidos de solo lectura, preparadas de antemano para cada sistema operativo, y estar preparado para testificar sobre la autenticidad y la fiabilidad de las herramientas (contrastada con el texto del RFC, leído el 2026-12-27; fuente no registrada en sources.json); [NIST SP 800-86](https://csrc.nist.gov/pubs/sp/800/86/final) · §4.2.1: al documentar la adquisición conviene registrar el nombre, la versión y la licencia de la herramienta de imagen (contrastada con el texto del documento (2006), leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7: emplear herramientas de verificación de integridad para detectar cambios no autorizados en el software, el firmware y la información, y actuar cuando se detecten; la guía incluye sumas de verificación y hashes criptográficos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
| Hallazgo reproducible por un revisor | `un revisor independiente reproduce el hallazgo con el método registrado` | Revisor independiente | [RFC 3227](https://www.rfc-editor.org/rfc/rfc3227) · §3.1: los métodos deberían ser transparentes y reproducibles, y poder repetirse con exactitud y someterse a expertos independientes (contrastada con el texto del RFC, leído el 2026-12-27; fuente no registrada en sources.json); [NIST SP 800-86](https://csrc.nist.gov/pubs/sp/800/86/final) · §3.4: cuando la información es incompleta y hay varias explicaciones plausibles, cada una se considera en el informe y se intenta probar o refutar con un método sistemático (contrastada con el texto del documento (2006), leído el 2026-12-27); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.AN-06: las acciones durante una investigación se registran y se preservan la integridad y la procedencia de los registros (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

El catálogo OSCAL 5.2.0 (copia local) se leyó el 2026-12-27 para AU-3, AU-9, AU-9(3), IR-4, SC-7, SC-7(21) y SI-7. Se extrajo el texto de los PDF de NIST SP 800-86 (2006) y SP 800-61 Rev. 3 (2025) y del texto de RFC 3227 (2002) y se leyeron los pasajes citados. No se leyeron ISO/IEC 27037 (de pago), SWGDE ni NIST CFTT. RFC 3227 no está registrado en `sources.json`: se propone como fuente nueva. Las citas dicen qué texto se leyó y qué no cubre. Convención de lectura: SP 800-86 enuncia recomendaciones («should») y RFC 3227 redacta con «should» y «must» en minúscula aunque declara las palabras clave de RFC 2119 en su §1.1; aquí «conviene» recoge «should» y «debe» recoge «must». SP 800-86 es de 2006 y nombra MD5 y SHA-1; el patrón no adopta esos algoritmos.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Original en solo lectura | SP 800-86 §4.2.1 pide guardar el original como evidencia y hacer el análisis sobre la copia, §4.3 pide acceder a los datos solo en lectura y RFC 3227 §2 pide trabajar sobre una copia de la copia. **Parcial:** ninguna pide un modo de solo lectura técnico en el repositorio. Corrige la cita anterior a AU-9 e IR-4 |
| Verificación de hash | SP 800-86 §3.1.2 y §4.2.2 piden calcular y comparar el resumen del original y de la copia; SI-7 pide detectar cambios con hashes. **Parcial:** ninguna pide verificar antes de cada análisis ni detenerlo si no coincide; es del patrón |
| Análisis en entorno aislado | SC-7 y SC-7(21) tratan la protección de frontera y el aislamiento de componentes; RFC 3227 §2 pide retirar las vías externas de cambio y §5 herramientas en medios de solo lectura. **Parcial:** ninguna describe un entorno de análisis sin red; el criterio es del patrón |
| Datos excluidos del registro | AU-3 dice qué contiene un registro, AU-9 pide protegerlo y RS.AN-06 de SP 800-61 Rev. 3 pide proteger los registros de respuesta. **Parcial:** ninguna enumera las exclusiones |
| Autorización escrita y alcance de la adquisición | SP 800-86 §3.1.2 pide decidir con las políticas y los asesores legales la necesidad de preservar evidencia y advierte que puede capturarse información sensible ajena; RFC 3227 §2 y §2.3 piden adherir a la política, involucrar a las autoridades y respetar la privacidad; IR-4 pide manejar el incidente. **Parcial:** ninguna exige una autorización escrita con alcance nominal; es del patrón |
| Bloqueo de escritura y hash del original antes y después | SP 800-86 §4.2.2 dice que el analista puede usar un bloqueador de escritura, y que es importante que esté activado en todos los dispositivos conectados, y pide calcular el resumen del original antes y después de la imagen. **Parcial:** hacer obligatorio el bloqueo y descartar la adquisición si el hash cambió es del patrón; en un sistema en vivo el bloqueo puede no ser posible |
| Copia maestra y copia de trabajo | SP 800-86 §4.2 pide hacer una copia maestra y una de trabajo y explica que la maestra sirve para generar otras de trabajo; RFC 3227 §2 pide una copia de la copia para el análisis. **Parcial:** ninguna prohíbe analizar la maestra; es del patrón |
| Método de adquisición documentado | SP 800-86 §4.2.1 pide documentar los pasos, el modelo y el número de serie del medio y el nombre y la versión de la herramienta; RFC 3227 §3.1 pide métodos transparentes y reproducibles y §2 notas detalladas. **Parcial:** ninguna da la lista exacta de campos; es del patrón |
| Orden de volatilidad | RFC 3227 §2.1 da el orden de volatilidad de ejemplo y SP 800-86 §3.1.2 pide priorizar por valor, volatilidad y esfuerzo y, en muchos casos, dar prioridad a lo volátil. **Parcial:** ambas lo dan como orientación; exigir el orden y registrar la excepción es del patrón |
| Huellas en un medio de escritura única | SP 800-86 §4.2.2 pide guardar los resúmenes en medios de solo lectura o de escritura única, o imprimirlos; AU-9(3) menciona proteger la integridad con mecanismos criptográficos. **Parcial:** SP 800-86 habla de medios físicos de 2006; un almacén lógico que no admite reemplazo es del patrón |
| Herramientas de confianza y versionadas | RFC 3227 §2.2 y §5 piden no confiar en los programas del sistema, tener las herramientas en medios de solo lectura y poder testificar sobre su autenticidad; SP 800-86 §4.2.1 pide registrar la versión; SI-7 pide verificar la integridad del software. **Parcial:** ninguna fija una lista aprobada con hashes; es del patrón |
| Hallazgo reproducible por un revisor | RFC 3227 §3.1 pide métodos reproducibles y sometidos a expertos independientes; SP 800-86 §3.4 pide considerar las explicaciones alternativas y tratar de probarlas o refutarlas; RS.AN-06 pide preservar la integridad y la procedencia de los registros. **Parcial:** ninguna exige un revisor distinto del analista; es del patrón |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Original en solo lectura | `solo lectura; el análisis nunca se hace sobre el original` | el original se protege contra escritura desde la adquisición y no se analiza directamente | El análisis altera el original y la evidencia pierde su valor. | Proteger el original exige equipo y procedimiento adecuados. Ninguna fuente exige un modo de solo lectura técnico en el repositorio: SP 800-86 pide trabajar sobre la copia. Corrige la cita anterior a AU-9, que trata de registros de auditoría. | V01 |
| Verificación de hash | `SHA-256 (ejemplo); se verifica antes de cada análisis` | calcular el hash al adquirir y verificarlo antes de cada análisis; si no coincide, el análisis se detiene | No se puede probar la integridad de la evidencia, o se analiza una copia alterada. | Calcular hashes grandes consume tiempo, que se asume. SP 800-86 (2006) nombra MD5 y SHA-1: el patrón usa SHA-256 como ejemplo y deja el algoritmo al dominio 08. Verificar antes de cada análisis y detenerlo si no coincide es del patrón. | V02 |
| Análisis en entorno aislado | `aislado, sin salida hacia producción ni hacia internet` | analizar en un entorno sin red hacia producción ni salida a internet, con herramientas versionadas | El análisis contamina o filtra información, o activa malware que alcanza producción. | Un aislamiento total dificulta obtener inteligencia externa; se compensa con consultas hechas fuera del entorno y con datos mínimos. **Parcial:** ninguna fuente describe un entorno de análisis sin red; SC-7(21) y RFC 3227 apoyan el aislamiento y la eliminación de vías de cambio, y el criterio es del patrón. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. Ninguna fuente enumera las exclusiones. | V04 |
| Autorización escrita y alcance de la adquisición | `autorización escrita que nombra el caso y los activos` | no se adquiere un activo sin una autorización escrita que nombre el caso y el activo; lo que queda fuera del alcance no se toca | Se adquiere un activo sin autorización o se captura información personal ajena al caso. | Exigir la autorización escrita demora la adquisición en una emergencia; se compensa con una autorización previa por tipo de incidente. Quién autoriza lo define el área legal. | V05 |
| Bloqueo de escritura y hash del original antes y después | `bloqueo de escritura activo y hash del original igual antes y después` | toda adquisición se hace con bloqueo de escritura y se comprueba que el hash del original no cambió; si cambió, la adquisición se descarta | La adquisición altera el original sin que nadie lo note. | El bloqueo exige equipo adecuado y no siempre es posible (un sistema en vivo). **Parcial:** SP 800-86 dice que el analista puede usar el bloqueador; hacerlo obligatorio, verificar que el bloqueo está activo y descartar la adquisición si el hash cambió es del patrón. | V06 |
| Copia maestra y copia de trabajo | `una copia maestra intacta y una o más copias de trabajo derivadas de ella` | el análisis se hace solo sobre una copia de trabajo derivada de la maestra; la maestra no se analiza, y una copia de trabajo alterada se reemplaza con otra derivada de la maestra | Se analiza la copia maestra y se pierde la última copia íntegra. | Mantener dos copias duplica el almacenamiento. Ninguna fuente prohíbe analizar la maestra: SP 800-86 describe su propósito y el patrón lo vuelve regla. | V07 |
| Método de adquisición documentado | `método, herramienta, versión y datos del medio registrados en el manifiesto` | el manifiesto de la adquisición trae el método, la herramienta con su versión y los datos del medio; sin ellos no se acepta | No se puede reproducir ni defender cómo se adquirió la evidencia. | Documentar cada paso agrega trabajo durante la emergencia; se compensa con una plantilla y con el registro automático de la herramienta. La lista exacta de campos es del patrón. | V08 |
| Orden de volatilidad | `primero lo volátil, después el disco` | el plan de adquisición pone los datos volátiles antes que el disco y deja registrada una excepción si no es posible | Se pierde la memoria y el estado de la red al apagar o al adquirir primero el disco. | Capturar primero lo volátil retrasa el aislamiento. La contención y esta prioridad se resuelven en el patrón de Aislamiento reversible, que exige preservar o registrar la excepción. | V09 |
| Huellas en un medio de escritura única | `las huellas se guardan en un almacén de escritura única` | las huellas del original y de las copias se guardan en un almacén de escritura única; una huella ya registrada no se puede reemplazar | Quien altera una copia reemplaza también su huella para que coincida. | Un almacén de escritura única exige un medio o un servicio adecuado y no permite corregir un error de carga; se corrige con una nueva entrada. SP 800-86 se refiere a medios físicos de 2006; el almacén lógico es del patrón. | V10 |
| Herramientas de confianza y versionadas | `herramientas de una lista aprobada, con su versión y su hash verificados` | el análisis usa solo herramientas de una lista aprobada cuyo hash coincide con el registrado, y la herramienta y su versión quedan en el hallazgo | Una herramienta alterada o desconocida falsea el hallazgo o modifica la copia. | Mantener la lista y los hashes de las herramientas cuesta trabajo y retrasa el uso de una herramienta nueva. Ninguna fuente fija una lista aprobada: RFC 3227 pide herramientas de confianza y SP 800-86 registrar la versión. | V11 |
| Hallazgo reproducible por un revisor | `un revisor independiente reproduce el hallazgo con el método registrado` | un hallazgo solo se informa como firme si un revisor distinto del analista lo reprodujo con el método registrado | Un hallazgo que nadie puede reproducir se informa como cierto y se desmorona ante una auditoría o un proceso. | Reproducir cada hallazgo demora el informe; se limita a los hallazgos que sostienen una decisión. **Parcial:** ninguna fuente exige un revisor distinto del analista; es del patrón. | V12 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Custodio de evidencia | [Parámetros del componente](config.yaml) | [Original en solo lectura](Validacion.md#v01)<br>[Verificación de hash](Validacion.md#v02)<br>[Autorización escrita y alcance de la adquisición](Validacion.md#v05)<br>[Bloqueo de escritura y hash del original antes y después](Validacion.md#v06)<br>[Copia maestra y copia de trabajo](Validacion.md#v07)<br>[Método de adquisición documentado](Validacion.md#v08)<br>[Orden de volatilidad](Validacion.md#v09)<br>[Huellas en un medio de escritura única](Validacion.md#v10) |
| Entorno forense aislado | [Parámetros del componente](config.yaml) | [Análisis en entorno aislado](Validacion.md#v03)<br>[Herramientas de confianza y versionadas](Validacion.md#v11) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04) |
| Revisor independiente | [Parámetros del componente](config.yaml) | [Hallazgo reproducible por un revisor](Validacion.md#v12) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_adquisicion_simulada.py`](pruebas/test_adquisicion_simulada.py) | Criterio de V01 a V12 contra un custodio de evidencia simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), con activos, imágenes, copias, huellas, herramientas y revisores sintéticos en memoria, y contra variantes defectuosas de `config.yaml`. No hay disco, memoria, equipo, medio ni herramienta forense reales, y el intento de conexión de V03 es un valor que el simulador bloquea sin abrir ninguna conexión: ninguna prueba toca evidencia real ni notifica a nadie. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1 y datos en memoria
```

## Operación y escenarios de fallo

- Hash que no coincide: se detiene el análisis, se descarta la copia de trabajo y se deriva otra de la maestra; si la maestra tampoco coincide, se investiga antes de seguir.
- Copia dañada: se repite la adquisición desde el original protegido, si sigue disponible.
- Evidencia volátil: capturar primero lo más efímero; si no se puede, queda registrada la excepción.
- Sistema en vivo sin posibilidad de bloqueo de escritura: se documenta la limitación y se registra el hash en el momento de la captura.
- Herramienta nueva: entra a la lista aprobada con su versión y su hash antes de usarse en un caso.
- Hallazgo no reproducible: no se informa como firme; se revisa el método o se descarta.
- Autorización dudosa: no se adquiere hasta aclararla con el área legal.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; SP 800-86, SP 800-61 Rev. 3 y RFC 3227 con su texto. OWASP no aplica: el patrón no es una API ni una aplicación. ISO/IEC 27037 es de pago y no se contrastó; SWGDE y NIST CFTT no se leyeron. RFC 3227 es una fuente no registrada en `sources.json`.
- **Valores:** SHA-256 es un ejemplo de laboratorio. SP 800-86 (2006) nombra MD5 y SHA-1, que el patrón no adopta; el algoritmo es del dominio 08.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real. El simulador comprueba que `config.yaml` active las reglas del patrón, no que un custodio real las cumpla. Quedan manuales el bloqueo real y la custodia del medio (V01), la herramienta de hash (V02), el aislamiento real de red (V03), el registro real (V04), la autorización y su alcance (V05), el bloqueador real (V06), el almacenamiento de las copias (V07), la plantilla del manifiesto (V08), la captura real de memoria (V09), el medio de escritura única (V10), la lista real de herramientas (V11) y la reproducción real (V12).
- **No modelado:** la adquisición de la nube y de dispositivos móviles, el análisis de la memoria y de la red como disciplinas, las bases de hashes de archivos conocidos de SP 800-86 y el informe pericial. La custodia posterior de la evidencia la cubre otro patrón.
- **Dependencia con el dominio 06:** el aislamiento de red del entorno forense. Solo se registra.
- **Dependencia con el dominio 05:** la adquisición en endpoints concretos y su agente. Solo se registra.
- **Dependencia con el dominio 04:** la identidad de los analistas y de los revisores. Solo se registra.
- **Dependencia con el dominio 08:** el algoritmo de hash y la clasificación de la evidencia. Solo se registra.
- **Relación con otros patrones del dominio 12:** Cadena de custodia con hash y acceso registrado custodia la evidencia que este patrón adquiere, y Aislamiento reversible y verificación decide cuándo apagar o aislar el equipo.
- **Citas:** no tuvieron revisión independiente.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.

## Adopción

1. Definir los métodos de adquisición por tipo de activo y el plan de volatilidad.
2. Acordar con el área legal quién autoriza y cómo se nombra el alcance.
3. Preparar el entorno aislado y la lista de herramientas aprobadas con su versión y su hash.
4. Preparar el almacén de escritura única para las huellas.
5. Registrar el método y las herramientas en cada manifiesto.
6. Designar revisores distintos de los analistas.
7. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AU-3, AU-9, AU-9(3), IR-4, SC-7, SC-7(21) y SI-7. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-27; la página de csrc.nist.gov no se leyó.
- [NIST SP 800-86](https://csrc.nist.gov/pubs/sp/800/86/final) (2006): §3.1.2, §3.4, §4.2, §4.2.1, §4.2.2 y §4.3. Se leyeron los pasajes citados del PDF el 2026-12-27.
- [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final): RS.AN-06. Se leyó el pasaje citado del PDF el 2026-12-27.
- [RFC 3227](https://www.rfc-editor.org/rfc/rfc3227) (Evidence Collection and Archiving, 2002; fuente no registrada en sources.json): §2, §2.1, §2.2, §2.3, §3.1 y §5. Se leyó el texto el 2026-12-27.
- [OSA SP-036 Incident Response](../../../../osa/patterns/sp-036.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-036/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta local. Es el equivalente más cercano: trata de la respuesta a incidentes de punta a punta, no solo del análisis forense. Trae T-IR-006 (amenaza interna que exige preservar la evidencia para procesos legales; AU-09, IR-04, PS-04, AU-06) y T-IR-009 (destrucción de evidencia por acciones de contención prematuras; AU-09, IR-04, IR-02, AT-03). Coinciden con este patrón en AU-9 e IR-4.
- Los demás valores (el bloqueo obligatorio, el almacén de escritura única, la lista aprobada de herramientas, el revisor distinto del analista y la verificación antes de cada análisis) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
