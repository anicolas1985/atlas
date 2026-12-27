# Búsqueda reproducible de actividad anómala

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Una búsqueda proactiva parte de una hipótesis, se ejecuta con consultas de solo lectura y deja sus resultados y limitaciones de forma reproducible.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-26, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Hipótesis, consulta versionada de solo lectura, cobertura de datos y distinción entre «sin eventos» y «sin evidencia» |
| Alcance ampliado (versión 0.2) | Huella de la consulta, ventana explícita, tope de ventana y de tiempo, línea base con período mínimo, revisión independiente, propuesta de detección con evidencia reproducible, respuesta mínima, nueve campos del evento y registro de solo anexar |
| Fuera de alcance | Respuesta a incidentes y desarrollo de detecciones permanentes |
| Fuera de alcance ampliado (versión 0.2) | El SIEM, las fuentes y el control de versiones reales; la construcción y el despliegue de reglas de detección (capacidad Detection Engineering); la inteligencia de amenazas que origina la hipótesis (capacidad Threat Intelligence); la elección de técnicas de ATT&CK |

## Aplicabilidad

**Úsalo cuando:** se buscan amenazas a mano sin dejar rastro de qué se buscó, con qué datos y qué se concluyó.

**No lo uses (o adáptalo) cuando:** no hay datos de telemetría para buscar.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Una persona busca durante un día señales de un ataque, no encuentra nada y concluye que «no hay actividad». No consultó dos fuentes clave porque estaban caídas, y su consulta no quedó guardada. Meses después nadie sabe qué se cubrió y qué no.

**La idea.** Cada búsqueda parte de una hipótesis y una ventana explícita. La consulta es de solo lectura, se versiona con una huella y se ejecuta sobre un conjunto autorizado, con tope de costo. El resultado registra cobertura y limitaciones; si faltan fuentes o línea base, la conclusión es «no concluyente», no «no hay actividad». Otra persona reproduce la consulta, y solo lo reproducido pasa a detección.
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
  B["🛡 Analista de hunting<br/>cobertura, calidad, ventana"]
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

La consulta queda versionada, se ejecuta en el SIEM con tope y se compara con la línea base.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph HUN["Analista de hunting<br/>&nbsp;"]
  B["🛡 Analista de hunting<br/>cobertura, calidad, ventana"]
  CON[/"🔬 Consulta versionada"/]
  BAS[("📊 Línea base de actividad normal")]
 end
 subgraph SIE["Plataforma de datos de seguridad<br/>&nbsp;"]
  SIM[("🗂 SIEM de solo lectura<br/>eventos de las fuentes")]
 end
 B -->|"F09 · ejecutar la consulta 🔒"| SIM
 B -->|"F06 · versionar la consulta"| CON
 B -->|"F07 · comparar con lo normal"| BAS
 style HUN fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style SIE fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F09 | Analista de hunting → SIEM de solo lectura | Consulta con la cuenta de búsqueda | hunt_id, query_version, source, window, cost_estimate_s | 🔒 confidencial | El SIEM aplica los permisos de la cuenta de búsqueda y el tope de ventana y de tiempo antes de ejecutar. |
| F06 | Analista de hunting → Consulta versionada | Control de versión | consulta, parámetros, versión, huella | 🔒 interno | La búsqueda se puede repetir |
| F07 | Analista de hunting → Línea base de actividad normal | Comparación | métricas, versión de la línea base, días de datos | 🔒 interno | Una anomalía exige contexto |

**3. Los hallazgos se registran**

Cada hallazgo, también el negativo, queda registrado y revisado por otra persona; lo útil pasa a detección permanente.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph HUN["Analista de hunting<br/>&nbsp;"]
  B["🛡 Analista de hunting<br/>cobertura, calidad, ventana"]
  REV["🔎 Revisor independiente<br/>reproduce la consulta"]
 end
 subgraph HAL["Registro de hallazgos<br/>&nbsp;"]
  C[("⚙ Registro de hallazgos<br/>resultado con limitaciones")]
  DET[/"🛡 Propuesta de detección"/]
 end
 subgraph REG["Registro<br/>&nbsp;"]
  L[("🗄 Registro protegido")]
 end
 B -->|"F02 · resultado con limitación"| C
 REV -->|"F10 · revisión independiente"| C
 C -->|"F08 · convertir en detección"| DET
 B -.->|"F04 · decisión y correlación"| L
 style HUN fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style HAL fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 style REG fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Analista de hunting → Registro de hallazgos | Resultado con limitación | hunt_id, query_version, query_hash, matches, coverage, evidence_ref | 🔒 interno | El revisor reproduce la consulta sobre el mismo conjunto; no confunde falta de eventos con ausencia de actividad. |
| F10 | Revisor independiente → Registro de hallazgos | Reproducción de la consulta | hunt_id, query_version, reviewer_ref, reproduced | 🔒 interno | El registro compara al revisor con el autor y la huella reproducida con la original. |
| F08 | Registro de hallazgos → Propuesta de detección | Propuesta | regla, evidencia, falsos positivos, estado | 🔒 interno | Solo con evidencia reproducible |
| F04 | Analista de hunting → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, hunt_id, query_version, coverage | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟨 Gobierno y decisión · ⬜ Observabilidad · 🟪 Datos. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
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
 participant n_B as 🛡 Analista de hunting<br/>cobertura, calidad, ventana
 participant n_CON as 🔬 Consulta versionada
 participant n_BAS as 📊 Línea base de actividad normal
 participant n_REV as 🔎 Revisor independiente<br/>reproduce la consulta
 participant n_SIM as 🗂 SIEM de solo lectura<br/>eventos de las fuentes
 participant n_C as ⚙ Registro de hallazgos<br/>resultado con limitaciones
 participant n_DET as 🛡 Propuesta de detección
 participant n_L as 🗄 Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se plantea la hipótesis
 n_A->>n_CAT: F05 · datos disponibles para la hipótesis
 n_A->>n_B: F01 · hipótesis y consulta
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_SIM: 2. Se ejecuta la búsqueda versionada
 n_B->>n_SIM: F09 · ejecutar la consulta 🔒
 n_B->>n_CON: F06 · versionar la consulta
 n_B->>n_BAS: F07 · comparar con lo normal
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Los hallazgos se registran
 n_B->>n_C: F02 · resultado con limitación
 n_REV->>n_C: F10 · revisión independiente
 n_C->>n_DET: F08 · convertir en detección
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una búsqueda reproducible

Una persona del equipo plantea una hipótesis, por ejemplo un uso inusual de una cuenta administrativa, y declara las fuentes y la ventana en UTC (F05, F01). El analista versiona la consulta y guarda su huella (F06), y la ejecuta en el SIEM con una cuenta de solo lectura, con el alcance autorizado y con el tope de ventana y de tiempo (F09). Compara el resultado con una línea base de al menos 14 días (F07). Si falta una fuente o su retención no cubre la ventana, el resultado es «no concluyente»; solo con las fuentes completas y sin coincidencias se registra «sin coincidencias» (F02). Otra persona reproduce la consulta sobre el mismo conjunto y compara la huella (F10). Solo con esa revisión y con los falsos positivos declarados, el hallazgo pasa como propuesta experimental a quien construye detecciones (F08). El origen recibe la decisión y un código de motivo (F03), y cada búsqueda deja un evento con nueve campos, sin valores de los eventos, en un registro de solo anexar (F04).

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
  c1_2["Ventana de tiempo explícita"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Consultar sin tocar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Consultas de solo lectura"]:::ctl
  c2_2["Tope de ventana y de tiempo de consulta"]:::ctl
  c2_3["Consulta versionada con huella"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3
 end
 subgraph S3["3 · Concluir con límites"]
  direction TB
  sp3[" "]:::sep
  c3_1["Fuentes faltantes: no concluyente"]:::ctl
  c3_2["Línea base con período y versión"]:::ctl
  c3_3["Revisor independiente"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
 end
 subgraph S4["4 · Registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Detección solo con evidencia reproducible"]:::ctl
  c4_2["Respuesta mínima al origen"]:::ctl
  c4_3["Campos del evento de búsqueda"]:::ctl
  c4_4["Datos excluidos del registro"]:::ctl
  c4_5["Registro de hallazgos de solo anexar"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3 ~~~ c4_4 ~~~ c4_5
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_5 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v12" "Abrir en el repositorio" _blank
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
  g1_3["Las búsquedas del mismo tema usan ventanas distintas y no se pueden comparar"]:::amen
  g1_4["La cuenta de búsqueda escribe o borra datos del SIEM"]:::amen
  g1_5["La cuenta de búsqueda lee un conjunto que no corresponde a la hipótesis"]:::amen
  g1_6["Una consulta sin tope agota el SIEM"]:::amen
  g1_7["Se concluye «sin actividad» sin cobertura suficiente"]:::amen
  g1_8["La búsqueda no se puede reproducir"]:::amen
  g1_9["Una anomalía se declara con una línea base que no alcanza"]:::amen
  g1_10["El hallazgo copia valores sensibles de los eventos"]:::amen
  g1_11["El autor revisa su propia búsqueda y un error pasa sin control"]:::amen
  g1_12["Una regla sin evidencia reproducible ni falsos positivos conocidos pasa a la detección permanente"]:::amen
  g1_13["La respuesta revela por qué falló la validación"]:::amen
  g1_14["No se puede demostrar qué búsqueda se hizo, con qué consulta y con qué cobertura"]:::amen
  g1_15["El registro guarda credenciales o tokens"]:::amen
  g1_16["Se modifica o borra un hallazgo o un evento ya registrado"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14 ~~~ g1_15 ~~~ g1_16
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-92 y SP 800-61 Rev.3, MITRE ATT&CK y Sigma con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AU-9"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · SI-4"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · AU-11"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_15 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_16 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Plantear** — _¿Qué se busca, con qué ventana?_<br>Si falla: búsquedas sin rumbo y sin comparación.
- **2 · Consultar sin tocar** — _¿Solo lectura y con tope?_<br>Si falla: evidencia alterada o SIEM agotado.
- **3 · Concluir con límites** — _¿Qué se cubrió y contra qué se comparó?_<br>Si falla: falsas conclusiones.
- **4 · Registrar** — _¿Se puede repetir y auditar?_<br>Si falla: sin reproducibilidad ni rastro.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Plantear | Alcance de datos autorizado | [Validacion.md#v02](Validacion.md#v02) |
|  | Ventana de tiempo explícita | [Validacion.md#v06](Validacion.md#v06) |
| 2 · Consultar sin tocar | Consultas de solo lectura | [Validacion.md#v01](Validacion.md#v01) |
|  | Tope de ventana y de tiempo de consulta | [Validacion.md#v13](Validacion.md#v13) |
|  | Consulta versionada con huella | [Validacion.md#v05](Validacion.md#v05) |
| 3 · Concluir con límites | Fuentes faltantes: no concluyente | [Validacion.md#v03](Validacion.md#v03) |
|  | Línea base con período y versión | [Validacion.md#v07](Validacion.md#v07) |
|  | Revisor independiente | [Validacion.md#v08](Validacion.md#v08) |
| 4 · Registrar | Detección solo con evidencia reproducible | [Validacion.md#v09](Validacion.md#v09) |
|  | Respuesta mínima al origen | [Validacion.md#v10](Validacion.md#v10) |
|  | Campos del evento de búsqueda | [Validacion.md#v11](Validacion.md#v11) |
|  | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
|  | Registro de hallazgos de solo anexar | [Validacion.md#v12](Validacion.md#v12) |

**Riesgos cubiertos:** [La búsqueda modifica datos o accede a lo no autorizado](Validacion.md#v01) · [Se usan conjuntos de datos fuera de lo autorizado](Validacion.md#v02) · [Las búsquedas del mismo tema usan ventanas distintas y no se pueden comparar](Validacion.md#v06) · [La cuenta de búsqueda escribe o borra datos del SIEM](Validacion.md#v01) · [La cuenta de búsqueda lee un conjunto que no corresponde a la hipótesis](Validacion.md#v02) · [Una consulta sin tope agota el SIEM](Validacion.md#v13) · [Se concluye «sin actividad» sin cobertura suficiente](Validacion.md#v03) · [La búsqueda no se puede reproducir](Validacion.md#v05) · [Una anomalía se declara con una línea base que no alcanza](Validacion.md#v07) · [El hallazgo copia valores sensibles de los eventos](Validacion.md#v04) · [El autor revisa su propia búsqueda y un error pasa sin control](Validacion.md#v08) · [Una regla sin evidencia reproducible ni falsos positivos conocidos pasa a la detección permanente](Validacion.md#v09) · [La respuesta revela por qué falló la validación](Validacion.md#v10) · [No se puede demostrar qué búsqueda se hizo, con qué consulta y con qué cobertura](Validacion.md#v11) · [El registro guarda credenciales o tokens](Validacion.md#v04) · [Se modifica o borra un hallazgo o un evento ya registrado](Validacion.md#v12)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-92 y SP 800-61 Rev.3, MITRE ATT&CK y Sigma con su texto):** [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | La búsqueda modifica datos o accede a lo no autorizado | Consultas de solo lectura | Consultas de solo lectura | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | I · Divulgación de información | Se usan conjuntos de datos fuera de lo autorizado | Alcance de datos autorizado | Alcance de datos autorizado | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | R · Repudio | Las búsquedas del mismo tema usan ventanas distintas y no se pueden comparar | Ventana de tiempo explícita | Ventana de tiempo explícita | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F09 | E · Elevación de privilegios | La cuenta de búsqueda escribe o borra datos del SIEM | Consultas de solo lectura | Consultas de solo lectura | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F09 | I · Divulgación de información | La cuenta de búsqueda lee un conjunto que no corresponde a la hipótesis | Alcance de datos autorizado | Alcance de datos autorizado | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F09 | D · Denegación de servicio | Una consulta sin tope agota el SIEM | Tope de ventana y de tiempo de consulta | Tope de ventana y de tiempo de consulta | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F02 | R · Repudio | Se concluye «sin actividad» sin cobertura suficiente | Fuentes faltantes llevan a «no concluyente» | Fuentes faltantes: no concluyente | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | R · Repudio | La búsqueda no se puede reproducir | Consulta versionada con huella y conjunto fijado | Consulta versionada con huella | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F02 | R · Repudio | Una anomalía se declara con una línea base que no alcanza | Línea base de 14 días mínimos y versionada | Línea base con período y versión | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F02 | I · Divulgación de información | El hallazgo copia valores sensibles de los eventos | Solo referencias a la evidencia; sin valores | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F10 | E · Elevación de privilegios | El autor revisa su propia búsqueda y un error pasa sin control | Revisor distinto del autor | Revisor independiente | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | Una regla sin evidencia reproducible ni falsos positivos conocidos pasa a la detección permanente | Propuesta solo con revisión reproducida y falsos positivos declarados | Detección solo con evidencia reproducible | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al origen | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué búsqueda se hizo, con qué consulta y con qué cobertura | Evento correlacionado con la consulta y la cobertura | Campos del evento de búsqueda | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | T · Manipulación | Se modifica o borra un hallazgo o un evento ya registrado | Registro de solo anexar | Registro de hallazgos de solo anexar | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Etiquetas STRIDE.** La búsqueda que escribe o borra (F01, F09) y el autor que se revisa a sí mismo (F10) son elevación de privilegios; el conjunto fuera de alcance y los valores sensibles copiados al hallazgo o al registro son divulgación. «Sin actividad» sin cobertura, la búsqueda irrepetible, la línea base insuficiente y las ventanas distintas (F01, F02) son repudio: nadie puede sostener ni repetir la conclusión. La regla sin evidencia que llega a la detección (F08) y el registro que se modifica (F04) son manipulación; la consulta sin tope (F09) es denegación de servicio.

**Filas reasignadas y nuevas.** La fila de F02 «La búsqueda no se puede reproducir» citaba «Consultas de solo lectura» (V01), que prueba otra cosa: ahora cita «Consulta versionada con huella» (V05). La de F03 citaba «Datos excluidos del registro» (V04) para una respuesta con detalle: ahora cita «Respuesta mínima al origen» (V10). La de F04 sobre la decisión citaba lo mismo para la falta de evidencia: ahora cita «Campos del evento de búsqueda» (V11). Se conservan las demás filas existentes (F01 con V01 y V02, F02 con V03, F04 con V04). Son nuevas las demás filas, los flujos F09 y F10 y los nodos «SIEM de solo lectura» y «Revisor independiente».

### Flujos sin análisis STRIDE

Tres flujos, con razón declarada ([ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) y [ADR-010](../../../../.atlas/decisiones/ADR-010-lectura-de-flujos-sin-stride.md)):

- **F05 (catálogo de fuentes):** lee metadatos de cobertura; no lleva eventos, identidad ni secretos. Riesgo residual: un catálogo desactualizado, que F02 compensa con el resultado «no concluyente» (V03).
- **F06 (consulta versionada):** registro en el control de versiones del equipo; no cruza el límite de confianza ni lleva secretos. Riesgo residual: que la versión citada no sea la ejecutada, que cubre la huella en F02 (V05).
- **F07 (línea base):** cálculo interno sobre métricas agregadas. Riesgo residual: una línea base mal formada, que acota el mínimo de 14 días (V07).

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Hipótesis y catálogo de datos → Catálogo de fuentes | Consulta de catálogo | fuentes, cobertura | 🔒 interno | Se declara la cobertura |
| F01 | Hipótesis y catálogo de datos → Analista de hunting | Consulta de solo lectura al SIEM | hunt_id, hypothesis, window, source | 🔒 interno | El analista verifica cobertura, calidad, ventana y autorización, y documenta la consulta. |
| F09 | Analista de hunting → SIEM de solo lectura | Consulta con la cuenta de búsqueda | hunt_id, query_version, source, window, cost_estimate_s | 🔒 confidencial | El SIEM aplica los permisos de la cuenta de búsqueda y el tope de ventana y de tiempo antes de ejecutar. |
| F06 | Analista de hunting → Consulta versionada | Control de versión | consulta, parámetros, versión, huella | 🔒 interno | La búsqueda se puede repetir |
| F07 | Analista de hunting → Línea base de actividad normal | Comparación | métricas, versión de la línea base, días de datos | 🔒 interno | Una anomalía exige contexto |
| F02 | Analista de hunting → Registro de hallazgos | Resultado con limitación | hunt_id, query_version, query_hash, matches, coverage, evidence_ref | 🔒 interno | El revisor reproduce la consulta sobre el mismo conjunto; no confunde falta de eventos con ausencia de actividad. |
| F10 | Revisor independiente → Registro de hallazgos | Reproducción de la consulta | hunt_id, query_version, reviewer_ref, reproduced | 🔒 interno | El registro compara al revisor con el autor y la huella reproducida con la original. |
| F08 | Registro de hallazgos → Propuesta de detección | Propuesta | regla, evidencia, falsos positivos, estado | 🔒 interno | Solo con evidencia reproducible |
| F03 | Analista de hunting → Hipótesis y catálogo de datos | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Analista de hunting → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, hunt_id, query_version, coverage | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"hunt_id": "H-01", "hypothesis": "unusual-admin-login", "query_version": "v1", "window": "2030-01-01/2030-01-03", "matches": 0, "coverage": "partial"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Consultas de solo lectura | `solo lectura` | Analista de hunting | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el mínimo privilegio, con solo los accesos autorizados que sean necesarios para las tareas asignadas, también a procesos que actúan en nombre de usuarios (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría y las herramientas de registro del acceso, la modificación y el borrado no autorizados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final) · §5.1.3: los usuarios no deben tener acceso a la mayoría de los registros; si necesitan crear entradas, privilegios de solo anexar y, si es posible, sin lectura, y sin poder renombrar ni borrar (contrastada con el texto del documento, leído el 2026-12-26; apoyo parcial: trata del acceso de los usuarios a los archivos de registro, no de las consultas de solo lectura a un SIEM) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Alcance de datos autorizado | `autorizado` | Analista de hunting | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el mínimo privilegio, con solo los accesos autorizados que sean necesarios para las tareas asignadas, también a procesos que actúan en nombre de usuarios (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Fuentes faltantes: no concluyente | `no concluyente` | Analista de hunting | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-4: monitorear el sistema para detectar ataques e indicadores de posibles ataques, y analizar los eventos y anomalías detectados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-11: retener los registros de auditoría el tiempo definido para apoyar investigaciones posteriores de incidentes (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · DE.AE-03: correlacionar información de múltiples fuentes; la recomendación es reunir los registros de otras fuentes en pocos servidores de registro (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V03 |
| Datos excluidos del registro | `credenciales, tokens, contenido de sesión y valores sensibles` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final) · §5.1.3: evitar registrar datos sensibles innecesarios, como contraseñas; cuando sea posible, configurar el registro para no guardarlos (contrastada con el texto del documento, leído el 2026-12-26); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.AN-06 (N2): los registros de respuesta a incidentes pueden contener información sensible, como datos de vulnerabilidades explotadas y de usuarios que hicieron acciones indebidas (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Consulta versionada con huella | `versión y huella obligatorias` | Analista de hunting | [Sigma (SigmaHQ), documentación de reglas](https://sigmahq.io/docs/basics/rules.html) · cada regla lleva un identificador único (UUID v4 recomendado) y un campo de estado; el identificador cambia solo si cambia la lógica de la regla. Cobertura parcial: describe reglas de detección, no consultas de búsqueda (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Ventana de tiempo explícita | `inicio y fin en UTC` | Analista de hunting | [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final) · §2.3.1: los relojes inexactos de cada equipo producen marcas de tiempo inexactas y dificultan el análisis de registros de varios equipos (contrastada con el texto del documento, leído el 2026-12-26); [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final) · §5.5: sincronizar el reloj de cada sistema con una fuente de tiempo común para que sus marcas coincidan con las de otros sistemas (contrastada con el texto del documento, leído el 2026-12-26); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Línea base con período y versión | `14 días mínimos, versionada` | Analista de hunting | [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final) · §5.2.1: revisar los registros con regularidad permite entender la línea base de las entradas típicas; con el tiempo, la revisión se vuelve más rápida y se concentra en lo importante (contrastada con el texto del documento, leído el 2026-12-26); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-4: monitorear el sistema para detectar ataques e indicadores de posibles ataques, y analizar los eventos y anomalías detectados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Revisor independiente | `otra persona reproduce la consulta` | Analista de hunting | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: dividir funciones entre personas o roles distintos para reducir el riesgo de abuso de privilegios sin colusión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Detección solo con evidencia reproducible | `revisión reproducida y falsos positivos declarados` | Registro de hallazgos | [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · DE.AE-08 (R1): aplicar los criterios de incidente a las características conocidas y supuestas de la actividad analizada y considerar los falsos positivos conocidos (contrastada con el texto del documento, leído el 2026-12-26); [Sigma (SigmaHQ), documentación de reglas](https://sigmahq.io/docs/basics/rules.html) · cada regla declara su estado (stable, test, experimental, deprecated o unsupported) y una lista de falsos positivos conocidos (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Respuesta mínima al origen | `código de motivo` | Analista de hunting | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para corregir, sin revelar información que pueda explotarse, y mostrarlos solo a quien corresponda (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Campos del evento de búsqueda | `nueve campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría con el contenido definido en AU-3 para los tipos de evento definidos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Registro de hallazgos de solo anexar | `solo anexar` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría y las herramientas de registro del acceso, la modificación y el borrado no autorizados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final) · §5.1.3: los usuarios no deben poder renombrar, borrar ni hacer otras operaciones sobre los archivos de registro (contrastada con el texto del documento, leído el 2026-12-26); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.AN-06 (R1): proteger la confidencialidad y la integridad de los registros de respuesta a incidentes y permitir el acceso solo a personal autorizado (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
| Tope de ventana y de tiempo de consulta | `7 días y 60 segundos` | Analista de hunting | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

El catálogo OSCAL 5.2.0 (copia local) se leyó el 2026-12-26 para AC-3, AC-5, AC-6, AU-3, AU-9, AU-11, AU-12, SI-4 y SI-11. Se extrajo el texto de los PDF de NIST SP 800-61 Rev. 3 (abril de 2025) y de NIST SP 800-92 (2006) y se leyeron los pasajes citados; el estado vigente de SP 800-92 (si fue retirada o reemplazada) no se verificó porque la página de csrc.nist.gov exige JavaScript. De Sigma se leyó la página de reglas de sigmahq.io y de MITRE ATT&CK la página de fuentes de datos. No se leyeron SP 800-137 ni SP 800-115 de forma que respalde un parámetro, ni las técnicas concretas de ATT&CK. Las citas dicen qué texto se leyó y qué no cubre.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Consultas de solo lectura | AC-6 y AU-9 piden mínimo privilegio y proteger la información de auditoría de modificaciones y borrados; SP 800-92 §5.1.3 pide privilegios de solo anexar y sin renombrar ni borrar. **Parcial:** SP 800-92 §5.1.3 trata del acceso de los usuarios a los archivos de registro, no de consultas de solo lectura a un SIEM, y apoya solo la idea de limitar privilegios; ninguna fuente habla de una cuenta de búsqueda en un SIEM; es la forma del patrón |
| Alcance de datos autorizado | AC-3 y AC-6 piden hacer cumplir las autorizaciones y el mínimo privilegio. **Parcial:** qué conjunto es «autorizado» para una hipótesis lo decide el dueño de los datos |
| Fuentes faltantes: no concluyente | SI-4, AU-11 y DE.AE-03 de SP 800-61 Rev. 3 tratan de monitorear, retener y correlacionar varias fuentes. **Hipótesis:** ninguna define el resultado «no concluyente» ni que la retención deba cubrir la ventana |
| Datos excluidos del registro | AU-3 dice qué debe contener un registro; SP 800-92 §5.1.3 pide evitar registrar datos sensibles innecesarios; SP 800-61 Rev. 3 (RS.AN-06) advierte que los registros pueden contener información sensible. **Parcial:** ninguna enumera credenciales, tokens y contenido de sesión; esa lista es del patrón |
| Consulta versionada con huella | Sigma pide un identificador único por regla (UUID v4) y un estado, y que el identificador cambie solo si cambia la lógica. **Hipótesis:** Sigma describe reglas de detección, no consultas de búsqueda, y no habla de huellas |
| Ventana de tiempo explícita | SP 800-92 §2.3.1 y §5.5 tratan de relojes inexactos y de sincronizarlos con una fuente común; AU-3 pide el momento del evento. **Hipótesis:** que la ventana sea explícita y en UTC es una regla del patrón |
| Línea base con período y versión | SP 800-92 §5.2.1 trata de entender la línea base revisando los registros con regularidad. **Hipótesis (valor):** el mínimo de 14 días y la versión son del laboratorio; ninguna fuente fija un número |
| Revisor independiente | AC-5 pide dividir funciones entre personas o roles. **Hipótesis:** AC-5 no trata de la revisión de búsquedas |
| Detección solo con evidencia reproducible | DE.AE-08 (R1) pide considerar los falsos positivos conocidos al declarar un incidente; Sigma declara estado y falsos positivos por regla. **Hipótesis:** ninguna exige una búsqueda reproducida antes de proponer una detección |
| Respuesta mínima al origen | SI-11 pide mensajes de error sin información explotable y mostrados solo a quien corresponda. **Parcial:** no trata de buscadores de amenazas |
| Campos del evento de búsqueda | AU-3 y AU-12 dicen qué debe contener un registro y que se genere. **Hipótesis (valor):** los nueve campos son criterio del patrón |
| Registro de hallazgos de solo anexar | AU-9, SP 800-92 §5.1.3 y RS.AN-06 (R1) piden proteger la integridad de los registros y limitar el acceso. **Parcial:** «solo anexar» sale de SP 800-92 §5.1.3 para archivos de registro, no para un registro de hallazgos |
| Tope de ventana y de tiempo de consulta | **Hipótesis sin cita:** el README ya declaraba la consulta costosa como escenario de fallo; 7 días y 60 segundos son valores del laboratorio |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Consultas de solo lectura | `solo lectura` | la cuenta de búsqueda lee del SIEM y no puede escribir, modificar ni borrar datos | La búsqueda altera o destruye la evidencia que debía analizar. | Una transformación que necesita escribir (por ejemplo, un enriquecimiento) se hace en un conjunto aparte, no en la fuente. | V01 |
| Alcance de datos autorizado | `autorizado` | la búsqueda usa solo los conjuntos de datos autorizados para ese propósito | Se accede a datos sin base ni autorización. | Un alcance estrecho limita los hallazgos; ampliarlo exige una autorización nueva. | V02 |
| Fuentes faltantes: no concluyente | `no concluyente` | si falta una fuente requerida o su retención no cubre la ventana, el resultado se marca como no concluyente | Se concluye «no hay actividad» con datos incompletos. | Muchas búsquedas «no concluyentes» frustran; se prioriza la cobertura. Ninguna fuente define el resultado «no concluyente»: es una regla del patrón. | V03 |
| Datos excluidos del registro | `credenciales, tokens, contenido de sesión y valores sensibles` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens, contenido de sesión ni valores de los eventos | El registro de la búsqueda se convierte en otra fuente de secretos y de datos personales. | Menos detalle para investigar; se compensa con una referencia a la evidencia. | V04 |
| Consulta versionada con huella | `versión y huella obligatorias` | cada búsqueda registra la versión de la consulta y su huella; sin versión no se ejecuta | El resultado no se puede reproducir ni atribuir a una consulta concreta. | Versionar cada ajuste de la consulta agrega trabajo al analista. | V05 |
| Ventana de tiempo explícita | `inicio y fin en UTC` | la búsqueda declara el inicio y el fin de la ventana en UTC; sin ventana no se ejecuta | Dos analistas miran ventanas distintas y no pueden comparar ni repetir el resultado. | Una ventana rígida deja fuera actividad previa que el hallazgo podría necesitar; se amplía con una búsqueda nueva. | V06 |
| Línea base con período y versión | `14 días mínimos, versionada` | una anomalía se compara con una línea base de al menos 14 días y con versión; con menos datos el resultado es no concluyente | Se llama anómalo a lo normal, o normal a lo anómalo, por comparar con una base mal formada. | Exigir 14 días retrasa la búsqueda en activos nuevos. El número es una hipótesis de laboratorio; ninguna fuente fija un mínimo. | V07 |
| Revisor independiente | `otra persona reproduce la consulta` | quien revisa y reproduce la búsqueda es una persona distinta de quien la escribió | El autor confirma su propio resultado y un error de consulta pasa sin revisión. | Un equipo pequeño no siempre tiene un revisor disponible; el costo es la demora. AC-5 trata la separación de funciones en general, no la revisión de búsquedas. | V08 |
| Detección solo con evidencia reproducible | `revisión reproducida y falsos positivos declarados` | una propuesta de detección exige una búsqueda reproducida por el revisor y falsos positivos declarados; entra como experimental | Una regla sin evidencia genera alertas falsas que erosionan la confianza en la detección. | Retrasa la detección de patrones que se vieron una sola vez; pueden seguir como búsqueda recurrente. | V09 |
| Respuesta mínima al origen | `código de motivo` | el origen recibe la decisión y un código de motivo; el detalle va al registro | La respuesta enseña qué dataset o regla existe y cómo evitarlos. | Menos información para quien pide la búsqueda; el analista consulta el registro. | V10 |
| Campos del evento de búsqueda | `nueve campos` | cada búsqueda deja un evento con sello de tiempo, correlación, sujeto, decisión, motivo, versión de política, identificador de la búsqueda, versión de la consulta y cobertura | Sin esos campos no se reconstruye qué se buscó, con qué consulta y con qué cobertura. | Más campos exigen más cuidado para no registrar valores de los eventos. AU-3 no fija nueve campos. | V11 |
| Registro de hallazgos de solo anexar | `solo anexar` | el registro de hallazgos solo admite anexar; modificar o borrar una entrada se rechaza | Un hallazgo incómodo se borra o se reescribe y no queda rastro. | Corregir un error exige una entrada nueva que referencie la anterior. | V12 |
| Tope de ventana y de tiempo de consulta | `7 días y 60 segundos` | la ventana máxima es de 7 días y una consulta se cancela a los 60 segundos; más allá se divide la búsqueda | Una consulta sin tope agota el SIEM y degrada la detección de producción. | Los topes obligan a dividir búsquedas largas. Los valores son del laboratorio: el README declara la consulta costosa como escenario de fallo, pero ninguna fuente fija un número. | V13 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Analista de hunting | [Parámetros del componente](config.yaml) | [Consultas de solo lectura](Validacion.md#v01)<br>[Alcance de datos autorizado](Validacion.md#v02)<br>[Fuentes faltantes: no concluyente](Validacion.md#v03)<br>[Consulta versionada con huella](Validacion.md#v05)<br>[Ventana de tiempo explícita](Validacion.md#v06)<br>[Línea base con período y versión](Validacion.md#v07)<br>[Revisor independiente](Validacion.md#v08)<br>[Respuesta mínima al origen](Validacion.md#v10)<br>[Tope de ventana y de tiempo de consulta](Validacion.md#v13) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del evento de búsqueda](Validacion.md#v11)<br>[Registro de hallazgos de solo anexar](Validacion.md#v12) |
| Registro de hallazgos | [Parámetros del componente](config.yaml) | [Detección solo con evidencia reproducible](Validacion.md#v09) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_busqueda_simulada.py`](pruebas/test_busqueda_simulada.py) | Criterio de V01 a V13 contra un SIEM y un servicio de búsqueda simulados en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), con eventos sintéticos en memoria, y contra variantes defectuosas de `config.yaml`. No hay SIEM, red ni fuente de inteligencia reales, y nada se escanea ni se ejecuta sobre un sistema real. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1 y datos en memoria
```

## Operación y escenarios de fallo

- Fuente no disponible o con retención corta: «no concluyente» y se reprograma; no se informa «sin actividad».
- Hallazgo positivo: pasa a respuesta a incidentes con su evidencia.
- Consulta costosa: se acota la ventana o se divide; la que pasa el tope se cancela.
- Línea base corta: la comparación no concluye hasta reunir 14 días.
- Revisor no disponible: la búsqueda queda registrada sin proponer detección; no se revisa a sí mismo el autor.
- Hallazgo mal registrado: se anexa una entrada que referencia la anterior; no se edita.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; SP 800-61 Rev. 3 y SP 800-92 con su PDF; Sigma y MITRE ATT&CK con su página. OWASP API Security no aplica a este patrón, que no es una API.
- **MITRE ATT&CK:** la página de fuentes de datos anuncia que las fuentes de datos quedaron obsoletas desde ATT&CK v18 (octubre de 2025) y que ahora se usan componentes de datos y estrategias de detección. El patrón no fija una versión ni una técnica; quien arma la hipótesis lo decide.
- **SP 800-92:** es de 2006; el estado vigente no se verificó. Sus recomendaciones se usan como criterio de ingeniería, no como requisito.
- **Valores:** los de `config.yaml` (14 días de línea base, 7 días de ventana, 60 segundos) son hipótesis de laboratorio. Los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real. El simulador comprueba que `config.yaml` active las reglas del patrón, no que un SIEM real las cumpla. Quedan manuales los permisos reales del SIEM (V01, V02), la cobertura real de cada fuente (V03), el conjunto de datos fijado (V05), la sincronización de relojes (V06), la calidad de la línea base (V07), que el revisor sea otra persona (V08), la regla real y su despliegue (V09), los mensajes de error y el registro reales (V04, V10, V11), la protección del almacenamiento (V12) y la carga real (V13).
- **Dependencia con Detection Engineering:** F08 entrega una propuesta a esa capacidad, que decide el formato y el despliegue de la regla. Solo se registra; no se editó.
- **Dependencia con Threat Intelligence:** la hipótesis puede venir de inteligencia de amenazas; este patrón no trata de cómo se obtiene ni de su confiabilidad.
- **Dependencia con SIEM y SOC (dominios 02 y 12):** las fuentes, su retención y la carga del SIEM dependen de esos dominios. Solo se registra.
- **Citas:** no tuvieron revisión independiente.
- **Categorías STRIDE de proceso:** las filas R de F01 y F02 (ventanas distintas para el mismo tema, conclusión «sin actividad» sin cobertura) describen riesgos de calidad de la búsqueda, no repudio en sentido estricto; se mantienen con esa etiqueta porque cada una tiene mitigación, parámetro y caso, y se declaran aquí como riesgos de proceso (revisión v1, punto 8).
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.

## Adopción

1. Documentar cada hipótesis con su fuente, su ventana en UTC y su motivo.
2. Crear una cuenta de búsqueda de solo lectura, limitada a los conjuntos autorizados, y fijar el tope de ventana y de tiempo.
3. Versionar cada consulta y guardar su huella.
4. Declarar la cobertura y la retención de cada fuente, y marcar «no concluyente» si faltan.
5. Reunir una línea base de al menos 14 días y versionarla.
6. Hacer que otra persona reproduzca la consulta antes de proponer una detección, con los falsos positivos conocidos.
7. Guardar los hallazgos en un registro de solo anexar, con los nueve campos y sin valores de los eventos.
8. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-3, AC-5, AC-6, AU-3, AU-9, AU-11, AU-12, SI-4 y SI-11. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-26; la página de csrc.nist.gov no se leyó.
- [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final): DE.AE-03, DE.AE-08 y RS.AN-06. Se leyeron los pasajes citados del PDF el 2026-12-26.
- [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final): §2.3.1, §5.1.3, §5.2.1 y §5.5. Se leyeron los pasajes citados del PDF el 2026-12-26; el estado vigente no se verificó.
- [Sigma, documentación de reglas](https://sigmahq.io/docs/basics/rules.html): campos de identificador, estado y falsos positivos. Se leyó el 2026-12-26 (host registrado).
- [MITRE ATT&CK, fuentes de datos](https://attack.mitre.org/datasources/): se leyó la página el 2026-12-26 (host registrado); solo respalda el aviso de obsolescencia de la sección anterior.
- [OSA SP-025 Advanced Monitoring and Detection](../../../../osa/patterns/sp-025.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-025/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)) y [OSA SP-031 Security Monitoring and Response](../../../../osa/patterns/sp-031.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-031/), misma licencia): se leyeron las tarjetas locales. No hay un patrón de OSA equivalente: ninguna trata de búsqueda proactiva reproducible. SP-025 trae T-MD-001 (amenaza persistente con permanencia prolongada; SI-04, AU-06, AU-02, IR-05) y T-MD-002 (uso de herramientas legítimas; SI-04, CM-06, AU-02, SI-07), y SP-031 trae T-SMR-001 y T-SMR-009, que son el tipo de hipótesis que este patrón busca; coinciden en SI-4 y AU-6.
- Los demás valores (14 días, 7 días, 60 segundos, los nueve campos) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
