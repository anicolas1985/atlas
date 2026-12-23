# Publicación de servicio mediante proxy de borde

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Un servicio se publica solo a través de un proxy de borde que valida lo que entra, y el backend no es alcanzable directamente.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-23, controles NIST SP 800-53 contrastados con el catálogo OSCAL 5.2.0; RFC 7239, 9110 y 9112 y NIST SP 800-41 Rev.1 leídos en su texto; tarjeta OSA SP-016 leída por un agente (ola 6, tanda 2); sin revisión humana ni revisión independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Puertos públicos mínimos, validación de host y ruta en el borde, backend accesible solo desde el proxy y administración separada |
| Cobertura de la ola 6 | Además del alcance original: rutas y hosts publicados en lista, encabezados de identidad y dirección del cliente fijados por el proxy, longitud ambigua del mensaje (contrabando de peticiones), tope de la línea de petición, modo del WAF, autenticación y cifrado hacia el backend, salida del balanceo por salud, encabezados de respuesta que revelan el backend, respuesta de error mínima y campos del evento |
| Fuera de alcance | Seguridad de la aplicación, protección DDoS y cuotas (patrón «Cuotas de costo en borde y aplicación»), versión mínima de TLS y validación de nombre (patrón de comunicaciones seguras, dominio 07) y endurecimiento del host del proxy |

## Aplicabilidad

**Úsalo cuando:** los servicios se exponen directamente a Internet o el backend acepta tráfico desde cualquier origen.

**No lo uses (o adáptalo) cuando:** el servicio no se publica.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un servicio interno se publica abriendo su puerto al mundo. Los escáneres lo encuentran en minutos, explotan una versión vieja y entran. Además, por el mismo puerto se alcanzaba la consola de administración.

**La idea.** Un proxy inverso es lo único visible: expone el puerto 443, valida host, ruta y TLS, y elimina encabezados de identidad que el cliente podría falsificar. El backend solo acepta tráfico del proxy y la administración usa una red distinta.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El cliente llega al proxy de borde**

El proxy termina TLS y presenta el servicio; el origen no se expone.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph EXT["Cliente externo<br/>&nbsp;"]
  A["👤 Cliente externo<br/>no confiable"]
 end
 subgraph BOR["Borde (DMZ)<br/>&nbsp;"]
  B["🛡️ Proxy inverso y firewall<br/>host, ruta, TLS, reglas"]
  TLS["🔒 Terminación TLS"]
 end
 A -->|"F01 · solicitud pública"| TLS
 B -->|"F03 · resultado"| A
 style EXT fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style BOR fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Cliente externo → Terminación TLS | HTTPS público | host, method, path, headers, source_ref | 🔒 interno | El borde valida host, ruta, longitud y reglas de exposición, elimina encabezados de identidad del cliente y fija la dirección de origen. |
| F03 | Proxy inverso y firewall → Cliente externo | Respuesta por canal autenticado | status, correlation_id, decisión | 🔒 interno | El cliente recibe solo el código HTTP, el correlation_id y la decisión; el motivo queda en el registro. |

**2. El borde filtra**

Reglas de firewall y WAF antes de reenviar al servicio.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph BOR["Borde (DMZ)<br/>&nbsp;"]
  B["🛡️ Proxy inverso y firewall<br/>host, ruta, TLS, reglas"]
  WAF{{"🛡️ Reglas WAF"}}
  TLS["🔒 Terminación TLS"]
 end
 TLS -->|"F05 · tráfico descifrado"| B
 B -->|"F06 · inspección de reglas"| WAF
 style BOR fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Terminación TLS → Proxy inverso y firewall | Tráfico interno | petición | 🔒 interno | Se descifra solo en el borde |
| F06 | Proxy inverso y firewall → Reglas WAF | Inspección | petición, reglas | 🔒 interno | Se bloquea lo que coincide con una firma de las reglas del WAF. |

**3. El servicio responde solo al proxy**

El servicio acepta tráfico únicamente del proxy y reporta su estado.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph BOR["Borde (DMZ)<br/>&nbsp;"]
  B["🛡️ Proxy inverso y firewall<br/>host, ruta, TLS, reglas"]
 end
 subgraph APP["Servicio de aplicación<br/>&nbsp;"]
  C[("⚙️ Servicio de aplicación<br/>solo acepta al proxy")]
  SAL{{"🩺 Verificación de salud"}}
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · solicitud al backend 🔒"| C
 C -->|"F09 · respuesta del backend"| B
 C -->|"F07 · estado del servicio"| SAL
 B -.->|"F04 · decisión y correlación"| L
 style BOR fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style APP fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Proxy inverso y firewall → Servicio de aplicación | HTTPS con TLS mutuo hacia el backend | route, request_id, upstream | 🔒 confidencial | El backend acepta solo al proxy, que se identifica con su certificado, y el tráfico va cifrado. |
| F09 | Servicio de aplicación → Proxy inverso y firewall | HTTPS con TLS mutuo desde el backend | status, server, via, body | 🔒 interno | El proxy reemplaza o elimina los encabezados que identifican al backend antes de responder al cliente. |
| F07 | Servicio de aplicación → Verificación de salud | Chequeo de salud | estado | 🔒 interno | El borde saca del balanceo a un backend que falla la verificación de salud varias veces seguidas. |
| F04 | Proxy inverso y firewall → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, subject_ref, decisión, reason_code, versión de política, route_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |

**4. La administración usa otra red**

La consola del proxy no es alcanzable por la interfaz pública; el cambio de una regla deja rastro.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph BOR["Borde (DMZ)<br/>&nbsp;"]
  B["🛡️ Proxy inverso y firewall<br/>host, ruta, TLS, reglas"]
 end
 subgraph ADM["Administración<br/>&nbsp;"]
  ADMN["👤 Administrador<br/>red de administración"]
 end
 ADMN -.->|"F08 · administración del proxy"| B
 style BOR fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style ADM fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Administrador → Proxy inverso y firewall | Consola de administración por la red de administración | identidad del administrador, cambio de regla | 🔒 interno | Solo se acepta desde la red de administración, no desde la interfaz pública; el cambio queda registrado. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación · ⬜ Observabilidad · 🟨 Gobierno y decisión. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F09 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Cliente externo<br/>no confiable
 participant n_B as 🛡️ Proxy inverso y firewall<br/>host, ruta, TLS, reglas
 participant n_WAF as 🛡️ Reglas WAF
 participant n_TLS as 🔒 Terminación TLS
 participant n_C as ⚙️ Servicio de aplicación<br/>solo acepta al proxy
 participant n_SAL as 🩺 Verificación de salud
 participant n_L as 🗄️ Registro protegido
 participant n_ADMN as 👤 Administrador<br/>red de administración
 rect rgb(224,242,254)
 Note over n_A,n_TLS: 1. El cliente llega al proxy de borde
 n_A->>n_TLS: F01 · solicitud pública
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_TLS: 2. El borde filtra
 n_TLS->>n_B: F05 · tráfico descifrado
 n_B->>n_WAF: F06 · inspección de reglas
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. El servicio responde solo al proxy
 n_B->>n_C: F02 · solicitud al backend 🔒
 n_C->>n_B: F09 · respuesta del backend
 n_C->>n_SAL: F07 · estado del servicio
 n_B-->>n_L: F04 · decisión y correlación
 end
 rect rgb(245,243,255)
 Note over n_B,n_ADMN: 4. La administración usa otra red
 n_ADMN-->>n_B: F08 · administración del proxy
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una petición

El cliente llega solo al puerto 443 del borde (F01); los demás puertos están cerrados. El proxy termina TLS (F05) y valida la petición antes de reenviarla: rechaza un Host ausente, duplicado o no publicado, una línea de petición mayor que el máximo, una longitud ambigua (Content-Length junto con Transfer-Encoding) y lo que coincide con una regla del WAF (F06), y solo reenvía las rutas de una lista. Elimina los encabezados de identidad del cliente y fija la dirección de origen con la que observa en la conexión. Hacia el backend va por TLS con el certificado del proxy, y el backend rechaza lo que no venga de él, aunque use su dirección (F02). El proxy elige un backend sano y saca del balanceo al que falla la verificación de salud varias veces seguidas (F07). La respuesta del backend (F09) vuelve al cliente sin su versión ni sus nombres internos (F03); un rechazo trae solo el código, el correlation_id y la decisión. Cada decisión deja un evento con siete campos (F04). La administración del proxy usa otra red y deja rastro de cada cambio (F08). Todos los valores son hipótesis de laboratorio.

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Exponer lo mínimo"]
  direction TB
  sp1[" "]:::sep
  c1_1["Puertos públicos mínimos"]:::ctl
  c1_2["Rutas publicadas explícitas"]:::ctl
  c1_3["Host permitido"]:::ctl
  c1_4["Red de administración separada"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3 ~~~ c1_4
 end
 subgraph S2["2 · Validar la petición"]
  direction TB
  sp2[" "]:::sep
  c2_1["Encabezados de identidad del cliente eliminados"]:::ctl
  c2_2["Dirección del cliente fijada por el proxy"]:::ctl
  c2_3["Longitud de mensaje ambigua"]:::ctl
  c2_4["Tamaño máximo de la línea de petición"]:::ctl
  c2_5["Modo del WAF"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3 ~~~ c2_4 ~~~ c2_5
 end
 subgraph S3["3 · Proteger el backend"]
  direction TB
  sp3[" "]:::sep
  c3_1["Backend accesible solo desde el proxy"]:::ctl
  c3_2["Autenticación del proxy ante el backend"]:::ctl
  c3_3["Reenvío cifrado al backend"]:::ctl
  c3_4["Salida del balanceo por salud"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3 ~~~ c3_4
 end
 subgraph S4["4 · Responder y registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Encabezados que revelan el backend"]:::ctl
  c4_2["Respuesta de error mínima"]:::ctl
  c4_3["Datos excluidos del registro"]:::ctl
  c4_4["Campos del evento del borde"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3 ~~~ c4_4
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c1_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c2_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c2_5 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c3_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v16" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v17" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Se expone un puerto o un servicio innecesario"]:::amen
  g1_2["El cliente envía encabezados de identidad falsos"]:::amen
  g1_3["Se publican rutas internas o de administración"]:::amen
  g1_4["Una petición con otro Host llega a un servicio no previsto"]:::amen
  g1_5["Contrabando de peticiones por longitud ambigua"]:::amen
  g1_6["Acceso directo al backend que se salta el borde"]:::amen
  g1_7["Un tercero se hace pasar por el proxy"]:::amen
  g1_8["La respuesta revela el software y los nombres internos"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; RFC y SP 800-41r1 con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SC-7"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SC-7(5)"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SC-7(15)"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CM-7"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AC-17"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · IA-3"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · SC-8"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · SI-10"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · SI-15"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_13["NIST SP 800-41 Rev.1 · firewalls y proxies (2.1.4, 4 y 4.2)"]:::fund
  g2_14["RFC 9110 (Host y Via), RFC 9112 (longitud del mensaje) y RFC 7239 (Forwarded)"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Exponer lo mínimo** — _¿Qué es visible y qué se publica?_<br>Si falla: superficie innecesaria o rutas internas expuestas.
- **2 · Validar la petición** — _¿La petición es válida y confiable?_<br>Si falla: contrabando, identidad o dirección falsas, o ataques conocidos.
- **3 · Proteger el backend** — _¿Se puede saltar el borde o espiar el camino?_<br>Si falla: acceso directo, suplantación del proxy o tráfico expuesto.
- **4 · Responder y registrar** — _¿Qué se dice al cliente y qué queda como evidencia?_<br>Si falla: fuga de información o sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Exponer lo mínimo | Puertos públicos mínimos | [Validacion.md#v01](Validacion.md#v01) |
|  | Rutas publicadas explícitas | [Validacion.md#v06](Validacion.md#v06) |
|  | Host permitido | [Validacion.md#v07](Validacion.md#v07) |
|  | Red de administración separada | [Validacion.md#v03](Validacion.md#v03) |
| 2 · Validar la petición | Encabezados de identidad del cliente eliminados | [Validacion.md#v05](Validacion.md#v05) |
|  | Dirección del cliente fijada por el proxy | [Validacion.md#v13](Validacion.md#v13) |
|  | Longitud de mensaje ambigua | [Validacion.md#v09](Validacion.md#v09) |
|  | Tamaño máximo de la línea de petición | [Validacion.md#v10](Validacion.md#v10) |
|  | Modo del WAF | [Validacion.md#v11](Validacion.md#v11) |
| 3 · Proteger el backend | Backend accesible solo desde el proxy | [Validacion.md#v02](Validacion.md#v02) |
|  | Autenticación del proxy ante el backend | [Validacion.md#v08](Validacion.md#v08) |
|  | Reenvío cifrado al backend | [Validacion.md#v15](Validacion.md#v15) |
|  | Salida del balanceo por salud | [Validacion.md#v12](Validacion.md#v12) |
| 4 · Responder y registrar | Encabezados que revelan el backend | [Validacion.md#v14](Validacion.md#v14) |
|  | Respuesta de error mínima | [Validacion.md#v16](Validacion.md#v16) |
|  | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
|  | Campos del evento del borde | [Validacion.md#v17](Validacion.md#v17) |

**Riesgos cubiertos:** [Se expone un puerto o un servicio innecesario](Validacion.md#v01) · [El cliente envía encabezados de identidad falsos](Validacion.md#v05) · [Se publican rutas internas o de administración](Validacion.md#v06) · [Una petición con otro Host llega a un servicio no previsto](Validacion.md#v07) · [Contrabando de peticiones por longitud ambigua](Validacion.md#v09) · [Acceso directo al backend que se salta el borde](Validacion.md#v02) · [Un tercero se hace pasar por el proxy](Validacion.md#v08) · [La respuesta revela el software y los nombres internos](Validacion.md#v14)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; RFC y SP 800-41r1 con su texto):** [NIST SP 800-53 Rev.5 · SC-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-7(5)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-7(15)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-17](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-15](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-41 Rev.1 · firewalls y proxies (2.1.4, 4 y 4.2)](README.md#estándares-y-fundamentos-técnicos) · [RFC 9110 (Host y Via), RFC 9112 (longitud del mensaje) y RFC 7239 (Forwarded)](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Se expone un puerto o un servicio innecesario que un escáner encuentra y explota | Solo el puerto de HTTPS está abierto | Puertos públicos mínimos | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | El cliente envía encabezados de identidad falsos | El proxy elimina los encabezados de identidad del cliente | Encabezados de identidad del cliente eliminados | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Se publican rutas internas o de administración | El proxy reenvía solo las rutas de una lista | Rutas publicadas explícitas | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Una petición con otro Host se enruta a un servicio no previsto | Solo se atienden los nombres de host publicados | Host permitido | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Una petición escondida dentro de otra salta las reglas del borde (contrabando de peticiones) | Se rechaza la petición con longitud ambigua | Longitud de mensaje ambigua | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F01 | D · Denegación de servicio | Una línea de petición enorme agota la memoria del proxy o del backend | Tope de la línea de petición con 414 | Tamaño máximo de la línea de petición | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | El cliente falsifica su dirección de origen en un encabezado de reenvío | El proxy fija la dirección que observa en la conexión | Dirección del cliente fijada por el proxy | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F06 | E · Elevación de privilegios | Un cliente explota una falla conocida de la aplicación con una petición con firma conocida | Las reglas del WAF bloquean lo que coincide con una firma | Modo del WAF | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Acceso directo al backend que se salta el borde | Backend solo desde el proxy | Backend accesible solo desde el proxy | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F02 | S · Suplantación | Un tercero se hace pasar por el proxy | El backend exige el certificado del proxy | Autenticación del proxy ante el backend | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F02 | I · Divulgación de información | Quien llega a la red interna lee o modifica el tráfico entre el proxy y el backend | TLS obligatorio hacia el backend | Reenvío cifrado al backend | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F09 | I · Divulgación de información | La respuesta del backend revela su software o sus nombres internos | El proxy reemplaza o elimina Server y los nombres del Via | Encabezados que revelan el backend | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F07 | D · Denegación de servicio | Un backend enfermo sigue recibiendo tráfico y falla para todos | Salida del balanceo tras fallos consecutivos de salud | Salida del balanceo por salud | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F08 | E · Elevación de privilegios | Un atacante alcanza la consola de administración por el camino público | La administración solo es alcanzable por una red separada | Red de administración separada | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F08 | R · Repudio | Un cambio de regla del proxy no deja rastro de quién lo hizo | Evento por decisión con la referencia del origen | Campos del evento del borde | [V17](Validacion.md#v17) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta de error revela qué regla saltó o qué ruta interna existe | Respuesta de error genérica; el detalle solo en el registro | Respuesta de error mínima | [V16](Validacion.md#v16) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión con siete campos | Campos del evento del borde | [V17](Validacion.md#v17) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio por flujo.** Ocho de los nueve flujos llevan análisis STRIDE. F01 cruza el límite de la zona no confiable; F02 y F09 cruzan hacia el backend; F06 es la decisión del WAF; F07 decide qué backend recibe tráfico; F08 es administrativo; F03 y F04 llevan lo que se dice al cliente y lo que prueba la decisión. F05 se declara sin análisis.

**Etiquetas STRIDE.** F01 mezcla cuatro categorías porque es el flujo de entrada: elevación (puertos, rutas y exploits), suplantación (identidad y dirección falsas), manipulación (Host y contrabando) y denegación (línea enorme). La fila de F01 «Se publican rutas internas o de administración» citaba «Red de administración separada» (V03), que protege la consola y no decide qué rutas se publican; ahora la sostiene «Rutas publicadas explícitas» (V06), y V03 pasó a F08, el flujo de administración. La fila de F01 «El cliente envía encabezados de identidad falsos» citaba «Puertos públicos mínimos» (V01), que no tiene relación con los encabezados; ahora la sostiene «Encabezados de identidad del cliente eliminados» (V05) y V01 tiene su propia fila. La fila de F02 «Un tercero se hace pasar por el proxy» citaba «Backend accesible solo desde el proxy» (V02), que decide por origen y no autentica; ahora la sostiene «Autenticación del proxy ante el backend» (V08). La fila de F03 «La respuesta revela por qué falló la validación» citaba «Datos excluidos del registro» (V04), que trata del registro; ahora la sostiene «Respuesta de error mínima» (V16). La de F04 «No se puede demostrar qué decisión se tomó y por qué» pasó de V04 a «Campos del evento del borde» (V17); V04 sigue con la fila sobre credenciales y tokens. En el diagrama de etapas, «Red de administración separada» pasó de «Validar» a «Exponer lo mínimo», que es donde actúa. Los IDs F01 a F07 y V01 a V04 se conservaron; F08, F09 y V05 a V17 son nuevos.

### Flujos sin análisis STRIDE

- **F05 (terminación TLS hacia el motor de reglas del proxy):** ocurre dentro del proxy, sin cruzar un límite de confianza ni tocar identidad, secretos o administración. Riesgo residual: quien comprometa el host del proxy ve el tráfico descifrado y las claves; el endurecimiento del host está fuera de alcance.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Cliente externo → Terminación TLS | HTTPS público | host, method, path, headers, source_ref | 🔒 interno | El borde valida host, ruta, longitud y reglas de exposición, elimina encabezados de identidad del cliente y fija la dirección de origen. |
| F05 | Terminación TLS → Proxy inverso y firewall | Tráfico interno | petición | 🔒 interno | Se descifra solo en el borde |
| F06 | Proxy inverso y firewall → Reglas WAF | Inspección | petición, reglas | 🔒 interno | Se bloquea lo que coincide con una firma de las reglas del WAF. |
| F02 | Proxy inverso y firewall → Servicio de aplicación | HTTPS con TLS mutuo hacia el backend | route, request_id, upstream | 🔒 confidencial | El backend acepta solo al proxy, que se identifica con su certificado, y el tráfico va cifrado. |
| F09 | Servicio de aplicación → Proxy inverso y firewall | HTTPS con TLS mutuo desde el backend | status, server, via, body | 🔒 interno | El proxy reemplaza o elimina los encabezados que identifican al backend antes de responder al cliente. |
| F07 | Servicio de aplicación → Verificación de salud | Chequeo de salud | estado | 🔒 interno | El borde saca del balanceo a un backend que falla la verificación de salud varias veces seguidas. |
| F08 | Administrador → Proxy inverso y firewall | Consola de administración por la red de administración | identidad del administrador, cambio de regla | 🔒 interno | Solo se acepta desde la red de administración, no desde la interfaz pública; el cambio queda registrado. |
| F03 | Proxy inverso y firewall → Cliente externo | Respuesta por canal autenticado | status, correlation_id, decisión | 🔒 interno | El cliente recibe solo el código HTTP, el correlation_id y la decisión; el motivo queda en el registro. |
| F04 | Proxy inverso y firewall → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, subject_ref, decisión, reason_code, versión de política, route_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"host": "servicio.lab.example", "method": "GET", "path": "/api/v1", "request_id": "R-01", "upstream": "backend-lab"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Puertos públicos mínimos | `443` | Proxy inverso y firewall | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7: monitorear y controlar las comunicaciones en las interfaces externas administradas del sistema, implementar subredes para los componentes de acceso público separadas de las redes internas y conectarse a redes externas solo mediante interfaces administradas. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-7: configurar el sistema para ofrecer solo las capacidades definidas y prohibir o restringir las funciones, puertos, protocolos y servicios que defina la organización. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-41 Rev.1](https://csrc.nist.gov/pubs/sp/800/41/r1/final) · los firewalls deberían bloquear todo el tráfico entrante y saliente que la política no haya permitido expresamente (denegar por defecto), y la denegación por defecto es más segura que permitir todo lo que no está prohibido (sección 4); la política de denegar por defecto debería aplicarse al tráfico TCP y UDP entrante (sección 4.1.3). (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; de la página de csrc.nist.gov solo se leyó el resumen) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Backend accesible solo desde el proxy | `solo proxy` | Servicio de aplicación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7: implementar subredes para los componentes de acceso público separadas de las redes internas y conectarse a redes externas solo mediante interfaces administradas. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-41 Rev.1](https://csrc.nist.gov/pubs/sp/800/41/r1/final) · un proxy de aplicación hace de intermediario entre dos hosts y nunca permite una conexión directa entre ellos; cada conexión exitosa crea dos conexiones separadas, una entre el cliente y el proxy y otra entre el proxy y el destino real (sección 2.1.4); un firewall o proxy de aplicación entrante delante de un servidor puede protegerlo mejor de lo que él mismo se protege (sección 4.2). Cobertura parcial: no dice que el destino rechace lo que no venga del proxy. (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; de la página de csrc.nist.gov solo se leyó el resumen) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Red de administración separada | `separada` | Proxy inverso y firewall | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-17: establecer y documentar restricciones de uso, requisitos de configuración y de conexión y guía de implementación para cada tipo de acceso remoto permitido, y autorizarlo antes de permitir las conexiones. Cobertura parcial: no exige una red separada. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7(15): encaminar los accesos privilegiados por red a través de una interfaz dedicada y administrada, para el control de acceso y la auditoría. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-41 Rev.1](https://csrc.nist.gov/pubs/sp/800/41/r1/final) · la mayoría de los firewalls permiten restringir quién puede cambiar el conjunto de reglas, y algunos incluso las direcciones desde las que se pueden hacer esos cambios; esas restricciones deberían usarse cuando sea posible (sección 5.5). (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; de la página de csrc.nist.gov solo se leyó el resumen) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: asegurar que los registros contienen qué ocurrió, cuándo, dónde, el origen, el resultado y la identidad asociada. Cobertura parcial: dice qué debe contener un registro, no qué excluir. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Encabezados de identidad del cliente eliminados | `se eliminan en el borde` | Proxy inverso y firewall | [RFC 7239](https://www.rfc-editor.org/rfc/rfc7239) · el encabezado Forwarded no es confiable, porque cada nodo del camino, incluido el cliente que hace la petición, puede modificarlo por error o con mala intención (sección 8.1). Cobertura parcial: trata de Forwarded; los encabezados de identidad propios de cada organización no se leyeron en ninguna fuente. (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json solo registra otros RFC); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-10: verificar la validez de las entradas de información que defina la organización. Cobertura parcial: es general. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Rutas publicadas explícitas | `lista explícita` | Proxy inverso y firewall | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7(5): denegar por defecto el tráfico de red y permitirlo por excepción. Cobertura parcial: habla de tráfico de red, no de rutas de aplicación. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-41 Rev.1](https://csrc.nist.gov/pubs/sp/800/41/r1/final) · denegar por defecto es más seguro que permitir todo lo que no está prohibido (sección 4), y las políticas basadas en aplicaciones se tratan aparte (sección 4.2). Cobertura parcial: extender la regla a rutas de una aplicación es criterio del patrón. (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; de la página de csrc.nist.gov solo se leyó el resumen) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Host permitido | `lista explícita` | Proxy inverso y firewall | [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110) · el host y el puerto actúan como mecanismo de enrutamiento de la aplicación, por lo que son un blanco frecuente de quien quiere envenenar una caché compartida o redirigir una petición a un servidor no previsto; un proxy de intercepción es vulnerable si se apoya en el host sin verificar que la conexión apunta a una dirección válida para ese host (sección 7.2). Un proxy NO DEBE generar un 421 (sección 15.5.20). (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json solo registra otros RFC); [RFC 9112](https://www.rfc-editor.org/rfc/rfc9112) · el servidor DEBE responder 400 a toda petición HTTP/1.1 sin encabezado Host, con más de una línea Host o con un Host de valor inválido (sección 3.2). Cobertura parcial: no dice qué hacer con un Host válido que no es el del servicio; el 404 es criterio del patrón. (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json solo registra otros RFC) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Autenticación del proxy ante el backend | `TLS mutuo` | Proxy inverso y firewall | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-3: identificar y autenticar de forma única los dispositivos que defina la organización antes de establecer una conexión. Cobertura parcial: no fija el mecanismo; el TLS mutuo es criterio del patrón. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-8: proteger la confidencialidad o la integridad de la información transmitida. Cobertura parcial: general. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Longitud de mensaje ambigua | `se rechaza` | Proxy inverso y firewall | [RFC 9112](https://www.rfc-editor.org/rfc/rfc9112) · si un mensaje trae Transfer-Encoding y Content-Length, el primero prevalece sobre el segundo; un mensaje así puede indicar un intento de contrabando de peticiones (request smuggling) o de división de respuestas y debería tratarse como error; un intermediario que decida reenviarlo DEBE antes quitar el Content-Length (sección 6.3); un servidor PUEDE rechazar una petición con ambos (sección 6.1); el contrabando de peticiones explota las diferencias de interpretación entre receptores para esconder otras peticiones (sección 11.2). (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json solo registra otros RFC); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-10: verificar la validez de las entradas de información que defina la organización. Cobertura parcial: es general. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Tamaño máximo de la línea de petición | `8192 bytes (laboratorio)` | Proxy inverso y firewall | [RFC 9112](https://www.rfc-editor.org/rfc/rfc9112) · un servidor que recibe un request-target más largo que cualquier URI que quiera interpretar DEBE responder 414 (URI Too Long); se RECOMIENDA que todo emisor y receptor HTTP admita, como mínimo, líneas de petición de 8000 octetos (sección 3). Cobertura parcial: no fija un máximo. (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json solo registra otros RFC) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Modo del WAF | `bloqueo` | Proxy inverso y firewall | [NIST SP 800-41 Rev.1](https://csrc.nist.gov/pubs/sp/800/41/r1/final) · los firewalls de aplicaciones web se ponen delante de los servidores web para detectar muchos ataques por HTTP; son una tecnología relativamente nueva y los tipos de amenazas que mitigan siguen cambiando con frecuencia (sección 2.1.9); un firewall o proxy de aplicación entrante delante de un servidor sin suficientes defensas propias puede ser un escudo, pero si no es mucho más robusto que el servidor y fácil de actualizar suele ser mejor quedarse solo con el servidor (sección 4.2). Cobertura parcial: no dice si usar bloqueo o solo detección. (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; de la página de csrc.nist.gov solo se leyó el resumen) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Salida del balanceo por salud | `3 fallos consecutivos (laboratorio)` | Proxy inverso y firewall | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Dirección del cliente fijada por el proxy | `la que observa el proxy` | Proxy inverso y firewall | [RFC 7239](https://www.rfc-editor.org/rfc/rfc7239) · el encabezado Forwarded no es confiable porque cualquier nodo del camino, incluido el cliente, puede modificarlo (sección 8.1). Cobertura parcial: trata de Forwarded; el encabezado X-Forwarded-For, de uso común, no está estandarizado y no se leyó en ninguna fuente. (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json solo registra otros RFC) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
| Encabezados que revelan el backend | `se reemplazan o se eliminan` | Proxy inverso y firewall | [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110) · una intermediaria usada como portal a través de un firewall DEBERÍA NO reenviar los nombres ni los puertos de los hosts dentro de la región del firewall salvo que se habilite expresamente, y en ese caso DEBERÍA reemplazar el received-by de cada host detrás del firewall por un seudónimo apropiado (sección 7.6.3); Server, Via y User-Agent suelen revelar el software del emisor, y los proxies que sirven de portal deberían tener cuidado con los encabezados que identifican hosts detrás del firewall (sección 17.12); un servidor de origen DEBERÍA NO generar un Server con detalle innecesariamente fino (sección 10.2.4). (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json solo registra otros RFC); [NIST SP 800-41 Rev.1](https://csrc.nist.gov/pubs/sp/800/41/r1/final) · como los hosts externos solo se comunican con el agente proxy, las direcciones IP internas no son visibles desde afuera (sección 2.1.4). (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; de la página de csrc.nist.gov solo se leyó el resumen); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-15: validar la salida de los programas y aplicaciones que defina la organización para asegurar que sea coherente con el contenido esperado. Cobertura parcial: es general. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V14 |
| Reenvío cifrado al backend | `TLS obligatorio` | Proxy inverso y firewall | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-8: proteger la confidencialidad o la integridad de la información transmitida. Cobertura parcial: general. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-41 Rev.1](https://csrc.nist.gov/pubs/sp/800/41/r1/final) · algunos proxies de aplicación pueden descifrar los paquetes (por ejemplo, cargas protegidas con SSL), examinarlos y volver a cifrarlos antes de enviarlos al host destino (sección 2.1.4). (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; de la página de csrc.nist.gov solo se leyó el resumen); [RFC 7239](https://www.rfc-editor.org/rfc/rfc7239) · si no se protege la comunicación entre los proxies y el destino, un atacante con acceso a la red puede modificar los datos (sección 8.1). Cobertura parcial: lo dice del encabezado Forwarded. (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json solo registra otros RFC) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V15 |
| Respuesta de error mínima | `genérica` | Proxy inverso y firewall | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para la corrección sin revelar información explotable. Cobertura parcial: no habla de proxies. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V16 |
| Campos del evento del borde | `siete campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: asegurar que los registros contienen qué ocurrió, cuándo, dónde, el origen, el resultado y la identidad asociada. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: proveer la capacidad de generar registros para los tipos de evento definidos y con el contenido de AU-3. Cobertura parcial: los campos concretos son criterio del patrón. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-41 Rev.1](https://csrc.nist.gov/pubs/sp/800/41/r1/final) · debería llevarse un registro de todas las decisiones de política y los cambios del conjunto de reglas, asociado al firewall (sección 5.5); registrar solo la dirección de origen no basta si la política dejó entrar al usuario por una regla específica: también conviene registrar su identidad (sección 4.3). (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; de la página de csrc.nist.gov solo se leyó el resumen) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V17 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; no se leyó la página de csrc.nist.gov de SP 800-53. De los RFC se leyeron el 2026-12-23 en `www.rfc-editor.org` (fuente no registrada: `sources.json` registra otros RFC, no estos): RFC 9110 (secciones 7.2, 7.6.1, 7.6.3, 10.2.4, 15.5.20 y 17.12), RFC 9112 (secciones 3, 3.2, 6.1, 6.3 y 11.2) y RFC 7239 (sección 8). NIST SP 800-41 Rev.1 (septiembre de 2009) se leyó el 2026-12-23 en su PDF de `nvlpubs.nist.gov` (fuente no registrada): secciones 2.1.4, 2.1.9, 3.1, 4, 4.1.3, 4.2, 4.3, 5.2.3 y 5.5; de la página de csrc.nist.gov solo se leyó el resumen. Donde la fuente dice «should», «must» o «may», la cláusula lo conserva («debería», «debe», «puede»). Los parámetros con valor numérico o con un mecanismo propio del patrón llevan la etiqueta «hipótesis».

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Puertos públicos mínimos | SC-7 y CM-7 piden controlar las interfaces externas y limitar puertos; SP 800-41r1 (4 y 4.1.3) pide denegar por defecto. Que el único puerto sea el 443 es criterio del patrón |
| Backend accesible solo desde el proxy | SC-7 pide subredes separadas para lo público; SP 800-41r1 (2.1.4 y 4.2) describe el proxy como intermediario sin conexión directa. **Parcial:** ningún texto dice que el destino deba rechazar lo que no venga del proxy |
| Red de administración separada | AC-17 pide restricciones de uso del acceso remoto sin exigir una red aparte; SC-7(15) pide una interfaz dedicada para accesos privilegiados; SP 800-41r1 (5.5) pide restringir quién cambia las reglas y desde qué direcciones |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe contener un registro, no qué excluir |
| Encabezados de identidad del cliente eliminados | **Hipótesis.** RFC 7239 (8.1) trata solo de Forwarded; los encabezados de identidad propios de cada aplicación no se leyeron en ninguna fuente |
| Rutas publicadas explícitas | **Hipótesis.** SC-7(5) y SP 800-41r1 (4) hablan de tráfico de red; extender la denegación por defecto a las rutas de una aplicación es criterio del patrón |
| Host permitido | RFC 9110 (7.2) advierte que el Host es un mecanismo de enrutamiento y blanco frecuente; RFC 9112 (3.2) fija el 400 ante un Host ausente, duplicado o inválido; RFC 9110 (15.5.20) dice que un proxy NO DEBE generar un 421, por eso el patrón usa 404 para un Host válido no publicado, y ese 404 es criterio del patrón |
| Autenticación del proxy ante el backend | IA-3 pide autenticar dispositivos antes de conectar sin fijar el mecanismo; el TLS mutuo es criterio del patrón |
| Longitud de mensaje ambigua | RFC 9112 (6.1, 6.3 y 11.2). El RFC deja al intermediario elegir entre rechazar o quitar el Content-Length y reenviar; el patrón elige rechazar |
| Tamaño máximo de la línea de petición | **Hipótesis (valor).** RFC 9112 (3) recomienda admitir al menos 8000 octetos y fija el 414; el 8192 es del laboratorio. No se leyó el RFC que define el 431 para los encabezados |
| Modo del WAF | **Hipótesis.** SP 800-41r1 (2.1.9 y 4.2) describe los WAF y advierte de sus límites; ningún texto leído dice si usar bloqueo o solo detección. El simulador usa una sola regla de coincidencia simple y no es un WAF |
| Salida del balanceo por salud | **Hipótesis.** Ninguna fuente leída trata la verificación de salud; los 3 fallos son del laboratorio |
| Dirección del cliente fijada por el proxy | **Hipótesis.** RFC 7239 (8.1) trata de Forwarded; X-Forwarded-For, de uso común, no está estandarizado y no se leyó en ninguna fuente |
| Encabezados que revelan el backend | RFC 9110 (7.6.3, 10.2.4 y 17.12) pide no reenviar nombres de hosts detrás del firewall y reemplazarlos por un seudónimo; SP 800-41r1 (2.1.4) dice que las direcciones internas no son visibles; SI-15 es general. Que el proxy elimine el Server del backend es criterio del patrón |
| Reenvío cifrado al backend | SC-8 es general; SP 800-41r1 (2.1.4) menciona que un proxy puede descifrar y volver a cifrar; RFC 7239 (8.1) advierte que sin proteger el tramo un atacante con acceso a la red puede modificar datos |
| Respuesta de error mínima | **Hipótesis.** SI-11 pide mensajes sin información explotable; no habla de proxies |
| Campos del evento del borde | **Hipótesis (valor).** AU-3 y AU-12 dicen qué debe contener un registro; SP 800-41r1 (4.3 y 5.5) pide registrar la identidad y los cambios de reglas. Los siete campos son criterio del patrón |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Puertos públicos mínimos | `443` | solo se expone el puerto de HTTPS; todo lo demás está cerrado | Servicios innecesarios expuestos. | Servicios con otros puertos requieren un diseño aparte. | V01 |
| Backend accesible solo desde el proxy | `solo proxy` | el backend solo acepta conexiones del proxy | Se llega al backend saltándose el borde. | Si el proxy cae, no hay otra vía de acceso; se prevé redundancia. | V02 |
| Red de administración separada | `separada` | la administración usa otra red y credenciales, nunca el camino público | La consola administrativa queda expuesta. | Dos redes aumentan la operación. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Encabezados de identidad del cliente eliminados | `se eliminan en el borde` | el proxy elimina de la petición cualquier encabezado con el que el backend pueda tomar una identidad (por ejemplo, el usuario) antes de reenviarla; solo el proxy los fija, después de autenticar | El cliente se hace pasar por otro usuario ante el backend con un encabezado falso. | Si una aplicación ya depende de un encabezado de entrada, hay que migrarla. | V05 |
| Rutas publicadas explícitas | `lista explícita` | el proxy reenvía solo las rutas de una lista; las demás (administración, salud, métricas) responden 404 desde fuera | Se publican por accidente rutas internas, de administración o de diagnóstico. | Cada ruta nueva exige una revisión antes de publicarse. | V06 |
| Host permitido | `lista explícita` | el proxy atiende solo los nombres de host publicados; una petición sin Host, con Host duplicado o con otro nombre no llega al backend | Una petición con otro Host se enruta a un servicio no previsto o envenena una caché. | Cada nombre nuevo, incluidos los de prueba, se registra antes de usarlo. | V07 |
| Autenticación del proxy ante el backend | `TLS mutuo` | el backend acepta solo conexiones que presentan el certificado del proxy; la dirección de origen sola no basta | Quien llega a la red interna se hace pasar por el proxy con su misma dirección. | La rotación de certificados entre el proxy y el backend es una tarea operativa más. | V08 |
| Longitud de mensaje ambigua | `se rechaza` | una petición con Transfer-Encoding y Content-Length a la vez se rechaza con 400 en el proxy y no llega al backend | Una petición escondida dentro de otra salta las reglas del borde. | Algunos clientes antiguos envían los dos encabezados y fallan; se corrigen en el cliente. | V09 |
| Tamaño máximo de la línea de petición | `8192 bytes (laboratorio)` | el proxy rechaza con 414 una línea de petición mayor que 8192 bytes (valor de laboratorio, no menor que los 8000 que el RFC recomienda admitir) | Líneas enormes agotan memoria del proxy o del backend y esconden ataques. | Un máximo menor que 8000 rompe clientes y enlaces legítimos largos. | V10 |
| Modo del WAF | `bloqueo` | las reglas del WAF bloquean lo que coincide con una firma conocida; el modo de solo detección es transitorio y con fecha | Los ataques conocidos pasan al backend y solo quedan en el registro. | Un bloqueo con falsos positivos corta tráfico legítimo; se afinan las reglas antes de activar el bloqueo. | V11 |
| Salida del balanceo por salud | `3 fallos consecutivos (laboratorio)` | el proxy saca del balanceo a un backend tras 3 fallos consecutivos de salud (valor de laboratorio) y lo reincorpora cuando vuelve a estar sano | Un backend caído sigue recibiendo tráfico y los usuarios ven errores. | Un umbral de 1 saca del balanceo por un fallo aislado y causa oscilaciones; sin respaldo, sacar el último backend deja el servicio fuera. | V12 |
| Dirección del cliente fijada por el proxy | `la que observa el proxy` | el proxy fija la dirección del cliente con la que observa en la conexión y descarta la que el cliente declare en un encabezado de reenvío | El cliente falsifica su dirección y el registro, las listas de control y las decisiones por origen se apoyan en un dato falso. | Detrás de otro proxy de confianza (una CDN) la dirección observada es la de ese proxy; hay que declararlo como saltos de confianza. | V13 |
| Encabezados que revelan el backend | `se reemplazan o se eliminan` | la respuesta al cliente no trae la versión del software del backend ni nombres internos; el Via lleva un seudónimo del proxy | Un atacante aprende el software y los nombres internos y busca fallas conocidas. | Menos información para diagnosticar desde el cliente; se compensa con el correlation_id. | V14 |
| Reenvío cifrado al backend | `TLS obligatorio` | el proxy descifra en el borde y vuelve a cifrar hacia el backend; no reenvía en texto claro por la red interna | Quien llega a la red interna lee o modifica el tráfico entre el proxy y el backend. | Más costo de CPU y certificados que gestionar en el backend. | V15 |
| Respuesta de error mínima | `genérica` | el rechazo trae el código HTTP, el correlation_id y la decisión; no dice qué regla del WAF saltó ni qué ruta interna existe | Quien insiste aprende las reglas y las rutas internas y ajusta el ataque. | Menos pistas para el cliente y el soporte; se compensa con el correlation_id. | V16 |
| Campos del evento del borde | `siete campos` | cada decisión deja un evento con marca de tiempo, correlation_id, referencia del origen, decisión, motivo, versión de política y ruta | No se puede demostrar qué se decidió, para quién ni sobre qué ruta, ni quién cambió una regla. | Más volumen y más datos de personas en el registro; se mitiga con referencias opacas y retención definida. | V17 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Proxy inverso y firewall | [Parámetros del componente](config.yaml) | [Puertos públicos mínimos](Validacion.md#v01)<br>[Red de administración separada](Validacion.md#v03)<br>[Encabezados de identidad del cliente eliminados](Validacion.md#v05)<br>[Rutas publicadas explícitas](Validacion.md#v06)<br>[Host permitido](Validacion.md#v07)<br>[Autenticación del proxy ante el backend](Validacion.md#v08)<br>[Longitud de mensaje ambigua](Validacion.md#v09)<br>[Tamaño máximo de la línea de petición](Validacion.md#v10)<br>[Modo del WAF](Validacion.md#v11)<br>[Salida del balanceo por salud](Validacion.md#v12)<br>[Dirección del cliente fijada por el proxy](Validacion.md#v13)<br>[Encabezados que revelan el backend](Validacion.md#v14)<br>[Reenvío cifrado al backend](Validacion.md#v15)<br>[Respuesta de error mínima](Validacion.md#v16) |
| Servicio de aplicación | [Parámetros del componente](config.yaml) | [Backend accesible solo desde el proxy](Validacion.md#v02) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del evento del borde](Validacion.md#v17) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado. El script define las verificaciones de las reglas, de parámetro a caso y de coherencia. |
| [`pruebas/test_proxy_simulado.py`](pruebas/test_proxy_simulado.py) | Escrito a mano, no generado. Levanta un proxy de borde simulado en 127.0.0.1 que lee `config.yaml`: implementa en pocas líneas los puertos públicos, el acceso al backend solo desde el proxy con o sin certificado, la administración desde su red, la validación de Host, línea de petición y longitud ambigua, una regla de ejemplo del WAF, la lista de rutas, la eliminación de encabezados de identidad, la dirección observada, el reenvío por TLS, la salida del balanceo por salud, los encabezados de respuesta saneados, la respuesta de error mínima y el evento de cada decisión. Comprueba el criterio de V01 a V17 y que cada variante defectuosa (un valor relajado) lo incumpla. No hay proxy, WAF, firewall, balanceador ni backend reales y no genera tráfico ni escaneos: todo es memoria, como máximo 5 llamadas sueltas por caso, y los puertos, encabezados y tamaños son campos de un diccionario. | Propuesto, sintético, no ejecutado. |

Casos que siguen en parte manuales contra un entorno real (modo «Parcial»): el firewall real con su escaneo autorizado (V01), la red y las reglas reales (V02 y V03), el registro real (V04 y V17), el proxy y el backend reales (V05, V06, V07, V13 y V16), el handshake TLS real (V08 y V15), el análisis real de mensajes (V09 y V10), el WAF real (V11), el balanceador real (V12) y la respuesta real de la aplicación (V14). Ninguna prueba de este patrón, simulada o manual, debe escanear ni generar tráfico contra redes o servicios ajenos ni contra producción; el escaneo de V01 se hace solo contra el borde de laboratorio propio y con autorización.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_proxy_simulado.py -v   # offline, simulador en 127.0.0.1
```

## Operación y escenarios de fallo

- Proxy caído: redundancia; el backend no se abre como contingencia (V02).
- Backend enfermo: sale del balanceo tras 3 fallos seguidos (V12); si no queda ninguno sano el proxy responde 503. Un umbral de 1 provoca oscilaciones.
- Ruta o nombre de host nuevos: se publican con revisión (V06 y V07), no por defecto.
- Ataque a la aplicación: las reglas del WAF son una mitigación temporal y de firmas conocidas (V11); SP 800-41r1 (4.2) recuerda que un proxy o WAF poco robusto o difícil de actualizar puede ser peor que no tenerlo.
- Cliente antiguo que envía Content-Length y Transfer-Encoding juntos: se rechaza (V09) y se corrige en el cliente.
- Detrás de otra CDN o proxy de confianza: la dirección observada es la de ese proxy; hay que declarar los saltos de confianza antes de fijar la dirección (V13).

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; los RFC 7239, 9110 y 9112 y NIST SP 800-41 Rev.1 con su texto (ver «Qué respalda cada cita y qué falta»). OWASP no se cita: ningún texto de OWASP leído trata este patrón. No se leyeron la documentación de ningún proveedor de proxy o WAF, el conjunto de reglas de OWASP para WAF, X-Forwarded-For ni el RFC del 431.
- **Valores:** los 8192 bytes, los 3 fallos y todos los valores de `config.yaml` son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo, escucha solo en 127.0.0.1 y no genera tráfico ni escaneos.
- **WAF:** una regla de firmas conocidas no detiene ataques nuevos ni de lógica de negocio; el simulador implementa una sola regla de ejemplo y no representa a ningún WAF.
- **TLS:** la versión mínima, los cifrados y la validación del nombre del certificado (dominio 07) no se modelan.
- **Contrabando de peticiones:** el patrón rechaza la longitud ambigua pero depende de que el proxy y el backend interpreten igual el resto del mensaje; el simulador no analiza mensajes reales.
- **Host del proxy:** quien comprometa el host del proxy ve el tráfico descifrado y las claves (F05); su endurecimiento y el de la red de administración están fuera de alcance.
- **Dependencia de otros dominios:** TLS con validación de nombre (dominio 07), identidad del administrador (dominio 04) y detección y correlación (dominio 11) no se modelan aquí. La protección DDoS y las cuotas son del patrón de cuotas.
- **`Baseline.md` y `contrato.json`:** son el material original; `contrato.json` numera sus pruebas con otro criterio que `casos.json` y `Baseline.md` no incluye los parámetros nuevos. No se alinearon para no romper sus enlaces e IDs.
- **OSA:** SP-016 se leyó en su tarjeta local; ver «Estándares y fundamentos técnicos».
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Cerrar los puertos innecesarios y publicar solo el 443.
2. Definir las rutas y los nombres de host publicados y rechazar el resto.
3. Aislar el backend: solo el proxy, con certificado y por TLS.
4. Fijar en el proxy la identidad, la dirección de origen y los encabezados de respuesta, y rechazar los mensajes ambiguos y las líneas de petición enormes.
5. Activar las reglas del WAF en bloqueo tras afinarlas, y configurar la salida del balanceo por salud.
6. Separar la red de administración y definir la respuesta de error y los siete campos del evento.
7. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-7, SC-7(5), SC-7(15), CM-7, AC-17, IA-3, SC-8, SI-10, SI-11, SI-15, AU-3 y AU-12. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov no se leyó.
- [NIST SP 800-41 Rev.1](https://csrc.nist.gov/pubs/sp/800/41/r1/final) (Guidelines on Firewalls and Firewall Policy, septiembre de 2009): secciones 2.1.4, 2.1.9, 3.1, 4, 4.1.3, 4.2, 4.3, 5.2.3 y 5.5, leídas en el PDF de `nvlpubs.nist.gov` el 2026-12-23 (fuente no registrada); de la página de csrc.nist.gov solo se leyó el resumen. No se comprobó si existe una revisión posterior.
- [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110) (semántica HTTP: secciones 7.2, 7.6.1, 7.6.3, 10.2.4, 15.5.20 y 17.12), [RFC 9112](https://www.rfc-editor.org/rfc/rfc9112) (HTTP/1.1: secciones 3, 3.2, 6.1, 6.3 y 11.2) y [RFC 7239](https://www.rfc-editor.org/rfc/rfc7239) (Forwarded, sección 8): leídos en rfc-editor.org el 2026-12-23; las demás secciones no se leyeron.
- [OSA SP-016 DMZ Module](../../../../osa/patterns/sp-016.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-016/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta local; la página original y la API no se leyeron. La amenaza T-DZ-002 (explotación de fallas de servicios de cara a Internet; CM-07, RA-05, SI-07, SI-06) corresponde en parte con «Puertos públicos mínimos» (V01) y «Modo del WAF» (V11) por CM-07, y con «Rutas publicadas explícitas» (V06); T-DZ-003 (movimiento lateral desde un host comprometido de la DMZ; AC-04, AC-06, SI-04, AU-06) con «Backend accesible solo desde el proxy» (V02) y «Autenticación del proxy ante el backend» (V08) por AC-04; T-DZ-007 (reglas de firewall mal configuradas que permiten el bypass; AC-04, CA-04, CA-05, AU-06) con V02 y «Red de administración separada» (V03). RA-05 (escaneo de vulnerabilidades), SI-07, SI-06, AU-06 (revisión de registros) y T-DZ-001 (denegación de servicio) no se modelan aquí. Sin correspondencia con V04, V05, V07, V09, V10 y V12 a V17.
- Los demás valores (tope de la línea de petición, umbral de salud y campos del evento) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo los RFC 7239, 9110 y 9112, NIST SP 800-41 Rev.1 y el catálogo OSCAL local. Current/Target/GAP corporativos no establecidos.
