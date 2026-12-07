# Adquisición y análisis de copia verificada

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. La evidencia se adquiere con autorización, se verifica por hash y se analiza siempre sobre una copia de trabajo en un entorno aislado.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Adquisición autorizada, protección del original, verificación de hash, copia de trabajo y entorno de análisis aislado |
| Fuera de alcance | Respuesta técnica y contención del incidente |

## Aplicabilidad

**Úsalo cuando:** se necesita analizar un equipo o una imagen sin alterar la evidencia ni perder su valor probatorio.

**No lo uses (o adáptalo) cuando:** no hay una necesidad de evidencia con valor probatorio.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un analista inicia el análisis directamente sobre el disco original del servidor afectado. Los accesos que realiza alteran las marcas de tiempo y ejecuta una herramienta que escribe en el disco. Después no puede demostrar que el contenido original no cambió: la evidencia pierde su valor.

**La idea.** El custodio verifica la autorización y el método, adquiere una imagen con su hash y protege el original en solo lectura. El análisis se hace sobre una copia de trabajo en un entorno aislado; antes de empezar se verifica que el hash coincida con el manifiesto, y se registran método y herramientas para que otra persona pueda reproducir el hallazgo.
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
| F05 | Custodio → Autorización de adquisición | Verificación | caso, alcance, firmante | 🔒 interno | Sin autorización no se adquiere |

**2. Se adquiere con hash y manifiesto**

La imagen se toma con bloqueo de escritura, y su hash se calcula en origen y destino.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORI["Activo de origen<br/>&nbsp;"]
  A["💻 Activo de laboratorio<br/>origen de la evidencia"]
 end
 subgraph CUS["Custodio de evidencia<br/>&nbsp;"]
  B["🛡️ Custodio<br/>autorización, hash, manifiesto"]
  HSH[("#️⃣ Hash de origen y de copia")]
 end
 A -->|"F01 · adquisición y manifiesto 🔒"| B
 B -->|"F06 · calcular hash de origen y copia"| HSH
 B -->|"F03 · resultado"| A
 style ORI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style CUS fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Activo de laboratorio → Custodio | Adquisición autorizada y manifiesto | case_id, asset_id, image_ref, sha256, acquired_at | 🔒 confidencial | El custodio verifica autorización, método, hash y cadena de custodia, y protege el original. |
| F06 | Custodio → Hash de origen y de copia | Cálculo de hash | sha256, hora | 🔒 interno | Los dos hashes deben coincidir |
| F03 | Custodio → Activo de laboratorio | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Se analiza solo la copia**

El análisis ocurre en un entorno aislado, sobre una copia de trabajo; el original queda intacto.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CUS["Custodio de evidencia<br/>&nbsp;"]
  B["🛡️ Custodio<br/>autorización, hash, manifiesto"]
 end
 subgraph FOR["Entorno forense aislado<br/>&nbsp;"]
  C[("🔬 Copia de trabajo aislada")]
 end
 subgraph OPS["Evidencia protegida<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · copia de trabajo 🔒"| C
 B -.->|"F04 · decisión y correlación"| L
 style CUS fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style FOR fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Custodio → Copia de trabajo aislada | Copia de trabajo y resultado | copy_ref, source_ref, hash_verified, tool_version | 🔒 confidencial | El analista verifica la copia y registra el método; un revisor reproduce el hallazgo. |
| F04 | Custodio → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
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
 participant n_C as 🔬 Copia de trabajo aislada
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_B,n_AUT: 1. Se autoriza la adquisición
 n_B->>n_AUT: F05 · verificar autorización
 end
 rect rgb(236,253,245)
 Note over n_A,n_HSH: 2. Se adquiere con hash y manifiesto
 n_A->>n_B: F01 · adquisición y manifiesto 🔒
 n_B->>n_HSH: F06 · calcular hash de origen y copia
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se analiza solo la copia
 n_B->>n_C: F02 · copia de trabajo 🔒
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
 subgraph S1["1 · Autorizar y adquirir"]
  direction TB
  sp1[" "]:::sep
  c1_1["Verificación de hash"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Proteger el original"]
  direction TB
  sp2[" "]:::sep
  c2_1["Original en solo lectura"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Analizar aislado"]
  direction TB
  sp3[" "]:::sep
  c3_1["Análisis en entorno aislado"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["El original se altera durante la adquisición"]:::amen
  g1_2["No se puede demostrar quién adquirió qué"]:::amen
  g1_3["La copia de trabajo difiere de la adquirida"]:::amen
  g1_4["El análisis filtra datos o toca la red"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · AU-9"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · IR-4"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SI-7"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · SC-7"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Autorizar y adquirir** — _¿Con qué método?_<br>Si falla: adquisiciones sin respaldo.
- **2 · Proteger el original** — _¿Se puede alterar?_<br>Si falla: evidencia sin valor.
- **3 · Analizar aislado** — _¿Dónde se analiza?_<br>Si falla: contaminación.
- **4 · Registrar** — _¿Se puede reproducir?_<br>Si falla: hallazgos sin respaldo.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Autorizar y adquirir | Verificación de hash | [Validacion.md#v02](Validacion.md#v02) |
| 2 · Proteger el original | Original en solo lectura | [Validacion.md#v01](Validacion.md#v01) |
| 3 · Analizar aislado | Análisis en entorno aislado | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [El original se altera durante la adquisición](Validacion.md#v01) · [No se puede demostrar quién adquirió qué](Validacion.md#v02) · [La copia de trabajo difiere de la adquirida](Validacion.md#v02) · [El análisis filtra datos o toca la red](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · AU-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-7](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | El original se altera durante la adquisición | Original en solo lectura | Original en solo lectura | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | R · Repudio | No se puede demostrar quién adquirió qué | Manifiesto con hash y custodia | Verificación de hash | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | T · Manipulación | La copia de trabajo difiere de la adquirida | Verificar el hash antes de analizar | Verificación de hash | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | I · Divulgación de información | El análisis filtra datos o toca la red | Entorno de análisis aislado | Análisis en entorno aislado | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Custodio → Autorización de adquisición | Verificación | caso, alcance, firmante | 🔒 interno | Sin autorización no se adquiere |
| F01 | Activo de laboratorio → Custodio | Adquisición autorizada y manifiesto | case_id, asset_id, image_ref, sha256, acquired_at | 🔒 confidencial | El custodio verifica autorización, método, hash y cadena de custodia, y protege el original. |
| F06 | Custodio → Hash de origen y de copia | Cálculo de hash | sha256, hora | 🔒 interno | Los dos hashes deben coincidir |
| F02 | Custodio → Copia de trabajo aislada | Copia de trabajo y resultado | copy_ref, source_ref, hash_verified, tool_version | 🔒 confidencial | El analista verifica la copia y registra el método; un revisor reproduce el hallazgo. |
| F03 | Custodio → Activo de laboratorio | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Custodio → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"case_id": "C-01", "asset_id": "A-01", "image_ref": "img-01", "sha256": "<redacted>", "copy_ref": "cp-01", "hash_verified": true}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Original en solo lectura | `solo lectura` | Custodio de evidencia | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: Protection of Audit Information; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: Incident Handling | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Verificación de hash | `SHA-256 (ejemplo)` | Custodio de evidencia | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7: Software, Firmware, and Information Integrity | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Análisis en entorno aislado | `aislado` | Entorno forense aislado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7: Boundary Protection | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Original en solo lectura | `solo lectura` | el original se protege contra escritura y no se analiza directamente | El análisis altera la evidencia original. | Un bloqueo de escritura requiere equipo y procedimiento adecuados. | V01 |
| Verificación de hash | `SHA-256 (ejemplo)` | calcular el hash al adquirir y verificarlo antes de cada análisis | No se puede probar la integridad de la evidencia. | Calcular hashes grandes consume tiempo, que se asume. | V02 |
| Análisis en entorno aislado | `aislado` | analizar en un entorno sin red hacia producción, con herramientas versionadas | El análisis contamina o filtra información, o activa malware. | Un aislamiento total dificulta obtener inteligencia externa. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Custodio de evidencia | [Parámetros del componente](config.yaml) | [Original en solo lectura](Validacion.md#v01)<br>[Verificación de hash](Validacion.md#v02) |
| Entorno forense aislado | [Parámetros del componente](config.yaml) | [Análisis en entorno aislado](Validacion.md#v03) |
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

- Hash que no coincide: se detiene el análisis y se investiga.
- Copia dañada: se repite la adquisición desde el original protegido.
- Evidencia volátil: capturar primero lo más efímero.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Definir los métodos de adquisición.
2. Preparar el entorno aislado.
3. Registrar las herramientas y versiones.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AU-9: Protection of Audit Information. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IR-4: Incident Handling. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-7: Software, Firmware, and Information Integrity. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-7: Boundary Protection. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
