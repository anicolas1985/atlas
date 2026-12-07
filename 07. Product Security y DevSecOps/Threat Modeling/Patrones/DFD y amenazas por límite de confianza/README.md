# DFD y amenazas por límite de confianza

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Cada flujo que cruza un límite de confianza se analiza por amenazas y cada amenaza queda ligada a un control y a una prueba.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Modelo de flujos, análisis por límite de confianza, vínculo de amenaza con control y prueba y revisión ante cambios |
| Fuera de alcance | Ejecución de las pruebas y gestión de riesgos corporativos |

## Aplicabilidad

**Úsalo cuando:** los modelos de amenazas se hacen una vez, quedan desactualizados y no se relacionan con controles ni pruebas.

**No lo uses (o adáptalo) cuando:** el sistema es trivial y no cruza límites de confianza.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** El equipo hizo un modelo de amenazas hace dos años. Después se quitó una mitigación pero la amenaza correspondiente sigue marcada como «cubierta». En un incidente se descubre que el modelo mentía: nadie lo había revisado desde entonces.

**La idea.** El equipo mantiene un diagrama de flujos versionado con los límites de confianza. Cada flujo se analiza con un método (STRIDE u otro razonado), y cada amenaza se vincula a un control y a una prueba. Cuando cambia un límite o se retira un control, el modelo se revisa.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se dibuja el DFD**

El equipo identifica procesos, datos y límites de confianza.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph EQ["Equipo de diseño<br/>&nbsp;"]
  A["👤 Equipo de diseño<br/>describe el sistema"]
  DFD[/"🧭 DFD con límites de confianza"/]
 end
 subgraph REV["Revisión de amenazas<br/>&nbsp;"]
  B["🛡️ Revisión de amenazas<br/>método, supuestos"]
 end
 A -->|"F05 · dibujar el DFD"| DFD
 DFD -->|"F01 · modelo de flujos"| B
 style EQ fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style REV fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Equipo de diseño → DFD con límites de confianza | Entrega de diseño | procesos, almacenes, flujos | 🔒 interno | Todo flujo que cruza un límite se identifica |
| F01 | DFD con límites de confianza → Revisión de amenazas | Modelo versionado de activos y flujos | flow_id, source, target, data, boundary | 🔒 interno | El revisor comprueba emisor, datos, protocolo, destino y abuso, y registra supuestos. |

**2. Se analizan las amenazas por flujo**

La revisión aplica STRIDE a cada flujo que cruza un límite.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph EQ["Equipo de diseño<br/>&nbsp;"]
  A["👤 Equipo de diseño<br/>describe el sistema"]
 end
 subgraph REV["Revisión de amenazas<br/>&nbsp;"]
  B["🛡️ Revisión de amenazas<br/>método, supuestos"]
  STR[/"🧱 Análisis STRIDE por flujo"/]
 end
 B -->|"F06 · amenazas por flujo"| STR
 B -->|"F03 · resultado"| A
 style EQ fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style REV fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Revisión de amenazas → Análisis STRIDE por flujo | Análisis | flujo, categoría STRIDE | 🔒 interno | Cada flujo cruzando un límite se analiza |
| F03 | Revisión de amenazas → Equipo de diseño | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Las mitigaciones se registran**

Cada amenaza tiene mitigación, dueño y entrada en el backlog.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph REV["Revisión de amenazas<br/>&nbsp;"]
  B["🛡️ Revisión de amenazas<br/>método, supuestos"]
 end
 subgraph MIT["Registro de mitigaciones<br/>&nbsp;"]
  C[("⚙️ Registro de mitigaciones<br/>control y prueba")]
  BAK[("📋 Backlog de controles")]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · amenaza y control"| C
 C -->|"F07 · crear tareas de mitigación"| BAK
 B -.->|"F04 · decisión y correlación"| L
 style REV fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style MIT fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Revisión de amenazas → Registro de mitigaciones | Registro de amenaza y prueba | threat_id, flow_ref, control, test_ref | 🔒 interno | El dueño vincula el control con una prueba y el riesgo residual. |
| F07 | Registro de mitigaciones → Backlog de controles | Alta de tarea | amenaza, dueño, plazo | 🔒 interno | Cada mitigación tiene dueño |
| F04 | Revisión de amenazas → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟨 Gobierno y decisión · 🟪 Datos. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Equipo de diseño<br/>describe el sistema
 participant n_DFD as 🧭 DFD con límites de confianza
 participant n_B as 🛡️ Revisión de amenazas<br/>método, supuestos
 participant n_STR as 🧱 Análisis STRIDE por flujo
 participant n_C as ⚙️ Registro de mitigaciones<br/>control y prueba
 participant n_BAK as 📋 Backlog de controles
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se dibuja el DFD
 n_A->>n_DFD: F05 · dibujar el DFD
 n_DFD->>n_B: F01 · modelo de flujos
 end
 rect rgb(236,253,245)
 Note over n_A,n_STR: 2. Se analizan las amenazas por flujo
 n_B->>n_STR: F06 · amenazas por flujo
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Las mitigaciones se registran
 n_B->>n_C: F02 · amenaza y control
 n_C->>n_BAK: F07 · crear tareas de mitigación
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
 subgraph S1["1 · Describir"]
  direction TB
  sp1[" "]:::sep
  c1_1["Método de análisis"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Analizar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Cobertura de flujos relevantes"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Mantener"]
  direction TB
  sp3[" "]:::sep
  c3_1["Revisión ante cambios"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Amenazas no analizadas por falta de método"]:::amen
  g1_2["El modelo se desactualiza"]:::amen
  g1_3["Una amenaza marcada como cubierta sin control ni prueba"]:::amen
  g1_4["Se elimina una mitigación pero la amenaza sigue «cubierta»"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SA-8"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · CM-4"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · RA-3"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Describir** — _¿Qué flujos y límites hay?_<br>Si falla: lo no descrito no se analiza.
- **2 · Analizar** — _¿Con qué método?_<br>Si falla: huecos.
- **3 · Mantener** — _¿Sigue siendo cierto?_<br>Si falla: modelo desactualizado.
- **4 · Registrar** — _¿Quién decidió qué?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Describir | Método de análisis | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Analizar | Cobertura de flujos relevantes | [Validacion.md#v03](Validacion.md#v03) |
| 3 · Mantener | Revisión ante cambios | [Validacion.md#v02](Validacion.md#v02) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Amenazas no analizadas por falta de método](Validacion.md#v01) · [El modelo se desactualiza](Validacion.md#v02) · [Una amenaza marcada como cubierta sin control ni prueba](Validacion.md#v03) · [Se elimina una mitigación pero la amenaza sigue «cubierta»](Validacion.md#v02)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SA-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · RA-3](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | R · Repudio | Amenazas no analizadas por falta de método | Método declarado | Método de análisis | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | T · Manipulación | El modelo se desactualiza | Revisión ante cambios de límite | Revisión ante cambios | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | R · Repudio | Una amenaza marcada como cubierta sin control ni prueba | Cada amenaza con control y prueba | Cobertura de flujos relevantes | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Se elimina una mitigación pero la amenaza sigue «cubierta» | Revisión al retirar un control | Revisión ante cambios | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Equipo de diseño → DFD con límites de confianza | Entrega de diseño | procesos, almacenes, flujos | 🔒 interno | Todo flujo que cruza un límite se identifica |
| F01 | DFD con límites de confianza → Revisión de amenazas | Modelo versionado de activos y flujos | flow_id, source, target, data, boundary | 🔒 interno | El revisor comprueba emisor, datos, protocolo, destino y abuso, y registra supuestos. |
| F06 | Revisión de amenazas → Análisis STRIDE por flujo | Análisis | flujo, categoría STRIDE | 🔒 interno | Cada flujo cruzando un límite se analiza |
| F02 | Revisión de amenazas → Registro de mitigaciones | Registro de amenaza y prueba | threat_id, flow_ref, control, test_ref | 🔒 interno | El dueño vincula el control con una prueba y el riesgo residual. |
| F07 | Registro de mitigaciones → Backlog de controles | Alta de tarea | amenaza, dueño, plazo | 🔒 interno | Cada mitigación tiene dueño |
| F03 | Revisión de amenazas → Equipo de diseño | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Revisión de amenazas → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"flow_id": "F-01", "source": "cliente", "target": "api", "boundary": "internet", "threat_id": "T-01", "control": "C-01", "test_ref": "V-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Método de análisis | `STRIDE o razonado` | Revisión de amenazas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-8: Security and Privacy Engineering Principles | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Revisión ante cambios | `al cambiar un límite o un control` | Revisión de amenazas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-4: Impact Analyses | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Cobertura de flujos relevantes | `todos los materiales` | Registro de mitigaciones | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-3: Risk Assessment | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Método de análisis | `STRIDE o razonado` | usar un método declarado (por ejemplo STRIDE) o uno razonado y justificado para el contexto | Análisis arbitrario que deja huecos. | Un método rígido produce listas largas sin priorizar. | V01 |
| Revisión ante cambios | `al cambiar un límite o un control` | el modelo se revisa cuando cambia un límite de confianza o se retira un control | El modelo dice una cosa y el sistema otra. | Revisar cada cambio satura; se limita a lo que altera límites o controles. | V02 |
| Cobertura de flujos relevantes | `todos los materiales` | todo flujo que cruza un límite de confianza o mueve datos sensibles tiene análisis, control y prueba | Flujos importantes sin ninguna mitigación. | Exigir cobertura total a flujos menores crea ruido. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Revisión de amenazas | [Parámetros del componente](config.yaml) | [Método de análisis](Validacion.md#v01)<br>[Revisión ante cambios](Validacion.md#v02) |
| Registro de mitigaciones | [Parámetros del componente](config.yaml) | [Cobertura de flujos relevantes](Validacion.md#v03) |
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

- Cambio urgente sin tiempo de análisis: se revisa después con fecha comprometida.
- Supuesto que deja de cumplirse: reabrir el análisis.
- Amenaza aceptada: la acepta quien asume el riesgo, con fecha de revisión.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Dibujar los flujos y límites.
2. Elegir el método.
3. Ligar amenazas a controles y pruebas.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SA-8: Security and Privacy Engineering Principles. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-4: Impact Analyses. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): RA-3: Risk Assessment. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
