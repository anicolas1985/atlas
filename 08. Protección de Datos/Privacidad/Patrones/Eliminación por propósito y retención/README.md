# Eliminación por propósito y retención

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Una solicitud de eliminación se verifica, se contrasta con el propósito, la retención y los bloqueos legales, se ejecuta solo sobre los datos del titular en cada sistema y en los respaldos, y deja evidencia que no conserva lo eliminado.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-26, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Solicitud de eliminación, verificación de base legal y bloqueos, tareas por repositorio y confirmación |
| Alcance ampliado (versión 0.2) | Verificación de identidad, plazo de respuesta, propósito y plazo aprobados, bloqueo legal con consulta caída, alcance acotado al titular, expiración de respaldos, reaplicación al restaurar, respuesta mínima, ocho campos del evento y evidencia sin datos del titular |
| Fuera de alcance | Consentimiento y evaluación de impacto de privacidad |
| Fuera de alcance ampliado (versión 0.2) | Los sistemas, los respaldos y el registro de bloqueos legales reales, la base legal de cada tratamiento, la comunicación con el titular y con los destinatarios de los datos, la anonimización como alternativa a la eliminación y la decisión de qué tratamiento tiene qué propósito |

## Aplicabilidad

**Úsalo cuando:** los datos personales se acumulan sin plazo y las solicitudes de eliminación no se pueden atender de forma completa.

**No lo uses (o adáptalo) cuando:** no se tratan datos personales.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Una persona solicita eliminar sus datos. El área responde que «se eliminó», pero los datos siguen en tres sistemas y en los respaldos, y uno de los registros estaba bajo un bloqueo legal que debía respetarse. Nadie puede demostrar qué se borró y qué no.

**La idea.** Una solicitud autorizada pasa por un orquestador que verifica identidad cuando hay dudas, la base legal, la retención y los bloqueos legales. Genera tareas por repositorio acotadas al titular; cada sistema confirma alcance y resultado, y los respaldos expiran en un plazo documentado sin devolver lo eliminado al restaurarse. Lo que está bajo bloqueo, o cuyo bloqueo no se puede consultar, no se elimina, y se explica por qué. La evidencia no conserva los datos eliminados.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se define cuánto y por qué se conserva**

El responsable asocia cada dato a un propósito, un plazo y una base legal.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph RES["Responsable de datos<br/>&nbsp;"]
  A["👤 Responsable de datos<br/>autoriza la solicitud"]
  POL[/"📜 Política de retención<br/>por propósito y ley"/]
 end
 A -->|"F05 · asignar propósito y plazo"| POL
 style RES fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Responsable de datos → Política de retención | Registro de política | dataset, propósito, plazo | 🔒 interno | Sin propósito no se conserva; el plazo no supera el aprobado para el propósito |

**2. El orquestador ejecuta la eliminación**

Al vencer, consulta si hay bloqueo legal y ordena el borrado en cada sistema.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph RES["Responsable de datos<br/>&nbsp;"]
  A["👤 Responsable de datos<br/>autoriza la solicitud"]
 end
 subgraph ORQ["Orquestador de retención<br/>&nbsp;"]
  B["🛡 Orquestador de retención<br/>base legal, retención, bloqueos"]
  BLO{{"⚖ Bloqueo legal"}}
 end
 subgraph SIS["Sistemas y registro de evidencia<br/>&nbsp;"]
  C[("⚙ Sistemas y registro de evidencia<br/>eliminan y confirman")]
 end
 A -->|"F01 · solicitud de eliminación 🔒"| B
 B -->|"F06 · ¿hay bloqueo legal?"| BLO
 B -->|"F02 · tarea por repositorio 🔒"| C
 B -->|"F03 · resultado"| A
 style RES fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style ORQ fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style SIS fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Responsable de datos → Orquestador de retención | Solicitud autorizada | request_id, subject_ref, purpose, legal_hold | 🔒 confidencial | El responsable verifica identidad cuando aplica, base legal, retención y bloqueos legales. |
| F06 | Orquestador de retención → Bloqueo legal | Consulta de bloqueo | dataset, caso | 🔒 interno | Con bloqueo no se elimina; si la consulta no responde, tampoco |
| F02 | Orquestador de retención → Sistemas y registro de evidencia | Tarea de eliminación por repositorio | dataset_id, subject_ref, action, request_id | 🔒 confidencial | Cada sistema confirma alcance y resultado; los respaldos siguen su política de expiración. |
| F03 | Orquestador de retención → Responsable de datos | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Se deja evidencia, también de las copias**

Cada sistema confirma, incluidos los respaldos, y se guarda evidencia de la eliminación.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORQ["Orquestador de retención<br/>&nbsp;"]
  B["🛡 Orquestador de retención<br/>base legal, retención, bloqueos"]
 end
 subgraph SIS["Sistemas y registro de evidencia<br/>&nbsp;"]
  C[("⚙ Sistemas y registro de evidencia<br/>eliminan y confirman")]
  BCK[("💾 Copias y respaldos")]
  L[("🗄 Registro protegido")]
 end
 C -->|"F07 · eliminar en copias"| BCK
 B -.->|"F04 · decisión y correlación"| L
 style ORQ fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style SIS fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Sistemas y registro de evidencia → Copias y respaldos | Orden de borrado | dataset, respaldo | 🔒 interno | Las copias también cumplen la retención y una restauración no devuelve lo eliminado |
| F04 | Orquestador de retención → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, operation, object_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |

**4. La persona titular pide la eliminación**

Se verifica la identidad si hay dudas y se controla el plazo de respuesta.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph TIT["Titular de los datos<br/>&nbsp;"]
  T["👤 Titular de los datos<br/>pide la eliminación"]
 end
 subgraph RES["Responsable de datos<br/>&nbsp;"]
  A["👤 Responsable de datos<br/>autoriza la solicitud"]
 end
 T -->|"F08 · pedir la eliminación 🔒"| A
 style TIT fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style RES fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Titular de los datos → Responsable de datos | Solicitud del titular | titular_ref, alcance, medio, fecha | 🔒 confidencial | El responsable confirma la identidad si hay dudas razonables y registra la fecha de recepción para controlar el plazo |

_Zonas: 🟥 Zona no confiable · 🟨 Gobierno y decisión · 🟧 Borde · 🟪 Datos. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F08 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_T as 👤 Titular de los datos<br/>pide la eliminación
 participant n_A as 👤 Responsable de datos<br/>autoriza la solicitud
 participant n_POL as 📜 Política de retención<br/>por propósito y ley
 participant n_B as 🛡 Orquestador de retención<br/>base legal, retención, bloqueos
 participant n_BLO as ⚖ Bloqueo legal
 participant n_C as ⚙ Sistemas y registro de evidencia<br/>eliminan y confirman
 participant n_BCK as 💾 Copias y respaldos
 participant n_L as 🗄 Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_POL: 1. Se define cuánto y por qué se conserva
 n_A->>n_POL: F05 · asignar propósito y plazo
 end
 rect rgb(236,253,245)
 Note over n_A,n_C: 2. El orquestador ejecuta la eliminación
 n_A->>n_B: F01 · solicitud de eliminación 🔒
 n_B->>n_BLO: F06 · ¿hay bloqueo legal?
 n_B->>n_C: F02 · tarea por repositorio 🔒
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se deja evidencia, también de las copias
 n_C->>n_BCK: F07 · eliminar en copias
 n_B-->>n_L: F04 · decisión y correlación
 end
 rect rgb(245,243,255)
 Note over n_T,n_A: 4. La persona titular pide la eliminación
 n_T->>n_A: F08 · pedir la eliminación 🔒
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una eliminación

La persona titular pide la eliminación de sus datos y el responsable registra la fecha de recepción (F08). Si hay dudas razonables sobre quién pide, la solicitud queda pendiente hasta confirmar la identidad con información adicional. El responsable tiene registrado el propósito y el plazo de cada conjunto de datos, y no admite uno sin propósito ni un plazo mayor que el aprobado (F05); lo que vence se programa para eliminar. La solicitud llega al orquestador (F01), que consulta si hay un bloqueo legal (F06): con bloqueo, o sin respuesta de la consulta, no elimina.

Sin bloqueo, genera una tarea por sistema, acotada a los datos del titular, y cada sistema confirma el resultado (F02); mientras uno no confirme, la solicitud sigue pendiente. Las copias y los respaldos expiran en un plazo documentado y, si se restaura un respaldo, se reaplican las eliminaciones posteriores (F07). El responsable recibe el identificador, la decisión y un código de motivo (F03). Cada decisión deja un evento con ocho campos, sin credenciales, tokens ni datos del titular, solo una referencia seudónima (F04). Si el plazo de respuesta se acerca a su fin, se alerta; una prórroga se informa dentro del primer plazo.

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Definir"]
  direction TB
  sp1[" "]:::sep
  c1_1["Retención aprobada por propósito"]:::ctl
  c1_2["Identidad verificada del solicitante"]:::ctl
  c1_3["Plazo de respuesta al titular"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3
 end
 subgraph S2["2 · Decidir"]
  direction TB
  sp2[" "]:::sep
  c2_1["Bloqueo legal respetado"]:::ctl
  c2_2["Sin respuesta del bloqueo, no se elimina"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Eliminar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Alcance acotado al titular"]:::ctl
  c3_2["Confirmación de eliminación"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Copias"]
  direction TB
  sp4[" "]:::sep
  c4_1["Copias y respaldos con expiración documentada"]:::ctl
  c4_2["Eliminación reaplicada al restaurar"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 subgraph S5["5 · Evidencia"]
  direction TB
  sp5[" "]:::sep
  c5_1["Datos excluidos del registro"]:::ctl
  c5_2["Evidencia sin datos del titular"]:::ctl
  c5_3["Campos del evento de eliminación"]:::ctl
  c5_4["Respuesta mínima al origen"]:::ctl
  sp5 ~~~ c5_1 ~~~ c5_2 ~~~ c5_3 ~~~ c5_4
 end
 S1 --> S2 --> S3 --> S4 --> S5
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S5 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c5_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v11" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Se elimina un dato bajo bloqueo legal"]:::amen
  g1_2["Los datos persisten más allá del propósito"]:::amen
  g1_3["Se declara eliminado lo que sigue en un sistema"]:::amen
  g1_4["Solicitud de eliminación de otra persona"]:::amen
  g1_5["La solicitud vence sin respuesta"]:::amen
  g1_6["Una consulta caída se lee como sin bloqueo"]:::amen
  g1_7["La tarea alcanza datos de otras personas"]:::amen
  g1_8["Los respaldos conservan los datos"]:::amen
  g1_9["Una restauración devuelve lo eliminado"]:::amen
  g1_10["La respuesta revela por qué se negó la solicitud"]:::amen
  g1_11["No se puede demostrar qué decisión se tomó"]:::amen
  g1_12["La evidencia conserva los datos eliminados"]:::amen
  g1_13["El registro guarda credenciales o tokens"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-88, SP 800-122, el RGPD y la hoja de registros de OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SI-12"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SI-12(3)"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · PT-3"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · MP-6"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · MP-6(1)"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · AU-3(3)"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Definir** — _¿Qué propósito, qué plazo y quién lo pide?_<br>Si falla: datos sin propósito ni plazo.
- **2 · Decidir** — _¿Hay un bloqueo legal?_<br>Si falla: se destruye lo que había que conservar.
- **3 · Eliminar** — _¿Dónde y hasta dónde?_<br>Si falla: se borra de más o de menos.
- **4 · Copias** — _¿Y los respaldos?_<br>Si falla: los datos resucitan.
- **5 · Evidencia** — _¿Qué queda de la eliminación?_<br>Si falla: la prueba conserva lo eliminado.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Definir | Retención aprobada por propósito | [Validacion.md#v02](Validacion.md#v02) |
|  | Identidad verificada del solicitante | [Validacion.md#v05](Validacion.md#v05) |
|  | Plazo de respuesta al titular | [Validacion.md#v06](Validacion.md#v06) |
| 2 · Decidir | Bloqueo legal respetado | [Validacion.md#v01](Validacion.md#v01) |
|  | Sin respuesta del bloqueo, no se elimina | [Validacion.md#v07](Validacion.md#v07) |
| 3 · Eliminar | Alcance acotado al titular | [Validacion.md#v08](Validacion.md#v08) |
|  | Confirmación de eliminación | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Copias | Copias y respaldos con expiración documentada | [Validacion.md#v09](Validacion.md#v09) |
|  | Eliminación reaplicada al restaurar | [Validacion.md#v10](Validacion.md#v10) |
| 5 · Evidencia | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
|  | Evidencia sin datos del titular | [Validacion.md#v13](Validacion.md#v13) |
|  | Campos del evento de eliminación | [Validacion.md#v12](Validacion.md#v12) |
|  | Respuesta mínima al origen | [Validacion.md#v11](Validacion.md#v11) |

**Riesgos cubiertos:** [Se elimina un dato bajo bloqueo legal](Validacion.md#v01) · [Los datos persisten más allá del propósito](Validacion.md#v02) · [Se declara eliminado lo que sigue en un sistema](Validacion.md#v03) · [Solicitud de eliminación de otra persona](Validacion.md#v05) · [La solicitud vence sin respuesta](Validacion.md#v06) · [Una consulta caída se lee como sin bloqueo](Validacion.md#v07) · [La tarea alcanza datos de otras personas](Validacion.md#v08) · [Los respaldos conservan los datos](Validacion.md#v09) · [Una restauración devuelve lo eliminado](Validacion.md#v10) · [La respuesta revela por qué se negó la solicitud](Validacion.md#v11) · [No se puede demostrar qué decisión se tomó](Validacion.md#v12) · [La evidencia conserva los datos eliminados](Validacion.md#v13) · [El registro guarda credenciales o tokens](Validacion.md#v04)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-88, SP 800-122, el RGPD y la hoja de registros de OWASP con su texto):** [NIST SP 800-53 Rev.5 · SI-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-12(3)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PT-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · MP-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · MP-6(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3(3)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F08 | S · Suplantación | Alguien pide la eliminación de los datos de otra persona | Verificar la identidad con información adicional cuando hay dudas razonables | Identidad verificada del solicitante | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F08 | D · Denegación de servicio | La solicitud queda sin respuesta y vence el plazo legal | Fecha de recepción, alerta de plazo y prórroga informada al titular | Plazo de respuesta al titular | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F05 | T · Manipulación | Se asigna a un conjunto de datos un plazo sin propósito o mayor que el aprobado | Propósito obligatorio y plazo dentro del máximo aprobado para ese propósito | Retención aprobada por propósito | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Se elimina un dato bajo bloqueo legal | Respetar el bloqueo legal | Bloqueo legal respetado | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F06 | T · Manipulación | La consulta del bloqueo falla y se trata como si no hubiera bloqueo | Sin respuesta de la consulta, no se elimina | Sin respuesta del bloqueo, no se elimina | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F02 | R · Repudio | Se declara eliminado lo que sigue en un sistema | Confirmación de eliminación por sistema | Confirmación de eliminación | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | I · Divulgación de información | Los datos persisten más allá del propósito | Retención por propósito aprobada | Retención aprobada por propósito | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | La tarea alcanza datos de otras personas o de otro propósito | La tarea se acota al titular y al propósito | Alcance acotado al titular | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F07 | I · Divulgación de información | Los datos siguen en copias y respaldos mucho después de la eliminación | Expiración documentada de copias y respaldos | Copias y respaldos con expiración documentada | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F07 | T · Manipulación | Una restauración devuelve datos que ya se habían eliminado | Reaplicar el registro de eliminaciones al restaurar | Eliminación reaplicada al restaurar | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué se negó la solicitud | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al origen | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión, con la operación y el objeto | Campos del evento de eliminación | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | La evidencia de la eliminación conserva los datos que se eliminaron | Evidencia con una referencia seudónima, sin el dato eliminado | Evidencia sin datos del titular | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Etiquetas STRIDE.** En F08, quien pide por otra persona es suplantación, y la solicitud que vence sin respuesta es denegación del derecho del titular. La fila de F05 es manipulación del plazo o del propósito. En F01, el bloqueo ignorado es manipulación. En F06, la consulta caída que se lee como «sin bloqueo» es manipulación del resultado. En F02, declarar eliminado lo que no lo está es repudio, los datos que persisten son divulgación y la tarea que borra de más es manipulación. En F07, los respaldos que conservan los datos son divulgación y la restauración que los devuelve es manipulación. F03 es divulgación del detalle. En F04, la decisión que no se puede demostrar es repudio y las credenciales o los datos eliminados en el registro son divulgación.

**Filas reasignadas y nuevas.** La fila de la solicitud de otra persona citaba «Retención aprobada por propósito» (V02), que no la sostiene: ahora cita «Identidad verificada del solicitante» (V05). La de F03 y la primera de F04 citaban «Datos excluidos del registro» (V04) para una respuesta con detalle y para la falta de evidencia de la decisión: ahora citan «Respuesta mínima al origen» (V11) y «Campos del evento de eliminación» (V12); V04 conserva las credenciales y los tokens. La solicitud de otra persona tenía una fila en F01 y otra en F08 con el mismo parámetro y caso (V05); se conserva la de F08, porque el titular entra por ahí, y se retira la de F01. Se conservan las filas de F01 (V01), F02 (V03, V02) y F04 (V04). Son nuevas las demás filas y el flujo F08 con la zona del titular.

### Flujos sin análisis STRIDE

Ninguno: todos los flujos cruzan un límite de confianza o tocan identidad, secretos, claves o datos sensibles, y tienen filas STRIDE (ADR-003 y ADR-010).

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Titular de los datos → Responsable de datos | Solicitud del titular | titular_ref, alcance, medio, fecha | 🔒 confidencial | El responsable confirma la identidad si hay dudas razonables y registra la fecha de recepción para controlar el plazo |
| F05 | Responsable de datos → Política de retención | Registro de política | dataset, propósito, plazo | 🔒 interno | Sin propósito no se conserva; el plazo no supera el aprobado para el propósito |
| F01 | Responsable de datos → Orquestador de retención | Solicitud autorizada | request_id, subject_ref, purpose, legal_hold | 🔒 confidencial | El responsable verifica identidad cuando aplica, base legal, retención y bloqueos legales. |
| F06 | Orquestador de retención → Bloqueo legal | Consulta de bloqueo | dataset, caso | 🔒 interno | Con bloqueo no se elimina; si la consulta no responde, tampoco |
| F02 | Orquestador de retención → Sistemas y registro de evidencia | Tarea de eliminación por repositorio | dataset_id, subject_ref, action, request_id | 🔒 confidencial | Cada sistema confirma alcance y resultado; los respaldos siguen su política de expiración. |
| F07 | Sistemas y registro de evidencia → Copias y respaldos | Orden de borrado | dataset, respaldo | 🔒 interno | Las copias también cumplen la retención y una restauración no devuelve lo eliminado |
| F03 | Orquestador de retención → Responsable de datos | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Orquestador de retención → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, operation, object_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"dataset_id": "ds-support", "subject_ref": "synthetic-subject-01", "action": "delete", "request_id": "REQ-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Bloqueo legal respetado | `respetar` | Orquestador de retención | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · MP-6(1): revisar y aprobar los medios que se sanean para garantizar el cumplimiento de las políticas de retención de registros, y rastrear, documentar y verificar las acciones. Cobertura parcial: no trata de bloqueos legales (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12: gestionar y retener la información conforme a las leyes, políticas y requisitos operativos. Cobertura parcial: no menciona bloqueos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-122](https://csrc.nist.gov/pubs/sp/800/122/final) · nota 7: la eliminación de información personal se hace según los calendarios de retención aprobados y según los bloqueos por litigio de la agencia (contrastada con el texto de la publicación, leído el 2026-12-26 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [Reglamento (UE) 2016/679 (RGPD)](https://eur-lex.europa.eu/eli/reg/2016/679/oj) · Artículo 17, apartado 3, letras b y e: el derecho de supresión no se aplica cuando el tratamiento es necesario para cumplir una obligación legal o para formular, ejercer o defender reclamaciones (contrastada con el texto en español del Diario Oficial L 119 de 4.5.2016, leído el 2026-12-26 en la copia que publica boe.es; EUR-Lex no devolvió un texto legible desde el entorno; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Retención aprobada por propósito | `por propósito` | Política de retención | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12: gestionar y retener la información conforme a las leyes y los requisitos operativos; la guía incluye todo el ciclo de vida de la información. Cobertura parcial: no habla de propósitos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PT-3: identificar y documentar los propósitos del tratamiento de información personal y limitar el tratamiento a lo compatible con ellos. Cobertura parcial: no fija plazos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [Reglamento (UE) 2016/679 (RGPD)](https://eur-lex.europa.eu/eli/reg/2016/679/oj) · Artículo 5, apartado 1, letra e: los datos personales se mantienen de forma que se identifique a los interesados durante no más tiempo del necesario para los fines del tratamiento («limitación del plazo de conservación») (contrastada con el texto en español del Diario Oficial L 119 de 4.5.2016, leído el 2026-12-26 en la copia que publica boe.es; EUR-Lex no devolvió un texto legible desde el entorno; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Confirmación de eliminación | `requerida por sistema` | Sistemas y registro de evidencia | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · MP-6(1): revisar, aprobar, rastrear, documentar y verificar las acciones de saneamiento; la guía incluye verificar que fue efectivo antes de la disposición. Cobertura parcial: trata de medios, no de sistemas de aplicación (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12(3): usar técnicas para disponer, destruir o borrar la información tras el periodo de retención; la guía dice que se aplica a originales, copias y registros archivados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-88 Rev. 1](https://csrc.nist.gov/pubs/sp/800/88/r1/final) · apartados 4.7.3 y 4.8: verificar los resultados del saneamiento y completar un certificado de disposición de los medios. Cobertura parcial: trata de medios físicos y lógicos, no de bases de datos de aplicaciones (contrastada con el texto de la publicación, leído el 2026-12-26 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría. Cobertura parcial: dice qué contiene un registro, no qué excluir (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · los valores de identificación de sesión, los tokens de acceso y las contraseñas de autenticación no se registran directamente (contrastada con el texto de la hoja, leída el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Identidad verificada del solicitante | `verificar si hay dudas razonables` | Orquestador de retención | [Reglamento (UE) 2016/679 (RGPD)](https://eur-lex.europa.eu/eli/reg/2016/679/oj) · Artículo 12, apartado 6: cuando el responsable tiene dudas razonables sobre la identidad de quien cursa la solicitud de los artículos 15 a 21, puede solicitar la información adicional necesaria para confirmarla (contrastada con el texto en español del Diario Oficial L 119 de 4.5.2016, leído el 2026-12-26 en la copia que publica boe.es; EUR-Lex no devolvió un texto legible desde el entorno; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Plazo de respuesta al titular | `30 días, ampliable hasta 60 más (tope de las pruebas: 90 en total)` | Orquestador de retención | [Reglamento (UE) 2016/679 (RGPD)](https://eur-lex.europa.eu/eli/reg/2016/679/oj) · Artículo 12, apartado 3: el responsable informa al interesado de sus actuaciones en el plazo de un mes desde la recepción; el plazo se puede prorrogar otros dos meses si es necesario y se informa al interesado de la prórroga y de sus motivos dentro del primer mes (contrastada con el texto en español del Diario Oficial L 119 de 4.5.2016, leído el 2026-12-26 en la copia que publica boe.es; EUR-Lex no devolvió un texto legible desde el entorno; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Sin respuesta del bloqueo, no se elimina | `no eliminar` | Orquestador de retención | [Reglamento (UE) 2016/679 (RGPD)](https://eur-lex.europa.eu/eli/reg/2016/679/oj) · Artículo 17, apartado 3, letra e: el derecho de supresión no se aplica cuando el tratamiento es necesario para formular, ejercer o defender reclamaciones. Cobertura parcial: no dice qué hacer si no se puede saber si hay un bloqueo (contrastada con el texto en español del Diario Oficial L 119 de 4.5.2016, leído el 2026-12-26 en la copia que publica boe.es; EUR-Lex no devolvió un texto legible desde el entorno; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12: gestionar y retener la información conforme a las leyes y los requisitos operativos. Cobertura parcial: no trata de fallos de una consulta (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Alcance acotado al titular | `solo los datos del titular` | Sistemas y registro de evidencia | [Reglamento (UE) 2016/679 (RGPD)](https://eur-lex.europa.eu/eli/reg/2016/679/oj) · Artículo 17, apartado 1: el interesado tiene derecho a obtener la supresión de los datos personales que le conciernan. Cobertura parcial: no trata de cómo se acota la tarea en cada sistema (contrastada con el texto en español del Diario Oficial L 119 de 4.5.2016, leído el 2026-12-26 en la copia que publica boe.es; EUR-Lex no devolvió un texto legible desde el entorno; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12(3): disponer, destruir o borrar la información tras el periodo de retención; se aplica a originales, copias y registros archivados. Cobertura parcial: no trata de acotar el alcance (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Copias y respaldos con expiración documentada | `expiración documentada (tope de las pruebas: 90 días)` | Copias y respaldos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12(3): la guía dice que la eliminación de información se aplica a originales, copias y registros archivados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-88 Rev. 1](https://csrc.nist.gov/pubs/sp/800/88/r1/final) · apartado 2.6.3: si la clave de cifrado existe fuera del dispositivo, por ejemplo en una copia de respaldo o en custodia, se podría usar después para recuperar los datos; el borrado criptográfico solo conviene si se sabe que las claves están protegidas. Cobertura parcial: no fija plazos de expiración (contrastada con el texto de la publicación, leído el 2026-12-26 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [Reglamento (UE) 2016/679 (RGPD)](https://eur-lex.europa.eu/eli/reg/2016/679/oj) · Artículo 28, apartado 3, letra g: al terminar el servicio el encargado suprime o devuelve los datos personales y suprime las copias existentes, salvo que el Derecho de la Unión o de los Estados miembros exija conservarlos. Cobertura parcial: aplica a un encargado del tratamiento (contrastada con el texto en español del Diario Oficial L 119 de 4.5.2016, leído el 2026-12-26 en la copia que publica boe.es; EUR-Lex no devolvió un texto legible desde el entorno; fuente no registrada: ese enlace de eur-lex.europa.eu no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Eliminación reaplicada al restaurar | `reaplicar` | Copias y respaldos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12(3): disponer, destruir o borrar la información tras el periodo de retención, en originales, copias y registros archivados. Cobertura parcial: no trata de restauraciones (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Respuesta mínima al origen | `solo el código de motivo` | Orquestador de retención | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para corregir sin revelar información explotable, y mostrarlos solo a quien defina la organización. Cobertura parcial: trata de errores de sistemas y no de respuestas de un proceso de privacidad (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Campos del evento de eliminación | `ocho campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: el registro establece qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados. Cobertura parcial: no fija ocho campos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría con el contenido definido en AU-3 para los tipos de evento definidos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Evidencia sin datos del titular | `referencia seudónima` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12(3): la guía dice que la eliminación de información se aplica a originales, copias y registros archivados, incluidos los registros del sistema que pueden contener información personal (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3(3): limitar la información de identificación personal de los registros de auditoría a los elementos que identifica la evaluación de riesgos de privacidad (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V13 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-26; la página de csrc.nist.gov de SP 800-53 no se leyó. De NIST SP 800-88 Rev. 1 y SP 800-122 se leyó el PDF en nvlpubs.nist.gov (host no registrado en `sources.json`). Del RGPD se leyeron en español los artículos 5, 12, 17, 19, 25, 28, 30 y 32 en la copia del Diario Oficial L 119 que publica boe.es; EUR-Lex devolvió una página vacía desde el entorno (host no registrado en `sources.json`), y las cláusulas lo dicen. De OWASP se leyó la hoja de registros (Logging) en cheatsheetseries.owasp.org (host registrado). Se contrastó con las tarjetas locales de OSA SP-013 y SP-019 (no hay un patrón de OSA equivalente). No se leyeron la guía del Comité Europeo de Protección de Datos sobre el derecho de supresión ni las leyes nacionales de desarrollo, que pueden fijar plazos y excepciones propios. Las citas dicen qué texto se leyó y qué no cubre.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Bloqueo legal respetado | El artículo 17.3, letras b y e, exceptúa la supresión cuando hay una obligación legal o una reclamación en curso; SP 800-122 (nota 7) habla de bloqueos por litigio en la eliminación, y MP-6(1) pide aprobar el saneamiento conforme a las políticas de retención. Qué es un bloqueo legal y quién lo fija lo define la organización con su asesoría legal |
| Retención aprobada por propósito | El artículo 5.1.e (limitación del plazo de conservación) y PT-3 (propósitos documentados) respaldan atar la retención al propósito. Los plazos de `config.yaml` (365 y 180 días) son del laboratorio: ninguna fuente leída los fija |
| Confirmación de eliminación | **Parcial.** MP-6(1) y SP 800-88 (apartados 4.7.3 y 4.8) piden verificar y documentar el saneamiento de medios, y SI-12(3) aplica la disposición a copias y registros archivados; confirmar por sistema de aplicación es la lectura del patrón |
| Datos excluidos del registro | **Parcial.** La hoja de registros de OWASP nombra los tokens de acceso, los identificadores de sesión y las contraseñas; AU-3 dice qué debe contener un registro y no qué excluir |
| Identidad verificada del solicitante | El artículo 12.6 permite pedir información adicional ante dudas razonables sobre la identidad. La norma dice «podrá»: el patrón lo convierte en una regla de procesamiento. Qué es una duda razonable y qué información se pide es decisión de la organización |
| Plazo de respuesta al titular | El artículo 12.3 fija un mes, prorrogable otros dos si es necesario y se informa al interesado dentro del primer mes. `config.yaml` lo expresa en 30 y 60 días; el cómputo exacto de «un mes» y los plazos de normas nacionales no se modelaron |
| Sin respuesta del bloqueo, no se elimina | **Hipótesis.** El artículo 17.3.e exceptúa las reclamaciones y SI-12 trata de gestionar la información según los requisitos; ninguna dice qué hacer si no se puede consultar el bloqueo. Es una regla de fallo cerrado del patrón |
| Alcance acotado al titular | **Hipótesis.** El artículo 17.1 habla de los datos que conciernen al interesado y SI-12(3) de la disposición de originales y copias; acotar la tarea de cada sistema al titular es diseño del patrón |
| Copias y respaldos con expiración documentada | **Hipótesis (valor).** SI-12(3) incluye copias y registros archivados; SP 800-88 (apartado 2.6.3) advierte que una clave fuera del dispositivo, por ejemplo en un respaldo, puede recuperar los datos; el artículo 28.3.g exige suprimir las copias a un encargado. Ninguna fija un plazo: los 90 días de las pruebas son del laboratorio |
| Eliminación reaplicada al restaurar | **Hipótesis.** SI-12(3) aplica la disposición a copias y archivos; ninguna fuente leída trata de restauraciones. Reaplicar el registro de eliminaciones es una decisión del patrón |
| Respuesta mínima al origen | **Hipótesis.** SI-11 pide mensajes de error sin información explotable; no trata de respuestas de un proceso de privacidad. El artículo 12.4 pide informar al titular de las razones de no actuar: eso se hace por otro canal y no contradice la respuesta mínima al responsable interno |
| Campos del evento de eliminación | **Hipótesis (valor).** AU-3 y AU-12 dicen qué debe contener un registro y que se genere; los ocho campos, con la operación y el objeto, son criterio del patrón |
| Evidencia sin datos del titular | **Parcial.** La guía de SI-12(3) incluye los registros del sistema que pueden contener información personal y AU-3(3) limita la información personal de los registros; una referencia seudónima es la forma del patrón |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Bloqueo legal respetado | `respetar` | un dato bajo bloqueo legal no se elimina y se informa el motivo | Se destruye evidencia exigida legalmente. | Mantener datos bloqueados por demasiado tiempo contradice la minimización. | V01 |
| Retención aprobada por propósito | `por propósito` | cada propósito tiene un plazo de retención aprobado y verificable; sin propósito no se conserva | Datos conservados sin motivo. | Plazos demasiado cortos eliminan datos aún necesarios. | V02 |
| Confirmación de eliminación | `requerida por sistema` | cada sistema confirma el resultado; los respaldos siguen su política de expiración documentada | Se declara eliminado lo que no lo está. | Confirmar por sistema aumenta la coordinación. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Identidad verificada del solicitante | `verificar si hay dudas razonables` | con dudas razonables sobre la identidad, la solicitud queda pendiente hasta confirmarla con información adicional | Se eliminan o se entregan datos de otra persona. | Exigir verificación en toda solicitud frena a los titulares legítimos y pide más datos personales de los necesarios. | V05 |
| Plazo de respuesta al titular | `30 días, ampliable hasta 60 más (tope de las pruebas: 90 en total)` | se registra la fecha de recepción, se alerta si vence el plazo y una prórroga se informa dentro del primer plazo | La solicitud vence sin respuesta y el responsable incumple el plazo. | Un plazo interno muy corto fuerza respuestas apresuradas sin verificar la eliminación. | V06 |
| Sin respuesta del bloqueo, no se elimina | `no eliminar` | si la consulta del bloqueo legal no responde, no se elimina y se reintenta | Una consulta caída se lee como «sin bloqueo» y se destruye evidencia que había que conservar. | Un bloqueo prolongado de la consulta retrasa eliminaciones y puede pasar el plazo de respuesta. | V07 |
| Alcance acotado al titular | `solo los datos del titular` | la tarea de cada sistema borra los datos del titular y del propósito, y no los de otras personas | Una tarea que borra el conjunto completo destruye datos de otras personas. | Un alcance muy fino deja fragmentos del titular en tablas relacionadas; se revisa por sistema. | V08 |
| Copias y respaldos con expiración documentada | `expiración documentada (tope de las pruebas: 90 días)` | los respaldos expiran en un plazo documentado y menor o igual al tope aprobado, y la solicitud informa ese plazo | Los datos siguen vivos en respaldos durante años después de la eliminación. | Un plazo muy corto de respaldos reduce la capacidad de recuperación ante un incidente. | V09 |
| Eliminación reaplicada al restaurar | `reaplicar` | al restaurar un respaldo se reaplica el registro de eliminaciones posteriores a su fecha | Una restauración devuelve datos que el titular pidió eliminar. | Reaplicar eliminaciones alarga la restauración y exige conservar el registro de eliminaciones, que es un dato en sí mismo. | V10 |
| Respuesta mínima al origen | `solo el código de motivo` | el responsable recibe el identificador, la decisión y un código de motivo; el detalle queda solo en el registro | La respuesta revela qué hay bajo bloqueo o qué sistemas guardan los datos. | Un mensaje demasiado genérico dificulta contestar al titular; el motivo para el titular (artículo 12, apartado 4) va por un canal propio. | V11 |
| Campos del evento de eliminación | `ocho campos` | cada decisión deja un evento con marca de tiempo, correlación, sujeto, decisión, motivo, versión de política, operación y objeto | Sin esos campos no se puede demostrar qué se eliminó, cuándo y por qué. | Más campos exigen más cuidado para no registrar datos del titular. | V12 |
| Evidencia sin datos del titular | `referencia seudónima` | la evidencia guarda una referencia seudónima y no el nombre, el correo ni el dato eliminado | La prueba de la eliminación conserva justo lo que se eliminó. | Una referencia seudónima exige una tabla de correspondencia protegida para atender una auditoría. | V13 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Orquestador de retención | [Parámetros del componente](config.yaml) | [Bloqueo legal respetado](Validacion.md#v01)<br>[Identidad verificada del solicitante](Validacion.md#v05)<br>[Plazo de respuesta al titular](Validacion.md#v06)<br>[Sin respuesta del bloqueo, no se elimina](Validacion.md#v07)<br>[Respuesta mínima al origen](Validacion.md#v11) |
| Política de retención | [Parámetros del componente](config.yaml) | [Retención aprobada por propósito](Validacion.md#v02) |
| Sistemas y registro de evidencia | [Parámetros del componente](config.yaml) | [Confirmación de eliminación](Validacion.md#v03)<br>[Alcance acotado al titular](Validacion.md#v08) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del evento de eliminación](Validacion.md#v12)<br>[Evidencia sin datos del titular](Validacion.md#v13) |
| Copias y respaldos | [Parámetros del componente](config.yaml) | [Copias y respaldos con expiración documentada](Validacion.md#v09)<br>[Eliminación reaplicada al restaurar](Validacion.md#v10) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_eliminacion_simulada.py`](pruebas/test_eliminacion_simulada.py) | Criterio de V01 a V13 contra un orquestador de retención simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), y contra variantes defectuosas de `config.yaml`. Los titulares, los sistemas, los respaldos, los bloqueos y los días son diccionarios y números en memoria con nombres y correos inventados; no hay sistema, respaldo, registro de bloqueos ni persona reales. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1
```

## Operación y escenarios de fallo

- Sistema sin confirmación: pendiente y escalamiento (V03); la solicitud no se declara completada.
- Respaldos: expiración documentada; se informa el plazo al titular (V09). Si se restaura un respaldo, se reaplican las eliminaciones (V10).
- Solicitud dudosa: verificación adicional de identidad (V05), proporcional y sin pedir más datos personales de los necesarios.
- Consulta de bloqueos caída: no se elimina y se reintenta (V07); si el plazo de respuesta corre, se informa una prórroga con sus motivos dentro del primer mes.
- Bloqueo legal levantado: la eliminación pendiente se retoma con una decisión nueva y se informa al titular.
- Plazo de respuesta por vencer: se alerta (V06); una prórroga solo es válida si se informa dentro del primer plazo.
- Datos derivados en sistemas que el orquestador no conoce: se documentan como brecha; el patrón solo elimina donde hay una tarea.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; SP 800-88, SP 800-122 con su texto (leído en un host que no figura en `sources.json`); el RGPD con el texto en español del Diario Oficial (copia de boe.es, porque EUR-Lex no fue legible desde el entorno); la hoja de registros de OWASP con su texto. OSA se leyó en tarjetas locales y no tiene un patrón equivalente. OWASP API Security no aplica a este patrón, que no es una API.
- **Aplicabilidad:** el RGPD aplica a quien trata datos de personas en la Unión Europea; SP 800-53, SP 800-88 y SP 800-122 son publicaciones de NIST para sistemas federales de Estados Unidos y fuera de ellos son referencia y no requisito. Una organización sujeta a otra normativa aplica sus propios plazos y excepciones.
- **Valores:** los plazos por propósito (365 y 180 días), los 90 días de expiración de respaldos, los 30 y 60 días de respuesta (que traducen «un mes» y «dos meses») y todos los valores de `config.yaml` son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo y no toca ningún sistema, respaldo ni persona reales.
- **Derecho de supresión no absoluto:** el artículo 17.3 enumera excepciones (libertad de expresión, obligación legal, salud pública, archivo e investigación, reclamaciones) y el patrón solo modela el bloqueo legal; las demás las decide la organización con su asesoría legal.
- **Información al titular y a los destinatarios:** el artículo 12.4 pide informar al titular de las razones de no actuar y el artículo 19 comunicar la supresión a los destinatarios; el patrón no modela ninguno de los dos y se registran como dependencia.
- **Respaldos y borrado criptográfico:** la eliminación en respaldos se resuelve por expiración; destruir la clave que los cifra (SP 800-88, apartado 2.6) es una alternativa que depende de conocer todas las copias de la clave, y ningún caso la prueba.
- **Dependencias:** el inventario de datos y su clasificación (capacidad «Clasificación de Información»), la identidad del solicitante (dominio 04), la gestión de claves, el registro de bloqueos legales y la gestión de respaldos son de otros patrones y dominios, y solo se registran.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.
- **OSA:** SP-013 y SP-019 se leyeron; ver «Estándares y fundamentos técnicos».
- **Uso del OWASP Cheat Sheet Series como fuente:** decisión abierta del programa ([ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md)). Solo lo usa «Datos excluidos del registro»; sin su aprobación queda apoyado solo en AU-3, que no cubre la exclusión.
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Inventariar los conjuntos de datos personales con su propósito, su plazo y su base legal.
2. Aprobar el plazo máximo de cada propósito y rechazar el alta de datos sin propósito.
3. Definir el procedimiento de verificación de identidad y el control del plazo de respuesta.
4. Conectar el registro de bloqueos legales y fijar que, sin respuesta, no se elimina.
5. Acotar la tarea de cada sistema al titular y exigir la confirmación por sistema.
6. Documentar la expiración de los respaldos y reaplicar las eliminaciones al restaurar.
7. Guardar evidencia con referencia seudónima y ocho campos, sin credenciales, tokens ni datos eliminados.
8. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-12 con SI-12(3), PT-3, MP-6 con MP-6(1), AU-3 con AU-3(3), AU-12 y SI-11. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-26; la página de csrc.nist.gov no se leyó. PT-2 (autoridad para tratar información personal), que citaba el patrón, se leyó y se retiró de los parámetros: trata de documentar la autoridad para tratar datos y no del plazo.
- [NIST SP 800-88 Rev. 1](https://csrc.nist.gov/pubs/sp/800/88/r1/final): se leyó el PDF en nvlpubs.nist.gov (host no registrado en `sources.json`): los apartados 2.6 (borrado criptográfico), 4.7.3 (verificación) y 4.8 (documentación).
- [NIST SP 800-122](https://csrc.nist.gov/pubs/sp/800/122/final): se leyó el PDF en nvlpubs.nist.gov (host no registrado): la nota 7 sobre eliminar según los calendarios de retención y los bloqueos por litigio, y el apartado 4.2.1.
- [Reglamento (UE) 2016/679](https://eur-lex.europa.eu/eli/reg/2016/679/oj): se leyó el texto en español del Diario Oficial L 119 de 4.5.2016 en la copia que publica boe.es, porque EUR-Lex no devolvió un texto legible desde el entorno (fuente no registrada en `sources.json`): los artículos 5.1.e, 12.3, 12.4, 12.6, 17.1, 17.3, 19 y 28.3.g.
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): se leyó el texto completo el 2026-12-26 (host registrado), la parte de datos que no se registran directamente.
- [OSA SP-013 Data Security Pattern](../../../../osa/patterns/sp-013.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-013/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)) y [OSA SP-019 Secure Ad-Hoc File Exchange Pattern](../../../../osa/patterns/sp-019.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-019/), misma licencia): se leyeron las tarjetas locales. No hay un patrón de OSA equivalente. SP-013 trae T-DS-004 (eliminación inadecuada de medios que lleva a una fuga; MP-06, MP-04, SC-04) y T-DS-009 (incumplimiento normativo por un manejo inadecuado de los datos; PL-05, RA-01, SI-12, MP-03), que este patrón cubre en parte con SI-12 y MP-6. SP-019 trae T-FX-008 (persistencia de datos más allá del periodo de retención; AC-02, CP-09, MA-02), cercana a V09. Estas tarjetas no traen SI-12(3), PT-3 ni AU-3(3).
- Los demás valores (plazos por propósito, 90 días de respaldos, 30 y 60 días de respuesta y los ocho campos del evento) son criterio de ingeniería o hipótesis de laboratorio (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
