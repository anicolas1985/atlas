# Ejercicio de falla de dependencia con criterios medibles

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Un ejercicio de falla controlada mide tiempos reales contra objetivos aprobados, con alcance autorizado y condiciones de parada.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-27, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Plan autorizado, condiciones de parada, medición de RTO y RPO, comparación con objetivos y repetición tras corregir |
| Alcance ampliado (versión 0.2) | Autorización del dueño del servicio, alcance y ventana, una dependencia por ejercicio, condiciones de parada, criterios fijados antes, medición por un observador independiente, comparación con objetivos aprobados, resultado inalterable, hallazgos con dueño y fecha, y repetición tras corregir |
| Fuera de alcance | Diseño de la arquitectura resiliente |
| Fuera de alcance ampliado (versión 0.2) | El coordinador, la inyección de fallas y la dependencia reales; los experimentos sobre tráfico de producción sin ventana (los principios del caos los prefieren; este patrón parte de un laboratorio o de una ventana autorizada); los objetivos de recuperación y su aprobación (capacidad Continuidad del Negocio); el acuerdo con el proveedor de una dependencia externa (dominio 03); la autenticación del dueño y del observador (dominio 04) |

## Aplicabilidad

**Úsalo cuando:** se afirma que un servicio resiste la falla de una dependencia, pero nunca se ha probado con una medición.

**No lo uses (o adáptalo) cuando:** no existe un entorno autorizado ni objetivos medibles.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** El equipo asegura que el servicio sobrevive a la caída de la base de datos secundaria. Nunca lo probaron. Cuando ocurre, tarda cuarenta minutos en recuperar y un cliente pierde datos de media hora: el objetivo era cinco minutos.

**La idea.** El dueño del servicio autoriza un ejercicio con un escenario, un alcance y condiciones de parada. Los criterios y el umbral, tomados de los objetivos aprobados, se fijan antes de inyectar la falla en una sola dependencia. Un observador distinto del coordinador mide los tiempos reales de recuperación y de pérdida de datos y el resultado no se cambia después. Las mejoras entran al backlog con dueño y fecha y se repite la prueba tras corregir.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se diseña con criterios medibles**

El ejercicio define la dependencia, el criterio de éxito, la condición de parada y la autorización del dueño.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORI["Coordinación del ejercicio<br/>&nbsp;"]
  A["🧑‍💼 Coordinador de ejercicio<br/>define el ejercicio"]
 end
 subgraph AUT["Autorización del dueño<br/>&nbsp;"]
  OWN["✅ Dueño del servicio<br/>autoriza alcance y ventana"]
 end
 subgraph ENT["Entorno y observador<br/>&nbsp;"]
  B["🛡 Entorno autorizado y observador"]
  CRI[/"🎯 Criterios medibles"/]
 end
 A -->|"F01 · plan de ejercicio"| B
 OWN -->|"F07 · autorización del ejercicio 🔒"| B
 B -->|"F08 · pedir autorización"| OWN
 B -->|"F05 · definir criterios"| CRI
 style ORI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style AUT fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style ENT fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Coordinador de ejercicio → Entorno autorizado y observador | Plan de prueba y autorización | exercise_id, scenario, target, objective_ref, stop_condition | 🔒 interno | El coordinador verifica alcance y condiciones de parada; el observador registra los tiempos. |
| F07 | Dueño del servicio → Entorno autorizado y observador | Autorización autenticada del dueño | exercise_id, owner_ref, alcance, ventana | 🔒 confidencial | El entorno comprueba que quien autoriza esté autenticado, sea el dueño y no sea el coordinador. |
| F08 | Entorno autorizado y observador → Dueño del servicio | Solicitud de autorización | exercise_id, alcance, ventana, riesgo | 🔒 interno | Solo autoriza el dueño del servicio |
| F05 | Entorno autorizado y observador → Criterios medibles | Definición | métrica, umbral | 🔒 interno | Sin criterio medible no hay ejercicio |

**2. Se ejecuta en entorno autorizado**

Un observador mide tiempos y resultados; una sola dependencia falla y, ante la condición de parada, se detiene.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ENT["Entorno y observador<br/>&nbsp;"]
  B["🛡 Entorno autorizado y observador"]
  PAR{{"🛑 Condición de parada"}}
 end
 subgraph DEP["Dependencia bajo prueba<br/>&nbsp;"]
  D["🔌 Dependencia bajo prueba<br/>falla inyectada, sintética"]
 end
 subgraph TER["Proveedor externo<br/>&nbsp;"]
  PRV["🏢 Proveedor de la dependencia<br/>acuerdo previo"]
 end
 B -->|"F06 · evaluar condición de parada"| PAR
 B -->|"F10 · inyectar la falla 🔒"| D
 B -->|"F11 · aviso al proveedor"| PRV
 style ENT fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style DEP fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style TER fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Entorno autorizado y observador → Condición de parada | Evaluación | impacto, tiempo | 🔒 interno | La parada tiene precedencia |
| F10 | Entorno autorizado y observador → Dependencia bajo prueba | Orden de falla controlada | exercise_id, target, duración, radio | 🔒 confidencial | La falla se inyecta solo en la dependencia autorizada, una por ejercicio, y se deshace al parar. |
| F11 | Entorno autorizado y observador → Proveedor de la dependencia | Aviso y acuerdo con el proveedor | exercise_id, dependencia, ventana, acuerdo | 🔒 interno | Si la dependencia es de un tercero, el ejercicio no empieza sin su acuerdo. |

**3. Se registran mejoras y retest**

Los hallazgos van a un backlog con dueño y fecha de nueva prueba, y el resultado queda registrado sin cambios.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORI["Coordinación del ejercicio<br/>&nbsp;"]
  A["🧑‍💼 Coordinador de ejercicio<br/>define el ejercicio"]
 end
 subgraph ENT["Entorno y observador<br/>&nbsp;"]
  B["🛡 Entorno autorizado y observador"]
 end
 subgraph BKL["Backlog<br/>&nbsp;"]
  C["📋 Backlog de mejoras y retest"]
 end
 subgraph OPS["Evidencia protegida<br/>&nbsp;"]
  L[("🗄 Registro protegido")]
 end
 B -->|"F02 · resultado medido"| C
 B -->|"F03 · resultado"| A
 B -.->|"F04 · decisión y correlación"| L
 style ORI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style ENT fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style BKL fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Entorno autorizado y observador → Backlog de mejoras y retest | Resultado medido | exercise_id, observed_rto_seconds, observed_rpo_seconds, target_ref, status | 🔒 interno | El evaluador compara con objetivos aprobados y confirma la evidencia; no usa números inventados. |
| F03 | Entorno autorizado y observador → Coordinador de ejercicio | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Entorno autorizado y observador → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F11 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 🧑‍💼 Coordinador de ejercicio<br/>define el ejercicio
 participant n_OWN as ✅ Dueño del servicio<br/>autoriza alcance y ventana
 participant n_B as 🛡 Entorno autorizado y observador
 participant n_CRI as 🎯 Criterios medibles
 participant n_PAR as 🛑 Condición de parada
 participant n_D as 🔌 Dependencia bajo prueba<br/>falla inyectada, sintética
 participant n_PRV as 🏢 Proveedor de la dependencia<br/>acuerdo previo
 participant n_C as 📋 Backlog de mejoras y retest
 participant n_L as 🗄 Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_CRI: 1. Se diseña con criterios medibles
 n_A->>n_B: F01 · plan de ejercicio
 n_OWN->>n_B: F07 · autorización del ejercicio 🔒
 n_B->>n_OWN: F08 · pedir autorización
 n_B->>n_CRI: F05 · definir criterios
 end
 rect rgb(236,253,245)
 Note over n_B,n_PRV: 2. Se ejecuta en entorno autorizado
 n_B->>n_PAR: F06 · evaluar condición de parada
 n_B->>n_D: F10 · inyectar la falla 🔒
 n_B->>n_PRV: F11 · aviso al proveedor
 end
 rect rgb(255,244,229)
 Note over n_A,n_L: 3. Se registran mejoras y retest
 n_B->>n_C: F02 · resultado medido
 n_B->>n_A: F03 · resultado
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de un ejercicio

El coordinador propone un ejercicio con una dependencia, un escenario y una condición de parada (F01) y pide la autorización al dueño del servicio (F08). El dueño, autenticado y distinto del coordinador, la concede para un alcance y una ventana (F07). Antes de inyectar nada se fijan la métrica y el umbral, tomados de un objetivo aprobado, y no se cambian con el ejercicio en curso (F05). Si la dependencia es de un tercero, el ejercicio espera el acuerdo del proveedor (F11). Se falla una sola dependencia (F10) y el observador evalúa la condición de parada (F06): si la caída pasa de 15 minutos o alguien la detiene a mano, el ejercicio termina. Un observador distinto del coordinador mide el tiempo de recuperación y los datos perdidos, y el evaluador los compara con el objetivo aprobado (F02). El resultado queda registrado sin cambios y una corrección es una entrada nueva que cita la anterior (F04). Cada hallazgo entra al backlog con un dueño y una fecha (F02) y no se cierra sin un retest exitoso. El coordinador recibe solo la decisión y un código de motivo (F03).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Autorizar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Alcance de prueba autorizado"]:::ctl
  c1_2["Autorización del dueño del servicio"]:::ctl
  c1_3["Acuerdo del proveedor en dependencias externas"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3
 end
 subgraph S2["2 · Acotar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Condición de parada obligatoria"]:::ctl
  c2_2["Radio de impacto acotado"]:::ctl
  c2_3["Entorno del ejercicio acotado"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3
 end
 subgraph S3["3 · Medir"]
  direction TB
  sp3[" "]:::sep
  c3_1["Criterios medibles fijados antes del ejercicio"]:::ctl
  c3_2["Objetivos aprobados como referencia"]:::ctl
  c3_3["Medición por un observador independiente"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
 end
 subgraph S4["4 · Registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Datos excluidos del registro"]:::ctl
  c4_2["Resultado inalterable tras la medición"]:::ctl
  c4_3["Hallazgo con dueño y fecha"]:::ctl
  c4_4["Retest tras la corrección"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3 ~~~ c4_4
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v03" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["El ejercicio afecta a sistemas fuera del alcance"]:::amen
  g1_2["El ejercicio excede el impacto aceptado"]:::amen
  g1_3["El ejercicio corre sobre tráfico real sin ventana ni aviso"]:::amen
  g1_4["Autoriza el ejercicio quien no es el dueño, no está autenticado o es el propio coordinador"]:::amen
  g1_5["El criterio o el umbral se cambia después de ver el resultado"]:::amen
  g1_6["El umbral es un valor de ejemplo y no un objetivo aprobado"]:::amen
  g1_7["La falla se inyecta en una dependencia fuera del alcance o fuera de la ventana"]:::amen
  g1_8["Varias dependencias fallan a la vez y el daño se amplía"]:::amen
  g1_9["El ejercicio provoca una falla en un servicio de un tercero que no lo aceptó"]:::amen
  g1_10["Un resultado sin medición real"]:::amen
  g1_11["Las correcciones no se verifican"]:::amen
  g1_12["Un hallazgo queda anotado sin dueño ni fecha"]:::amen
  g1_13["La respuesta revela por qué falló la validación"]:::amen
  g1_14["No se puede demostrar qué decisión se tomó y por qué"]:::amen
  g1_15["El registro guarda credenciales o tokens"]:::amen
  g1_16["Un resultado registrado se modifica para que el ejercicio pase"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14 ~~~ g1_15 ~~~ g1_16
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-34 Rev.1, SP 800-184, CSF 2.0, IR 8374r1 y Principles of Chaos Engineering con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CP-2"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · CP-4"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CP-4(1)"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CA-5"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · CA-8"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · AU-9"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · SI-7"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · IR-3"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_15 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_16 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Autorizar** — _¿Quién autoriza el ejercicio y qué alcance tiene?_<br>Si falla: el ejercicio no tiene dueño ni alcance.
- **2 · Acotar** — _¿Cuánto daño puede causar y cuándo se detiene?_<br>Si falla: el ejercicio causa un incidente real.
- **3 · Medir** — _¿Qué se mide y contra qué objetivo?_<br>Si falla: el resultado no demuestra nada.
- **4 · Registrar** — _¿Quedó evidencia y se corrige lo que falló?_<br>Si falla: los hallazgos no se corrigen ni se demuestran.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Autorizar | Alcance de prueba autorizado | [Validacion.md#v01](Validacion.md#v01) |
|  | Autorización del dueño del servicio | [Validacion.md#v10](Validacion.md#v10) |
|  | Acuerdo del proveedor en dependencias externas | [Validacion.md#v12](Validacion.md#v12) |
| 2 · Acotar | Condición de parada obligatoria | [Validacion.md#v02](Validacion.md#v02) |
|  | Radio de impacto acotado | [Validacion.md#v08](Validacion.md#v08) |
|  | Entorno del ejercicio acotado | [Validacion.md#v09](Validacion.md#v09) |
| 3 · Medir | Criterios medibles fijados antes del ejercicio | [Validacion.md#v05](Validacion.md#v05) |
|  | Objetivos aprobados como referencia | [Validacion.md#v07](Validacion.md#v07) |
|  | Medición por un observador independiente | [Validacion.md#v06](Validacion.md#v06) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
|  | Resultado inalterable tras la medición | [Validacion.md#v13](Validacion.md#v13) |
|  | Hallazgo con dueño y fecha | [Validacion.md#v11](Validacion.md#v11) |
|  | Retest tras la corrección | [Validacion.md#v03](Validacion.md#v03) |

**Riesgos cubiertos:** [El ejercicio afecta a sistemas fuera del alcance](Validacion.md#v01) · [El ejercicio excede el impacto aceptado](Validacion.md#v02) · [El ejercicio corre sobre tráfico real sin ventana ni aviso](Validacion.md#v09) · [Autoriza el ejercicio quien no es el dueño, no está autenticado o es el propio coordinador](Validacion.md#v10) · [El criterio o el umbral se cambia después de ver el resultado](Validacion.md#v05) · [El umbral es un valor de ejemplo y no un objetivo aprobado](Validacion.md#v07) · [La falla se inyecta en una dependencia fuera del alcance o fuera de la ventana](Validacion.md#v01) · [Varias dependencias fallan a la vez y el daño se amplía](Validacion.md#v08) · [El ejercicio provoca una falla en un servicio de un tercero que no lo aceptó](Validacion.md#v12) · [Un resultado sin medición real](Validacion.md#v06) · [Las correcciones no se verifican](Validacion.md#v03) · [Un hallazgo queda anotado sin dueño ni fecha](Validacion.md#v11) · [La respuesta revela por qué falló la validación](Validacion.md#v04) · [No se puede demostrar qué decisión se tomó y por qué](Validacion.md#v04) · [El registro guarda credenciales o tokens](Validacion.md#v04) · [Un resultado registrado se modifica para que el ejercicio pase](Validacion.md#v13)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-34 Rev.1, SP 800-184, CSF 2.0, IR 8374r1 y Principles of Chaos Engineering con su texto):** [NIST SP 800-53 Rev.5 · CP-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-4(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-3](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | El ejercicio afecta a sistemas fuera del alcance | Alcance autorizado | Alcance de prueba autorizado | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | D · Denegación de servicio | El ejercicio excede el impacto aceptado | Condición de parada | Condición de parada obligatoria | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | El ejercicio corre sobre tráfico real sin ventana ni aviso | Entorno aislado o ventana autorizada | Entorno del ejercicio acotado | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F07 | S · Suplantación | Autoriza el ejercicio quien no es el dueño, no está autenticado o es el propio coordinador | Autorización autenticada de una persona distinta del coordinador | Autorización del dueño del servicio | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F05 | T · Manipulación | El criterio o el umbral se cambia después de ver el resultado | Criterio fijado antes de inyectar la falla | Criterios medibles fijados antes del ejercicio | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F05 | T · Manipulación | El umbral es un valor de ejemplo y no un objetivo aprobado | Referencia a los objetivos aprobados | Objetivos aprobados como referencia | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F10 | E · Elevación de privilegios | La falla se inyecta en una dependencia fuera del alcance o fuera de la ventana | Alcance autorizado y ventana | Alcance de prueba autorizado | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F10 | D · Denegación de servicio | Varias dependencias fallan a la vez y el daño se amplía | Una dependencia por ejercicio | Radio de impacto acotado | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F11 | D · Denegación de servicio | El ejercicio provoca una falla en un servicio de un tercero que no lo aceptó | Acuerdo previo del proveedor o simulación sin tocar su servicio | Acuerdo del proveedor en dependencias externas | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | Un resultado sin medición real | Medición por un observador independiente | Medición por un observador independiente | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | Las correcciones no se verifican | Repetir tras corregir | Retest tras la corrección | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | R · Repudio | Un hallazgo queda anotado sin dueño ni fecha | Dueño y fecha por hallazgo | Hallazgo con dueño y fecha | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | T · Manipulación | Un resultado registrado se modifica para que el ejercicio pase | Resultado inalterable; la corrección es una entrada nueva que cita la anterior | Resultado inalterable tras la medición | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Etiquetas STRIDE.** La autorización de quien no es el dueño, no está autenticado o es el propio coordinador (F07) es suplantación. El ejercicio fuera del alcance o sobre tráfico real sin aviso (F01, F10) es elevación de privilegios. El ejercicio que excede el impacto aceptado, la falla simultánea de varias dependencias, la falla que daña el servicio de un tercero que no la aceptó (F11) y las correcciones que no se verifican (F01, F10, F11, F02) son denegación de servicio. El criterio o el umbral que cambian tras ver el resultado, ya sea con el ejercicio en curso o después de terminarlo, detenerlo o medirlo, y el umbral que no es un objetivo aprobado (F05), el resultado sin medición real (F02) y el resultado modificado tras medirse (F04) son manipulación. El hallazgo sin dueño y la decisión sin rastro (F02, F04) son repudio; la respuesta con detalle y el registro con credenciales (F03, F04) son divulgación. **Riesgos de proceso:** «las correcciones no se verifican» y «un hallazgo queda anotado sin dueño ni fecha» (F02) son riesgos de calidad del proceso más que amenazas de un atacante; se conservan con la etiqueta D y R porque dejan a la organización sin una prueba que sostenga el hallazgo, y cada uno tiene mitigación, parámetro y caso. **Por qué F05 tiene filas STRIDE:** es un flujo interno del entorno y no lleva secretos, pero el criterio y el umbral que fija son lo que decide si el ejercicio pasa; el activo es la integridad de ese criterio.

**Qué es nuevo y qué se conservó.** Se conservaron los flujos F01 a F06 y las siete filas STRIDE, con una corrección: la fila de F02 «Un resultado sin medición real» citaba «Alcance de prueba autorizado» (V01), que prueba otra cosa; ahora cita «Medición por un observador independiente» (V06). Son nuevos los flujos F07, F08, F10 y F11, las zonas «Autorización del dueño», «Dependencia bajo prueba» y «Proveedor externo» y las demás filas.

### Flujos sin análisis STRIDE

Dos, con razón declarada ([ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) y [ADR-010](../../../../.atlas/decisiones/ADR-010-lectura-de-flujos-sin-stride.md)):

- **F08 (pedir autorización):** solicitud de lectura al dueño; no cambia estado ni lleva secretos. Las amenazas de la autorización están en la respuesta (F07). Riesgo residual: una solicitud con el riesgo subestimado, que acota el criterio fijado antes (V05).
- **F06 (evaluar condición de parada):** evaluación interna del observador; no cruza el límite de confianza ni lleva secretos. Que el ejercicio no se detenga está en F01 (V02). Riesgo residual: un tiempo mal medido, que acota la medición independiente (V06).

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Coordinador de ejercicio → Entorno autorizado y observador | Plan de prueba y autorización | exercise_id, scenario, target, objective_ref, stop_condition | 🔒 interno | El coordinador verifica alcance y condiciones de parada; el observador registra los tiempos. |
| F07 | Dueño del servicio → Entorno autorizado y observador | Autorización autenticada del dueño | exercise_id, owner_ref, alcance, ventana | 🔒 confidencial | El entorno comprueba que quien autoriza esté autenticado, sea el dueño y no sea el coordinador. |
| F08 | Entorno autorizado y observador → Dueño del servicio | Solicitud de autorización | exercise_id, alcance, ventana, riesgo | 🔒 interno | Solo autoriza el dueño del servicio |
| F05 | Entorno autorizado y observador → Criterios medibles | Definición | métrica, umbral | 🔒 interno | Sin criterio medible no hay ejercicio |
| F06 | Entorno autorizado y observador → Condición de parada | Evaluación | impacto, tiempo | 🔒 interno | La parada tiene precedencia |
| F10 | Entorno autorizado y observador → Dependencia bajo prueba | Orden de falla controlada | exercise_id, target, duración, radio | 🔒 confidencial | La falla se inyecta solo en la dependencia autorizada, una por ejercicio, y se deshace al parar. |
| F11 | Entorno autorizado y observador → Proveedor de la dependencia | Aviso y acuerdo con el proveedor | exercise_id, dependencia, ventana, acuerdo | 🔒 interno | Si la dependencia es de un tercero, el ejercicio no empieza sin su acuerdo. |
| F02 | Entorno autorizado y observador → Backlog de mejoras y retest | Resultado medido | exercise_id, observed_rto_seconds, observed_rpo_seconds, target_ref, status | 🔒 interno | El evaluador compara con objetivos aprobados y confirma la evidencia; no usa números inventados. |
| F03 | Entorno autorizado y observador → Coordinador de ejercicio | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Entorno autorizado y observador → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"exercise_id": "EX-01", "scenario": "falla de dependencia", "observed_rto_seconds": 300, "observed_rpo_seconds": 60, "target_ref": "OBJ-01", "status": "pass"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Alcance de prueba autorizado | `autorizado` | Entorno autorizado y observador | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-8: realizar pruebas de penetración con la frecuencia y sobre los sistemas definidos; la guía dice que todas las partes acuerdan las reglas de participación antes de empezar (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-4: probar el plan de contingencia con una frecuencia y unas pruebas definidas por la organización, revisar los resultados e iniciar acciones correctivas; la guía menciona listas de verificación, ejercicios de mesa, simulaciones (paralelas o de interrupción total) y ejercicios integrales (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Condición de parada obligatoria | `requerida; parada si la caída pasa de 15 minutos` | Coordinador de ejercicio | [Principles of Chaos Engineering](https://principlesofchaos.org/) · Minimizar el radio de impacto: se admite algún efecto negativo de corta duración, pero las consecuencias de los experimentos deben minimizarse y contenerse (contrastada con el texto de la página, leída el 2026-12-27; fuente no registrada en sources.json); [NIST SP 800-184](https://csrc.nist.gov/pubs/sp/800/184/final) · §3.1: es mucho mejor descubrir un problema operativo inesperado durante una prueba que durante un evento real, porque durante la prueba debería haber más recursos disponibles para resolverlo (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-4: probar el plan de contingencia con una frecuencia y unas pruebas definidas por la organización, revisar los resultados e iniciar acciones correctivas; la guía menciona listas de verificación, ejercicios de mesa, simulaciones (paralelas o de interrupción total) y ejercicios integrales (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V02 |
| Retest tras la corrección | `requerido` | Backlog de mejoras | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-4: probar el plan de contingencia con una frecuencia y unas pruebas definidas por la organización, revisar los resultados e iniciar acciones correctivas; la guía menciona listas de verificación, ejercicios de mesa, simulaciones (paralelas o de interrupción total) y ejercicios integrales (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-5: elaborar un plan de acción e hitos que documente las acciones para corregir las debilidades halladas en las evaluaciones, y actualizarlo con los hallazgos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-34 Rev.1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final) · §3.5: de cada ejercicio se documentan los resultados en un informe posterior y las acciones correctivas de las lecciones aprendidas se capturan para actualizar el plan (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría y las herramientas de registro contra el acceso, la modificación y el borrado no autorizados, y alertar si se detectan (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.AN-06 (R1 y N2): proteger la confidencialidad y la integridad de los registros de la respuesta y dejar el acceso solo a personal autorizado, porque pueden contener información sensible (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Criterios medibles fijados antes del ejercicio | `definidos y aprobados antes de inyectar la falla` | Entorno autorizado y observador | [Principles of Chaos Engineering](https://principlesofchaos.org/) · Los pasos del experimento son definir el estado estable como una salida medible del sistema, formular la hipótesis de que seguirá igual, introducir variables que reflejen eventos reales e intentar refutar la hipótesis; conviene centrarse en la salida medible y no en atributos internos (contrastada con el texto de la página, leída el 2026-12-27; fuente no registrada en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-3: probar la eficacia de la capacidad de respuesta a incidentes con las pruebas definidas; la guía menciona listas de verificación, ejercicios de mesa y simulaciones, y usar datos cualitativos y cuantitativos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Medición por un observador independiente | `observador distinto del coordinador` | Entorno autorizado y observador | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-4: probar el plan de contingencia con una frecuencia y unas pruebas definidas por la organización, revisar los resultados e iniciar acciones correctivas; la guía menciona listas de verificación, ejercicios de mesa, simulaciones (paralelas o de interrupción total) y ejercicios integrales (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-34 Rev.1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final) · §3.5: de cada ejercicio se documentan los resultados en un informe posterior (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-3: probar la eficacia de la capacidad de respuesta a incidentes con las pruebas definidas; la guía menciona listas de verificación, ejercicios de mesa y simulaciones, y usar datos cualitativos y cuantitativos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Objetivos aprobados como referencia | `los del análisis de impacto, no valores de ejemplo` | Coordinador de ejercicio | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-2: el plan de contingencia identifica las funciones esenciales, da objetivos de recuperación, prioridades de restauración y métricas, cubre la restauración plena sin deterioro de los controles, se protege de la divulgación y la modificación y se actualiza con las lecciones de las pruebas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-34 Rev.1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final) · §3.2.1: el RTO y el RPO se determinan con el análisis de impacto; el RTO debe ser normalmente menor que el MTD (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Radio de impacto acotado | `una dependencia por ejercicio` | Entorno autorizado y observador | [Principles of Chaos Engineering](https://principlesofchaos.org/) · Minimizar el radio de impacto, y variar eventos del mundo real, priorizados por impacto potencial o por frecuencia estimada (contrastada con el texto de la página, leída el 2026-12-27; fuente no registrada en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-4: probar el plan de contingencia con una frecuencia y unas pruebas definidas por la organización, revisar los resultados e iniciar acciones correctivas; la guía menciona listas de verificación, ejercicios de mesa, simulaciones (paralelas o de interrupción total) y ejercicios integrales (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Entorno del ejercicio acotado | `aislado o ventana autorizada` | Entorno autorizado y observador | [Principles of Chaos Engineering](https://principlesofchaos.org/) · Ejecutar experimentos en producción: los sistemas se comportan distinto según el entorno y el tráfico, y los principios prefieren experimentar sobre tráfico de producción (contrastada con el texto de la página, leída el 2026-12-27; fuente no registrada en sources.json); [NIST SP 800-34 Rev.1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final) · §3.5.3: un ejercicio valida el plan por discusión, ejecución en un entorno operativo simulado u otros medios que no usan el entorno operativo real (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-184](https://csrc.nist.gov/pubs/sp/800/184/final) · §3.1: conviene usar una combinación (el texto dice «should», una recomendación) de ejercicios y pruebas, aunque las pruebas pueden interrumpir las operaciones; un ejemplo es desconectar un sistema crítico de alta disponibilidad para comprobar que la conmutación ocurre sin problemas (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Autorización del dueño del servicio | `requerida y de otra persona` | Coordinador de ejercicio | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-8: realizar pruebas de penetración con la frecuencia y sobre los sistemas definidos; la guía dice que todas las partes acuerdan las reglas de participación antes de empezar (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: dividir funciones entre personas o roles distintos para reducir el riesgo de abuso de privilegios sin colusión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Hallazgo con dueño y fecha | `dueño y fecha por hallazgo` | Backlog de mejoras | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-5: elaborar un plan de acción e hitos que documente las acciones para corregir las debilidades halladas en las evaluaciones, y actualizarlo con los hallazgos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-2: el plan de contingencia identifica las funciones esenciales, da objetivos de recuperación, prioridades de restauración y métricas, cubre la restauración plena sin deterioro de los controles, se protege de la divulgación y la modificación y se actualiza con las lecciones de las pruebas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST CSF 2.0](https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final) · ID.IM-02: se identifican mejoras a partir de pruebas y ejercicios de seguridad, incluidos los hechos en coordinación con proveedores y terceros relevantes (contrastada con el texto del documento (CSWP 29, 26 de febrero de 2024), leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Acuerdo del proveedor en dependencias externas | `requerido si la dependencia es de un tercero` | Coordinador de ejercicio | [NIST CSF 2.0](https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final) · GV.SC-08: incluir a los proveedores y otros terceros relevantes en la planificación, la respuesta y la recuperación ante incidentes (contrastada con el texto del documento (CSWP 29, 26 de febrero de 2024), leído el 2026-12-27); [NIST IR 8374r1](https://csrc.nist.gov/pubs/ir/8374/r1/final) · GV.SC-08 aplicado al ransomware: la planificación de contingencia se coordina con los proveedores y terceros, y esa planificación incluye pruebas de las actividades previstas (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-4(1): coordinar las pruebas del plan con los responsables de los planes relacionados, como los de continuidad, recuperación ante desastres y respuesta a incidentes (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Resultado inalterable tras la medición | `sin cambios después de medir` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría y las herramientas de registro contra el acceso, la modificación y el borrado no autorizados, y alertar si se detectan (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7: emplear herramientas de verificación de integridad para detectar cambios no autorizados en el software, el firmware y la información, y actuar cuando se detecten; la guía incluye sumas de verificación y hashes criptográficos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

El catálogo OSCAL 5.2.0 (copia local) se leyó el 2026-12-27 para CP-2, CP-4, CP-4(1), CA-5, CA-8, AC-5, AU-3, AU-9, SI-7 e IR-3. Se extrajo el texto de los PDF de NIST SP 800-34 Rev. 1, SP 800-184, NIST CSF 2.0, NIST IR 8374r1 (2026) y SP 800-61 Rev. 3, y se leyó la página de los Principios de la ingeniería del caos (principlesofchaos.org, actualizada en 2019; fuente no registrada en `sources.json`). No se leyeron el Reglamento DORA (EUR-Lex devolvió una respuesta vacía), ISO 22301 (de pago) ni NIST SP 800-84. Las citas dicen qué texto se leyó y qué no cubre. Convención de lectura: cuando una cita dice «pide», «conviene» o «debería», la fuente usa «should» (recomendación) y no «must» o «shall» (requisito); en los pasajes de SP 800-209 (IS-SS, RA-SS y DP-SS) la fuente enuncia recomendaciones, de modo que un verbo en indicativo («se restauran», «se gestionan», «se guarda») no las convierte en requisito.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Alcance de prueba autorizado | CA-8 dice que todas las partes acuerdan las reglas de participación antes de empezar; CP-4 pide probar el plan con pruebas definidas. **Parcial:** CA-8 trata de pruebas de penetración, no de ejercicios de recuperación |
| Condición de parada obligatoria | Los principios del caos piden minimizar y contener las consecuencias y admiten un efecto negativo de corta duración; SP 800-184 §3.1 prefiere descubrir un problema en una prueba. **Hipótesis (valor):** ninguna fija el umbral; los 15 minutos son del laboratorio |
| Retest tras la corrección | CP-4 pide iniciar acciones correctivas, CA-5 un plan con hitos y SP 800-34 §3.5 capturar las acciones correctivas de las lecciones aprendidas. **Parcial:** ninguna exige repetir la prueba con el mismo criterio |
| Datos excluidos del registro | AU-3 dice qué contiene un registro, AU-9 pide protegerlo y RS.AN-06 de SP 800-61 Rev. 3 pide proteger los registros de respuesta. **Parcial:** ninguna enumera las exclusiones |
| Criterios medibles fijados antes del ejercicio | Los principios del caos piden definir el estado estable como una salida medible y formular la hipótesis antes de introducir variables; IR-3 dice que los datos cuantitativos ayudan a medir la eficacia. **Hipótesis:** ninguna pide registrar el criterio por escrito antes ni congelarlo durante el ejercicio |
| Medición por un observador independiente | CP-4 pide revisar los resultados, SP 800-34 §3.5 documentarlos en un informe posterior e IR-3 usar datos cuantitativos. **Hipótesis:** ninguna pide un observador distinto del coordinador |
| Objetivos aprobados como referencia | CP-2 pide objetivos y métricas; SP 800-34 §3.2.1 dice que el RTO y el RPO salen del análisis de impacto. **Parcial:** ninguna dice que un ejercicio sin objetivo aprobado no tenga veredicto |
| Radio de impacto acotado | Los principios del caos piden minimizar el radio de impacto y priorizar los eventos por impacto o frecuencia; CP-4 pide pruebas definidas. **Hipótesis:** el límite de una dependencia por ejercicio es del patrón |
| Entorno del ejercicio acotado | SP 800-34 §3.5.3 describe ejercicios que no usan el entorno operativo real y SP 800-184 §3.1 pide combinar ejercicios y pruebas, con el ejemplo de desconectar un sistema crítico de alta disponibilidad. **Discrepancia:** los principios del caos prefieren experimentar sobre tráfico de producción; el patrón parte de un laboratorio o de una ventana autorizada. **Hipótesis:** la regla «aislado o ventana con aviso» es del patrón |
| Autorización del dueño del servicio | CA-8 pide reglas de participación acordadas y AC-5 dividir funciones. **Hipótesis:** ninguna nombra quién autoriza un ejercicio de recuperación |
| Hallazgo con dueño y fecha | CA-5 pide un plan con acciones e hitos, CP-2 incorporar las lecciones aprendidas y CSF 2.0 ID.IM-02 identificar mejoras a partir de pruebas y ejercicios. **Hipótesis:** el campo dueño y fecha por hallazgo es del patrón |
| Acuerdo del proveedor en dependencias externas | CSF 2.0 GV.SC-08 y IR 8374r1 piden incluir a los proveedores en la planificación y las pruebas; CP-4(1) pide coordinar las pruebas con los responsables de planes relacionados. **Hipótesis:** ninguna exige un acuerdo previo para fallar un servicio de un tercero |
| Resultado inalterable tras la medición | AU-9 pide proteger la información de auditoría contra la modificación y SI-7 detectar cambios no autorizados. **Hipótesis:** aplicarlo al resultado de un ejercicio, con la corrección como entrada nueva, es del patrón |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Alcance de prueba autorizado | `autorizado` | el ejercicio solo toca los sistemas autorizados, en la ventana acordada | Un ejercicio provoca una caída real fuera de lo previsto. | Un alcance estrecho puede dejar sin probar interacciones. CA-8 habla de pruebas de penetración y se usa por su idea de reglas de participación acordadas; no trata de ejercicios de recuperación. | V01 |
| Condición de parada obligatoria | `requerida; parada si la caída pasa de 15 minutos` | todo ejercicio define cuándo se detiene para limitar el impacto, con un umbral medible y una parada manual | El ejercicio causa más daño que el beneficio. | Paradas muy sensibles cortan el ejercicio antes de aprender. Ninguna fuente fija el umbral: los 15 minutos son del laboratorio. | V02 |
| Retest tras la corrección | `requerido` | tras corregir una brecha, se repite la prueba con el mismo criterio para comprobar la mejora | Mejoras que nunca se verifican. | Repetir consume capacidad y tiempo. Ninguna fuente exige repetir con el mismo criterio; es del patrón. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. Ninguna fuente enumera las exclusiones. | V04 |
| Criterios medibles fijados antes del ejercicio | `definidos y aprobados antes de inyectar la falla` | el criterio de éxito, la métrica y el umbral se registran antes del ejercicio y no cambian durante él | El criterio se ajusta al resultado y cualquier ejercicio parece exitoso. | Un criterio rígido no admite aprender algo que no se previó; se corrige con un ejercicio nuevo y no con el mismo. Los principios del caos hablan de estado estable en producción; el requisito de fijarlo antes y por escrito es del patrón. | V05 |
| Medición por un observador independiente | `observador distinto del coordinador` | un observador que no es el coordinador mide los tiempos y los datos perdidos; sin su medición no hay resultado | El coordinador declara un éxito que nadie midió. | Un equipo pequeño no siempre tiene otra persona; se compensa con una medición automática verificable. CP-4 pide revisar los resultados; ninguna fuente pide un observador distinto. | V06 |
| Objetivos aprobados como referencia | `los del análisis de impacto, no valores de ejemplo` | el resultado se compara con los objetivos de recuperación aprobados por el dueño del servicio; sin objetivo aprobado, el ejercicio no pasa ni falla | El umbral se inventa o se ajusta al resultado y la comparación no significa nada. | Si el servicio no tiene objetivos aprobados, el ejercicio se pospone hasta fijarlos; eso retrasa la prueba. Los objetivos son de Continuidad del Negocio y solo se registra la dependencia. | V07 |
| Radio de impacto acotado | `una dependencia por ejercicio` | cada ejercicio falla una sola dependencia y el efecto sobre otras queda dentro de lo autorizado | Una falla simultánea de varias dependencias no permite saber cuál causó el efecto y amplía el daño. | Probar una dependencia por vez deja sin ver fallas combinadas; se programan ejercicios distintos. El límite de una dependencia es del patrón. | V08 |
| Entorno del ejercicio acotado | `aislado o ventana autorizada` | el ejercicio corre en un entorno aislado o en una ventana autorizada con aviso, nunca sobre tráfico real sin autorización | Un ejercicio sin ventana afecta a usuarios reales sin aviso. | Un entorno aislado no reproduce el tráfico real y puede dar una confianza falsa. Los principios del caos prefieren producción; el patrón parte de un laboratorio y declara la discrepancia. | V09 |
| Autorización del dueño del servicio | `requerida y de otra persona` | el dueño del servicio autoriza el ejercicio, el alcance y la ventana; no lo autoriza quien lo coordina | El coordinador lanza un ejercicio que el dueño del servicio no conoce. | Una aprobación lenta retrasa los ejercicios y empuja a hacerlos sin avisar. Ninguna fuente nombra quién autoriza un ejercicio de recuperación. | V10 |
| Hallazgo con dueño y fecha | `dueño y fecha por hallazgo` | cada hallazgo entra al backlog con un dueño y una fecha de nueva prueba | El hallazgo queda anotado y nadie lo corrige. | Plazos cortos para todo saturan al dueño; se priorizan por impacto. CA-5 y CP-2 piden planes con hitos y lecciones aprendidas; el campo dueño y fecha por hallazgo es del patrón. | V11 |
| Acuerdo del proveedor en dependencias externas | `requerido si la dependencia es de un tercero` | si la dependencia que falla es de un tercero, el ejercicio se coordina con ese proveedor y no se hace sin su acuerdo | Un ejercicio provoca una falla en un servicio que otro cliente comparte o rompe un contrato. | El acuerdo lleva tiempo y algunos proveedores no lo conceden; se prueba entonces con una simulación sin tocar su servicio. Ninguna fuente dice cómo se acuerda; es del dominio 03. | V12 |
| Resultado inalterable tras la medición | `sin cambios después de medir` | el resultado medido queda registrado y solo se corrige con una nueva entrada que cite la anterior | Alguien ajusta los tiempos observados para que el ejercicio pase. | Impedir correcciones obliga a una entrada nueva ante un error de captura. AU-9 y SI-7 piden proteger y verificar la integridad de la información; aplicarlos al resultado de un ejercicio es del patrón. | V13 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Entorno autorizado y observador | [Parámetros del componente](config.yaml) | [Alcance de prueba autorizado](Validacion.md#v01)<br>[Criterios medibles fijados antes del ejercicio](Validacion.md#v05)<br>[Medición por un observador independiente](Validacion.md#v06)<br>[Radio de impacto acotado](Validacion.md#v08)<br>[Entorno del ejercicio acotado](Validacion.md#v09) |
| Coordinador de ejercicio | [Parámetros del componente](config.yaml) | [Condición de parada obligatoria](Validacion.md#v02)<br>[Objetivos aprobados como referencia](Validacion.md#v07)<br>[Autorización del dueño del servicio](Validacion.md#v10)<br>[Acuerdo del proveedor en dependencias externas](Validacion.md#v12) |
| Backlog de mejoras | [Parámetros del componente](config.yaml) | [Retest tras la corrección](Validacion.md#v03)<br>[Hallazgo con dueño y fecha](Validacion.md#v11) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Resultado inalterable tras la medición](Validacion.md#v13) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_ejercicio_simulado.py`](pruebas/test_ejercicio_simulado.py) | Criterio de V01 a V13 contra un coordinador de ejercicios simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), con dependencias, objetivos, identidades y un backlog sintéticos en memoria, y contra variantes defectuosas de `config.yaml`. No hay dependencia, proveedor ni servicio reales: ninguna prueba inyecta una falla ni toca un sistema real. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1 y datos en memoria
```

## Operación y escenarios de fallo

- Impacto inesperado: parada inmediata (automática por umbral o manual) y análisis.
- Objetivo incumplido: hallazgo con dueño y fecha, mejora priorizada y retest.
- Falta de observador independiente: no se ejecuta.
- Falta de objetivo aprobado: el ejercicio se pospone hasta fijarlo; sin objetivo no hay veredicto.
- Dependencia de un tercero sin acuerdo: se hace una simulación que no toca su servicio.
- Dueño no disponible: el ejercicio espera; el coordinador no se autoriza a sí mismo.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; SP 800-34 Rev. 1, SP 800-184, CSF 2.0, IR 8374r1 y SP 800-61 Rev. 3 con su PDF; los Principios de la ingeniería del caos con su página. OWASP no aplica: el patrón no es una API ni una aplicación. No se leyó el Reglamento DORA (EUR-Lex devolvió una respuesta vacía); ISO 22301 es de pago y no se contrastó; SP 800-84 no se leyó.
- **Fuente no registrada:** `principlesofchaos.org` no está en `sources.json`. Cuatro parámetros la citan; hasta que el usuario la registre (ADR-006) suman puntos en la medición.
- **Producción:** los principios del caos prefieren experimentar sobre tráfico de producción. Este patrón parte de un laboratorio o de una ventana autorizada con aviso; es una decisión de seguridad del patrón y no una conclusión de la fuente.
- **Valores:** los 15 minutos de parada y el umbral de 120 minutos del ejemplo son hipótesis de laboratorio; los fija el dueño con base en los objetivos aprobados.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real. El simulador comprueba que `config.yaml` active las reglas del patrón, no que un coordinador real las cumpla. Quedan manuales el alcance y la ventana reales (V01), quién acciona la parada y cómo se deshace la falla (V02), el backlog real (V03), el registro real (V04), que el criterio sea el aprobado (V05), que el observador sea otra persona (V06), los objetivos reales (V07), el efecto sobre dependencias no previstas (V08), el entorno y los avisos reales (V09), la autenticación y quién es el dueño (V10), que el dueño del hallazgo lo acepte (V11), el acuerdo real con el proveedor (V12) y la protección real del almacén de resultados (V13).
- **Límite del simulador:** la autorización del dueño se ata al ejercicio y a las dependencias que nombra, pero no vence con el tiempo ni se consume; su vencimiento real queda manual (V10).
- **Ejercicios combinados:** probar una dependencia por vez deja sin ver las fallas simultáneas; no se modelan.
- **Dependencia con el dominio 03:** el acuerdo con el proveedor de una dependencia externa y su obligación contractual de permitir pruebas son de Seguridad de Terceros. Solo se registra.
- **Dependencia con el dominio 04:** la autenticación del dueño y del observador. Solo se registra.
- **Dependencia con Continuidad del Negocio y Disaster Recovery (dominio 13):** los objetivos de recuperación aprobados y el plan que el ejercicio pone a prueba son de esas capacidades. Solo se registra.
- **Citas:** no tuvieron revisión independiente. CA-8 se usa por una idea (reglas de participación) y no porque cubra ejercicios de recuperación.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.

## Adopción

1. Definir quién es el dueño del servicio y quién autoriza un ejercicio, distinto de quien lo coordina.
2. Tomar los objetivos de recuperación aprobados y fijar, por escrito y antes del ejercicio, la métrica y el umbral.
3. Montar el entorno aislado o acordar una ventana con aviso, y un observador independiente.
4. Definir la condición de parada, el umbral y quién puede detener el ejercicio a mano.
5. Fallar una sola dependencia por ejercicio y, si es de un tercero, acordarlo con el proveedor.
6. Registrar el resultado sin cambios, abrir cada hallazgo con dueño y fecha y repetir la prueba tras corregir.
7. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CP-2, CP-4, CP-4(1), CA-5, CA-8, AC-5, AU-3, AU-9, SI-7 e IR-3. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-27; la página de csrc.nist.gov no se leyó.
- [NIST SP 800-34 Rev.1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final): §3.2.1, §3.5 y §3.5.3. Se leyeron los pasajes citados del PDF el 2026-12-27.
- [NIST SP 800-184](https://csrc.nist.gov/pubs/sp/800/184/final): §3.1. Se leyó el pasaje citado del PDF el 2026-12-27.
- [NIST CSF 2.0](https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final): ID.IM-02 y GV.SC-08. Se leyó el texto de los resultados en el PDF el 2026-12-27.
- [NIST IR 8374r1](https://csrc.nist.gov/pubs/ir/8374/r1/final) (junio de 2026): GV.SC-08 aplicado al ransomware. Se leyó el pasaje del PDF el 2026-12-27.
- [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final): RS.AN-06. Se leyó el pasaje citado del PDF el 2026-12-27.
- [Principles of Chaos Engineering](https://principlesofchaos.org/) (última actualización 2019; fuente no registrada en sources.json): se leyó la página completa el 2026-12-27.
- [OSA SP-034 Cyber Resilience](../../../../osa/patterns/sp-034.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-034/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta local. Es el equivalente más cercano, aunque no trata de ejercicios de falla. Trae T-CR-010 (fallo de recuperación por procedimientos no probados u obsoletos; CP-04, IR-03, PM-14, CA-02); coincide con este patrón en CP-4 e IR-3. Ninguna de sus amenazas trata de la autorización, la parada o la medición de un ejercicio.
- Los demás valores (15 minutos de parada, el límite de una dependencia, la regla de entorno, el observador independiente y el dueño y la fecha por hallazgo) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
