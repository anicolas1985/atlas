# Comité de crisis y comunicaciones alternativas

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Un comité con criterios de activación y autoridad toma las decisiones de crisis y comunica por canales alternativos y mensajes autorizados.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-27, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Criterios de activación, autoridad designada con suplentes, canal alterno fuera de banda e independiente de la infraestructura afectada, autenticación de los miembros en ese canal, autorización del mensaje externo, revisión legal, versión aprobada del mensaje, grupos de destinatarios autorizados y registro de las decisiones |
| Fuera de alcance | Respuesta técnica al incidente |
| Fuera de alcance ampliado (versión 0.2) | La continuidad del negocio y la recuperación que el comité activa (dominio 13); el canal alterno real, su red y sus cuentas (dominios 06 y 04); los autenticadores de los miembros (dominio 04); los criterios reales de activación y la designación de la autoridad, que fija la dirección (dominio 01); los ejercicios periódicos del comité y la capacitación (dominio 02); las notificaciones a reguladores y a afectados, que cubre el patrón Declaración y coordinación de incidente; el contenido de los mensajes y la gestión de medios |

## Aplicabilidad

**Úsalo cuando:** un incidente grave exige decisiones de negocio y comunicación externa con los canales habituales posiblemente afectados.

**No lo uses (o adáptalo) cuando:** la organización es muy pequeña y las decisiones las toma una sola persona.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un ataque inutiliza el correo corporativo. El comité intenta coordinarse por el mismo correo, no puede, y cada área comunica por su cuenta: un mensaje a clientes contradice el de otra área, y un portavoz declara un dato que Legal no había validado.

**La idea.** El comité se activa con criterios aprobados y decide quien tiene autoridad designada o su suplente. Coordina por un canal alterno fuera de banda al que solo entran miembros autenticados. Todo mensaje externo lo autoriza la función responsable, lo revisa el área legal, sale en su versión aprobada y solo a los grupos autorizados, y queda registrado quién lo aprobó.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se activa el comité**

El coordinador informa la situación, el comité se activa con criterios aprobados y decide quien tiene autoridad designada o su suplente.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORI["Coordinación del incidente<br/>&nbsp;"]
  A["👤 Coordinador de incidente<br/>informa la situación"]
 end
 subgraph COM["Comité de crisis<br/>&nbsp;"]
  B["🛡️ Comité de crisis<br/>activación y roles"]
  ROL[("📋 Autoridad y suplentes designados")]
 end
 A -->|"F01 · informe de situación"| B
 B -->|"F07 · verificar autoridad y suplentes"| ROL
 B -->|"F03 · resultado"| A
 style ORI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style COM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Coordinador de incidente → Comité de crisis | Informe de situación controlado | crisis_id, incident_ref, impact, decision_needed | 🔒 interno | El comité verifica los criterios de activación, los roles y la autoridad; Legal valida el mensaje. |
| F07 | Comité de crisis → Autoridad y suplentes designados | Verificación de autoridad | decision_ref, actor_ref, role | 🔒 interno | Solo decide quien tiene autoridad designada o su suplente. |
| F03 | Comité de crisis → Coordinador de incidente | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se valida el mensaje**

Un solo mensaje aprobado y revisado por el área legal, por un canal que no depende de lo comprometido y al que entran solo los miembros autenticados.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph COM["Comité de crisis<br/>&nbsp;"]
  B["🛡️ Comité de crisis<br/>activación y roles"]
  MSG[/"📝 Mensaje validado"/]
  CAN{{"📡 Canal alterno fuera de banda"}}
 end
 subgraph LEG["Revisión legal<br/>&nbsp;"]
  LGL["⚖ Área legal<br/>revisa el mensaje"]
 end
 B -->|"F05 · redactar y validar mensaje"| MSG
 MSG -->|"F08 · revisión legal"| LGL
 B -->|"F06 · usar canal alterno"| CAN
 style COM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style LEG fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Comité de crisis → Mensaje validado | Aprobación | message_ref, version, content_hash, approver | 🔒 interno | Nada sale sin aprobación; lo que sale es la versión aprobada. |
| F08 | Mensaje validado → Área legal | Revisión del área legal | message_ref, version, legal_decision | 🔒 interno | El área legal aprueba o rechaza antes de la salida; sin revisión no sale. |
| F06 | Comité de crisis → Canal alterno fuera de banda | Selección de canal | channel, member_ref, recipients | 🔒 interno | El canal no depende de la infraestructura afectada y solo entran los miembros autenticados. |

**3. Se comunica y se registra**

Solo reciben información los grupos autorizados para ese mensaje; cada comunicación queda registrada.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph COM["Comité de crisis<br/>&nbsp;"]
  B["🛡️ Comité de crisis<br/>activación y roles"]
 end
 subgraph PAR["Partes interesadas<br/>&nbsp;"]
  C["📣 Partes interesadas autorizadas"]
 end
 subgraph OPS["Evidencia protegida<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · comunicaciones y decisiones"| C
 B -.->|"F04 · decisión y correlación"| L
 style COM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style PAR fill:#f5f5f4,stroke:#78716c,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Comité de crisis → Partes interesadas autorizadas | Comunicaciones y decisiones | crisis_id, decision, message_ref, recipient_group | 🔒 interno | El canal confirma destinatarios y recepción; se registra la versión del mensaje. |
| F04 | Comité de crisis → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟫 Terceros · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F08 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Coordinador de incidente<br/>informa la situación
 participant n_B as 🛡️ Comité de crisis<br/>activación y roles
 participant n_ROL as 📋 Autoridad y suplentes designados
 participant n_MSG as 📝 Mensaje validado
 participant n_CAN as 📡 Canal alterno fuera de banda
 participant n_LGL as ⚖ Área legal<br/>revisa el mensaje
 participant n_C as 📣 Partes interesadas autorizadas
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_ROL: 1. Se activa el comité
 n_A->>n_B: F01 · informe de situación
 n_B->>n_ROL: F07 · verificar autoridad y suplentes
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_LGL: 2. Se valida el mensaje
 n_B->>n_MSG: F05 · redactar y validar mensaje
 n_MSG->>n_LGL: F08 · revisión legal
 n_B->>n_CAN: F06 · usar canal alterno
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se comunica y se registra
 n_B->>n_C: F02 · comunicaciones y decisiones
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una crisis

El coordinador informa la situación al comité (F01) y el comité verifica que se cumplan los criterios aprobados antes de activarse. Cada decisión la toma quien tiene autoridad designada o su suplente si el titular no está (F07). Si el canal primario falló, el comité coordina por un canal alterno que no corre sobre la infraestructura declarada comprometida y al que entran solo los miembros que prueban su identidad (F06). El texto del mensaje externo se aprueba y queda identificado por su resumen (F05), el área legal lo revisa antes de la salida (F08) y solo sale esa versión, autorizada por la función responsable, hacia los grupos de destinatarios definidos para ese mensaje (F02). El origen recibe solo la decisión y un código de motivo (F03), y el registro guarda cada decisión, el aprobador y la versión sin credenciales ni tokens (F04).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Activar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Activación por criterios aprobados"]:::ctl
  c1_2["Autoridad y suplentes designados"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Coordinar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Canal alternativo obligatorio"]:::ctl
  c2_2["Canal alterno independiente de la infraestructura afectada"]:::ctl
  c2_3["Miembros autenticados en el canal alterno"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3
 end
 subgraph S3["3 · Comunicar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Mensaje externo autorizado"]:::ctl
  c3_2["Revisión legal antes de comunicar"]:::ctl
  c3_3["Versión aprobada del mensaje"]:::ctl
  c3_4["Destinatarios por grupo autorizado"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3 ~~~ c3_4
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c3_4 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["El comité se activa sin criterio o sin autoridad"]:::amen
  g1_2["La falla del canal primario paraliza la coordinación"]:::amen
  g1_3["Decide quien no tiene autoridad designada, o nadie decide porque el titular no está"]:::amen
  g1_4["El texto cambia después de la aprobación"]:::amen
  g1_5["Nadie puede demostrar quién aprobó qué versión"]:::amen
  g1_6["El mensaje incumple una obligación legal o revela más de lo debido"]:::amen
  g1_7["Alguien se hace pasar por un miembro del comité en el canal alterno"]:::amen
  g1_8["El canal alterno comparte la infraestructura comprometida y el atacante lee la coordinación"]:::amen
  g1_9["Un mensaje externo revela información no validada"]:::amen
  g1_10["No se sabe quién autorizó un mensaje"]:::amen
  g1_11["Un mensaje llega a un grupo que no debía recibirlo"]:::amen
  g1_12["La respuesta revela por qué falló la validación"]:::amen
  g1_13["No se puede demostrar qué decisión se tomó y por qué"]:::amen
  g1_14["El registro guarda credenciales o tokens"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-61 Rev.3 con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AU-9"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AU-10"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CP-2"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · CP-8"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · IA-2"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · IR-4(3)"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · IR-6"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · IR-8"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · SC-8"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · SC-37"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Activar** — _¿Cuándo y quién?_<br>Si falla: crisis sin comité.
- **2 · Coordinar** — _¿Por qué canal?_<br>Si falla: coordinación imposible.
- **3 · Comunicar** — _¿Quién autoriza?_<br>Si falla: mensajes contradictorios.
- **4 · Registrar** — _¿Qué se decidió?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Activar | Activación por criterios aprobados | [Validacion.md#v01](Validacion.md#v01) |
|  | Autoridad y suplentes designados | [Validacion.md#v05](Validacion.md#v05) |
| 2 · Coordinar | Canal alternativo obligatorio | [Validacion.md#v02](Validacion.md#v02) |
|  | Canal alterno independiente de la infraestructura afectada | [Validacion.md#v06](Validacion.md#v06) |
|  | Miembros autenticados en el canal alterno | [Validacion.md#v07](Validacion.md#v07) |
| 3 · Comunicar | Mensaje externo autorizado | [Validacion.md#v03](Validacion.md#v03) |
|  | Revisión legal antes de comunicar | [Validacion.md#v08](Validacion.md#v08) |
|  | Versión aprobada del mensaje | [Validacion.md#v10](Validacion.md#v10) |
|  | Destinatarios por grupo autorizado | [Validacion.md#v09](Validacion.md#v09) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [El comité se activa sin criterio o sin autoridad](Validacion.md#v01) · [La falla del canal primario paraliza la coordinación](Validacion.md#v02) · [Decide quien no tiene autoridad designada, o nadie decide porque el titular no está](Validacion.md#v05) · [El texto cambia después de la aprobación](Validacion.md#v10) · [Nadie puede demostrar quién aprobó qué versión](Validacion.md#v10) · [El mensaje incumple una obligación legal o revela más de lo debido](Validacion.md#v08) · [Alguien se hace pasar por un miembro del comité en el canal alterno](Validacion.md#v07) · [El canal alterno comparte la infraestructura comprometida y el atacante lee la coordinación](Validacion.md#v06) · [Un mensaje externo revela información no validada](Validacion.md#v03) · [No se sabe quién autorizó un mensaje](Validacion.md#v03) · [Un mensaje llega a un grupo que no debía recibirlo](Validacion.md#v09) · [La respuesta revela por qué falló la validación](Validacion.md#v04) · [No se puede demostrar qué decisión se tomó y por qué](Validacion.md#v04) · [El registro guarda credenciales o tokens](Validacion.md#v04)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-61 Rev.3 con su texto):** [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-4(3)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-37](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | El comité se activa sin criterio o sin autoridad | Criterios de activación aprobados | Activación por criterios aprobados | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | D · Denegación de servicio | La falla del canal primario paraliza la coordinación | Canal alternativo | Canal alternativo obligatorio | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | Decide quien no tiene autoridad designada, o nadie decide porque el titular no está | Autoridad designada con suplentes | Autoridad y suplentes designados | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F05 | T · Manipulación | El texto cambia después de la aprobación | Solo sale la versión aprobada, identificada por su resumen | Versión aprobada del mensaje | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F05 | R · Repudio | Nadie puede demostrar quién aprobó qué versión | Registro de la versión y del aprobador | Versión aprobada del mensaje | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F08 | I · Divulgación de información | El mensaje incumple una obligación legal o revela más de lo debido | Revisión legal antes de comunicar | Revisión legal antes de comunicar | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F06 | S · Suplantación | Alguien se hace pasar por un miembro del comité en el canal alterno | Miembros autenticados en el canal alterno | Miembros autenticados en el canal alterno | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F06 | I · Divulgación de información | El canal alterno comparte la infraestructura comprometida y el atacante lee la coordinación | Canal alterno fuera de banda | Canal alterno independiente de la infraestructura afectada | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F02 | I · Divulgación de información | Un mensaje externo revela información no validada | Mensajes autorizados antes de salir | Mensaje externo autorizado | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | R · Repudio | No se sabe quién autorizó un mensaje | Registro de la versión y de la autorización | Mensaje externo autorizado | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | I · Divulgación de información | Un mensaje llega a un grupo que no debía recibirlo | Grupos de destinatarios autorizados por mensaje | Destinatarios por grupo autorizado | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Etiquetas STRIDE.** Activar el comité sin criterio o sin autoridad (F01) y decidir sin autoridad designada (F07) son elevación de privilegios. La falla del canal primario que paraliza la coordinación (F01) es denegación de servicio. Cambiar el texto después de la aprobación (F05) es manipulación. Hacerse pasar por un miembro del comité en el canal alterno (F06) es suplantación. Un mensaje que revela información no validada (F02), que incumple una obligación legal (F08) o que llega a un grupo no autorizado (F02), un canal alterno sobre la infraestructura comprometida (F06), la respuesta con detalle (F03) y el registro con credenciales (F04) son divulgación. No saber quién aprobó qué versión (F05), quién autorizó un mensaje (F02) o qué se decidió (F04) son repudio.

**Qué es nuevo y qué se conservó.** Se conservaron los flujos F01 a F06, las siete filas STRIDE, los casos V01 a V04 con sus ids, los cuatro parámetros, las cuatro etapas por nombre, las tres vistas y los nombres de las zonas y los nodos. Los flujos F05 y F06, que no tenían análisis STRIDE ni razón, ahora lo tienen. Cambios de cita: «Activación por criterios aprobados» conserva IR-8 y reemplaza IR-4, que trata del manejo del incidente en general, por RS.MA-04 y RS.MA-01 de SP 800-61 Rev. 3; «Canal alternativo obligatorio» conserva CP-2 y CP-8 y agrega IR-4(3); «Mensaje externo autorizado» conserva IR-6 y agrega RS.CO-03 y RC.CO-04. Son nuevos los flujos F07 y F08, la zona «Revisión legal», los nodos «Autoridad y suplentes designados» y «Área legal», seis parámetros (V05 a V10) y sus filas.

Los ocho flujos tienen al menos una fila STRIDE; ninguno declara `sin_stride`.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Coordinador de incidente → Comité de crisis | Informe de situación controlado | crisis_id, incident_ref, impact, decision_needed | 🔒 interno | El comité verifica los criterios de activación, los roles y la autoridad; Legal valida el mensaje. |
| F07 | Comité de crisis → Autoridad y suplentes designados | Verificación de autoridad | decision_ref, actor_ref, role | 🔒 interno | Solo decide quien tiene autoridad designada o su suplente. |
| F05 | Comité de crisis → Mensaje validado | Aprobación | message_ref, version, content_hash, approver | 🔒 interno | Nada sale sin aprobación; lo que sale es la versión aprobada. |
| F08 | Mensaje validado → Área legal | Revisión del área legal | message_ref, version, legal_decision | 🔒 interno | El área legal aprueba o rechaza antes de la salida; sin revisión no sale. |
| F06 | Comité de crisis → Canal alterno fuera de banda | Selección de canal | channel, member_ref, recipients | 🔒 interno | El canal no depende de la infraestructura afectada y solo entran los miembros autenticados. |
| F02 | Comité de crisis → Partes interesadas autorizadas | Comunicaciones y decisiones | crisis_id, decision, message_ref, recipient_group | 🔒 interno | El canal confirma destinatarios y recepción; se registra la versión del mensaje. |
| F03 | Comité de crisis → Coordinador de incidente | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Comité de crisis → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"crisis_id": "C-01", "decision": "activate-plan", "message_ref": "M-01", "recipient_group": "clientes"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Activación por criterios aprobados | `aprobados` | Comité de crisis | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-8: el plan de respuesta a incidentes describe la estructura de la capacidad de respuesta, define los incidentes reportables, trata el intercambio de información y designa de forma explícita la responsabilidad de la respuesta (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MA-04 (N1): escalar suele significar aumentar recursos o plazos, y elevar suele significar involucrar a un nivel más alto de la dirección en la respuesta (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.MA-01 (R3): iniciar la ejecución de otros planes de ciberseguridad según haga falta, por ejemplo los de continuidad del negocio y recuperación ante desastres, para apoyar la respuesta (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Canal alternativo obligatorio | `requerido` | Comité de crisis | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-2: el plan de contingencia cubre los roles y responsabilidades de contingencia con personas asignadas y su información de contacto, y el mantenimiento de las funciones esenciales pese a una interrupción o compromiso; la guía menciona flujos de información alternos y modos reservados para cuando los sistemas están bajo ataque (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-8: establecer servicios de telecomunicaciones alternos que permitan reanudar las funciones esenciales cuando fallan los primarios; la guía dice que reflejan los requisitos de continuidad del plan de contingencia (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4(3): identificar las clases de incidentes y las acciones que aseguran la continuidad de las funciones de la misión, como la degradación ordenada, el apagado o el modo manual (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Mensaje externo autorizado | `autorizado` | Comité de crisis | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-6: exigir que el personal reporte los incidentes sospechosos a la capacidad de respuesta dentro de un plazo definido y reportar la información a las partes definidas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.CO-03 (R4): establecer y seguir procedimientos de comunicación con los medios para la respuesta a incidentes, acordes con las políticas de la organización sobre la interacción con los medios y la divulgación de información (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RC.CO-04: las actualizaciones públicas sobre la recuperación se comparten con métodos y mensajes aprobados (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría y las herramientas de registro contra el acceso, la modificación y el borrado no autorizados, y alertar si se detectan (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.AN-06 (R1 y N2): proteger la confidencialidad y la integridad de los registros de la respuesta y dejar el acceso solo a personal autorizado, porque pueden contener información sensible (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Autoridad y suplentes designados | `autoridad designada con suplentes` | Comité de crisis | [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · GV.RR-02 (R1 y R2): documentar en las políticas todos los roles y responsabilidades de la respuesta a incidentes y designar a las personas o partes la autoridad necesaria para cumplirlos (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · §2.2: la dirección supervisa la respuesta y puede tener autoridad de decisión sobre acciones de alto impacto, como apagar o reconstruir servicios críticos (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-2: el plan de contingencia cubre los roles y responsabilidades de contingencia con las personas asignadas y su información de contacto (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Canal alterno independiente de la infraestructura afectada | `fuera de banda` | Comité de crisis | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-37: usar canales fuera de banda para entregar o transmitir elementos definidos a destinatarios definidos; la guía dice que un compromiso de los canales habituales no afecta a los canales fuera de banda (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-8: establecer servicios de telecomunicaciones alternos que permitan reanudar las funciones esenciales cuando fallan los primarios; la guía dice que reflejan los requisitos de continuidad del plan de contingencia (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Miembros autenticados en el canal alterno | `miembros autenticados` | Comité de crisis | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-2: identificar y autenticar de forma única a los usuarios de la organización y asociar esa identificación con los procesos que actúan en su nombre (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-8: proteger la confidencialidad y la integridad de la información transmitida; la guía dice que las rutas de comunicación sin protección están expuestas a la interceptación y la modificación (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Revisión legal antes de comunicar | `obligatoria` | Comité de crisis | [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.CO-02 (R3 y R5): hacer las notificaciones conforme a las leyes y reglamentos vigentes, y avisar a las fuerzas del orden y a los organismos reguladores según los criterios del plan y con aprobación de la dirección, por medio de personas designadas (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · §2.2 (Legal): los responsables de la respuesta pueden pedir orientación al área legal si un incidente puede tener consecuencias legales (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-8: la guía dice que, en incidentes con datos personales (brechas), hay que incluir un proceso para decidir si corresponde avisar a los organismos de supervisión o a los afectados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Destinatarios por grupo autorizado | `grupos autorizados por mensaje` | Comité de crisis | [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.CO-03 (R1): compartir información con las partes interesadas de forma segura y acorde con los planes de respuesta y con los acuerdos de intercambio de información, incluidos los contratos con proveedores (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RC.CO-03 (R4): coordinar la comunicación de crisis entre la organización y sus proveedores críticos (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-8: el plan de respuesta a incidentes designa de forma explícita la responsabilidad de la respuesta y trata el intercambio de información de incidentes (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Versión aprobada del mensaje | `versión aprobada con aprobador` | Comité de crisis | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-10: dar evidencia irrefutable de que una persona o un proceso realizó una acción definida; la guía menciona las firmas digitales como técnica (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.CO-02 (R2): seguir los procedimientos de coordinación establecidos, que incluyen qué se reporta a quién y cuándo, por ejemplo la notificación inicial y las actualizaciones periódicas (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

El catálogo OSCAL 5.2.0 (copia local) se leyó el 2026-12-27 para AU-3, AU-9, AU-10, CP-2, CP-8, IA-2, IR-4(3), IR-6, IR-8, SC-8 y SC-37. Se extrajo el texto del PDF de NIST SP 800-61 Rev. 3 (abril de 2025) y se leyeron los pasajes citados; las descripciones de las subcategorías de CSF 2.0 (GV.RR-02, RS.MA, RS.CO, RC.CO, RS.AN-06) se tomaron de la tabla de ese documento y no de la publicación de CSF 2.0. No se leyeron ISO 22320 (de pago), NIST SP 800-34 (el PDF descargado estaba protegido y no se pudo extraer el texto), ENISA ni CISA. Convención de lectura: SP 800-61 Rev. 3 enuncia recomendaciones («should») y aquí «conviene» o «debería» recogen «should»; los controles de SP 800-53 usan el imperativo.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Activación por criterios aprobados | IR-8 pide un plan que defina los incidentes reportables, describa la estructura de la capacidad y designe la responsabilidad; RS.MA-04 de SP 800-61 Rev. 3 distingue escalar (más recursos o plazos) de elevar (involucrar a un nivel más alto de la dirección) y RS.MA-01 pide iniciar otros planes, como continuidad y recuperación. **Parcial:** ninguna define criterios de activación de un comité de crisis; los criterios son del patrón |
| Canal alternativo obligatorio | CP-2 (con su guía sobre flujos de información alternos y modos para cuando los sistemas están bajo ataque), CP-8 (telecomunicaciones alternas) e IR-4(3) (continuidad de las operaciones). **Parcial:** CP-8 trata de servicios de telecomunicaciones del sitio; un canal de coordinación alterno del comité es aplicación del patrón |
| Mensaje externo autorizado | IR-6 trata de reportar incidentes a las partes definidas; RS.CO-03 R4 pide procedimientos de comunicación con los medios acordes con las políticas de divulgación y RC.CO-04 pide métodos y mensajes aprobados para las actualizaciones públicas. **Parcial:** ninguna dice quién es la función responsable ni exige registrar la versión; es del patrón |
| Datos excluidos del registro | AU-3 dice qué contiene un registro, AU-9 pide protegerlo y RS.AN-06 pide proteger los registros de respuesta. **Parcial:** ninguna enumera las exclusiones |
| Autoridad y suplentes designados | GV.RR-02 R1 y R2 piden documentar los roles de la respuesta y designar la autoridad necesaria, §2.2 dice que la dirección puede decidir acciones de alto impacto y CP-2 pide personas asignadas con su contacto. **Parcial:** ninguna pide suplentes; es del patrón |
| Canal alterno independiente de la infraestructura afectada | SC-37 dice que un compromiso de los canales habituales no alcanza a los canales fuera de banda; CP-8 pide servicios de telecomunicaciones alternos. **Parcial:** SC-37 enumera elementos como autenticadores, claves y copias de respaldo, no la coordinación de una crisis; usarlo para eso es del patrón |
| Miembros autenticados en el canal alterno | IA-2 pide identificar y autenticar de forma única a los usuarios y SC-8 pide proteger la información transmitida. **Parcial:** ambas son generales; ninguna fija la autenticación de los miembros del comité en el canal alterno |
| Revisión legal antes de comunicar | RS.CO-02 R3 y R5 piden cumplir las leyes de notificación y avisar a las autoridades con los criterios del plan y la aprobación de la dirección; §2.2 prevé que los responsables pidan orientación al área legal; la guía de IR-8 pide un proceso para decidir si avisar a los organismos de supervisión o a los afectados. **Parcial:** ninguna exige que el área legal revise cada mensaje; es del patrón |
| Destinatarios por grupo autorizado | RS.CO-03 R1 pide compartir información de forma segura y acorde con los planes y los acuerdos de intercambio, y RC.CO-03 R4 pide coordinar la comunicación de crisis con los proveedores críticos; IR-8 trata el intercambio de información. **Parcial:** los grupos autorizados por mensaje son del patrón |
| Versión aprobada del mensaje | AU-10 pide evidencia irrefutable de que una persona o un proceso realizó una acción y menciona las firmas digitales; RS.CO-02 R2 pide seguir los procedimientos de coordinación sobre qué se reporta a quién y cuándo. **Parcial:** vincular un mensaje a una versión aprobada con su resumen es del patrón |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Activación por criterios aprobados | `aprobados` | el comité se activa con criterios definidos (impacto, alcance, duración) | Crisis sin respuesta coordinada, o comités activados sin necesidad. | Criterios muy bajos activan el comité de forma excesiva. **Parcial:** ninguna fuente leída define criterios de activación de un comité de crisis; IR-8 pide definir los incidentes reportables y RS.MA-04 distingue escalar de elevar. Los criterios son del patrón; ISO 22320 es de pago y no se leyó. | V01 |
| Canal alternativo obligatorio | `requerido` | existe un canal alternativo fuera del habitual, probado y conocido por el comité | La coordinación depende del sistema que falló. | Mantener un canal paralelo cuesta y requiere ensayo. **Parcial:** CP-8 trata de servicios de telecomunicaciones alternos para el sitio y CP-2 e IR-4(3) mencionan flujos de información alternos; que el comité de crisis tenga un canal de coordinación alterno es aplicación del patrón. | V02 |
| Mensaje externo autorizado | `autorizado` | todo mensaje externo lo autoriza la función responsable y se registra la versión | Mensajes contradictorios o no validados. | La autorización demora comunicaciones urgentes; se prepararán plantillas. **Parcial:** ninguna fuente leída dice quién es la función responsable ni exige registrar la versión del mensaje; IR-6 trata de reportar a las partes definidas y RS.CO-03 y RC.CO-04 piden procedimientos y mensajes aprobados. Quién autoriza lo define la organización. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. Ninguna fuente enumera las exclusiones. | V04 |
| Autoridad y suplentes designados | `autoridad designada con suplentes` | cada decisión de crisis la toma quien tiene autoridad designada, y hay un suplente si el titular no está | Decide quien no tiene autoridad, o nadie decide porque el titular no está. | Mantener suplentes y sus contactos al día cuesta. **Parcial:** ninguna fuente leída pide suplentes; GV.RR-02 pide designar la autoridad y CP-2 pide personas asignadas con su contacto. Exigir suplente es del patrón. | V05 |
| Canal alterno independiente de la infraestructura afectada | `fuera de banda` | el canal alterno no comparte infraestructura con lo que se sospecha comprometido | El atacante lee o corta la coordinación porque el canal alterno comparte la infraestructura comprometida. | Un canal totalmente separado puede ser menos cómodo y más caro, y se usa menos si no se ensaya. **Parcial:** SC-37 enumera elementos como autenticadores, claves y copias de respaldo, no la coordinación de una crisis; usar un canal fuera de banda para eso es aplicación del patrón. | V06 |
| Miembros autenticados en el canal alterno | `miembros autenticados` | solo entran al canal alterno los miembros del comité, identificados con un autenticador que no depende de la infraestructura afectada | Alguien se hace pasar por un miembro del comité y desinforma o lee la coordinación. | Un autenticador adicional retrasa la entrada de un miembro a la reunión; se compensa con autenticadores entregados antes de la crisis. **Parcial:** IA-2 y SC-8 son generales; ninguna fuente leída fija la autenticación de los miembros del comité en el canal alterno. | V07 |
| Revisión legal antes de comunicar | `obligatoria` | ningún mensaje externo sale sin la revisión del área legal, o del rol que la organización designe | Un mensaje incumple una obligación legal o compromete la posición de la organización. | La revisión demora el mensaje; se compensa con plantillas ya revisadas. **Parcial:** ninguna fuente leída exige que el área legal revise cada mensaje; RS.CO-02 pide cumplir las leyes y §2.2 prevé consultarla. Hacerlo obligatorio es del patrón. | V08 |
| Destinatarios por grupo autorizado | `grupos autorizados por mensaje` | cada mensaje se define para grupos de destinatarios autorizados; a otro grupo no sale | Información interna llega a un grupo que no debía recibirla. | Definir grupos por cada mensaje agrega trabajo previo; se compensa con grupos estándar por tipo de crisis. **Parcial:** las fuentes hablan de acuerdos de intercambio y de planes de respuesta; los grupos autorizados por mensaje son del patrón. | V09 |
| Versión aprobada del mensaje | `versión aprobada con aprobador` | lo que sale es la versión aprobada, y queda registrado qué versión y quién la aprobó | Sale un texto distinto del aprobado y nadie puede demostrar quién lo autorizó. | Cada corrección urgente exige una nueva aprobación; se compensa con aprobadores suplentes. **Parcial:** AU-10 trata de la irrefutabilidad de una acción y menciona las firmas digitales; vincular un mensaje a una versión aprobada con su resumen es del patrón. | V10 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Comité de crisis | [Parámetros del componente](config.yaml) | [Activación por criterios aprobados](Validacion.md#v01)<br>[Canal alternativo obligatorio](Validacion.md#v02)<br>[Mensaje externo autorizado](Validacion.md#v03)<br>[Autoridad y suplentes designados](Validacion.md#v05)<br>[Canal alterno independiente de la infraestructura afectada](Validacion.md#v06)<br>[Miembros autenticados en el canal alterno](Validacion.md#v07)<br>[Revisión legal antes de comunicar](Validacion.md#v08)<br>[Destinatarios por grupo autorizado](Validacion.md#v09)<br>[Versión aprobada del mensaje](Validacion.md#v10) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_comite_simulado.py`](pruebas/test_comite_simulado.py) | Criterio de V01 a V10 contra un comité de crisis simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), con criterios, miembros, canales, mensajes y destinatarios sintéticos en memoria, y contra variantes defectuosas de `config.yaml`. No hay canal, correo, mensajería ni persona reales: ninguna prueba envía un mensaje ni notifica a nadie. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1 y datos en memoria
```

## Operación y escenarios de fallo

- Comité incompleto: el suplente designado decide; si tampoco está, se escala a la dirección y queda registrado.
- Canal alterno comprometido: se pasa a otro canal fuera de banda y se revoca el ingreso de los autenticadores afectados.
- Información cambiante: versiones numeradas; una corrección es una versión nueva con su propia aprobación y su revisión legal.
- Presión externa: un solo portavoz, que solo envía la versión aprobada.
- Mensaje urgente: se usa una plantilla ya revisada; sin plantilla, el área legal revisa con prioridad.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y SP 800-61 Rev. 3 con su texto. OWASP no aplica: el patrón no es una API. ISO 22320 es de pago y no se contrastó; NIST SP 800-34, ENISA y CISA no se leyeron.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real. El simulador comprueba que `config.yaml` active las reglas del patrón, no que un comité real las cumpla. Quedan manuales los criterios reales de activación (V01), el canal alternativo real (V02), quién es la función responsable (V03), el registro real (V04), la designación real de la autoridad (V05), la independencia real del canal (V06), el autenticador real de cada miembro (V07), la revisión real del área legal (V08), los grupos reales y los acuerdos (V09) y el repositorio real de mensajes (V10).
- **No modelado:** los ejercicios periódicos del comité (CP-4 e IR-3 los tratan), la gestión de medios y de redes sociales, el comité de un incidente que involucra a los propios miembros y el cumplimiento de las obligaciones de notificación, que cubre otro patrón.
- **Dependencia con el dominio 13:** el plan de continuidad y recuperación que el comité activa. Solo se registra.
- **Dependencia con los dominios 04 y 06:** los autenticadores de los miembros y la red del canal alterno. Solo se registra.
- **Dependencia con el dominio 01:** los criterios y la designación de la autoridad que fija la dirección. Solo se registra.
- **Relación con otros patrones del dominio 12:** Declaración y coordinación de incidente decide cuándo hay un incidente y quién notifica a los reguladores; este patrón decide cuándo ese incidente pasa a ser una crisis.
- **Citas:** no tuvieron revisión independiente.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.

## Adopción

1. Aprobar los criterios de activación y designar la autoridad y los suplentes.
2. Definir el canal alterno fuera de banda y entregar los autenticadores a los miembros antes de la crisis.
3. Acordar con el área legal quién revisa los mensajes y preparar plantillas revisadas.
4. Definir los grupos de destinatarios por tipo de mensaje.
5. Ensayar con ejercicios.
6. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AU-3, AU-9, AU-10, CP-2, CP-8, IA-2, IR-4(3), IR-6, IR-8, SC-8 y SC-37. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-27; la página de csrc.nist.gov no se leyó.
- [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final): §2.2, GV.RR-02, RS.MA-01, RS.MA-04, RS.CO-02, RS.CO-03, RC.CO-03, RC.CO-04 y RS.AN-06. Se leyeron los pasajes citados del PDF el 2026-12-27.
- [OSA SP-036 Incident Response](../../../../osa/patterns/sp-036.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-036/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta local. Es el equivalente más cercano: trata de la respuesta a incidentes de punta a punta. Trae T-IR-010 (falla de comunicación durante una crisis que causa daño regulatorio o reputacional; IR-06, IR-07, PL-04, PM-14) y marca IR-06 e IR-08 como controles críticos. Coincide con este patrón en IR-6 e IR-8.
- Los demás valores (los suplentes, el canal fuera de banda para la coordinación, la autenticación de los miembros, la revisión legal obligatoria, los grupos por mensaje y la versión aprobada con su resumen) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
