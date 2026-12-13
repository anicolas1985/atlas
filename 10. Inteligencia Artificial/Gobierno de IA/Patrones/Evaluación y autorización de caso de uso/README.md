# Evaluación y autorización de caso de uso de IA

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Antes de usar IA para una tarea se evalúa el caso de uso, los datos que tocaría y se autoriza con condiciones y caducidad; no emite opinión jurídica ni afirma cumplimiento.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Intake, clasificación, evaluación de datos e impacto, autorización con condiciones y revisión de casos de uso de IA, incluido el uso no declarado |
| Fuera de alcance | Desarrollo y despliegue del sistema (patrón de gobernanza), seguridad técnica del modelo e interpretación jurídica de cada norma |

## Aplicabilidad

**Úsalo cuando:** equipos de la organización quieren usar IA (propia o de terceros) para tareas con datos de la empresa y hace falta decidir qué se permite, con qué datos y con qué condiciones.

**No lo uses (o adáptalo) cuando:** el uso es personal y no toca datos de la organización, o ya existe un proceso de aprobación equivalente (adaptar en lugar de duplicar).

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un analista pega un contrato de un cliente en un asistente de IA público para resumirlo. Nadie lo autorizó, nadie sabe qué datos salieron y no hay forma de detectarlo. Otro equipo contrata una herramienta de IA con una tarjeta corporativa y la conecta a la base de clientes.

**La idea.** Cada caso de uso se declara, se clasifica por riesgo y por datos y se autoriza con condiciones y fecha de caducidad. Lo que no está autorizado se detecta y se regulariza, y lo autorizado se revisa en fechas fijas.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se declara el caso de uso**

El solicitante declara propósito, datos, proveedor y usuarios.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SOL["Solicitantes<br/>&nbsp;"]
  S(["🧑‍💼 Solicitante del caso de uso"])
 end
 subgraph REG["Registro<br/>&nbsp;"]
  R[("🗂️ Registro de casos de uso")]
 end
 S -->|"F01 · declarar el caso de uso"| R
 style SOL fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style REG fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Solicitante del caso de uso → Registro de casos de uso | Declaración | propósito, datos, proveedor | 🔒 interno | Sin declaración no se usa |

**2. Se evalúa y se recomienda**

Evaluación de datos, impacto y proveedor; la recomendación incluye condiciones.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph REG["Registro<br/>&nbsp;"]
  R[("🗂️ Registro de casos de uso")]
 end
 subgraph GOB["Evaluación y aprobación<br/>&nbsp;"]
  E["⚖️ Evaluación de riesgo y datos"]
  A{{"✅ Autoridad de aprobación"}}
 end
 R -->|"F02 · evaluar datos, impacto y proveedor 🔒"| E
 E -->|"F03 · recomendación con condiciones"| A
 style REG fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style GOB fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Registro de casos de uso → Evaluación de riesgo y datos | Evaluación | clasificación, riesgo | 🔒 interno | Datos sensibles requieren control adicional |
| F03 | Evaluación de riesgo y datos → Autoridad de aprobación | Recomendación | condiciones | 🔒 interno | Las condiciones se verifican |

**3. Se autoriza y se vigila**

La autoridad decide con motivo; el uso no declarado se detecta y vuelve al registro.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph REG["Registro<br/>&nbsp;"]
  R[("🗂️ Registro de casos de uso")]
  L[("🗄️ Registro de decisiones")]
 end
 subgraph GOB["Evaluación y aprobación<br/>&nbsp;"]
  A{{"✅ Autoridad de aprobación"}}
 end
 subgraph DET["Detección<br/>&nbsp;"]
  M[("🔭 Detección de uso no declarado")]
 end
 A -.->|"F04 · autorización"| L
 A -.->|"F05 · decisión y motivo"| L
 M -.->|"F06 · uso no declarado detectado"| R
 style REG fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style GOB fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style DET fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#d97706,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F04 | Autoridad de aprobación → Registro de decisiones | Registro | decisión | ✅ integridad crítica | Queda trazable |
| F05 | Autoridad de aprobación → Registro de decisiones | Registro | motivo, vigencia | 🔒 interno | La vigencia es obligatoria |
| F06 | Detección de uso no declarado → Registro de casos de uso | Alerta | herramienta, usuario | 🔒 interno | Se regulariza o se bloquea |

_Zonas: 🟧 Borde · 🟩 Aplicación · 🟦 Identidad · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F06 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 actor n_S as 🧑‍💼 Solicitante del caso de uso
 participant n_R as 🗂️ Registro de casos de uso
 participant n_L as 🗄️ Registro de decisiones
 participant n_E as ⚖️ Evaluación de riesgo y datos
 participant n_A as ✅ Autoridad de aprobación
 participant n_M as 🔭 Detección de uso no declarado
 rect rgb(224,242,254)
 Note over n_S,n_R: 1. Se declara el caso de uso
 n_S->>n_R: F01 · declarar el caso de uso
 end
 rect rgb(236,253,245)
 Note over n_R,n_A: 2. Se evalúa y se recomienda
 n_R->>n_E: F02 · evaluar datos, impacto y proveedor 🔒
 n_E->>n_A: F03 · recomendación con condiciones
 end
 rect rgb(255,244,229)
 Note over n_R,n_M: 3. Se autoriza y se vigila
 n_A-->>n_L: F04 · autorización
 n_A-->>n_L: F05 · decisión y motivo
 n_M-->>n_R: F06 · uso no declarado detectado
 end
```
<!-- /atlas:secuencia -->

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Declarar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Declaración obligatoria"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Clasificar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Puerta por clase de datos"]:::ctl
  c2_2["Usos prohibidos bloqueados"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Evaluar al proveedor"]
  direction TB
  sp3[" "]:::sep
  c3_1["Revisión del proveedor"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Autorizar con condiciones"]
  direction TB
  sp4[" "]:::sep
  c4_1["Autoridad competente"]:::ctl
  c4_2["Caducidad de la autorización"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 subgraph S5["5 · Detectar y revisar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Monitoreo de uso no declarado"]:::ctl
  c5_2["Registro sin contenido"]:::ctl
  sp5 ~~~ c5_1 ~~~ c5_2
 end
 S1 --> S2 --> S3 --> S4 --> S5
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S5 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/Validacion.md#v07" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Datos sensibles enviados a un proveedor"]:::amen
  g1_2["Usos prohibidos"]:::amen
  g1_3["Autorizaciones sin caducidad"]:::amen
  g1_4["Uso no declarado"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (por tema, sin contrastar)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST AI RMF · Govern y Map"]:::fund
  g2_2["ISO/IEC 42001"]:::fund
  g2_3["Reglamento (UE) 2024/1689"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Declarar** — _¿Quién quiere usar IA, para qué y con qué datos?_<br>Si falla: usos que nadie conoce.
- **2 · Clasificar** — _¿Qué nivel de riesgo y qué datos toca?_<br>Si falla: datos confidenciales llegan a un proveedor sin condiciones.
- **3 · Evaluar al proveedor** — _¿Qué hace el proveedor con los datos?_<br>Si falla: los datos de la empresa entrenan modelos ajenos.
- **4 · Autorizar con condiciones** — _¿Quién decide, con qué condiciones y hasta cuándo?_<br>Si falla: autorizaciones sin responsable ni caducidad.
- **5 · Detectar y revisar** — _¿Qué se usa sin haberse declarado?_<br>Si falla: el uso real se aleja de lo autorizado.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Declarar | Declaración obligatoria | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Clasificar | Puerta por clase de datos | [Validacion.md#v02](Validacion.md#v02) |
|  | Usos prohibidos bloqueados | [Validacion.md#v03](Validacion.md#v03) |
| 3 · Evaluar al proveedor | Revisión del proveedor | [Validacion.md#v02](Validacion.md#v02) |
| 4 · Autorizar con condiciones | Autoridad competente | [Validacion.md#v04](Validacion.md#v04) |
|  | Caducidad de la autorización | [Validacion.md#v05](Validacion.md#v05) |
| 5 · Detectar y revisar | Monitoreo de uso no declarado | [Validacion.md#v06](Validacion.md#v06) |
|  | Registro sin contenido | [Validacion.md#v07](Validacion.md#v07) |

**Riesgos cubiertos:** [Datos sensibles enviados a un proveedor](Validacion.md#v02) · [Usos prohibidos](Validacion.md#v03) · [Autorizaciones sin caducidad](Validacion.md#v05) · [Uso no declarado](Validacion.md#v06)

**Fundamentos (por tema, sin contrastar):** [NIST AI RMF · Govern y Map](README.md#estándares-y-fundamentos-técnicos) · [ISO/IEC 42001](README.md#estándares-y-fundamentos-técnicos) · [Reglamento (UE) 2024/1689](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | R · Repudio | Usos de IA sin declarar ni dueño | Declaración obligatoria con dueño | Declaración obligatoria | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | I · Divulgación de información | Datos confidenciales o personales enviados a un proveedor sin condiciones | Puerta por clase de datos y revisión del proveedor | Puerta por clase de datos; Revisión del proveedor | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Un uso prohibido se tramita como uno ordinario | Bloqueo de usos prohibidos | Usos prohibidos bloqueados | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | R · Repudio | Autorizaciones sin autoridad competente | Decisión por autoridad competente | Autoridad competente | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | E · Elevación de privilegios | Autorización sin caducidad que nadie revisa | Caducidad obligatoria y reevaluación ante cambios | Caducidad de la autorización; Reevaluación ante cambios | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F05 | R · Repudio | Rechazos sin motivo que se repiten | Motivo registrado | Datos excluidos del registro | [V07](Validacion.md#v07) | guía manual, no ejecutado |
| F06 | R · Repudio | Uso de IA que escapa a toda revisión | Monitoreo de uso no declarado y regularización con plazo | Monitoreo de uso no declarado; Plazo de regularización | [V06](Validacion.md#v06) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Solicitante del caso de uso → Registro de casos de uso | Declaración | propósito, datos, proveedor | 🔒 interno | Sin declaración no se usa |
| F02 | Registro de casos de uso → Evaluación de riesgo y datos | Evaluación | clasificación, riesgo | 🔒 interno | Datos sensibles requieren control adicional |
| F03 | Evaluación de riesgo y datos → Autoridad de aprobación | Recomendación | condiciones | 🔒 interno | Las condiciones se verifican |
| F04 | Autoridad de aprobación → Registro de decisiones | Registro | decisión | ✅ integridad crítica | Queda trazable |
| F05 | Autoridad de aprobación → Registro de decisiones | Registro | motivo, vigencia | 🔒 interno | La vigencia es obligatoria |
| F06 | Detección de uso no declarado → Registro de casos de uso | Alerta | herramienta, usuario | 🔒 interno | Se regulariza o se bloquea |
<!-- /atlas:interfaces -->

Ejemplo sintético de la solicitud de un caso de uso (los valores son ficticios):

```json
{"use_case_id": "uc-001", "task": "resumen de contratos", "tool": "<proveedor-redacted>", "data_classes": ["confidencial"], "personal_data": true, "risk_tier": "alto", "expires": "2027-06-30"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Declaración obligatoria | `con dueño y campos mínimos` | Registro de casos de uso | [NIST AI RMF 1.0](https://www.nist.gov/itl/ai-risk-management-framework) · función Govern (correspondencia temática, sin contrastar) | sugerido | identificada, sin contrastar con la cláusula | V01 |
| Puerta por clase de datos | `según nivel de riesgo` | Registro de casos de uso | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V02 |
| Usos prohibidos bloqueados | `lista definida` | Registro de casos de uso | [Reglamento (UE) 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/oj) · prácticas prohibidas (artículo sin contrastar; la aplicabilidad depende del caso) | sugerido | identificada, sin contrastar con la cláusula | V03 |
| Revisión del proveedor | `obligatoria` | Registro de casos de uso | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V02 |
| Autoridad competente | `requerida` | Autorización | [ISO/IEC 42001:2023](https://www.iso.org/standard/81230.html) · roles y autoridad (cláusula sin contrastar) | sugerido | identificada, sin contrastar con la cláusula | V04 |
| Caducidad de la autorización | `365 días` | Autorización | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Reevaluación ante cambios | `activa` | Autorización | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Monitoreo de uso no declarado | `activo` | Detección y registro | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Plazo de regularización | `30 días` | Detección y registro | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Datos excluidos del registro | `contenido de prompts y datos personales` | Detección y registro | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Declaración obligatoria | `con dueño y campos mínimos` | todo uso de IA con datos de la organización se declara con dueño, tarea, herramienta y clases de datos | Usos de IA que nadie conoce. | Fricción para pruebas pequeñas; un camino ligero para casos de bajo riesgo. | V01 |
| Puerta por clase de datos | `según nivel de riesgo` | qué clases de datos permite cada nivel de riesgo; las clases las define la organización | Datos confidenciales o personales llegan a un proveedor sin condiciones. | Una puerta muy cerrada empuja a usos no declarados. | V02 |
| Usos prohibidos bloqueados | `lista definida` | los usos prohibidos por la organización o por la normativa aplicable no se autorizan; la lista la fija el responsable competente | Un uso prohibido se tramita como ordinario. | Una lista demasiado amplia bloquea usos legítimos. | V03 |
| Revisión del proveedor | `obligatoria` | revisar qué hace el proveedor con los datos y exigir que no los use para entrenar sin acuerdo | Los datos de la empresa entrenan modelos ajenos. | Limita las herramientas disponibles. | V02 |
| Autoridad competente | `requerida` | decide un responsable competente; el patrón registra la decisión y no sustituye la asesoría jurídica | Autorizaciones informales sin responsable. | Cuello de botella si hay un solo aprobador. | V04 |
| Caducidad de la autorización | `365 días` | toda autorización caduca y se renueva con revisión; el plazo es criterio del responsable (hipótesis) | Autorizaciones que nadie revisa. | Renovaciones frecuentes consumen tiempo. | V05 |
| Reevaluación ante cambios | `activa` | un cambio de proveedor, de datos o de tarea dispara una nueva evaluación | El uso real se aleja de lo autorizado. | Más evaluaciones; se necesita criterio para cambios menores. | V05 |
| Monitoreo de uso no declarado | `activo` | detectar el uso de herramientas no aprobadas por los canales disponibles, respetando la privacidad y sin leer contenidos | Uso de IA que escapa a toda revisión. | Vigilancia excesiva afecta a la privacidad y a la confianza. | V06 |
| Plazo de regularización | `30 días` | un uso no declarado se regulariza, restringe o prohíbe en un plazo (hipótesis) | Los usos no declarados se mantienen indefinidamente. | Plazos muy cortos empujan a esconder el uso. | V06 |
| Datos excluidos del registro | `contenido de prompts y datos personales` | el registro guarda decisiones, no contenidos de usuarios ni datos personales | El registro se vuelve otra fuga de datos. | Menos contexto: se compensa con referencias al caso. | V07 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Registro de casos de uso | [Declaración y clasificación](config.yaml) | [Declaración obligatoria](Validacion.md#v01)<br>[Datos por clase](Validacion.md#v02)<br>[Usos prohibidos](Validacion.md#v03) |
| Autorización | [Condiciones y caducidad](config.yaml) | [Autoridad competente](Validacion.md#v04)<br>[Caducidad](Validacion.md#v05) |
| Detección y registro | [Monitoreo y campos del registro](config.yaml) | [Uso no declarado](Validacion.md#v06)<br>[Registro sin contenido](Validacion.md#v07) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado: pasa; se comprobó que falla si se relaja un valor. |


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Uso no declarado detectado: se contacta al equipo, se evalúa y se autoriza, se restringe o se prohíbe; no se ignora.
- Caducidad de la autorización: el caso vuelve a revisión; sin renovación, deja de estar autorizado.
- Cambio de proveedor o de datos: dispara una nueva evaluación.
- Autoridad ausente: la decisión queda pendiente; no se asume permitida.

## Riesgo residual y límites

- **Detección parcial:** el uso no declarado solo se detecta por los canales que se vigilan; no existe detección completa.
- **No es asesoría jurídica:** las normas aplicables las interpreta un responsable competente; este patrón registra la decisión.
- **Alcance:** no evalúa la seguridad técnica del modelo ni sustituye el patrón de gobernanza posterior.
- **Valores:** plazos y niveles son hipótesis de laboratorio; referencias sin contrastar; ninguna prueba se ejecutó.
- **Supuestos:** hay un dueño por caso de uso, una autoridad competente y al menos un canal para detectar uso de herramientas no aprobadas.

## Adopción

1. Definir qué es un caso de uso de IA y quién debe declararlo.
2. Definir niveles de riesgo y los datos que cada nivel permite.
3. Crear el registro y el formulario de solicitud.
4. Definir la autoridad de aprobación y las condiciones habituales.
5. Habilitar un canal de detección de uso no declarado (por ejemplo, navegación o compras) respetando la privacidad.
6. Ejecutar los casos de `Validacion.md` sobre un conjunto piloto y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST AI RMF 1.0](https://www.nist.gov/itl/ai-risk-management-framework) (Govern y Map). Correspondencia temática, sin contrastar.
- [ISO/IEC 42001:2023](https://www.iso.org/standard/81230.html): sistema de gestión de IA. Cláusulas no revisadas; no se afirma conformidad.
- [Reglamento (UE) 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/oj): niveles de riesgo de los usos de IA. Artículos no contrastados; la aplicabilidad depende de cada caso.

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
