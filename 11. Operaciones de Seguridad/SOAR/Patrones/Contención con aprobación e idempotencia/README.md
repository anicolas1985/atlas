# Contención con aprobación e idempotencia

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Una acción automática de contención se ejecuta una sola vez, solo tras verificar precondiciones y aprobación, y se confirma su resultado.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.3 (borrador) |
| Última revisión | 2026-12-26, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Verificación de precondiciones, aprobación por impacto, idempotencia y confirmación del resultado |
| Alcance ampliado (versión 0.2) | Webhook firmado, alcance permitido, aprobador distinto del solicitante, aprobación atada a la acción y con vencimiento, tiempo de espera con reintentos limitados, credencial mínima y efímera del conector, reversión con plazo, parada manual, confirmación del EDR, respuesta mínima y diez campos del evento |
| Fuera de alcance | Detección y análisis del incidente |
| Alcance de la corrección (versión 0.3) | Clave de idempotencia registrada al aceptar la orden (también si queda pendiente) y liberada al revertir o vencer, aprobación de un solo uso y liberación por una persona autenticada con rol de respuesta |
| Fuera de alcance ampliado (versión 0.2) | El SOAR, el EDR y el flujo de aprobación reales; la emisión y el almacén de la credencial del conector (dominio 04); el aislamiento de red como tal (dominio 06); la preservación de evidencia antes de contener y la erradicación (respuesta a incidentes); el tope de contenciones por hora |

## Aplicabilidad

**Úsalo cuando:** se automatiza la contención (aislar equipos, bloquear cuentas) y hay riesgo de repetirla o de ejecutarla por error.

**No lo uses (o adáptalo) cuando:** las acciones son siempre manuales y poco frecuentes.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un webhook se reenvía por una falla de red y la automatización aísla dos veces el mismo equipo; la segunda orden revierte el estado. En otro caso, una alerta falsa bloquea la cuenta de la directora general porque no hubo aprobación según su impacto.

**La idea.** El orquestador verifica la firma del webhook, el activo, el alcance permitido, la aprobación según impacto (de otra persona, atada a la acción y con vencimiento) y los duplicados antes de actuar. Cada acción lleva una clave de idempotencia (caso, acción y activo) que se registra al aceptar la orden, también si queda pendiente: repetir el webhook no repite la orden mientras la acción siga vigente. La clave se libera al revertir o vencer la contención, y cada aprobación sirve una sola vez. Actúa con una credencial mínima y de corta vida, no declara contenido el equipo hasta que el EDR lo confirma, prevé reversión con plazo y puede detenerse a mano.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se confirma la alerta**

Un analista confirma la detección antes de actuar y el webhook llega firmado.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ALE["Alerta confirmada<br/>&nbsp;"]
  A["👤 Alerta confirmada<br/>origen de la acción"]
 end
 subgraph SOA["Orquestador SOAR<br/>&nbsp;"]
  B["🛡 Orquestador SOAR<br/>precondiciones, aprobación, duplicados"]
 end
 A -->|"F01 · caso y acción solicitada"| B
 B -->|"F03 · resultado"| A
 style ALE fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style SOA fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Alerta confirmada → Orquestador SOAR | Webhook autenticado del caso | case_id, asset_id, action, approval_ref, signature | 🔒 interno | El orquestador verifica la firma, el activo, las precondiciones, la aprobación, los duplicados y el alcance. |
| F03 | Orquestador SOAR → Alerta confirmada | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se aprueba y se evita duplicar**

Las acciones destructivas piden aprobación de otra persona, la clave de idempotencia evita ejecutarlas dos veces y el alcance excluye lo crítico.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SOA["Orquestador SOAR<br/>&nbsp;"]
  B["🛡 Orquestador SOAR<br/>precondiciones, aprobación, duplicados"]
  APR["✅ Aprobación humana"]
  IDM{{"🔁 Clave de idempotencia"}}
  ALC[("📋 Alcance permitido<br/>lista de activos")]
 end
 B -->|"F10 · consultar el alcance"| ALC
 B -->|"F05 · pedir aprobación"| APR
 APR -->|"F08 · aprobación humana 🔒"| B
 B -->|"F06 · registrar clave de idempotencia"| IDM
 style SOA fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F10 | Orquestador SOAR → Alcance permitido | Consulta de alcance | asset_id, action, impacto | 🔒 interno | La automatización actúa solo sobre activos de la lista; los críticos quedan fuera aunque haya aprobación. |
| F05 | Orquestador SOAR → Aprobación humana | Solicitud de aprobación | acción, activo, impacto, solicitante | 🔒 interno | Solo aprueba un humano autorizado |
| F08 | Aprobación humana → Orquestador SOAR | Respuesta de aprobación autenticada | approval_ref, approver_ref, action, asset_id, issued_at | 🔒 confidencial | El orquestador comprueba que el aprobador esté autenticado y no sea el solicitante, y que la aprobación corresponda a la acción y al activo y esté vigente. |
| F06 | Orquestador SOAR → Clave de idempotencia | Registro | action_id | 🔒 interno | Una acción repetida no se ejecuta otra vez |

**3. Se ejecuta y se puede revertir**

La consola EDR ejecuta con una credencial mínima; toda contención tiene una reversión probada y un plazo.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SOA["Orquestador SOAR<br/>&nbsp;"]
  B["🛡 Orquestador SOAR<br/>precondiciones, aprobación, duplicados"]
 end
 subgraph IDE["Identidad del conector<br/>&nbsp;"]
  CRE[("🔑 Credencial del conector<br/>efímera, solo aislar y liberar")]
 end
 subgraph EDR["Consola EDR<br/>&nbsp;"]
  C[("⚙ Consola EDR<br/>aplica y confirma")]
  REV{{"↩ Reversión de la contención"}}
 end
 subgraph REG["Registro<br/>&nbsp;"]
  L[("🗄 Registro protegido")]
 end
 B -.->|"F09 · usar la credencial del conector 🔒"| CRE
 B -->|"F02 · acción en el EDR 🔒"| C
 C -->|"F07 · reversión disponible"| REV
 B -.->|"F04 · decisión y correlación"| L
 style SOA fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style IDE fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style EDR fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style REG fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#0891b2,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F09 | Orquestador SOAR → Credencial del conector | Credencial efímera del conector | credential_ref, scope, expires_in | 🔒 confidencial | La credencial solo permite aislar y liberar, vence pronto y no se guarda en el registro ni en el código. |
| F02 | Orquestador SOAR → Consola EDR | API autenticada del EDR | action_id, device_id, action, credential_ref | 🔒 confidencial | El EDR aplica el control y confirma el estado; el orquestador verifica el resultado y la reversión. |
| F07 | Consola EDR → Reversión de la contención | Orden de reversión | action_id, activo, vence | 🔒 interno | La reversión se prueba y la contención vence si nadie la renueva. |
| F04 | Orquestador SOAR → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, action_id, action, asset_ref, approver_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Alerta confirmada<br/>origen de la acción
 participant n_B as 🛡 Orquestador SOAR<br/>precondiciones, aprobación, duplicados
 participant n_APR as ✅ Aprobación humana
 participant n_IDM as 🔁 Clave de idempotencia
 participant n_ALC as 📋 Alcance permitido<br/>lista de activos
 participant n_CRE as 🔑 Credencial del conector<br/>efímera, solo aislar y liberar
 participant n_C as ⚙ Consola EDR<br/>aplica y confirma
 participant n_REV as ↩ Reversión de la contención
 participant n_L as 🗄 Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se confirma la alerta
 n_A->>n_B: F01 · caso y acción solicitada
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_ALC: 2. Se aprueba y se evita duplicar
 n_B->>n_ALC: F10 · consultar el alcance
 n_B->>n_APR: F05 · pedir aprobación
 n_APR->>n_B: F08 · aprobación humana 🔒
 n_B->>n_IDM: F06 · registrar clave de idempotencia
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se ejecuta y se puede revertir
 n_B-->>n_CRE: F09 · usar la credencial del conector 🔒
 n_B->>n_C: F02 · acción en el EDR 🔒
 n_C->>n_REV: F07 · reversión disponible
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una contención

Una alerta confirmada llega como un webhook firmado con el caso, el activo y la acción (F01). El orquestador verifica la firma, valida los valores y consulta el alcance: un activo fuera de la lista, como un controlador de dominio, no se contiene de forma automática aunque haya aprobación (F10). Si la acción es de alto impacto, pide la aprobación de un humano (F05); la aprobación llega de una persona autenticada y distinta de quien solicita, atada a esa acción y a ese activo, y vigente por 15 minutos (F08). Registra la clave de idempotencia (caso, acción y activo) al aceptar la orden, también si queda pendiente, y consume la aprobación (F06): repetir el webhook mientras la acción sigue vigente no repite la orden. La clave se libera cuando la contención se revierte o vence (F07), y entonces una alerta nueva pide una aprobación nueva. Usa una credencial del conector que solo puede aislar y liberar, y que vence pronto (F09). Envía la orden al EDR con un tiempo de espera y un máximo de reintentos (F02) y no declara contenido el equipo hasta que el EDR confirma. La contención vence a las 24 horas si nadie la renueva, y existe una reversión (F07). Un analista puede detener la automatización. El origen recibe la decisión y un código de motivo (F03), y cada decisión deja un evento de diez campos, con el aprobador y sin datos del equipo (F04).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Verificar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Webhook firmado"]:::ctl
  c1_2["Alcance permitido de la contención"]:::ctl
  c1_3["Aprobación según impacto"]:::ctl
  c1_4["Aprobador distinto del solicitante y autenticado"]:::ctl
  c1_5["Aprobación atada a la acción y con vencimiento"]:::ctl
  c1_6["Aprobación de un solo uso"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3 ~~~ c1_4 ~~~ c1_5 ~~~ c1_6
 end
 subgraph S2["2 · No repetir"]
  direction TB
  sp2[" "]:::sep
  c2_1["Idempotencia por caso, acción y activo"]:::ctl
  c2_2["Idempotencia con acción pendiente"]:::ctl
  c2_3["Clave de idempotencia que caduca con la reversión"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3
 end
 subgraph S3["3 · Esperar con límite"]
  direction TB
  sp3[" "]:::sep
  c3_1["Tiempo de espera según contexto"]:::ctl
  c3_2["Credencial del conector mínima y efímera"]:::ctl
  c3_3["Confirmación del resultado en el EDR"]:::ctl
  c3_4["Parada manual de la automatización"]:::ctl
  c3_5["Reversión probada y con plazo"]:::ctl
  c3_6["Liberación autorizada"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3 ~~~ c3_4 ~~~ c3_5 ~~~ c3_6
 end
 subgraph S4["4 · Registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Respuesta mínima al origen"]:::ctl
  c4_2["Campos del evento de contención"]:::ctl
  c4_3["Datos excluidos del registro"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c1_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c1_5 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c1_6 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v16" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v17" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c3_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c3_5 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c3_6 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v18" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un webhook repetido ejecuta la acción dos veces"]:::amen
  g1_2["Una acción de alto impacto sin aprobación"]:::amen
  g1_3["Un webhook falsificado ordena contener un activo que no tiene alerta"]:::amen
  g1_4["Un webhook repetido mientras la acción sigue pendiente emite otra orden al EDR"]:::amen
  g1_5["Tras liberar el equipo, un webhook repetido se responde como duplicado y no contiene"]:::amen
  g1_6["La automatización contiene un activo fuera del alcance permitido, por ejemplo uno crítico"]:::amen
  g1_7["Una aprobación la da quien no está autenticado, o quien solicita se aprueba a sí mismo"]:::amen
  g1_8["Una aprobación vieja o de otro activo autoriza una contención nueva"]:::amen
  g1_9["Una aprobación vigente autoriza varias contenciones iguales de casos distintos"]:::amen
  g1_10["No se puede demostrar quién aprobó la contención"]:::amen
  g1_11["El conector tiene una credencial con más permisos de los necesarios"]:::amen
  g1_12["La credencial queda en el registro"]:::amen
  g1_13["La acción se queda sin respuesta y se reintenta sin control"]:::amen
  g1_14["No se sabe qué acción se ejecutó y por quién"]:::amen
  g1_15["Se informa un equipo como contenido sin que el EDR lo confirme"]:::amen
  g1_16["Una alerta falsa en cadena sigue contuviendo equipos y nadie puede frenarla"]:::amen
  g1_17["Un equipo queda aislado sin plazo ni forma de volver"]:::amen
  g1_18["Quien no debe liberar un equipo contenido ordena la liberación y deshace la contención"]:::amen
  g1_19["La respuesta revela por qué falló la validación"]:::amen
  g1_20["No se puede demostrar qué decisión se tomó y por qué"]:::amen
  g1_21["El registro guarda credenciales o tokens"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14 ~~~ g1_15 ~~~ g1_16 ~~~ g1_17 ~~~ g1_18 ~~~ g1_19 ~~~ g1_20 ~~~ g1_21
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-61 Rev.3 y SP 800-92 con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · IR-4"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · IR-5"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SI-10"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · AU-10"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · IA-2"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · IA-5"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · IA-9"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · SC-8"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_14["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v15" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v17" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v16" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_15 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_16 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_17 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_18 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v18" "Abrir en el repositorio" _blank
 click g1_19 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_20 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_21 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Verificar** — _¿Se cumplen las precondiciones?_<br>Si falla: acciones por alertas falsas.
- **2 · No repetir** — _¿Ya se ejecutó?_<br>Si falla: acciones duplicadas.
- **3 · Esperar con límite** — _¿Qué si no responde, y cómo se frena o se deshace?_<br>Si falla: reintentos sin fin y contenciones sin vuelta atrás.
- **4 · Registrar** — _¿Quién ejecutó qué?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Verificar | Webhook firmado | [Validacion.md#v09](Validacion.md#v09) |
|  | Alcance permitido de la contención | [Validacion.md#v07](Validacion.md#v07) |
|  | Aprobación según impacto | [Validacion.md#v02](Validacion.md#v02) |
|  | Aprobador distinto del solicitante y autenticado | [Validacion.md#v05](Validacion.md#v05) |
|  | Aprobación atada a la acción y con vencimiento | [Validacion.md#v06](Validacion.md#v06) |
|  | Aprobación de un solo uso | [Validacion.md#v16](Validacion.md#v16) |
| 2 · No repetir | Idempotencia por caso, acción y activo | [Validacion.md#v01](Validacion.md#v01) |
|  | Idempotencia con acción pendiente | [Validacion.md#v15](Validacion.md#v15) |
|  | Clave de idempotencia que caduca con la reversión | [Validacion.md#v17](Validacion.md#v17) |
| 3 · Esperar con límite | Tiempo de espera según contexto | [Validacion.md#v03](Validacion.md#v03) |
|  | Credencial del conector mínima y efímera | [Validacion.md#v08](Validacion.md#v08) |
|  | Confirmación del resultado en el EDR | [Validacion.md#v12](Validacion.md#v12) |
|  | Parada manual de la automatización | [Validacion.md#v11](Validacion.md#v11) |
|  | Reversión probada y con plazo | [Validacion.md#v10](Validacion.md#v10) |
|  | Liberación autorizada | [Validacion.md#v18](Validacion.md#v18) |
| 4 · Registrar | Respuesta mínima al origen | [Validacion.md#v13](Validacion.md#v13) |
|  | Campos del evento de contención | [Validacion.md#v14](Validacion.md#v14) |
|  | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Un webhook repetido ejecuta la acción dos veces](Validacion.md#v01) · [Una acción de alto impacto sin aprobación](Validacion.md#v02) · [Un webhook falsificado ordena contener un activo que no tiene alerta](Validacion.md#v09) · [Un webhook repetido mientras la acción sigue pendiente emite otra orden al EDR](Validacion.md#v15) · [Tras liberar el equipo, un webhook repetido se responde como duplicado y no contiene](Validacion.md#v17) · [La automatización contiene un activo fuera del alcance permitido, por ejemplo uno crítico](Validacion.md#v07) · [Una aprobación la da quien no está autenticado, o quien solicita se aprueba a sí mismo](Validacion.md#v05) · [Una aprobación vieja o de otro activo autoriza una contención nueva](Validacion.md#v06) · [Una aprobación vigente autoriza varias contenciones iguales de casos distintos](Validacion.md#v16) · [No se puede demostrar quién aprobó la contención](Validacion.md#v14) · [El conector tiene una credencial con más permisos de los necesarios](Validacion.md#v08) · [La credencial queda en el registro](Validacion.md#v04) · [La acción se queda sin respuesta y se reintenta sin control](Validacion.md#v03) · [No se sabe qué acción se ejecutó y por quién](Validacion.md#v14) · [Se informa un equipo como contenido sin que el EDR lo confirme](Validacion.md#v12) · [Una alerta falsa en cadena sigue contuviendo equipos y nadie puede frenarla](Validacion.md#v11) · [Un equipo queda aislado sin plazo ni forma de volver](Validacion.md#v10) · [Quien no debe liberar un equipo contenido ordena la liberación y deshace la contención](Validacion.md#v18) · [La respuesta revela por qué falló la validación](Validacion.md#v13) · [No se puede demostrar qué decisión se tomó y por qué](Validacion.md#v14) · [El registro guarda credenciales o tokens](Validacion.md#v04)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-61 Rev.3 y SP 800-92 con su texto):** [NIST SP 800-53 Rev.5 · IR-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Un webhook repetido ejecuta la acción dos veces | Clave de idempotencia por caso, acción y activo | Idempotencia por caso, acción y activo | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Una acción de alto impacto sin aprobación | Aprobación según el impacto | Aprobación según impacto | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Un webhook falsificado ordena contener un activo que no tiene alerta | Firma verificada y entradas validadas | Webhook firmado | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Un webhook repetido mientras la acción sigue pendiente emite otra orden al EDR | Clave registrada al aceptar la orden | Idempotencia con acción pendiente | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Tras liberar el equipo, un webhook repetido se responde como duplicado y no contiene | La clave se libera al revertir o vencer | Clave de idempotencia que caduca con la reversión | [V17](Validacion.md#v17) | escrito en parte, no ejecutado |
| F10 | E · Elevación de privilegios | La automatización contiene un activo fuera del alcance permitido, por ejemplo uno crítico | Lista de activos permitidos | Alcance permitido de la contención | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F08 | S · Suplantación | Una aprobación la da quien no está autenticado, o quien solicita se aprueba a sí mismo | Aprobador autenticado y distinto del solicitante | Aprobador distinto del solicitante y autenticado | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | Una aprobación vieja o de otro activo autoriza una contención nueva | Aprobación atada a la acción y al activo, con vencimiento | Aprobación atada a la acción y con vencimiento | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | Una aprobación vigente autoriza varias contenciones iguales de casos distintos | La aprobación se consume con la primera orden | Aprobación de un solo uso | [V16](Validacion.md#v16) | escrito en parte, no ejecutado |
| F08 | R · Repudio | No se puede demostrar quién aprobó la contención | El evento lleva el aprobador | Campos del evento de contención | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F09 | E · Elevación de privilegios | El conector tiene una credencial con más permisos de los necesarios | Solo aislar y liberar, de corta vida | Credencial del conector mínima y efímera | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F09 | I · Divulgación de información | La credencial queda en el registro | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | La acción se queda sin respuesta y se reintenta sin control | Tiempo de espera y reintentos limitados | Tiempo de espera según contexto | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | R · Repudio | No se sabe qué acción se ejecutó y por quién | Evento con acción, activo y aprobador | Campos del evento de contención | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F02 | R · Repudio | Se informa un equipo como contenido sin que el EDR lo confirme | Contenida solo con la confirmación del EDR | Confirmación del resultado en el EDR | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | Una alerta falsa en cadena sigue contuviendo equipos y nadie puede frenarla | Parada manual de la automatización | Parada manual de la automatización | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F07 | D · Denegación de servicio | Un equipo queda aislado sin plazo ni forma de volver | Reversión disponible y con vencimiento | Reversión probada y con plazo | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | Quien no debe liberar un equipo contenido ordena la liberación y deshace la contención | Liberación solo por una persona autenticada con rol de respuesta | Liberación autorizada | [V18](Validacion.md#v18) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al origen | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión, con acción, activo y aprobador | Campos del evento de contención | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Etiquetas STRIDE.** El webhook repetido (F01) es manipulación del efecto; el falsificado (F01) y la aprobación de quien no está autenticado o que se aprueba a sí mismo (F08) son suplantación. Una acción de alto impacto sin aprobación (F01), un activo fuera de alcance (F10) y una credencial con permisos de más (F09) son elevación de privilegios. La aprobación reutilizada (F08) es manipulación; una liberación ordenada por quien no debe (F07) es elevación de privilegios. La acción sin respuesta o sin freno (F02) y el equipo sin vuelta atrás (F07) son denegación de servicio; la falta de rastro de la acción, de quién aprobó o de la confirmación (F02, F04, F08) es repudio; la respuesta con detalle (F03) y el registro con credenciales (F04, F09) son divulgación.

**Filas reasignadas y nuevas.** La fila de F02 «No se sabe qué acción se ejecutó y por quién» citaba «Idempotencia por caso, acción y activo» (V01), que prueba otra cosa: ahora cita «Campos del evento de contención» (V14). La de F03 citaba «Datos excluidos del registro» (V04) para una respuesta con detalle: ahora cita «Respuesta mínima al origen» (V13). La de F04 sobre la decisión citaba lo mismo para la falta de evidencia: ahora cita «Campos del evento de contención» (V14). Se conservan las demás filas (F01 con V01 y V02, F02 con V03, F04 con V04). Son nuevas las demás filas, las de la corrección de la revisión v1 (F01 con V15 y V17, F08 con V16 y F07 con V18), los flujos F08, F09 y F10 y los nodos «Alcance permitido» y «Credencial del conector».

### Flujos sin análisis STRIDE

Dos, con razón declarada ([ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) y [ADR-010](../../../../.atlas/decisiones/ADR-010-lectura-de-flujos-sin-stride.md)):

- **F05 (pedir aprobación):** solicitud de lectura al aprobador; no cambia estado ni lleva secretos. Las amenazas de la aprobación están en la respuesta (F08). Riesgo residual: una solicitud con datos de más, que acota la respuesta mínima (V13).
- **F06 (clave de idempotencia):** registro en un almacén interno del orquestador; no cruza el límite de confianza ni actúa sobre un activo. Riesgo residual: una clave perdida repetiría la acción; lo cubren V01, V15, V17 y la confirmación del EDR (V12).

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Alerta confirmada → Orquestador SOAR | Webhook autenticado del caso | case_id, asset_id, action, approval_ref, signature | 🔒 interno | El orquestador verifica la firma, el activo, las precondiciones, la aprobación, los duplicados y el alcance. |
| F10 | Orquestador SOAR → Alcance permitido | Consulta de alcance | asset_id, action, impacto | 🔒 interno | La automatización actúa solo sobre activos de la lista; los críticos quedan fuera aunque haya aprobación. |
| F05 | Orquestador SOAR → Aprobación humana | Solicitud de aprobación | acción, activo, impacto, solicitante | 🔒 interno | Solo aprueba un humano autorizado |
| F08 | Aprobación humana → Orquestador SOAR | Respuesta de aprobación autenticada | approval_ref, approver_ref, action, asset_id, issued_at | 🔒 confidencial | El orquestador comprueba que el aprobador esté autenticado y no sea el solicitante, y que la aprobación corresponda a la acción y al activo y esté vigente. |
| F06 | Orquestador SOAR → Clave de idempotencia | Registro | action_id | 🔒 interno | Una acción repetida no se ejecuta otra vez |
| F09 | Orquestador SOAR → Credencial del conector | Credencial efímera del conector | credential_ref, scope, expires_in | 🔒 confidencial | La credencial solo permite aislar y liberar, vence pronto y no se guarda en el registro ni en el código. |
| F02 | Orquestador SOAR → Consola EDR | API autenticada del EDR | action_id, device_id, action, credential_ref | 🔒 confidencial | El EDR aplica el control y confirma el estado; el orquestador verifica el resultado y la reversión. |
| F07 | Consola EDR → Reversión de la contención | Orden de reversión | action_id, activo, vence | 🔒 interno | La reversión se prueba y la contención vence si nadie la renueva. |
| F03 | Orquestador SOAR → Alerta confirmada | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Orquestador SOAR → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, action_id, action, asset_ref, approver_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"case_id": "C-01", "asset_id": "A-01", "action": "isolate", "approval_ref": "AP-01", "action_id": "ACT-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Idempotencia por caso, acción y activo | `clave única` | Orquestador SOAR | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: implementar una capacidad de manejo de incidentes con preparación, detección y análisis, contención, erradicación y recuperación, y asegurar que el rigor, el alcance y los resultados sean comparables y predecibles (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-10: comprobar la validez de las entradas, incluidos su sintaxis y su semántica, valores aceptables, longitud y rango (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V01 |
| Aprobación según impacto | `según el activo y la acción` | Orquestador SOAR | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: implementar una capacidad de manejo de incidentes con preparación, detección y análisis, contención, erradicación y recuperación, y asegurar que el rigor, el alcance y los resultados sean comparables y predecibles (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: dividir funciones entre personas o roles distintos para reducir el riesgo de abuso de privilegios sin colusión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MI-01 (C1 y R1): considerar configurar tecnologías para que realicen automáticamente algunas acciones de contención, como poner en cuarentena malware o pasar un equipo comprometido a una red de remediación aislada; y permitir que quienes manejan el incidente elijan y hagan la contención a mano, en lugar de las medidas automáticas o además de ellas (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Tiempo de espera según contexto | `30 segundos y 3 reintentos` | Orquestador SOAR | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: implementar una capacidad de manejo de incidentes con preparación, detección y análisis, contención, erradicación y recuperación, y asegurar que el rigor, el alcance y los resultados sean comparables y predecibles (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V03 |
| Datos excluidos del registro | `credenciales, tokens, contenido de sesión y valores sensibles` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final) · §5.1.3: evitar registrar datos sensibles innecesarios, como contraseñas; cuando sea posible, configurar el registro para no guardarlos (contrastada con el texto del documento, leído el 2026-12-26); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.AN-06 (R1 y N2): proteger la confidencialidad y la integridad de los registros de respuesta a incidentes y dejar el acceso solo a personal autorizado, porque pueden contener información sensible (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Aprobador distinto del solicitante y autenticado | `otra persona identificada` | Orquestador SOAR | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: dividir funciones entre personas o roles distintos para reducir el riesgo de abuso de privilegios sin colusión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-10: aportar evidencia irrefutable de que un individuo, o un proceso en su nombre, realizó una acción; la guía incluye aprobar información entre las acciones cubiertas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-2: identificar y autenticar de forma única a los usuarios de la organización y asociar esa identificación con los procesos que actúan en su nombre (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Aprobación atada a la acción y con vencimiento | `acción, activo y 15 minutos` | Orquestador SOAR | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Alcance permitido de la contención | `lista de activos permitidos` | Orquestador SOAR | [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MI (N1): decidir qué contención usar es más fácil si hay criterios y procedimientos que consideren el tipo de incidente y la duración de la medida (contrastada con el texto del documento, leído el 2026-12-26); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el mínimo privilegio, con solo los accesos autorizados que sean necesarios para las tareas asignadas, también a procesos que actúan en nombre de usuarios (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Credencial del conector mínima y efímera | `solo aislar y liberar, de corta vida` | Orquestador SOAR | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el mínimo privilegio, con solo los accesos autorizados que sean necesarios para las tareas asignadas, también a procesos que actúan en nombre de usuarios (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5: gestionar los autenticadores: verificar la identidad de quien los recibe, proteger su contenido contra la divulgación y la modificación, cambiarlos o renovarlos y revocarlos cuando corresponda (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-9: identificar y autenticar de forma única a los servicios antes de establecer comunicaciones con dispositivos, usuarios u otros servicios o aplicaciones (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Webhook firmado | `firma verificada` | Orquestador SOAR | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-9: identificar y autenticar de forma única a los servicios antes de establecer comunicaciones con dispositivos, usuarios u otros servicios o aplicaciones (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-8: proteger la confidencialidad y la integridad de la información transmitida; la guía dice que la protección lógica se logra con cifrado (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-10: comprobar la validez de las entradas, incluidos su sintaxis y su semántica, valores aceptables, longitud y rango (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Reversión probada y con plazo | `reversión disponible y 24 horas` | Consola EDR | [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MI (N1): considerar la duración de la medida de contención, por ejemplo una solución de emergencia que se retira en horas, una temporal que se retira en dos semanas o una permanente (contrastada con el texto del documento, leído el 2026-12-26); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: implementar una capacidad de manejo de incidentes con preparación, detección y análisis, contención, erradicación y recuperación, y asegurar que el rigor, el alcance y los resultados sean comparables y predecibles (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Parada manual de la automatización | `interruptor disponible` | Orquestador SOAR | [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MI-01 (C1 y R1): considerar configurar tecnologías para que realicen automáticamente algunas acciones de contención, como poner en cuarentena malware o pasar un equipo comprometido a una red de remediación aislada; y permitir que quienes manejan el incidente elijan y hagan la contención a mano, en lugar de las medidas automáticas o además de ellas (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Confirmación del resultado en el EDR | `requerida` | Consola EDR | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: implementar una capacidad de manejo de incidentes con preparación, detección y análisis, contención, erradicación y recuperación, y asegurar que el rigor, el alcance y los resultados sean comparables y predecibles (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-5: rastrear y documentar los incidentes, con el estado de cada uno y la información necesaria para el análisis (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Respuesta mínima al origen | `código de motivo` | Orquestador SOAR | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para corregir, sin revelar información que pueda explotarse, y mostrarlos solo a quien corresponda (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V13 |
| Campos del evento de contención | `diez campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría con el contenido definido en AU-3 para los tipos de evento definidos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V14 |
| Idempotencia con acción pendiente | `clave registrada al aceptar la orden` | Orquestador SOAR | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: implementar una capacidad de manejo de incidentes con preparación, detección y análisis, contención, erradicación y recuperación, y asegurar que el rigor, el alcance y los resultados sean comparables y predecibles (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-10: comprobar la validez de las entradas, incluidos su sintaxis y su semántica, valores aceptables, longitud y rango (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V15 |
| Aprobación de un solo uso | `una contención por aprobación` | Orquestador SOAR | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V16 |
| Clave de idempotencia que caduca con la reversión | `se libera al revertir o vencer` | Orquestador SOAR | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: implementar una capacidad de manejo de incidentes con preparación, detección y análisis, contención, erradicación y recuperación, y asegurar que el rigor, el alcance y los resultados sean comparables y predecibles (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V17 |
| Liberación autorizada | `persona autenticada con rol de respuesta` | Consola EDR | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el mínimo privilegio, con solo los accesos autorizados que sean necesarios para las tareas asignadas, también a procesos que actúan en nombre de usuarios (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V18 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

El catálogo OSCAL 5.2.0 (copia local) se leyó el 2026-12-26 para IR-4, IR-5, SI-10, AC-3, AC-5, AC-6, AU-10, IA-2, IA-5, IA-9, SC-8, SI-11, AU-3 y AU-12. Se extrajo el texto de los PDF de NIST SP 800-61 Rev. 3 (abril de 2025) y de NIST SP 800-92 (2006) y se leyeron los pasajes citados; el estado vigente de SP 800-92 no se verificó. No se leyeron las guías de ningún SOAR ni EDR concretos, ni la documentación de firma de webhooks de ningún fabricante. Las citas dicen qué texto se leyó y qué no cubre.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Idempotencia por caso, acción y activo | IR-4 pide un manejo de incidentes predecible y comparable; SI-10 pide validar entradas. **Hipótesis:** ninguna trata de idempotencia ni de claves de acción; es la forma del patrón |
| Idempotencia con acción pendiente | IR-4 y SI-10, como en la idempotencia por caso, acción y activo. **Hipótesis:** ninguna dice cuándo se registra la clave; registrarla al aceptar la orden es del patrón |
| Aprobación de un solo uso | AC-3 pide hacer cumplir las autorizaciones aprobadas. **Hipótesis:** AC-3 no trata de consumir una autorización; un solo uso es la forma del patrón y el dueño puede admitir varios |
| Clave de idempotencia que caduca con la reversión | IR-4 incluye la recuperación. **Hipótesis:** ninguna fija el ciclo de vida de una clave |
| Liberación autorizada | AC-3 pide hacer cumplir las autorizaciones y AC-6 el mínimo privilegio. **Hipótesis:** ninguna nombra quién puede ordenar una liberación; el rol de respuesta es del patrón |
| Aprobación según impacto | IR-4, AC-5 y RS.MI-01 (C1 y R1) de SP 800-61 Rev. 3: automatizar algunas contenciones es razonable y conviene permitir la contención manual. **Parcial:** ninguna dice qué acciones exigen aprobación |
| Tiempo de espera según contexto | IR-4. **Hipótesis:** ninguna fija tiempos ni reintentos; 30 segundos y 3 reintentos son del laboratorio |
| Datos excluidos del registro | AU-3 dice qué debe contener un registro; SP 800-92 §5.1.3 pide evitar datos sensibles innecesarios; RS.AN-06 de SP 800-61 Rev. 3 pide proteger los registros de respuesta. **Parcial:** ninguna enumera las exclusiones |
| Aprobador distinto del solicitante y autenticado | AC-5 pide dividir funciones; AU-10 cubre la no repudiación de quien aprueba; IA-2 pide identificar de forma única a los usuarios. **Hipótesis:** ninguna trata de aprobar contenciones |
| Aprobación atada a la acción y con vencimiento | AC-3 pide hacer cumplir las autorizaciones aprobadas. **Hipótesis:** AC-3 no trata de la vigencia ni de atar una aprobación a una acción; los 15 minutos son del laboratorio |
| Alcance permitido de la contención | RS.MI (N1) dice que elegir la contención es más fácil con criterios que consideren el tipo de incidente y la duración; AC-6 pide mínimo privilegio. **Hipótesis:** la lista de activos y la exclusión de los críticos son del patrón |
| Credencial del conector mínima y efímera | AC-6 pide mínimo privilegio, IA-5 gestionar los autenticadores y IA-9 autenticar los servicios. **Hipótesis:** ninguna fija una vida corta ni que el conector solo aísle y libere; quién emite y guarda la credencial es del dominio 04 |
| Webhook firmado | IA-9 pide autenticar los servicios, SC-8 proteger la integridad de lo transmitido y SI-10 validar entradas. **Hipótesis:** ninguna nombra la firma de un webhook |
| Reversión probada y con plazo | RS.MI (N1) de SP 800-61 Rev. 3 pide considerar la duración de la medida (horas, dos semanas o permanente); IR-4 incluye la recuperación. **Hipótesis (valor):** las 24 horas son del laboratorio |
| Parada manual de la automatización | RS.MI-01 (R1) pide permitir la contención manual en lugar de la automática o además de ella. **Hipótesis:** el interruptor para detener la automatización es del patrón |
| Confirmación del resultado en el EDR | IR-4 e IR-5 piden manejar y documentar el estado del incidente. **Hipótesis:** ninguna exige confirmar cada acción con la herramienta |
| Respuesta mínima al origen | SI-11 pide mensajes de error sin información explotable. **Parcial:** no trata de orquestadores |
| Campos del evento de contención | AU-3 y AU-12 dicen qué debe contener un registro y que se genere. **Hipótesis (valor):** los diez campos son criterio del patrón |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Idempotencia por caso, acción y activo | `clave única` | cada acción se identifica por caso, acción y activo; un duplicado no repite el efecto y otra acción o activo del mismo caso sí se ejecuta | Un webhook repetido aísla dos veces el mismo equipo y la segunda orden deshace el estado. | Una clave demasiado amplia (solo el caso) bloquea acciones legítimas distintas del mismo caso. Ninguna fuente fija la clave: es la forma del patrón. | V01 |
| Aprobación según impacto | `según el activo y la acción` | las acciones de alto impacto exigen aprobación humana; las de bajo impacto pueden ser automáticas | Una alerta falsa bloquea una cuenta o un equipo críticos sin que nadie lo apruebe. | Exigir aprobación a todo demora la contención de lo que sí es urgente. Qué acciones son de alto impacto lo decide el dueño del proceso. | V02 |
| Tiempo de espera según contexto | `30 segundos y 3 reintentos` | cada acción tiene un tiempo de espera y un número limitado de reintentos; agotados, la acción queda pendiente y se alerta | Reintentos sin fin repiten una acción sobre un EDR que quizá sí la aplicó. | Pocos reintentos dejan acciones pendientes ante una falla breve. Los 30 segundos y los 3 reintentos son del laboratorio; IR-4 no fija números. | V03 |
| Datos excluidos del registro | `credenciales, tokens, contenido de sesión y valores sensibles` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens, contenido de sesión ni datos del equipo contenido | El registro de la automatización se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la acción. | V04 |
| Aprobador distinto del solicitante y autenticado | `otra persona identificada` | quien aprueba es una persona autenticada y distinta de quien solicita la acción | La alerta se aprueba sola o la aprueba alguien no identificado, y nadie responde por la contención. | Un equipo pequeño o una guardia de una persona no siempre tiene otro aprobador; se compensa con un aprobador de respaldo. Ninguna fuente nombra la aprobación de contenciones. | V05 |
| Aprobación atada a la acción y con vencimiento | `acción, activo y 15 minutos` | la aprobación vale para una acción y un activo, y vence a los 15 minutos; otra acción u otro activo, o una vencida, se rechaza | Una aprobación vieja o de otro activo autoriza una contención que nadie revisó. | Un vencimiento corto obliga a aprobar de nuevo ante demoras. Los 15 minutos son del laboratorio; AC-3 trata de hacer cumplir autorizaciones, no de su vigencia. | V06 |
| Alcance permitido de la contención | `lista de activos permitidos` | la automatización solo actúa sobre activos de una lista permitida; los críticos quedan fuera y se contienen con aprobación y a mano | Una alerta falsa aísla un controlador de dominio o el equipo de la directora general. | Una lista corta deja fuera activos que sí conviene contener rápido; la lista se revisa con el dueño de cada activo. | V07 |
| Credencial del conector mínima y efímera | `solo aislar y liberar, de corta vida` | el conector del EDR solo puede aislar y liberar, con una credencial de corta vida y fuera del código | Quien obtiene la credencial borra, apaga o aísla todo lo que el EDR administra. | La credencial de corta vida exige un emisor disponible; si cae, la automatización se detiene y la contención pasa a manual. Dónde se guarda y cada cuánto rota lo decide el dominio de identidades. | V08 |
| Webhook firmado | `firma verificada` | el orquestador acepta solo webhooks con firma válida y valida caso, activo y acción contra valores permitidos | Un webhook falsificado ordena contener un activo que no tiene alerta. | Rotar la clave de firma exige coordinar con la detección. Ninguna fuente fija la firma del webhook: IA-9, SC-8 y SI-10 cubren la autenticación del servicio, la integridad en tránsito y la validación de entradas. | V09 |
| Reversión probada y con plazo | `reversión disponible y 24 horas` | toda contención tiene una reversión disponible y vence a las 24 horas si nadie la renueva | Un equipo queda aislado sin plazo ni forma de volver, o la contención de un error no se puede deshacer. | Un plazo corto libera un equipo que sí seguía comprometido; por eso se renueva con una decisión humana. Las 24 horas son del laboratorio; SP 800-61 Rev. 3 da ejemplos de horas y de dos semanas, no un valor. | V10 |
| Parada manual de la automatización | `interruptor disponible` | un analista puede detener la contención automática y reanudarla; mientras está detenida, el orquestador no actúa | Una alerta falsa en cadena sigue contener equipos sin que nadie pueda frenarla. | Detener la automatización deja la contención en manos del equipo; se reserva a quien responde al incidente. | V11 |
| Confirmación del resultado en el EDR | `requerida` | la acción no se declara contenida hasta que el EDR confirma el estado; sin confirmación queda pendiente | Se informa un equipo como contenido cuando el EDR nunca aplicó la orden. | Esperar la confirmación alarga el cierre del caso. IR-5 pide rastrear el estado de cada incidente; ninguna fuente exige confirmar cada acción. | V12 |
| Respuesta mínima al origen | `código de motivo` | el origen recibe la decisión y un código de motivo; el detalle va al registro | La respuesta enseña qué activos están fuera de alcance y cómo evitar la aprobación. | Menos información para quien dispara la acción; el analista consulta el registro. | V13 |
| Campos del evento de contención | `diez campos` | cada decisión deja un evento con sello de tiempo, correlación, sujeto, decisión, motivo, versión de política, acción, tipo de acción, activo y aprobador | Sin esos campos no se reconstruye qué se contuvo, quién lo aprobó ni por qué. | Más campos exigen más cuidado para no registrar datos del equipo. AU-3 no fija diez campos. | V14 |
| Idempotencia con acción pendiente | `clave registrada al aceptar la orden` | la clave de idempotencia se registra al aceptar la orden, no al confirmarla; un webhook repetido mientras la acción sigue pendiente devuelve la misma acción pendiente y no vuelve a llamar al EDR | Un EDR lento deja la acción pendiente, el sistema que dispara el webhook reintenta y la orden se emite otra vez sobre un equipo que quizá ya la aplicó. | Una clave registrada al aceptar bloquea la orden hasta que la acción se libere o venza (24 horas en el laboratorio); si la orden nunca llegó al EDR, alguien debe liberarla para reintentar. Ninguna fuente fija cuándo se registra la clave: es la forma del patrón. | V15 |
| Aprobación de un solo uso | `una contención por aprobación` | una aprobación autoriza una sola orden al EDR; usada, se consume, y otra contención de la misma acción y activo, aunque sea dentro de los 15 minutos, exige una aprobación nueva | Una aprobación vigente autoriza varias contenciones iguales que nadie revisó, por ejemplo la de un caso distinto sobre el mismo activo. | Cada reintento legítimo tras una acción liberada o vencida exige otra aprobación, y eso demora la contención. Que una aprobación valga para varias órdenes puede ser una decisión deliberada del dueño del proceso; el laboratorio parte de un solo uso. AC-3 no trata del consumo de una autorización. | V16 |
| Clave de idempotencia que caduca con la reversión | `se libera al revertir o vencer` | la clave de una acción se libera cuando la contención se revierte o vence; una alerta nueva sobre el mismo caso, acción y activo se trata como una acción nueva y pide aprobación nueva | Tras liberar el equipo, una alerta repetida del mismo caso se responde «duplicada» con el equipo normal y la automatización informa éxito sin contener. | Liberar la clave permite repetir la acción: por eso exige aprobación nueva (V16) y no se libera mientras la acción siga vigente. Ninguna fuente fija el ciclo de vida de la clave. | V17 |
| Liberación autorizada | `persona autenticada con rol de respuesta` | solo una persona autenticada con rol de respuesta ordena una liberación; una orden sin autenticar, de alguien sin ese rol o sobre una acción desconocida se rechaza | Quien obtiene acceso al orquestador libera un equipo contenido y deshace la contención sin que nadie lo apruebe. | Exigir rol de respuesta demora la liberación cuando la persona de guardia no lo tiene; se compensa con un respaldo. El vencimiento de 24 horas (V10) no depende de esta orden. Ninguna fuente nombra la autorización de una reversión. | V18 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Orquestador SOAR | [Parámetros del componente](config.yaml) | [Idempotencia por caso, acción y activo](Validacion.md#v01)<br>[Aprobación según impacto](Validacion.md#v02)<br>[Tiempo de espera según contexto](Validacion.md#v03)<br>[Aprobador distinto del solicitante y autenticado](Validacion.md#v05)<br>[Aprobación atada a la acción y con vencimiento](Validacion.md#v06)<br>[Alcance permitido de la contención](Validacion.md#v07)<br>[Credencial del conector mínima y efímera](Validacion.md#v08)<br>[Webhook firmado](Validacion.md#v09)<br>[Parada manual de la automatización](Validacion.md#v11)<br>[Respuesta mínima al origen](Validacion.md#v13)<br>[Idempotencia con acción pendiente](Validacion.md#v15)<br>[Aprobación de un solo uso](Validacion.md#v16)<br>[Clave de idempotencia que caduca con la reversión](Validacion.md#v17) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del evento de contención](Validacion.md#v14) |
| Consola EDR | [Parámetros del componente](config.yaml) | [Reversión probada y con plazo](Validacion.md#v10)<br>[Confirmación del resultado en el EDR](Validacion.md#v12)<br>[Liberación autorizada](Validacion.md#v18) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_contencion_simulada.py`](pruebas/test_contencion_simulada.py) | Criterio de V01 a V18 contra un orquestador y un EDR simulados en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), con activos, firmas y credenciales sintéticos y efímeros generados al ejecutar, y contra variantes defectuosas de `config.yaml`. No hay SOAR, EDR, red ni equipo reales: ninguna prueba aísla, bloquea ni toca un sistema real. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1 y datos en memoria
```

## Operación y escenarios de fallo

- EDR no disponible: la acción queda pendiente con alerta; no se declara contenida.
- Acción errónea: reversión definida y vencimiento de la contención.
- Alerta falsa: cierre con motivo y retroalimentación a la detección; la parada manual frena una cadena de falsas alertas.
- Aprobador no disponible: la acción espera; no se aprueba sola ni se reutiliza una aprobación vencida.
- Activo crítico: se contiene a mano y con aprobación; la automatización lo rechaza.
- Credencial del conector comprometida: se revoca y se rota; el EDR sigue limitando el conector a aislar y liberar.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; SP 800-61 Rev. 3 y SP 800-92 con su PDF. OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** los de `config.yaml` (30 segundos, 3 reintentos, 15 minutos de vigencia, 24 horas de contención) son hipótesis de laboratorio. Los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real. El simulador comprueba que `config.yaml` active las reglas del patrón, no que un SOAR o un EDR reales las cumplan. La firma se modela con HMAC y una clave efímera; la credencial de corta vida, con una cadena nueva por operación. Quedan manuales el webhook y el EDR reales (V01, V03, V12), el reintento real del sistema de origen y la vida de la clave en el almacén (V15, V17), si una aprobación puede valer para varias órdenes (V16), quién tiene el rol de respuesta (V18), qué acciones son de alto impacto (V02), la autenticación del aprobador (V05), el flujo y el reloj de aprobación (V06), la lista de activos (V07), el emisor y el almacén de la credencial (V08), la firma real (V09), la reversión en el EDR (V10), quién acciona la parada (V11), los mensajes y el registro reales (V04, V13, V14).
- **Registro sin protección de integridad modelada:** el patrón exige que el evento lleve el aprobador (V14) y excluya secretos (V04), pero no modela que el registro sea de solo anexar ni que no se pueda alterar; la fila R de F08 («no se puede demostrar quién aprobó») depende de esa protección. Búsqueda reproducible de actividad anómala sí la modela (V12 de ese patrón). Se deja fuera porque el almacén del registro es del patrón de SIEM y de registros (dominio 02) y no se encontró en ADR-003 una exigencia para este patrón; queda como decisión del dueño.
- **Una aprobación de varios usos:** el laboratorio parte de un solo uso (V16). Que una aprobación humana valga para varias contenciones iguales puede ser deliberado; es una decisión del dueño del proceso y no una exigencia de ninguna fuente leída.
- **Acción pendiente sin salida automática:** una acción pendiente conserva su clave hasta que alguien la libera o vence (24 horas en el laboratorio). No se modela cómo se resuelve un pendiente (reintento con la clave, consulta al EDR); queda para la operación (V15).
- **Evidencia antes de contener:** la tarjeta OSA SP-036 trae T-IR-009 (destrucción de evidencia por una contención prematura). Este patrón no preserva evidencia antes de aislar; es una decisión que no se modeló y que queda para respuesta a incidentes.
- **Tope de contenciones por hora:** no se modeló; la lista de alcance y la parada manual acotan el daño de una alerta falsa en cadena, pero no lo limitan por volumen.
- **Dependencia con el dominio 04:** la identidad del aprobador, la credencial del conector y su almacén dependen de los patrones de identidades y de gestión de secretos. Solo se registra.
- **Dependencia con el dominio 06:** el aislamiento de red como medida lo ejecuta el EDR o la red. Solo se registra.
- **Dependencia con SOC y SIEM (dominios 02 y 12):** la confirmación de la alerta que origina el webhook es de esas capacidades. Solo se registra.
- **Citas:** no tuvieron revisión independiente.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.

## Adopción

1. Definir las acciones automáticas, su impacto y la lista de activos permitidos.
2. Firmar el webhook y validar sus valores.
3. Exigir la aprobación de otra persona autenticada para las acciones de alto impacto, atada a la acción y con vencimiento.
4. Aplicar la clave de idempotencia (caso, acción y activo) al aceptar la orden, liberarla al revertir o vencer, y consumir cada aprobación con la primera orden.
5. Dar al conector una credencial que solo aísle y libere, de corta vida.
6. Fijar el tiempo de espera y los reintentos, y no declarar contenido hasta que el EDR confirme.
7. Probar la reversión, fijar el vencimiento de la contención, definir quién puede detener la automatización y quién puede ordenar una liberación.
8. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IR-4, IR-5, SI-10, AC-3, AC-5, AC-6, AU-10, IA-2, IA-5, IA-9, SC-8, SI-11, AU-3 y AU-12. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-26; la página de csrc.nist.gov no se leyó.
- [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final): RS.MI, RS.MI-01 y RS.AN-06. Se leyeron los pasajes citados del PDF el 2026-12-26.
- [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final): §5.1.3. Se leyó el pasaje citado del PDF el 2026-12-26; el estado vigente no se verificó.
- [OSA SP-036 Incident Response](../../../../osa/patterns/sp-036.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-036/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)) y [OSA SP-031 Security Monitoring and Response](../../../../osa/patterns/sp-031.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-031/), misma licencia): se leyeron las tarjetas locales. No hay un patrón de OSA equivalente a este: SP-036 trata el manejo de incidentes en general y SP-031 menciona la respuesta y la contención orquestadas dentro de un SIEM o SOAR. SP-036 trae T-IR-001 (ransomware que exige contención inmediata; IR-04, SC-07, CP-10, IR-08) y T-IR-009 (evidencia destruida por una contención prematura; AU-09, IR-04, IR-02, AT-03); coinciden con este patrón en IR-4 y AU-9. Ninguna de las dos trae IA-9, AC-5 ni AU-10 asociados a una amenaza de contención automática.
- Los demás valores (30 segundos, 3 reintentos, 15 minutos, 24 horas, los diez campos, el registro de la clave al aceptar, el solo uso de la aprobación y el rol de respuesta) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
