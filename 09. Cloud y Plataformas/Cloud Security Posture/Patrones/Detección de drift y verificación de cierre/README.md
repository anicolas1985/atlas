# Detección de drift y verificación de cierre

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Se compara de forma continua la configuración real con la esperada, y un hallazgo solo se cierra cuando una nueva consulta lo confirma.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-23, controles NIST SP 800-53 contrastados con el catálogo OSCAL 5.2.0 y tarjeta OSA SP-011 leída por un agente (ola 4, tanda 2); sin revisión humana ni revisión independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Cobertura de cuentas, evaluación contra línea base, hallazgos con dueño y verificación de cierre |
| Cobertura de la ola 4 | Además del alcance: la autenticación de la fuente de inventario, la antigüedad del reporte, la credencial de solo lectura del evaluador, las excepciones (responsable, vencimiento y aprobación independiente), quién cambia la línea base, la frecuencia de evaluación, el dueño y la visibilidad de los hallazgos, la respuesta al origen, el evento de decisión y el latido del propio evaluador |
| Fuera de alcance | Corrección técnica de los hallazgos (la hace el dueño con un cambio autorizado; su comparación con el estado deseado es del patrón de infraestructura como código de este dominio), respuesta a incidentes, aceptación formal del riesgo (dominio 01) y la operación de la alerta y de la telemetría (dominio 11) |

## Aplicabilidad

**Úsalo cuando:** la configuración cloud cambia a mano y nadie sabe qué cuentas están fuera de la línea base ni si las correcciones quedaron aplicadas.

**No lo uses (o adáptalo) cuando:** hay una cuenta pequeña con revisión manual evidenciada.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Se corrige un almacenamiento público y el hallazgo se marca como cerrado. Pero la fuente de inventario dejó de reportar esa cuenta: nadie nota que ya no se evalúa. Tres meses después el recurso vuelve a estar público y el panel sigue verde.

**La idea.** El evaluador revisa todas las cuentas autorizadas contra una línea base, identifica el dueño de cada hallazgo y, cuando los datos faltan, marca «desconocido» en lugar de «correcto». Un hallazgo se cierra solo después de volver a consultar la configuración y confirmar el cambio.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se lee el estado real**

El inventario entrega la configuración actual de los recursos.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph INV["Inventario cloud<br/>&nbsp;"]
  A["👤 Inventario cloud<br/>reporta el estado"]
 end
 subgraph EVA["Evaluador de postura<br/>&nbsp;"]
  B["🛡️ Evaluador de postura<br/>línea base, cobertura"]
 end
 A -->|"F01 · estado de los recursos 🔒"| B
 B -->|"F03 · resultado"| A
 style INV fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style EVA fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Inventario cloud → Evaluador de postura | API de lectura autenticada, con credencial de solo lectura por cuenta | account_ref, resource_id, setting, observed, observed_at | 🔒 confidencial | El evaluador autentica la fuente, verifica cuenta, cobertura, antigüedad del dato y línea base aplicable, e identifica al dueño. |
| F03 | Evaluador de postura → Inventario cloud | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se compara con la línea base**

El evaluador marca desviaciones y distingue excepciones vigentes de drift.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph EVA["Evaluador de postura<br/>&nbsp;"]
  B["🛡️ Evaluador de postura<br/>línea base, cobertura"]
  BAS[/"📐 Línea base de configuración"/]
  EXC[/"📝 Excepciones vigentes"/]
 end
 B -->|"F05 · comparar con la línea base"| BAS
 B -->|"F06 · ¿excepción vigente?"| EXC
 style EVA fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Evaluador de postura → Línea base de configuración | Comparación | recurso, control | 🔒 interno | Cada diferencia se clasifica |
| F06 | Evaluador de postura → Excepciones vigentes | Consulta de excepción | control, vencimiento | 🔒 interno | Una excepción vencida es drift |

**3. Se cierra solo con reevaluación**

Una desviación se remedia y el cierre exige una reevaluación que pase.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph EVA["Evaluador de postura<br/>&nbsp;"]
  B["🛡️ Evaluador de postura<br/>línea base, cobertura"]
 end
 subgraph BAC["Backlog de remediación<br/>&nbsp;"]
  C[("⚙️ Backlog de remediación<br/>dueño y cierre verificado")]
  RET{{"🔁 Reevaluación de cierre"}}
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · hallazgo y cierre 🔒"| C
 C -->|"F07 · solicitar reevaluación"| RET
 B -.->|"F04 · decisión y correlación"| L
 style EVA fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style BAC fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Evaluador de postura → Backlog de remediación | Hallazgo versionado | finding_id, resource_id, expected, observed, status, owner_ref, plazo_dias, severidad | 🔒 confidencial | El dueño corrige mediante un cambio autorizado; el evaluador vuelve a consultar la configuración. |
| F07 | Backlog de remediación → Reevaluación de cierre | Evaluación | recurso, control | 🔒 interno | El cierre exige que la reevaluación pase |
| F04 | Evaluador de postura → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, account_ref, subject_ref, decisión, reason_code, versión de política, versión de la línea base | 🔒 interno | El registro valida identidad, integridad y minimización. |

**4. Quién cambia la línea base y las excepciones**

El responsable cambia la línea base y declara excepciones con revisión, responsable y vencimiento.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph EVA["Evaluador de postura<br/>&nbsp;"]
  BAS[/"📐 Línea base de configuración"/]
  EXC[/"📝 Excepciones vigentes"/]
 end
 subgraph BAC["Backlog de remediación<br/>&nbsp;"]
  ADM["👤 Responsable de la línea base<br/>y de las excepciones"]
 end
 ADM -->|"F08 · cambiar la línea base 🔒"| BAS
 ADM -->|"F09 · declarar o renovar una excepción 🔒"| EXC
 style EVA fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style BAC fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Responsable de la línea base → Línea base de configuración | Cambio de configuración versionado | control, valor esperado, autor, revisor, versión | 🔒 identidad | Un revisor distinto del autor aprueba el cambio y se registra una nueva versión. |
| F09 | Responsable de la línea base → Excepciones vigentes | Registro de excepciones | control, recurso, responsable, aprobador, vencimiento | 🔒 identidad | Una excepción exige responsable, aprobador distinto del solicitante y vencimiento dentro del máximo. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟨 Gobierno y decisión. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F09 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Inventario cloud<br/>reporta el estado
 participant n_B as 🛡️ Evaluador de postura<br/>línea base, cobertura
 participant n_BAS as 📐 Línea base de configuración
 participant n_EXC as 📝 Excepciones vigentes
 participant n_ADM as 👤 Responsable de la línea base<br/>y de las excepciones
 participant n_C as ⚙️ Backlog de remediación<br/>dueño y cierre verificado
 participant n_RET as 🔁 Reevaluación de cierre
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se lee el estado real
 n_A->>n_B: F01 · estado de los recursos 🔒
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_EXC: 2. Se compara con la línea base
 n_B->>n_BAS: F05 · comparar con la línea base
 n_B->>n_EXC: F06 · ¿excepción vigente?
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se cierra solo con reevaluación
 n_B->>n_C: F02 · hallazgo y cierre 🔒
 n_C->>n_RET: F07 · solicitar reevaluación
 n_B-->>n_L: F04 · decisión y correlación
 end
 rect rgb(245,243,255)
 Note over n_BAS,n_ADM: 4. Quién cambia la línea base y las excepciones
 n_ADM->>n_BAS: F08 · cambiar la línea base 🔒
 n_ADM->>n_EXC: F09 · declarar o renovar una excepción 🔒
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una petición

Una cuenta nueva se agrega a las autorizadas y el evaluador la incluye en el siguiente ciclo (F01). Cada cuenta reporta con su propia credencial y el evaluador rechaza un reporte que no autentica sin cambiar el estado; un reporte más viejo que la antigüedad máxima, o una cuenta que dejó de reportar, pasa a «desconocido» y no a «correcto». El evaluador lee con una credencial de solo lectura, compara con la línea base (F05) y consulta las excepciones vigentes (F06): una vencida cuenta como drift. Cada desviación genera un hallazgo con el dueño de la cuenta y un plazo, visible solo para el dueño y para seguridad (F02). El dueño corrige con un cambio autorizado y pide el cierre (F07): el hallazgo se cierra solo si una lectura posterior a la solicitud confirma la corrección. Si el recurso regresa a la configuración insegura, el siguiente ciclo reabre el hallazgo con severidad mayor. El rechazo vuelve al origen solo con el identificador de correlación, la decisión y un código de motivo (F03); el registro guarda el detalle con ocho campos y sin credenciales ni tokens, y una alerta avisa si el evaluador deja de completar ciclos (F04). La línea base y las excepciones las cambia el responsable con revisión de otro rol, responsable y vencimiento (F08, F09).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Cubrir"]
  direction TB
  sp1[" "]:::sep
  c1_1["Alcance de todas las cuentas autorizadas"]:::ctl
  c1_2["Fuente de inventario autenticada"]:::ctl
  c1_3["Credencial del evaluador de solo lectura"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3
 end
 subgraph S2["2 · No asumir"]
  direction TB
  sp2[" "]:::sep
  c2_1["Dato faltante tratado como desconocido"]:::ctl
  c2_2["Antigüedad máxima del reporte"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Cerrar de verdad"]
  direction TB
  sp3[" "]:::sep
  c3_1["Reevaluación obligatoria para cerrar"]:::ctl
  c3_2["Frecuencia de evaluación continua"]:::ctl
  c3_3["Dueño y plazo de remediación"]:::ctl
  c3_4["Hallazgos visibles solo al dueño"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3 ~~~ c3_4
 end
 subgraph S4["4 · Registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Datos excluidos del registro"]:::ctl
  c4_2["Campos del evento de decisión"]:::ctl
  c4_3["Respuesta mínima al origen"]:::ctl
  c4_4["Latido de la evaluación"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3 ~~~ c4_4
 end
 subgraph S5["5 · Quién cambia las reglas"]
  direction TB
  sp5[" "]:::sep
  c5_1["Cambios de la línea base controlados"]:::ctl
  c5_2["Excepción con responsable y vencimiento"]:::ctl
  c5_3["Aprobación independiente de excepciones"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c3_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v16" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v09" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Una cuenta deja de reportar y se considera correcta"]:::amen
  g1_2["Cuentas autorizadas fuera de la evaluación"]:::amen
  g1_3["Un hallazgo se cierra sin verificar"]:::amen
  g1_4["El recurso vuelve a la configuración insegura"]:::amen
  g1_5["Un reporte viejo o falso oculta el estado real"]:::amen
  g1_6["El evaluador comprometido modifica recursos"]:::amen
  g1_7["El evaluador se detiene y nadie lo nota"]:::amen
  g1_8["Una excepción permanente o autoaprobada"]:::amen
  g1_9["La línea base se relaja sin revisión"]:::amen
  g1_10["La lista de hallazgos abiertos queda expuesta"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CA-7"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · CM-8"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CA-5"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · RA-5"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · CM-2"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · CM-5"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · CM-6"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · IA-9"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_14["NIST SP 800-53 Rev.5 · AU-5"]:::fund
  g2_15["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_16["NIST SP 800-53 Rev.5 · SI-4"]:::fund
  g2_17["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14 ~~~ g2_15 ~~~ g2_16 ~~~ g2_17
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v16" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_15 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_16 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_17 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Cubrir** — _¿Qué cuentas se evalúan y quién reporta?_<br>Si falla: puntos ciegos o reportes falsos.
- **2 · No asumir** — _¿Qué pasa si faltan datos o son viejos?_<br>Si falla: ausencia o antigüedad leídas como éxito.
- **3 · Cerrar de verdad** — _¿Se volvió a comprobar y quién lo corrige?_<br>Si falla: cierres falsos, hallazgos sin dueño o expuestos.
- **4 · Registrar** — _¿Quién decidió qué y sigue funcionando el evaluador?_<br>Si falla: sin trazabilidad ni aviso de que el evaluador se detuvo.
- **5 · Quién cambia las reglas** — _¿Quién cambia la línea base y las excepciones?_<br>Si falla: el drift se vuelve conforme por decreto.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Cubrir | Alcance de todas las cuentas autorizadas | [Validacion.md#v01](Validacion.md#v01) |
|  | Fuente de inventario autenticada | [Validacion.md#v06](Validacion.md#v06) |
|  | Credencial del evaluador de solo lectura | [Validacion.md#v07](Validacion.md#v07) |
| 2 · No asumir | Dato faltante tratado como desconocido | [Validacion.md#v02](Validacion.md#v02) |
|  | Antigüedad máxima del reporte | [Validacion.md#v05](Validacion.md#v05) |
| 3 · Cerrar de verdad | Reevaluación obligatoria para cerrar | [Validacion.md#v03](Validacion.md#v03) |
|  | Frecuencia de evaluación continua | [Validacion.md#v13](Validacion.md#v13) |
|  | Dueño y plazo de remediación | [Validacion.md#v12](Validacion.md#v12) |
|  | Hallazgos visibles solo al dueño | [Validacion.md#v16](Validacion.md#v16) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
|  | Campos del evento de decisión | [Validacion.md#v11](Validacion.md#v11) |
|  | Respuesta mínima al origen | [Validacion.md#v15](Validacion.md#v15) |
|  | Latido de la evaluación | [Validacion.md#v14](Validacion.md#v14) |
| 5 · Quién cambia las reglas | Cambios de la línea base controlados | [Validacion.md#v10](Validacion.md#v10) |
|  | Excepción con responsable y vencimiento | [Validacion.md#v08](Validacion.md#v08) |
|  | Aprobación independiente de excepciones | [Validacion.md#v09](Validacion.md#v09) |

**Riesgos cubiertos:** [Una cuenta deja de reportar y se considera correcta](Validacion.md#v02) · [Cuentas autorizadas fuera de la evaluación](Validacion.md#v01) · [Un hallazgo se cierra sin verificar](Validacion.md#v03) · [El recurso vuelve a la configuración insegura](Validacion.md#v03) · [Un reporte viejo o falso oculta el estado real](Validacion.md#v05) · [El evaluador comprometido modifica recursos](Validacion.md#v07) · [El evaluador se detiene y nadie lo nota](Validacion.md#v14) · [Una excepción permanente o autoaprobada](Validacion.md#v08) · [La línea base se relaja sin revisión](Validacion.md#v10) · [La lista de hallazgos abiertos queda expuesta](Validacion.md#v16)

**Fundamentos (NIST contrastado con OSCAL 5.2.0):** [NIST SP 800-53 Rev.5 · CA-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · RA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | S · Suplantación | Un emisor falso se presenta como el inventario de una cuenta y entrega un estado que el evaluador acepta | Credencial propia por cuenta; lo que no autentica se rechaza y no cambia el estado | Fuente de inventario autenticada | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Un reporte viejo o repetido se acepta como estado actual y oculta un cambio reciente | Lo que supera la antigüedad máxima pasa a desconocido | Antigüedad máxima del reporte | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F01 | R · Repudio | Una cuenta deja de reportar y se considera correcta | Dato faltante es desconocido | Dato faltante tratado como desconocido | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | D · Denegación de servicio | Cuentas autorizadas fuera de la evaluación | Alcance de todas las cuentas autorizadas | Alcance de todas las cuentas autorizadas | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | La credencial con la que el evaluador lee el inventario también permite escribir y su compromiso cambia la configuración cloud | Credencial del evaluador solo de lectura | Credencial del evaluador de solo lectura | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F02 | R · Repudio | Un hallazgo se cierra sin verificar | Cierre solo tras una nueva consulta posterior a la solicitud | Reevaluación obligatoria para cerrar | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | El recurso vuelve a la configuración insegura | Evaluación continua; reabrir con severidad mayor | Frecuencia de evaluación continua | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F02 | R · Repudio | Un hallazgo queda sin dueño ni plazo y nadie lo corrige | Cada hallazgo lleva dueño (el de la cuenta) y plazo | Dueño y plazo de remediación | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F02 | I · Divulgación de información | La lista de hallazgos abiertos, que es un mapa de recursos expuestos, es visible para quien no es su dueño | Hallazgos visibles solo para el dueño y para seguridad | Hallazgos visibles solo al dueño | [V16](Validacion.md#v16) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta al origen no confiable revela por qué falló la validación o detalles de la cuenta | Respuesta con correlation_id, decisión y reason_code; el detalle, solo en el registro | Respuesta mínima al origen | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó, sobre qué cuenta y con qué versión de la línea base | Evento correlacionado por decisión, con los campos mínimos de un registro | Campos del evento de decisión | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | D · Denegación de servicio | El evaluador deja de ejecutarse y el panel sigue en verde sin que nadie lo note | Alerta cuando no hay un ciclo completo dentro del plazo | Latido de la evaluación | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | Se relaja la línea base sin revisión y lo que era drift deja de serlo | Cambios revisados por otro rol y versionados | Cambios de la línea base controlados | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F09 | T · Manipulación | Una excepción sin responsable ni vencimiento se vuelve permanente y el recurso queda fuera de la detección | Excepción con responsable y vencimiento; la vencida cuenta como drift | Excepción con responsable y vencimiento | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F09 | E · Elevación de privilegios | Quien solicita una excepción la aprueba y se exime a sí mismo | El aprobador es distinto del solicitante | Aprobación independiente de excepciones | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) por flujo.** Seis flujos llevan análisis STRIDE y tres se declaran «sin análisis». F01 cruza del inventario, no confiable, al evaluador, autentica la fuente y lleva el estado de configuración de las cuentas (por eso es confidencial); F02 lleva los hallazgos abiertos, un mapa de recursos expuestos (confidencial); F03 devuelve la respuesta al origen no confiable; F04 lleva el evento de decisión; F08 y F09 son cambios administrativos (línea base y excepciones).

**Criterio para F05 y F06.** F05 (línea base) y F06 (excepciones vigentes) van «sin análisis»: son lecturas de configuración dentro de la zona del evaluador, sin identidades ni datos sensibles, y el riesgo de alterar lo que leen se analiza en los flujos administrativos que lo escriben (F08 para la línea base, F09 para las excepciones). Policy as Code F05 y F06 llevan STRIDE porque allí la política y la excepción cargadas deciden cada admisión y la integridad de lo cargado se comprueba en el propio flujo de lectura (firma del paquete, parámetro ausente, excepción vencida); la diferencia es deliberada y es una lectura del criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md).

**Clasificación de F08 y F09.** Los cambios administrativos de la línea base (F08) y de las excepciones (F09) se clasifican «identidad» y confidenciales, como sus equivalentes en Seguridad de Contenedores: la lista de excepciones vigentes es el mapa de lo que el evaluador no ve y el cambio de la línea base redefine qué se considera drift.

**Filas que comparten parámetro y filas reasignadas.** La fila «El recurso vuelve a la configuración insegura» (F02, T) citaba «Reevaluación obligatoria para cerrar» (V03); ahora la sostiene «Frecuencia de evaluación continua» (V13), porque cerrar con una nueva consulta y detectar un regreso son controles distintos. La fila de F03 citaba «Datos excluidos del registro» (V04) y ahora la sostiene «Respuesta mínima al origen» (V15); «Evento correlacionado por decisión» (F04, R) pasó a «Campos del evento de decisión» (V11). V04 sigue respaldando solo el contenido del registro. F01 pasó de 🔒 interno a 🔒 confidencial y F02 también, por la razón de arriba. V05 a V16 son casos nuevos.

### Flujos sin análisis STRIDE

| Flujo | Razón | Riesgo residual |
|---|---|---|
| F05 · Evaluador de postura → Línea base de configuración | Ambos extremos pertenecen al evaluador de postura: el flujo compara el recurso con la línea base ya cargada, dentro de la misma zona, sin cruzar un límite de confianza ni llevar identidades, secretos o datos sensibles. No es un cambio administrativo. | La decisión sobre el estado se analiza en F01 (V01, V02, V05 a V07) y quién cambia la línea base, en F08 (V10). Una línea base mal definida desde el origen (controles que no cubre) no se modela. |
| F06 · Evaluador de postura → Excepciones vigentes | El evaluador consulta las excepciones vigentes dentro de su propia zona; es de lectura y lleva el control y el vencimiento, sin identidades, secretos ni datos sensibles. | El riesgo está en cómo se declara y se aprueba una excepción (F09, V08 y V09). Una excepción vencida se evalúa como drift (V08). |
| F07 · Backlog de remediación → Reevaluación de cierre | Ambos extremos están en la zona de gobierno de la remediación y el flujo lleva solo el recurso y el control a reevaluar, sin identidades, secretos ni datos sensibles; no es administrativo. | La decisión de cierre se analiza en F02 (V03) y la frescura de la lectura de cierre, en V03 (una lectura anterior a la solicitud no cuenta). Quién puede pedir la reevaluación depende del control de acceso del backlog (V16) y de la identidad del dominio 04. |

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Inventario cloud → Evaluador de postura | API de lectura autenticada, con credencial de solo lectura por cuenta | account_ref, resource_id, setting, observed, observed_at | 🔒 confidencial | El evaluador autentica la fuente, verifica cuenta, cobertura, antigüedad del dato y línea base aplicable, e identifica al dueño. |
| F05 | Evaluador de postura → Línea base de configuración | Comparación | recurso, control | 🔒 interno | Cada diferencia se clasifica |
| F06 | Evaluador de postura → Excepciones vigentes | Consulta de excepción | control, vencimiento | 🔒 interno | Una excepción vencida es drift |
| F02 | Evaluador de postura → Backlog de remediación | Hallazgo versionado | finding_id, resource_id, expected, observed, status, owner_ref, plazo_dias, severidad | 🔒 confidencial | El dueño corrige mediante un cambio autorizado; el evaluador vuelve a consultar la configuración. |
| F07 | Backlog de remediación → Reevaluación de cierre | Evaluación | recurso, control | 🔒 interno | El cierre exige que la reevaluación pase |
| F03 | Evaluador de postura → Inventario cloud | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Evaluador de postura → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, account_ref, subject_ref, decisión, reason_code, versión de política, versión de la línea base | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F08 | Responsable de la línea base → Línea base de configuración | Cambio de configuración versionado | control, valor esperado, autor, revisor, versión | 🔒 identidad | Un revisor distinto del autor aprueba el cambio y se registra una nueva versión. |
| F09 | Responsable de la línea base → Excepciones vigentes | Registro de excepciones | control, recurso, responsable, aprobador, vencimiento | 🔒 identidad | Una excepción exige responsable, aprobador distinto del solicitante y vencimiento dentro del máximo. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"finding_id": "F-01", "resource_id": "res-01", "expected": "privado", "observed": "público", "status": "open", "owner_ref": "owner-01", "plazo_dias": 30, "severidad": "media"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Alcance de todas las cuentas autorizadas | `todas` | Evaluador de postura | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-7: Continuous Monitoring. El monitoreo continuo mide y evalúa los controles de forma permanente según la estrategia de monitoreo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-8: System Component Inventory. El inventario debe reflejar con exactitud el sistema e incluir todos sus componentes (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: habla del inventario de componentes, no de qué cuentas cloud evalúa una herramienta | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Dato faltante tratado como desconocido | `desconocido` | Evaluador de postura | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-7: Continuous Monitoring. Cobertura parcial: pide monitoreo y análisis continuos, pero no dice cómo tratar un dato que falta; que sea desconocido y no correcto es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Reevaluación obligatoria para cerrar | `requerida` | Evaluador de postura | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-5: Plan of Action and Milestones. El plan de acción se actualiza con los hallazgos de las evaluaciones y del monitoreo continuo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no exige una nueva consulta para cerrar; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-5: Vulnerability Monitoring and Scanning. Las vulnerabilidades legítimas se corrigen según una evaluación de riesgo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no habla de confirmar la corrección con un nuevo escaneo | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: Content of Audit Records. Dice qué debe contener un registro (qué, cuándo, dónde, fuente, resultado e identidad) (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no dice qué excluir; no registrar credenciales ni tokens es criterio del patrón | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Antigüedad máxima del reporte | `24 horas` | Evaluador de postura | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-7: Continuous Monitoring. La guía dice que continuo y permanente implican una frecuencia suficiente para respaldar decisiones basadas en riesgo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no fija un plazo; las 24 horas son criterio del patrón (hipótesis de laboratorio); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-8: System Component Inventory. El inventario debe reflejar con exactitud el sistema (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Fuente de inventario autenticada | `credencial propia por cuenta` | Evaluador de postura | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-9: Service Identification and Authentication. Cada servicio se identifica y autentica de forma única antes de establecer comunicaciones con otros servicios o aplicaciones (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no menciona fuentes de inventario cloud; la credencial por cuenta es criterio del patrón | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Credencial del evaluador de solo lectura | `solo lectura` | Evaluador de postura | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: Least Privilege. Se permiten solo los accesos autorizados necesarios para las tareas asignadas, también a los procesos que actúan en nombre de usuarios (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no nombra a los evaluadores de postura | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Excepción con responsable y vencimiento | `responsable y vencimiento (90 días en el laboratorio)` | Gobierno de la línea base | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-6: Configuration Settings. Las desviaciones de la configuración establecida se identifican, documentan y aprueban (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no fija responsable ni vencimiento; los 90 días son criterio del patrón (hipótesis de laboratorio) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Aprobación independiente de excepciones | `aprobador distinto del solicitante` | Gobierno de la línea base | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: Separation of Duties. Se identifican y documentan los deberes que deben separarse y se definen autorizaciones de acceso que lo respalden (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: Configuration Change Control. Los cambios sujetos a control de configuración se revisan y se aprueban o rechazan considerando su impacto en la seguridad (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: las excepciones no son cambios del sistema | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Cambios de la línea base controlados | `revisión por otro rol y versión nueva` | Gobierno de la línea base | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-2: Baseline Configuration. La línea base se desarrolla, documenta y mantiene bajo control de configuración, y se revisa y actualiza cuando cambian los componentes (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: Configuration Change Control. Los cambios se revisan y se aprueban o rechazan considerando su impacto (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-5: Access Restrictions for Change. Se definen, documentan, aprueban y aplican restricciones de acceso a los cambios (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Campos del evento de decisión | `ocho campos mínimos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: Content of Audit Records. Qué tipo de evento, cuándo, dónde, fuente, resultado e identidad asociada (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: Audit Record Generation. El sistema genera registros de auditoría con el contenido que define AU-3 (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: qué decisiones auditar y registrar la versión de la línea base es criterio del patrón | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
| Dueño y plazo de remediación | `dueño de la cuenta y 30 días en el laboratorio` | Backlog de remediación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-5: Plan of Action and Milestones. El plan documenta las acciones de remediación previstas para corregir las debilidades (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no fija dueño ni plazo; los 30 días son criterio del patrón (hipótesis de laboratorio); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-5: Vulnerability Monitoring and Scanning. Las vulnerabilidades legítimas se corrigen según una evaluación de riesgo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Frecuencia de evaluación continua | `24 horas` | Evaluador de postura | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-7: Continuous Monitoring. Guía: la frecuencia debe bastar para respaldar decisiones basadas en riesgo y distintos controles pueden requerir distintas frecuencias (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no fija un valor; las 24 horas son criterio del patrón (hipótesis de laboratorio); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-5: Vulnerability Monitoring and Scanning. El monitoreo y escaneo se hace con la frecuencia definida por la organización y cuando se identifican nuevas vulnerabilidades (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
| Latido de la evaluación | `alerta tras 48 horas sin ciclo completo` | Evaluador de postura | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-4: System Monitoring. Se monitorea el sistema para detectar ataques e indicadores de ataques y el uso no autorizado (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no habla de vigilar al propio evaluador; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-5: Response to Audit Logging Process Failures. Se alerta ante un fallo del proceso de registro de auditoría dentro de un plazo definido (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: es el registro de auditoría, no un evaluador de postura; el plazo de 48 horas es criterio del patrón | sugerido | hipótesis de laboratorio, sin fundamento normativo | V14 |
| Respuesta mínima al origen | `correlation_id, decisión y reason_code` | Evaluador de postura | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: Error Handling. Los mensajes de error dan la información necesaria para corregir sin revelar información explotable (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no habla de reportes de inventario; la respuesta mínima es una decisión de diseño del patrón | sugerido | hipótesis de laboratorio, sin fundamento normativo | V15 |
| Hallazgos visibles solo al dueño | `dueño y seguridad` | Backlog de remediación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: Least Privilege. Solo los accesos autorizados necesarios para las tareas asignadas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: Access Enforcement. Se aplican las autorizaciones aprobadas para el acceso lógico a la información y a los recursos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no nombra listas de hallazgos | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V16 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local, no versionada en este repositorio; procedencia: `NIST_SP-800-53_rev5_catalog.json` del repositorio oficial [usnistgov/oscal-content](https://github.com/usnistgov/oscal-content/blob/main/nist.gov/SP800-53/rev5/json/NIST_SP-800-53_rev5_catalog.json), versión 5.2.0, SHA-256 `64ca6b4161de51ab6af098a7d101d326f14c95e1abf721396cd8a049e8115eeb`) el 2026-12-23; no se leyó la página de csrc.nist.gov ni ninguna fuente de proveedor. Ningún control habla de evaluadores de postura cloud: casi todas las citas son de cobertura parcial y el valor de cada parámetro es criterio del patrón.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Alcance de todas las cuentas autorizadas | CA-7 (monitoreo continuo) y CM-8 (el inventario incluye todos los componentes y refleja el sistema con exactitud). CM-8 habla de componentes, no de cuentas cloud |
| Dato faltante tratado como desconocido | **Parcial.** CA-7 no dice cómo tratar un dato que falta; «desconocido y no correcto» es criterio del patrón |
| Reevaluación obligatoria para cerrar | **Parcial.** CA-5 (actualizar el plan con los hallazgos del monitoreo continuo) y RA-5 (corregir según el riesgo) no exigen confirmar la corrección con una nueva consulta |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe contener un registro, no qué excluir |
| Antigüedad máxima del reporte | **Hipótesis (valor).** **Parcial.** La guía de CA-7 dice que la frecuencia debe bastar para decisiones basadas en riesgo; las 24 horas son hipótesis de laboratorio |
| Fuente de inventario autenticada | **Parcial.** IA-9 pide identificar y autenticar los servicios antes de comunicarse; no habla de fuentes de inventario ni de una credencial por cuenta |
| Credencial del evaluador de solo lectura | **Parcial.** AC-6 pide solo los accesos necesarios, también a los procesos; no nombra a los evaluadores |
| Excepción con responsable y vencimiento | **Hipótesis (valor).** **Parcial.** CM-6 pide identificar, documentar y aprobar las desviaciones; responsable y los 90 días son criterio del patrón |
| Aprobación independiente de excepciones | AC-5 (separación de deberes) y CM-3 (revisar y aprobar cambios); CM-3 habla de cambios del sistema, no de excepciones |
| Cambios de la línea base controlados | CM-2, CM-3 y CM-5 piden línea base bajo control de configuración, revisión y aprobación de cambios y restricciones de acceso a los cambios |
| Campos del evento de decisión | AU-3 y AU-12 dicen qué debe contener un registro y que se genere; qué decisiones auditar y la versión de la línea base son criterio del patrón |
| Dueño y plazo de remediación | **Hipótesis (valor).** **Parcial.** CA-5 pide documentar las acciones de remediación y RA-5 corregir según el riesgo; no fijan dueño ni plazo (los 30 días son hipótesis) |
| Frecuencia de evaluación continua | **Hipótesis (valor).** **Parcial.** CA-7 y RA-5 dejan la frecuencia a la organización; las 24 horas son hipótesis |
| Latido de la evaluación | **Hipótesis.** SI-4 y AU-5 hablan de monitorear el sistema y de alertar ante fallos del registro de auditoría; ninguno habla de vigilar al propio evaluador. Las 48 horas son criterio del patrón |
| Respuesta mínima al origen | **Hipótesis.** SI-11 pide mensajes sin información explotable, pero no habla de reportes de inventario; el canal de respuesta es una decisión de diseño |
| Hallazgos visibles solo al dueño | **Parcial.** AC-6 y AC-3 piden mínimo privilegio y aplicar las autorizaciones aprobadas; ninguno habla de listas de hallazgos |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Alcance de todas las cuentas autorizadas | `todas` | evaluar todas las cuentas y regiones autorizadas; la ausencia de datos se reporta | Cuentas sin evaluar pasan inadvertidas. | Evaluar todo genera ruido; se prioriza por riesgo. | V01 |
| Dato faltante tratado como desconocido | `desconocido` | cuando falta un dato o una cuenta no reporta, el estado es desconocido, no correcto | La falta de datos se lee como éxito. | Mucho «desconocido» sin dueño se ignora. | V02 |
| Reevaluación obligatoria para cerrar | `requerida` | un hallazgo solo se cierra tras una nueva consulta, posterior a la solicitud de cierre, que confirme la corrección | Se cierra en papel lo que sigue abierto. | Retrasa los cierres hasta la siguiente evaluación. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Antigüedad máxima del reporte | `24 horas` | un reporte más viejo que la antigüedad máxima no cuenta como estado actual y pasa a desconocido | Un reporte viejo o repetido oculta cambios recientes y el panel sigue verde. | Plazos cortos convierten retrasos normales de la fuente en «desconocido». | V05 |
| Fuente de inventario autenticada | `credencial propia por cuenta` | cada cuenta reporta con su propia credencial; lo que no autentica se rechaza sin cambiar el estado | Un emisor falso puede declarar limpia una cuenta comprometida. | Gestionar una credencial por cuenta añade rotación y carga operativa. | V06 |
| Credencial del evaluador de solo lectura | `solo lectura` | el evaluador lee la configuración y no puede modificar recursos; la remediación la hace el dueño por un cambio autorizado | Quien compromete al evaluador cambia la configuración de todas las cuentas. | Sin escritura no hay remediación automática; la corrige el dueño. | V07 |
| Excepción con responsable y vencimiento | `responsable y vencimiento (90 días en el laboratorio)` | toda excepción tiene responsable y vencimiento; una vencida cuenta como drift; el máximo de 90 días es hipótesis de laboratorio | Las excepciones se vuelven permanentes y el recurso queda fuera de la detección. | Exigir formalidad retrasa casos urgentes; se compensa con un máximo corto renovable. | V08 |
| Aprobación independiente de excepciones | `aprobador distinto del solicitante` | quien solicita una excepción no la aprueba; la aceptación de riesgo de fondo la decide el dominio 01 | Quien pide la excepción se exime a sí mismo. | Con pocos responsables el aprobador independiente escasea y las excepciones se acumulan. | V09 |
| Cambios de la línea base controlados | `revisión por otro rol y versión nueva` | todo cambio de la línea base lo revisa otro rol y deja una versión nueva que se registra en cada decisión | Relajar la línea base convierte el drift en conforme. | La revisión retrasa ajustes urgentes. | V10 |
| Campos del evento de decisión | `ocho campos mínimos` | cada decisión, también la que acepta, deja un evento con timestamp, correlation_id, account_ref, subject_ref, decision, reason_code, policy_version y baseline_version | Sin los campos no se reconstruye qué se decidió ni con qué línea base. | Más campos aumentan el volumen y la superficie sensible; se limitan a referencias. | V11 |
| Dueño y plazo de remediación | `dueño de la cuenta y 30 días en el laboratorio` | cada hallazgo se asigna al dueño de la cuenta con un plazo; el plazo real lo fija el dueño por severidad | Hallazgos sin dueño ni plazo se quedan abiertos. | Plazos cortos sin capacidad de remediar generan incumplimientos permanentes. | V12 |
| Frecuencia de evaluación continua | `24 horas` | evaluar cada cuenta con una frecuencia que detecte un regreso a la configuración insegura dentro del plazo de riesgo; 24 horas en el laboratorio | Un regreso a la configuración insegura dura días sin detectarse. | Evaluar con más frecuencia cuesta llamadas a la API y puede topar con límites del proveedor. | V13 |
| Latido de la evaluación | `alerta tras 48 horas sin ciclo completo` | alertar si no hay un ciclo completo dentro de dos veces la frecuencia; la alerta va a Operaciones de Seguridad (dominio 11) | Un evaluador detenido deja el último estado en pantalla y parece sano. | Alertas por retrasos normales cansan al equipo. | V14 |
| Respuesta mínima al origen | `correlation_id, decisión y reason_code` | la respuesta al origen lleva solo correlation_id, decisión y reason_code; el detalle va al registro | La respuesta revela por qué falló la validación a un origen no confiable. | Con poco detalle, el origen legítimo depura con más dificultad. | V15 |
| Hallazgos visibles solo al dueño | `dueño y seguridad` | el dueño ve sus hallazgos y seguridad ve todos; el resto no accede a la lista | La lista de hallazgos abiertos es un mapa de recursos expuestos. | Quien debe corregir y no ve el hallazgo no lo corrige. | V16 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Evaluador de postura | [Parámetros del componente](config.yaml) | [Alcance de todas las cuentas autorizadas](Validacion.md#v01)<br>[Dato faltante tratado como desconocido](Validacion.md#v02)<br>[Reevaluación obligatoria para cerrar](Validacion.md#v03)<br>[Antigüedad máxima del reporte](Validacion.md#v05)<br>[Fuente de inventario autenticada](Validacion.md#v06)<br>[Credencial del evaluador de solo lectura](Validacion.md#v07)<br>[Frecuencia de evaluación continua](Validacion.md#v13)<br>[Latido de la evaluación](Validacion.md#v14)<br>[Respuesta mínima al origen](Validacion.md#v15) |
| Backlog de remediación | [Parámetros del componente](config.yaml) | [Dueño y plazo de remediación](Validacion.md#v12)<br>[Hallazgos visibles solo al dueño](Validacion.md#v16) |
| Gobierno de la línea base | [Parámetros del componente](config.yaml) | [Excepción con responsable y vencimiento](Validacion.md#v08)<br>[Aprobación independiente de excepciones](Validacion.md#v09)<br>[Cambios de la línea base controlados](Validacion.md#v10) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del evento de decisión](Validacion.md#v11) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado. El script define las verificaciones de las reglas, de parámetro a caso y de coherencia. |
| [`pruebas/test_postura_simulada.py`](pruebas/test_postura_simulada.py) | Escrito a mano, no generado. Levanta un evaluador de postura simulado en 127.0.0.1 que lee `config.yaml`: implementa en pocas líneas el ciclo de evaluación, la autenticación por cuenta, la antigüedad del reporte, los hallazgos con dueño y plazo, el cierre con lectura posterior, la reapertura, las excepciones, los cambios de la línea base, el evento de decisión, el latido y el filtro por rol. Cuentas, recursos, credenciales, tokens y dueños son inventados y el reloj es un número que la prueba mueve. Comprueba por HTTP el criterio de V01 a V16; cada prueba exige que las variantes defectuosas (alcance limitado, faltante como correcto, cierre sin reevaluar, exclusiones del registro quitadas, antigüedad sin límite, fuente sin autenticar, evaluador con escritura, excepciones sin responsable o con vencimiento largo, autoaprobación, línea base sin revisión, campos de menos, hallazgos sin dueño o con plazo largo, frecuencia lenta, latido tardío, respuesta con detalle, hallazgos visibles a todos) incumplan el criterio del caso. | Propuesto, sintético, no ejecutado. Es un modelo de comportamiento, no una nube ni un producto de postura. |

Casos que siguen en parte manuales contra un entorno real (modo «Parcial»): el inventario y las APIs reales del proveedor (V01, V02, V05, V07), la identidad real de la fuente (V06), el repositorio real de la línea base (V10), el registro real de excepciones (V08 y V09), el backlog real y su control de acceso (V12 y V16), el planificador real (V13), el registro real (V04 y V11), el envío real de la alerta (V14) y el canal real de respuesta (V15). No se ejecutó nada contra un entorno real.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_postura_simulada.py -v   # offline, simulador en 127.0.0.1
```

## Operación y escenarios de fallo

- Fuente de inventario caída: desconocido con alerta; no se da por correcto. Un «desconocido» sin dueño que se acumula se ignora: asignar cada desconocido al dueño de la cuenta y escalar si no se resuelve (el plazo de escalamiento no se parametrizó).
- Hallazgo sin dueño: se asigna al dueño de la cuenta.
- Recurso que regresa a la configuración insegura: reabrir con severidad mayor en el siguiente ciclo.
- Evaluador detenido: la alerta de latido avisa a Operaciones de Seguridad; sin ella, el último estado queda en pantalla como si fuera actual.
- Credencial de una cuenta rotada o revocada: el reporte se rechaza y la cuenta queda sin cobertura hasta reemitirla; el estado pasa a desconocido por la antigüedad máxima.
- Excepción vencida: se evalúa como drift y reabre el hallazgo; renovarla exige el mismo responsable y aprobación que una nueva.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 (ver «Qué respalda cada cita y qué falta»); OWASP API Security no aplica a este patrón, que no es una API. No se leyó ninguna fuente de proveedor ni de la Cloud Security Alliance (el host está registrado, pero la página consultada no devolvió contenido útil).
- **Valores:** las 24 horas de antigüedad y de frecuencia, las 48 del latido, los 30 días de plazo, los 90 de las excepciones y todos los valores de `config.yaml` son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo.
- **Dependencia del dominio 11 (Operaciones de Seguridad):** la telemetría, la alerta de latido y la respuesta a un hallazgo crítico no se modelan aquí; el patrón solo emite el evento y define cuándo alertar.
- **Dependencia del dominio 01 (Gobierno y Riesgo):** quién acepta formalmente un riesgo detrás de una excepción lo decide ese dominio; el patrón solo exige responsable, aprobador distinto y vencimiento.
- **Infraestructura como código de este dominio:** la comparación entre la configuración observada y el estado deseado declarado en código se parece a la detección de drift de ese patrón; aquí la referencia es la línea base, no el repositorio de código. No se unificaron.
- **Corrección de los hallazgos:** el patrón no remedia; la remediación es un cambio autorizado del dueño y su verificación es la reevaluación de cierre. Una remediación que rompe un servicio queda fuera.
- **Línea base mal definida:** el patrón detecta desviaciones respecto de la línea base; no valida que esa línea base cubra los controles correctos.
- **Alcance del inventario:** el patrón no modela regiones ni servicios que el inventario no expone, ni recursos efímeros que existen entre dos ciclos.
- **OSA:** SP-011 (Cloud Computing Pattern) se leyó; ver «Estándares y fundamentos técnicos».
- **`Baseline.md` y `contrato.json`:** son el material original; `contrato.json` numera sus flujos y pruebas con otro criterio que `arquitectura.json` y `casos.json`. No se alinearon para no romper sus enlaces e IDs.
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Definir la línea base y versionarla con revisión por otro rol.
2. Dar a cada cuenta su credencial de lectura y al evaluador una credencial de solo lectura.
3. Cubrir todas las cuentas autorizadas y fijar la antigüedad máxima del reporte.
4. Tratar el dato faltante como desconocido y asignar cada hallazgo al dueño de la cuenta con un plazo.
5. Exigir una lectura posterior a la solicitud para cerrar y evaluar con una frecuencia que detecte los regresos.
6. Declarar las excepciones con responsable, aprobador distinto y vencimiento.
7. Definir la respuesta al origen y los ocho campos del evento, sin credenciales ni tokens, y alertar si el evaluador no completa ciclos.
8. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CA-7, CM-8, CA-5, RA-5, CM-2, CM-3, CM-5, CM-6, AC-3, AC-5, AC-6, IA-9, AU-3, AU-5, AU-12, SI-4 y SI-11. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local; procedencia y SHA-256 en «Qué respalda cada cita y qué falta») el 2026-12-23; la página de csrc.nist.gov no se leyó.
- [OSA SP-011 Cloud Computing Pattern](../../../../osa/patterns/sp-011.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-011/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): la tarjeta lista amenazas con sus controles NIST, sin cláusulas. Correspondencia: T-CC-001 (configuración errónea de recursos en la nube; CM-02, CM-04, CA-07, CM-03) con el patrón completo, en particular «Alcance de todas las cuentas autorizadas» (V01), «Reevaluación obligatoria para cerrar» (V03) y «Cambios de la línea base controlados» (V10); T-CC-002 (compromiso de credenciales y acceso no autorizado al plano de gestión; IA-02, IA-05, AC-02, AC-03) con «Fuente de inventario autenticada» (V06) y «Credencial del evaluador de solo lectura» (V07), solo en parte. Sin correspondencia con V05, V08, V09, V11 a V16. T-CC-003 a T-CC-010 no se modelan.
- Los demás valores (24 horas, 48 horas, 30 días y 90 días) son criterio de ingeniería sin cláusula citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo el catálogo OSCAL local. Current/Target/GAP corporativos no establecidos.
