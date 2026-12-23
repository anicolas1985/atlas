# ZTNA hacia aplicación privada

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Un usuario remoto accede solo a las aplicaciones que le fueron asignadas, tras validar identidad y postura, sin ver la red completa.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-23, controles NIST SP 800-53 contrastados con el catálogo OSCAL 5.2.0, NIST SP 800-207 contrastada con el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en `sources.json`) y tarjeta OSA SP-029 leída por un agente (ola 6, tanda 1); sin revisión humana ni revisión independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Autenticación con factor fuerte, postura del dispositivo, asignación por aplicación, túnel por aplicación y reevaluación de la sesión |
| Cobertura de la ola 6 | Además del alcance original: segundo factor, antigüedad máxima de la postura, denegar por defecto, duración máxima de la sesión, vigencia y un solo uso de la instrucción de enlace, túnel cifrado con ambos extremos autenticados, respuesta mínima, campos del evento, revocación efectiva y falla cerrada del broker |
| Fuera de alcance | Acceso administrativo privilegiado (otro patrón), VPN de sitio a sitio, la protección del propio motor y administrador de política (NIST SP 800-207, sección 5.1), el proveedor de identidad y la gestión de dispositivos |

## Aplicabilidad

**Úsalo cuando:** una VPN da acceso a toda la red interna a quien se conecta y no hay forma de limitarlo por aplicación.

**No lo uses (o adáptalo) cuando:** no hay aplicaciones privadas accesibles de forma remota.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un contratista conecta por VPN desde un portátil infectado. La VPN le asigna una dirección de la red interna y el malware explora toda la red: descubre servidores de archivos y bases de datos que el contratista nunca debió ver.

**La idea.** El broker autentica a la persona con factor fuerte, comprueba la postura del dispositivo y consulta qué aplicaciones tiene asignadas. Abre un túnel solo hacia esa aplicación; el resto de la red no existe para esa sesión. La sesión se reevalúa si cambia el riesgo.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se autentica la persona**

El usuario se autentica con MFA y el dispositivo reporta su postura; ninguna conexión entra a la red.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph USR["Usuario remoto<br/>&nbsp;"]
  A["👤 Usuario remoto<br/>usuario y dispositivo no confiables"]
  IDP["🔑 Proveedor de identidad<br/>MFA"]
 end
 A -.->|"F05 · autenticación con MFA 🔒"| IDP
 style USR fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Usuario remoto → Proveedor de identidad | Autenticación fuerte | identidad, MFA | 🔒 identidad | El proveedor de identidad exige al menos dos factores distintos; una contraseña sola no abre sesión. |

**2. El broker decide por aplicación**

Evalúa identidad, postura y política para esa aplicación y no da acceso a la red completa.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph USR["Usuario remoto<br/>&nbsp;"]
  A["👤 Usuario remoto<br/>usuario y dispositivo no confiables"]
  IDP["🔑 Proveedor de identidad<br/>MFA"]
 end
 subgraph ZT["Broker de acceso (ZTNA)<br/>&nbsp;"]
  B["🛡️ Broker de acceso<br/>identidad, postura, asignación"]
  POS[("📊 Postura del dispositivo")]
  POL{{"⚖️ Política por aplicación"}}
 end
 A -->|"F01 · solicitud de acceso"| B
 B -.->|"F06 · postura del dispositivo 🔒"| POS
 B -->|"F07 · evaluar acceso a la aplicación"| POL
 IDP -.->|"F09 · revocación de cuenta o dispositivo 🔒"| B
 B -->|"F03 · resultado"| A
 style USR fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style ZT fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#0891b2,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#0891b2,stroke-width:1.6px
 linkStyle 4 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Usuario remoto → Broker de acceso | HTTPS con factor fuerte y postura | subject, device_ref, requested_resource, auth_context | 🔒 interno | El broker valida autenticación, postura, asignación y ventana. |
| F06 | Broker de acceso → Postura del dispositivo | Atestación | device_id, postura | 🔒 identidad | Se descarta la postura vencida; el broker pide una medición nueva o reduce el acceso. |
| F07 | Broker de acceso → Política por aplicación | Evaluación de política | usuario, aplicación | 🔒 interno | Denegar por defecto |
| F09 | Proveedor de identidad → Broker de acceso | Evento de revocación por canal autenticado | subject_ref, device_ref, motivo, marca de tiempo | 🔒 identidad | El broker corta las sesiones y los túneles del sujeto o del dispositivo en el plazo máximo. |
| F03 | Broker de acceso → Usuario remoto | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Se enlaza con la aplicación privada**

El conector saliente abre un túnel hacia la aplicación pedida y solo hacia ella.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ZT["Broker de acceso (ZTNA)<br/>&nbsp;"]
  B["🛡️ Broker de acceso<br/>identidad, postura, asignación"]
 end
 subgraph PRI["Red privada<br/>&nbsp;"]
  CON["🔌 Conector saliente"]
  C[("⚙️ Aplicación privada<br/>visible solo por el túnel")]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F08 · autorizar túnel a una aplicación 🔒"| CON
 CON -->|"F02 · túnel por aplicación 🔒"| C
 B -.->|"F04 · decisión y correlación"| L
 style ZT fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style PRI fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Broker de acceso → Conector saliente | Instrucción de enlace | aplicación, vigencia | 🔒 interno | El túnel sirve a una sola aplicación; la instrucción vence en 60 segundos y se acepta una sola vez. |
| F02 | Conector saliente → Aplicación privada | Túnel o proxy por aplicación | session_ref, resource, subject | 🔒 confidencial | La aplicación verifica identidad y permiso; no expone la red completa. |
| F04 | Broker de acceso → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, subject_ref, decisión, reason_code, versión de política, resource_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea punteada azul = consulta de identidad · línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F09 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Usuario remoto<br/>usuario y dispositivo no confiables
 participant n_IDP as 🔑 Proveedor de identidad<br/>MFA
 participant n_B as 🛡️ Broker de acceso<br/>identidad, postura, asignación
 participant n_POS as 📊 Postura del dispositivo
 participant n_POL as ⚖️ Política por aplicación
 participant n_CON as 🔌 Conector saliente
 participant n_C as ⚙️ Aplicación privada<br/>visible solo por el túnel
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_IDP: 1. Se autentica la persona
 n_A-->>n_IDP: F05 · autenticación con MFA 🔒
 end
 rect rgb(236,253,245)
 Note over n_A,n_POL: 2. El broker decide por aplicación
 n_A->>n_B: F01 · solicitud de acceso
 n_B-->>n_POS: F06 · postura del dispositivo 🔒
 n_B->>n_POL: F07 · evaluar acceso a la aplicación
 n_IDP-->>n_B: F09 · revocación de cuenta o dispositivo 🔒
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se enlaza con la aplicación privada
 n_B->>n_CON: F08 · autorizar túnel a una aplicación 🔒
 n_CON->>n_C: F02 · túnel por aplicación 🔒
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una sesión

La persona se autentica con al menos dos factores distintos (F05). Pide una aplicación al broker (F01), que mide la antigüedad de la postura del dispositivo (F06), evalúa la política (F07) y deniega si ninguna regla permite el acceso de forma explícita; si el broker o la evaluación no responde, también deniega. Si admite, instruye al conector para abrir un túnel hacia esa aplicación y solo hacia ella (F08), con una instrucción que vence pronto y se usa una vez. El conector abre el túnel cifrado, con los dos extremos autenticados (F02), y el broker responde al origen solo con el código de motivo (F03) y deja un evento con siete campos (F04). La sesión vence a las 8 horas, se reevalúa si cambia la postura y se corta en 300 segundos como máximo cuando el proveedor de identidad revoca la cuenta o el dispositivo (F09). Todos los valores son hipótesis de laboratorio.

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Identificar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Autenticación con factor múltiple"]:::ctl
  c1_2["Antigüedad máxima de la postura"]:::ctl
  c1_3["Reevaluación de la sesión"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3
 end
 subgraph S2["2 · Asignar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Aplicaciones explícitas por persona"]:::ctl
  c2_2["Denegar por defecto"]:::ctl
  c2_3["Falla cerrada del broker"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3
 end
 subgraph S3["3 · Conectar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Acceso por aplicación, no por red"]:::ctl
  c3_2["Vigencia de la instrucción de enlace"]:::ctl
  c3_3["Túnel cifrado y autenticado"]:::ctl
  c3_4["Duración máxima de la sesión"]:::ctl
  c3_5["Revocación efectiva de la sesión"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3 ~~~ c3_4 ~~~ c3_5
 end
 subgraph S4["4 · Separar y registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Acceso administrativo separado"]:::ctl
  c4_2["Datos excluidos del registro"]:::ctl
  c4_3["Campos del evento de decisión"]:::ctl
  c4_4["Respuesta mínima al origen"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3 ~~~ c4_4
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c3_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c3_5 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v12" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un usuario pide una aplicación que no tiene asignada"]:::amen
  g1_2["Dispositivo comprometido con credenciales válidas"]:::amen
  g1_3["Desde el túnel se llega a otros sistemas de la red"]:::amen
  g1_4["Un administrador usa el mismo camino que un usuario"]:::amen
  g1_5["Una credencial robada abre una sesión sin segundo factor"]:::amen
  g1_6["Una instrucción de enlace repetida abre un túnel no autorizado"]:::amen
  g1_7["Una cuenta revocada conserva el túnel abierto"]:::amen
  g1_8["La caída del broker abre una ruta amplia"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-207 con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-17"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AC-17(4)"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AC-12"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · SC-7"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · SC-7(5)"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · SC-7(18)"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · SC-8(1)"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · SC-23"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · IA-2(2)"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_14["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_15["NIST SP 800-53 Rev.5 · CM-8"]:::fund
  g2_16["NIST SP 800-207 · tenets 2 a 7 y secciones 3.2.1, 3.3 y 5"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14 ~~~ g2_15 ~~~ g2_16
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/Validacion.md#v15" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_15 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_16 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Identificar** — _¿Quién y desde qué dispositivo?_<br>Si falla: suplantación.
- **2 · Asignar** — _¿A qué aplicaciones?_<br>Si falla: acceso a más de lo necesario.
- **3 · Conectar** — _¿A qué se conecta y por cuánto tiempo?_<br>Si falla: movimiento lateral o túnel que sobrevive a su autorización.
- **4 · Separar y registrar** — _¿Administración aparte y con evidencia?_<br>Si falla: privilegios mezclados o decisiones sin rastro.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Identificar | Autenticación con factor múltiple | [Validacion.md#v06](Validacion.md#v06) |
|  | Antigüedad máxima de la postura | [Validacion.md#v07](Validacion.md#v07) |
|  | Reevaluación de la sesión | [Validacion.md#v02](Validacion.md#v02) |
| 2 · Asignar | Aplicaciones explícitas por persona | [Validacion.md#v01](Validacion.md#v01) |
|  | Denegar por defecto | [Validacion.md#v08](Validacion.md#v08) |
|  | Falla cerrada del broker | [Validacion.md#v15](Validacion.md#v15) |
| 3 · Conectar | Acceso por aplicación, no por red | [Validacion.md#v03](Validacion.md#v03) |
|  | Vigencia de la instrucción de enlace | [Validacion.md#v10](Validacion.md#v10) |
|  | Túnel cifrado y autenticado | [Validacion.md#v11](Validacion.md#v11) |
|  | Duración máxima de la sesión | [Validacion.md#v09](Validacion.md#v09) |
|  | Revocación efectiva de la sesión | [Validacion.md#v14](Validacion.md#v14) |
| 4 · Separar y registrar | Acceso administrativo separado | [Validacion.md#v04](Validacion.md#v04) |
|  | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |
|  | Campos del evento de decisión | [Validacion.md#v13](Validacion.md#v13) |
|  | Respuesta mínima al origen | [Validacion.md#v12](Validacion.md#v12) |

**Riesgos cubiertos:** [Un usuario pide una aplicación que no tiene asignada](Validacion.md#v01) · [Dispositivo comprometido con credenciales válidas](Validacion.md#v02) · [Desde el túnel se llega a otros sistemas de la red](Validacion.md#v03) · [Un administrador usa el mismo camino que un usuario](Validacion.md#v04) · [Una credencial robada abre una sesión sin segundo factor](Validacion.md#v06) · [Una instrucción de enlace repetida abre un túnel no autorizado](Validacion.md#v10) · [Una cuenta revocada conserva el túnel abierto](Validacion.md#v14) · [La caída del broker abre una ruta amplia](Validacion.md#v15)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-207 con su texto):** [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-17](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-17(4)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-7(5)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-7(18)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-8(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-23](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-2(2)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-207 · tenets 2 a 7 y secciones 3.2.1, 3.3 y 5](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | S · Suplantación | Una credencial robada o filtrada abre una sesión sin otra barrera | Autenticación con al menos dos factores distintos | Autenticación con factor múltiple | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Un usuario pide una aplicación que no tiene asignada | Lista explícita de aplicaciones por persona | Aplicaciones explícitas por persona | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Dispositivo comprometido con credenciales válidas | Postura mínima en cada conexión | Reevaluación de la sesión | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Una solicitud sin regla o para una aplicación que no está en el catálogo recibe acceso por omisión | Denegar cuando ninguna regla permite de forma explícita | Denegar por defecto | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Una sesión robada o abandonada sigue válida durante horas | Duración máxima de la sesión y nueva autenticación al vencer | Duración máxima de la sesión | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F01 | D · Denegación de servicio | El broker o la evaluación de política no responde y el acceso cae a una ruta amplia | Falla cerrada: sin decisión no hay acceso ni VPN de reserva | Falla cerrada del broker | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F06 | T · Manipulación | Una postura vencida o alterada hace pasar por conforme a un dispositivo comprometido | Antigüedad máxima de la postura; sin postura reciente no hay acceso | Antigüedad máxima de la postura | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F09 | E · Elevación de privilegios | Una cuenta o un dispositivo revocado conserva la sesión y el túnel abiertos | Corte de sesiones y túneles en el plazo máximo de revocación | Revocación efectiva de la sesión | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F08 | S · Suplantación | Una instrucción de enlace interceptada, vencida o repetida abre un túnel que nadie autorizó | Vigencia corta, un solo uso y alcance a una aplicación | Vigencia de la instrucción de enlace | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Desde el túnel se llega a otros sistemas de la red | Un túnel por aplicación, sin acceso lateral | Acceso por aplicación, no por red | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Un administrador usa el mismo camino que un usuario | Acceso administrativo separado | Acceso administrativo separado | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F02 | I · Divulgación de información | El tráfico del túnel viaja en claro o sin autenticar al otro extremo y se lee, se altera o se suplanta | Túnel cifrado y con autenticación de ambos extremos | Túnel cifrado y autenticado | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al origen | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión con siete campos | Campos del evento de decisión | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio por flujo.** Llevan análisis STRIDE los flujos que cruzan un límite de confianza, transportan identidad o secretos o deciden el acceso: F05 (identidad, MFA), F01 (solicitud desde una zona no confiable), F06 (postura, que decide si el dispositivo es confiable), F08 (instrucción al conector, que cruza del broker a la red privada), F02 (túnel hacia la aplicación), F03 (respuesta al origen), F04 (evento de auditoría) y F09 (revocación desde el proveedor de identidad). F07 queda sin análisis STRIDE con razón declarada (ver abajo).

**Clasificación de F05, F06, F08 y F09.** F05, F06 y F09 llevan identidad (credenciales, referencia del dispositivo, motivo de la revocación) y se clasifican «identidad» y confidenciales. F08 lleva una instrucción que habilita un túnel y se marca confidencial aunque su clasificación siga «interno».

**Etiquetas STRIDE.** La fila de V09 se describe como suplantación: quien usa una sesión robada u olvidada actúa como la persona. La de V14 es elevación de privilegios porque una cuenta revocada conserva un acceso que ya no debería tener. La de V15 es denegación de servicio con un efecto de seguridad: sin falla cerrada, el broker caído abre una ruta amplia. La de V08 es elevación: una regla ausente concede acceso.

**Filas reasignadas.** La fila de F03 «La respuesta revela por qué falló la validación» citaba «Datos excluidos del registro» (V05), que trata del registro y no de la respuesta; ahora la sostiene «Respuesta mínima al origen» (V12). La fila de F04 «No se puede demostrar qué decisión se tomó y por qué» citaba V05 y ahora la sostiene «Campos del evento de decisión» (V13); V05 sigue con la fila de F04 sobre credenciales y tokens en el registro. Los IDs F01 a F08 y V01 a V05 se conservaron; F09 y V06 a V15 son nuevos.

### Flujos sin análisis STRIDE

- **F07 (evaluar acceso a la aplicación).** Razón: el motor de política evalúa dentro de la zona del broker; no cruza un límite de confianza, no transporta secretos y no es administrativo. Lo que decide se analiza en F01 (denegar por defecto, V08) y en F02 (alcance del túnel, V03). Riesgo residual: un motor o administrador de política subvertido, o un cambio de reglas no autorizado (NIST SP 800-207, sección 5.1), no se analiza aquí; exige control de cambios y registro de las reglas, que este patrón no modela.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Usuario remoto → Proveedor de identidad | Autenticación fuerte | identidad, MFA | 🔒 identidad | El proveedor de identidad exige al menos dos factores distintos; una contraseña sola no abre sesión. |
| F01 | Usuario remoto → Broker de acceso | HTTPS con factor fuerte y postura | subject, device_ref, requested_resource, auth_context | 🔒 interno | El broker valida autenticación, postura, asignación y ventana. |
| F06 | Broker de acceso → Postura del dispositivo | Atestación | device_id, postura | 🔒 identidad | Se descarta la postura vencida; el broker pide una medición nueva o reduce el acceso. |
| F07 | Broker de acceso → Política por aplicación | Evaluación de política | usuario, aplicación | 🔒 interno | Denegar por defecto |
| F09 | Proveedor de identidad → Broker de acceso | Evento de revocación por canal autenticado | subject_ref, device_ref, motivo, marca de tiempo | 🔒 identidad | El broker corta las sesiones y los túneles del sujeto o del dispositivo en el plazo máximo. |
| F08 | Broker de acceso → Conector saliente | Instrucción de enlace | aplicación, vigencia | 🔒 interno | El túnel sirve a una sola aplicación; la instrucción vence en 60 segundos y se acepta una sola vez. |
| F02 | Conector saliente → Aplicación privada | Túnel o proxy por aplicación | session_ref, resource, subject | 🔒 confidencial | La aplicación verifica identidad y permiso; no expone la red completa. |
| F03 | Broker de acceso → Usuario remoto | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Broker de acceso → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, subject_ref, decisión, reason_code, versión de política, resource_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"subject": "<rol-redacted>", "device_ref": "dev-01", "requested_resource": "app-privada-01", "session_ref": "S-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Aplicaciones explícitas por persona | `lista asignada` | Broker de acceso | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema, conforme a las políticas de control de acceso aplicables. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-17: establecer y documentar restricciones de uso, requisitos de conexión y guía de implementación para cada tipo de acceso remoto permitido, y autorizar cada tipo antes de permitir las conexiones. Cobertura parcial: no habla de asignar aplicaciones por persona. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · El acceso a cada recurso se concede por sesión, con los privilegios mínimos necesarios, y la autenticación y autorización para un recurso no concede acceso automático a otro (sección 2.1, tenet 3); las reglas de acceso se basan en atributos del sujeto, del activo y de la aplicación (sección 2.1, tenet 4). (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Reevaluación de la sesión | `según riesgo` | Broker de acceso | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-12: terminar automáticamente una sesión de usuario después de las condiciones que defina la organización. Cobertura parcial: la condición «cambia el riesgo» es criterio del patrón. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · La autenticación y la autorización son dinámicas y se aplican con rigor antes de permitir el acceso; hay un ciclo de monitoreo continuo con posible reautenticación y reautorización durante la transacción según lo defina la política (por ejemplo por tiempo, por un recurso nuevo o por actividad anómala) (sección 2.1, tenet 6); la postura del activo se evalúa al evaluar cada solicitud (sección 2.1, tenet 5). (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Acceso por aplicación, no por red | `túnel por aplicación` | Aplicación privada | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7: monitorear y controlar las comunicaciones en las interfaces externas gestionadas y en las interfaces internas clave, y conectarse a redes externas solo mediante interfaces gestionadas. Cobertura parcial: no dice que el túnel sea por aplicación. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · En el modelo de agente y puerta de enlace, la puerta de enlace se coloca directamente frente al recurso y solo permite las rutas de comunicación aprobadas que configura el administrador de política (sección 3.2.1); el movimiento lateral no autorizado es uno de los mayores desafíos de las redes con perímetro (sección 2). (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Acceso administrativo separado | `separado` | Broker de acceso | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el principio de mínimo privilegio, permitiendo solo los accesos autorizados que las tareas asignadas necesitan. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-17(4): autorizar la ejecución de comandos privilegiados y el acceso a información relevante para la seguridad por acceso remoto solo en un formato que dé evidencia evaluable y para las necesidades definidas, y documentar la justificación. Cobertura parcial: no exige un camino distinto. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: asegurar que los registros de auditoría contienen la información que establece qué evento ocurrió, cuándo, dónde, su origen, su resultado y la identidad de los sujetos u objetos asociados. Cobertura parcial: dice qué debe contener un registro, no qué excluir. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Autenticación con factor múltiple | `obligatoria` | Proveedor de identidad | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-2(2): implementar autenticación de múltiples factores para el acceso a cuentas sin privilegios. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · La empresa debería tener gestión de identidades, credenciales y acceso, y esto incluye el uso de autenticación de múltiples factores para el acceso a algunos o todos los recursos (sección 2.1, tenet 6); con MFA puede reducirse el riesgo de pérdida de información por una cuenta comprometida, pero un atacante con credenciales válidas todavía puede acceder a los recursos que la cuenta tiene asignados (sección 5.3). (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Antigüedad máxima de la postura | `15 minutos` | Broker de acceso | [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · La empresa monitorea y mide la integridad y la postura de seguridad de los activos y evalúa la postura del activo al evaluar una solicitud; los activos subvertidos, con vulnerabilidades conocidas o no gestionados pueden tratarse distinto, incluso con denegación de todas las conexiones (sección 2.1, tenet 5). Cobertura parcial: no fija una antigüedad máxima de la medición. (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-8: mantener un inventario de componentes del sistema que lo refleje con exactitud y se revise con una frecuencia que define la organización. Cobertura parcial: sostiene saber qué dispositivos hay, no la frescura de su postura. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Denegar por defecto | `sin regla, sin acceso` | Broker de acceso | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7(5): denegar el tráfico de comunicaciones por defecto y permitirlo por excepción. Cobertura parcial: habla de tráfico de red; el patrón lo aplica a la decisión de acceso por aplicación. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · El motor de política concede, deniega o revoca el acceso a un recurso a partir de la política de la empresa y de fuentes externas, y registra la decisión (sección 3, descripción del motor de política). Cobertura parcial: el texto leído no fija una decisión por defecto. (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Duración máxima de la sesión | `480 minutos` | Broker de acceso | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-12: terminar automáticamente una sesión de usuario después de las condiciones que defina la organización. Cobertura parcial: deja el valor a la organización. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · La conexión entre el agente y la puerta de enlace se termina cuando el flujo de trabajo concluye o cuando lo dispara el administrador de política por un evento de seguridad, por ejemplo el vencimiento de la sesión o la falta de reautenticación (sección 3.2.1). Cobertura parcial: no fija una duración. (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Vigencia de la instrucción de enlace | `60 segundos, un solo uso` | Conector saliente | [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · El administrador de política configura un canal de comunicación entre el agente y la puerta de enlace con información como dirección, puerto y una clave de sesión o artefactos de seguridad similares, y la conexión termina cuando el flujo concluye o lo dispara el administrador (sección 3.2.1). Cobertura parcial: no habla de vigencia ni de un solo uso. (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-23: proteger la autenticidad de las sesiones de comunicación. Cobertura parcial: no fija la vigencia de la autorización. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Túnel cifrado y autenticado | `obligatorio en ambos extremos` | Conector saliente | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-8(1): implementar mecanismos criptográficos para proteger la información durante la transmisión (el objetivo, confidencialidad o integridad, lo define la organización). (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · Toda la comunicación se asegura sin importar la ubicación de red: se hace del modo más seguro disponible, protege la confidencialidad y la integridad y ofrece autenticación del origen (sección 2.1, tenet 2). (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
| Respuesta mínima al origen | `solo código de motivo` | Broker de acceso | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para la corrección sin revelar información explotable, y revelarlos solo a quien defina la organización. Cobertura parcial: no habla de brokers de acceso; el canal de respuesta es decisión de diseño. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Campos del evento de decisión | `siete campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: asegurar que los registros contienen qué ocurrió, cuándo, dónde, el origen, el resultado y la identidad asociada. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: proveer la capacidad de generar registros para los tipos de evento definidos y con el contenido de AU-3. Cobertura parcial: los campos concretos son criterio del patrón. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · La empresa debería recopilar la mayor información posible sobre el estado de los activos, de la infraestructura y de las comunicaciones, incluidas las solicitudes de acceso, y usarla para mejorar la creación y aplicación de políticas (sección 2.1, tenet 7). (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
| Revocación efectiva de la sesión | `300 segundos` | Broker de acceso | [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · El administrador de política es responsable de emitir la orden de terminar la conexión según la política, por ejemplo tras un tiempo de espera, al concluir el flujo de trabajo o por una alerta de seguridad (sección 3.3). Cobertura parcial: no fija un plazo. (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-12: terminar automáticamente una sesión de usuario después de las condiciones que defina la organización. Cobertura parcial: no cubre la revocación por un evento externo. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V14 |
| Falla cerrada del broker | `cerrada` | Broker de acceso | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7(18): impedir que los sistemas entren en estados inseguros ante una falla operativa de un dispositivo de protección de frontera. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · Si un atacante interrumpe o niega el acceso a los puntos de aplicación de política o al motor y al administrador de política (denegación de servicio o secuestro de ruta), el impacto en la operación puede ser grave, y se mitiga con la aplicación en un entorno de nube bien protegido o replicada en varias ubicaciones, sin eliminar el riesgo (sección 5.2). Cobertura parcial: no dice qué decidir cuando el broker falla. (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V15 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; no se leyó la página de csrc.nist.gov de SP 800-53. De NIST SP 800-207 (agosto de 2020) se leyó la página de csrc.nist.gov (resumen y ficha) y el texto completo en el PDF que enlaza, alojado en nvlpubs.nist.gov. Ese host no figura en `sources.json` (registra el prefijo `https://csrc.nist.gov/`), así que cada cláusula dice dónde se leyó y los enlaces apuntan a csrc.nist.gov. Del texto se usaron los tenets de la sección 2.1, las secciones 3 (descripción del motor y del administrador de política), 3.2.1 (agente y puerta de enlace), 3.3 y 5.1 a 5.3; no se leyó completo el resto (modelos de despliegue 3.2.2 y 3.2.3, casos de uso, migración). Donde la fuente dice «should» o «must», la cláusula lo conserva («debería», «debe»). Los parámetros con valor numérico o con un mecanismo propio del patrón llevan la etiqueta «hipótesis».

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Aplicaciones explícitas por persona | AC-3 pide hacer cumplir las autorizaciones aprobadas y SP 800-207 (tenets 3 y 4) pide acceso por recurso con mínimo privilegio. AC-17 autoriza tipos de acceso remoto, no aplicaciones por persona. Asignar por persona es la forma que el patrón da a esos requisitos |
| Reevaluación de la sesión | **Parcial.** AC-12 deja las condiciones de terminación a la organización; SP 800-207 (tenet 6) pide reautenticar y reautorizar durante la sesión según la política. «Según riesgo» es criterio del patrón |
| Acceso por aplicación, no por red | **Parcial.** SC-7 pide interfaces gestionadas y SP 800-207 (3.2.1) coloca la puerta de enlace frente al recurso con solo las rutas aprobadas; ninguno dice «un túnel por aplicación» con esas palabras |
| Acceso administrativo separado | **Hipótesis.** AC-6 y AC-17(4) limitan los privilegios y el acceso remoto privilegiado, pero no piden un camino distinto; el camino separado es criterio del patrón |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe contener un registro, no qué excluir |
| Autenticación con factor múltiple | IA-2(2) pide MFA para cuentas sin privilegios y SP 800-207 (tenet 6 y 5.3) lo incluye y advierte que no basta si las credenciales válidas ya tienen acceso. «Dos factores distintos» es la lectura del patrón; los métodos concretos no se fijan |
| Antigüedad máxima de la postura | **Hipótesis (valor).** SP 800-207 (tenet 5) pide evaluar la postura al evaluar cada solicitud; ninguna fuente leída fija una antigüedad máxima. Los 15 minutos son del laboratorio. CM-8 solo sostiene el inventario |
| Denegar por defecto | **Parcial.** SC-7(5) lo pide para el tráfico de red; SP 800-207 describe que el motor concede, deniega o revoca, pero el texto leído no fija una decisión por defecto. Aplicarlo a la decisión de acceso es lectura del patrón |
| Duración máxima de la sesión | **Hipótesis (valor).** AC-12 y SP 800-207 (3.2.1) hablan de terminar por tiempo de espera sin fijar un valor. Las 8 horas son del laboratorio |
| Vigencia de la instrucción de enlace | **Hipótesis.** SP 800-207 (3.2.1) describe que el administrador configura el canal con una clave de sesión, sin vigencia ni un solo uso; SC-23 protege la autenticidad de la sesión. Los 60 segundos y el uso único son del patrón |
| Túnel cifrado y autenticado | SC-8(1) pide protección criptográfica en tránsito y SP 800-207 (tenet 2) pide proteger confidencialidad e integridad y autenticar el origen. «Ambos extremos» es la lectura del patrón; no se fija protocolo |
| Respuesta mínima al origen | **Hipótesis.** SI-11 pide mensajes de error sin información explotable, pero no habla de brokers de acceso; el canal de respuesta es decisión de diseño |
| Campos del evento de decisión | **Hipótesis (valor).** AU-3, AU-12 y SP 800-207 (tenet 7) dicen qué debe contener un registro y que se recopile información de las solicitudes; los siete campos son criterio del patrón |
| Revocación efectiva de la sesión | **Hipótesis (valor).** SP 800-207 (3.3) dice que el administrador de política emite la orden de terminar la conexión ante una alerta de seguridad, sin plazo. Los 300 segundos son del laboratorio |
| Falla cerrada del broker | **Parcial.** SC-7(18) pide impedir estados inseguros ante una falla de un dispositivo de frontera; SP 800-207 (5.2) describe el efecto de una caída del motor o del administrador de política y propone replicar, no dice qué decidir. La ruta de emergencia no se modela |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Aplicaciones explícitas por persona | `lista asignada` | cada persona solo tiene las aplicaciones que le fueron asignadas; el resto no se ofrece | Se abre acceso a aplicaciones no necesarias. | Asignaciones muy finas generan trabajo y solicitudes frecuentes. | V01 |
| Reevaluación de la sesión | `según riesgo` | se reevalúa postura e identidad durante la sesión cuando cambia el riesgo, además del tiempo máximo de la sesión | Una sesión abierta sigue válida aunque el dispositivo se comprometa. | Reevaluar de forma constante molesta al usuario; se basa en riesgo. | V02 |
| Acceso por aplicación, no por red | `túnel por aplicación` | el túnel solo conecta con la aplicación autorizada, sin direccionamiento a la red interna | Un dispositivo comprometido explora la red. | Aplicaciones que necesitan descubrimiento de red requieren un diseño especial. | V03 |
| Acceso administrativo separado | `separado` | el acceso administrativo usa otro camino con controles reforzados | Un usuario común llega a funciones administrativas. | Mantener dos caminos añade operación. | V04 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
| Autenticación con factor múltiple | `obligatoria` | toda sesión nueva exige al menos dos factores distintos; una contraseña sola no abre sesión | Una credencial robada o filtrada abre una sesión sin otra barrera. | Más fricción para el usuario y dependencia del proveedor de identidad; la solución es un método resistente a la suplantación y un procedimiento de recuperación, no un factor optativo. | V06 |
| Antigüedad máxima de la postura | `15 minutos` | el broker usa una postura medida hace no más de 15 minutos (valor de laboratorio); sin postura reciente se niega el acceso o se reduce | Un dispositivo comprometido después de la última medición conserva el acceso con una postura que ya no es cierta. | Un valor muy corto sobrecarga el agente y el broker y deniega acceso por cortes breves de conectividad. | V07 |
| Denegar por defecto | `sin regla, sin acceso` | una solicitud sin regla que la permita explícitamente se deniega, incluida una aplicación que no está en el catálogo | Una aplicación nueva o mal registrada queda accesible para todos porque no hay regla que la bloquee. | Cada aplicación nueva necesita una regla antes de publicarse; es el comportamiento deseado. | V08 |
| Duración máxima de la sesión | `480 minutos` | la sesión vence a las 8 horas como máximo (valor de laboratorio) y exige autenticar de nuevo | Una sesión robada o abandonada sigue válida durante días. | Un valor muy corto interrumpe el trabajo; con MFA resistente a la suplantación se tolera una duración mayor. | V09 |
| Vigencia de la instrucción de enlace | `60 segundos, un solo uso` | la instrucción de enlace vence a los 60 segundos (valor de laboratorio), sirve una sola vez y solo para la aplicación autorizada | Una instrucción interceptada o repetida abre túneles a otra aplicación o fuera de la sesión autorizada. | Un valor muy corto falla con latencia alta y obliga a repetir la solicitud. | V10 |
| Túnel cifrado y autenticado | `obligatorio en ambos extremos` | el túnel solo se establece cifrado y con el otro extremo autenticado; no se acepta un túnel en claro | Quien está en la ruta lee o altera el tráfico, o se hace pasar por la aplicación o por el conector. | Costo de gestionar certificados y de inspeccionar el tráfico cifrado; se compensa con automatización de la rotación. | V11 |
| Respuesta mínima al origen | `solo código de motivo` | la respuesta trae solo correlation_id, decisión y reason_code; el detalle queda en el registro con el mismo identificador | Quien insiste aprende qué falló (postura, asignación, factor) y ajusta el ataque. | Soporte con menos información en pantalla; se resuelve con el correlation_id y el registro. | V12 |
| Campos del evento de decisión | `siete campos` | cada decisión deja un evento con marca de tiempo, identificador de correlación, sujeto, decisión, motivo, versión de política y recurso | No se puede reconstruir quién accedió a qué ni por qué se negó. | Más volumen y más datos de personas en el registro; se mitiga con referencias opacas y retención definida. | V13 |
| Revocación efectiva de la sesión | `300 segundos` | al revocar una cuenta o un dispositivo, el broker corta las sesiones y los túneles abiertos en 300 segundos como máximo (valor de laboratorio) | Una cuenta o un dispositivo comprometido conserva el acceso mientras la sesión sigue abierta. | Un plazo muy corto exige propagar la revocación por sondeo frecuente o por eventos, con más carga sobre el broker. | V14 |
| Falla cerrada del broker | `cerrada` | si el broker o la evaluación de política no responde, el acceso se niega y no se recurre a una ruta amplia ni a una VPN | La caída o el ataque al broker abre una ruta alternativa con acceso a toda la red. | Una caída del broker deja a los usuarios sin acceso remoto; se acota con replicación y con un procedimiento de emergencia aprobado. | V15 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Broker de acceso | [Parámetros del componente](config.yaml) | [Aplicaciones explícitas por persona](Validacion.md#v01)<br>[Reevaluación de la sesión](Validacion.md#v02)<br>[Acceso administrativo separado](Validacion.md#v04)<br>[Antigüedad máxima de la postura](Validacion.md#v07)<br>[Denegar por defecto](Validacion.md#v08)<br>[Duración máxima de la sesión](Validacion.md#v09)<br>[Respuesta mínima al origen](Validacion.md#v12)<br>[Revocación efectiva de la sesión](Validacion.md#v14)<br>[Falla cerrada del broker](Validacion.md#v15) |
| Proveedor de identidad | [Parámetros del componente](config.yaml) | [Autenticación con factor múltiple](Validacion.md#v06) |
| Conector saliente | [Parámetros del componente](config.yaml) | [Vigencia de la instrucción de enlace](Validacion.md#v10)<br>[Túnel cifrado y autenticado](Validacion.md#v11) |
| Aplicación privada | [Parámetros del componente](config.yaml) | [Acceso por aplicación, no por red](Validacion.md#v03) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v05)<br>[Campos del evento de decisión](Validacion.md#v13) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado. El script define las verificaciones de las reglas, de parámetro a caso y de coherencia. |
| [`pruebas/test_ztna_simulado.py`](pruebas/test_ztna_simulado.py) | Escrito a mano, no generado. Levanta un broker de acceso simulado en 127.0.0.1 que lee `config.yaml`: implementa en pocas líneas el segundo factor, la antigüedad de la postura, denegar por defecto, la lista de aplicaciones asignadas, la separación del acceso administrativo, la instrucción de enlace con vigencia y un solo uso, el alcance por aplicación, el túnel cifrado con ambos extremos autenticados, la reevaluación, la duración y la revocación de la sesión, la falla cerrada y el evento de cada decisión. Comprueba el criterio de V01 a V15 y que cada variante defectuosa (un valor relajado) lo incumpla. No hay proveedor de identidad, conector, túnel ni red reales y no genera tráfico: todo es memoria y el reloj es un número. | Propuesto, sintético, no ejecutado. |

Casos que siguen en parte manuales contra un entorno real (modo «Parcial»): el proveedor de identidad y sus métodos (V06), el agente de postura y la atestación (V02 y V07), el catálogo y el motor de política (V01, V08 y V15), la red y el conector (V03, V10 y V11), el camino administrativo (V04), los relojes y la sesión reales (V09), la propagación real de la revocación (V14) y el registro y el canal de respuesta (V05, V12 y V13).

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_ztna_simulado.py -v   # offline, simulador en 127.0.0.1
```

## Operación y escenarios de fallo

- Broker no disponible: sin acceso remoto; no se recurre a una VPN amplia (falla cerrada, V15). Replicar el broker reduce el riesgo, no lo elimina (SP 800-207, 5.2).
- Postura no disponible o vencida: acceso reducido o denegado según la sensibilidad (V07).
- Cuenta o dispositivo comprometido: revocar en el proveedor de identidad; las sesiones y los túneles se cortan en el plazo máximo (V14).
- Instrucción de enlace interceptada: vence pronto y se acepta una vez (V10); una caída del reloj entre broker y conector puede rechazar instrucciones legítimas.
- Fallo del proveedor de identidad: no hay sesiones nuevas; las abiertas siguen hasta que venzan o se revoquen.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y NIST SP 800-207 con el PDF que enlaza su página de csrc.nist.gov, alojado en nvlpubs.nist.gov (host no registrado en `sources.json`; ver «Qué respalda cada cita y qué falta»). OWASP API Security no aplica a este patrón, que no es una API. Las guías de proveedores de ZTNA no se leyeron.
- **Valores:** los 15 minutos de postura, las 8 horas de sesión, los 60 segundos de la instrucción, los 300 segundos de revocación y todos los valores de `config.yaml` son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo, escucha solo en 127.0.0.1 y no genera tráfico.
- **Credenciales válidas:** el patrón no impide que una persona con credenciales y dispositivo válidos use las aplicaciones que tiene asignadas (SP 800-207, 5.3); reduce el movimiento lateral y acota el tiempo, pero no detecta el uso anómalo ni la exfiltración.
- **Motor de política:** su compromiso o un cambio de reglas no autorizado (SP 800-207, 5.1; OSA T-ZTA-009) queda fuera, igual que el compromiso del proveedor de identidad (OSA T-ZTA-011) y el acceso paralelo no gestionado (OSA T-ZTA-012).
- **Dependencia de otros dominios:** el proveedor de identidad, el MFA y la revocación de cuentas (dominio 04), la postura y la gestión de dispositivos (dominio 05), el registro y la detección (dominio 11), y la disponibilidad del broker y su replicación (dominio 13) no se modelan aquí.
- **Acceso administrativo:** el camino separado se declara y se prueba como decisión, pero su diseño (por ejemplo, intermediación y grabación) es de otro patrón.
- **`Baseline.md` y `contrato.json`:** son el material original; `contrato.json` numera sus pruebas (V01 a V03) con otro criterio que `casos.json` y `Baseline.md` no incluye los parámetros nuevos. No se alinearon para no romper sus enlaces e IDs.
- **OSA:** SP-029 se leyó en su tarjeta local; ver «Estándares y fundamentos técnicos».
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Inventariar aplicaciones privadas y asignarlas por persona, con una regla explícita por aplicación.
2. Exigir MFA con dos factores distintos y medir la postura de los dispositivos.
3. Desplegar el conector saliente y la instrucción de enlace con vigencia y un solo uso; cifrar el túnel y autenticar ambos extremos.
4. Definir la duración de la sesión, el plazo de revocación y la falla cerrada, y el procedimiento de emergencia aprobado.
5. Separar el camino administrativo y retirar el acceso de red amplio.
6. Definir la respuesta al origen y los siete campos del evento, sin credenciales ni tokens.
7. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-3, AC-17, AC-17(4), AC-12, SC-7, SC-7(5), SC-7(18), SC-8(1), SC-23, IA-2(2), AC-6, AU-3, AU-12, SI-11 y CM-8. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov no se leyó.
- [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final): Zero Trust Architecture (agosto de 2020). La página de csrc.nist.gov se leyó (resumen); el texto de la sección 2.1 (tenets 2 a 7), de la sección 3 (motor y administrador de política), de 3.2.1, de 3.3 y de 5.1 a 5.3 se leyó en el PDF que enlaza, alojado en nvlpubs.nist.gov; las demás secciones no se leyeron completas.
- [OSA SP-029 Zero Trust Architecture](../../../../osa/patterns/sp-029.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-029/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta local; la página original y la API no se leyeron. Correspondencia: T-ZTA-001 (movimiento lateral; SC-07, SC-32, AC-03, AC-04) con «Acceso por aplicación, no por red» (V03) y «Aplicaciones explícitas por persona» (V01); T-ZTA-002 (robo y repetición de credenciales; IA-02, IA-05, SC-08, AC-12) con «Autenticación con factor múltiple» (V06), «Túnel cifrado y autenticado» (V11) y «Duración máxima de la sesión» (V09); T-ZTA-004 (escalada por acceso excesivo; AC-06, AC-02, CM-05, AU-02) con V01 y «Acceso administrativo separado» (V04); T-ZTA-005 (intermediario en la red; SC-08, SC-13, SC-23, IA-08) con V11; T-ZTA-006 (equipo comprometido; CM-02, CM-06, SI-07, CM-08) con «Reevaluación de la sesión» (V02) y «Antigüedad máxima de la postura» (V07), solo en parte; T-ZTA-007 (secuestro de sesión y robo de token; AC-12, IA-02, SC-23, SI-04) con V09, «Vigencia de la instrucción de enlace» (V10) y «Revocación efectiva de la sesión» (V14). Sin correspondencia con V05, V08, V12, V13 y V15. Las amenazas T-ZTA-003, 008, 009, 010, 011 y 012 no se cubren (ver «Riesgo residual y límites»).
- Los demás valores (antigüedad de la postura, duración de la sesión, vigencia de la instrucción, plazo de revocación, campos del evento) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo la página de csrc.nist.gov de SP 800-207 y el catálogo OSCAL local. Current/Target/GAP corporativos no establecidos.
