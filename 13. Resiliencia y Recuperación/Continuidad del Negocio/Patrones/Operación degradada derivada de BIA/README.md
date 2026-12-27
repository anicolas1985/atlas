# Operación degradada derivada de BIA

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Un proceso crítico tiene un modo de operación degradado definido, derivado del análisis de impacto, y probado en ejercicios.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-27, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Tolerancias de la BIA vigente y aprobada, declaración de la interrupción por el dueño del proceso, autoridad y criterio de activación derivado del BIA, procedimiento alternativo íntegro y ejercitado, operación mínima con control alternativo, tope del modo degradado con escalamiento, registro de tiempo, impacto y transacciones, conciliación y cierre aprobado por el dueño |
| Fuera de alcance | Recuperación técnica ante desastres |
| Fuera de alcance ampliado (versión 0.2) | El proceso, los sistemas y las personas reales; hacer el análisis de impacto (lo hace el dueño con la organización); la recuperación técnica (capacidad Disaster Recovery); la identidad y la autenticación de las personas (dominio 04); los proveedores de los sistemas del proceso (dominio 03); la comunicación con las partes interesadas durante la contingencia |

## Aplicabilidad

**Úsalo cuando:** un proceso depende de sistemas que pueden fallar y la organización debe seguir operando de forma limitada.

**No lo uses (o adáptalo) cuando:** el proceso puede interrumpirse sin consecuencias.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Falla el sistema de cobro y el área de ventas no sabe cuánto puede esperar el negocio ni qué hacer mientras tanto. Improvisan cobros manuales sin registro. Al restaurar el sistema, hay miles de transacciones imposibles de conciliar.

**La idea.** El dueño del proceso documenta, con un análisis de impacto vigente, cuánto tolera una interrupción, de qué depende y cuál es el procedimiento alternativo. Al declarar la interrupción, una autoridad designada activa el modo degradado solo si la duración esperada supera el RTO, con la operación mínima, un control alternativo por cada control que falte y un tope que escala. Cada transacción se anota, el procedimiento se ejercita antes de necesitarlo y el cierre exige conciliar y la aprobación del dueño.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se declara la interrupción**

El dueño del proceso indica el impacto y el plazo tolerable.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORI["Dueño de proceso<br/>&nbsp;"]
  A["🧑‍💼 Dueño de proceso<br/>conoce el impacto"]
 end
 subgraph COO["Coordinación de continuidad<br/>&nbsp;"]
  B["🛡️ Coordinador de continuidad"]
 end
 A -->|"F01 · declaración de interrupción"| B
 B -->|"F03 · resultado"| A
 style ORI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style COO fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Dueño de proceso → Coordinador de continuidad | Análisis de impacto y declaración | process_id, dependency, impact, outage_ref | 🔒 interno | El coordinador verifica la tolerancia, la dependencia y el procedimiento alternativo autorizado. |
| F03 | Coordinador de continuidad → Dueño de proceso | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se activa el modo degradado**

El coordinador consulta el BIA y activa el procedimiento correspondiente.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph COO["Coordinación de continuidad<br/>&nbsp;"]
  B["🛡️ Coordinador de continuidad"]
  BIA[("📊 BIA: tolerancia y dependencias")]
  PRO[/"📘 Procedimiento degradado"/]
 end
 subgraph ACT["Autoridad de activación<br/>&nbsp;"]
  D["🛂 Autoridad de activación<br/>designada, con sucesor"]
 end
 B -->|"F05 · consultar tolerancia y dependencias"| BIA
 B -->|"F06 · seleccionar procedimiento"| PRO
 B -->|"F07 · pedir la activación"| D
 D -->|"F08 · autorización de activación"| B
 style COO fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style ACT fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Coordinador de continuidad → BIA: tolerancia y dependencias | Consulta de BIA | proceso, RTO | 🔒 interno | La decisión usa el BIA vigente |
| F06 | Coordinador de continuidad → Procedimiento degradado | Selección | procedimiento | 🔒 interno | Se ensaya antes de necesitarlo |
| F07 | Coordinador de continuidad → Autoridad de activación | Solicitud de activación | process_id, criterio, duración esperada | 🔒 interno | Solo se pide la activación si el criterio del BIA se cumple |
| F08 | Autoridad de activación → Coordinador de continuidad | Autorización de la autoridad designada | process_id, authority_ref, activation_ref | 🔒 interno | El coordinador comprueba que la autoridad sea la designada o su sucesor y que la autorización sea de ese proceso. |

**3. Se opera y se retorna**

El equipo opera con funciones reducidas y cada transacción queda anotada.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph COO["Coordinación de continuidad<br/>&nbsp;"]
  B["🛡️ Coordinador de continuidad"]
 end
 subgraph EQU["Operación<br/>&nbsp;"]
  C["🧑‍🔧 Equipo en modo degradado"]
  MAN[("📒 Registro manual de transacciones")]
 end
 subgraph OPS["Evidencia protegida<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · activación del modo degradado"| C
 B -.->|"F04 · decisión y correlación"| L
 C -->|"F09 · anotar transacciones 🔒"| MAN
 style COO fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style EQU fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Coordinador de continuidad → Equipo en modo degradado | Activación del modo degradado | process_id, plan_ref, mode, start_at | 🔒 interno | El equipo valida la operación mínima y sus límites; registra el tiempo y el impacto. |
| F04 | Coordinador de continuidad → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F09 | Equipo en modo degradado → Registro manual de transacciones | Registro manual de transacciones | process_id, transaction_ref, timestamp, operator_ref | 🔒 confidencial | Cada transacción se anota con número consecutivo, hora y operador; no se anotan credenciales ni tokens. |

**4. Se concilia y se vuelve a lo normal**

Lo anotado a mano se concilia contra el sistema principal y el dueño aprueba el cierre.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph EQU["Operación<br/>&nbsp;"]
  MAN[("📒 Registro manual de transacciones")]
 end
 subgraph RET["Retorno a lo normal<br/>&nbsp;"]
  CON{{"🧾 Conciliación y cierre"}}
  PRI[("⚙ Sistema principal restaurado")]
 end
 MAN -->|"F10 · entregar para conciliar 🔒"| CON
 CON -->|"F11 · retorno a lo normal 🔒"| PRI
 style EQU fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style RET fill:#f0fdfa,stroke:#0d9488,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F10 | Registro manual de transacciones → Conciliación y cierre | Conciliación | process_id, transacciones, diferencias | 🔒 confidencial | Se compara lo anotado con el sistema principal; las diferencias se resuelven antes de cerrar. |
| F11 | Conciliación y cierre → Sistema principal restaurado | Cierre del modo degradado | process_id, approval_ref, reconciliation_ref | 🔒 confidencial | El cierre exige la aprobación del dueño, distinta de quien operó, de ese proceso y de un solo uso. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟨 Gobierno y decisión · 🟩 Aplicación · 🧪 Aislado / recuperación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F11 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 🧑‍💼 Dueño de proceso<br/>conoce el impacto
 participant n_B as 🛡️ Coordinador de continuidad
 participant n_BIA as 📊 BIA: tolerancia y dependencias
 participant n_PRO as 📘 Procedimiento degradado
 participant n_D as 🛂 Autoridad de activación<br/>designada, con sucesor
 participant n_C as 🧑‍🔧 Equipo en modo degradado
 participant n_MAN as 📒 Registro manual de transacciones
 participant n_CON as 🧾 Conciliación y cierre
 participant n_PRI as ⚙ Sistema principal restaurado
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se declara la interrupción
 n_A->>n_B: F01 · declaración de interrupción
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_D: 2. Se activa el modo degradado
 n_B->>n_BIA: F05 · consultar tolerancia y dependencias
 n_B->>n_PRO: F06 · seleccionar procedimiento
 n_B->>n_D: F07 · pedir la activación
 n_D->>n_B: F08 · autorización de activación
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se opera y se retorna
 n_B->>n_C: F02 · activación del modo degradado
 n_B-->>n_L: F04 · decisión y correlación
 n_C->>n_MAN: F09 · anotar transacciones 🔒
 end
 rect rgb(245,243,255)
 Note over n_MAN,n_PRI: 4. Se concilia y se vuelve a lo normal
 n_MAN->>n_CON: F10 · entregar para conciliar 🔒
 n_CON->>n_PRI: F11 · retorno a lo normal 🔒
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una operación degradada

Falla el sistema de cobro. El dueño del proceso declara la interrupción (F01). El coordinador comprueba que el dueño sea quien declara y esté autenticado, que el análisis de impacto esté aprobado y revisado dentro del plazo y que la dependencia figure en él (F05). Si la duración esperada supera el RTO del análisis, pide la activación a la autoridad designada (F07), que la autoriza solo para ese proceso (F08). El coordinador selecciona el procedimiento alternativo y comprueba que su huella sea la de la versión aprobada y que esa versión se ejercitó dentro del plazo (F06). Activa el modo degradado en el equipo (F02), que hace solo las funciones de la operación mínima y usa un control alternativo por cada control que falta. Cada transacción se anota con número consecutivo, hora y operador (F09). Si el modo degradado pasa del MTD, se escala a una persona. Cuando vuelve el sistema principal, lo anotado se concilia contra él (F10) y el dueño, distinto de quien operó, aprueba el cierre con una aprobación de ese proceso y de un solo uso (F11). Cada decisión deja un evento sin credenciales ni tokens (F04) y el origen recibe solo la decisión y el motivo (F03).

**Qué es nuevo y qué se conservó.** Se conservaron las siete filas STRIDE, los flujos F01 a F06, los casos V01 a V04, los cuatro parámetros, las cuatro etapas por nombre, las tres vistas (la vista 3 cambia su texto), la historia (ampliada) y los nombres de zonas y nodos. Son nuevos los flujos F07 a F11, las zonas «Autoridad de activación» y «Retorno a lo normal», los nodos de la autoridad, del registro manual, de la conciliación y del sistema principal, la vista 4, la etapa 5 y las filas de declarante, BIA vigente, procedimiento íntegro, autoridad, criterio, operación mínima, tope, registro manual y cierre. F05 y F06, que no tenían análisis STRIDE ni razón, ahora tienen una fila cada uno.

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Medir el impacto"]
  direction TB
  sp1[" "]:::sep
  c1_1["Objetivos aprobados por el análisis de impacto"]:::ctl
  c1_2["BIA vigente y revisado"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Preparar la alternativa"]
  direction TB
  sp2[" "]:::sep
  c2_1["Procedimiento alternativo ejercitado"]:::ctl
  c2_2["Procedimiento íntegro y versionado"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Operar degradado"]
  direction TB
  sp3[" "]:::sep
  c3_1["Declarante autorizado de la interrupción"]:::ctl
  c3_2["Autoridad de activación designada"]:::ctl
  c3_3["Criterio de activación derivado del BIA"]:::ctl
  c3_4["Operación mínima y control alternativo"]:::ctl
  c3_5["Tope del modo degradado y escalamiento"]:::ctl
  c3_6["Registro del modo degradado"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3 ~~~ c3_4 ~~~ c3_5 ~~~ c3_6
 end
 subgraph S4["4 · Registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Datos excluidos del registro"]:::ctl
  sp4 ~~~ c4_1
 end
 subgraph S5["5 · Volver a lo normal"]
  direction TB
  sp5[" "]:::sep
  c5_1["Cierre con conciliación y aprobación del dueño"]:::ctl
  sp5 ~~~ c5_1
 end
 S1 --> S2 --> S3 --> S4 --> S5
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S5 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c3_4 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c3_5 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c3_6 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v12" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Se desconoce cuánto tolera el proceso"]:::amen
  g1_2["Una dependencia crítica no está identificada"]:::amen
  g1_3["El procedimiento alternativo nunca se ensayó y no funciona"]:::amen
  g1_4["No se puede conciliar lo hecho en modo degradado"]:::amen
  g1_5["La respuesta o el registro revelan por qué falló una validación o guardan credenciales"]:::amen
  g1_6["Activa el modo degradado quien no es la autoridad designada"]:::amen
  g1_7["Se activa sin que se cumpla el criterio derivado del BIA"]:::amen
  g1_8["El equipo opera funciones fuera de la operación mínima o sin control alternativo"]:::amen
  g1_9["El modo degradado se prolonga más allá de lo tolerable"]:::amen
  g1_10["Se decide con un BIA sin aprobar o vencido"]:::amen
  g1_11["Se selecciona un procedimiento modificado sin aprobación"]:::amen
  g1_12["Declara la interrupción quien no es el dueño del proceso"]:::amen
  g1_13["Se vuelve a lo normal con diferencias sin resolver o sin aprobación del dueño"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-34 Rev.1, SP 800-184 y CSF 2.0 con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CP-2"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · RA-9"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CP-4"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CP-10"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · CP-12"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · CP-13"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · AU-9"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · IA-2"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Medir el impacto** — _¿Cuánto tolera?_<br>Si falla: objetivos sin base.
- **2 · Preparar la alternativa** — _¿Funciona?_<br>Si falla: plan que nunca se probó.
- **3 · Operar degradado** — _¿Qué se hace?_<br>Si falla: improvisación.
- **4 · Registrar** — _¿Qué se decidió?_<br>Si falla: sin trazabilidad.
- **5 · Volver a lo normal** — _¿Lo hecho a mano cuadra y el dueño aprueba el cierre?_<br>Si falla: transacciones perdidas o un cierre que nadie aprobó.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Medir el impacto | Objetivos aprobados por el análisis de impacto | [Validacion.md#v01](Validacion.md#v01) |
|  | BIA vigente y revisado | [Validacion.md#v09](Validacion.md#v09) |
| 2 · Preparar la alternativa | Procedimiento alternativo ejercitado | [Validacion.md#v02](Validacion.md#v02) |
|  | Procedimiento íntegro y versionado | [Validacion.md#v10](Validacion.md#v10) |
| 3 · Operar degradado | Declarante autorizado de la interrupción | [Validacion.md#v11](Validacion.md#v11) |
|  | Autoridad de activación designada | [Validacion.md#v05](Validacion.md#v05) |
|  | Criterio de activación derivado del BIA | [Validacion.md#v06](Validacion.md#v06) |
|  | Operación mínima y control alternativo | [Validacion.md#v07](Validacion.md#v07) |
|  | Tope del modo degradado y escalamiento | [Validacion.md#v08](Validacion.md#v08) |
|  | Registro del modo degradado | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
| 5 · Volver a lo normal | Cierre con conciliación y aprobación del dueño | [Validacion.md#v12](Validacion.md#v12) |

**Riesgos cubiertos:** [Se desconoce cuánto tolera el proceso](Validacion.md#v01) · [Una dependencia crítica no está identificada](Validacion.md#v01) · [El procedimiento alternativo nunca se ensayó y no funciona](Validacion.md#v02) · [No se puede conciliar lo hecho en modo degradado](Validacion.md#v03) · [La respuesta o el registro revelan por qué falló una validación o guardan credenciales](Validacion.md#v04) · [Activa el modo degradado quien no es la autoridad designada](Validacion.md#v05) · [Se activa sin que se cumpla el criterio derivado del BIA](Validacion.md#v06) · [El equipo opera funciones fuera de la operación mínima o sin control alternativo](Validacion.md#v07) · [El modo degradado se prolonga más allá de lo tolerable](Validacion.md#v08) · [Se decide con un BIA sin aprobar o vencido](Validacion.md#v09) · [Se selecciona un procedimiento modificado sin aprobación](Validacion.md#v10) · [Declara la interrupción quien no es el dueño del proceso](Validacion.md#v11) · [Se vuelve a lo normal con diferencias sin resolver o sin aprobación del dueño](Validacion.md#v12)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-34 Rev.1, SP 800-184 y CSF 2.0 con su texto):** [NIST SP 800-53 Rev.5 · CP-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · RA-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-13](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-2](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | D · Denegación de servicio | Se desconoce cuánto tolera el proceso | Objetivos aprobados por BIA | Objetivos aprobados por el análisis de impacto | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Una dependencia crítica no está identificada | Dependencias en el análisis | Objetivos aprobados por el análisis de impacto | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Declara la interrupción quien no es el dueño del proceso, o sin haberse autenticado | Solo declara el dueño registrado en el BIA, autenticado | Declarante autorizado de la interrupción | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F05 | T · Manipulación | Se decide con un BIA sin aprobar o sin revisar desde hace tiempo | Solo se consulta el BIA aprobado y revisado dentro del plazo | BIA vigente y revisado | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F06 | T · Manipulación | Se selecciona un procedimiento modificado sin aprobación | El procedimiento se activa solo si su huella coincide con la versión aprobada | Procedimiento íntegro y versionado | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F08 | S · Suplantación | Activa el modo degradado quien no es la autoridad designada ni su sucesor | Solo la autoridad designada o su sucesor autoriza, y la autorización se ata al proceso | Autoridad de activación designada | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F08 | E · Elevación de privilegios | Se activa sin que se cumpla el criterio derivado del BIA | La activación exige que la duración esperada supere el RTO del BIA | Criterio de activación derivado del BIA | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | El procedimiento alternativo nunca se ensayó y no funciona | Procedimiento alternativo ejercitado | Procedimiento alternativo ejercitado | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F02 | R · Repudio | No se puede conciliar lo hecho en modo degradado | Registro de tiempo, impacto y transacciones | Registro del modo degradado | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | El equipo opera funciones fuera de la operación mínima o sin un control alternativo cuando falta el principal | Solo las funciones de la operación mínima del BIA, cada una con su control alternativo | Operación mínima y control alternativo | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | El modo degradado se prolonga más allá de lo tolerable sin que nadie decida | Al superar el MTD aprobado se escala a una persona | Tope del modo degradado y escalamiento | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F09 | T · Manipulación | Una transacción hecha en modo degradado no se anota o se altera | Registro consecutivo de cada transacción con hora y operador | Registro del modo degradado | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F09 | I · Divulgación de información | El registro manual guarda credenciales, tokens o datos de más | Excluir credenciales y tokens del registro | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F10 | T · Manipulación | Se cierra el modo degradado con diferencias sin resolver, como huecos o duplicados | Conciliación contra el sistema principal antes de cerrar | Cierre con conciliación y aprobación del dueño | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F11 | E · Elevación de privilegios | Se vuelve a lo normal sin aprobación del dueño, con la de otro proceso, con la de quien operó o con una ya usada | Aprobación del dueño, distinta de quien operó, atada al proceso y de un solo uso | Cierre con conciliación y aprobación del dueño | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

### Flujos sin análisis STRIDE

Uno, con razón declarada ([ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) y [ADR-010](../../../../.atlas/decisiones/ADR-010-lectura-de-flujos-sin-stride.md)):

- **F07 (pedir la activación):** solicitud de lectura a la autoridad designada; no cambia ningún estado ni lleva secretos. Las amenazas de la autorización están en la respuesta (F08). Riesgo residual: una solicitud con datos de más, que acota el registro sin datos sensibles (V04).

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Dueño de proceso → Coordinador de continuidad | Análisis de impacto y declaración | process_id, dependency, impact, outage_ref | 🔒 interno | El coordinador verifica la tolerancia, la dependencia y el procedimiento alternativo autorizado. |
| F05 | Coordinador de continuidad → BIA: tolerancia y dependencias | Consulta de BIA | proceso, RTO | 🔒 interno | La decisión usa el BIA vigente |
| F06 | Coordinador de continuidad → Procedimiento degradado | Selección | procedimiento | 🔒 interno | Se ensaya antes de necesitarlo |
| F07 | Coordinador de continuidad → Autoridad de activación | Solicitud de activación | process_id, criterio, duración esperada | 🔒 interno | Solo se pide la activación si el criterio del BIA se cumple |
| F08 | Autoridad de activación → Coordinador de continuidad | Autorización de la autoridad designada | process_id, authority_ref, activation_ref | 🔒 interno | El coordinador comprueba que la autoridad sea la designada o su sucesor y que la autorización sea de ese proceso. |
| F02 | Coordinador de continuidad → Equipo en modo degradado | Activación del modo degradado | process_id, plan_ref, mode, start_at | 🔒 interno | El equipo valida la operación mínima y sus límites; registra el tiempo y el impacto. |
| F03 | Coordinador de continuidad → Dueño de proceso | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Coordinador de continuidad → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F09 | Equipo en modo degradado → Registro manual de transacciones | Registro manual de transacciones | process_id, transaction_ref, timestamp, operator_ref | 🔒 confidencial | Cada transacción se anota con número consecutivo, hora y operador; no se anotan credenciales ni tokens. |
| F10 | Registro manual de transacciones → Conciliación y cierre | Conciliación | process_id, transacciones, diferencias | 🔒 confidencial | Se compara lo anotado con el sistema principal; las diferencias se resuelven antes de cerrar. |
| F11 | Conciliación y cierre → Sistema principal restaurado | Cierre del modo degradado | process_id, approval_ref, reconciliation_ref | 🔒 confidencial | El cierre exige la aprobación del dueño, distinta de quien operó, de ese proceso y de un solo uso. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"process_id": "P-01", "dependency": "sistema-cobro", "impact": "alto", "plan_ref": "PL-01", "mode": "degradado", "start_at": "2030-01-01T00:00:00Z"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Objetivos aprobados por el análisis de impacto | `aprobados` | Coordinador de continuidad | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-2: el plan de contingencia identifica las funciones esenciales, da objetivos de recuperación, prioridades de restauración y métricas, y cubre cómo mantener las funciones esenciales pese a una interrupción, un compromiso o una falla (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-9: el análisis de criticidad identifica componentes y funciones críticos y sus dependencias, y mide la criticidad por el efecto de su falla en las misiones (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-34 Rev.1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final) · §3.2.1: el análisis de impacto identifica los procesos y su criticidad y, con sus dueños, fija el tiempo de inactividad tolerable (MTD); el RTO debe normalmente ser menor que el MTD (el texto dice must normally) (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Procedimiento alternativo ejercitado | `ejercitado` | Equipo de operación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-4: probar el plan de contingencia para determinar su eficacia y la preparación para ejecutarlo, revisar los resultados e iniciar acciones correctivas; la guía menciona listas de verificación, recorridos, simulaciones y ejercicios completos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-34 Rev.1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final) · §3.5.1: las pruebas validan la operabilidad del plan; conviene que el plan de prueba tenga objetivos y criterios de éxito (el texto dice should); §3.5: los eventos de prueba, capacitación y ejercicio deberían hacerse periódicamente y tras cambios de la organización o del sistema (should) (contrastada con el texto del documento, leído el 2026-12-27); [NIST CSF 2.0](https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final) · ID.IM-02: las mejoras se identifican a partir de pruebas y ejercicios de seguridad (contrastada con el texto del documento (CSWP 29, 26 de febrero de 2024), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Registro del modo degradado | `tiempo, impacto y transacciones` | Equipo de operación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-2: el plan se actualiza con los problemas encontrados y se incorporan las lecciones de las actividades de contingencia reales (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-10: la reconstitución incluye desactivar las capacidades provisionales usadas durante la recuperación y evaluar las capacidades plenamente restauradas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-34 Rev.1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final) · §4.4: todos los eventos de recuperación y reconstitución deberían documentarse, con las acciones tomadas y los problemas encontrados, y un informe posterior con lecciones aprendidas actualiza el plan (el texto dice should) (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: el registro de auditoría establece qué ocurrió, cuándo, dónde, su origen, su resultado y la identidad asociada; la guía advierte que el registro puede revelar datos personales (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría y las herramientas de registro del acceso, la modificación y el borrado no autorizados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Autoridad de activación designada | `una persona designada, con sucesor` | Coordinador de continuidad | [NIST SP 800-34 Rev.1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final) · §4.2.1: el plan se activa si se cumple un criterio de activación y la autoridad designada lo activa; en una nota, el texto dice que solo una persona debería tener esa autoridad y que un sucesor debería identificarse con claridad (should) (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-184](https://csrc.nist.gov/pubs/sp/800/184/final) · §2.3.3: la organización debería definir y documentar quién tiene autoridad para invocar el plan de recuperación (el texto dice should) (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Criterio de activación derivado del BIA | `duración esperada mayor que el RTO` | Coordinador de continuidad | [NIST SP 800-34 Rev.1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final) · §4.2.1: los criterios de activación son propios de cada organización, deberían estar en la política de planeación y pueden basarse en la extensión del daño, la criticidad del sistema y una duración esperada de la interrupción mayor que el RTO (el texto dice should) (contrastada con el texto del documento, leído el 2026-12-27); [NIST CSF 2.0](https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final) · RS.MA-05: se aplican los criterios para iniciar la recuperación tras un incidente (contrastada con el texto del documento (CSWP 29, 26 de febrero de 2024), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Operación mínima y control alternativo | `solo la operación mínima, con control alternativo` | Equipo de operación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-2: la guía incluye entre las acciones del plan la degradación ordenada, el modo manual y la operación en modos reservados para cuando el sistema está bajo ataque, y el plan cubre la restauración plena sin deterioro de los controles (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-12: el modo seguro restringe las operaciones a funciones seleccionadas cuando se detectan ciertas condiciones (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-13: cuando el medio principal de una función de seguridad no está disponible o está comprometido, se emplean mecanismos alternativos, que pueden ser menos eficaces pero evitan frenar la operación (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Tope del modo degradado y escalamiento | `escalar al superar el MTD` | Equipo de operación | [NIST SP 800-34 Rev.1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final) · §3.2.1: el MTD es el tiempo total que el dueño está dispuesto a aceptar; si no es posible cumplir el RTO y el MTD es inflexible, debería iniciarse un plan de acción y de hitos (el texto dice should) (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-34 Rev.1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final) · §4.3.3: los procedimientos de escalamiento deberían definir los eventos, umbrales u otros disparadores que exigen una acción adicional, como notificar a más personal, informar a la dirección o pedir recursos (el texto dice should) (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| BIA vigente y revisado | `revisado cada 12 meses y tras cambios` | Coordinador de continuidad | [NIST SP 800-34 Rev.1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final) · §3.2: el análisis de impacto debería hacerse en la fase de inicio y puede repetirse cuando el diseño del sistema evoluciona y sus componentes cambian (el texto dice should) (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-2: el plan se revisa con una frecuencia definida y se actualiza ante cambios en la organización, el sistema o el entorno y ante problemas encontrados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-9: el análisis de criticidad se hace cuando se desarrolla, modifica o actualiza una arquitectura o un diseño (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Procedimiento íntegro y versionado | `versión aprobada y su huella` | Coordinador de continuidad | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-2: el plan se aprueba, se distribuye a quienes corresponde y se protege de la divulgación y la modificación no autorizadas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Declarante autorizado de la interrupción | `solo el dueño del proceso, autenticado` | Coordinador de continuidad | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-2: identificar y autenticar de forma única a los usuarios de la organización (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-34 Rev.1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final) · §3.2.1: el coordinador, con los dueños del proceso, determina el tiempo de inactividad aceptable de cada proceso (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Cierre con conciliación y aprobación del dueño | `conciliado, con aprobación del dueño` | Equipo de operación | [NIST SP 800-34 Rev.1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final) · §4.4: la validación de la recuperación normalmente incluye pruebas de datos y de funcionalidad (el texto dice typically); la declaración de que la reconstitución terminó puede hacerse en un registro de reconstitución u otra documentación (el texto dice may); la desactivación del plan incluye notificaciones y limpieza (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-10: la reconstitución incluye desactivar las capacidades provisionales y evaluar las capacidades plenamente restauradas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: dividir las funciones entre personas o roles distintos reduce el riesgo de abuso de privilegios sin colusión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

El catálogo OSCAL 5.2.0 (copia local) se leyó el 2026-12-27 para CP-2, CP-4, CP-10, CP-12, CP-13, RA-9, AU-3, AU-9, AC-5 e IA-2. Se extrajo el texto de los PDF de NIST SP 800-34 Rev. 1 (2010), SP 800-184 (2016) y NIST CSF 2.0 (CSWP 29, 2024) y se leyeron los pasajes citados. No se leyeron el Reglamento DORA (EUR-Lex devolvió una página sin el texto del reglamento), ISO 22301 (de pago) ni NIST SP 800-84. Las citas dicen qué texto se leyó y qué no cubre. Convención de lectura: cuando una cita dice «pide», «conviene» o «debería», la fuente usa «should» (recomendación) y no «must» o «shall» (requisito).

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Objetivos aprobados por el análisis de impacto | CP-2 pide objetivos de recuperación, prioridades y métricas; RA-9 pide identificar funciones críticas y sus dependencias; SP 800-34 §3.2.1 fija con los dueños el tiempo de inactividad tolerable y dice que el RTO debe normalmente ser menor que el MTD (must normally). **Parcial:** ninguna dice que un análisis sin aprobar no active el modo degradado; es del patrón |
| Procedimiento alternativo ejercitado | CP-4 pide probar el plan; SP 800-34 §3.5 pide eventos periódicos y tras cambios, y §3.5.1 criterios de éxito; CSF 2.0 ID.IM-02 saca mejoras de los ejercicios. **Hipótesis (valor):** los 12 meses de edad máxima son del laboratorio |
| Registro del modo degradado | CP-2 incorpora lo aprendido de actividades reales; SP 800-34 §4.4 pide documentar los eventos con acciones y problemas. **Parcial:** ninguna enumera los campos de una transacción ni pide un número consecutivo |
| Datos excluidos del registro | AU-3 dice qué contiene un registro y advierte del riesgo de datos personales; AU-9 pide protegerlo. **Parcial:** ninguna enumera las exclusiones |
| Autoridad de activación designada | SP 800-34 §4.2.1 y su nota 31 piden una autoridad designada, una sola persona y un sucesor; SP 800-184 §2.3.3 pide definir quién invoca el plan. Coinciden con el valor |
| Criterio de activación derivado del BIA | SP 800-34 §4.2.1 da la duración esperada mayor que el RTO como uno de los criterios posibles; CSF 2.0 RS.MA-05 pide aplicar criterios para iniciar la recuperación. **Parcial:** el texto da el criterio como una opción entre varias |
| Operación mínima y control alternativo | CP-2 menciona la degradación ordenada y el modo manual, CP-12 el modo seguro con funciones restringidas y CP-13 los mecanismos alternativos. **Hipótesis:** ninguna dice que la lista salga del BIA ni que cada control omitido exija un reemplazo |
| Tope del modo degradado y escalamiento | SP 800-34 §3.2.1 define el MTD y pide un plan de acción si el RTO no se puede cumplir con un MTD inflexible; §4.3.3 pide definir umbrales de escalamiento. **Hipótesis:** que el umbral sea el MTD del BIA es del patrón |
| BIA vigente y revisado | SP 800-34 §3.2 dice que el análisis puede repetirse cuando el diseño cambia; CP-2 y RA-9 piden actualizar ante cambios. **Hipótesis (valor):** los 12 meses son del laboratorio |
| Procedimiento íntegro y versionado | CP-2 pide aprobar el plan y protegerlo de la modificación no autorizada. **Hipótesis:** ninguna pide una huella; comprobar la versión aprobada con una huella es del patrón |
| Declarante autorizado de la interrupción | IA-2 pide identificar y autenticar de forma única; SP 800-34 §3.2.1 hace que el dueño determine el tiempo tolerable. **Hipótesis:** ninguna dice quién puede declarar la interrupción |
| Cierre con conciliación y aprobación del dueño | SP 800-34 §4.4 describe la validación normalmente con pruebas de datos y de funcionalidad y dice que el fin puede declararse en un registro; CP-10 incluye desactivar lo provisional; AC-5 pide dividir funciones. **Hipótesis:** ninguna pide la aprobación del dueño ni que sea de un solo uso |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Objetivos aprobados por el análisis de impacto | `aprobados` | RTO y MTD aprobados por el dueño del proceso con base en el análisis de impacto; un análisis sin aprobar, o una dependencia que no figura en él, no activa el modo degradado | Objetivos sin fundamento que no se pueden cumplir, o una dependencia crítica fuera del análisis que nadie cubre. | Objetivos muy ajustados exigen inversión alta. Las fuentes piden que los objetivos salgan del análisis; los valores concretos de cada proceso son de cada organización. | V01 |
| Procedimiento alternativo ejercitado | `ejercitado` | el procedimiento alternativo se ejercita de forma periódica y después de cada cambio, con criterios de éxito; el laboratorio fija 12 meses como edad máxima del último ejercicio | Un plan que nunca se usó, o que cambió desde su último ejercicio, falla al necesitarlo. | Los ejercicios consumen tiempo y capacidad. Ninguna fuente fija una frecuencia numérica: los 12 meses son del laboratorio. | V02 |
| Registro del modo degradado | `tiempo, impacto y transacciones` | durante el modo degradado se registra el inicio, el impacto y cada transacción, con número consecutivo, para conciliar | Imposible conciliar después de la crisis. | Registrar en plena crisis añade carga; se simplifica el formato. Ninguna fuente enumera los campos de una transacción: son del patrón. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible; la respuesta al origen no explica por qué falló | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. Ninguna fuente enumera las exclusiones: son del patrón. | V04 |
| Autoridad de activación designada | `una persona designada, con sucesor` | la activación la autoriza la autoridad designada o su sucesor, y la autorización se ata al proceso | Cualquiera activa el modo degradado, o nadie se atreve a hacerlo. | Una sola persona designada es un cuello de botella si no está; por eso el sucesor es parte del valor. | V05 |
| Criterio de activación derivado del BIA | `duración esperada mayor que el RTO` | el modo degradado se activa cuando la duración esperada de la interrupción supera el RTO aprobado en el BIA | Se activa el modo degradado por cualquier falla breve y se pierde eficiencia, o se tarda en activarlo. | Un criterio demasiado estricto retrasa la activación. El texto da la duración mayor que el RTO como un criterio posible; que sea el del patrón es una elección. | V06 |
| Operación mínima y control alternativo | `solo la operación mínima, con control alternativo` | en modo degradado solo se hacen las funciones de la operación mínima del BIA, y cada control que no esté disponible se reemplaza por uno alternativo declarado | Se opera con funciones fuera de lo previsto y sin controles, y el modo degradado se vuelve un atajo. | Una operación mínima demasiado corta frena al negocio. Ninguna fuente dice que la lista de funciones salga del BIA ni que cada control omitido exija un reemplazo: es del patrón. | V07 |
| Tope del modo degradado y escalamiento | `escalar al superar el MTD` | si el modo degradado supera el MTD aprobado, se escala a una persona que decide; no continúa por inercia | El modo degradado se prolonga sin que nadie decida si es tolerable. | Escalar en cada demora genera ruido. El texto pide definir umbrales de escalamiento; que el umbral sea el MTD del BIA es del patrón. | V08 |
| BIA vigente y revisado | `revisado cada 12 meses y tras cambios` | el BIA se revisa en un plazo definido y tras cambios del proceso o del sistema; uno vencido no se usa para decidir | Se decide con tolerancias que ya no describen el proceso. | Revisar a menudo consume tiempo del dueño. Las fuentes piden revisar tras cambios; el plazo de 12 meses es del laboratorio. | V09 |
| Procedimiento íntegro y versionado | `versión aprobada y su huella` | el procedimiento alternativo que se selecciona es la versión aprobada y su huella coincide con la aprobada | Se ejecuta un procedimiento alterado o distinto del ensayado. | Cada cambio exige aprobar y volver a ejercitar. Ninguna fuente pide una huella: comprobar la versión aprobada con una huella es del patrón. | V10 |
| Declarante autorizado de la interrupción | `solo el dueño del proceso, autenticado` | declara la interrupción el dueño registrado del proceso, autenticado; una declaración sin proceso, dependencia o declarante se rechaza | Una declaración falsa o hecha por quien no conoce el impacto activa el modo degradado sin motivo. | Si el dueño no está disponible, la declaración se retrasa. Ninguna fuente dice quién puede declarar la interrupción: es del patrón. | V11 |
| Cierre con conciliación y aprobación del dueño | `conciliado, con aprobación del dueño` | se concilia lo anotado contra el sistema principal, y el dueño del proceso, distinto de quien operó, aprueba el cierre con una aprobación de ese proceso y de un solo uso | Se vuelve a lo normal con transacciones perdidas o duplicadas, y sin que nadie lo apruebe. | Una aprobación por cierre añade un paso al final de una crisis. Ninguna fuente pide la aprobación del dueño ni que sea de un solo uso: es del patrón. | V12 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Coordinador de continuidad | [Parámetros del componente](config.yaml) | [Objetivos aprobados por el análisis de impacto](Validacion.md#v01)<br>[Autoridad de activación designada](Validacion.md#v05)<br>[Criterio de activación derivado del BIA](Validacion.md#v06)<br>[BIA vigente y revisado](Validacion.md#v09)<br>[Procedimiento íntegro y versionado](Validacion.md#v10)<br>[Declarante autorizado de la interrupción](Validacion.md#v11) |
| Equipo de operación | [Parámetros del componente](config.yaml) | [Procedimiento alternativo ejercitado](Validacion.md#v02)<br>[Registro del modo degradado](Validacion.md#v03)<br>[Operación mínima y control alternativo](Validacion.md#v07)<br>[Tope del modo degradado y escalamiento](Validacion.md#v08)<br>[Cierre con conciliación y aprobación del dueño](Validacion.md#v12) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_degradada_simulada.py`](pruebas/test_degradada_simulada.py) | Criterio de V01 a V12 contra un coordinador de continuidad simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), con un análisis de impacto, un procedimiento, una autoridad y un registro manual sintéticos y en memoria, y contra variantes defectuosas de `config.yaml`. No hay procesos, sistemas ni personas reales: ninguna prueba toca otro sistema. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1 y datos en memoria
```

## Operación y escenarios de fallo

- Dependencia no recuperable: extender el modo degradado con aprobación; la extensión pasa otra vez por la autoridad de activación.
- Modo degradado supera la tolerancia: escalar a una persona, que decide si extiende, cambia de estrategia o declara el incumplimiento del MTD.
- Regreso a lo normal: conciliar antes de cerrar, y cerrar solo con la aprobación del dueño.
- Análisis de impacto vencido o sin aprobar: no se usa y no se activa el modo degradado. Cualquier procedimiento manual de emergencia que defina el dueño queda fuera de este patrón: no pasa por la autoridad de activación, ni por el registro, ni por el tope, y el patrón no lo controla. Se revisa el análisis después.
- Procedimiento con huella distinta de la aprobada: no se activa; se recupera la versión aprobada o se aprueba el cambio y se ejercita.
- Registro protegido no disponible: continuar con el registro manual y reconciliar después; sin evidencia no se cierra.

## Riesgo residual y límites

- **Completitud del análisis:** una dependencia o una función no declarada en el análisis no activa el modo degradado; se descubre solo ejercitando.
- **Valores:** los 12 meses de revisión del análisis y de edad máxima del ejercicio, el RTO de 4 horas y el MTD de 24 son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; SP 800-34 Rev. 1, SP 800-184 y CSF 2.0 con su PDF. OWASP no aplica: el patrón no es una API ni una aplicación. No se leyó el Reglamento DORA (EUR-Lex devolvió una página sin el texto del reglamento); ISO 22301 es de pago y no se contrastó; SP 800-84 no se leyó.
- **Ejecución:** ninguna prueba se ejecutó contra un proceso real. El simulador comprueba que `config.yaml` active las reglas del patrón, no que un coordinador real las cumpla. Quedan manuales que el análisis real refleje el proceso (V01, V09), el ejercicio real y su resultado (V02), el formato del registro manual (V03), el registro real (V04), la designación real de la autoridad (V05), la estimación real de la duración (V06), que el control alternativo compense al que falta (V07), quién recibe el escalamiento (V08), el control de cambios del procedimiento (V10), la autenticación real (V11) y la resolución real de diferencias (V12).
- **Integridad del BIA:** el patrón comprueba que el BIA esté aprobado y revisado a tiempo, pero la aprobación es una marca, no una huella: una alteración del BIA después de aprobarlo no se detecta. Queda al control de cambios del propio BIA; el procedimiento alternativo sí tiene huella (V10).
- **Límite del simulador:** la aprobación del cierre se ata al proceso y se consume con el cierre, pero no vence con el tiempo; su vencimiento real queda manual (V12). El tiempo es un número que manda la prueba.
- **No modelado:** la comunicación con las partes interesadas durante la contingencia (CSF 2.0 RC.CO-03), el tope de ampliaciones del modo degradado y la salud de las personas que operan en una crisis larga quedan fuera.
- **Dependencia con el dominio 04:** la identidad del dueño, de la autoridad y del aprobador depende de los patrones de identidades. Solo se registra.
- **Dependencia con el dominio 03:** los proveedores de los sistemas del proceso son de Seguridad de Terceros. Solo se registra.
- **Dependencia con Disaster Recovery y Backup y Restauración (dominio 13):** la recuperación técnica del sistema y de sus copias es de esas capacidades. Solo se registra.
- **Citas:** no tuvieron revisión independiente.
- **Cambio declarado, `rpo`:** `contrato.json` ya no trae el parámetro `rpo` (antes `approved-by-BIA`). El patrón modela el RTO (`continuity.rto`, que decide la activación) y el MTD (tope que decide el escalamiento); el RPO no interviene en ninguna regla de activación, de tope ni de cierre y es de Continuidad del Negocio y de Backup y Restauración. El RTO de 4 horas y el MTD de 24 viven en los datos del análisis del simulador, no en `config.yaml`.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.

## Adopción

1. Realizar o actualizar el análisis de impacto con el dueño del proceso: tolerancia (MTD), RTO, RPO, dependencias y operación mínima; aprobarlo y fijar cada cuánto se revisa.
2. Designar a la autoridad de activación y a su sucesor, y escribir el criterio de activación.
3. Documentar el procedimiento alternativo, con un control alternativo por cada control que falte, y aprobar su versión.
4. Ensayarlo y registrar el ejercicio con su versión y su resultado.
5. Definir cómo se anotan las transacciones en modo degradado y cómo se concilian.
6. Definir quién recibe el escalamiento si se pasa del MTD y quién aprueba el cierre.
7. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CP-2, CP-4, CP-10, CP-12, CP-13, RA-9, AU-3, AU-9, AC-5 e IA-2. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-27; la página de csrc.nist.gov no se leyó.
- [NIST SP 800-34 Rev.1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final): §3.2, §3.2.1, §3.5.1, §4.2.1 (y su nota 31), §4.3.3 y §4.4. Se leyeron los pasajes citados del PDF el 2026-12-27.
- [NIST SP 800-184](https://csrc.nist.gov/pubs/sp/800/184/final): §2.3.3. Se leyó el pasaje citado del PDF el 2026-12-27.
- [NIST CSF 2.0](https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final): ID.IM-02 y RS.MA-05. Se leyó el texto de los resultados en el PDF el 2026-12-27.
- [OSA SP-034 Cyber Resilience](../../../../osa/patterns/sp-034.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-034/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta local. Es el equivalente más cercano: cubre la degradación ordenada y la integración con la continuidad del negocio, y coincide con este patrón en CP-2, CP-4, CP-10, RA-9, AC-5 e IA-2. Trae T-CR-010 (fallo de recuperación por procedimientos no probados; CP-04, IR-03, PM-14, CA-02), que corresponde a V02. La tarjeta no tiene una amenaza de conciliación ni de aprobación del cierre.
- Los demás valores (12 meses de revisión y de edad del ejercicio, RTO de 4 horas y MTD de 24, la aprobación del dueño en el cierre y que sea de un solo uso) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
