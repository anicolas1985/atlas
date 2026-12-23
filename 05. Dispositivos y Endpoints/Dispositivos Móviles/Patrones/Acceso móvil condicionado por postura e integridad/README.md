# Acceso móvil condicionado por postura e integridad

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. El backend solo atiende a un dispositivo móvil cuya postura reciente es confiable y cuya atestación, cuando existe, verificó el servidor; las señales ausentes, alteradas o vencidas cuentan como riesgo, no como éxito.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-23, controles NIST SP 800-53 contrastados con el catálogo OSCAL 5.2.0; NIST SP 800-124 Rev. 2 contrastada con el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en `sources.json`); OWASP MASVS y MASWE contrastados con el texto de las páginas de mas.owasp.org; Google Play Integrity contrastada con las páginas de developer.android.com (fuente no registrada); tarjetas OSA SP-003, SP-015, SP-024 y SP-050 leídas por un agente (ola 5, tanda 2); sin revisión humana ni revisión independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Reporte de postura, validación de atestación y frescura, decisión por postura y autorización por objeto |
| Cobertura de la ola 5 | Además del alcance original: desafío de un solo uso, veredicto verificado en el servidor, señal ausente como riesgo, denegar por defecto, postura exigida según la sensibilidad, decisión verificable, reevaluación, respuesta mínima, campos del evento y campos de postura mínimos |
| Fuera de alcance | Gestión del ciclo de vida del dispositivo (inscripción, parcheo, borrado), defensa contra malware y amenazas móviles, la identidad y el token de la persona usuaria (dominio 04) y la seguridad interna de la aplicación (OWASP MASVS) |

## Aplicabilidad

**Úsalo cuando:** los datos corporativos se consultan desde móviles cuyo estado de seguridad nadie verifica.

**No lo uses (o adáptalo) cuando:** no hay acceso móvil a datos corporativos.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un teléfono con root y un sistema operativo sin actualizar accede a la aplicación corporativa con credenciales válidas. El backend solo comprueba la sesión; malware con permisos elevados lee los datos de clientes.

**La idea.** El dispositivo reporta su postura (versión, cumplimiento y, cuando existe, una atestación de la plataforma ligada a un desafío del servidor) a un servicio que valida firma, origen y frescura. El backend decide combinando token, una decisión de postura que pueda verificar y el permiso por objeto; una señal ausente, vieja o alterada degrada o niega el acceso, y la postura se reevalúa mientras la sesión sigue abierta.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El dispositivo prueba su integridad**

El servicio emite un desafío; la app obtiene una atestación firmada de la plataforma ligada a él y el MDM recibe el reporte de postura.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph MOV["App y dispositivo móvil<br/>&nbsp;"]
  A["👤 App y dispositivo<br/>reporta su estado"]
  ATE[("🛡 Atestación de integridad<br/>del dispositivo y de la app")]
 end
 subgraph MDM["MDM y servicio de postura<br/>&nbsp;"]
  B["🛡 MDM y servicio de postura<br/>atestación, frescura"]
 end
 A -->|"F05 · solicitar atestación 🔒"| ATE
 B -->|"F08 · desafío con nonce"| A
 A -->|"F01 · reporte de postura 🔒"| B
 style MOV fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style MDM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | App y dispositivo → Atestación de integridad | Atestación de plataforma | nonce, integridad, versión | 🔒 confidencial | La aplicación pide la atestación con el desafío que emitió el servidor (F08); lo que se obtiene solo vale cuando el servicio de postura lo verifica (F01). |
| F08 | MDM y servicio de postura → App y dispositivo | Desafío de atestación | challenge_id, nonce, expira_en | 🔒 interno | El nonce lo emite el servidor, es de un solo uso y vence. |
| F01 | App y dispositivo → MDM y servicio de postura | HTTPS con reporte autenticado | device_ref, os_version, compliance, observed_at, atestación | 🔒 confidencial | El servicio valida la firma de la atestación, el desafío, el origen y la frescura; las señales locales no equivalen a una prueba de integridad. |

**2. Se decide según la sensibilidad**

El servicio cruza la atestación, la postura y el riesgo con la sensibilidad del recurso y deniega lo que no puede clasificar.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph MOV["App y dispositivo móvil<br/>&nbsp;"]
  A["👤 App y dispositivo<br/>reporta su estado"]
 end
 subgraph MDM["MDM y servicio de postura<br/>&nbsp;"]
  B["🛡 MDM y servicio de postura<br/>atestación, frescura"]
  RIE[("📊 Señal de riesgo")]
 end
 subgraph BAC["Backend de negocio<br/>&nbsp;"]
  POL{{"⚖ Política de acceso<br/>sensibilidad × postura"}}
 end
 B -.->|"F06 · consultar riesgo del dispositivo"| RIE
 B -->|"F07 · evaluar sensibilidad × postura"| POL
 B -->|"F03 · resultado"| A
 style MOV fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style MDM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style BAC fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#0891b2,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | MDM y servicio de postura → Señal de riesgo | Consulta de riesgo | device_id, señales | 🔒 interno | La ausencia de señal se trata como riesgo. |
| F07 | MDM y servicio de postura → Política de acceso | Evaluación de política | recurso, sensibilidad, postura | 🔒 interno | Denegar por defecto; la postura exigida crece con la sensibilidad. |
| F03 | MDM y servicio de postura → App y dispositivo | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. El backend aplica la decisión**

El backend acepta solo decisiones que puede verificar y vigentes, autoriza por objeto y reevalúa mientras la sesión sigue abierta.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph MDM["MDM y servicio de postura<br/>&nbsp;"]
  B["🛡 MDM y servicio de postura<br/>atestación, frescura"]
 end
 subgraph BAC["Backend de negocio<br/>&nbsp;"]
  C[("⚙ Backend de negocio<br/>token, postura, permiso")]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄 Registro protegido")]
 end
 B -->|"F02 · API con token y postura 🔒"| C
 B -.->|"F04 · decisión y correlación"| L
 style MDM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style BAC fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | MDM y servicio de postura → Backend de negocio | HTTPS con token y decisión | subject, device_ref, posture_decision, decision_ref | 🔒 confidencial | El backend valida el token, la decisión de postura que pueda verificar y el permiso sobre el objeto. |
| F04 | MDM y servicio de postura → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, subject_ref, decisión, reason_code, versión de política, device_ref, posture_level | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F08 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 App y dispositivo<br/>reporta su estado
 participant n_ATE as 🛡 Atestación de integridad<br/>del dispositivo y de la app
 participant n_B as 🛡 MDM y servicio de postura<br/>atestación, frescura
 participant n_RIE as 📊 Señal de riesgo
 participant n_C as ⚙ Backend de negocio<br/>token, postura, permiso
 participant n_POL as ⚖ Política de acceso<br/>sensibilidad × postura
 participant n_L as 🗄 Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. El dispositivo prueba su integridad
 n_A->>n_ATE: F05 · solicitar atestación 🔒
 n_B->>n_A: F08 · desafío con nonce
 n_A->>n_B: F01 · reporte de postura 🔒
 end
 rect rgb(236,253,245)
 Note over n_A,n_POL: 2. Se decide según la sensibilidad
 n_B-->>n_RIE: F06 · consultar riesgo del dispositivo
 n_B->>n_POL: F07 · evaluar sensibilidad × postura
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. El backend aplica la decisión
 n_B->>n_C: F02 · API con token y postura 🔒
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de un acceso móvil

El servicio de postura emite un desafío por cada atestación, de un solo uso y con vencimiento corto (F08). La aplicación pide a la plataforma una atestación ligada a ese desafío (F05) y la envía junto con el reporte de postura (F01). El servicio verifica la firma de la plataforma, consume el desafío y guarda solo los campos de postura definidos; un reporte sin atestación es válido, pero cuenta como no atestado (F01). Al decidir, consulta el riesgo del dispositivo y trata la señal ausente como riesgo (F06), y cruza la sensibilidad del recurso con la postura: un recurso sin clasificar se deniega y uno de sensibilidad alta exige atestación (F07). La decisión que sale es una referencia con vencimiento, ligada al sujeto y al dispositivo. El backend la verifica antes de aceptarla, comprueba además que el objeto pedido sea del solicitante y, cuando la referencia vence, exige una decisión nueva que vuelve a leer la postura (F02). El rechazo vuelve a la aplicación solo con un identificador de correlación, la decisión y un código de motivo (F03); el registro guarda el detalle con ocho campos y sin credenciales ni tokens (F04).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Reportar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Desafío de un solo uso y con vencimiento"]:::ctl
  c1_2["Veredicto de atestación verificado en el servidor"]:::ctl
  c1_3["Campos de postura mínimos"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3
 end
 subgraph S2["2 · Verificar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Antigüedad de la señal"]:::ctl
  c2_2["Señal ausente cuenta como riesgo"]:::ctl
  c2_3["Versión mínima del sistema operativo"]:::ctl
  c2_4["Política ante root o jailbreak"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3 ~~~ c2_4
 end
 subgraph S3["3 · Decidir"]
  direction TB
  sp3[" "]:::sep
  c3_1["Denegar por defecto"]:::ctl
  c3_2["Postura exigida según sensibilidad"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Autorizar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Decisión de postura verificable por el backend"]:::ctl
  c4_2["Autorización por objeto"]:::ctl
  c4_3["Reevaluación durante la sesión"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3
 end
 subgraph S5["5 · Registrar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Respuesta mínima al origen"]:::ctl
  c5_2["Campos del evento de decisión"]:::ctl
  c5_3["Datos excluidos del registro"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_4 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v05" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Postura falsificada o vencida"]:::amen
  g1_2["Un dispositivo con root accede"]:::amen
  g1_3["Sistema operativo sin soporte accede a datos"]:::amen
  g1_4["Una sesión sigue válida con un dispositivo ya comprometido"]:::amen
  g1_5["Una atestación capturada se reenvía"]:::amen
  g1_6["El cliente declara un veredicto íntegro sin prueba"]:::amen
  g1_7["Una señal de riesgo ausente se toma como buena noticia"]:::amen
  g1_8["Un recurso sin clasificar se concede por omisión"]:::amen
  g1_9["Un recurso sensible se sirve con postura débil"]:::amen
  g1_10["Una decisión de postura inventada abre el acceso"]:::amen
  g1_11["Con buena postura se pide un objeto ajeno"]:::amen
  g1_12["La respuesta revela qué señal falló"]:::amen
  g1_13["No se puede demostrar qué se decidió"]:::amen
  g1_14["El registro guarda credenciales o tokens"]:::amen
  g1_15["El reporte recolecta datos personales de más"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14 ~~~ g1_15
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-124 Rev. 2 con el texto del PDF; OWASP MASVS y MASWE con su texto; Play Integrity, fuente no registrada)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-19"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · CM-6"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · CM-7"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · IA-3"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · IA-9"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · PT-2"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · SC-23"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · SI-2"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · SI-4"]:::fund
  g2_14["NIST SP 800-124 Rev. 2"]:::fund
  g2_15["OWASP MASVS · AUTH-1, PRIVACY-1 y MASWE-0051, 0054"]:::fund
  g2_16["Google Play Integrity API (fuente no registrada)"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14 ~~~ g2_15 ~~~ g2_16
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_15 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v15" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_15 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_16 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Reportar** — _¿Qué dice el dispositivo?_<br>Si falla: señales falsas o reproducidas.
- **2 · Verificar** — _¿Es reciente y confiable?_<br>Si falla: decidir con datos viejos o con el silencio como buena noticia.
- **3 · Decidir** — _¿Qué postura exige este recurso?_<br>Si falla: buena postura igual a permiso, o recursos abiertos por omisión.
- **4 · Autorizar** — _¿Puede ver este objeto y sigue siendo confiable?_<br>Si falla: decisiones inventadas, objetos ajenos o sesiones que sobreviven al compromiso.
- **5 · Registrar** — _¿Qué se decidió y sin exponer qué?_<br>Si falla: sin trazabilidad o con secretos en el registro.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Reportar | Desafío de un solo uso y con vencimiento | [Validacion.md#v06](Validacion.md#v06) |
|  | Veredicto de atestación verificado en el servidor | [Validacion.md#v07](Validacion.md#v07) |
|  | Campos de postura mínimos | [Validacion.md#v15](Validacion.md#v15) |
| 2 · Verificar | Antigüedad de la señal | [Validacion.md#v03](Validacion.md#v03) |
|  | Señal ausente cuenta como riesgo | [Validacion.md#v08](Validacion.md#v08) |
|  | Versión mínima del sistema operativo | [Validacion.md#v01](Validacion.md#v01) |
|  | Política ante root o jailbreak | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Decidir | Denegar por defecto | [Validacion.md#v09](Validacion.md#v09) |
|  | Postura exigida según sensibilidad | [Validacion.md#v10](Validacion.md#v10) |
| 4 · Autorizar | Decisión de postura verificable por el backend | [Validacion.md#v11](Validacion.md#v11) |
|  | Autorización por objeto | [Validacion.md#v04](Validacion.md#v04) |
|  | Reevaluación durante la sesión | [Validacion.md#v12](Validacion.md#v12) |
| 5 · Registrar | Respuesta mínima al origen | [Validacion.md#v13](Validacion.md#v13) |
|  | Campos del evento de decisión | [Validacion.md#v14](Validacion.md#v14) |
|  | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Postura falsificada o vencida](Validacion.md#v03) · [Un dispositivo con root accede](Validacion.md#v02) · [Sistema operativo sin soporte accede a datos](Validacion.md#v01) · [Una sesión sigue válida con un dispositivo ya comprometido](Validacion.md#v12) · [Una atestación capturada se reenvía](Validacion.md#v06) · [El cliente declara un veredicto íntegro sin prueba](Validacion.md#v07) · [Una señal de riesgo ausente se toma como buena noticia](Validacion.md#v08) · [Un recurso sin clasificar se concede por omisión](Validacion.md#v09) · [Un recurso sensible se sirve con postura débil](Validacion.md#v10) · [Una decisión de postura inventada abre el acceso](Validacion.md#v11) · [Con buena postura se pide un objeto ajeno](Validacion.md#v04) · [La respuesta revela qué señal falló](Validacion.md#v13) · [No se puede demostrar qué se decidió](Validacion.md#v14) · [El registro guarda credenciales o tokens](Validacion.md#v05) · [El reporte recolecta datos personales de más](Validacion.md#v15)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-124 Rev. 2 con el texto del PDF; OWASP MASVS y MASWE con su texto; Play Integrity, fuente no registrada):** [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-19](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PT-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-23](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-124 Rev. 2](README.md#estándares-y-fundamentos-técnicos) · [OWASP MASVS · AUTH-1, PRIVACY-1 y MASWE-0051, 0054](README.md#estándares-y-fundamentos-técnicos) · [Google Play Integrity API (fuente no registrada)](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | T · Manipulación | Un dispositivo con root intercepta o falsea la llamada local a la API de atestación | No aceptar el resultado local: solo cuenta el veredicto con la firma de la plataforma que el servidor verifica, y lo que no la trae se trata como no atestado | Veredicto de atestación verificado en el servidor | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F08 | S · Suplantación | Un desafío predecible o reutilizable permite presentar una atestación capturada | Emitir un nonce por solicitud, de un solo uso y con vencimiento corto | Desafío de un solo uso y con vencimiento | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Postura falsificada o vencida | Validar origen y frescura de la señal | Antigüedad de la señal | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Un dispositivo con root accede | Política para root y jailbreak | Política ante root o jailbreak | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Una atestación capturada se reenvía desde otro dispositivo o más tarde | Aceptar el veredicto solo con un desafío vigente y no consumido | Desafío de un solo uso y con vencimiento | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | El cliente declara un veredicto íntegro sin prueba verificable | Verificar la firma de la plataforma en el servidor y tratar como no atestado lo que no la trae | Veredicto de atestación verificado en el servidor | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F01 | I · Divulgación de información | El reporte incluye datos personales que el control no necesita | Recolectar solo los campos de postura definidos | Campos de postura mínimos | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F06 | E · Elevación de privilegios | Una señal de riesgo ausente se toma como buena noticia y el dispositivo accede | Tratar la señal ausente como riesgo | Señal ausente cuenta como riesgo | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | Un recurso sin clasificar o sin regla se concede por omisión | Denegar por defecto | Denegar por defecto | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | Un recurso sensible se sirve con la misma postura que uno público | Exigir una postura más fuerte según la sensibilidad | Postura exigida según sensibilidad | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Sistema operativo sin soporte accede a datos | Versión mínima basada en riesgo | Versión mínima del sistema operativo | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Una sesión sigue válida con un dispositivo ya comprometido | Reevaluar la postura mientras la sesión sigue abierta | Reevaluación durante la sesión | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Con buena postura se pide un objeto ajeno | Autorizar cada objeto además de la postura | Autorización por objeto | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | Una decisión de postura inventada, ajena o vencida abre el acceso | Aceptar solo una decisión que el backend pueda verificar | Decisión de postura verificable por el backend | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al origen | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión con ocho campos | Campos del evento de decisión | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio de clasificación.** «Confidencial» si el flujo lleva una credencial o una evidencia que habilita acceso (el token, la atestación del dispositivo); «interno» si solo lleva referencias, versiones o cumplimiento. En el patrón BYOD «Acceso a aplicación mediante contenedor administrado» el reporte de postura no lleva atestación y es interno; aquí lo es confidencial porque la lleva.

**Clasificación de F01.** F01 lleva la referencia del dispositivo y la evidencia de atestación, que el servicio trata como una credencial del dispositivo; pasa de «interno» a «confidencial», igual que F02, que lleva el token. F05 ya era confidencial. Los demás flujos llevan referencias y códigos.

**Correcciones de la revisión v1 de la tanda 2.** F05 pasa de «sin STRIDE» a una fila de Manipulación con parámetro y caso (V07). El desafío se liga al dispositivo que lo pidió (rechazo `desafio_ajeno`, V06), porque la fila de F01 habla de reenviar una atestación desde otro dispositivo. V04 ya no compara un dueño que declara la petición: el simulador registra el dueño de cada objeto en el backend y la petición solo trae el identificador; el sujeto sale de la decisión verificada. Límite que sigue: en el simulador el registro de objetos es un diccionario y el sujeto llega en la petición, así que la autorización real del backend (a partir del token) sigue siendo manual. La vigencia de la señal se aplica solo en datos sensibles (alta y media), como dice el parámetro; en sensibilidad baja alcanza un dispositivo conocido. Se agregaron variantes que ejercen la decisión ligada al sujeto (V11), el nivel alto «atestada y conforme» con un equipo atestado pero no conforme (V10) y la versión mínima en sensibilidad media (V01).

**Filas reasignadas y nuevas.** La fila de F02 «Una sesión sigue válida con un dispositivo ya comprometido» citaba «Antigüedad de la señal» (V03), que mide la vigencia del reporte y no lo que pasa con una sesión abierta; ahora la sostiene «Reevaluación durante la sesión» (V12). La fila de F03 «La respuesta revela por qué falló la validación» y la de F04 «No se puede demostrar qué decisión se tomó y por qué» citaban «Datos excluidos del registro» (V05); ahora las sostienen «Respuesta mínima al origen» (V13) y «Campos del evento de decisión» (V14). «Autorización por objeto» (V04) no tenía ninguna fila STRIDE; ahora sostiene la de F02 sobre el objeto ajeno. F05, F06 y F07 no tenían análisis: F06 y F07 lo tienen ahora y F05 queda declarado sin análisis (ver abajo). F08 es un flujo nuevo (el servicio entrega el desafío a la aplicación). Los IDs de flujos F01 a F07, de nodos, de vistas, de parámetros y de V01 a V05 se conservaron.

### Flujos sin análisis STRIDE

Ninguno. F05 (la aplicación pide la atestación a la plataforma) tenía una razón de «sin STRIDE» que se apoyaba en que es una llamada local dentro de la misma zona; esa zona es no confiable y el flujo es confidencial, así que ahora tiene su fila de Manipulación (V07): un dispositivo con root puede interceptar o falsear la llamada local (OWASP MASWE-0051 lo describe) y por eso solo cuenta la firma de la plataforma que el servidor verifica. Riesgo residual: un dispositivo comprometido de forma que la plataforma no lo detecte seguirá pasando como atestado.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | App y dispositivo → Atestación de integridad | Atestación de plataforma | nonce, integridad, versión | 🔒 confidencial | La aplicación pide la atestación con el desafío que emitió el servidor (F08); lo que se obtiene solo vale cuando el servicio de postura lo verifica (F01). |
| F08 | MDM y servicio de postura → App y dispositivo | Desafío de atestación | challenge_id, nonce, expira_en | 🔒 interno | El nonce lo emite el servidor, es de un solo uso y vence. |
| F01 | App y dispositivo → MDM y servicio de postura | HTTPS con reporte autenticado | device_ref, os_version, compliance, observed_at, atestación | 🔒 confidencial | El servicio valida la firma de la atestación, el desafío, el origen y la frescura; las señales locales no equivalen a una prueba de integridad. |
| F06 | MDM y servicio de postura → Señal de riesgo | Consulta de riesgo | device_id, señales | 🔒 interno | La ausencia de señal se trata como riesgo. |
| F07 | MDM y servicio de postura → Política de acceso | Evaluación de política | recurso, sensibilidad, postura | 🔒 interno | Denegar por defecto; la postura exigida crece con la sensibilidad. |
| F02 | MDM y servicio de postura → Backend de negocio | HTTPS con token y decisión | subject, device_ref, posture_decision, decision_ref | 🔒 confidencial | El backend valida el token, la decisión de postura que pueda verificar y el permiso sobre el objeto. |
| F03 | MDM y servicio de postura → App y dispositivo | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | MDM y servicio de postura → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, subject_ref, decisión, reason_code, versión de política, device_ref, posture_level | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"device_ref": "dev-01", "os_version": 15, "compliance": "compliant", "observed_at": "2030-01-01T00:00:00Z", "atestacion": {"nonce": "n-0001", "veredicto": "ok", "firma": "valida"}, "posture_decision": "allow"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Versión mínima del sistema operativo | `con soporte, por riesgo` | MDM y servicio de postura | [NIST SP 800-124 Rev. 2](https://csrc.nist.gov/pubs/sp/800/124/r2/final) · La tecnología de gestión de movilidad puede limitar o impedir el acceso a los servicios corporativos según la versión del sistema operativo del dispositivo (incluido si tiene root o jailbreak), el fabricante, el modelo o la versión del cliente de gestión (sección 4.2.1.1). Si el usuario no actualiza, el administrador puede aplicar acciones de cumplimiento como bloquear o restringir el acceso a la información corporativa (sección 4.3.6). Cobertura parcial: no fija una versión mínima ni dice cuál; el nivel exacto depende de la sensibilidad del dato y es criterio del patrón (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-2: identificar, informar y corregir los defectos del sistema e instalar las actualizaciones relevantes para la seguridad dentro del plazo que la organización defina. Cobertura parcial: habla de corregir los sistemas de la organización, no de condicionar el acceso según la versión del dispositivo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-6: establecer y documentar los valores de configuración de los componentes con el modo más restrictivo compatible con los requisitos operativos, e implementarlos. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Política ante root o jailbreak | `acceso sensible denegado` | MDM y servicio de postura | [NIST SP 800-124 Rev. 2](https://csrc.nist.gov/pubs/sp/800/124/r2/final) · El root o el jailbreak elude las restricciones de seguridad del sistema; las organizaciones deberían asumir que todos los dispositivos móviles no son confiables, salvo que las hayan asegurado y vigilen su seguridad de forma continua mientras se usan para acceder a aplicaciones o datos corporativos (sección 3.1.7). La gestión puede limitar el acceso según si el dispositivo tiene root o jailbreak (sección 4.2.1.1). Cobertura parcial: no fija qué se niega en cada nivel de sensibilidad; esa gradación es criterio del patrón (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [OWASP MASWE](https://mas.owasp.org/MASWE/MASVS-RESILIENCE/MASWE-0051/) · MASWE-0051: en un dispositivo con root o jailbreak dejan de valer las garantías de aislamiento y permisos de la plataforma; la detección local debería combinarse con atestación verificada por el servidor, porque puede evadirse con herramientas públicas, y la respuesta debería graduarse según el perfil de riesgo de la aplicación. Cobertura parcial: describe la detección en la aplicación, no la decisión del backend; es la razón por la que el patrón no se apoya solo en la señal local (contrastada con el texto de la página de mas.owasp.org, leído el 2026-12-23); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-7: configurar el sistema para que provea solo las capacidades necesarias y prohibir o restringir funciones, puertos, protocolos, software y servicios. Cobertura parcial: no habla del root ni del jailbreak de un dispositivo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Antigüedad de la señal | `15 minutos en datos sensibles` | Backend de negocio | [OWASP MASWE](https://mas.owasp.org/MASWE/MASVS-RESILIENCE/MASWE-0054/) · MASWE-0054: el backend debe verificar la atestación con una comprobación de vigencia antes de confiar en ella; un veredicto sin comprobación de vigencia puede reproducirse. Cobertura parcial: no da un plazo (contrastada con el texto de la página de mas.owasp.org, leído el 2026-12-23); [Google Play Integrity API](https://developer.android.com/google/play/integrity/verdicts) · el servidor compara la marca de tiempo del veredicto con la hora actual y rechaza el que quedó fuera de una ventana permitida que define el desarrollador (página de veredictos). Cobertura parcial: es un ejemplo de una plataforma concreta; el plazo lo elige quien despliega (contrastada con el texto de la página, leído el 2026-12-23; fuente no registrada: developer.android.com no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-4: monitorear el sistema para detectar ataques e indicios de ataque y analizar los eventos detectados. Cobertura parcial: habla de monitoreo en general y no de la vigencia de una señal de postura (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V03 |
| Autorización por objeto | `siempre` | Backend de negocio | [OWASP MASVS](https://mas.owasp.org/MASVS/controls/MASVS-AUTH-1/) · MASVS-AUTH-1: aunque la aplicación use protocolos de autenticación y autorización seguros, la imposición de esos mecanismos debe estar en el servidor remoto. Cobertura parcial: no habla de objetos concretos; la comprobación por objeto es criterio del patrón (contrastada con el texto de la página de mas.owasp.org, leído el 2026-12-23); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: imponer las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema según las políticas de control de acceso aplicables. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros de auditoría deben contener qué ocurrió, cuándo, dónde, su origen, su resultado y la identidad de los sujetos u objetos asociados. Cobertura parcial: dice qué debe contener un registro, no qué excluir; excluir credenciales y tokens es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Desafío de un solo uso y con vencimiento | `un solo uso, 120 segundos` | MDM y servicio de postura | [OWASP MASWE](https://mas.owasp.org/MASWE/MASVS-RESILIENCE/MASWE-0054/) · MASWE-0054: la ausencia de un nonce emitido por el servidor o de una comprobación de vigencia permite reproducir los veredictos; la mitigación es verificar los tokens de atestación en el servidor, ligarlos a un nonce emitido por el servidor y comprobar su vigencia. Cobertura parcial: no dice cuánto dura el nonce ni que sea de un solo uso (contrastada con el texto de la página de mas.owasp.org, leído el 2026-12-23); [Google Play Integrity API](https://developer.android.com/google/play/integrity/standard) · las solicitudes estándar están protegidas contra la reproducción: decodificar varias veces el mismo token devuelve los veredictos vacíos o sin evaluar (página de solicitudes estándar). El hash de la solicitud liga el token a la acción concreta. Cobertura parcial: es el comportamiento de una plataforma; el patrón lo exige como regla del servidor de postura (contrastada con el texto de la página, leído el 2026-12-23; fuente no registrada: developer.android.com no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-23: proteger la autenticidad de las sesiones de comunicación. Cobertura parcial: no habla de atestación ni de nonce (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Veredicto de atestación verificado en el servidor | `servidor` | MDM y servicio de postura | [OWASP MASWE](https://mas.owasp.org/MASWE/MASVS-RESILIENCE/MASWE-0054/) · MASWE-0054: el backend no puede distinguir las solicitudes de dispositivos genuinos de las de entornos con root, emulados o automatizados si no valida la evidencia de atestación; evaluar el veredicto en la aplicación es otra comprobación local que puede evadirse. Cobertura parcial: no hay pruebas del MASTG para esta debilidad todavía (contrastada con el texto de la página de mas.owasp.org, leído el 2026-12-23); [Google Play Integrity API](https://developer.android.com/google/play/integrity/standard) · el servidor de la aplicación envía el token a un servidor de Google Play que lo descifra y verifica, y es ese servidor de la aplicación el que decide cómo proceder según las señales del veredicto (página de solicitudes estándar). Cobertura parcial: describe un servicio concreto (contrastada con el texto de la página, leído el 2026-12-23; fuente no registrada: developer.android.com no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-3: identificar y autenticar de forma única los dispositivos definidos antes de establecer una conexión. Cobertura parcial: no dice cómo se prueba la integridad del dispositivo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Señal ausente cuenta como riesgo | `riesgo` | MDM y servicio de postura | [NIST SP 800-124 Rev. 2](https://csrc.nist.gov/pubs/sp/800/124/r2/final) · Las organizaciones deberían asumir que todos los dispositivos móviles no son confiables salvo que los hayan asegurado y vigilen su seguridad de forma continua mientras acceden a aplicaciones o datos corporativos (sección 3.1.7). Cobertura parcial: habla de dispositivos y no de la ausencia de una señal de riesgo; tratar la ausencia como riesgo es la lectura del patrón (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-4: monitorear el sistema para detectar ataques e indicios de ataque. Cobertura parcial: no dice cómo tratar una señal ausente (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Denegar por defecto | `denegar` | Backend de negocio | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: imponer las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema. Cobertura parcial: no dice que lo no autorizado se deniegue por defecto ni qué hacer con un recurso sin clasificar (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-124 Rev. 2](https://csrc.nist.gov/pubs/sp/800/124/r2/final) · Las organizaciones deberían asumir que los dispositivos móviles no son confiables salvo que los hayan asegurado y vigilen (sección 3.1.7). Cobertura parcial: no trata la clasificación de los recursos (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Postura exigida según sensibilidad | `alta: atestada y conforme; media: conforme; baja: dispositivo conocido` | MDM y servicio de postura | [NIST SP 800-124 Rev. 2](https://csrc.nist.gov/pubs/sp/800/124/r2/final) · La gestión puede limitar o impedir el acceso a los servicios corporativos según el estado del dispositivo (sección 4.2.1.1); las acciones de remediación van de notificar a la persona usuaria a revocar temporalmente el acceso, y las opciones más agresivas son quitar aplicaciones o borrar el dispositivo (sección 4.3.12). Cobertura parcial: no define niveles de sensibilidad ni qué postura exige cada uno (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [OWASP MASWE](https://mas.owasp.org/MASWE/MASVS-RESILIENCE/MASWE-0051/) · MASWE-0051: definir respuestas graduadas ante la detección de un entorno comprometido, desde advertir al usuario hasta restringir funciones sensibles o terminar, según el perfil de riesgo de la aplicación. Cobertura parcial: se refiere a la respuesta de la aplicación (contrastada con el texto de la página de mas.owasp.org, leído el 2026-12-23); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-19: establecer requisitos de configuración, requisitos de conexión y guía de implementación para los dispositivos móviles controlados por la organización, y autorizar su conexión a los sistemas de la organización. Cobertura parcial: habla de dispositivos controlados por la organización y no define la gradación por sensibilidad (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Decisión de postura verificable por el backend | `referencia verificable y con vencimiento` | Backend de negocio | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-9: identificar y autenticar de forma única los servicios definidos antes de establecer comunicaciones con dispositivos, usuarios u otros servicios o aplicaciones. Cobertura parcial: habla de autenticar servicios; que la decisión de postura sea una referencia que el backend pueda verificar es la lectura del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-23: proteger la autenticidad de las sesiones de comunicación. Cobertura parcial: no habla de decisiones de postura (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Reevaluación durante la sesión | `15 minutos` | Backend de negocio | [NIST SP 800-124 Rev. 2](https://csrc.nist.gov/pubs/sp/800/124/r2/final) · Las organizaciones deberían asumir que los dispositivos no son confiables salvo que los hayan asegurado y vigilen su seguridad de forma continua mientras acceden a recursos corporativos (sección 3.1.7). La revocación temporal del acceso puede durar un periodo definido, por ejemplo 24 horas, y restablecerse de forma automática o manual (sección 4.3.12). Cobertura parcial: no fija cada cuánto se reevalúa una sesión abierta (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-4: monitorear el sistema para detectar ataques e indicios de ataque y ajustar el nivel de monitoreo cuando cambia el riesgo. Cobertura parcial: no habla de sesiones abiertas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Respuesta mínima al origen | `solo identificador, decisión y código de motivo` | MDM y servicio de postura | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para las acciones correctivas sin revelar información que pueda explotarse, y mostrarlos solo al personal definido. Cobertura parcial: no habla de servicios de postura; el canal de respuesta es una decisión de diseño (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
| Campos del evento de decisión | `ocho campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros de auditoría deben contener qué ocurrió, cuándo, dónde, su origen, su resultado y la identidad de los sujetos u objetos asociados. Cobertura parcial: no fija una lista de campos para este patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría con el contenido de AU-3 para los tipos de evento definidos. Cobertura parcial: no dice qué decisiones de postura se auditan (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V14 |
| Campos de postura mínimos | `referencia del dispositivo, versión, cumplimiento, hora y veredicto` | MDM y servicio de postura | [NIST SP 800-124 Rev. 2](https://csrc.nist.gov/pubs/sp/800/124/r2/final) · Los sistemas de gestión de movilidad, como la gestión y la defensa contra amenazas móviles, también pueden recolectar información sensible de las personas empleadas; la recolección de datos sin consentimiento puede ser una violación de privacidad, y los servicios de ubicación deberían requerir consentimiento y una descripción de qué información personal puede ver la empresa (sección 3.1.11). Cobertura parcial: no lista qué campos de postura se recolectan (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [OWASP MASVS](https://mas.owasp.org/MASVS/controls/MASVS-PRIVACY-1/) · MASVS-PRIVACY-1: las aplicaciones deberían pedir acceso solo a los datos que necesitan para su funcionalidad y con consentimiento informado, practicando la minimización de datos. Cobertura parcial: habla de la aplicación y no del servicio de postura; el patrón lo aplica al reporte (contrastada con el texto de la página de mas.owasp.org, leído el 2026-12-23); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PT-2: determinar y documentar la autoridad que permite el procesamiento de información personal y restringir ese procesamiento a lo autorizado. Cobertura parcial: no dice qué campos de postura son necesarios (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V15 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; no se leyó la página de csrc.nist.gov de SP 800-53. De NIST SP 800-124 Rev. 2 (mayo de 2023) la página de csrc.nist.gov solo trae el resumen; el texto se leyó en el PDF que enlaza, alojado en nvlpubs.nist.gov, host que no figura en `sources.json` (registra `https://csrc.nist.gov/`), así que cada cláusula lo dice y los enlaces apuntan a csrc.nist.gov. Se leyeron las secciones 3.1.4, 3.1.7, 3.1.11, 4.2.1 a 4.2.3, 4.3.3, 4.3.6, 4.3.9, 4.3.11 y 4.3.12. Esa publicación **no trata la atestación de dispositivos**; para el desafío, la firma y el veredicto el patrón se apoya en OWASP MASWE-0054 y MASWE-0051 (MASVS-RESILIENCE-1), cuyas páginas de mas.owasp.org se leyeron, y en dos páginas de la documentación de Google Play Integrity (developer.android.com, host no registrado), leídas como un ejemplo de una plataforma. De Apple (DeviceCheck y App Attest) no se pudo leer la documentación (la página no entrega texto); MASWE-0054 resume que no atestan la integridad de iOS. Donde la fuente dice «should» o «must», la cláusula lo conserva («debería», «debe»). Los parámetros con un valor numérico o con un mecanismo propio del patrón llevan la etiqueta «hipótesis» aunque la cláusula respalde la parte cualitativa.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Versión mínima del sistema operativo | **Parcial.** SP 800-124 Rev. 2 (4.2.1.1 y 4.3.6) respalda condicionar el acceso a la versión; SI-2 habla de corregir los sistemas de la organización. Ninguna fija una versión mínima: el nivel exacto es criterio |
| Política ante root o jailbreak | **Parcial.** SP 800-124 Rev. 2 (3.1.7 y 4.2.1.1) y MASWE-0051 respaldan no confiar en un dispositivo con root y combinar la detección local con la atestación; no fijan qué se niega por nivel de sensibilidad. CM-7 no habla de root |
| Antigüedad de la señal | **Hipótesis (valor).** MASWE-0054 y la página de veredictos de Play Integrity piden comprobar la vigencia; el plazo de 15 minutos es del laboratorio |
| Autorización por objeto | **Parcial.** MASVS-AUTH-1 pide que la imposición esté en el servidor y AC-3 que se impongan las autorizaciones aprobadas; ninguno habla de objetos. OWASP API1:2023 (Broken Object Level Authorization) se leyó y sostiene el riesgo para el backend que expone una API; se dejó fuera de las citas formales: es una referencia de Seguridad de APIs y el patrón cita MASVS-AUTH-1 |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe contener un registro, no qué excluir |
| Desafío de un solo uso y con vencimiento | **Hipótesis.** MASWE-0054 pide ligar el token a un nonce del servidor y comprobar la vigencia; Play Integrity protege contra la reproducción por su cuenta; SC-23 no habla de atestación. Que sea de un solo uso y dure 120 segundos es criterio del patrón |
| Veredicto de atestación verificado en el servidor | **Parcial.** MASWE-0054 dice que el backend debe validar la evidencia y que evaluar en la aplicación es otra comprobación evadible; Play Integrity describe la verificación en el servidor. IA-3 identifica dispositivos y no prueba su integridad. SP 800-124 Rev. 2 no lo trata |
| Señal ausente cuenta como riesgo | **Parcial.** SP 800-124 Rev. 2 (3.1.7) pide asumir que un dispositivo no es confiable salvo que se vigile; la lectura para una señal ausente es del patrón |
| Denegar por defecto | **Hipótesis.** AC-3 impone las autorizaciones aprobadas pero no dice denegar por defecto; la regla es criterio del patrón |
| Postura exigida según sensibilidad | **Hipótesis.** SP 800-124 Rev. 2 (4.2.1.1 y 4.3.12), MASWE-0051 (respuestas graduadas) y AC-19 respaldan graduar la respuesta; los tres niveles son del laboratorio. AC-19 se refiere a dispositivos controlados por la organización |
| Decisión de postura verificable por el backend | **Hipótesis.** IA-9 y SC-23 hablan de autenticar servicios y sesiones; que la decisión sea una referencia verificable es la lectura del patrón |
| Reevaluación durante la sesión | **Hipótesis (valor).** SP 800-124 Rev. 2 (3.1.7 y 4.3.12) respalda vigilar y revocar de forma temporal; los 15 minutos son del laboratorio. Dentro de la ventana la decisión previa sigue valiendo |
| Respuesta mínima al origen | **Hipótesis.** SI-11 pide mensajes sin información explotable, pero no habla de servicios de postura |
| Campos del evento de decisión | **Hipótesis (valor).** AU-3 y AU-12 dicen qué debe contener un registro y que se genere; los ocho campos son criterio |
| Campos de postura mínimos | **Parcial.** SP 800-124 Rev. 2 (3.1.11), MASVS-PRIVACY-1 y PT-2 respaldan la minimización; la lista de campos es criterio |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Versión mínima del sistema operativo | `con soporte, por riesgo` | exigir versiones con soporte; el nivel exacto depende de la sensibilidad del dato y un dispositivo por debajo del mínimo no accede a datos sensibles | Dispositivos con vulnerabilidades conocidas acceden a datos. | Exigir la última versión deja sin acceso a usuarios legítimos y empuja a evadir el control. | V01 |
| Política ante root o jailbreak | `acceso sensible denegado` | un dispositivo con root o jailbreak no accede a datos sensibles; la política indica qué hacer con el resto | Un dispositivo comprometido lee datos. | Detectar root falla en ambos sentidos (falsos positivos y evasión); por eso se combina con la atestación y hace falta una vía de apelación. | V02 |
| Antigüedad de la señal | `15 minutos en datos sensibles` | la postura tiene una vigencia máxima según la sensibilidad; vencida, equivale a desconocida y se trata como tal | Se decide con una postura vieja y un dispositivo ya comprometido sigue entrando. | Vigencias cortas obligan a reportes frecuentes y gastan batería y datos. | V03 |
| Autorización por objeto | `siempre` | aun con buena postura, el backend autoriza cada objeto que el solicitante pide | La postura buena se toma como permiso y un usuario lee objetos ajenos. | Reglas por objeto añaden desarrollo y pruebas. | V04 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens, el veredicto de atestación completo ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
| Desafío de un solo uso y con vencimiento | `un solo uso, 120 segundos` | el servidor emite un desafío por cada atestación, de un solo uso y con un vencimiento corto; un desafío repetido, vencido, emitido para otro dispositivo o que el servidor no emitió se rechaza | Una atestación capturada se reenvía desde otro dispositivo o más tarde. | Un vencimiento muy corto rechaza atestaciones legítimas en redes lentas; hace falta reintentar con un desafío nuevo. | V06 |
| Veredicto de atestación verificado en el servidor | `servidor` | el servicio de postura valida la firma de la plataforma sobre el veredicto; un veredicto sin firma válida se rechaza y un reporte sin atestación se trata como no atestado | El cliente declara estar íntegro y el servicio le cree. | Depende del servicio de atestación de la plataforma, que puede no estar disponible en todos los dispositivos. | V07 |
| Señal ausente cuenta como riesgo | `riesgo` | un dispositivo sin reporte de postura o sin señal de riesgo no se considera conforme y se le aplica el trato del nivel desconocido | El silencio del servicio de riesgo se toma como buena noticia y un dispositivo sin vigilar accede. | Una caída del servicio de riesgo reduce el acceso a todos; se compensa con un trato graduado por sensibilidad. | V08 |
| Denegar por defecto | `denegar` | un recurso sin clasificar o una postura sin regla aplicable se deniega; la política no concede por omisión | Un recurso nuevo o mal etiquetado queda abierto a cualquier dispositivo. | Un recurso sin clasificar bloquea a los usuarios hasta que alguien lo clasifica; se compensa con un proceso de clasificación ágil. | V09 |
| Postura exigida según sensibilidad | `alta: atestada y conforme; media: conforme; baja: dispositivo conocido` | cuanto más sensible el recurso, más fuerte la postura exigida; la atestación verificada se exige solo en el nivel alto | Un dato crítico se sirve con la misma postura que uno público. | Exigir atestación para todo excluye dispositivos sin servicio de atestación y encarece la experiencia. | V10 |
| Decisión de postura verificable por el backend | `referencia verificable y con vencimiento` | el backend solo acepta una decisión que pueda verificar: emitida por el servicio de postura, ligada al sujeto y al dispositivo y dentro de su vigencia | Una decisión inventada o reutilizada abre el acceso sin pasar por el servicio de postura. | Verificar cada referencia añade una consulta al servicio de postura; se mitiga con vigencias breves y caché corta. | V11 |
| Reevaluación durante la sesión | `15 minutos` | el backend reevalúa la postura al menos cada 15 minutos mientras la sesión sigue abierta; si dejó de ser confiable, se corta el acceso | Una sesión abierta sigue sirviendo datos desde un dispositivo que ya se comprometió. | Reevaluar con demasiada frecuencia carga al servicio de postura y corta sesiones por señales ruidosas. | V12 |
| Respuesta mínima al origen | `solo identificador, decisión y código de motivo` | el rechazo vuelve a la aplicación solo con el identificador de correlación, la decisión y un código de motivo; el detalle queda en el registro | La respuesta enseña a un atacante qué señal de la postura falló y cómo ajustar su emulador. | Un mensaje genérico dificulta que el usuario entienda por qué no entra; se compensa con códigos de motivo documentados. | V13 |
| Campos del evento de decisión | `ocho campos` | cada decisión deja un evento con marca de tiempo, correlación, sujeto, decisión, motivo, versión de política, dispositivo y nivel de postura | No se puede reconstruir por qué un dispositivo entró o se rechazó. | Más campos, más volumen y más datos personales en el registro; los ocho son los mínimos del laboratorio. | V14 |
| Campos de postura mínimos | `referencia del dispositivo, versión, cumplimiento, hora y veredicto` | el reporte de postura lleva solo lo necesario para decidir; no incluye ubicación, contactos ni inventario de aplicaciones personales | El servicio de postura acumula datos personales que nadie necesita y la gente rechaza el control. | Recolectar menos limita las señales de riesgo disponibles; el inventario de aplicaciones puede ser necesario en algunos perfiles y se justifica aparte. | V15 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| MDM y servicio de postura | [Parámetros del componente](config.yaml) | [Versión mínima del sistema operativo](Validacion.md#v01)<br>[Política ante root o jailbreak](Validacion.md#v02)<br>[Desafío de un solo uso y con vencimiento](Validacion.md#v06)<br>[Veredicto de atestación verificado en el servidor](Validacion.md#v07)<br>[Señal ausente cuenta como riesgo](Validacion.md#v08)<br>[Postura exigida según sensibilidad](Validacion.md#v10)<br>[Respuesta mínima al origen](Validacion.md#v13)<br>[Campos de postura mínimos](Validacion.md#v15) |
| Backend de negocio | [Parámetros del componente](config.yaml) | [Antigüedad de la señal](Validacion.md#v03)<br>[Autorización por objeto](Validacion.md#v04)<br>[Denegar por defecto](Validacion.md#v09)<br>[Decisión de postura verificable por el backend](Validacion.md#v11)<br>[Reevaluación durante la sesión](Validacion.md#v12) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v05)<br>[Campos del evento de decisión](Validacion.md#v14) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado. El script define las verificaciones de las reglas, de parámetro a caso y de coherencia. |
| [`pruebas/test_movil_simulado.py`](pruebas/test_movil_simulado.py) | Escrito a mano, no generado. Levanta un servicio de postura y backend simulado en 127.0.0.1 que lee `config.yaml`: emite el desafío ligado al dispositivo que lo pidió, verifica una firma que es solo un texto, consume el desafío, filtra los campos de postura, decide con la señal ausente o vencida (esta última solo en datos sensibles), la versión mínima, el root, la sensibilidad y el denegar por defecto, emite una referencia con vencimiento, la verifica contra el sujeto y el dispositivo, autoriza por objeto con el dueño que fija el registro del backend y deja un evento de decisión. Los dispositivos, versiones, firmas, personas y reloj son inventados y viven en memoria. Comprueba por HTTP el criterio de V01 a V15; cada prueba exige que las variantes defectuosas (versión mínima nula, root permitido, vigencia sin límite, autorización por objeto desactivada, exclusiones del registro quitadas, desafío reutilizable, sin vencimiento o aceptado desde otro dispositivo, veredicto evaluado en el cliente, señal ausente ignorada, recursos abiertos por omisión, postura débil para datos altos o medios, decisión sin verificar, ventana de reevaluación sin límite, respuesta con detalle, eventos con campos de menos y recolección de datos personales) incumplan el criterio del caso. | Propuesto, sintético, no ejecutado. Es un modelo de comportamiento, no un MDM ni un servicio de atestación. Ninguna prueba ejecuta una acción sobre un dispositivo real. |

Casos que siguen en parte manuales contra un entorno real (modo «Parcial»): la lectura real de la versión, el root y la atestación en un dispositivo (V01, V02, V06 y V07), la verificación criptográfica real de la cadena de la plataforma (V07), los relojes reales (V03 y V12), la autorización real del backend (V04), el canal real entre el servicio de postura y el backend (V11), la revocación real de tokens (V12), el catálogo de recursos y su clasificación (V09 y V10), el servicio de riesgo (V08), lo que recolecta de verdad el agente (V15) y el registro y la respuesta reales (V05, V13 y V14). No se ejecutó nada contra un entorno real.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_movil_simulado.py -v   # offline, simulador en 127.0.0.1
```

## Operación y escenarios de fallo

- Servicio de postura caído: acceso reducido según sensibilidad, no abierto; la señal ausente cuenta como riesgo (V08).
- Atestación no disponible en el dispositivo o en la plataforma: el reporte vale como no atestado y solo sirve para recursos de sensibilidad media o baja (V07 y V10).
- Falso positivo de root: proceso de apelación con revisión manual; la detección falla en ambos sentidos.
- Desafío vencido por una red lenta: la aplicación pide uno nuevo y reintenta.
- Dispositivo comprometido con la decisión aún vigente: la ventana de reevaluación acota el tiempo de exposición (V12); no lo elimina.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; NIST SP 800-124 Rev. 2 con el PDF que enlaza su página de csrc.nist.gov, alojado en nvlpubs.nist.gov (host no registrado en `sources.json`; ver «Qué respalda cada cita y qué falta»); OWASP MASVS y MASWE con el texto de sus páginas; Play Integrity con dos páginas de developer.android.com (host no registrado). SP 800-124 Rev. 2 no trata la atestación. La documentación de Apple (DeviceCheck y App Attest) no se pudo leer.
- **Valores:** los 15 minutos de vigencia y de reevaluación, los 120 segundos del desafío, la versión 14 y la matriz de sensibilidad son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo y no toca ningún dispositivo. La «firma» del simulador es un texto, no criptografía.
- **Atestación:** no prueba que el dispositivo esté libre de malware, solo lo que la plataforma verifica (arranque, imagen del sistema, aplicación); en iOS, DeviceCheck y App Attest no atestan la integridad del sistema (MASWE-0054). Un dispositivo comprometido de una forma que la plataforma no ve pasa como atestado.
- **Ventana de reevaluación:** dentro de la ventana, una decisión ya emitida sigue valiendo aunque la postura haya cambiado.
- **Dependencia de otros dominios:** la identidad y el token de la persona usuaria, su validación y su vínculo con el dispositivo (dominio 04) no se modelan aquí; el backend recibe un sujeto ya autenticado. La inscripción, el parcheo y el borrado del dispositivo son del ciclo de vida de la capacidad.
- **OSA:** ver «Estándares y fundamentos técnicos».
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Definir la postura mínima por sensibilidad de recurso y clasificar los recursos.
2. Integrar la atestación de cada plataforma con un desafío del servidor y verificar el veredicto en el servidor.
3. Decidir con la señal ausente o vencida como riesgo y denegar lo que no se pueda clasificar.
4. Emitir decisiones verificables y de vigencia corta; autorizar por objeto en el backend.
5. Recolectar solo los campos de postura necesarios y acordarlo con quien represente a las personas usuarias.
6. Definir la respuesta al origen y los ocho campos del evento, sin credenciales ni tokens.
7. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-3, AC-19, AU-3, AU-12, CM-6, CM-7, IA-3, IA-9, PT-2, SC-23, SI-2, SI-4 y SI-11. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov no se leyó.
- [NIST SP 800-124 Rev. 2](https://csrc.nist.gov/pubs/sp/800/124/r2/final): Guidelines for Managing the Security of Mobile Devices in the Enterprise (mayo de 2023). La página de csrc.nist.gov se leyó (resumen); el texto de las secciones 3.1.4, 3.1.7, 3.1.11, 4.2.1 a 4.2.3, 4.3.3, 4.3.6, 4.3.9, 4.3.11 y 4.3.12 se leyó en el PDF que enlaza, alojado en nvlpubs.nist.gov (host no registrado). No trata la atestación.
- [OWASP MASVS](https://mas.owasp.org/MASVS/controls/MASVS-AUTH-1/): MASVS-AUTH-1, MASVS-PRIVACY-1 y MASVS-RESILIENCE-1 (texto de la página, leído el 2026-12-23).
- [OWASP MASWE-0054](https://mas.owasp.org/MASWE/MASVS-RESILIENCE/MASWE-0054/) (Device Attestation Not Implemented) y [MASWE-0051](https://mas.owasp.org/MASWE/MASVS-RESILIENCE/MASWE-0051/) (Root/Jailbreak Detection Not Implemented): texto de la página leído el 2026-12-23. El MASTG no tiene pruebas todavía para MASWE-0054.
- [Google Play Integrity API: solicitudes estándar](https://developer.android.com/google/play/integrity/standard) y [veredictos](https://developer.android.com/google/play/integrity/verdicts): texto leído el 2026-12-23. **Fuente no registrada**: developer.android.com no figura en `sources.json`. Sirve de ejemplo de una plataforma; no es la única.
- [OWASP API Security Top 10 2023, API1](https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/): leído el 2026-12-23 en [api-security.owasp.org](https://api-security.owasp.org/editions/2023/en/0xa1-broken-object-level-authorization), a donde redirige ese enlace (HTTP 308). Sostiene la autorización por objeto del backend; no se usa como cita formal de este patrón.
- [OSA SP-015 Secure Remote Working](../../../../osa/patterns/sp-015.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-015/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)), [SP-003 Privacy Mobile Device](../../../../osa/patterns/sp-003.md), [SP-024 iPhone](../../../../osa/patterns/sp-024.md) y [SP-050 Mobile Security Architecture](../../../../osa/patterns/sp-050.md): no hay una tarjeta de OSA sobre acceso condicionado por postura; estas cuatro listan amenazas con controles NIST, sin cláusulas. Correspondencia: SP-015 T-RW-008 (acceso desde dispositivos no conformes o con jailbreak; CM-06, AC-19, IA-02, CA-07) con «Política ante root o jailbreak» (V02), «Versión mínima del sistema operativo» (V01) y «Postura exigida según sensibilidad» (V10); SP-024 T-IP-003 (jailbreak que elude el modelo de seguridad de iOS) y SP-050 T-MS-007 (root o jailbreak que socava las garantías de la plataforma; SI-06, SI-07, CM-14, SC-12) con V02; SP-003 T-PM-006 (monitoreo excesivo del MDM a las personas empleadas) con «Campos de postura mínimos» (V15). Sin correspondencia con V03, V04, V05, V06, V07, V08, V09, V11, V12, V13 y V14: OSA no trata la atestación con desafío ni la decisión verificable.
- Los demás valores (vigencias, plazo del desafío, versión mínima del laboratorio, niveles de sensibilidad, campos del evento) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
