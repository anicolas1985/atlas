# Búsqueda reproducible de actividad anómala

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Una búsqueda proactiva parte de una hipótesis, se ejecuta con consultas de solo lectura y deja sus resultados y limitaciones de forma reproducible.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Hipótesis, consulta versionada de solo lectura, cobertura de datos y distinción entre «sin eventos» y «sin evidencia» |
| Fuera de alcance | Respuesta a incidentes y desarrollo de detecciones permanentes |

## Aplicabilidad

**Úsalo cuando:** se buscan amenazas a mano sin dejar rastro de qué se buscó, con qué datos y qué se concluyó.

**No lo uses (o adáptalo) cuando:** no hay datos de telemetría para buscar.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Una persona busca durante un día señales de un ataque, no encuentra nada y concluye que «no hay actividad». No consultó dos fuentes clave porque estaban caídas, y su consulta no quedó guardada. Meses después nadie sabe qué se cubrió y qué no.

**La idea.** Cada búsqueda parte de una hipótesis y una ventana. La consulta es de solo lectura, se versiona y se ejecuta sobre un conjunto autorizado. El resultado registra cobertura y limitaciones; si faltan fuentes, la conclusión es «no concluyente», no «no hay actividad». Un revisor puede reproducir la consulta.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se plantea la hipótesis**

Qué comportamiento buscar, sobre qué datos y por qué.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph HIP["Hipótesis y catálogo de datos<br/>&nbsp;"]
  A["👤 Hipótesis y catálogo de datos<br/>punto de partida"]
  CAT[("📚 Catálogo de fuentes")]
 end
 subgraph HUN["Analista de hunting<br/>&nbsp;"]
  B["🛡️ Analista de hunting<br/>cobertura, calidad, ventana"]
 end
 A -->|"F05 · datos disponibles para la hipótesis"| CAT
 A -->|"F01 · hipótesis y consulta"| B
 B -->|"F03 · resultado"| A
 style HIP fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style HUN fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Hipótesis y catálogo de datos → Catálogo de fuentes | Consulta de catálogo | fuentes, cobertura | 🔒 interno | Se declara la cobertura |
| F01 | Hipótesis y catálogo de datos → Analista de hunting | Consulta de solo lectura al SIEM | hunt_id, hypothesis, window, source | 🔒 interno | El analista verifica cobertura, calidad, ventana y autorización, y documenta la consulta. |
| F03 | Analista de hunting → Hipótesis y catálogo de datos | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se ejecuta la búsqueda versionada**

La consulta queda versionada y se compara con la línea base.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph HUN["Analista de hunting<br/>&nbsp;"]
  B["🛡️ Analista de hunting<br/>cobertura, calidad, ventana"]
  CON[/"🔬 Consulta versionada"/]
  BAS[("📊 Línea base de actividad normal")]
 end
 B -->|"F06 · versionar la consulta"| CON
 B -->|"F07 · comparar con lo normal"| BAS
 style HUN fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Analista de hunting → Consulta versionada | Control de versión | consulta, parámetros | 🔒 interno | La búsqueda se puede repetir |
| F07 | Analista de hunting → Línea base de actividad normal | Comparación | métricas | 🔒 interno | Una anomalía exige contexto |

**3. Los hallazgos se registran**

Cada hallazgo, también el negativo, queda registrado; lo útil pasa a detección permanente.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph HUN["Analista de hunting<br/>&nbsp;"]
  B["🛡️ Analista de hunting<br/>cobertura, calidad, ventana"]
 end
 subgraph HAL["Registro de hallazgos<br/>&nbsp;"]
  C[("⚙️ Registro de hallazgos<br/>resultado con limitaciones")]
  DET[/"🛡️ Propuesta de detección"/]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · resultado con limitación"| C
 C -->|"F08 · convertir en detección"| DET
 B -.->|"F04 · decisión y correlación"| L
 style HUN fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style HAL fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Analista de hunting → Registro de hallazgos | Resultado con limitación | hunt_id, query_version, matches, coverage, evidence_ref | 🔒 interno | El revisor reproduce la consulta sobre el mismo conjunto; no confunde falta de eventos con ausencia de actividad. |
| F08 | Registro de hallazgos → Propuesta de detección | Propuesta | regla, evidencia | 🔒 interno | Solo con evidencia reproducible |
| F04 | Analista de hunting → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟨 Gobierno y decisión · 🟪 Datos. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Hipótesis y catálogo de datos<br/>punto de partida
 participant n_CAT as 📚 Catálogo de fuentes
 participant n_B as 🛡️ Analista de hunting<br/>cobertura, calidad, ventana
 participant n_CON as 🔬 Consulta versionada
 participant n_BAS as 📊 Línea base de actividad normal
 participant n_C as ⚙️ Registro de hallazgos<br/>resultado con limitaciones
 participant n_DET as 🛡️ Propuesta de detección
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se plantea la hipótesis
 n_A->>n_CAT: F05 · datos disponibles para la hipótesis
 n_A->>n_B: F01 · hipótesis y consulta
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_BAS: 2. Se ejecuta la búsqueda versionada
 n_B->>n_CON: F06 · versionar la consulta
 n_B->>n_BAS: F07 · comparar con lo normal
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Los hallazgos se registran
 n_B->>n_C: F02 · resultado con limitación
 n_C->>n_DET: F08 · convertir en detección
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
 subgraph S1["1 · Plantear"]
  direction TB
  sp1[" "]:::sep
  c1_1["Alcance de datos autorizado"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Consultar sin tocar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Consultas de solo lectura"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Concluir con límites"]
  direction TB
  sp3[" "]:::sep
  c3_1["Fuentes faltantes: no concluyente"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["La búsqueda modifica datos o accede a lo no autorizado"]:::amen
  g1_2["Se usan conjuntos de datos fuera de lo autorizado"]:::amen
  g1_3["Se concluye «sin actividad» sin cobertura suficiente"]:::amen
  g1_4["La búsqueda no se puede reproducir"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AU-9"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · SI-4"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Plantear** — _¿Qué se busca?_<br>Si falla: búsquedas sin rumbo.
- **2 · Consultar sin tocar** — _¿Solo lectura?_<br>Si falla: evidencia alterada.
- **3 · Concluir con límites** — _¿Qué se cubrió?_<br>Si falla: falsas conclusiones.
- **4 · Registrar** — _¿Se puede repetir?_<br>Si falla: sin reproducibilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Plantear | Alcance de datos autorizado | [Validacion.md#v02](Validacion.md#v02) |
| 2 · Consultar sin tocar | Consultas de solo lectura | [Validacion.md#v01](Validacion.md#v01) |
| 3 · Concluir con límites | Fuentes faltantes: no concluyente | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [La búsqueda modifica datos o accede a lo no autorizado](Validacion.md#v01) · [Se usan conjuntos de datos fuera de lo autorizado](Validacion.md#v02) · [Se concluye «sin actividad» sin cobertura suficiente](Validacion.md#v03) · [La búsqueda no se puede reproducir](Validacion.md#v01)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-4](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | La búsqueda modifica datos o accede a lo no autorizado | Consultas de solo lectura | Consultas de solo lectura | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | I · Divulgación de información | Se usan conjuntos de datos fuera de lo autorizado | Alcance de datos autorizado | Alcance de datos autorizado | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | R · Repudio | Se concluye «sin actividad» sin cobertura suficiente | Fuentes faltantes llevan a «no concluyente» | Fuentes faltantes: no concluyente | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | R · Repudio | La búsqueda no se puede reproducir | Consulta versionada y conjunto fijado | Consultas de solo lectura | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Hipótesis y catálogo de datos → Catálogo de fuentes | Consulta de catálogo | fuentes, cobertura | 🔒 interno | Se declara la cobertura |
| F01 | Hipótesis y catálogo de datos → Analista de hunting | Consulta de solo lectura al SIEM | hunt_id, hypothesis, window, source | 🔒 interno | El analista verifica cobertura, calidad, ventana y autorización, y documenta la consulta. |
| F06 | Analista de hunting → Consulta versionada | Control de versión | consulta, parámetros | 🔒 interno | La búsqueda se puede repetir |
| F07 | Analista de hunting → Línea base de actividad normal | Comparación | métricas | 🔒 interno | Una anomalía exige contexto |
| F02 | Analista de hunting → Registro de hallazgos | Resultado con limitación | hunt_id, query_version, matches, coverage, evidence_ref | 🔒 interno | El revisor reproduce la consulta sobre el mismo conjunto; no confunde falta de eventos con ausencia de actividad. |
| F08 | Registro de hallazgos → Propuesta de detección | Propuesta | regla, evidencia | 🔒 interno | Solo con evidencia reproducible |
| F03 | Analista de hunting → Hipótesis y catálogo de datos | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Analista de hunting → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"hunt_id": "H-01", "hypothesis": "uso anómalo de cuenta", "query_version": "1", "matches": 0, "coverage": "parcial"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Consultas de solo lectura | `solo lectura` | Analista de hunting | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: Least Privilege; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: Protection of Audit Information | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Alcance de datos autorizado | `autorizado` | Analista de hunting | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: Access Enforcement | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Fuentes faltantes: no concluyente | `no concluyente` | Analista de hunting | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-4: System Monitoring | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Consultas de solo lectura | `solo lectura` | las consultas de búsqueda no modifican datos; se versionan | La búsqueda altera la evidencia. | Un acceso estrictamente de lectura limita ciertas transformaciones. | V01 |
| Alcance de datos autorizado | `autorizado` | la búsqueda usa solo conjuntos de datos autorizados para ese propósito | Se accede a datos sin base ni autorización. | Un alcance estrecho limita hallazgos. | V02 |
| Fuentes faltantes: no concluyente | `no concluyente` | si falta una fuente requerida, el resultado se marca como no concluyente | Se concluye «no hay actividad» con datos incompletos. | Muchas búsquedas «no concluyentes» frustran; se prioriza la cobertura. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Analista de hunting | [Parámetros del componente](config.yaml) | [Consultas de solo lectura](Validacion.md#v01)<br>[Alcance de datos autorizado](Validacion.md#v02)<br>[Fuentes faltantes: no concluyente](Validacion.md#v03) |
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

- Fuente no disponible: «no concluyente» y se reprograma.
- Hallazgo positivo: pasa a respuesta a incidentes con su evidencia.
- Consulta costosa: se acota la ventana.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Documentar hipótesis y consultas.
2. Garantizar acceso de solo lectura.
3. Registrar cobertura.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-6: Least Privilege. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AU-9: Protection of Audit Information. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-3: Access Enforcement. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-4: System Monitoring. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
