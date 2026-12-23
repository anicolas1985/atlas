# Evaluación y autorización de caso de uso de IA

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Antes de usar IA para una tarea se evalúa el caso de uso, los datos que tocaría y se autoriza con condiciones y caducidad; no emite opinión jurídica ni afirma cumplimiento.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-23, citas de NIST SP 800-53 (catálogo OSCAL 5.2.0) y de la hoja de Logging de OWASP leídas contra su texto por un agente (ola 3, tanda 3); las cláusulas del NIST AI RMF 1.0 se leyeron en el AI RMF Knowledge Base (airc.nist.gov, fuente no registrada) y quedan como propuesta, sin contrastar con una fuente registrada; el artículo 5 del Reglamento (UE) 2024/1689 se leyó solo en una reproducción no oficial porque eur-lex.europa.eu no devolvió contenido, e ISO/IEC 42001 es una norma de pago: ambos siguen sin contrastar con su fuente oficial; sin revisión humana ni revisión independiente |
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
 subgraph PRV["Proveedor de IA<br/>&nbsp;"]
  V["☁ Proveedor de IA (tercero)"]
 end
 R -->|"F02 · evaluar datos, impacto y proveedor 🔒"| E
 E -->|"F03 · recomendación con condiciones"| A
 E -->|"F07 · consulta de términos y tratamiento de datos del proveedor 🔒"| V
 style REG fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style GOB fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style PRV fill:#f5f5f4,stroke:#78716c,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Registro de casos de uso → Evaluación de riesgo y datos | Evaluación | clasificación, riesgo | 🔒 confidencial | Datos sensibles requieren control adicional |
| F03 | Evaluación de riesgo y datos → Autoridad de aprobación | Recomendación | condiciones | 🔒 interno | Las condiciones se verifican |
| F07 | Evaluación de riesgo y datos → Proveedor de IA (tercero) | Revisión del proveedor | términos de uso, uso de datos para entrenar | 🔒 confidencial | Sin revisión del proveedor no se autoriza |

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
  C[("🛰 Fuentes de señal (navegación, compras)")]
  M[("🔭 Detección de uso no declarado")]
 end
 A -.->|"F04 · autorización"| L
 A -.->|"F05 · decisión y motivo"| L
 M -.->|"F06 · uso no declarado detectado"| R
 C -.->|"F08 · señales de uso de herramientas de IA 🔒"| M
 L -.->|"F09 · aviso de caducidad o de cambio"| R
 style REG fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style GOB fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style DET fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#d97706,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
 linkStyle 3 stroke:#d97706,stroke-width:1.6px
 linkStyle 4 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F04 | Autoridad de aprobación → Registro de decisiones | Registro | decisión | ✅ integridad crítica | Queda trazable |
| F05 | Autoridad de aprobación → Registro de decisiones | Registro | motivo, vigencia | 🔒 interno | La vigencia es obligatoria |
| F06 | Detección de uso no declarado → Registro de casos de uso | Alerta | herramienta, usuario | 🔒 interno | Se regulariza o se bloquea |
| F08 | Fuentes de señal (navegación, compras) → Detección de uso no declarado | Señales | herramienta, usuario, fecha; sin contenido | 🔒 confidencial | Solo metadatos; sin contenidos de prompts |
| F09 | Registro de decisiones → Registro de casos de uso | Aviso | caso, fecha de caducidad, cambio | 🔒 interno | Reabre la evaluación del caso |

_Zonas: 🟧 Borde · 🟩 Aplicación · 🟦 Identidad · ⬜ Observabilidad · 🟫 Terceros. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F09 se detallan en «Detalle de interfaces y datos»._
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
 participant n_C as 🛰 Fuentes de señal (navegación, compras)
 participant n_M as 🔭 Detección de uso no declarado
 participant n_V as ☁ Proveedor de IA (tercero)
 rect rgb(224,242,254)
 Note over n_S,n_R: 1. Se declara el caso de uso
 n_S->>n_R: F01 · declarar el caso de uso
 end
 rect rgb(236,253,245)
 Note over n_R,n_V: 2. Se evalúa y se recomienda
 n_R->>n_E: F02 · evaluar datos, impacto y proveedor 🔒
 n_E->>n_A: F03 · recomendación con condiciones
 n_E->>n_V: F07 · consulta de términos y tratamiento de datos del proveedor 🔒
 end
 rect rgb(255,244,229)
 Note over n_R,n_M: 3. Se autoriza y se vigila
 n_A-->>n_L: F04 · autorización
 n_A-->>n_L: F05 · decisión y motivo
 n_M-->>n_R: F06 · uso no declarado detectado
 n_C-->>n_M: F08 · señales de uso de herramientas de IA 🔒
 n_L-->>n_R: F09 · aviso de caducidad o de cambio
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
  c1_2["Campos mínimos de la solicitud"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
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
  c3_2["Sin entrenamiento con datos de la empresa"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Autorizar con condiciones"]
  direction TB
  sp4[" "]:::sep
  c4_1["Autoridad competente"]:::ctl
  c4_2["Caducidad de la autorización"]:::ctl
  c4_3["Condiciones de la autorización registradas"]:::ctl
  c4_4["Decisión por defecto"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3 ~~~ c4_4
 end
 subgraph S5["5 · Detectar y revisar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Monitoreo de uso no declarado"]:::ctl
  c5_2["Registro sin contenido"]:::ctl
  c5_3["Campos del registro de decisiones"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/Validacion.md#v12" "Abrir en el repositorio" _blank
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
  g1_5["Datos de la empresa usados para entrenar"]:::amen
  g1_6["Casos sin decisión usados como autorizados"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6
 end
 subgraph G2["Fundamentos (NIST SP 800-53 y OWASP Logging con cláusulas leídas; AI RMF propuesto, fuente no registrada; UE e ISO sin contrastar)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST AI RMF · Govern y Map"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CA-6"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CM-4"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · CM-8(3)"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · RA-2"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · SA-9"]:::fund
  g2_8["ISO/IEC 42001 (sin contrastar)"]:::fund
  g2_9["Reglamento (UE) 2024/1689 (sin contrastar con eur-lex)"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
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
|  | Campos mínimos de la solicitud | [Validacion.md#v08](Validacion.md#v08) |
| 2 · Clasificar | Puerta por clase de datos | [Validacion.md#v02](Validacion.md#v02) |
|  | Usos prohibidos bloqueados | [Validacion.md#v03](Validacion.md#v03) |
| 3 · Evaluar al proveedor | Revisión del proveedor | [Validacion.md#v02](Validacion.md#v02) |
|  | Sin entrenamiento con datos de la empresa | [Validacion.md#v11](Validacion.md#v11) |
| 4 · Autorizar con condiciones | Autoridad competente | [Validacion.md#v04](Validacion.md#v04) |
|  | Caducidad de la autorización | [Validacion.md#v05](Validacion.md#v05) |
|  | Condiciones de la autorización registradas | [Validacion.md#v09](Validacion.md#v09) |
|  | Decisión por defecto | [Validacion.md#v10](Validacion.md#v10) |
| 5 · Detectar y revisar | Monitoreo de uso no declarado | [Validacion.md#v06](Validacion.md#v06) |
|  | Registro sin contenido | [Validacion.md#v07](Validacion.md#v07) |
|  | Campos del registro de decisiones | [Validacion.md#v12](Validacion.md#v12) |

**Riesgos cubiertos:** [Datos sensibles enviados a un proveedor](Validacion.md#v02) · [Usos prohibidos](Validacion.md#v03) · [Autorizaciones sin caducidad](Validacion.md#v05) · [Uso no declarado](Validacion.md#v06) · [Datos de la empresa usados para entrenar](Validacion.md#v11) · [Casos sin decisión usados como autorizados](Validacion.md#v10)

**Fundamentos (NIST SP 800-53 y OWASP Logging con cláusulas leídas; AI RMF propuesto, fuente no registrada; UE e ISO sin contrastar):** [NIST AI RMF · Govern y Map](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-8(3)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · RA-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-9](README.md#estándares-y-fundamentos-técnicos) · [ISO/IEC 42001 (sin contrastar)](README.md#estándares-y-fundamentos-técnicos) · [Reglamento (UE) 2024/1689 (sin contrastar con eur-lex)](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | R · Repudio | Usos de IA sin declarar ni dueño | Declaración obligatoria con dueño | Declaración obligatoria | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Declaración a nombre de otra persona o sin los datos que permiten clasificar el caso | Campos mínimos con dueño; la solicitud incompleta no avanza | Campos mínimos de la solicitud | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F02 | I · Divulgación de información | Datos confidenciales o personales enviados a un proveedor sin condiciones | Puerta por clase de datos y revisión del proveedor | Puerta por clase de datos; Revisión del proveedor | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Un uso prohibido se tramita como uno ordinario | Bloqueo de usos prohibidos | Usos prohibidos bloqueados | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F03 | R · Repudio | Autorizaciones sin autoridad competente | Decisión por autoridad competente | Autoridad competente | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F03 | T · Manipulación | Condiciones de la recomendación cambiadas o perdidas antes de la decisión | Las condiciones viajan con la decisión y se registran | Condiciones de la autorización registradas | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F04 | E · Elevación de privilegios | Autorización sin caducidad que nadie revisa | Caducidad obligatoria y reevaluación ante cambios | Caducidad de la autorización; Reevaluación ante cambios | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F04 | E · Elevación de privilegios | Un caso sin decisión se usa como si estuviera autorizado | Denegación por defecto | Decisión por defecto | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F05 | R · Repudio | Decisiones sin responsable, nivel de riesgo ni vigencia que no se pueden reconstruir | Campos mínimos del registro con motivo y caducidad | Campos del registro de decisiones | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F05 | I · Divulgación de información | El registro de decisiones guarda contenido de prompts, datos personales o credenciales | Exclusión de contenidos del registro | Datos excluidos del registro | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F06 | R · Repudio | Uso de IA que escapa a toda revisión | Monitoreo de uso no declarado y regularización con plazo | Monitoreo de uso no declarado; Plazo de regularización | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F07 | I · Divulgación de información | El proveedor usa los datos de la empresa para entrenar sus modelos | Revisión del proveedor y exigencia de no entrenar sin acuerdo | Revisión del proveedor; Sin entrenamiento con datos de la empresa | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F08 | I · Divulgación de información | La detección lee contenidos o vigila más de lo necesario | Monitoreo por metadatos sin guardar contenidos | Monitoreo de uso no declarado; Datos excluidos del registro | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F09 | D · Denegación de servicio | El aviso de caducidad o de cambio no llega al registro de casos de uso y el caso sigue en uso sin reevaluarse | Cada uso se comprueba contra el registro de decisiones, que anota el cambio aunque el aviso se pierda | Reevaluación ante cambios | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) por flujo.** F01 (declaración con la identidad del solicitante), F02 (clases de datos hacia la evaluación), F03 (condiciones hacia la autoridad), F04 y F05 (decisión y su registro, de integridad crítica), F06 (alerta de uso no declarado), F07 (consulta al proveedor, un tercero) y F08 (señales de uso de las personas) cruzan un límite de confianza o llevan identidad, datos o decisiones administrativas, y tienen filas. F09 (aviso de caducidad o de cambio al registro de casos) es el paso que reabre la evaluación: es administrativo y tiene una fila D (V05).

**Cambios respecto de la versión anterior.** Había 6 flujos y 7 filas; ahora hay 9 flujos y 13 filas. F05 era una fila de «rechazos sin motivo» apoyada en el parámetro «Datos excluidos del registro», que no la sostiene: pasó a «Campos del registro de decisiones» (V12) y «Datos excluidos del registro» (V07) quedó en una fila propia sobre el contenido del registro. Se agregaron F07 (consulta al proveedor) y F08 (señales de uso), porque «Revisión del proveedor» y «Monitoreo de uso no declarado» no tenían un flujo que los llevara, y F09 (aviso de caducidad o de cambio), que cierra el ciclo de reevaluación. F09 se declaró primero sin análisis STRIDE; la revisión de la tanda 3 señaló que la razón chocaba con el riesgo residual del propio README, y ahora lleva una fila D, con 14 filas en total. Ningún parámetro ni caso anterior se perdió; los siete casos V01 a V07 conservan su ID.

### Flujos sin análisis STRIDE

Ninguno: los nueve flujos tienen al menos una fila. F09 se declaraba aquí con una razón que no reconocía su riesgo (que el aviso no llegue y un cambio de proveedor pase sin reevaluación); ahora tiene una fila D con el parámetro «Reevaluación ante cambios» y V05, y el simulador prueba que un cambio con el aviso perdido igual impide el uso.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Solicitante del caso de uso → Registro de casos de uso | Declaración | propósito, datos, proveedor | 🔒 interno | Sin declaración no se usa |
| F02 | Registro de casos de uso → Evaluación de riesgo y datos | Evaluación | clasificación, riesgo | 🔒 confidencial | Datos sensibles requieren control adicional |
| F03 | Evaluación de riesgo y datos → Autoridad de aprobación | Recomendación | condiciones | 🔒 interno | Las condiciones se verifican |
| F04 | Autoridad de aprobación → Registro de decisiones | Registro | decisión | ✅ integridad crítica | Queda trazable |
| F05 | Autoridad de aprobación → Registro de decisiones | Registro | motivo, vigencia | 🔒 interno | La vigencia es obligatoria |
| F06 | Detección de uso no declarado → Registro de casos de uso | Alerta | herramienta, usuario | 🔒 interno | Se regulariza o se bloquea |
| F07 | Evaluación de riesgo y datos → Proveedor de IA (tercero) | Revisión del proveedor | términos de uso, uso de datos para entrenar | 🔒 confidencial | Sin revisión del proveedor no se autoriza |
| F08 | Fuentes de señal (navegación, compras) → Detección de uso no declarado | Señales | herramienta, usuario, fecha; sin contenido | 🔒 confidencial | Solo metadatos; sin contenidos de prompts |
| F09 | Registro de decisiones → Registro de casos de uso | Aviso | caso, fecha de caducidad, cambio | 🔒 interno | Reabre la evaluación del caso |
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
| Declaración obligatoria | `con dueño y campos mínimos` | Registro de casos de uso | [NIST AI RMF 1.0 · Govern 1.6](https://www.nist.gov/itl/ai-risk-management-framework) · hay mecanismos para inventariar los sistemas de IA, dotados de recursos según las prioridades de riesgo de la organización. Cobertura parcial: habla de sistemas de IA, no de cada uso que hace un equipo de una herramienta; que todo uso se declare con dueño es criterio del patrón. (propuesta, fuente no registrada: el texto del Core se leyó en airc.nist.gov, prefijo pendiente de aprobación del usuario; sin contrastar con una fuente registrada, y el enlace lleva a la página general del AI RMF, que no contiene la cláusula); [NIST AI RMF 1.0 · Map 1.1](https://www.nist.gov/itl/ai-risk-management-framework) · los propósitos previstos y los contextos de uso se entienden y se documentan. (propuesta, fuente no registrada: el texto del Core se leyó en airc.nist.gov, prefijo pendiente de aprobación del usuario; sin contrastar con una fuente registrada, y el enlace lleva a la página general del AI RMF, que no contiene la cláusula) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V01 |
| Campos mínimos de la solicitud | `tarea, herramienta, clases de datos, datos personales y dueño` | Registro de casos de uso | [NIST AI RMF 1.0 · Map 2.1](https://www.nist.gov/itl/ai-risk-management-framework) · se definen las tareas específicas que el sistema de IA va a apoyar y los métodos para realizarlas. Cobertura parcial: no pide declarar la herramienta, las clases de datos ni si hay datos personales; esa lista es criterio del patrón. (propuesta, fuente no registrada: el texto del Core se leyó en airc.nist.gov, prefijo pendiente de aprobación del usuario; sin contrastar con una fuente registrada, y el enlace lleva a la página general del AI RMF, que no contiene la cláusula); [NIST AI RMF 1.0 · Map 1.1](https://www.nist.gov/itl/ai-risk-management-framework) · los propósitos previstos y los contextos de uso se entienden y se documentan. (propuesta, fuente no registrada: el texto del Core se leyó en airc.nist.gov, prefijo pendiente de aprobación del usuario; sin contrastar con una fuente registrada, y el enlace lleva a la página general del AI RMF, que no contiene la cláusula) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Puerta por clase de datos | `según nivel de riesgo` | Registro de casos de uso | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · categorizar el sistema y la información que procesa, almacena y transmite, documentar el resultado con su fundamento y verificar que el responsable de autorizar revise y apruebe la decisión de categorización. Cobertura parcial: habla de sistemas y no de usos de una herramienta de IA; qué clases de datos admite cada nivel lo define la organización. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST AI RMF 1.0 · Govern 1.3](https://www.nist.gov/itl/ai-risk-management-framework) · hay procesos y prácticas para determinar el nivel de actividades de gestión de riesgo que hace falta según la tolerancia al riesgo de la organización. Cobertura parcial: no define niveles de riesgo ni las clases de datos que permite cada uno. (propuesta, fuente no registrada: el texto del Core se leyó en airc.nist.gov, prefijo pendiente de aprobación del usuario; sin contrastar con una fuente registrada, y el enlace lleva a la página general del AI RMF, que no contiene la cláusula) | sugerido | identificada, sin contrastar con la cláusula | V02 |
| Usos prohibidos bloqueados | `lista definida` | Registro de casos de uso | [Reglamento (UE) 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/oj) · artículo 5, apartado 1: lista prácticas de IA prohibidas (entre otras, técnicas subliminales o manipuladoras, la extracción no dirigida de imágenes faciales, la inferencia de emociones en el trabajo y la educación, la categorización biométrica y la identificación biométrica remota en tiempo real). Sin contrastar con eur-lex.europa.eu, que no devolvió contenido legible el 2026-12-23: se leyó solo en una reproducción no oficial (artificialintelligenceact.eu). La aplicabilidad depende del caso y la lista de usos prohibidos de la organización la fija el responsable competente; [NIST AI RMF 1.0 · Govern 1.1](https://www.nist.gov/itl/ai-risk-management-framework) · los requisitos legales y regulatorios que afectan a la IA se entienden, se gestionan y se documentan. Cobertura parcial: no enumera usos prohibidos; la lista la fija el responsable competente. (propuesta, fuente no registrada: el texto del Core se leyó en airc.nist.gov, prefijo pendiente de aprobación del usuario; sin contrastar con una fuente registrada, y el enlace lleva a la página general del AI RMF, que no contiene la cláusula) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V03 |
| Revisión del proveedor | `obligatoria` | Registro de casos de uso | [NIST AI RMF 1.0 · Govern 6.1](https://www.nist.gov/itl/ai-risk-management-framework) · hay políticas y procedimientos que tratan los riesgos de IA asociados a entidades terceras, incluidos los riesgos de infracción de la propiedad intelectual u otros derechos de un tercero. Cobertura parcial: no nombra el uso de los datos de la empresa para entrenar. (propuesta, fuente no registrada: el texto del Core se leyó en airc.nist.gov, prefijo pendiente de aprobación del usuario; sin contrastar con una fuente registrada, y el enlace lleva a la página general del AI RMF, que no contiene la cláusula); [NIST AI RMF 1.0 · Map 4.1](https://www.nist.gov/itl/ai-risk-management-framework) · se aplican y documentan enfoques para mapear los riesgos tecnológicos y legales de los componentes, incluido el uso de datos o software de terceros. (propuesta, fuente no registrada: el texto del Core se leyó en airc.nist.gov, prefijo pendiente de aprobación del usuario; sin contrastar con una fuente registrada, y el enlace lleva a la página general del AI RMF, que no contiene la cláusula); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · exigir que los proveedores de servicios externos cumplan los requisitos de seguridad y privacidad de la organización, definir y documentar la supervisión y los roles, y monitorear de forma continua el cumplimiento del proveedor. Cobertura parcial: habla de servicios externos en general; revisar qué hace el proveedor con los datos de IA es aplicación del patrón. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | identificada, sin contrastar con la cláusula | V02 |
| Sin entrenamiento con datos de la empresa | `exigido` | Registro de casos de uso | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · exigir que los proveedores de servicios externos cumplan los requisitos de seguridad y privacidad de la organización. Cobertura parcial: no menciona el entrenamiento de modelos; exigir que el proveedor no use los datos de la empresa para entrenar sin acuerdo es un requisito de privacidad que fija la organización. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST AI RMF 1.0 · Map 4.1](https://www.nist.gov/itl/ai-risk-management-framework) · se aplican y documentan enfoques para mapear los riesgos tecnológicos y legales de los componentes, incluido el uso de datos de terceros. Cobertura parcial: habla de datos de terceros que entran al sistema, no de datos de la empresa que salen hacia el proveedor. (propuesta, fuente no registrada: el texto del Core se leyó en airc.nist.gov, prefijo pendiente de aprobación del usuario; sin contrastar con una fuente registrada, y el enlace lleva a la página general del AI RMF, que no contiene la cláusula) | sugerido | identificada, sin contrastar con la cláusula | V11 |
| Autoridad competente | `requerida` | Autorización | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · asignar a un funcionario superior como responsable de autorizar el sistema y asegurar que, antes de iniciar operaciones, acepte los controles comunes y autorice el sistema para operar. Cobertura parcial: habla de autorizar sistemas, no usos de IA; quién es la autoridad competente de cada nivel lo define la organización. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST AI RMF 1.0 · Govern 2.3](https://www.nist.gov/itl/ai-risk-management-framework) · la dirección ejecutiva de la organización asume la responsabilidad de las decisiones sobre los riesgos del desarrollo y el despliegue de sistemas de IA. Cobertura parcial: no dice quién decide un caso de uso concreto ni de qué nivel de riesgo. (propuesta, fuente no registrada: el texto del Core se leyó en airc.nist.gov, prefijo pendiente de aprobación del usuario; sin contrastar con una fuente registrada, y el enlace lleva a la página general del AI RMF, que no contiene la cláusula); [ISO/IEC 42001:2023](https://www.iso.org/standard/81230.html) · roles y autoridad (cláusula sin contrastar: norma de pago, no se leyó su texto) | sugerido | identificada, sin contrastar con la cláusula | V04 |
| Condiciones de la autorización registradas | `registradas con la decisión` | Autorización | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Decisión por defecto | `denegar` | Autorización | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · asegurar que el responsable autorice el sistema para operar antes de iniciar operaciones. Cobertura parcial: no habla de denegar por defecto ni de usos de herramientas de IA; tratar un caso sin decisión como no autorizado es criterio del patrón. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Caducidad de la autorización | `365 días` | Autorización | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · actualizar las autorizaciones con la frecuencia que define la organización. Cobertura parcial: no da un valor: 365 días es hipótesis de laboratorio. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST AI RMF 1.0 · Govern 1.5](https://www.nist.gov/itl/ai-risk-management-framework) · se planifican el monitoreo continuo y la revisión periódica del proceso de gestión de riesgo y sus resultados, con roles definidos y la frecuencia de la revisión. Cobertura parcial: no da un valor ni habla de caducar autorizaciones. (propuesta, fuente no registrada: el texto del Core se leyó en airc.nist.gov, prefijo pendiente de aprobación del usuario; sin contrastar con una fuente registrada, y el enlace lleva a la página general del AI RMF, que no contiene la cláusula) | sugerido | identificada, sin contrastar con la cláusula | V05 |
| Reevaluación ante cambios | `activa` | Autorización | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · analizar los cambios del sistema para determinar sus posibles impactos de seguridad y privacidad antes de implantarlos. Cobertura parcial: habla de cambios del sistema; que un cambio de proveedor, de datos o de tarea reabra la evaluación es criterio del patrón. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Monitoreo de uso no declarado | `activo` | Detección y registro | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · detectar de forma automatizada los componentes no autorizados del sistema. Cobertura parcial: habla de hardware, software y firmware; detectar herramientas de IA no declaradas por navegación o compras es aplicación del patrón. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST AI RMF 1.0 · Govern 1.6](https://www.nist.gov/itl/ai-risk-management-framework) · hay mecanismos para inventariar los sistemas de IA. Cobertura parcial: no pide detectar lo que no está en el inventario. (propuesta, fuente no registrada: el texto del Core se leyó en airc.nist.gov, prefijo pendiente de aprobación del usuario; sin contrastar con una fuente registrada, y el enlace lleva a la página general del AI RMF, que no contiene la cláusula); [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · sección Data to exclude: nunca se registran datos salvo que estén legalmente permitidos; interceptar comunicaciones o monitorear a empleados sin consentimiento puede ser ilegal. Cobertura parcial: se aplica al registro de eventos, no a las señales de navegación o compras; uso de la hoja sujeto a ADR-009 (contrastada con la hoja leída el 2026-12-23) | sugerido | identificada, sin contrastar con la cláusula | V06 |
| Plazo de regularización | `30 días` | Detección y registro | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · tomar las acciones que defina la organización cuando se detectan componentes no autorizados. Cobertura parcial: no da un plazo: 30 días es hipótesis de laboratorio. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Datos excluidos del registro | `contenido de prompts, datos personales y credenciales` | Detección y registro | [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · sección Data to exclude: por lo general no deberían registrarse directamente los datos personales sensibles, la información comercialmente sensible ni las credenciales, sino eliminarse, enmascararse, aplicarles hash o cifrarse. Cobertura parcial: no nombra el contenido de los prompts; uso de la hoja sujeto a ADR-009 (contrastada con la hoja leída el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Campos del registro de decisiones | `timestamp, use_case_id, risk_tier, decision, decided_by_role y expires` | Detección y registro | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · los registros deben permitir establecer qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad asociada. Cobertura parcial: no nombra el nivel de riesgo ni la fecha de caducidad; esos campos son criterio del patrón. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Las referencias al NIST AI RMF 1.0 (funciones Govern y Map) de esta tabla son propuestas con fuente no registrada: el texto del Core se leyó en `airc.nist.gov`, un prefijo que no está en `sources.json` y cuyo registro decide el usuario (ADR-006). Ninguna se marca «contrastada», el enlace lleva a la página general del AI RMF (que no contiene la cláusula) y los parámetros que descansan solo en ellas figuran como hipótesis.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Declaración obligatoria | El AI RMF (Govern 1.6) pide mecanismos para inventariar los sistemas de IA y (Map 1.1) documentar los propósitos y contextos de uso. No habla de cada uso que un equipo hace de una herramienta ni de un dueño: que todo uso se declare con dueño es criterio del patrón |
| Campos mínimos de la solicitud | Map 2.1 pide definir las tareas que el sistema apoyará. No pide declarar la herramienta, las clases de datos ni si hay datos personales: esa lista es criterio del patrón |
| Puerta por clase de datos | **Parcial.** RA-2 pide categorizar el sistema y la información que procesa y que el responsable apruebe la categorización, y Govern 1.3 determinar el nivel de gestión de riesgo según la tolerancia. Ninguno define qué clases admite cada nivel: lo define la organización, y la clase la declara el solicitante (el patrón no la verifica) |
| Usos prohibidos bloqueados | **Parcial.** El artículo 5, apartado 1, del Reglamento (UE) 2024/1689 lista prácticas de IA prohibidas, pero eur-lex.europa.eu no devolvió contenido: se leyó en una reproducción no oficial (artificialintelligenceact.eu) y sigue sin contrastar con la fuente oficial. Govern 1.1 pide entender, gestionar y documentar los requisitos legales; no enumera usos prohibidos. La lista de la organización la fija el responsable competente |
| Revisión del proveedor | Govern 6.1 pide políticas para los riesgos de terceros, Map 4.1 mapear los riesgos del uso de datos o software de terceros y SA-9 exigir a los proveedores externos el cumplimiento de los requisitos de la organización y monitorearlo. Ninguno habla de qué hace el proveedor con los datos de la empresa: revisarlo antes de autorizar es aplicación del patrón |
| Sin entrenamiento con datos de la empresa | SA-9 pide que el proveedor cumpla los requisitos de privacidad de la organización; no menciona el entrenamiento de modelos. Map 4.1 habla de datos de terceros que entran al sistema, no de datos de la empresa que salen. Exigir que no se entrene sin acuerdo es un requisito que fija la organización |
| Autoridad competente | **Parcial.** CA-6 pide un funcionario superior que autorice el sistema antes de operar y Govern 2.3 que la dirección asuma las decisiones sobre riesgos de IA. Ninguno dice quién decide cada caso de uso. La cláusula de ISO/IEC 42001 sigue sin contrastar (norma de pago): el parámetro queda «identificada» |
| Condiciones de la autorización registradas | Sin cláusula: es una hipótesis del patrón (que la decisión lleve sus condiciones). Se prueba en V09 |
| Decisión por defecto | CA-6 pide autorizar antes de iniciar operaciones; no habla de denegar por defecto ni de herramientas de IA. Tratar un caso sin decisión como no autorizado es criterio del patrón |
| Caducidad de la autorización | CA-6 pide actualizar las autorizaciones con la frecuencia que define la organización y Govern 1.5 planificar la revisión periódica con su frecuencia. Ninguno da un valor: 365 días es hipótesis de laboratorio |
| Reevaluación ante cambios | CM-4 pide analizar los cambios del sistema para ver su impacto de seguridad y privacidad antes de implantarlos. Habla de cambios del sistema: que un cambio de proveedor, de datos o de tarea reabra la evaluación es criterio del patrón |
| Monitoreo de uso no declarado | CM-8(3) pide detectar de forma automatizada los componentes no autorizados (hardware, software y firmware) y Govern 1.6 inventariar los sistemas de IA. La hoja de Logging recuerda que monitorear a empleados o interceptar comunicaciones sin base puede ser ilegal. No hay cláusula que fije los canales: se detecta por metadatos, sin leer contenidos, y la base legal la determina el responsable |
| Plazo de regularización | CM-8(3) pide tomar las acciones que defina la organización al detectar componentes no autorizados; no da un plazo. 30 días es hipótesis de laboratorio |
| Datos excluidos del registro | La hoja de Logging nombra los datos personales sensibles, la información comercialmente sensible y las credenciales; no nombra el contenido de los prompts. Uso de la hoja sujeto a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md) |
| Campos del registro de decisiones | AU-3 pide qué, cuándo, dónde, fuente, resultado e identidad; no nombra el nivel de riesgo ni la fecha de caducidad |

«Usos prohibidos bloqueados» descansa solo en el AI RMF sin fuente registrada y en el Reglamento (UE) 2024/1689, que no se contrastó con eur-lex, así que queda como «hipótesis» (ADR-004, punto 1). «Autoridad competente» conserva «identificada» porque cita CA-6, contrastada con el catálogo OSCAL. «Condiciones de la autorización registradas» es otra hipótesis sin cláusula; los valores numéricos (365 y 30 días) siguen siendo hipótesis de laboratorio.

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Declaración obligatoria | `con dueño y campos mínimos` | todo uso de IA con datos de la organización se declara con dueño antes de tramitarse; sin declaración no se evalúa ni se autoriza | Usos de IA que nadie conoce. | Fricción para pruebas pequeñas; un camino ligero para casos de bajo riesgo. | V01 |
| Campos mínimos de la solicitud | `tarea, herramienta, clases de datos, datos personales y dueño` | la solicitud trae tarea, herramienta, clases de datos, si toca datos personales y dueño; sin cualquiera de ellos no avanza | Casos que no se pueden clasificar ni evaluar por falta de datos. | Formularios largos empujan a no declarar; un camino ligero para riesgo mínimo. | V08 |
| Puerta por clase de datos | `según nivel de riesgo` | qué clases de datos permite cada nivel de riesgo; las clases las define la organización y la clase la declara el solicitante | Datos confidenciales o personales llegan a un proveedor sin condiciones. | Una puerta muy cerrada empuja a usos no declarados. | V02 |
| Usos prohibidos bloqueados | `lista definida` | los usos prohibidos por la organización o por la normativa aplicable no se autorizan; la lista la fija el responsable competente | Un uso prohibido se tramita como ordinario. | Una lista demasiado amplia bloquea usos legítimos. | V03 |
| Revisión del proveedor | `obligatoria` | revisar qué hace el proveedor con los datos antes de autorizar; sin revisión no se autoriza | Los datos de la empresa quedan en manos de un proveedor que nadie revisó. | Limita las herramientas disponibles. | V02 |
| Sin entrenamiento con datos de la empresa | `exigido` | no se autoriza un proveedor que use los datos de la empresa para entrenar salvo acuerdo expreso del responsable | Los datos de la empresa entrenan modelos ajenos. | Descarta herramientas gratuitas y planes personales. | V11 |
| Autoridad competente | `requerida` | decide un responsable competente; el patrón registra la decisión y no sustituye la asesoría jurídica | Autorizaciones informales sin responsable. | Cuello de botella si hay un solo aprobador. | V04 |
| Condiciones de la autorización registradas | `registradas con la decisión` | la autorización lleva las condiciones de uso con que se concedió (datos permitidos, proveedor, alcance) y quedan en el registro de decisiones | Se usa la herramienta fuera de lo que se autorizó y nadie puede mostrar qué se autorizó. | Condiciones muy detalladas se vuelven imposibles de verificar. | V09 |
| Decisión por defecto | `denegar` | un caso sin decisión de la autoridad se trata como no autorizado, nunca como permitido | Casos pendientes que se usan como si estuvieran aprobados. | Equipos detenidos mientras espera la autoridad: se acota con un plazo de atención (hipótesis). | V10 |
| Caducidad de la autorización | `365 días` | toda autorización caduca y se renueva con revisión; el plazo es criterio del responsable (hipótesis de laboratorio) | Autorizaciones que nadie revisa. | Renovaciones frecuentes consumen tiempo. | V05 |
| Reevaluación ante cambios | `activa` | un cambio de proveedor, de datos o de tarea dispara una nueva evaluación | El uso real se aleja de lo autorizado. | Más evaluaciones; se necesita criterio para cambios menores. | V05 |
| Monitoreo de uso no declarado | `activo` | detectar el uso de herramientas no aprobadas por los canales disponibles (metadatos de navegación o compras), sin leer contenidos y con base legal | Uso de IA que escapa a toda revisión. | Vigilancia excesiva afecta a la privacidad y a la confianza. | V06 |
| Plazo de regularización | `30 días` | un uso no declarado se regulariza, restringe o prohíbe dentro de un plazo acotado (30 días, hipótesis de laboratorio) | Los usos no declarados se mantienen indefinidamente. | Plazos muy cortos empujan a esconder el uso. | V06 |
| Datos excluidos del registro | `contenido de prompts, datos personales y credenciales` | el registro guarda decisiones, no contenidos de usuarios, datos personales ni credenciales | El registro se vuelve otra fuga de datos. | Menos contexto: se compensa con referencias al caso. | V07 |
| Campos del registro de decisiones | `timestamp, use_case_id, risk_tier, decision, decided_by_role y expires` | cada decisión se registra con fecha, caso, nivel de riesgo, decisión, rol que decide y caducidad | Decisiones que no se pueden reconstruir ni auditar. | Más campos aumentan el costo de registrar y el riesgo de guardar datos de más. | V12 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Registro de casos de uso | [Declaración y clasificación](config.yaml) | [Declaración obligatoria](Validacion.md#v01)<br>[Datos por clase y proveedor](Validacion.md#v02)<br>[Usos prohibidos](Validacion.md#v03)<br>[Campos mínimos](Validacion.md#v08)<br>[Sin entrenamiento con datos](Validacion.md#v11) |
| Autorización | [Condiciones, caducidad y decisión por defecto](config.yaml) | [Autoridad competente](Validacion.md#v04)<br>[Caducidad y cambios](Validacion.md#v05)<br>[Condiciones registradas](Validacion.md#v09)<br>[Denegación por defecto](Validacion.md#v10) |
| Detección y registro | [Monitoreo y campos del registro](config.yaml) | [Uso no declarado](Validacion.md#v06)<br>[Registro sin contenido](Validacion.md#v07)<br>[Campos del registro](Validacion.md#v12) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado. El script define 37 verificaciones (18 reglas, 15 de parámetro a caso y 4 de coherencia); se prevé que cada copia con un valor relajado, una por regla, haga fallar una regla (18 de 18). |
| [`pruebas/test_evaluacion_simulada.py`](pruebas/test_evaluacion_simulada.py) | Escrito a mano, no generado. Levanta un servicio de evaluación y autorización simulado en 127.0.0.1 (registro de casos, evaluación, autorización, uso, cambios, señales de detección y registro de decisiones) que lee `config.yaml`; la matriz de clases de datos por nivel, la lista de tareas prohibidas, el directorio de identidades con su rol y el reloj (un número de días que la prueba mueve) son datos de la prueba; el servicio deriva el uso prohibido de la tarea declarada, toma el rol del token y no del cuerpo, anota los cambios en el registro de decisiones aunque el aviso se pierda y filtra señales y contexto con la lista de exclusión. Comprueba por HTTP el criterio de V01 a V12; cada prueba exige que las variantes defectuosas (sin declaración o sin dueño, campos mínimos incompletos, sin puerta por clase de datos o sin revisión del proveedor, tarea prohibida sin bloqueo, sin autoridad competente, caducidad sin tope, sin reevaluación ante cambios, monitoreo apagado, plazo sin tope o señales con contenido, registro con contenidos o con contexto sin filtrar, autorización sin condiciones, denegación por defecto cambiada, proveedor que entrena sin acuerdo, evento sin campos) incumplan el criterio. | Propuesto, sintético, no ejecutado. El script define el conjunto conforme, que debe cumplir el criterio de cada caso, y 24 variantes defectuosas, cada una de las cuales debe incumplirlo, más la comprobación de que el servicio escucha solo en 127.0.0.1. No evalúa ninguna herramienta de IA, no verifica la clase de datos que declara el solicitante y no prueba ningún sistema de gestión de casos ni de detección real. |

Casos que siguen en parte manuales contra un entorno real (modo «Parcial»): quién es la autoridad competente y cómo firma (V04), qué usos están prohibidos según el responsable y la normativa (V03), qué dicen los términos reales del proveedor (V02 y V11), los canales reales de detección y su base legal (V06) y el almacén real del registro de decisiones (V07 y V12). En V01, V05, V08, V09 y V10 queda manual la comprobación en la herramienta real de gestión de casos. No se ejecutó nada contra un entorno real.


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_evaluacion_simulada.py -v   # offline, servicio simulado en 127.0.0.1

```

## Operación y escenarios de fallo

- Uso no declarado detectado: se contacta al equipo, se evalúa y se autoriza, se restringe o se prohíbe; no se ignora.
- Caducidad de la autorización: el caso vuelve a revisión; sin renovación, deja de estar autorizado.
- Cambio de proveedor o de datos: dispara una nueva evaluación y suspende el uso hasta que termine (V05).
- Proveedor que entrena con los datos de la empresa: no se autoriza sin acuerdo expreso (V11).
- Caso sin decisión: se niega el uso; no se asume permitido (V10).
- Autoridad ausente: la decisión queda pendiente; no se asume permitida (V04 y V10).

## Riesgo residual y límites

- **Detección parcial:** el uso no declarado solo se detecta por los canales que se vigilan; no existe detección completa.
- **No es asesoría jurídica:** las normas aplicables las interpreta un responsable competente; este patrón registra la decisión.
- **Alcance:** no evalúa la seguridad técnica del modelo ni sustituye el patrón de gobernanza posterior.
- **Clase de datos declarada:** la clase de datos la declara el solicitante y el patrón no la verifica; un caso subdeclarado pasa la puerta. Verificarla es de otro patrón (clasificación de datos, dominio 05).
- **Marcos sin contrastar con su fuente oficial:** el artículo 5 del Reglamento (UE) 2024/1689 se leyó en una reproducción no oficial porque eur-lex.europa.eu no devolvió contenido el 2026-12-23; ISO/IEC 42001 es una norma de pago. Sus citas siguen «sin contrastar» y no se afirma cumplimiento. La aplicabilidad del Reglamento depende de cada caso.
- **Detección y privacidad:** el monitoreo trabaja con metadatos y no con contenidos; la base legal para vigilar a las personas la determina el responsable competente (la hoja de Logging advierte que monitorear empleados sin base puede ser ilegal).
- **Reevaluación sin aviso:** si el aviso de cambio (F09) no llega, el uso se bloquea igual porque cada uso se comprueba contra el registro de decisiones (V05); lo que no cubre el patrón es un cambio de proveedor que nadie declara ni registra: no dispara la reevaluación.
- **Valores:** 365 y 30 días son hipótesis de laboratorio; las cláusulas leídas piden revisar con una frecuencia definida por la organización y no dan valores. Ninguna prueba se ejecutó contra un entorno real y el servicio simulado es un modelo.
- **Parámetros compartidos con otros patrones:** «Campos del registro de decisiones» y «Datos excluidos del registro» se repiten, con el mismo valor, en varios patrones y aportan 2 de los 15 parámetros de este; los otros 13 son propios del patrón. Cada uno tiene su amenaza, su flujo y su caso aquí, pero la hoja de Error Handling y la de Logging de OWASP hablan de aplicaciones web y de registros en general, y su uso como fuente sigue abierto en ADR-009; hasta que se decida, esos parámetros no deben leerse como profundidad propia del patrón.
- **`Baseline.md` y `contrato.json`:** son el material original; `contrato.json` numera sus flujos y pruebas con otro criterio que `arquitectura.json` y `casos.json`. No se alinearon para no romper sus enlaces e IDs.
- **Supuestos:** hay un dueño por caso de uso, una autoridad competente y al menos un canal para detectar uso de herramientas no aprobadas.

## Adopción

1. Definir qué es un caso de uso de IA y quién debe declararlo.
2. Definir niveles de riesgo y los datos que cada nivel permite.
3. Crear el registro y el formulario de solicitud.
4. Definir la autoridad de aprobación y las condiciones habituales.
5. Habilitar un canal de detección de uso no declarado (por ejemplo, navegación o compras) respetando la privacidad.
6. Definir qué se registra de cada decisión (caso, nivel de riesgo, decisión, rol que decide y caducidad) y qué no (prompts, datos personales, credenciales).
7. Exigir en los contratos con proveedores que no entrenen con los datos de la empresa sin acuerdo expreso.
8. Ejecutar los casos de `Validacion.md` sobre un conjunto piloto y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST AI RMF 1.0](https://www.nist.gov/itl/ai-risk-management-framework): funciones Govern y Map. Propuesta, fuente no registrada: Govern 1.1, 1.3, 1.5, 1.6, 2.3 y 6.1; Map 1.1, 2.1 y 4.1 se leyeron el 2026-12-23 en el texto del Core publicado en el AI RMF Knowledge Base del NIST (`airc.nist.gov`, que no es un prefijo registrado) y no se marcan contrastadas. La página del NIST enlazada no contiene el texto de las cláusulas. Para contrastarlas hace falta que el usuario apruebe el prefijo `https://airc.nist.gov/`.
- [ISO/IEC 42001:2023](https://www.iso.org/standard/81230.html): sistema de gestión de IA. Norma de pago: no se leyó su texto, las cláusulas no se contrastaron y no se afirma conformidad.
- [Reglamento (UE) 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/oj): artículo 5, prácticas de IA prohibidas. eur-lex.europa.eu no devolvió contenido legible; el artículo se leyó en una reproducción no oficial (artificialintelligenceact.eu), por lo que sigue sin contrastar con la fuente oficial. Aplicabilidad según cada caso.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AU-3, CA-6, CM-4, CM-8(3), RA-2 y SA-9. Texto contrastado con el catálogo OSCAL 5.2.0.
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): «Data to exclude». Uso sujeto a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md).
- [OSA SP-045 AI Governance and Responsible AI](../../../../osa/patterns/sp-045.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-045/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)), patrón vecino. La tarjeta lista amenazas con sus controles NIST, sin cláusulas. Correspondencia en parte: T-AIG-011 (incumplimiento regulatorio; RA-08, RA-03, PM-09) con «Usos prohibidos bloqueados» (V03) y T-AIG-004 (despliegue sin evaluación ni puerta de aprobación; RA-08, CM-03, AC-05) con «Autoridad competente» (V04). Las demás amenazas de la tarjeta (sesgo, envenenamiento, deriva, supervisión) son del patrón de gobernanza. Correspondencia orientativa.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Current/Target/GAP corporativos no establecidos.
