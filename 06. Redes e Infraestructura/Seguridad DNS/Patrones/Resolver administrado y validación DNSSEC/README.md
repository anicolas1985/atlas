# Resolver administrado y validación DNSSEC

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Los clientes usan solo resolvers autorizados que validan DNSSEC, y un intento de saltarlos o una respuesta inválida se detiene.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-23, controles NIST SP 800-53 contrastados con el catálogo OSCAL 5.2.0; RFC 4035, 5011, 7858 y 8484 y NIST SP 800-81 Rev.3 leídos en su texto; tarjeta OSA SP-016 leída por un agente (ola 6, tanda 2); sin revisión humana ni revisión independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Resolver administrado, validación DNSSEC, política de consulta y control de salida DNS |
| Cobertura de la ola 6 | Además del alcance original: transporte cifrado y autenticado del cliente al resolver y su sin retroceso a texto claro, bloqueo de DNS cifrado no autorizado, ancla de confianza con actualización automática y espera de aceptación, fuente de hora autenticada, caché de fallos, recursión solo para clientes internos, resolvers redundantes, alertas por volumen y por etiqueta larga, retención del registro, respuesta mínima y campos del evento |
| Fuera de alcance | Protección y firma de las zonas propias en el servidor autoritativo, filtrado de contenido y DNS protector con listas de reputación, minimización de QNAME y las extensiones de error del protocolo |

## Aplicabilidad

**Úsalo cuando:** los equipos pueden usar cualquier resolver y el DNS se manipula o se usa para filtrar datos sin que nadie lo vea.

**No lo uses (o adáptalo) cuando:** no hay DNS propio ni requisitos de integridad de respuestas.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un equipo infectado usa un resolver externo para consultar dominios del atacante con datos codificados en los nombres. La organización no ve nada porque su resolver nunca interviene, y las respuestas falsas tampoco se detectan.

**La idea.** Los clientes solo consultan resolvers autorizados; el firewall bloquea el DNS hacia otros destinos. El resolver valida la cadena DNSSEC cuando la zona está firmada y devuelve error ante respuestas inválidas, en lugar de pasarlas.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El cliente solo usa el resolver administrado**

Cualquier consulta DNS directa a otro servidor se bloquea.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CLI["Cliente corporativo<br/>&nbsp;"]
  A["👤 Cliente corporativo<br/>consulta DNS"]
  BLQ{{"🧱 Bloqueo de DNS directo<br/>solo resolvers autorizados"}}
 end
 A -->|"F05 · ¿consulta a un resolver autorizado?"| BLQ
 style CLI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Cliente corporativo → Bloqueo de DNS directo | Regla de red | destino, puerto y protocolo (53, 853, DoH conocido, DoQ) | 🔒 interno | Se bloquea el DNS hacia destinos no autorizados, en texto claro o cifrado. |

**2. El resolver consulta y valida**

Consulta al autoritativo y valida la firma con la cadena DNSSEC.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CLI["Cliente corporativo<br/>&nbsp;"]
  A["👤 Cliente corporativo<br/>consulta DNS"]
 end
 subgraph RES["Resolver recursivo<br/>&nbsp;"]
  B["🛡️ Resolver recursivo<br/>política y DNSSEC"]
 end
 subgraph AUT["DNS autoritativo<br/>&nbsp;"]
  C[("⚙️ DNS autoritativo<br/>zona firmada o no")]
  DNK[/"🔑 Cadena DNSSEC<br/>DS · DNSKEY"/]
 end
 A -->|"F01 · consulta DNS"| B
 B -->|"F02 · respuesta autoritativa"| C
 C -.->|"F06 · cadena de confianza"| DNK
 style CLI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style RES fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style AUT fill:#f5f5f4,stroke:#78716c,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Cliente corporativo → Resolver recursivo | DNS cifrado (DoT 853 o DoH 443) con autenticación del servidor | qname, qtype, client_ref, query_id | 🔒 interno | El cliente autentica al resolver; el resolver acepta recursión solo de clientes internos y valida la política de consulta y la cadena DNSSEC. |
| F02 | Resolver recursivo → DNS autoritativo | Respuesta DNS y registro | qname, rcode, dnssec_status, policy | 🔒 interno | El resolver valida las firmas y la cadena; una respuesta que no valida no sale del resolver. |
| F06 | DNS autoritativo → Cadena DNSSEC | Validación DNSSEC | DS, DNSKEY, RRSIG | 🔒 interno | Una firma que no encadena a una clave de confianza o que está fuera de su ventana de validez: la respuesta se descarta. |

**3. El resolver mantiene su ancla y su hora**

La clave raíz y el reloj sostienen la validación: ambos se actualizan solo de fuentes autenticadas.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph RES["Resolver recursivo<br/>&nbsp;"]
  B["🛡️ Resolver recursivo<br/>política y DNSSEC"]
  ANC[/"🗝 Ancla de confianza<br/>clave raíz"/]
 end
 subgraph TIM["Fuente de hora<br/>&nbsp;"]
  TM["🕒 Fuente de hora<br/>primaria y respaldo"]
 end
 B -.->|"F08 · actualización del ancla"| ANC
 B -->|"F09 · consulta de hora"| TM
 style RES fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style TIM fill:#f5f5f4,stroke:#78716c,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#0891b2,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Resolver recursivo → Ancla de confianza | Actualización automática del ancla de confianza (RFC 5011) | DNSKEY nuevo, firma de una clave vigente, días observado | 🔒 interno | La clave nueva se acepta solo si la firma una clave ya confiable y tras la espera de aceptación. |
| F09 | Resolver recursivo → Fuente de hora | Protocolo de hora con autenticación (NTS) | marca de tiempo, autenticación del servidor | 🔒 interno | Se rechaza una hora sin autenticar; si falla la fuente primaria se usa la de respaldo. |

**4. Se responde con lo validado**

Una respuesta que no valida se descarta; solo lo validado entra en caché y el cliente recibe solo el resultado.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CLI["Cliente corporativo<br/>&nbsp;"]
  A["👤 Cliente corporativo<br/>consulta DNS"]
 end
 subgraph RES["Resolver recursivo<br/>&nbsp;"]
  B["🛡️ Resolver recursivo<br/>política y DNSSEC"]
  CAC[("⚡ Caché validada")]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F07 · guardar lo validado"| CAC
 B -->|"F03 · resultado"| A
 B -.->|"F04 · decisión y correlación"| L
 style CLI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style RES fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Resolver recursivo → Caché validada | Escritura de caché | nombre, TTL, estado de validación | 🔒 interno | Solo se cachea lo validado; el fallo se recuerda poco tiempo. |
| F03 | Resolver recursivo → Cliente corporativo | Respuesta por canal autenticado | correlation_id, rcode | 🔒 interno | El cliente recibe solo el código de resultado y el correlation_id; el motivo queda en el registro. |
| F04 | Resolver recursivo → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, subject_ref, decisión, reason_code, versión de política, dnssec_status | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟫 Terceros · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F09 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Cliente corporativo<br/>consulta DNS
 participant n_BLQ as 🧱 Bloqueo de DNS directo<br/>solo resolvers autorizados
 participant n_B as 🛡️ Resolver recursivo<br/>política y DNSSEC
 participant n_CAC as ⚡ Caché validada
 participant n_ANC as 🗝 Ancla de confianza<br/>clave raíz
 participant n_C as ⚙️ DNS autoritativo<br/>zona firmada o no
 participant n_DNK as 🔑 Cadena DNSSEC<br/>DS · DNSKEY
 participant n_TM as 🕒 Fuente de hora<br/>primaria y respaldo
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_BLQ: 1. El cliente solo usa el resolver administrado
 n_A->>n_BLQ: F05 · ¿consulta a un resolver autorizado?
 end
 rect rgb(236,253,245)
 Note over n_A,n_DNK: 2. El resolver consulta y valida
 n_A->>n_B: F01 · consulta DNS
 n_B->>n_C: F02 · respuesta autoritativa
 n_C-->>n_DNK: F06 · cadena de confianza
 end
 rect rgb(255,244,229)
 Note over n_B,n_TM: 3. El resolver mantiene su ancla y su hora
 n_B-->>n_ANC: F08 · actualización del ancla
 n_B->>n_TM: F09 · consulta de hora
 end
 rect rgb(245,243,255)
 Note over n_A,n_L: 4. Se responde con lo validado
 n_B->>n_CAC: F07 · guardar lo validado
 n_B->>n_A: F03 · resultado
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una consulta

El cliente solo puede salir hacia los resolvers autorizados: el firewall bloquea el puerto 53 y el DNS cifrado hacia destinos no autorizados (F05). Se conecta al resolver por DoT o DoH y rechaza al servidor cuyo certificado no autentica; si el canal cifrado falla, no reintenta en texto claro (F01). El resolver acepta recursión solo de clientes internos, y hay al menos dos para que la caída de uno no empuje a abrir resolvers externos. Consulta al autoritativo (F02) y valida la cadena (F06) contra el ancla de confianza (la clave raíz) y contra su propia hora, que toma solo de una fuente autenticada (F09). El ancla se actualiza sola cuando la raíz rota su clave, pero solo acepta una clave nueva firmada por una vigente y vista durante 30 días (F08). Si la respuesta no valida, el resolver devuelve SERVFAIL, no la guarda en la caché de respuestas y recuerda el fallo unos segundos (F07). El cliente recibe solo el código de resultado y el correlation_id (F03); el motivo, la consulta y el estado DNSSEC quedan en el registro (F04), con alertas por volumen y por etiquetas largas y con una retención definida. Todos los valores son hipótesis de laboratorio.

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Obligar al resolver"]
  direction TB
  sp1[" "]:::sep
  c1_1["Resolvers autorizados"]:::ctl
  c1_2["Bloqueo de DNS cifrado no autorizado"]:::ctl
  c1_3["Transporte cifrado y autenticado"]:::ctl
  c1_4["Sin retroceso a texto claro"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3 ~~~ c1_4
 end
 subgraph S2["2 · Acotar el servicio"]
  direction TB
  sp2[" "]:::sep
  c2_1["Recursión solo para clientes internos"]:::ctl
  c2_2["Resolvers redundantes"]:::ctl
  c2_3["TTL de la caché de fallos"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3
 end
 subgraph S3["3 · Validar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Validación DNSSEC"]:::ctl
  c3_2["Respuesta inválida como error"]:::ctl
  c3_3["Ancla de confianza y actualización automática"]:::ctl
  c3_4["Espera de aceptación de una clave nueva"]:::ctl
  c3_5["Fuente de hora autenticada"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3 ~~~ c3_4 ~~~ c3_5
 end
 subgraph S4["4 · Observar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Registro de consultas"]:::ctl
  c4_2["Volumen de consultas por cliente"]:::ctl
  c4_3["Longitud de etiqueta para alerta"]:::ctl
  c4_4["Retención del registro de consultas"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3 ~~~ c4_4
 end
 subgraph S5["5 · Registrar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Datos excluidos del registro"]:::ctl
  c5_2["Respuesta mínima al cliente"]:::ctl
  c5_3["Campos del evento de resolución"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c1_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v17" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v16" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c3_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c3_5 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v18" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v19" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un cliente usa un resolver no autorizado para evadir controles"]:::amen
  g1_2["Un cliente usa DNS cifrado hacia un proveedor público"]:::amen
  g1_3["Un servidor falso se hace pasar por el resolver"]:::amen
  g1_4["Exfiltración de datos en nombres de dominio"]:::amen
  g1_5["Respuesta falsa por envenenamiento de caché"]:::amen
  g1_6["Una respuesta inválida se entrega como si fuera buena"]:::amen
  g1_7["Una hora falsa hace aceptar firmas vencidas"]:::amen
  g1_8["La rotación de la clave raíz rompe la validación"]:::amen
  g1_9["Un resolver abierto se usa para amplificar ataques"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; RFC y SP 800-81r3 con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SC-7(5)"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SC-8"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SC-20"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · SC-21"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · SC-22"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · SC-45(1)"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · SC-45(2)"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · CM-7"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · SI-4"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · AU-11"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_14["NIST SP 800-81 Rev.3 · DNS seguro (4.2 y 4.3)"]:::fund
  g2_15["RFC 4035 (DNSSEC), RFC 5011 (anclas), RFC 7858 (DoT) y RFC 8484 (DoH)"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14 ~~~ g2_15
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v17" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_15 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Obligar al resolver** — _¿Quién resuelve y por qué canal?_<br>Si falla: evasión de controles o resolver suplantado.
- **2 · Acotar el servicio** — _¿Quién puede usar el resolver y qué pasa si falla?_<br>Si falla: resolver abierto, caída total o fallos amplificados.
- **3 · Validar** — _¿La respuesta es auténtica?_<br>Si falla: envenenamiento o validación que falla sola.
- **4 · Observar** — _¿Qué se consulta?_<br>Si falla: exfiltración invisible.
- **5 · Registrar** — _¿Qué decisión se tomó y qué se dice al cliente?_<br>Si falla: sin trazabilidad o con detalle de más.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Obligar al resolver | Resolvers autorizados | [Validacion.md#v01](Validacion.md#v01) |
|  | Bloqueo de DNS cifrado no autorizado | [Validacion.md#v08](Validacion.md#v08) |
|  | Transporte cifrado y autenticado | [Validacion.md#v06](Validacion.md#v06) |
|  | Sin retroceso a texto claro | [Validacion.md#v07](Validacion.md#v07) |
| 2 · Acotar el servicio | Recursión solo para clientes internos | [Validacion.md#v17](Validacion.md#v17) |
|  | Resolvers redundantes | [Validacion.md#v16](Validacion.md#v16) |
|  | TTL de la caché de fallos | [Validacion.md#v12](Validacion.md#v12) |
| 3 · Validar | Validación DNSSEC | [Validacion.md#v02](Validacion.md#v02) |
|  | Respuesta inválida como error | [Validacion.md#v03](Validacion.md#v03) |
|  | Ancla de confianza y actualización automática | [Validacion.md#v09](Validacion.md#v09) |
|  | Espera de aceptación de una clave nueva | [Validacion.md#v10](Validacion.md#v10) |
|  | Fuente de hora autenticada | [Validacion.md#v11](Validacion.md#v11) |
| 4 · Observar | Registro de consultas | [Validacion.md#v04](Validacion.md#v04) |
|  | Volumen de consultas por cliente | [Validacion.md#v13](Validacion.md#v13) |
|  | Longitud de etiqueta para alerta | [Validacion.md#v14](Validacion.md#v14) |
|  | Retención del registro de consultas | [Validacion.md#v15](Validacion.md#v15) |
| 5 · Registrar | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |
|  | Respuesta mínima al cliente | [Validacion.md#v18](Validacion.md#v18) |
|  | Campos del evento de resolución | [Validacion.md#v19](Validacion.md#v19) |

**Riesgos cubiertos:** [Un cliente usa un resolver no autorizado para evadir controles](Validacion.md#v01) · [Un cliente usa DNS cifrado hacia un proveedor público](Validacion.md#v08) · [Un servidor falso se hace pasar por el resolver](Validacion.md#v06) · [Exfiltración de datos en nombres de dominio](Validacion.md#v04) · [Respuesta falsa por envenenamiento de caché](Validacion.md#v02) · [Una respuesta inválida se entrega como si fuera buena](Validacion.md#v03) · [Una hora falsa hace aceptar firmas vencidas](Validacion.md#v11) · [La rotación de la clave raíz rompe la validación](Validacion.md#v09) · [Un resolver abierto se usa para amplificar ataques](Validacion.md#v17)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; RFC y SP 800-81r3 con su texto):** [NIST SP 800-53 Rev.5 · SC-7(5)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-20](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-21](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-22](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-45(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-45(2)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-81 Rev.3 · DNS seguro (4.2 y 4.3)](README.md#estándares-y-fundamentos-técnicos) · [RFC 4035 (DNSSEC), RFC 5011 (anclas), RFC 7858 (DoT) y RFC 8484 (DoH)](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | E · Elevación de privilegios | Un cliente usa DNS cifrado (DoT, DoH o DoQ) hacia un proveedor público y esquiva el bloqueo del puerto 53 | Bloqueo de DoT, DoH conocido y DoQ hacia destinos no autorizados | Bloqueo de DNS cifrado no autorizado | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Un cliente usa un resolver no autorizado para evadir controles | Resolvers autorizados y bloqueo de salida | Resolvers autorizados | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | I · Divulgación de información | Exfiltración de datos en nombres de dominio | Registro y alertas sobre consultas anómalas | Registro de consultas | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Un servidor falso se hace pasar por el resolver autorizado y entrega respuestas falsas | El cliente rechaza al resolver cuyo certificado no autentica | Transporte cifrado y autenticado | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Un atacante en la ruta bloquea el canal cifrado para que el cliente caiga a texto claro y falsifique respuestas | Sin reintento en texto claro | Sin retroceso a texto claro | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F01 | D · Denegación de servicio | El resolver acepta recursión de cualquier origen y se usa para amplificar ataques contra terceros | La recursión se limita a clientes internos | Recursión solo para clientes internos | [V17](Validacion.md#v17) | escrito en parte, no ejecutado |
| F01 | D · Denegación de servicio | Un solo resolver cae y todos los clientes quedan sin resolución | Al menos dos resolvers autorizados | Resolvers redundantes | [V16](Validacion.md#v16) | escrito en parte, no ejecutado |
| F01 | I · Divulgación de información | Un cliente infectado exfiltra datos con un volumen anómalo de consultas | Alerta por volumen de consultas por cliente | Volumen de consultas por cliente | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F01 | I · Divulgación de información | Un cliente infectado exfiltra datos en etiquetas largas y codificadas | Alerta por longitud de etiqueta | Longitud de etiqueta para alerta | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | Respuesta falsa por envenenamiento de caché | Validación DNSSEC | Validación DNSSEC | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | Una respuesta inválida se entrega como si fuera buena | Devolver error ante una respuesta inválida | Respuesta inválida como error | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F06 | T · Manipulación | Un DNSKEY o un DS falso se presenta como parte de la cadena de confianza | Validación de la cadena desde el ancla de confianza | Validación DNSSEC | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | Un atacante con una clave comprometida agrega una clave propia como ancla | Espera de aceptación de 30 días y firma de una clave ya confiable | Espera de aceptación de una clave nueva | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F08 | D · Denegación de servicio | La raíz rota su clave, el resolver no la sigue y toda zona firmada falla | Actualización automática del ancla | Ancla de confianza y actualización automática | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F09 | T · Manipulación | Una hora falsa hace aceptar firmas vencidas o rechazar firmas vigentes | Fuente de hora primaria y de respaldo, autenticadas | Fuente de hora autenticada | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F07 | T · Manipulación | Se guarda y se reutiliza una respuesta inválida en la caché | Solo se cachea lo validado | TTL de la caché de fallos | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F07 | D · Denegación de servicio | Un fallo transitorio queda recordado demasiado tiempo y una zona ya corregida sigue sin resolver | TTL corto en la caché de fallos | TTL de la caché de fallos | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Solo código de resultado al cliente; motivo detallado solo en el registro | Respuesta mínima al cliente | [V18](Validacion.md#v18) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión con siete campos | Campos del evento de resolución | [V19](Validacion.md#v19) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro de consultas se conserva sin límite y sirve para seguir a las personas | Retención definida | Retención del registro de consultas | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio por flujo.** Los nueve flujos llevan análisis STRIDE. F05 y F01 cruzan el límite de la zona no confiable; F02, F06 y F09 cruzan hacia terceros (el autoritativo, la cadena y la fuente de hora); F08 actualiza la clave que sostiene toda la validación; F07 decide qué se guarda y por cuánto tiempo; F03 y F04 llevan lo que se dice al cliente y lo que prueba la decisión.

**Etiquetas STRIDE.** F01 mezcla seis categorías porque es el flujo central: suplantación del resolver (S), degradación a texto claro (T), evasión y recursión abierta (E y D), exfiltración (I). La fila de F02 «Una respuesta inválida se entrega como si fuera buena» estaba como denegación de servicio (D) y pasó a manipulación (T): lo que se acepta es un dato falso, no una indisponibilidad. La indisponibilidad por validación que falla sola está en F07 (fallo recordado demasiado tiempo) y en F08 (ancla desactualizada).

**Filas reasignadas y nuevas.** La fila de F03 «La respuesta revela por qué falló la validación» citaba «Datos excluidos del registro» (V05), que trata del registro y no de la respuesta; ahora la sostiene «Respuesta mínima al cliente» (V18). La fila de F04 «No se puede demostrar qué decisión se tomó y por qué» citaba V05 y ahora la sostiene «Campos del evento de resolución» (V19); V05 sigue con la fila de F04 sobre credenciales y tokens. Los IDs F01 a F07 y V01 a V05 se conservaron; F08, F09 y V06 a V19 son nuevos.

### Flujos sin análisis STRIDE

Ninguno. F05, F06 y F07 estaban sin análisis en la versión anterior y ahora lo tienen: F05 decide qué DNS cifrado sale de la red, F06 decide qué cadena se acepta y F07 decide qué se guarda en la caché y por cuánto tiempo.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Cliente corporativo → Bloqueo de DNS directo | Regla de red | destino, puerto y protocolo (53, 853, DoH conocido, DoQ) | 🔒 interno | Se bloquea el DNS hacia destinos no autorizados, en texto claro o cifrado. |
| F01 | Cliente corporativo → Resolver recursivo | DNS cifrado (DoT 853 o DoH 443) con autenticación del servidor | qname, qtype, client_ref, query_id | 🔒 interno | El cliente autentica al resolver; el resolver acepta recursión solo de clientes internos y valida la política de consulta y la cadena DNSSEC. |
| F02 | Resolver recursivo → DNS autoritativo | Respuesta DNS y registro | qname, rcode, dnssec_status, policy | 🔒 interno | El resolver valida las firmas y la cadena; una respuesta que no valida no sale del resolver. |
| F06 | DNS autoritativo → Cadena DNSSEC | Validación DNSSEC | DS, DNSKEY, RRSIG | 🔒 interno | Una firma que no encadena a una clave de confianza o que está fuera de su ventana de validez: la respuesta se descarta. |
| F08 | Resolver recursivo → Ancla de confianza | Actualización automática del ancla de confianza (RFC 5011) | DNSKEY nuevo, firma de una clave vigente, días observado | 🔒 interno | La clave nueva se acepta solo si la firma una clave ya confiable y tras la espera de aceptación. |
| F09 | Resolver recursivo → Fuente de hora | Protocolo de hora con autenticación (NTS) | marca de tiempo, autenticación del servidor | 🔒 interno | Se rechaza una hora sin autenticar; si falla la fuente primaria se usa la de respaldo. |
| F07 | Resolver recursivo → Caché validada | Escritura de caché | nombre, TTL, estado de validación | 🔒 interno | Solo se cachea lo validado; el fallo se recuerda poco tiempo. |
| F03 | Resolver recursivo → Cliente corporativo | Respuesta por canal autenticado | correlation_id, rcode | 🔒 interno | El cliente recibe solo el código de resultado y el correlation_id; el motivo queda en el registro. |
| F04 | Resolver recursivo → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, subject_ref, decisión, reason_code, versión de política, dnssec_status | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"qname": "app.lab.example", "qtype": "A", "dnssec_status": "bogus", "rcode": "SERVFAIL"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Resolvers autorizados | `lista explícita` | Resolver recursivo | [NIST SP 800-81 Rev.3](https://csrc.nist.gov/pubs/sp/800/81/r3/final) · las organizaciones deberían bloquear el DNS saliente de la red interna hacia internet, salvo hacia los servidores autorizados a comunicarse con servidores de internet (por ejemplo, reenviadores), con reglas de firewall o ACL de router; y restringir los stub resolvers a DNS cifrado solo con servicios autorizados donde sea posible (sección 4.2.2). (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; de la página de csrc.nist.gov solo se leyó el resumen); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7(5): denegar por defecto el tráfico de red y permitirlo por excepción. Cobertura parcial: es general, no habla de DNS. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Validación DNSSEC | `habilitada` | Resolver recursivo | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-21: solicitar y realizar la autenticación del origen de los datos y la verificación de su integridad en las respuestas de resolución de nombres que el sistema recibe de fuentes autoritativas. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-20: dar artefactos de autenticación e integridad junto con los datos autoritativos y permitir verificar la cadena de confianza entre dominios padre e hijo. Cobertura parcial: describe el lado autoritativo; el patrón valida y no firma zonas propias. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [RFC 4035](https://www.rfc-editor.org/rfc/rfc4035) · un resolver consciente de seguridad DEBE poder distinguir cuatro estados de un RRset: seguro, inseguro, falso (bogus) e indeterminado (sección 4.3). Cobertura parcial: define los estados, no obliga a que todo resolver recursivo valide. (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json solo registra otros RFC); [NIST SP 800-81 Rev.3](https://csrc.nist.gov/pubs/sp/800/81/r3/final) · para validar hay que configurar el servidor para que valide y configurar una o más claves públicas como anclas de confianza (sección 4.2.5). (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; de la página de csrc.nist.gov solo se leyó el resumen) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Respuesta inválida como error | `SERVFAIL` | Resolver recursivo | [RFC 4035](https://www.rfc-editor.org/rfc/rfc4035) · si ninguna RRSIG se puede validar, la respuesta DEBERÍA considerarse mala (BAD); si la validación servía una consulta recursiva, el servidor DEBE devolver RCODE 2 al cliente de origen, y DEBE devolver la respuesta completa si y solo si la consulta traía el bit CD (sección 5.5). Cobertura parcial: el bit CD no se modela. (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json solo registra otros RFC); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-21: solicitar y realizar la autenticación del origen y la verificación de integridad de las respuestas recibidas. Cobertura parcial: no dice qué se devuelve al cliente. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Registro de consultas | `habilitado` | Resolver recursivo | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: proveer la capacidad de generar registros para los tipos de evento definidos y con el contenido de AU-3. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-81 Rev.3](https://csrc.nist.gov/pubs/sp/800/81/r3/final) · el registro del tráfico DNS debería capturar el tráfico actual e histórico para análisis forense y respuesta a incidentes, y debería integrarse con otros registros del sistema; las consultas a dominios que el DNS protector clasifica como maliciosos o no autorizados siempre deberían registrarse (sección 2.1.3). (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; de la página de csrc.nist.gov solo se leyó el resumen) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: asegurar que los registros contienen qué ocurrió, cuándo, dónde, el origen, el resultado y la identidad asociada. Cobertura parcial: dice qué debe contener un registro, no qué excluir. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Transporte cifrado y autenticado | `DoT o DoH con autenticación del servidor` | Cliente corporativo | [RFC 7858](https://www.rfc-editor.org/rfc/rfc7858) · en el perfil de privacidad oportunista el cliente puede no validar al resolver y queda expuesto a atacantes activos en la ruta que eliminan la privacidad (sección 4.1); en el perfil con clave fijada fuera de banda el cliente usa solo servidores que puede autenticar y DEBE tratar el fallo de validación de la huella SPKI como un error no recuperable (sección 4.2). Cobertura parcial: la autenticación por nombre se define en otro RFC, que no se leyó. (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json solo registra otros RFC); [RFC 8484](https://www.rfc-editor.org/rfc/rfc8484) · este protocolo DEBE usarse con el esquema https (sección 5); el canal HTTPS protege la interacción entre cliente y servidor pero no da la integridad de la respuesta que da DNSSEC, y los dos son compatibles e independientes (sección 9). (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json solo registra otros RFC); [NIST SP 800-81 Rev.3](https://csrc.nist.gov/pubs/sp/800/81/r3/final) · todas las variedades de DNS cifrado admiten la autenticación del servidor, lo que exige un certificado en cada servidor que reciba consultas cifradas, emitido por una CA de internet o interna; los servidores deben configurarse para permitir solo los cifrados de SP 800-52 (sección 4.2.1.3). (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; de la página de csrc.nist.gov solo se leyó el resumen); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-8: proteger la confidencialidad o la integridad de la información transmitida. Cobertura parcial: general, no habla de DNS. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Sin retroceso a texto claro | `deshabilitado` | Cliente corporativo | [RFC 7858](https://www.rfc-editor.org/rfc/rfc7858) · los clientes y servidores DEBEN NO usar el puerto 853 para DNS en texto claro, y los clientes DEBEN NO enviar (ni los servidores responder) mensajes en texto claro en ningún puerto usado para DNS sobre TLS, incluso tras un fallo del handshake; no usar el puerto 53 para DNS sobre TLS evita complicar la elección y reduce el riesgo de ataques de degradación (sección 3.1). Cobertura parcial: la regla es del puerto de DNS sobre TLS; extenderla a todo el cliente es criterio del patrón. (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json solo registra otros RFC) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Bloqueo de DNS cifrado no autorizado | `puertos 53, 853, DoH conocidos y DoQ` | Bloqueo de DNS directo | [NIST SP 800-81 Rev.3](https://csrc.nist.gov/pubs/sp/800/81/r3/final) · bloquear el DoT no autorizado con reglas de firewall o ACL (TCP 853 es fácil de bloquear); bloquear el DoH no autorizado con RPZ y reglas de firewall (es más difícil porque usa el mismo puerto TCP 443 que TLS); bloquear el DoQ (UDP 853); y usar gestión de dispositivos para impedir que los usuarios configuren DNS cifrado externo no aprobado (sección 4.2.2). (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; de la página de csrc.nist.gov solo se leyó el resumen); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-7: configurar el sistema para ofrecer solo las capacidades definidas y prohibir o restringir las funciones, puertos, protocolos y servicios que defina la organización. Cobertura parcial: es general, no habla de DNS. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Ancla de confianza y actualización automática | `clave raíz; actualización automática` | Resolver recursivo | [RFC 4035](https://www.rfc-editor.org/rfc/rfc4035) · un resolver consciente de seguridad DEBE poder configurarse con al menos una clave pública o DS de confianza y DEBERÍA poder configurarse con varias; sin ancla no puede validar firmas (sección 4.4). (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json solo registra otros RFC); [RFC 5011](https://www.rfc-editor.org/rfc/rfc5011) · un resolver puede actualizar el ancla de un punto de confianza sin intervención humana en la mayoría de los casos; el documento no trata la configuración inicial de las anclas (sección 1). (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json solo registra otros RFC); [NIST SP 800-81 Rev.3](https://csrc.nist.gov/pubs/sp/800/81/r3/final) · se debería configurar la clave raíz de internet como ancla de confianza (sección 4.2.5); si una zona rota sus claves y el resolver no actualiza la suya, las respuestas firmadas de esa zona fallan la validación, y los administradores deberían habilitar la rotación automática y vigilar los registros, porque confiar en actualizaciones manuales es riesgoso (sección 4.2.6). (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; de la página de csrc.nist.gov solo se leyó el resumen) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Espera de aceptación de una clave nueva | `30 días` | Resolver recursivo | [RFC 5011](https://www.rfc-editor.org/rfc/rfc5011) · el resolver DEBE NO tratar la clave nueva como ancla hasta que venza la espera Y haya obtenido y validado un DNSKEY RRset posterior a esa espera que la contenga (sección 2.2); la espera de aceptación es de 30 días o el vencimiento del TTL original del primer DNSKEY RRset que la contuvo, lo que sea mayor (sección 2.4.1). El propio documento dice que la espera mitiga pero no resuelve el problema de una clave comprometida. (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json solo registra otros RFC) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Fuente de hora autenticada | `primaria y respaldo, autenticadas` | Resolver recursivo | [RFC 4035](https://www.rfc-editor.org/rfc/rfc4035) · la hora actual del validador DEBE ser menor o igual que la de expiración de la RRSIG y mayor o igual que la de inicio (sección 5.3.1). (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json solo registra otros RFC); [NIST SP 800-81 Rev.3](https://csrc.nist.gov/pubs/sp/800/81/r3/final) · la validación DNSSEC y la del certificado del DNS cifrado necesitan saber la hora actual; los servidores deberían tener un conjunto primario y otro de respaldo de fuentes de hora y un medio seguro de contactarlas, por ejemplo NTS (sección 4.3.1). (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; de la página de csrc.nist.gov solo se leyó el resumen); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-45(1): comparar el reloj con una fuente de hora autoritativa y sincronizarlo cuando la diferencia supere un umbral definido. Cobertura parcial: no dice cómo autenticar la fuente. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-45(2): identificar una fuente de hora secundaria en otra región y sincronizar con ella si la primaria no está disponible. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
| TTL de la caché de fallos | `30 s (laboratorio)` | Caché validada | [RFC 4035](https://www.rfc-editor.org/rfc/rfc4035) · un resolver puede guardar datos con firma inválida en una caché de fallos (BAD cache), con restricciones: DEBE asignar un TTL, que DEBERÍA ser pequeño para mitigar el efecto de guardar el resultado de un ataque; DEBERÍA contar los fallos y responder desde la caché de fallos solo cuando superan un umbral; y DEBE NO devolver RRsets de la caché de fallos salvo que no deba validarlos (sección 4.7). Cobertura parcial: el umbral de fallos no se modela y los 30 s son del laboratorio. (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json solo registra otros RFC) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Volumen de consultas por cliente | `50 por minuto (laboratorio)` | Resolver recursivo | [NIST SP 800-81 Rev.3](https://csrc.nist.gov/pubs/sp/800/81/r3/final) · los controles contra la exfiltración por DNS deberían considerar patrones como un volumen de consultas mayor al normal desde un host, un patrón de consultas inusual o cambiante, nombres raros medidos por entropía y nombres de dominios maliciosos conocidos (sección 4.2.4). Cobertura parcial: no fija ningún número. (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; de la página de csrc.nist.gov solo se leyó el resumen); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-4: monitorear el sistema para detectar ataques e indicios de ataques. Cobertura parcial: no habla de DNS. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
| Longitud de etiqueta para alerta | `40 caracteres (laboratorio)` | Resolver recursivo | [NIST SP 800-81 Rev.3](https://csrc.nist.gov/pubs/sp/800/81/r3/final) · entre los patrones de la exfiltración por DNS figuran las consultas a nombres que parecen raros, que se detectan midiendo la entropía de los nombres consultados (sección 4.2.4). Cobertura parcial: el documento habla de entropía, no de longitud; medir la longitud de una etiqueta es una aproximación del patrón. (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; de la página de csrc.nist.gov solo se leyó el resumen) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V14 |
| Retención del registro de consultas | `30 días (laboratorio)` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-11: retener los registros de auditoría durante un periodo definido por la organización para apoyar investigaciones posteriores a un incidente y cumplir requisitos regulatorios y de la organización. Cobertura parcial: no fija el periodo. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-81 Rev.3](https://csrc.nist.gov/pubs/sp/800/81/r3/final) · el registro DNS debería capturar tráfico actual e histórico para análisis forense y respuesta a incidentes (sección 2.1.3). Cobertura parcial: no fija el periodo. (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; de la página de csrc.nist.gov solo se leyó el resumen) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V15 |
| Resolvers redundantes | `al menos 2` | Resolver recursivo | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-22: asegurar que los sistemas que prestan en conjunto el servicio de resolución de nombres de la organización toleren fallas e implementen separación de roles interna y externa. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-81 Rev.3](https://csrc.nist.gov/pubs/sp/800/81/r3/final) · los stub resolvers suelen configurarse para enviar consultas a dos o más servidores recursivos y así dar cierta tolerancia a fallas (sección 5, descripción, no requisito); los servidores DNS, como servicio crítico, deberían ser lo más resilientes y disponibles posible (sección 2.3.2). (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; de la página de csrc.nist.gov solo se leyó el resumen) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V16 |
| Recursión solo para clientes internos | `solo clientes internos` | Resolver recursivo | [NIST SP 800-81 Rev.3](https://csrc.nist.gov/pubs/sp/800/81/r3/final) · no conviene permitir consultas desde internet al servidor recursivo; los servidores recursivos deberían aceptar consultas solo de hosts internos y hacer la recursión para ellos (sección 4.3); y no es buena práctica que un servidor accesible desde internet haga a la vez de autoritativo y recursivo (sección 4). (contrastada con el texto del PDF de la publicación, leído el 2026-12-23 en nvlpubs.nist.gov; fuente no registrada: sources.json no registra ese host; de la página de csrc.nist.gov solo se leyó el resumen); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-22: asegurar la tolerancia a fallas y la separación de roles interna y externa de los sistemas que prestan el servicio de resolución. Cobertura parcial: no menciona la recursión abierta. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V17 |
| Respuesta mínima al cliente | `solo código de resultado` | Resolver recursivo | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para la corrección sin revelar información explotable. Cobertura parcial: no habla de DNS. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [RFC 4035](https://www.rfc-editor.org/rfc/rfc4035) · el servidor DEBE devolver RCODE 2 al cliente cuando la validación falla (sección 5.5). Cobertura parcial: define el código, no si se explica el motivo; el RFC de errores extendidos no se leyó. (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json solo registra otros RFC) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V18 |
| Campos del evento de resolución | `siete campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: asegurar que los registros contienen qué ocurrió, cuándo, dónde, el origen, el resultado y la identidad asociada. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: proveer la capacidad de generar registros para los tipos de evento definidos y con el contenido de AU-3. Cobertura parcial: los campos concretos son criterio del patrón. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V19 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; no se leyó la página de csrc.nist.gov de SP 800-53. De los RFC se leyeron el 2026-12-23 en `www.rfc-editor.org` (fuente no registrada: `sources.json` registra otros RFC, no estos): RFC 4033 (solo las definiciones de los estados de seguridad), RFC 4035 (secciones 3.2, 4.3 a 4.7, 5.3.1, 5.5 y 7), RFC 5011 (secciones 1, 2.2 y 2.4), RFC 7858 (secciones 3.1, 3.2, 4.1 y 4.2) y RFC 8484 (secciones 5, 5.1, 9 y 10). NIST SP 800-81 Rev.3 (marzo 2026) se leyó el 2026-12-23 en su PDF de `nvlpubs.nist.gov` (fuente no registrada); de la página de csrc.nist.gov solo se leyó el resumen. Donde la fuente dice «should», «must» o «may», la cláusula lo conserva («debería», «debe», «puede»). Los parámetros con valor numérico o con un mecanismo propio del patrón llevan la etiqueta «hipótesis».

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Resolvers autorizados | SP 800-81r3 (4.2.2) pide bloquear el DNS saliente salvo hacia servidores autorizados; SC-7(5) es la regla general de denegar por defecto. La versión anterior citaba SC-20 y SC-21, que tratan de otra cosa (firmar y verificar); se retiraron de este parámetro |
| Validación DNSSEC | SC-21 pide verificar origen e integridad de lo que recibe el resolver; RFC 4035 (4.3) define los cuatro estados. **Parcial:** ningún texto leído obliga a validar a todo resolver recursivo; SC-20 describe el lado autoritativo y el patrón no firma zonas |
| Respuesta inválida como error | RFC 4035 (5.5): el servidor DEBE devolver RCODE 2 y la respuesta completa solo si la consulta traía el bit CD. **Parcial:** el bit CD no se modela |
| Registro de consultas | AU-12 pide generar registros y SP 800-81r3 (2.1.3) lo pide para análisis forense. El texto no fija qué consultas ni cuánto detalle |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe contener un registro, no qué excluir |
| Transporte cifrado y autenticado | RFC 7858 (4.1 y 4.2) y RFC 8484 (5, 9) y SP 800-81r3 (4.2.1). **Parcial:** el perfil de autenticación por nombre de RFC 7858 está en otro RFC que no se leyó; SC-8 es general. Los cifrados permitidos son los de SP 800-52, que no se leyó |
| Sin retroceso a texto claro | **Hipótesis.** RFC 7858 (3.1) prohíbe el texto claro en el puerto de DNS sobre TLS, también tras un fallo del handshake; extender la regla a todo el cliente es criterio del patrón |
| Bloqueo de DNS cifrado no autorizado | SP 800-81r3 (4.2.2) lista DoT, DoH y DoQ y advierte que DoH comparte el puerto 443. **Residual:** un DoH hacia un servidor que no está en la lista no se distingue de HTTPS |
| Ancla de confianza y actualización automática | RFC 4035 (4.4), RFC 5011 (1) y SP 800-81r3 (4.2.5, 4.2.6). RFC 5011 no trata la configuración inicial del ancla |
| Espera de aceptación de una clave nueva | RFC 5011 (2.2 y 2.4.1): los 30 días (o el TTL, el mayor) salen del RFC. El RFC dice que la espera mitiga pero no resuelve la clave comprometida. No se leyó RFC 9364 ni el plan de rotación real de la raíz |
| Fuente de hora autenticada | RFC 4035 (5.3.1) exige la ventana de validez; SP 800-81r3 (4.3.1) pide fuente primaria y de respaldo con medio seguro (NTS); SC-45(1) y SC-45(2). El texto no define NTS ni se leyó su RFC |
| TTL de la caché de fallos | **Hipótesis (valor).** RFC 4035 (4.7) pide un TTL pequeño y que no se devuelva de la caché de fallos lo que debe validarse; los 30 s son del laboratorio, y el umbral de fallos que el RFC recomienda no se modela |
| Volumen de consultas por cliente | **Hipótesis.** SP 800-81r3 (4.2.4) nombra el volumen anormal sin fijar un número; el 50 por minuto es del laboratorio |
| Longitud de etiqueta para alerta | **Hipótesis.** SP 800-81r3 (4.2.4) habla de entropía de los nombres, no de longitud; medir la longitud es una aproximación del patrón |
| Retención del registro de consultas | **Hipótesis (valor).** AU-11 y SP 800-81r3 (2.1.3) piden retener para investigar sin fijar el periodo; los 30 días son del laboratorio. Ninguna fuente leída trata el costo de privacidad |
| Resolvers redundantes | SC-22 pide tolerancia a fallas; SP 800-81r3 (5) solo describe que los stubs suelen configurarse con dos o más servidores recursivos. La redundancia de 2 es criterio del patrón |
| Recursión solo para clientes internos | SP 800-81r3 (4 y 4.3). SC-22 habla de separación de roles interna y externa sin nombrar la recursión abierta |
| Respuesta mínima al cliente | **Hipótesis.** SI-11 pide mensajes sin información explotable; RFC 4035 (5.5) define el código. El RFC de errores extendidos de DNS no se leyó y puede añadir detalle que el patrón no quiere dar |
| Campos del evento de resolución | **Hipótesis (valor).** AU-3 y AU-12 dicen qué debe contener un registro y que se genere; los siete campos son criterio del patrón |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Resolvers autorizados | `lista explícita` | los clientes consultan solo resolvers de una lista; el firewall bloquea el DNS hacia el resto | Se evaden los controles y la visibilidad. | Casos legítimos de resolver externo (servicios cloud) requieren excepción. | V01 |
| Validación DNSSEC | `habilitada` | validar la cadena DNSSEC de las zonas firmadas; una zona sin firma (insegura) se responde sin marcarla como validada | Respuestas manipuladas se aceptan. | Zonas mal firmadas del exterior fallan; se vigila y se informa. | V02 |
| Respuesta inválida como error | `SERVFAIL` | una respuesta inválida se devuelve como error (SERVFAIL, RCODE 2), no se entrega al cliente | El cliente recibe una respuesta manipulada. | Un fallo de firma legítimo causa indisponibilidad; se coordina con el dueño de la zona. | V03 |
| Registro de consultas | `habilitado` | registrar las consultas con acceso acotado, para detectar anomalías y reconstruir incidentes | Exfiltración y comunicación de malware pasan inadvertidas. | El registro de consultas es un dato personal sensible; se limita el acceso. | V04 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
| Transporte cifrado y autenticado | `DoT o DoH con autenticación del servidor` | el cliente consulta solo por DoT (853) o DoH (443) y rechaza al resolver cuyo certificado no autentica | Un atacante en la ruta suplanta al resolver y entrega respuestas falsas o lee las consultas. | Los dispositivos sin soporte de DNS cifrado necesitan un reenviador interno; el cifrado oculta el DNS a las herramientas de inspección de red. | V06 |
| Sin retroceso a texto claro | `deshabilitado` | si falla la conexión cifrada, el cliente no reintenta en el puerto 53 hacia un resolver externo ni en texto claro; falla y se reporta | Un atacante bloquea el puerto 853 o 443 y el cliente cae a texto claro, donde puede falsificar respuestas. | Una falla del canal cifrado deja sin resolución al cliente hasta restablecerlo; se mitiga con resolvers redundantes. | V07 |
| Bloqueo de DNS cifrado no autorizado | `puertos 53, 853, DoH conocidos y DoQ` | además del puerto 53, se bloquean DoT, DoH hacia servidores conocidos y DoQ hacia destinos no autorizados | Un cliente usa DNS cifrado hacia un proveedor público y la organización no ve ni controla nada. | El bloqueo de DoH por lista de servidores conocidos nunca es completo y puede romper aplicaciones que traen su propio resolver. | V08 |
| Ancla de confianza y actualización automática | `clave raíz; actualización automática` | el resolver parte de la clave raíz como ancla y adopta por sí solo las claves nuevas que la cadena anuncia, para no fallar cuando la raíz rota | Un ancla desactualizada hace fallar toda zona firmada cuando la raíz rota su clave. | La actualización automática confía en lo que anuncia la cadena; se acota con la espera de aceptación de una clave nueva. | V09 |
| Espera de aceptación de una clave nueva | `30 días` | una clave nueva solo se acepta como ancla si la firma una clave ya confiable y si se vio durante al menos 30 días | Un atacante con una clave comprometida agrega una clave propia y se hace aceptar como ancla. | Una espera larga demora la adopción de una rotación legítima; con la actualización automática activa no hay costo operativo. | V10 |
| Fuente de hora autenticada | `primaria y respaldo, autenticadas` | el resolver acepta la hora solo de una fuente autenticada y pasa a la de respaldo, también autenticada, si falla la primaria | Una hora falsa hace aceptar firmas vencidas o rechazar firmas vigentes. | Sin una fuente de respaldo, una caída de la primaria deja el reloj a la deriva y la validación empieza a fallar. | V11 |
| TTL de la caché de fallos | `30 s (laboratorio)` | lo inválido nunca entra en la caché de respuestas; el fallo se recuerda como máximo 30 s (valor de laboratorio) para no amplificar el tráfico | Un fallo transitorio o provocado queda recordado y una zona legítima, ya corregida, sigue sin resolver. | Sin recordar el fallo, cada consulta repetida vuelve a pedir y validar contra el autoritativo y amplifica el tráfico. | V12 |
| Volumen de consultas por cliente | `50 por minuto (laboratorio)` | el resolver emite una alerta cuando un cliente supera 50 consultas por minuto (valor de laboratorio); el umbral real sale de la línea base de cada cliente | La exfiltración o el malware que consulta a ritmo alto pasa sin alerta. | Un umbral bajo alerta a clientes legítimos con ráfagas normales y el ruido se ignora. | V13 |
| Longitud de etiqueta para alerta | `40 caracteres (laboratorio)` | el resolver emite una alerta cuando una etiqueta del nombre supera los 40 caracteres (valor de laboratorio); no bloquea la consulta | Datos codificados en etiquetas largas salen sin alerta. | Un umbral bajo alerta sobre nombres legítimos largos (por ejemplo, de servicios de nube) y el ruido se ignora. | V14 |
| Retención del registro de consultas | `30 días (laboratorio)` | las consultas se conservan 30 días (valor de laboratorio) y luego se borran; el periodo real lo fija el dueño según el riesgo y la norma aplicable | El registro sirve de fuente de seguimiento de personas durante mucho tiempo, o de blanco de robo. | Una retención corta no alcanza para reconstruir una exfiltración lenta descubierta tarde. | V15 |
| Resolvers redundantes | `al menos 2` | el cliente tiene al menos dos resolvers autorizados; si cae uno responde el otro y nunca se abre un resolver externo | Un solo resolver caído deja sin resolución a todos, y la presión empuja a abrir resolvers externos. | Cada resolver adicional es más superficie que mantener y vigilar. | V16 |
| Recursión solo para clientes internos | `solo clientes internos` | el resolver rechaza (REFUSED) las consultas recursivas de orígenes que no son clientes internos | Un resolver abierto se usa para ataques de amplificación contra terceros y para sondear el caché. | Los clientes remotos legítimos deben llegar por la VPN o el acceso remoto, no directo. | V17 |
| Respuesta mínima al cliente | `solo código de resultado` | el cliente recibe el código de resultado y el correlation_id; el motivo de la falla (firma vencida, ancla, hora) queda solo en el registro | Quien consulta aprende cómo falla la validación y ajusta el ataque o aprovecha la configuración. | El cliente y el soporte tienen menos pistas para diagnosticar; se compensa con el correlation_id y el registro. | V18 |
| Campos del evento de resolución | `siete campos` | cada decisión deja un evento con marca de tiempo, correlation_id, referencia del cliente, decisión, motivo, versión de política y estado DNSSEC | No se puede demostrar qué se resolvió, para quién ni con qué validación. | Más volumen y más datos de personas en el registro; se mitiga con referencias opacas y retención definida. | V19 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Resolver recursivo | [Parámetros del componente](config.yaml) | [Resolvers autorizados](Validacion.md#v01)<br>[Validación DNSSEC](Validacion.md#v02)<br>[Respuesta inválida como error](Validacion.md#v03)<br>[Registro de consultas](Validacion.md#v04)<br>[Ancla de confianza y actualización automática](Validacion.md#v09)<br>[Espera de aceptación de una clave nueva](Validacion.md#v10)<br>[Fuente de hora autenticada](Validacion.md#v11)<br>[Volumen de consultas por cliente](Validacion.md#v13)<br>[Longitud de etiqueta para alerta](Validacion.md#v14)<br>[Resolvers redundantes](Validacion.md#v16)<br>[Recursión solo para clientes internos](Validacion.md#v17)<br>[Respuesta mínima al cliente](Validacion.md#v18) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v05)<br>[Retención del registro de consultas](Validacion.md#v15)<br>[Campos del evento de resolución](Validacion.md#v19) |
| Cliente corporativo | [Parámetros del componente](config.yaml) | [Transporte cifrado y autenticado](Validacion.md#v06)<br>[Sin retroceso a texto claro](Validacion.md#v07) |
| Bloqueo de DNS directo | [Parámetros del componente](config.yaml) | [Bloqueo de DNS cifrado no autorizado](Validacion.md#v08) |
| Caché validada | [Parámetros del componente](config.yaml) | [TTL de la caché de fallos](Validacion.md#v12) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado. El script define las verificaciones de las reglas, de parámetro a caso y de coherencia. |
| [`pruebas/test_dns_simulado.py`](pruebas/test_dns_simulado.py) | Escrito a mano, no generado. Levanta un resolver administrado simulado en 127.0.0.1 que lee `config.yaml`: implementa en pocas líneas el bloqueo de destinos y protocolos no autorizados, la conexión cifrada con autenticación y sin retroceso, la recursión solo para clientes internos, los resolvers redundantes, la validación de zonas contra un ancla y una hora, la actualización del ancla con espera de aceptación, la caché de fallos con TTL, las alertas por volumen y por etiqueta larga, la retención del registro, la respuesta mínima y el evento de cada decisión. Comprueba el criterio de V01 a V19 y que cada variante defectuosa (un valor relajado) lo incumpla. No hay resolver, firewall, autoritativo, servicio de hora ni red reales y no genera tráfico DNS real: todo es memoria, como máximo 56 llamadas sueltas por caso, las zonas son diccionarios y las horas y los días son números. | Propuesto, sintético, no ejecutado. |

Casos que siguen en parte manuales contra un entorno real (modo «Parcial»): el firewall real y las RPZ (V01 y V08), el handshake TLS real (V06), el cliente real (V07), el resolver real con RFC 5011 y la raíz real (V09 y V10), el servicio de hora real (V11), la caché real (V12), el resolver real con su registro y su borrado (V04, V05, V13 a V15 y V19), la conmutación real (V16), la exposición real (V17) y la respuesta real con sus extensiones de error (V18). Ninguna prueba de este patrón, simulada o manual, debe consultar resolvers ni autoritativos de terceros, tocar la raíz de internet, alterar un reloj real ni generar carga.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_dns_simulado.py -v   # offline, simulador en 127.0.0.1
```

## Operación y escenarios de fallo

- Resolver caído: redundancia (V16); no se abren resolvers externos y el cliente no cae a texto claro (V07).
- Zona externa mal firmada o vencida: el resolver devuelve SERVFAIL y recuerda el fallo poco tiempo (V12); se registra y se coordina con su dueño, no se desactiva la validación. SP 800-81r3 (4.1) cuenta entre las amenazas la gestión incorrecta de DNSSEC por el dueño del dominio, incluso sin malicia.
- Rotación de la clave raíz: el ancla se actualiza sola (V09); si no, toda zona firmada falla. Se vigilan los registros del resolver durante una rotación, como pide SP 800-81r3 (4.2.6).
- Hora a la deriva: la validación empieza a fallar o a aceptar lo vencido (V11); se usa la fuente de respaldo y se alerta por la desviación.
- Alerta de exfiltración: aislar el equipo y revisar. Las alertas por volumen y por etiqueta no bloquean (V13 y V14); un umbral bajo genera ruido.
- DNS cifrado y herramientas de red: el cifrado oculta el DNS a la inspección pasiva; el registro del resolver es la fuente de verdad (SP 800-81r3, 4.2.1.2).

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; los RFC 4035, 5011, 7858 y 8484 y NIST SP 800-81 Rev.3 con su texto (ver «Qué respalda cada cita y qué falta»). OWASP no se cita: ningún texto de OWASP leído trata este patrón. No se leyeron RFC 8310 (autenticación por nombre), RFC 9364, RFC 8914 (errores extendidos), RFC 7766, NIST SP 800-52 ni la documentación de ningún proveedor.
- **Valores:** los 30 segundos de la caché de fallos, los 50 por minuto, los 40 caracteres, los 30 días de retención, la redundancia de 2 y todos los valores de `config.yaml` son hipótesis de laboratorio, salvo los 30 días de espera de aceptación, que salen de RFC 5011; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo, escucha solo en 127.0.0.1 y no genera tráfico DNS real.
- **DoH hacia destinos desconocidos:** el bloqueo por lista de servidores conocidos no los cubre; SP 800-81r3 (4.2.2) lo reconoce. Un cliente con su propio resolver embebido puede esquivar el control sin que el patrón lo detecte.
- **Bit CD y bit AD:** el patrón no los modela. RFC 4035 (7) advierte que un atacante que fije CD o AD puede anular la protección de DNSSEC si el canal no es seguro; la defensa aquí es el canal cifrado y autenticado (V06).
- **Privacidad:** el registro de consultas es un dato personal sensible y alimenta el seguimiento de personas; el patrón limita la retención y el acceso, pero no decide quién lo ve. La minimización de QNAME (SP 800-81r3, 4.2.3) no se modela.
- **Protección del autoritativo:** la firma de zonas propias, la gestión de claves y las transferencias de zona están fuera de alcance; SC-20 solo se cita por la parte que el resolver consume.
- **Dependencia de otros dominios:** el certificado y el nombre del resolver (dominio 07, TLS), la identidad del cliente (dominio 04), la correlación y la detección de exfiltración (dominio 11) y la hora de la organización no se modelan aquí.
- **`Baseline.md` y `contrato.json`:** son el material original; `contrato.json` numera sus pruebas con otro criterio que `casos.json` y `Baseline.md` no incluye los parámetros nuevos. No se alinearon para no romper sus enlaces e IDs.
- **OSA:** SP-016 se leyó en su tarjeta local; ver «Estándares y fundamentos técnicos».
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Definir los resolvers autorizados (al menos dos) y limitar la recursión a clientes internos.
2. Activar la validación DNSSEC con la clave raíz como ancla y la actualización automática, y fijar una fuente de hora autenticada con respaldo.
3. Exigir DoT o DoH con autenticación del servidor en los clientes, sin retroceso a texto claro, y bloquear el DNS directo y el cifrado hacia destinos no autorizados.
4. Fijar el TTL de la caché de fallos y las alertas por volumen y por etiqueta larga con la línea base de cada cliente.
5. Definir la retención del registro, los siete campos del evento y la respuesta mínima al cliente.
6. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-7(5), SC-8, SC-20, SC-21, SC-22, SC-45(1), SC-45(2), CM-7, SI-4, SI-11, AU-3, AU-11 y AU-12. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov no se leyó.
- [NIST SP 800-81 Rev.3](https://csrc.nist.gov/pubs/sp/800/81/r3/final) (Secure DNS Deployment Guide, marzo 2026, sustituye a SP 800-81-2): secciones 2.1.3, 2.3.2, 4, 4.1, 4.2.1 a 4.2.6, 4.3, 4.3.1 y 5, leídas en el PDF de `nvlpubs.nist.gov` el 2026-12-23 (fuente no registrada); de la página de csrc.nist.gov solo se leyó el resumen. SP 800-81-2 (2013) figura como retirada en csrc.nist.gov y no se usó.
- [RFC 4035](https://www.rfc-editor.org/rfc/rfc4035) (modificaciones del protocolo DNSSEC, secciones 3.2, 4.3 a 4.7, 5.3.1, 5.5 y 7), [RFC 5011](https://www.rfc-editor.org/rfc/rfc5011) (actualización de anclas, secciones 1, 2.2 y 2.4), [RFC 7858](https://www.rfc-editor.org/rfc/rfc7858) (DNS sobre TLS, secciones 3.1, 3.2, 4.1 y 4.2) y [RFC 8484](https://www.rfc-editor.org/rfc/rfc8484) (DNS sobre HTTPS, secciones 5, 9 y 10): leídos en rfc-editor.org el 2026-12-23; las demás secciones no se leyeron. De RFC 4033 solo se leyeron las definiciones de los estados de seguridad.
- [OSA SP-016 DMZ Module](../../../../osa/patterns/sp-016.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-016/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta local; la página original y la API no se leyeron. La amenaza T-DZ-005 (envenenamiento de caché DNS y túneles DNS; SC-20, SC-21, SC-22, AU-06) corresponde en parte con «Validación DNSSEC» (V02), «Respuesta inválida como error» (V03), «TTL de la caché de fallos» (V12), «Resolvers redundantes» (V16) y «Recursión solo para clientes internos» (V17) por SC-21 y SC-22, y con «Registro de consultas» (V04), «Volumen de consultas por cliente» (V13) y «Longitud de etiqueta para alerta» (V14) para los túneles. AU-06 (revisión del registro) no se modela: el patrón alerta pero no define quién revisa. Sin correspondencia con V06 a V11, V15 y V18; OSA no trata el transporte cifrado del cliente ni la actualización del ancla.
- Los demás valores (TTL de fallos, volumen, etiqueta, retención, redundancia y campos del evento) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo los RFC 4035, 5011, 7858 y 8484, NIST SP 800-81 Rev.3 y el catálogo OSCAL local. Current/Target/GAP corporativos no establecidos.
