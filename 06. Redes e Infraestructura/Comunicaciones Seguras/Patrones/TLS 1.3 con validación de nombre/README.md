# TLS 1.3 con validación de nombre

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Las conexiones usan TLS 1.3 y el cliente comprueba que el certificado corresponde al nombre al que se conecta.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-23, controles NIST SP 800-53 contrastados con el catálogo OSCAL 5.2.0; RFC 8446, 9325 y 9525 y NIST SP 800-52 Rev.2 leídos en su texto; tarjeta OSA SP-029 leída por un agente (ola 6, tanda 2); sin revisión humana ni revisión independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Versión de TLS, validación de cadena y nombre, política de confianza y excepciones para sistemas heredados |
| Cobertura de la ola 6 | Además del alcance original: señal de degradación, retroceso a texto claro, nombre de servidor no reconocido, comodines, revocación, almacén de confianza acotado, prueba de posesión de la clave, datos tempranos 0-RTT, claves de sesión fuera del registro, plazo máximo de las excepciones, campos del evento y error de conexión genérico |
| Fuera de alcance | Gestión del ciclo de vida de certificados, elección de los conjuntos de cifrado y de las curvas (SC-13), validación de TLS en el código de la aplicación (dominio 07) y cifrado de datos en reposo |

## Aplicabilidad

**Úsalo cuando:** los servicios se comunican por TLS pero los clientes no verifican el certificado, o aceptan versiones antiguas.

**No lo uses (o adáptalo) cuando:** no hay comunicaciones entre sistemas.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un servicio interno se conecta a otro con TLS pero configurado con «no verificar certificado» porque «daba error en pruebas». Un atacante en la red presenta un certificado cualquiera y el servicio le entrega las credenciales: el cifrado protegía contra espías, pero no contra un impostor.

**La idea.** El cliente exige TLS 1.3 y valida la cadena, la revocación, el nombre y la vigencia contra un almacén de confianza acotado; el servidor prueba posesión de la clave. Las versiones antiguas solo se admiten como excepción explícita, con responsable y con vencimiento, y nunca ante una señal de degradación.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El cliente inicia el handshake**

ClientHello con versión TLS 1.3 y SNI del nombre buscado.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CLI["Cliente TLS<br/>&nbsp;"]
  A["👤 Cliente TLS<br/>verifica al servidor"]
 end
 subgraph HAN["Handshake autenticado<br/>&nbsp;"]
  B["🛡️ Handshake autenticado<br/>versión, cadena, nombre"]
 end
 A -->|"F01 · handshake TLS"| B
 style CLI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style HAN fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Cliente TLS → Handshake autenticado | TLS 1.3 | server_name, supported_versions, key_share, early_data | 🔒 interno | El cliente fija la versión, aborta ante la señal de degradación, no cae a texto claro, valida cadena y nombre del certificado y exige la prueba de posesión; el servidor aborta ante un nombre que no sirve y rechaza los datos tempranos. |

**2. El cliente valida la identidad del servidor**

Valida la cadena contra el almacén de confianza y que el nombre coincida con el certificado.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CLI["Cliente TLS<br/>&nbsp;"]
  TRU[/"📜 Almacén de confianza<br/>CA permitidas"/]
 end
 subgraph HAN["Handshake autenticado<br/>&nbsp;"]
  B["🛡️ Handshake autenticado<br/>versión, cadena, nombre"]
  NOM{{"🔎 Validación de nombre"}}
 end
 subgraph SRV["Servidor TLS<br/>&nbsp;"]
  CER[/"📄 Certificado del servidor<br/>y cadena"/]
 end
 subgraph REV["Servicio de revocación<br/>&nbsp;"]
  REVN["📡 OCSP o CRL<br/>estado del certificado"]
 end
 B -->|"F05 · presentar certificado y cadena"| CER
 B -->|"F06 · validar la cadena"| TRU
 B -->|"F09 · consultar la revocación"| REVN
 B -->|"F07 · comparar nombre con SAN"| NOM
 style CLI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style HAN fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style SRV fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style REV fill:#f5f5f4,stroke:#78716c,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Handshake autenticado → Certificado del servidor | Certificado | cadena, SAN, validez, prueba de posesión | 🔒 interno | El servidor presenta la cadena y demuestra la posesión de la clave; se rechaza un certificado vencido o de otra CA. |
| F06 | Handshake autenticado → Almacén de confianza | Comprobación de confianza | CA raíz, revocación | 🔒 interno | Solo las CA del almacén son de confianza y se comprueba la revocación de cada certificado de la cadena. |
| F09 | Handshake autenticado → OCSP o CRL | OCSP o CRL | número de serie, estado, firma del respondedor | 🔒 interno | El cliente comprueba el estado de cada certificado de la cadena; un estado revocado o desconocido se rechaza. |
| F07 | Handshake autenticado → Validación de nombre | Comprobación de nombre | host esperado, SAN | 🔒 interno | Si el nombre no coincide se rechaza. |

**3. Se protege el canal**

Con las claves derivadas, los datos viajan cifrados y autenticados.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CLI["Cliente TLS<br/>&nbsp;"]
  A["👤 Cliente TLS<br/>verifica al servidor"]
 end
 subgraph HAN["Handshake autenticado<br/>&nbsp;"]
  B["🛡️ Handshake autenticado<br/>versión, cadena, nombre"]
 end
 subgraph SRV["Servidor TLS<br/>&nbsp;"]
  C[("⚙️ Servidor TLS<br/>autenticación propia")]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · canal cifrado 🔒"| C
 B -->|"F03 · resultado"| A
 B -->|"F04 · decisión y correlación"| L
 style CLI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style HAN fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style SRV fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Handshake autenticado → Servidor TLS | Canal cifrado con datos de aplicación | tls_version, peer, application_data | 🔒 confidencial | La aplicación mantiene su propia autenticación y autorización y no registra claves de sesión. |
| F03 | Handshake autenticado → Cliente TLS | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Handshake autenticado → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, tls_version, server_name | 🔒 interno | El registro valida identidad, integridad y minimización. |

**4. Se gobiernan las excepciones**

Una versión antigua solo se admite con una excepción registrada, con responsable, motivo y fecha límite.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SRV["Servidor TLS<br/>&nbsp;"]
  C[("⚙️ Servidor TLS<br/>autenticación propia")]
 end
 subgraph ADM["Gobierno de excepciones<br/>&nbsp;"]
  ADMN["🧑‍💼 Responsable de excepciones<br/>aprueba y vence"]
 end
 ADMN -.->|"F08 · registro de una excepción heredada"| C
 style SRV fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style ADM fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Responsable de excepciones → Servidor TLS | Registro de excepciones por la consola de gobierno | responsable, motivo, fecha límite, sistema | 🔒 interno | Una excepción exige responsable, motivo y una fecha límite que no pase del máximo; cada alta o renovación deja un evento. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación · ⬜ Observabilidad · 🟨 Gobierno y decisión · 🟫 Terceros. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F09 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Cliente TLS<br/>verifica al servidor
 participant n_TRU as 📜 Almacén de confianza<br/>CA permitidas
 participant n_B as 🛡️ Handshake autenticado<br/>versión, cadena, nombre
 participant n_NOM as 🔎 Validación de nombre
 participant n_C as ⚙️ Servidor TLS<br/>autenticación propia
 participant n_CER as 📄 Certificado del servidor<br/>y cadena
 participant n_L as 🗄️ Registro protegido
 participant n_ADMN as 🧑‍💼 Responsable de excepciones<br/>aprueba y vence
 participant n_REVN as 📡 OCSP o CRL<br/>estado del certificado
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. El cliente inicia el handshake
 n_A->>n_B: F01 · handshake TLS
 end
 rect rgb(236,253,245)
 Note over n_TRU,n_REVN: 2. El cliente valida la identidad del servidor
 n_B->>n_CER: F05 · presentar certificado y cadena
 n_B->>n_TRU: F06 · validar la cadena
 n_B->>n_REVN: F09 · consultar la revocación
 n_B->>n_NOM: F07 · comparar nombre con SAN
 end
 rect rgb(255,244,229)
 Note over n_A,n_L: 3. Se protege el canal
 n_B->>n_C: F02 · canal cifrado 🔒
 n_B->>n_A: F03 · resultado
 n_B->>n_L: F04 · decisión y correlación
 end
 rect rgb(245,243,255)
 Note over n_C,n_ADMN: 4. Se gobiernan las excepciones
 n_ADMN-->>n_C: F08 · registro de una excepción heredada
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una conexión

El cliente ofrece TLS 1.3 y el nombre al que quiere llegar (F01). Si el servidor responde con una versión menor, el cliente solo continúa con una excepción vigente (con responsable, motivo y un plazo que no pase del máximo, F08) y aborta si el valor aleatorio del servidor trae la señal de degradación. Si el canal TLS no se negocia, la conexión falla; no sigue en texto claro. El servidor aborta con la alerta 112 ante un nombre que no sirve y no acepta datos tempranos (0-RTT). El servidor presenta su cadena y demuestra la posesión de la clave (F05). El cliente valida la cadena contra un almacén con solo las CA aprobadas (F06) y consulta la revocación de cada certificado (F09). Compara el nombre que esperaba, no el que presenta el servidor, con los nombres alternativos del certificado, con comodines de una sola etiqueta (F07). Con todo eso se abre el canal (F02). La aplicación recibe solo el código, el correlation_id y la decisión (F03). Cada decisión deja un evento con ocho campos y sin credenciales, tokens, contenido de la sesión ni claves de sesión (F04). Todos los valores son hipótesis de laboratorio.

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Negociar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Versión preferida TLS 1.3"]:::ctl
  c1_2["Señal de degradación respetada"]:::ctl
  c1_3["Sin retroceso a texto claro"]:::ctl
  c1_4["0-RTT desactivado"]:::ctl
  c1_5["Nombre de servidor no reconocido"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3 ~~~ c1_4 ~~~ c1_5
 end
 subgraph S2["2 · Verificar al servidor"]
  direction TB
  sp2[" "]:::sep
  c2_1["Verificación del par obligatoria"]:::ctl
  c2_2["Nombre del certificado contra el nombre esperado"]:::ctl
  c2_3["Comodines acotados"]:::ctl
  c2_4["Prueba de posesión de la clave del servidor"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3 ~~~ c2_4
 end
 subgraph S3["3 · Confiar en la cadena"]
  direction TB
  sp3[" "]:::sep
  c3_1["Almacén de confianza acotado"]:::ctl
  c3_2["Comprobación de revocación"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Excepciones"]
  direction TB
  sp4[" "]:::sep
  c4_1["Excepciones heredadas explícitas"]:::ctl
  c4_2["Vencimiento máximo de la excepción heredada"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 subgraph S5["5 · Registrar y responder"]
  direction TB
  sp5[" "]:::sep
  c5_1["Campos del evento TLS"]:::ctl
  c5_2["Datos excluidos del registro"]:::ctl
  c5_3["Claves de sesión fuera del registro"]:::ctl
  c5_4["Error de conexión genérico"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c1_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c1_5 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c2_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/Validacion.md#v16" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c5_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/Validacion.md#v17" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un impostor presenta un certificado de otro nombre"]:::amen
  g1_2["Degradación a una versión antigua"]:::amen
  g1_3["Un atacante fuerza TLS 1.2 con una excepción vigente"]:::amen
  g1_4["Un certificado robado y revocado se sigue aceptando"]:::amen
  g1_5["Las claves de sesión quedan en los registros"]:::amen
  g1_6["Una excepción heredada se vuelve permanente"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; RFC y SP 800-52r2 con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SC-8"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SC-8(1)"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SC-23"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · SC-12"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · SC-17"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · IA-9"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · CA-5"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_11["NIST SP 800-52 Rev.2 · versiones, validación de la ruta, almacén de confianza (3.1, 4.5.1, 4.5.2, 3.6)"]:::fund
  g2_12["RFC 8446 (TLS 1.3), RFC 9325 (recomendaciones) y RFC 9525 (identidad del servicio)"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Negociar** — _¿Qué versión y con qué señales?_<br>Si falla: degradación, texto claro o datos tempranos repetidos.
- **2 · Verificar al servidor** — _¿Es quien dice ser?_<br>Si falla: impostores o certificados de otro nombre.
- **3 · Confiar en la cadena** — _¿Quién avala el certificado?_<br>Si falla: CA no previstas o certificados revocados.
- **4 · Excepciones** — _¿Hay heredados?_<br>Si falla: excepciones permanentes.
- **5 · Registrar y responder** — _¿Qué se conectó y qué se dice?_<br>Si falla: sin trazabilidad, secretos en el registro o errores que enseñan al atacante.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Negociar | Versión preferida TLS 1.3 | [Validacion.md#v01](Validacion.md#v01) |
|  | Señal de degradación respetada | [Validacion.md#v06](Validacion.md#v06) |
|  | Sin retroceso a texto claro | [Validacion.md#v07](Validacion.md#v07) |
|  | 0-RTT desactivado | [Validacion.md#v13](Validacion.md#v13) |
|  | Nombre de servidor no reconocido | [Validacion.md#v08](Validacion.md#v08) |
| 2 · Verificar al servidor | Verificación del par obligatoria | [Validacion.md#v02](Validacion.md#v02) |
|  | Nombre del certificado contra el nombre esperado | [Validacion.md#v05](Validacion.md#v05) |
|  | Comodines acotados | [Validacion.md#v09](Validacion.md#v09) |
|  | Prueba de posesión de la clave del servidor | [Validacion.md#v12](Validacion.md#v12) |
| 3 · Confiar en la cadena | Almacén de confianza acotado | [Validacion.md#v11](Validacion.md#v11) |
|  | Comprobación de revocación | [Validacion.md#v10](Validacion.md#v10) |
| 4 · Excepciones | Excepciones heredadas explícitas | [Validacion.md#v03](Validacion.md#v03) |
|  | Vencimiento máximo de la excepción heredada | [Validacion.md#v15](Validacion.md#v15) |
| 5 · Registrar y responder | Campos del evento TLS | [Validacion.md#v16](Validacion.md#v16) |
|  | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
|  | Claves de sesión fuera del registro | [Validacion.md#v14](Validacion.md#v14) |
|  | Error de conexión genérico | [Validacion.md#v17](Validacion.md#v17) |

**Riesgos cubiertos:** [Un impostor presenta un certificado de otro nombre](Validacion.md#v05) · [Degradación a una versión antigua](Validacion.md#v01) · [Un atacante fuerza TLS 1.2 con una excepción vigente](Validacion.md#v06) · [Un certificado robado y revocado se sigue aceptando](Validacion.md#v10) · [Las claves de sesión quedan en los registros](Validacion.md#v14) · [Una excepción heredada se vuelve permanente](Validacion.md#v03)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; RFC y SP 800-52r2 con su texto):** [NIST SP 800-53 Rev.5 · SC-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-8(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-23](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-17](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-52 Rev.2 · versiones, validación de la ruta, almacén de confianza (3.1, 4.5.1, 4.5.2, 3.6)](README.md#estándares-y-fundamentos-técnicos) · [RFC 8446 (TLS 1.3), RFC 9325 (recomendaciones) y RFC 9525 (identidad del servicio)](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Degradación a una versión antigua | Exigir TLS 1.3 salvo excepción | Versión preferida TLS 1.3 | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Un atacante activo fuerza TLS 1.2 aunque ambos extremos hablan TLS 1.3 | El cliente aborta ante la señal de degradación | Señal de degradación respetada | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Un atacante quita la actualización a TLS y la conversación sigue en texto claro | Sin retroceso a texto claro | Sin retroceso a texto claro | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Un atacante repite los datos tempranos de una conexión reanudada | El servidor no acepta 0-RTT | 0-RTT desactivado | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Un servicio ajeno responde con su certificado por defecto a un nombre que no sirve | El servidor aborta con unrecognized_name | Nombre de servidor no reconocido | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Un impostor presenta un certificado de otro nombre | Validar el nombre del certificado contra el nombre esperado | Nombre del certificado contra el nombre esperado | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Un certificado comodín avala un servidor de otro nivel del dominio | Comodines de una sola etiqueta | Comodines acotados | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F05 | S · Suplantación | Alguien presenta el certificado público de otro servidor sin tener su clave | Exigir la prueba de posesión de la clave | Prueba de posesión de la clave del servidor | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F06 | S · Suplantación | El cliente acepta cualquier certificado porque la verificación está desactivada | La verificación del par es obligatoria | Verificación del par obligatoria | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F06 | E · Elevación de privilegios | Una CA que no debería ser de confianza emite un certificado que el cliente acepta | Almacén de confianza acotado a las CA aprobadas | Almacén de confianza acotado | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F09 | S · Suplantación | Un certificado robado y revocado se sigue aceptando porque la consulta falla o se bloquea | Comprobar la revocación y fallar cerrado | Comprobación de revocación | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F02 | I · Divulgación de información | Las claves de sesión quedan en los registros | No registrar claves de sesión | Claves de sesión fuera del registro | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Error de conexión genérico | [V17](Validacion.md#v17) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión con ocho campos | Campos del evento TLS | [V16](Validacion.md#v16) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales, tokens o contenido de la sesión | Excluir credenciales, tokens y contenido de la sesión | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F08 | E · Elevación de privilegios | Una excepción heredada se vuelve permanente | Excepción con responsable, motivo y vencimiento | Excepciones heredadas explícitas | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F08 | E · Elevación de privilegios | Se concede una excepción con un plazo tan largo que equivale a una permanente | Plazo máximo de la excepción | Vencimiento máximo de la excepción heredada | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F08 | R · Repudio | Una excepción se concede sin que quede quién la aprobó | Evento con la referencia del sujeto | Campos del evento TLS | [V16](Validacion.md#v16) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio por flujo.** Ocho de los nueve flujos llevan análisis STRIDE. F01 cruza el límite de la zona no confiable y trae la identidad del servidor; F05 trae el certificado del servidor desde otra zona; F06 toca los anclajes de confianza, que son el material de identidad del cliente; F09 consulta a un servicio externo si un certificado sigue siendo válido; F02 lleva datos de aplicación; F03 y F04 llevan lo que se dice al origen y lo que prueba la decisión; F08 es administrativo. F07 se declara sin análisis.

**Etiquetas y filas reasignadas.** F01 reúne las amenazas que llegan con el handshake: degradación (T), texto claro (T), datos tempranos repetidos (T), un servicio ajeno que responde (S) y un certificado de otro nombre o con un comodín demasiado amplio (S). La fila «Un impostor presenta un certificado de otro nombre» citaba «Verificación del par obligatoria» (V02), que es el interruptor general; ahora la sostiene «Nombre del certificado contra el nombre esperado» (V05) y V02 pasó a F06, donde se decide si se verifica. La fila de F02 «Las claves de sesión quedan en los registros» citaba «Excepciones heredadas explícitas» (V03), que no tiene relación; ahora la sostiene «Claves de sesión fuera del registro» (V14). La fila «Una excepción heredada se vuelve permanente» estaba en F02, el canal de datos; pasó a F08, el flujo administrativo, junto con el plazo máximo (V15) y el rastro de quién la aprobó (V16). Las filas de F03 y F04 citaban «Datos excluidos del registro» (V04) para la respuesta de error y para el evento; ahora las sostienen «Error de conexión genérico» (V17) y «Campos del evento TLS» (V16), y V04 conserva la fila de credenciales, tokens y contenido de la sesión. Los IDs F01 a F07 y V01 a V04 se conservaron; F08, F09 y V05 a V17 son nuevos. La fila «Un certificado robado y revocado se sigue aceptando» está en F09, el flujo de la consulta; ahí actúa «Comprobación de revocación».

### Flujos sin análisis STRIDE

- **F07 (comparación del nombre esperado con los nombres del certificado):** ocurre dentro del cliente, en la misma zona que el handshake, y no recibe datos de otro límite de confianza (ADR-003: no cruza un límite, no maneja credenciales ni secretos y no es administrativo; la decisión sobre la identidad del servidor se toma con el certificado que ya se validó en F01); el certificado que llega del servidor se analiza en F01 (V05 y V09). Riesgo residual: un error de la biblioteca TLS en la comparación (mayúsculas, comodines, Common Name) no tiene fila propia; lo cubren V05 y V09 con un cliente simulado y queda manual probar la biblioteca real.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Cliente TLS → Handshake autenticado | TLS 1.3 | server_name, supported_versions, key_share, early_data | 🔒 interno | El cliente fija la versión, aborta ante la señal de degradación, no cae a texto claro, valida cadena y nombre del certificado y exige la prueba de posesión; el servidor aborta ante un nombre que no sirve y rechaza los datos tempranos. |
| F05 | Handshake autenticado → Certificado del servidor | Certificado | cadena, SAN, validez, prueba de posesión | 🔒 interno | El servidor presenta la cadena y demuestra la posesión de la clave; se rechaza un certificado vencido o de otra CA. |
| F06 | Handshake autenticado → Almacén de confianza | Comprobación de confianza | CA raíz, revocación | 🔒 interno | Solo las CA del almacén son de confianza y se comprueba la revocación de cada certificado de la cadena. |
| F09 | Handshake autenticado → OCSP o CRL | OCSP o CRL | número de serie, estado, firma del respondedor | 🔒 interno | El cliente comprueba el estado de cada certificado de la cadena; un estado revocado o desconocido se rechaza. |
| F07 | Handshake autenticado → Validación de nombre | Comprobación de nombre | host esperado, SAN | 🔒 interno | Si el nombre no coincide se rechaza. |
| F02 | Handshake autenticado → Servidor TLS | Canal cifrado con datos de aplicación | tls_version, peer, application_data | 🔒 confidencial | La aplicación mantiene su propia autenticación y autorización y no registra claves de sesión. |
| F03 | Handshake autenticado → Cliente TLS | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Handshake autenticado → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, tls_version, server_name | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F08 | Responsable de excepciones → Servidor TLS | Registro de excepciones por la consola de gobierno | responsable, motivo, fecha límite, sistema | 🔒 interno | Una excepción exige responsable, motivo y una fecha límite que no pase del máximo; cada alta o renovación deja un evento. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"server_name": "api.lab.example", "tls_version": "1.3", "peer_verified": true, "correlation_id": "R-01", "decision": "allow", "reason_code": "ok"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Versión preferida TLS 1.3 | `1.3` | Cliente TLS | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-8: proteger la confidencialidad y la integridad que defina la organización de la información transmitida. Cobertura parcial: no fija una versión de TLS. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-8(1): implementar mecanismos criptográficos para lo que defina la organización durante la transmisión. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [RFC 9325](https://www.rfc-editor.org/rfc/rfc9325) · las implementaciones NO DEBEN negociar TLS 1.0 ni TLS 1.1, DEBEN soportar TLS 1.2 y, si soportan TLS 1.3, DEBEN preferirlo a las versiones anteriores (sección 3.1.1) Cobertura parcial: el RFC no pide exigir solo TLS 1.3; que TLS 1.2 exija una excepción es criterio del patrón. (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json no registra este RFC); [NIST SP 800-52 Rev.2](https://csrc.nist.gov/pubs/sp/800/52/r2/final) · los servidores deben configurarse para negociar TLS 1.2 y deberían configurarse para TLS 1.3; después del 1 de enero de 2024 los servidores deben soportar TLS 1.3, y TLS 1.2 puede desactivarse en servidores con TLS 1.3 si no hace falta para interoperar (sección 3.1; la 4.1 dice lo análogo para clientes) Cobertura parcial: es una guía para sistemas federales de EE. UU.; exigir solo TLS 1.3 es criterio del patrón. (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; el enlace es el de csrc.nist.gov) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Verificación del par obligatoria | `requerida` | Cliente TLS | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-23: proteger la autenticidad de las sesiones de comunicación. Cobertura parcial: no dice cómo se verifica al servidor. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-52 Rev.2](https://csrc.nist.gov/pubs/sp/800/52/r2/final) · el cliente debe validar el certificado del servidor con las reglas de validación de ruta de la sección 6 de RFC 5280, comprobar la revocación de cada certificado de la ruta y terminar la conexión si la validación de la ruta falla (sección 4.5.1) (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; el enlace es el de csrc.nist.gov); [RFC 9525](https://www.rfc-editor.org/rfc/rfc9525) · si no hay coincidencia de identidad, un cliente automatizado DEBERÍA terminar la conexión con un error de certificado inválido y registrarlo; puede ofrecer un ajuste para desactivar ese control, pero NO DEBE desactivarlo por defecto (sección 6.6) (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json no registra este RFC) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Excepciones heredadas explícitas | `con vencimiento` | Servidor TLS | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-5: elaborar un plan de acción y de hitos que documente la remediación de las debilidades encontradas en las evaluaciones y actualizarlo con la periodicidad que defina la organización. Cobertura parcial: no habla de TLS ni de versiones; que cada excepción tenga responsable, motivo y fecha límite es criterio del patrón. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales, tokens y contenido de la sesión` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros deben establecer qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados. Cobertura parcial: dice qué debe contener un registro, no qué excluir. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Nombre del certificado contra el nombre esperado | `nombre esperado por el cliente` | Cliente TLS | [RFC 9525](https://www.rfc-editor.org/rfc/rfc9525) · el cliente DEBE construir su lista de identificadores de referencia de forma independiente de los que presenta el servidor (sección 6.1.1); los nombres DNS se comparan etiqueta por etiqueta, sin distinguir mayúsculas (sección 6.3); el Common Name NO DEBE usarse para identificar un servicio (sección 4.1) (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json no registra este RFC); [RFC 9325](https://www.rfc-editor.org/rfc/rfc9325) · la validación del nombre es crítica para la seguridad: sin ella TLS garantiza que el certificado es válido y que el servidor tiene la clave, pero no que la conexión termine en el destino deseado (sección 7.1) (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json no registra este RFC); [NIST SP 800-52 Rev.2](https://csrc.nist.gov/pubs/sp/800/52/r2/final) · los clientes deben comprobar que el nombre DNS o la dirección IP de la solicitud coincide con uno del certificado y terminar la conexión si no coincide (sección 4.5.1) (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; el enlace es el de csrc.nist.gov); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-9: identificar y autenticar de forma única los servicios que defina la organización antes de establecer comunicaciones. Cobertura parcial: no dice cómo. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Señal de degradación respetada | `abortar` | Cliente TLS | [RFC 8446](https://www.rfc-editor.org/rfc/rfc8446) · los servidores TLS 1.3 que negocian TLS 1.2 o inferior DEBEN fijar los últimos 8 bytes de su valor aleatorio a una secuencia fija, y un cliente TLS 1.3 que reciba un ServerHello de TLS 1.2 o inferior DEBE comprobarlos y, si coinciden, DEBE abortar con la alerta illegal_parameter (sección 4.1.3) Cobertura parcial: protege contra una degradación forzada por un atacante activo; no cubre RSA estático. (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json no registra este RFC) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Sin retroceso a texto claro | `prohibido` | Cliente TLS | [RFC 9325](https://www.rfc-editor.org/rfc/rfc9325) · cuando un protocolo admite una actualización dinámica a TLS y un puerto solo TLS, DEBE usarse el puerto solo TLS; si solo admite la actualización, los administradores DEBEN fijar una política local estricta que prohíba el texto claro sin un canal TLS negociado (sección 3.2) (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json no registra este RFC) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Nombre de servidor no reconocido | `abortar el handshake` | Servidor TLS | [RFC 9325](https://www.rfc-editor.org/rfc/rfc9325) · un servidor que no reconoce el nombre presentado DEBERÍA no continuar el handshake y fallar con la alerta fatal unrecognized_name(112), para prevenir los ataques ALPACA; los clientes DEBERÍAN abortar si el servidor confirma el SNI pero presenta un certificado de otro nombre (sección 3.7) (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json no registra este RFC) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Comodines acotados | `una etiqueta, la de más a la izquierda` | Cliente TLS | [RFC 9525](https://www.rfc-editor.org/rfc/rfc9525) · un identificador presentado con comodín solo es válido si tiene un único asterisco y es la etiqueta completa más a la izquierda; si no, DEBE ignorarse; el comodín solo coincide con una etiqueta (sección 6.3); los comodines pueden avalar servidores falsos o con errores del dominio (sección 7.1) (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json no registra este RFC) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Comprobación de revocación | `obligatoria, falla cerrada` | Cliente TLS | [NIST SP 800-52 Rev.2](https://csrc.nist.gov/pubs/sp/800/52/r2/final) · se debe comprobar el estado de revocación de cada certificado de la ruta con OCSP o con una CRL (sección 4.5.1); los servidores deben usar certificados de una CA que publique la revocación por OCSP (sección 3.2) Cobertura parcial: no dice qué hacer si el servicio de revocación no responde. (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; el enlace es el de csrc.nist.gov); [RFC 9325](https://www.rfc-editor.org/rfc/rfc9325) · las implementaciones TLS DEBEN implementar una estrategia para desconfiar de los certificados revocados; el OCSP básico tiene problemas de escala y privacidad y los clientes suelen continuar si el servicio no responde (sección 7.5) Cobertura parcial: el RFC describe ese comportamiento sin recomendarlo; fallar cerrado ante un estado desconocido es criterio del patrón. (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json no registra este RFC) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Almacén de confianza acotado | `solo las CA aprobadas` | Cliente TLS | [NIST SP 800-52 Rev.2](https://csrc.nist.gov/pubs/sp/800/52/r2/final) · tener demasiados anclajes de confianza instalados en el cliente aumenta la probabilidad de que el cliente sea engañado; los clientes no deben sobrepoblar su almacén con certificados de CA verificables por certificación cruzada (sección 4.5.2) (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; el enlace es el de csrc.nist.gov); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-17: incluir en los almacenes de confianza que gestiona la organización solo los anclajes de confianza aprobados. Cobertura parcial: no dice cuántos. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
| Prueba de posesión de la clave del servidor | `requerida` | Servidor TLS | [RFC 8446](https://www.rfc-editor.org/rfc/rfc8446) · el mensaje CertificateVerify da prueba explícita de que el extremo posee la clave privada del certificado; los servidores DEBEN enviarlo al autenticarse con certificado y DEBE ir justo antes de Finished (sección 4.4.3) (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json no registra este RFC) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
| 0-RTT desactivado | `no se acepta` | Servidor TLS | [RFC 8446](https://www.rfc-editor.org/rfc/rfc8446) · TLS no ofrece protección inherente contra la repetición de los datos 0-RTT; un atacante de red puede duplicar un envío de datos tempranos (sección 8) (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json no registra este RFC); [NIST SP 800-52 Rev.2](https://csrc.nist.gov/pubs/sp/800/52/r2/final) · en general el servidor no debería aceptar datos 0-RTT; si los acepta, debería usar tickets de un solo uso según la sección 8 de RFC 8446 (sección 3.6) (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; el enlace es el de csrc.nist.gov); [RFC 9325](https://www.rfc-editor.org/rfc/rfc9325) · las aplicaciones DEBEN evitar los datos 0-RTT salvo que exista una especificación explícita para su protocolo que aclare cuándo son apropiados y seguros (sección 3.10) (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json no registra este RFC) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V13 |
| Claves de sesión fuera del registro | `no se registran` | Servidor TLS | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-12: establecer y administrar las claves criptográficas con los requisitos de gestión que defina la organización. Cobertura parcial: no menciona registros ni claves de sesión de TLS. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V14 |
| Vencimiento máximo de la excepción heredada | `90 días` | Servidor TLS | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-5: actualizar el plan de acción y de hitos con la periodicidad que defina la organización. Cobertura parcial: no fija un plazo; los 90 días son un valor de laboratorio. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V15 |
| Campos del evento TLS | `ocho campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros deben establecer el tipo de evento, cuándo y dónde ocurrió, la fuente, el resultado y la identidad de los sujetos u objetos asociados. Cobertura parcial: los ocho campos concretos son criterio del patrón. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría con el contenido definido en AU-3 para los eventos que el sistema puede auditar. Cobertura parcial: no fija campos. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V16 |
| Error de conexión genérico | `sin detalle` | Cliente TLS | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error que den la información necesaria para corregir el fallo sin revelar información que se pueda explotar. Cobertura parcial: no habla de TLS. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V17 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; no se leyó la página de csrc.nist.gov de SP 800-53. De los RFC se leyeron el 2026-12-23 en `www.rfc-editor.org` (fuente no registrada: `sources.json` registra otros RFC, no estos): RFC 8446 (secciones 4.1.3, 4.4.2.2, 4.4.2.4, 4.4.3 y 8), RFC 9325 (3.1.1, 3.2, 3.4, 3.7, 3.10, 7.1 y 7.5) y RFC 9525 (4.1, 6.1.1, 6.3, 6.6 y 7.1). NIST SP 800-52 Rev.2 se leyó el 2026-12-23 en su PDF de `nvlpubs.nist.gov` (fuente no registrada; csrc.nist.gov sí está registrada y es el enlace): secciones 3.1, 3.2, 3.6, 4.1, 4.5.1 y 4.5.2. Donde la fuente dice «should», «must» o «may», la cláusula lo conserva («debería», «debe», «puede»). Los parámetros con valor propio del patrón o sin texto que los pida llevan la etiqueta «hipótesis».

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Versión preferida TLS 1.3 | RFC 9325 (3.1.1) y SP 800-52r2 (3.1 y 4.1) piden soportar TLS 1.2 y preferir o soportar TLS 1.3; ningún texto leído exige solo TLS 1.3. **Discrepancia:** que TLS 1.2 exija una excepción es criterio del patrón, más estricto que las fuentes; SP 800-52r2 permite desactivar TLS 1.2 si no hace falta |
| Verificación del par obligatoria | SP 800-52r2 (4.5.1) y RFC 9525 (6.6) piden terminar la conexión si falla la validación; RFC 9525 admite un ajuste para desactivarlo pero no por defecto |
| Excepciones heredadas explícitas | **Parcial.** CA-5 trata de planes de acción y hitos; que cada excepción tenga responsable, motivo y fecha es criterio del patrón |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe contener un registro, no qué excluir |
| Nombre del certificado contra el nombre esperado | RFC 9525 (4.1, 6.1.1 y 6.3), RFC 9325 (7.1), SP 800-52r2 (4.5.1) |
| Señal de degradación respetada | RFC 8446 (4.1.3). El propio RFC dice que no protege si se usa RSA estático, y que muchos clientes y servidores de TLS 1.2 no se comportan como indica |
| Sin retroceso a texto claro | RFC 9325 (3.2) |
| Nombre de servidor no reconocido | RFC 9325 (3.7) usa DEBERÍA |
| Comodines acotados | RFC 9525 (6.3 y 7.1). Que el patrón no admita comodines parciales es lo que dice 6.3 |
| Comprobación de revocación | **Hipótesis.** SP 800-52r2 (4.5.1) exige comprobar la revocación; RFC 9325 (7.5) describe el comportamiento de continuar si OCSP no responde; fallar cerrado es criterio del patrón |
| Almacén de confianza acotado | SP 800-52r2 (4.5.2); SC-17 no dice cuántas CA |
| Prueba de posesión de la clave del servidor | RFC 8446 (4.4.3) |
| 0-RTT desactivado | RFC 8446 (8), SP 800-52r2 (3.6, sobre aceptar datos 0-RTT en el servidor: en general no deberían aceptarse) y RFC 9325 (3.10) |
| Claves de sesión fuera del registro | **Hipótesis.** SC-12 trata de gestión de claves; ninguna fuente leída trata el registro de claves de sesión |
| Vencimiento máximo de la excepción heredada | **Hipótesis (valor).** Ninguna fuente fija el plazo; los 90 días y el tope de 1 a 180 días del test son de laboratorio |
| Campos del evento TLS | **Hipótesis (valor).** AU-3 y AU-12 dicen qué debe contener un registro; los ocho campos son criterio del patrón |
| Error de conexión genérico | **Hipótesis.** SI-11 pide mensajes sin información explotable; no habla de TLS |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Versión preferida TLS 1.3 | `1.3` | el cliente solo completa un handshake en TLS 1.3; TLS 1.2 y anteriores solo con una excepción vigente (V03) | Un atacante o un servidor mal configurado empuja la conexión a una versión débil. | Los sistemas que solo hablan TLS 1.2 o anterior dejan de conectar hasta migrarse o hasta tener una excepción. | V01 |
| Verificación del par obligatoria | `requerida` | el cliente valida cadena, vigencia y nombre; no existe un modo de laboratorio que desactive la verificación | Un impostor intercepta el tráfico cifrado con un certificado cualquiera. | Los entornos de prueba con certificados propios necesitan una raíz de confianza de laboratorio (V11). | V02 |
| Excepciones heredadas explícitas | `con vencimiento` | toda excepción para un sistema antiguo tiene responsable, motivo y fecha límite vigente; sin eso el servidor no admite la versión | Excepciones permanentes y olvidadas. | Plazos muy cortos obligan a renovar sin revisión. | V03 |
| Datos excluidos del registro | `credenciales, tokens y contenido de la sesión` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido de la sesión | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Nombre del certificado contra el nombre esperado | `nombre esperado por el cliente` | el cliente compara el nombre al que quiere conectarse, no el que presenta el servidor, con los nombres alternativos del certificado y aborta si no coinciden | Un certificado válido de otro servicio se acepta y el impostor lee el tráfico. | Los servicios internos con nombres improvisados o por dirección IP necesitan un certificado con ese nombre. | V05 |
| Señal de degradación respetada | `abortar` | el cliente que ofreció TLS 1.3 y recibe una versión inferior con la señal de degradación aborta, aunque tenga una excepción vigente | Un atacante activo fuerza TLS 1.2 y la excepción de un servidor antiguo lo deja pasar. | Un servidor intermedio que reescribe el handshake deja de funcionar y hay que corregirlo. | V06 |
| Sin retroceso a texto claro | `prohibido` | si el canal TLS no se negocia, la conexión falla; el cliente no continúa en texto claro | Un atacante en la ruta quita la actualización a TLS y la conversación sigue sin protección. | Los servicios que solo ofrecen texto claro dejan de ser alcanzables hasta migrarlos. | V07 |
| Nombre de servidor no reconocido | `abortar el handshake` | el servidor aborta con unrecognized_name ante un nombre que no sirve y no presenta un certificado por defecto | Un servicio responde con el certificado por defecto a un nombre ajeno y un ataque entre protocolos lo aprovecha. | Los clientes con un SNI mal escrito fallan en lugar de recibir un certificado inútil. | V08 |
| Comodines acotados | `una etiqueta, la de más a la izquierda` | el cliente acepta *.dominio solo para un nivel y descarta los comodines con asterisco parcial, doble o en otra posición | Un certificado comodín avala un servidor no previsto de otro nivel del dominio. | Los servicios con varios niveles de subdominio necesitan un certificado por nivel. | V09 |
| Comprobación de revocación | `obligatoria, falla cerrada` | un certificado revocado o con estado desconocido se rechaza | Un certificado robado y revocado se sigue aceptando. | Una caída del servicio de revocación corta las conexiones; hay que dimensionarlo y decidir si se acepta un estado en caché. | V10 |
| Almacén de confianza acotado | `solo las CA aprobadas` | el almacén contiene solo las CA aprobadas para el servicio; una CA ajena no valida | Una CA que no debería ser de confianza emite un certificado que el cliente acepta. | Cada CA nueva exige una revisión antes de entrar; las integraciones con terceros tardan más. | V11 |
| Prueba de posesión de la clave del servidor | `requerida` | el handshake solo termina si el servidor demuestra posesión de la clave del certificado que presentó | Alguien que copió el certificado público, sin la clave, se hace pasar por el servidor. | Los módulos de hardware o balanceadores que firman fuera del servidor añaden latencia y hay que dimensionarlos. | V12 |
| 0-RTT desactivado | `no se acepta` | el servidor rechaza los datos tempranos y exige un handshake completo | Una petición con efectos se repite porque un atacante duplica los datos tempranos. | Se pierde la reducción de latencia en las reanudaciones. | V13 |
| Claves de sesión fuera del registro | `no se registran` | ni los registros ni las trazas del servidor guardan claves de sesión ni secretos del handshake | Quien lee los registros puede descifrar el tráfico capturado. | Sin ese material no se puede descifrar una captura para depurar; se depura en un entorno de prueba aislado. | V14 |
| Vencimiento máximo de la excepción heredada | `90 días` | ninguna excepción dura más de 90 días sin renovarse con una nueva revisión; el servidor rechaza plazos mayores | Una excepción con un plazo de años equivale a una excepción permanente. | Plazos muy cortos obligan a renovar de forma automática y sin revisión. | V15 |
| Campos del evento TLS | `ocho campos` | cada decisión deja un evento con marca de tiempo, correlation_id, referencia del sujeto, decisión, motivo, versión de política, versión TLS y nombre del servidor | No se puede reconstruir quién se conectó a qué y por qué se aceptó o se rechazó. | Más campos aumentan el volumen y el cuidado con los datos personales. | V16 |
| Error de conexión genérico | `sin detalle` | la aplicación recibe solo el código, el correlation_id y la decisión; el motivo (otro nombre, vencido, revocado) queda en el registro | El error enseña a un atacante qué comprobación falló y cómo afinar su certificado. | Quien depura necesita el registro para saber el motivo. | V17 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Cliente TLS | [Parámetros del componente](config.yaml) | [Versión preferida TLS 1.3](Validacion.md#v01)<br>[Verificación del par obligatoria](Validacion.md#v02)<br>[Nombre del certificado contra el nombre esperado](Validacion.md#v05)<br>[Señal de degradación respetada](Validacion.md#v06)<br>[Sin retroceso a texto claro](Validacion.md#v07)<br>[Comodines acotados](Validacion.md#v09)<br>[Comprobación de revocación](Validacion.md#v10)<br>[Almacén de confianza acotado](Validacion.md#v11)<br>[Error de conexión genérico](Validacion.md#v17) |
| Servidor TLS | [Parámetros del componente](config.yaml) | [Excepciones heredadas explícitas](Validacion.md#v03)<br>[Nombre de servidor no reconocido](Validacion.md#v08)<br>[Prueba de posesión de la clave del servidor](Validacion.md#v12)<br>[0-RTT desactivado](Validacion.md#v13)<br>[Claves de sesión fuera del registro](Validacion.md#v14)<br>[Vencimiento máximo de la excepción heredada](Validacion.md#v15) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del evento TLS](Validacion.md#v16) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado. El script define las verificaciones de las reglas, de parámetro a caso y de coherencia. |
| [`pruebas/test_tls_simulado.py`](pruebas/test_tls_simulado.py) | Escrito a mano, no generado. Levanta un handshake TLS simulado en 127.0.0.1 que lee `config.yaml`: implementa en pocas líneas la versión con excepción, la señal de degradación, el texto claro, el nombre esperado con la regla de comodines, la revocación, el almacén de confianza, la prueba de posesión, el SNI desconocido, los datos tempranos, las claves de sesión, el plazo de las excepciones, el error genérico y el evento de cada decisión. Comprueba el criterio de V01 a V17 y que cada variante defectuosa (un valor relajado) lo incumpla. No hay cliente ni servidor TLS, CA ni OCSP reales y no genera tráfico: todo es memoria, como máximo 5 llamadas sueltas por caso, y los certificados son diccionarios. El cliente HTTP del test ignora `HTTP_PROXY`. | Propuesto, sintético, no ejecutado. |

Casos que siguen en parte manuales contra un entorno real (modo «Parcial»): el handshake real y el registro del servidor (V01, V03, V08, V13, V15), la validación real de la ruta y de la revocación (V02, V10, V11), la biblioteca TLS real (V05, V09, V12), el cliente real (V06, V07), el registro real (V04, V14, V16) y la aplicación real (V17). Ninguna prueba de este patrón, simulada o manual, debe generar tráfico contra servicios ajenos ni contra producción.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_tls_simulado.py -v   # offline, simulador en 127.0.0.1
```

## Operación y escenarios de fallo

- Certificado vencido: la conexión falla; no se desactiva la verificación (V02).
- Servidor heredado: excepción con responsable, motivo y fecha límite no mayor que el máximo; si vence, la conexión se rechaza (V03 y V15).
- Raíz de confianza comprometida: retirarla del almacén (V11).
- Servicio de revocación caído: las conexiones fallan cerradas (V10); decidir con antelación si se acepta un estado en caché.
- Un intermediario que reescribe el handshake y hace saltar la señal de degradación se corrige; no se desactiva la comprobación (V06).
- Reanudación con datos tempranos: se rechazan; el cliente repite con un handshake completo (V13).

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; los RFC 8446, 9325 y 9525 y NIST SP 800-52 Rev.2 con su texto (ver «Qué respalda cada cita y qué falta»). OWASP no se cita: ningún texto de OWASP leído trata este patrón. No se leyeron RFC 5280 (validación de la ruta), RFC 6066 ni RFC 6960 (OCSP).
- **Valores:** los 90 días y el tope de 1 a 180 días son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Versión:** el patrón exige TLS 1.3; RFC 9325 y SP 800-52r2 aceptan TLS 1.2 como mínimo. La diferencia es criterio del patrón.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo, escucha solo en 127.0.0.1 y no usa TLS real.
- **Cifrados y curvas:** los conjuntos de cifrado, las longitudes de clave y los algoritmos de firma (SC-13) no se modelan.
- **Dependencia de otros dominios:** la validación de TLS en el código de la aplicación y las bibliotecas (dominio 07) y la gestión del ciclo de vida de certificados no se modelan aquí; solo se registra la dependencia.
- **`Baseline.md` y `contrato.json`:** se alinearon con `config.yaml` y `casos.json` en la ola 6; la fuente de verdad es `config.yaml`.
- **OSA:** SP-029 se leyó en su tarjeta local; ver «Estándares y fundamentos técnicos».
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Inventariar conexiones, versiones y excepciones.
2. Activar la verificación obligatoria y el nombre esperado, con un almacén de confianza acotado.
3. Registrar las excepciones con responsable, motivo y fecha límite.
4. Desactivar los datos tempranos, el texto claro y el registro de claves de sesión.
5. Definir los ocho campos del evento y el error genérico.
6. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-8, SC-8(1), SC-23, SC-12, SC-17, IA-9, CA-5, AU-3, AU-12 y SI-11. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov no se leyó.
- [NIST SP 800-52 Rev.2](https://csrc.nist.gov/pubs/sp/800/52/r2/final) (Guidelines for the Selection, Configuration, and Use of TLS Implementations): secciones 3.1, 3.2, 3.6, 4.1, 4.5.1 y 4.5.2, leídas en el PDF de `nvlpubs.nist.gov` el 2026-12-23 (fuente no registrada). No se leyeron los apartados de conjuntos de cifrado, extensiones ni autenticación del cliente.
- [RFC 8446](https://www.rfc-editor.org/rfc/rfc8446) (TLS 1.3: 4.1.3, 4.4.2.2, 4.4.2.4, 4.4.3 y 8), [RFC 9325](https://www.rfc-editor.org/rfc/rfc9325) (recomendaciones: 3.1.1, 3.2, 3.4, 3.7, 3.10, 7.1 y 7.5) y [RFC 9525](https://www.rfc-editor.org/rfc/rfc9525) (identidad del servicio: 4.1, 6.1.1, 6.3, 6.6 y 7.1): leídos en rfc-editor.org el 2026-12-23 (fuente no registrada). RFC 6125, que RFC 9525 reemplaza, no se usó.
- [OSA SP-029 Zero Trust Architecture](../../../../osa/patterns/sp-029.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-029/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta local; la página original y la API no se leyeron. La amenaza T-ZTA-005 (intermediario en la red interna; SC-08, SC-13, SC-23, IA-08) corresponde en parte con «Verificación del par obligatoria» (V02) y «Nombre del certificado contra el nombre esperado» (V05) por SC-23 y SC-08. SC-13 (cifrado) e IA-08 no se modelan. Sin correspondencia con V01, V03, V04 y V06 a V17. SP-029 no es un patrón de TLS.
- Los demás valores (plazo de las excepciones y campos del evento) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo los RFC 8446, 9325 y 9525, NIST SP 800-52 Rev.2 y el catálogo OSCAL local. Current/Target/GAP corporativos no establecidos.
