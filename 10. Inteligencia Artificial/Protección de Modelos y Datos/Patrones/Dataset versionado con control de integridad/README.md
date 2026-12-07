# Dataset versionado con control de integridad

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Los datasets usados para entrenar o consultar un modelo están versionados, autorizados y protegidos contra alteraciones desde su aprobación.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Manifiesto con digest, control de acceso, fijación de versión y retención por propósito |
| Fuera de alcance | Calidad estadística de los datos y privacidad diferencial |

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
  VER[("🏷️ Versión y hash del dataset")]
 end
 subgraph PIP["Pipeline de preparación<br/>&nbsp;"]
  B["🛡️ Pipeline de preparación<br/>autorización, integridad, procedencia"]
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

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Dueño de datos<br/>origen y propósito
 participant n_VER as 🏷️ Versión y hash del dataset
 participant n_B as 🛡️ Pipeline de preparación<br/>autorización, integridad, procedencia
 participant n_PRO as 🧬 Procedencia y linaje
 participant n_CAL as 📊 Controles de calidad<br/>y anomalías
 participant n_C as ⚙️ Entrenamiento o inferencia<br/>versión exacta
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. El dueño entrega una versión del dataset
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

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Autorizar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Lista de control de acceso obligatoria"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Fijar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Versión fijada del dataset"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Limitar la vida"]
  direction TB
  sp3[" "]:::sep
  c3_1["Retención definida por propósito"]:::ctl
  sp3 ~~~ c3_1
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Alteración del dataset tras la aprobación"]:::amen
  g1_2["Acceso al dataset sin autorización"]:::amen
  g1_3["No se sabe qué datos produjeron qué modelo"]:::amen
  g1_4["Los datos se conservan más allá de su propósito"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SI-7"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · SI-12"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Autorizar** — _¿Quién lee y para qué?_<br>Si falla: accesos amplios.
- **2 · Fijar** — _¿Qué versión exacta?_<br>Si falla: datos que cambian en silencio.
- **3 · Limitar la vida** — _¿Hasta cuándo?_<br>Si falla: datos conservados de más.
- **4 · Registrar** — _¿Qué datos produjeron qué modelo?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Autorizar | Lista de control de acceso obligatoria | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Fijar | Versión fijada del dataset | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Limitar la vida | Retención definida por propósito | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Alteración del dataset tras la aprobación](Validacion.md#v02) · [Acceso al dataset sin autorización](Validacion.md#v01) · [No se sabe qué datos produjeron qué modelo](Validacion.md#v02) · [Los datos se conservan más allá de su propósito](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-12](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Alteración del dataset tras la aprobación | Verificar el digest antes de usarlo | Versión fijada del dataset | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F01 | E · Elevación de privilegios | Acceso al dataset sin autorización | Lista de acceso obligatoria | Lista de control de acceso obligatoria | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | R · Repudio | No se sabe qué datos produjeron qué modelo | Registrar la versión usada por ejecución | Versión fijada del dataset | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | I · Divulgación de información | Los datos se conservan más allá de su propósito | Retención por propósito | Retención definida por propósito | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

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
| Lista de control de acceso obligatoria | `obligatoria` | Pipeline de preparación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: Access Enforcement; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: Least Privilege | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Versión fijada del dataset | `fijada por digest` | Entrenamiento o inferencia | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7: Software, Firmware, and Information Integrity; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: Configuration Change Control | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Retención definida por propósito | `por propósito` | Pipeline de preparación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12: Information Management and Retention | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Lista de control de acceso obligatoria | `obligatoria` | cada dataset tiene una lista de quién puede leerlo y para qué propósito | Cualquiera con acceso al almacenamiento modifica o lee los datos. | Listas granulares aumentan la administración. | V01 |
| Versión fijada del dataset | `fijada por digest` | cada ejecución usa una versión exacta con su digest, que se verifica antes de empezar | Se entrena con datos distintos a los aprobados. | Fijar la versión exige un proceso de promoción de datos. | V02 |
| Retención definida por propósito | `por propósito` | cada dataset tiene un plazo de retención ligado a su propósito | Datos conservados sin motivo, con riesgo para la privacidad. | Un plazo corto impide reproducir un entrenamiento antiguo. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Pipeline de preparación | [Parámetros del componente](config.yaml) | [Lista de control de acceso obligatoria](Validacion.md#v01)<br>[Retención definida por propósito](Validacion.md#v03) |
| Entrenamiento o inferencia | [Parámetros del componente](config.yaml) | [Versión fijada del dataset](Validacion.md#v02) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado: pasa; se comprobó que falla si se relaja un valor. |


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Dataset alterado: no se usa; se investiga y se restaura la versión aprobada.
- Dato personal descubierto: tratamiento según privacidad antes de seguir.
- Reentrenamiento urgente: solo con versiones aprobadas.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP Top 10 para LLM no se contrastó (fuente no accesible desde el entorno de redacción); se citan solo NIST y el razonamiento de ingeniería.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Versionar los datasets.
2. Definir listas de acceso.
3. Registrar la versión por ejecución.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-3: Access Enforcement. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-6: Least Privilege. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-7: Software, Firmware, and Information Integrity. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-3: Configuration Change Control. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-12: Information Management and Retention. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
