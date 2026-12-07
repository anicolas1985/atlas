# Verificación de modelo antes de carga

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Un modelo descargado solo se carga si su digest, origen, licencia y formato fueron verificados y se evalúa en un entorno acotado.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Verificación de digest, orígenes permitidos, formato sin deserialización insegura y carga en entorno con red restringida |
| Fuera de alcance | Evaluación de calidad del modelo y seguridad de los datos de entrenamiento |

## Aplicabilidad

**Úsalo cuando:** se descargan modelos de repositorios públicos o de terceros y se cargan directamente en producción.

**No lo uses (o adáptalo) cuando:** los modelos se entrenan y almacenan completamente dentro de la organización con controles equivalentes.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un equipo descarga un modelo popular de un repositorio público y lo carga. El archivo usa un formato que ejecuta código al deserializarse, y contiene una puerta trasera que envía los datos de entrada a un servidor externo. Nadie comparó el digest con el publicado ni limitó la red del entorno.

**La idea.** El verificador descarga el artefacto de un origen permitido y comprueba su digest, licencia y formato (rechazando los que ejecutan código al cargar). El modelo se prueba en un entorno sin red hacia el exterior antes de promoverse; el runtime solo carga artefactos identificados y aprobados.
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
  B["🛡️ Verificador y sandbox<br/>digest, formato, licencia"]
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
| F01 | Registro de modelos → Verificador y sandbox | Descarga autenticada de artefacto | model_id, version, digest, format, license_ref | 🔒 interno | El verificador comprueba hash, origen, licencia y formato, y evalúa riesgos antes de cargar. |
| F03 | Verificador y sandbox → Registro de modelos | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se verifica antes de cargarlo**

El verificador comprueba firma y hash, exige un formato sin ejecución de código y lo analiza en un sandbox.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph VER["Verificador y sandbox<br/>&nbsp;"]
  B["🛡️ Verificador y sandbox<br/>digest, formato, licencia"]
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
  B["🛡️ Verificador y sandbox<br/>digest, formato, licencia"]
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

_Zonas: 🟫 Terceros · 🧪 Aislado / recuperación · 🟩 Aplicación. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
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
 participant n_B as 🛡️ Verificador y sandbox<br/>digest, formato, licencia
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

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Elegir el origen"]
  direction TB
  sp1[" "]:::sep
  c1_1["Orígenes permitidos explícitos"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Revisar el formato"]
  direction TB
  sp2[" "]:::sep
  c2_1["Deserialización insegura denegada"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Aislar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Red restringida"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/Validacion.md#v04" "Abrir en el repositorio" _blank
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
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SR-3"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SI-7"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SI-10"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CM-7"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · SC-7"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Elegir el origen** — _¿De dónde viene?_<br>Si falla: modelos de origen desconocido.
- **2 · Revisar el formato** — _¿Ejecuta código al cargar?_<br>Si falla: ejecución de código ajeno.
- **3 · Aislar** — _¿Qué red tiene?_<br>Si falla: exfiltración.
- **4 · Registrar** — _¿Qué modelo se promovió?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Elegir el origen | Orígenes permitidos explícitos | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Revisar el formato | Deserialización insegura denegada | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Aislar | Red restringida | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [El modelo descargado no coincide con el aprobado](Validacion.md#v01) · [Un formato ejecuta código al deserializarse](Validacion.md#v02) · [El modelo envía datos de entrada al exterior](Validacion.md#v03) · [Se carga un modelo de un origen no aprobado](Validacion.md#v01)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SR-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-7](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | El modelo descargado no coincide con el aprobado | Comparar el digest con el aprobado | Orígenes permitidos explícitos | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | E · Elevación de privilegios | Un formato ejecuta código al deserializarse | Rechazar formatos con deserialización insegura | Deserialización insegura denegada | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | I · Divulgación de información | El modelo envía datos de entrada al exterior | Red restringida en el entorno de evaluación y de ejecución | Red restringida | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | S · Suplantación | Se carga un modelo de un origen no aprobado | Orígenes permitidos explícitos | Orígenes permitidos explícitos | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Registro de modelos → Firma y hash del modelo | Descarga | modelo, sha256, firma | 🔒 interno | Se verifica el publicador y el hash |
| F01 | Registro de modelos → Verificador y sandbox | Descarga autenticada de artefacto | model_id, version, digest, format, license_ref | 🔒 interno | El verificador comprueba hash, origen, licencia y formato, y evalúa riesgos antes de cargar. |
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
| Orígenes permitidos explícitos | `lista explícita` | Verificador y sandbox | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-3: Supply Chain Controls and Processes; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7: Software, Firmware, and Information Integrity | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Deserialización insegura denegada | `denegar` | Verificador y sandbox | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-10: Information Input Validation; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-7: Least Functionality | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Red restringida | `sin salida externa` | Runtime de inferencia | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7: Boundary Protection | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Orígenes permitidos explícitos | `lista explícita` | descargar solo de orígenes de una lista aprobada, con digest registrado | Un modelo suplantado o manipulado se acepta. | Una lista rígida retrasa probar modelos nuevos. | V01 |
| Deserialización insegura denegada | `denegar` | rechazar formatos que ejecutan código al cargar; preferir formatos solo de datos | Cargar el modelo ejecuta código del atacante. | Algunos modelos solo existen en formatos inseguros; se convierten en un entorno aislado. | V02 |
| Red restringida | `sin salida externa` | evaluar y ejecutar el modelo sin acceso de red hacia el exterior, salvo lo estrictamente necesario | Un modelo con puerta trasera exfiltra los datos. | Un modelo que necesita recursos externos requiere una excepción acotada. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Verificador y sandbox | [Parámetros del componente](config.yaml) | [Orígenes permitidos explícitos](Validacion.md#v01)<br>[Deserialización insegura denegada](Validacion.md#v02) |
| Runtime de inferencia | [Parámetros del componente](config.yaml) | [Red restringida](Validacion.md#v03) |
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

- Digest no coincide: el modelo no se carga y se investiga el origen.
- Modelo necesario en formato inseguro: conversión en un entorno aislado y nueva verificación.
- Modelo comprometido ya cargado: retirar y revisar la salida de datos.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP Top 10 para LLM no se contrastó (fuente no accesible desde el entorno de redacción); se citan solo NIST y el razonamiento de ingeniería.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Inventariar los modelos en uso.
2. Definir los orígenes permitidos.
3. Aislar la carga y la evaluación.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SR-3: Supply Chain Controls and Processes. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-7: Software, Firmware, and Information Integrity. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-10: Information Input Validation. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-7: Least Functionality. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-7: Boundary Protection. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
