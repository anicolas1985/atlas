# Cobertura de telemetría con denominador verificable

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Una métrica de cobertura solo es creíble si su denominador sale de un inventario verificable, y lo desconocido se muestra y no se cuenta como cero.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Inventario como fuente del denominador, deduplicación, ventana aprobada, umbral de obsolescencia y tablero con faltantes |
| Fuera de alcance | Selección de herramientas de monitoreo |

## Aplicabilidad

**Úsalo cuando:** se informa una cobertura alta sin saber cuántos activos existen realmente, o los activos que no reportan simplemente desaparecen del cálculo.

**No lo uses (o adáptalo) cuando:** no existe un inventario ni una fuente de telemetría.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** El tablero dice que el noventa y ocho por ciento de los servidores tiene el agente instalado. Pero el denominador son solo los servidores que reportaron; los que nunca se registraron no aparecen. La cobertura real era sesenta por ciento.

**La idea.** El inventario y los colectores envían activos y señales de vida. El agregador deduplica por identificador de activo y contrasta la población con la ventana aprobada. El tablero muestra numerador, denominador, fecha de corte y faltantes; lo desconocido no se reemplaza por cero.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se recolecta el inventario y la señal de vida**

Las fuentes y el inventario envían activos con su último contacto.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph FUE["Fuentes<br/>&nbsp;"]
  A["👤 Inventario y colector<br/>activos y heartbeat"]
  INV[("🗂️ Inventario autoritativo<br/>fuente del denominador")]
 end
 subgraph AGR["Agregación de métricas<br/>&nbsp;"]
  B["🛡️ Agregador de métricas<br/>población, ventana, deduplicación"]
 end
 INV -->|"F05 · población esperada"| B
 A -->|"F01 · recolección"| B
 style FUE fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style AGR fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Inventario autoritativo → Agregador de métricas | Exportación de inventario | asset_id, criticidad, dueño | 🔒 interno | El inventario es la única fuente del denominador |
| F01 | Inventario y colector → Agregador de métricas | Exportación de inventario y heartbeat | asset_id, critical, last_seen, source | 🔒 interno | El agregador deduplica asset_id y contrasta población y ventana. |

**2. Se calcula la cobertura**

El agregador deduplica, contrasta la población con la ventana aprobada y marca los activos obsoletos.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph FUE["Fuentes<br/>&nbsp;"]
  A["👤 Inventario y colector<br/>activos y heartbeat"]
 end
 subgraph AGR["Agregación de métricas<br/>&nbsp;"]
  B["🛡️ Agregador de métricas<br/>población, ventana, deduplicación"]
  DED{{"🔁 Deduplicación por asset_id"}}
  VEN[/"📅 Ventana y umbral de obsolescencia"/]
 end
 B -->|"F06 · deduplicar registros"| DED
 B -->|"F07 · aplicar ventana y umbral"| VEN
 B -->|"F03 · resultado"| A
 style FUE fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style AGR fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Agregador de métricas → Deduplicación por asset_id | Proceso interno | asset_id, source | 🔒 interno | Un activo con varios registros se cuenta una vez |
| F07 | Agregador de métricas → Ventana y umbral de obsolescencia | Lectura de parámetros | window, stale_threshold | 🔒 interno | Un activo vencido se marca obsoleto y no cubierto |
| F03 | Agregador de métricas → Inventario y colector | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Se publica sin ocultar lo desconocido**

El tablero muestra numerador, denominador, fecha de corte y faltantes.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph AGR["Agregación de métricas<br/>&nbsp;"]
  B["🛡️ Agregador de métricas<br/>población, ventana, deduplicación"]
 end
 subgraph PUB["Publicación<br/>&nbsp;"]
  C[("⚙️ Tablero ejecutivo<br/>cobertura con faltantes")]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · tablero"| C
 B -.->|"F04 · decisión y correlación"| L
 style AGR fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style PUB fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Agregador de métricas → Tablero ejecutivo | Dataset agregado | metric_id, numerator, denominator, coverage, cutoff | 🔒 interno | El tablero muestra fecha, faltantes y fuente; no sustituye desconocidos por cero. |
| F04 | Agregador de métricas → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟨 Gobierno y decisión · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Inventario y colector<br/>activos y heartbeat
 participant n_INV as 🗂️ Inventario autoritativo<br/>fuente del denominador
 participant n_B as 🛡️ Agregador de métricas<br/>población, ventana, deduplicación
 participant n_DED as 🔁 Deduplicación por asset_id
 participant n_VEN as 📅 Ventana y umbral de obsolescencia
 participant n_C as ⚙️ Tablero ejecutivo<br/>cobertura con faltantes
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se recolecta el inventario y la señal de vida
 n_INV->>n_B: F05 · población esperada
 n_A->>n_B: F01 · recolección
 end
 rect rgb(236,253,245)
 Note over n_A,n_VEN: 2. Se calcula la cobertura
 n_B->>n_DED: F06 · deduplicar registros
 n_B->>n_VEN: F07 · aplicar ventana y umbral
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se publica sin ocultar lo desconocido
 n_B->>n_C: F02 · tablero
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
 subgraph S1["1 · Inventariar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Deduplicación por identificador de activo"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Recolectar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Umbral de obsolescencia contextual"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Calcular"]
  direction TB
  sp3[" "]:::sep
  c3_1["Ventana de medición aprobada"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Publicar"]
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Activos duplicados inflan la cobertura"]:::amen
  g1_2["Una fuente deja de reportar y desaparece del cálculo"]:::amen
  g1_3["Se informa cobertura sin denominador"]:::amen
  g1_4["Se oculta lo desconocido"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CA-7"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · PM-6"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SI-4"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CM-8"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · PM-5"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Inventariar** — _¿Cuántos activos existen?_<br>Si falla: denominador falso.
- **2 · Recolectar** — _¿Quién reporta?_<br>Si falla: fuentes que desaparecen.
- **3 · Calcular** — _¿Con qué ventana?_<br>Si falla: datos mezclados.
- **4 · Publicar** — _¿Qué falta?_<br>Si falla: ocultar lo desconocido.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Inventariar | Deduplicación por identificador de activo | [Validacion.md#v03](Validacion.md#v03) |
| 2 · Recolectar | Umbral de obsolescencia contextual | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Calcular | Ventana de medición aprobada | [Validacion.md#v01](Validacion.md#v01) |
| 4 · Publicar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Activos duplicados inflan la cobertura](Validacion.md#v03) · [Una fuente deja de reportar y desaparece del cálculo](Validacion.md#v02) · [Se informa cobertura sin denominador](Validacion.md#v01) · [Se oculta lo desconocido](Validacion.md#v02)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · CA-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PM-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PM-5](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Activos duplicados inflan la cobertura | Deduplicación por asset_id | Deduplicación por identificador de activo | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F01 | D · Denegación de servicio | Una fuente deja de reportar y desaparece del cálculo | Umbral de obsolescencia | Umbral de obsolescencia contextual | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | R · Repudio | Se informa cobertura sin denominador | Denominador del inventario | Ventana de medición aprobada | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | I · Divulgación de información | Se oculta lo desconocido | Mostrar faltantes | Umbral de obsolescencia contextual | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Inventario autoritativo → Agregador de métricas | Exportación de inventario | asset_id, criticidad, dueño | 🔒 interno | El inventario es la única fuente del denominador |
| F01 | Inventario y colector → Agregador de métricas | Exportación de inventario y heartbeat | asset_id, critical, last_seen, source | 🔒 interno | El agregador deduplica asset_id y contrasta población y ventana. |
| F06 | Agregador de métricas → Deduplicación por asset_id | Proceso interno | asset_id, source | 🔒 interno | Un activo con varios registros se cuenta una vez |
| F07 | Agregador de métricas → Ventana y umbral de obsolescencia | Lectura de parámetros | window, stale_threshold | 🔒 interno | Un activo vencido se marca obsoleto y no cubierto |
| F02 | Agregador de métricas → Tablero ejecutivo | Dataset agregado | metric_id, numerator, denominator, coverage, cutoff | 🔒 interno | El tablero muestra fecha, faltantes y fuente; no sustituye desconocidos por cero. |
| F03 | Agregador de métricas → Inventario y colector | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Agregador de métricas → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"metric_id": "M-01", "numerator": 90, "denominator": 100, "coverage": 0.9, "cutoff": "2030-01-01T00:00:00Z", "unknown": 3}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Ventana de medición aprobada | `aprobada` | Agregador de métricas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-7: Continuous Monitoring; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-6: Measures of Performance | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Umbral de obsolescencia contextual | `según criticidad` | Agregador de métricas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-7: Continuous Monitoring; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-4: System Monitoring | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Deduplicación por identificador de activo | `asset_id` | Agregador de métricas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-8: System Component Inventory; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-5: System Inventory | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Ventana de medición aprobada | `aprobada` | la ventana de medición y la fecha de corte están definidas y aprobadas | Datos de períodos distintos mezclados. | Ventanas muy cortas son ruidosas; muy largas ocultan caídas. | V01 |
| Umbral de obsolescencia contextual | `según criticidad` | un activo que no reporta dentro del umbral se marca como obsoleto y no como cubierto | Activos muertos cuentan como cubiertos. | Un umbral corto genera falsas alarmas; largo oculta caídas. | V02 |
| Deduplicación por identificador de activo | `asset_id` | los registros se deduplican por identificador único de activo | Cobertura inflada por duplicados. | Identificadores inconsistentes requieren conciliación previa. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Agregador de métricas | [Parámetros del componente](config.yaml) | [Ventana de medición aprobada](Validacion.md#v01)<br>[Umbral de obsolescencia contextual](Validacion.md#v02)<br>[Deduplicación por identificador de activo](Validacion.md#v03) |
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

- Activo sin identificador: cuenta como desconocido.
- Fuente caída: se señala, no se descarta.
- Cambio de inventario: se versiona el denominador.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Definir la fuente de verdad del inventario.
2. Aprobar la ventana.
3. Mostrar faltantes en el tablero.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CA-7: Continuous Monitoring. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): PM-6: Measures of Performance. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-4: System Monitoring. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-8: System Component Inventory. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): PM-5: System Inventory. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
