# Emisión y renovación ACME

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Los certificados se emiten y renuevan de forma automática solo a quien demuestra controlar el identificador, con peticiones firmadas, validación de DNS y destinos acotada y la clave privada protegida localmente.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-26, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Orden y desafío ACME, emisión por política, renovación anticipada y despliegue con verificación de cadena |
| Alcance ampliado (versión 0.2) | Firma de la cuenta con nonce, clave de cuenta separada de la del certificado, token y validación DNS, destinos de validación, límite de peticiones, comprobación de la cadena, política de dominios aprobados, cambio de política aprobado, error sin contenido del servidor validado y nueve campos del evento |
| Fuera de alcance | Gestión de la CA raíz y revocación detallada |
| Fuera de alcance ampliado (versión 0.2) | La CA y el DNS reales, la transparencia de certificados, la revocación, el almacenamiento de la clave en un módulo seguro, la inclusión de nombres internos en una CA pública y la confianza en la CA (anclas de confianza) |

## Aplicabilidad

**Úsalo cuando:** los certificados se piden a mano y caducan por sorpresa, o se emiten sin demostrar control del dominio.

**No lo uses (o adáptalo) cuando:** hay pocos certificados con un proceso manual controlado y evidencia equivalente.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un certificado de un servicio crítico caduca un sábado porque la renovación dependía de una persona. El servicio cae. En otro caso, alguien obtiene un certificado para un dominio que no controla porque la emisión no verificaba el desafío, o porque una respuesta DNS falsificada lo daba por cumplido.

**La idea.** El cliente ACME firma cada petición con la clave de su cuenta, crea una orden y demuestra el control del identificador, por ejemplo por DNS, con un token que elige la CA y consultas que validan DNSSEC y solo salen hacia destinos públicos. La CA emite según una política de dominios aprobados y el endpoint genera y guarda la clave privada solo localmente. La renovación empieza con margen y alerta si falla, y el endpoint comprueba la cadena y que clave y certificado correspondan.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El cliente pide el certificado**

Crea una orden, firma con su cuenta y demuestra el control del dominio con un desafío.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CLI["Cliente ACME<br/>&nbsp;"]
  A["👤 Cliente ACME<br/>pide certificados"]
  CHA{{"🧩 Desafío de dominio<br/>HTTP-01 · DNS-01"}}
 end
 subgraph CA["Autoridad certificadora<br/>&nbsp;"]
  B["🛡 CA<br/>verifica control e identificador"]
 end
 subgraph END["Endpoint TLS<br/>&nbsp;"]
  C[("⚙ Endpoint TLS<br/>instala y valida la cadena")]
 end
 A -->|"F01 · orden, desafío y solicitud"| B
 B -->|"F05 · verificar control del dominio"| CHA
 B -->|"F03 · resultado"| A
 C -->|"F09 · solicitud de certificado (CSR)"| A
 style CLI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style CA fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style END fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Cliente ACME → CA | HTTPS ACME con orden y desafío | identifier, order_ref, csr, challenge, firma de la cuenta, nonce | 🔒 interno | La CA verifica la firma de la cuenta y el nonce, el control del identificador y la política de emisión; el cliente protege la clave privada. |
| F05 | CA → Desafío de dominio | Desafío ACME | token, dominio, valor de la clave de autorización | 🔒 interno | La CA valida control del dominio antes de emitir, con un token propio, consultas DNS verificadas y solo hacia destinos públicos. |
| F03 | CA → Cliente ACME | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F09 | Endpoint TLS → Cliente ACME | Generación local de la solicitud | csr, san (sin la clave privada) | 🔒 interno | Solo viaja la solicitud con la clave pública; la clave privada se genera y queda en el endpoint. |

**2. La CA valida y emite**

Comprueba el desafío, emite el certificado y lo registra en transparencia.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CA["Autoridad certificadora<br/>&nbsp;"]
  B["🛡 CA<br/>verifica control e identificador"]
  CT[/"📜 Registro de transparencia<br/>Certificate Transparency"/]
 end
 subgraph END["Endpoint TLS<br/>&nbsp;"]
  C[("⚙ Endpoint TLS<br/>instala y valida la cadena")]
 end
 B -.->|"F06 · registrar certificado emitido"| CT
 B -->|"F02 · certificado emitido"| C
 style CA fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style END fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#d97706,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | CA → Registro de transparencia | Registro público | certificado, SCT | 🔒 interno | Todo certificado queda en transparencia |
| F02 | CA → Endpoint TLS | Descarga y despliegue del certificado | cert_ref, san, not_after, chain | 🔒 interno | El endpoint comprueba la correspondencia clave y certificado y que la cadena solo tenga certificados; los clientes validan la cadena. |

**3. Se instala y se renueva solo**

El endpoint carga el certificado; el monitor renueva antes del vencimiento y cada decisión se registra.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CA["Autoridad certificadora<br/>&nbsp;"]
  B["🛡 CA<br/>verifica control e identificador"]
 end
 subgraph END["Endpoint TLS<br/>&nbsp;"]
  C[("⚙ Endpoint TLS<br/>instala y valida la cadena")]
  MON{{"⏱ Monitor de vencimiento"}}
 end
 subgraph REG["Registro<br/>&nbsp;"]
  L[("🗄 Registro protegido")]
 end
 C -->|"F07 · programar renovación"| MON
 B -.->|"F04 · decisión y correlación"| L
 style CA fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style END fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style REG fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Endpoint TLS → Monitor de vencimiento | Evento programado | vencimiento, umbral | 🔒 interno | Se renueva antes del vencimiento, no después |
| F04 | CA → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, order_ref, identifier_ref, cert_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |

**4. Se administra la política de emisión**

Un cambio de dominios o de desafíos permitidos lo aprueba otra persona y deja un evento.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ADM["Administración de la política<br/>&nbsp;"]
  ADN["👤 Administrador de PKI<br/>cambia la política de emisión"]
 end
 subgraph CA["Autoridad certificadora<br/>&nbsp;"]
  B["🛡 CA<br/>verifica control e identificador"]
 end
 ADN -->|"F08 · cambiar la política de emisión"| B
 style ADM fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style CA fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Administrador de PKI → CA | Consola o API de administración de la CA | policy_ref, cambio, aprobador, dominio | 🔒 interno | Un cambio de dominios o de desafíos permitidos lo aprueba otra persona y deja un evento. |

_Zonas: 🟥 Zona no confiable · 🟨 Gobierno y decisión · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F09 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Cliente ACME<br/>pide certificados
 participant n_CHA as 🧩 Desafío de dominio<br/>HTTP-01 · DNS-01
 participant n_ADN as 👤 Administrador de PKI<br/>cambia la política de emisión
 participant n_B as 🛡 CA<br/>verifica control e identificador
 participant n_CT as 📜 Registro de transparencia<br/>Certificate Transparency
 participant n_C as ⚙ Endpoint TLS<br/>instala y valida la cadena
 participant n_MON as ⏱ Monitor de vencimiento
 participant n_L as 🗄 Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_C: 1. El cliente pide el certificado
 n_A->>n_B: F01 · orden, desafío y solicitud
 n_B->>n_CHA: F05 · verificar control del dominio
 n_B->>n_A: F03 · resultado
 n_C->>n_A: F09 · solicitud de certificado (CSR)
 end
 rect rgb(236,253,245)
 Note over n_B,n_C: 2. La CA valida y emite
 n_B-->>n_CT: F06 · registrar certificado emitido
 n_B->>n_C: F02 · certificado emitido
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se instala y se renueva solo
 n_C->>n_MON: F07 · programar renovación
 n_B-->>n_L: F04 · decisión y correlación
 end
 rect rgb(245,243,255)
 Note over n_ADN,n_B: 4. Se administra la política de emisión
 n_ADN->>n_B: F08 · cambiar la política de emisión
 end
```
<!-- /atlas:secuencia -->

## El recorrido de un certificado

El endpoint genera su clave privada y arma una solicitud (CSR) con la clave pública; la clave no sale de él (F09). El cliente ACME crea una orden firmada con la clave de su cuenta y un nonce que la CA emitió (F01). La CA comprueba la firma, el límite de peticiones, que el dominio esté en la política de emisión y que el CSR no traiga la clave de la cuenta. Elige un token aleatorio de al menos 128 bits y valida el control del dominio con un resolutor que valida DNSSEC y solo hacia destinos públicos (F05).

Si la validación cumple, la CA emite el certificado, lo registra en transparencia (F06) y lo entrega al endpoint (F02), que comprueba que la cadena solo tenga certificados y que el certificado corresponda a su clave. El cliente recibe un resultado sin contenido del servidor validado (F03). Cuando queda un tercio de la vida del certificado, el monitor lo renueva y alerta si falla mientras sigue vigente (F07). Cada decisión deja un evento con nueve campos y sin credenciales ni tokens (F04). Un administrador cambia la política de emisión con la aprobación de otra persona y deja un evento (F08).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Demostrar control"]
  direction TB
  sp1[" "]:::sep
  c1_1["Petición firmada con nonce de un solo uso"]:::ctl
  c1_2["Límite de peticiones por cuenta"]:::ctl
  c1_3["Política de emisión por dominios aprobados"]:::ctl
  c1_4["Desafío de control del identificador"]:::ctl
  c1_5["Token del desafío elegido por la CA con 128 bits"]:::ctl
  c1_6["Consultas DNS de validación con DNSSEC"]:::ctl
  c1_7["Validación solo hacia destinos públicos"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3 ~~~ c1_4 ~~~ c1_5 ~~~ c1_6 ~~~ c1_7
 end
 subgraph S2["2 · Proteger la clave"]
  direction TB
  sp2[" "]:::sep
  c2_1["Clave privada local protegida"]:::ctl
  c2_2["Clave de cuenta distinta de la del certificado"]:::ctl
  c2_3["Cadena PEM solo con certificados"]:::ctl
  c2_4["Correspondencia entre clave y certificado"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3 ~~~ c2_4
 end
 subgraph S3["3 · Renovar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Renovación anticipada"]:::ctl
  c3_2["Margen de renovación"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Datos excluidos del registro"]:::ctl
  c4_2["Campos del evento de emisión"]:::ctl
  c4_3["Error sin contenido del servidor validado"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3
 end
 subgraph S5["5 · Administrar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Cambio de política aprobado y registrado"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c1_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_5 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c1_6 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c1_7 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c2_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v16" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v17" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v15" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Se emite un certificado a quien no controla el dominio"]:::amen
  g1_2["El certificado caduca sin renovarse"]:::amen
  g1_3["La clave privada se copia o se envía a otros"]:::amen
  g1_4["El registro guarda credenciales o tokens"]:::amen
  g1_5["Se usa la clave de la cuenta como clave del certificado"]:::amen
  g1_6["Una petición firmada se repite"]:::amen
  g1_7["El cliente influye en el token del desafío"]:::amen
  g1_8["Una respuesta DNS falsificada gana el desafío"]:::amen
  g1_9["La CA consulta un servicio interno"]:::amen
  g1_10["Las órdenes saturan la CA"]:::amen
  g1_11["La cadena descargada trae una clave privada"]:::amen
  g1_12["Se instala un certificado que no corresponde a la clave"]:::amen
  g1_13["La renovación empieza tarde"]:::amen
  g1_14["Se emite para un dominio no aprobado"]:::amen
  g1_15["La política se amplía sin aprobación"]:::amen
  g1_16["No se puede demostrar qué se emitió"]:::amen
  g1_17["La respuesta revela contenido del servidor validado"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14 ~~~ g1_15 ~~~ g1_16 ~~~ g1_17
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; RFC 8555, NIST SP 800-57 y la hoja de registros de OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SC-17"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SC-12"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SC-13"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · IA-5"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · SC-23"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · SC-20"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · SC-21"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · SC-5"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · CM-5"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_15 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v15" "Abrir en el repositorio" _blank
 click g1_16 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v16" "Abrir en el repositorio" _blank
 click g1_17 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v17" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Demostrar control** — _¿Quién pide y quién controla el dominio?_<br>Si falla: emisión a impostores, peticiones repetidas o saturación.
- **2 · Proteger la clave** — _¿Dónde vive?_<br>Si falla: suplantación.
- **3 · Renovar** — _¿Antes de caducar?_<br>Si falla: caídas por vencimiento.
- **4 · Registrar** — _¿Qué se emitió?_<br>Si falla: sin trazabilidad.
- **5 · Administrar** — _¿Quién cambia la política?_<br>Si falla: emisión ampliada sin rastro.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Demostrar control | Petición firmada con nonce de un solo uso | [Validacion.md#v06](Validacion.md#v06) |
|  | Límite de peticiones por cuenta | [Validacion.md#v10](Validacion.md#v10) |
|  | Política de emisión por dominios aprobados | [Validacion.md#v14](Validacion.md#v14) |
|  | Desafío de control del identificador | [Validacion.md#v01](Validacion.md#v01) |
|  | Token del desafío elegido por la CA con 128 bits | [Validacion.md#v07](Validacion.md#v07) |
|  | Consultas DNS de validación con DNSSEC | [Validacion.md#v08](Validacion.md#v08) |
|  | Validación solo hacia destinos públicos | [Validacion.md#v09](Validacion.md#v09) |
| 2 · Proteger la clave | Clave privada local protegida | [Validacion.md#v03](Validacion.md#v03) |
|  | Clave de cuenta distinta de la del certificado | [Validacion.md#v05](Validacion.md#v05) |
|  | Cadena PEM solo con certificados | [Validacion.md#v11](Validacion.md#v11) |
|  | Correspondencia entre clave y certificado | [Validacion.md#v12](Validacion.md#v12) |
| 3 · Renovar | Renovación anticipada | [Validacion.md#v02](Validacion.md#v02) |
|  | Margen de renovación | [Validacion.md#v13](Validacion.md#v13) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
|  | Campos del evento de emisión | [Validacion.md#v16](Validacion.md#v16) |
|  | Error sin contenido del servidor validado | [Validacion.md#v17](Validacion.md#v17) |
| 5 · Administrar | Cambio de política aprobado y registrado | [Validacion.md#v15](Validacion.md#v15) |

**Riesgos cubiertos:** [Se emite un certificado a quien no controla el dominio](Validacion.md#v01) · [El certificado caduca sin renovarse](Validacion.md#v02) · [La clave privada se copia o se envía a otros](Validacion.md#v03) · [El registro guarda credenciales o tokens](Validacion.md#v04) · [Se usa la clave de la cuenta como clave del certificado](Validacion.md#v05) · [Una petición firmada se repite](Validacion.md#v06) · [El cliente influye en el token del desafío](Validacion.md#v07) · [Una respuesta DNS falsificada gana el desafío](Validacion.md#v08) · [La CA consulta un servicio interno](Validacion.md#v09) · [Las órdenes saturan la CA](Validacion.md#v10) · [La cadena descargada trae una clave privada](Validacion.md#v11) · [Se instala un certificado que no corresponde a la clave](Validacion.md#v12) · [La renovación empieza tarde](Validacion.md#v13) · [Se emite para un dominio no aprobado](Validacion.md#v14) · [La política se amplía sin aprobación](Validacion.md#v15) · [No se puede demostrar qué se emitió](Validacion.md#v16) · [La respuesta revela contenido del servidor validado](Validacion.md#v17)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; RFC 8555, NIST SP 800-57 y la hoja de registros de OWASP con su texto):** [NIST SP 800-53 Rev.5 · SC-17](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-13](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-23](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-20](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-21](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | S · Suplantación | Se emite un certificado a quien no controla el dominio | Desafío que demuestra control | Desafío de control del identificador | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | I · Divulgación de información | La clave privada se copia o se envía a otros | Clave privada protegida localmente | Clave privada local protegida | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Una petición firmada se captura y se repite para actuar como la cuenta | Firma de la cuenta y nonce de un solo uso en cada petición | Petición firmada con nonce de un solo uso | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | La clave de la cuenta se usa también como clave del certificado y una debilidad del protocolo que usa el certificado compromete la cuenta | Clave de cuenta distinta de la del certificado; la CA rechaza un CSR con la clave de la cuenta | Clave de cuenta distinta de la del certificado | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F01 | D · Denegación de servicio | Muchas órdenes y validaciones saturan la CA y las consultas que hace | Límite de peticiones por cuenta | Límite de peticiones por cuenta | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Se pide un certificado para un identificador que la organización no aprobó | Emitir solo para dominios aprobados por la política | Política de emisión por dominios aprobados | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F05 | S · Suplantación | Una respuesta DNS falsificada hace creer que se controla el dominio | La CA consulta con un resolutor que valida DNSSEC | Consultas DNS de validación con DNSSEC | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F05 | S · Suplantación | El cliente influye en el token y reutiliza una respuesta anterior de quien controla el dominio | El token lo elige la CA, aleatorio y de al menos 128 bits | Token del desafío elegido por la CA con 128 bits | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F05 | I · Divulgación de información | La CA consulta un servicio interno por una redirección y expone lo que responde | La validación solo sale hacia destinos públicos, también tras una redirección | Validación solo hacia destinos públicos | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | El certificado caduca sin renovarse | Renovación anticipada según riesgo | Renovación anticipada | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | Se instala un certificado que no corresponde a la clave | Comprobar correspondencia antes de desplegar | Correspondencia entre clave y certificado | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | La cadena descargada trae una clave privada u otro contenido que no es un certificado y el cliente la adopta | Rechazar un archivo de cadena que contenga algo distinto de certificados | Cadena PEM solo con certificados | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F07 | D · Denegación de servicio | La renovación empieza tarde y el certificado vence antes de terminar | Renovar cuando queda un margen de la vida del certificado | Margen de renovación | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F07 | D · Denegación de servicio | La renovación falla y nadie se entera hasta el vencimiento | Alerta de la renovación fallida mientras el certificado sigue vigente | Renovación anticipada | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen, sin el contenido que la CA leyó en el servidor validado; motivo detallado solo en el registro | Error sin contenido del servidor validado | [V17](Validacion.md#v17) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión, con la orden, el identificador y el certificado | Campos del evento de emisión | [V16](Validacion.md#v16) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F09 | I · Divulgación de información | La clave privada sale del endpoint junto con la solicitud | Se genera en el endpoint y solo viaja la solicitud con la clave pública | Clave privada local protegida | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | La política de emisión se amplía sin aprobación y la CA emite para dominios que nadie aprobó | El cambio lo aprueba una persona distinta de quien lo pide | Cambio de política aprobado y registrado | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F08 | R · Repudio | No queda rastro de quién cambió la política ni quién la aprobó | Evento del cambio con sujeto y política | Cambio de política aprobado y registrado | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F08 | R · Repudio | Sin esos campos no se puede reconstruir qué se emitió, a quién y por qué. | Campos del evento de emisión | Campos del evento de emisión | [V16](Validacion.md#v16) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Etiquetas STRIDE.** En F01, el certificado a quien no controla el dominio y la petición repetida son suplantación; la clave privada que se envía es divulgación; la clave de la cuenta usada como clave del certificado y el identificador no aprobado son elevación de privilegios, y las órdenes que saturan son denegación. En F05, la respuesta DNS falsificada y el token influido por el cliente son suplantación, y la consulta a un servicio interno es divulgación. En F02, el certificado que vence es denegación, y el certificado que no corresponde y la cadena con una clave son manipulación. Las dos filas de F07 son denegación: la renovación tardía y la fallida sin aviso. La de F03 es divulgación del contenido del servidor validado. En F04, la decisión que no se puede demostrar es repudio y las credenciales en el registro son divulgación. La de F09 es divulgación de la clave privada. En F08, la política ampliada es manipulación y el cambio sin rastro es repudio.

**Filas reasignadas y nuevas.** La fila de F02 sobre el certificado que no corresponde citaba «Clave privada local protegida» (V03), que prueba otra cosa: ahora cita «Correspondencia entre clave y certificado» (V12). La de F03 y la de F04 sobre la decisión citaban «Datos excluidos del registro» (V04) para una respuesta con detalle y para la falta de evidencia de la decisión: ahora citan «Error sin contenido del servidor validado» (V17) y «Campos del evento de emisión» (V16); V04 conserva las credenciales y los tokens. El registro (L) pasó de la zona «Endpoint TLS» a una zona de registro propia, porque es un almacén de la organización y no del endpoint; no cambia ningún ID. Se conservan las filas de F01 (V01, V03), F02 (V02) y F04 (V04). Son nuevas las demás filas, los flujos F08 y F09 y la zona y el nodo de administración de la política.

### Flujos sin análisis STRIDE

**F06 (CA → Registro de transparencia, «registrar certificado emitido»).** El flujo lleva un certificado ya emitido y su SCT hacia un registro público de transparencia: no lleva secretos, claves ni datos personales, y el registro es público por diseño. La integridad del registro de transparencia es de ese ecosistema y queda fuera del patrón; ninguna fuente de transparencia se leyó. El riesgo residual es que los nombres de los certificados quedan publicados.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Cliente ACME → CA | HTTPS ACME con orden y desafío | identifier, order_ref, csr, challenge, firma de la cuenta, nonce | 🔒 interno | La CA verifica la firma de la cuenta y el nonce, el control del identificador y la política de emisión; el cliente protege la clave privada. |
| F05 | CA → Desafío de dominio | Desafío ACME | token, dominio, valor de la clave de autorización | 🔒 interno | La CA valida control del dominio antes de emitir, con un token propio, consultas DNS verificadas y solo hacia destinos públicos. |
| F06 | CA → Registro de transparencia | Registro público | certificado, SCT | 🔒 interno | Todo certificado queda en transparencia |
| F02 | CA → Endpoint TLS | Descarga y despliegue del certificado | cert_ref, san, not_after, chain | 🔒 interno | El endpoint comprueba la correspondencia clave y certificado y que la cadena solo tenga certificados; los clientes validan la cadena. |
| F07 | Endpoint TLS → Monitor de vencimiento | Evento programado | vencimiento, umbral | 🔒 interno | Se renueva antes del vencimiento, no después |
| F03 | CA → Cliente ACME | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | CA → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, order_ref, identifier_ref, cert_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F09 | Endpoint TLS → Cliente ACME | Generación local de la solicitud | csr, san (sin la clave privada) | 🔒 interno | Solo viaja la solicitud con la clave pública; la clave privada se genera y queda en el endpoint. |
| F08 | Administrador de PKI → CA | Consola o API de administración de la CA | policy_ref, cambio, aprobador, dominio | 🔒 interno | Un cambio de dominios o de desafíos permitidos lo aprueba otra persona y deja un evento. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"identifier": "svc.lab.example", "order_ref": "O-01", "cert_ref": "C-01", "not_after": "2030-04-01T00:00:00Z"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Desafío de control del identificador | `dns-01` | CA | [RFC 8555 (ACME)](https://www.rfc-editor.org/rfc/rfc8555) · apartado 10: el objetivo principal de ACME es que solo quien controla un identificador obtenga una autorización para él, y que las autorizaciones de una cuenta no las use otra; apartado 8.4: para un nombre de dominio, el cliente demuestra el control publicando un registro TXT con el resumen de la autorización de clave en _acme-challenge; si no hay registro o no coincide, la validación falla (contrastada con el texto de la RFC, leído el 2026-12-26 en www.rfc-editor.org/rfc/rfc8555.txt; fuente no registrada: la RFC 8555 no figura en sources.json (www.rfc-editor.org sí figura, con otros RFC; falta el prefijo https://www.rfc-editor.org/rfc/rfc8555)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-17: emitir los certificados de clave pública bajo una política definida por la organización u obtenerlos de un proveedor aprobado, e incluir solo anclas de confianza aprobadas. Cobertura parcial: no describe el desafío (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Renovación anticipada | `antes del vencimiento, con alerta si falla` | Cliente ACME | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5: cambiar o refrescar los autenticadores con el periodo o ante los eventos que defina la organización; la guía incluye los certificados entre los autenticadores. Cobertura parcial: no fija el momento ni exige alertar (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-57 Parte 1 Rev.5](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final) · apartados 5.3.4 y 5.3.6: para una clave privada de firma que tiene un certificado, el criptoperiodo termina en el notAfter del último certificado emitido para ella, y se recomienda un máximo de uno a tres años. Cobertura parcial: trata de la clave y no del momento de renovar (contrastada con el texto de la publicación, leído el 2026-12-26 en el PDF de nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json (falta el prefijo del PDF de SP 800-57)) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Clave privada local protegida | `local` | Endpoint TLS | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-12: establecer y gestionar las claves criptográficas según los requisitos de gestión de claves que defina la organización; la guía pide gestionar los almacenes de confianza. Cobertura parcial: no dice dónde se genera la clave (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-13: determinar los usos criptográficos e implementar los tipos de criptografía que se requieran para cada uno. Cobertura parcial: trata de los algoritmos y no de dónde vive la clave (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-57 Parte 1 Rev.5](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final) · apartado 3.7: en el ejemplo de PKI, la clave privada permanece bajo el control exclusivo de su propietario, es decir, se mantiene secreta (contrastada con el texto de la publicación, leído el 2026-12-26 en el PDF de nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json (falta el prefijo del PDF de SP 800-57)); [NIST SP 800-57 Parte 1 Rev.5](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final) · apartado 5.5: entre los procedimientos contra el compromiso de claves: limitar el tiempo que una clave privada está en claro, impedir que las personas la vean y restringirla a contenedores con protección física, como los módulos de seguridad (HSM) (contrastada con el texto de la publicación, leído el 2026-12-26 en el PDF de nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json (falta el prefijo del PDF de SP 800-57)) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría: qué ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos. Cobertura parcial: dice qué contiene un registro, no qué excluir (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · los valores de identificación de sesión, los tokens de acceso y las contraseñas de autenticación no se registran directamente (contrastada con el texto de la hoja, leída el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Clave de cuenta distinta de la del certificado | `claves separadas` | Endpoint TLS | [RFC 8555 (ACME)](https://www.rfc-editor.org/rfc/rfc8555) · apartado 11.1: el compromiso de la clave de una cuenta permite emitir con las autorizaciones existentes, revocar, cambiar los datos y cambiar la clave de la cuenta; la RFC recomienda (RECOMMENDED) usar cada clave de cuenta para una sola cuenta, y la clave pública de la cuenta MUST NOT incluirse en un certificado; clientes y servidores MUST verificar que un CSR de finalización no contenga la clave pública de ninguna clave de cuenta conocida; el servidor MUST verificar que no sea la de la clave que autentica esa petición (contrastada con el texto de la RFC, leído el 2026-12-26 en www.rfc-editor.org/rfc/rfc8555.txt; fuente no registrada: la RFC 8555 no figura en sources.json (www.rfc-editor.org sí figura, con otros RFC; falta el prefijo https://www.rfc-editor.org/rfc/rfc8555)); [NIST SP 800-57 Parte 1 Rev.5](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final) · apartado 5.5: usar claves distintas para fines distintos limita lo que se expone si una se compromete (contrastada con el texto de la publicación, leído el 2026-12-26 en el PDF de nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json (falta el prefijo del PDF de SP 800-57)) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Petición firmada con nonce de un solo uso | `firma de la cuenta y nonce en cada petición` | CA | [RFC 8555 (ACME)](https://www.rfc-editor.org/rfc/rfc8555) · apartado 6.2: toda petición ACME con cuerpo MUST ir en un JWS firmado con la clave privada de la cuenta, y el servidor MUST verificar el JWS antes de procesarla; apartado 6.5: toda petición POST lleva un nonce que el servidor emitió antes; el servidor MUST verificar que lo emitió y, una vez usado, MUST considerarlo inválido; un nonce inaceptable se rechaza con 400 y badNonce (contrastada con el texto de la RFC, leído el 2026-12-26 en www.rfc-editor.org/rfc/rfc8555.txt; fuente no registrada: la RFC 8555 no figura en sources.json (www.rfc-editor.org sí figura, con otros RFC; falta el prefijo https://www.rfc-editor.org/rfc/rfc8555)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-23: proteger la autenticidad de las sesiones de comunicación, incluidos los ataques de intermediario y la inserción de información falsa. Cobertura parcial: trata de sesiones y no de peticiones firmadas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Token del desafío elegido por la CA con 128 bits | `128 bits como mínimo, elegido por la CA` | CA | [RFC 8555 (ACME)](https://www.rfc-editor.org/rfc/rfc8555) · apartado 8.4: el token del desafío es un valor aleatorio que MUST tener al menos 128 bits de entropía y MUST NOT contener caracteres fuera del alfabeto base64url; apartado 11.3: el cliente no debe poder influir en el token, porque un atacante podría reutilizar respuestas anteriores de quien controla el dominio; y la entropía dificulta que un cliente responda sin configurar cada desafío (contrastada con el texto de la RFC, leído el 2026-12-26 en www.rfc-editor.org/rfc/rfc8555.txt; fuente no registrada: la RFC 8555 no figura en sources.json (www.rfc-editor.org sí figura, con otros RFC; falta el prefijo https://www.rfc-editor.org/rfc/rfc8555)) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Consultas DNS de validación con DNSSEC | `resolutor propio que valida DNSSEC` | CA | [RFC 8555 (ACME)](https://www.rfc-editor.org/rfc/rfc8555) · apartado 11.2: una falsificación de DNS contra el servidor ACME puede llevarlo a decidir mal el control de un dominio y a emitir por error; los servidores SHOULD hacer las consultas DNS por TCP, y la RFC recomienda (RECOMMENDED) que las hagan con resolutores que validen DNSSEC, propios y dentro de su red de confianza (contrastada con el texto de la RFC, leído el 2026-12-26 en www.rfc-editor.org/rfc/rfc8555.txt; fuente no registrada: la RFC 8555 no figura en sources.json (www.rfc-editor.org sí figura, con otros RFC; falta el prefijo https://www.rfc-editor.org/rfc/rfc8555)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-21: pedir y verificar el origen y la integridad de los datos de las respuestas de resolución que se reciben de las fuentes autoritativas; la guía menciona la validación de las firmas DNSSEC (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-20: proveer artefactos de autenticación del origen e integridad con los datos autoritativos que el sistema devuelve; la guía cita las firmas y claves de DNSSEC. Cobertura parcial: trata del lado de quien publica el dominio (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Validación solo hacia destinos públicos | `solo destinos públicos` | CA | [RFC 8555 (ACME)](https://www.rfc-editor.org/rfc/rfc8555) · apartado 10.4: en el desafío HTTP, el servidor ACME hace una petición a una URL cuyo dominio elige el atacante antes de comprobar el control, y una redirección lo lleva a una URL cualquiera; los operadores deberían asegurar que las consultas de validación solo salgan hacia servidores de la Internet pública y no hacia servicios de su red interna (contrastada con el texto de la RFC, leído el 2026-12-26 en www.rfc-editor.org/rfc/rfc8555.txt; fuente no registrada: la RFC 8555 no figura en sources.json (www.rfc-editor.org sí figura, con otros RFC; falta el prefijo https://www.rfc-editor.org/rfc/rfc8555)) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Límite de peticiones por cuenta | `50 por cuenta y día (laboratorio)` | CA | [RFC 8555 (ACME)](https://www.rfc-editor.org/rfc/rfc8555) · apartado 6.6: el servidor puede limitar la creación de recursos; superado el límite, MUST responder con el error rateLimited y SHOULD enviar Retry-After; apartado 10.3: las validaciones obligan al servidor a conectarse a servidores que controla el atacante y la emisión puede usar hardware criptográfico; todo se mitiga con límites de tasa por cuenta, por subárbol de DNS y por registro de cuentas (contrastada con el texto de la RFC, leído el 2026-12-26 en www.rfc-editor.org/rfc/rfc8555.txt; fuente no registrada: la RFC 8555 no figura en sources.json (www.rfc-editor.org sí figura, con otros RFC; falta el prefijo https://www.rfc-editor.org/rfc/rfc8555)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-5: proteger contra los efectos de los eventos de denegación de servicio que defina la organización y aplicar los controles para lograrlo. Cobertura parcial: no fija un límite (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Cadena PEM solo con certificados | `rechazar todo lo que no sea un certificado` | Endpoint TLS | [RFC 8555 (ACME)](https://www.rfc-editor.org/rfc/rfc8555) · apartado 11.4: algunos programas aceptan una clave privada y un certificado concatenados en un mismo archivo PEM; una CA maliciosa podría imponer una clave si la incluye en la cadena; el cliente SHOULD verificar que el archivo solo tenga certificados y MUST rechazar el archivo si un BEGIN va seguido de algo distinto de CERTIFICATE (contrastada con el texto de la RFC, leído el 2026-12-26 en www.rfc-editor.org/rfc/rfc8555.txt; fuente no registrada: la RFC 8555 no figura en sources.json (www.rfc-editor.org sí figura, con otros RFC; falta el prefijo https://www.rfc-editor.org/rfc/rfc8555)) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Correspondencia entre clave y certificado | `verificar antes de desplegar` | Endpoint TLS | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-17: emitir y gestionar certificados de clave pública. Cobertura parcial: no dice nada sobre comprobar que el certificado corresponde a la clave del servidor (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Margen de renovación | `un tercio de la vida restante (laboratorio: 90 días de vida)` | Cliente ACME | [NIST SP 800-57 Parte 1 Rev.5](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final) · apartados 5.3.4 y 5.3.6: para una clave privada con un certificado, el criptoperiodo termina en el notAfter del último certificado emitido. Cobertura parcial: no dice cuándo renovar dentro de la vida del certificado (contrastada con el texto de la publicación, leído el 2026-12-26 en el PDF de nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json (falta el prefijo del PDF de SP 800-57)) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
| Política de emisión por dominios aprobados | `solo dominios aprobados` | CA | [RFC 8555 (ACME)](https://www.rfc-editor.org/rfc/rfc8555) · apartado 10.5: antes de emitir, una CA puede necesitar otras comprobaciones, como la validez sintáctica del identificador, el nombre en la lista de sufijos públicos, los nombres de alto valor o de phishing conocido y la autorización de un registro CAA; apartado 7.4: el CSR MUST indicar exactamente los mismos identificadores de la orden; si difieren, el servidor rechaza la solicitud (contrastada con el texto de la RFC, leído el 2026-12-26 en www.rfc-editor.org/rfc/rfc8555.txt; fuente no registrada: la RFC 8555 no figura en sources.json (www.rfc-editor.org sí figura, con otros RFC; falta el prefijo https://www.rfc-editor.org/rfc/rfc8555)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-17: emitir los certificados bajo una política definida por la organización u obtenerlos de un proveedor aprobado. Cobertura parcial: no dice qué contiene la política (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V14 |
| Cambio de política aprobado y registrado | `aprobado por otra persona y registrado` | Administración de la política de emisión | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: revisar los cambios propuestos y aprobarlos o rechazarlos considerando el impacto en seguridad y privacidad, documentar las decisiones y conservar los registros de los cambios. Cobertura parcial: trata de la configuración del sistema; la política de emisión es un elemento de configuración por decisión del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-5: definir, documentar, aprobar y hacer cumplir las restricciones de acceso físico y lógico asociadas a los cambios del sistema (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V15 |
| Campos del evento de emisión | `nueve campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: el registro establece qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados. Cobertura parcial: no fija nueve campos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría con el contenido definido en AU-3 para los tipos de evento definidos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V16 |
| Error sin contenido del servidor validado | `solo código de motivo` | CA | [RFC 8555 (ACME)](https://www.rfc-editor.org/rfc/rfc8555) · apartado 10.4: algunas implementaciones incluyen información de la respuesta del servidor validado para facilitar la depuración, y eso permite extraerla de cualquier servidor accesible a la CA aunque no lo sea al cliente (contrastada con el texto de la RFC, leído el 2026-12-26 en www.rfc-editor.org/rfc/rfc8555.txt; fuente no registrada: la RFC 8555 no figura en sources.json (www.rfc-editor.org sí figura, con otros RFC; falta el prefijo https://www.rfc-editor.org/rfc/rfc8555)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para corregir sin revelar información explotable. Cobertura parcial: trata de errores de sistemas en general (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V17 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-26; la página de csrc.nist.gov de SP 800-53 no se leyó. De RFC 8555 se leyó el texto completo en www.rfc-editor.org/rfc/rfc8555.txt, y de NIST SP 800-57 Parte 1 Rev.5, el PDF en nvlpubs.nist.gov; la RFC 8555 no figura en `sources.json` (el host www.rfc-editor.org sí figura, con otros RFC; falta el prefijo de la RFC 8555) y nvlpubs.nist.gov no figura (falta el prefijo del PDF de SP 800-57); cada cláusula lo dice. De OWASP se leyó la hoja de registros (Logging) en cheatsheetseries.owasp.org (host registrado). RFC 5280 y RFC 9325 no se leyeron: el patrón no depende de ellas. La CA real, el DNS y el resolutor no se consultaron. Se contrastó con la tarjeta local de OSA SP-046 (sin un patrón de OSA equivalente). Las citas dicen qué texto se leyó y qué no cubre.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Desafío de control del identificador | RFC 8555 dice que solo quien controla un identificador obtiene la autorización y describe el desafío por DNS; SC-17 habla de emitir bajo una política y no describe el desafío. Qué desafío se acepta lo define la organización |
| Renovación anticipada | **Parcial.** IA-5 pide refrescar los autenticadores, certificados incluidos, con el periodo que defina la organización, y SP 800-57 liga el criptoperiodo de la clave al notAfter del último certificado. Ninguna dice cuándo renovar ni exige alertar. SC-17, que citaba el patrón, no trata de renovar y se retiró de este parámetro |
| Clave privada local protegida | **Parcial.** SC-12 pide gestionar las claves, SP 800-57 5.5 pide limitar el tiempo de la clave privada en claro y restringirla a contenedores protegidos, y su apartado 3.7 dice que la clave privada queda bajo el control de su dueño. SC-13 trata de los algoritmos, no de dónde vive la clave. Ninguna dice que se genere en el endpoint |
| Datos excluidos del registro | **Parcial.** La hoja de registros de OWASP nombra los tokens de acceso, los identificadores de sesión y las contraseñas; AU-3 dice qué debe contener un registro y no qué excluir. Depende de una fuente cuyo uso es una decisión abierta (ADR-009) |
| Clave de cuenta distinta de la del certificado | RFC 8555 11.1 es explícita (RECOMMENDED, MUST y MUST NOT) sobre la clave de cuenta y el CSR; SP 800-57 5.5 respalda el principio de usar claves distintas para fines distintos |
| Petición firmada con nonce de un solo uso | RFC 8555 6.2 y 6.5 son explícitas (MUST). SC-23 trata de sesiones y se cita como cobertura parcial |
| Token del desafío elegido por la CA con 128 bits | RFC 8555 8.4 y 11.3 son explícitas (MUST sobre la entropía; el cliente no debe influir en el token). **Hipótesis declarada:** la RFC 8555 es la única fuente y no figura en `sources.json`; el programa la trata como no respaldada hasta registrarla |
| Consultas DNS de validación con DNSSEC | RFC 8555 11.2 lo recomienda (RECOMMENDED, SHOULD); SC-21 pide verificar el origen y la integridad de las respuestas. No es un MUST |
| Validación solo hacia destinos públicos | RFC 8555 10.4 dice que los operadores deberían asegurarlo (en minúsculas, sin MUST). Aplica a quien opera la CA; si la CA es de un proveedor, es una condición contractual (SA-9), que no se leyó. **Hipótesis declarada:** la RFC 8555 es la única fuente y no figura en `sources.json`; el programa la trata como no respaldada hasta registrarla |
| Límite de peticiones por cuenta | RFC 8555 6.6 y 10.3 describen el límite de tasa y su error; SC-5 pide proteger contra la denegación de servicio. **Hipótesis (valor):** las 50 por cuenta y día, y el tope de 100 de las pruebas, son del laboratorio |
| Cadena PEM solo con certificados | RFC 8555 11.4 es explícita (MUST rechazar el archivo si un BEGIN va seguido de algo distinto de CERTIFICATE). **Hipótesis declarada:** la RFC 8555 es la única fuente y no figura en `sources.json`; el programa la trata como no respaldada hasta registrarla |
| Correspondencia entre clave y certificado | **Hipótesis.** Ninguna fuente leída exige comprobar que el certificado corresponde a la clave local; SC-17 se cita solo como contexto. Es una comprobación habitual del software que carga el certificado, y eso no se verificó |
| Margen de renovación | **Hipótesis (valor).** Ninguna fuente leída fija cuándo renovar; el tercio de la vida restante viene del patrón anterior y el rango de 0,1 a 0,5 de las pruebas es del laboratorio |
| Política de emisión por dominios aprobados | **Parcial.** SC-17 habla de emitir bajo una política de la organización; RFC 8555 10.5 enumera comprobaciones que una CA puede hacer, como CAA, y 7.4 pide que el CSR indique los identificadores de la orden. Una lista de dominios aprobados es la forma que le da el patrón |
| Cambio de política aprobado y registrado | **Parcial.** CM-3 pide revisar y aprobar los cambios, documentarlos y conservar los registros, y CM-5 restringir el acceso a los cambios; tratarlas como aplicables a la política de emisión es la lectura del patrón |
| Campos del evento de emisión | **Hipótesis (valor).** AU-3 y AU-12 dicen qué debe contener un registro y que se genere; los nueve campos, con la orden, el identificador y el certificado, son criterio del patrón |
| Error sin contenido del servidor validado | RFC 8555 10.4 describe el riesgo de incluir información de la respuesta validada; SI-11 trata de errores sin información explotable. Que el cuerpo del error se limite a un código es la decisión del patrón |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Desafío de control del identificador | `dns-01` | la emisión exige un desafío que demuestre control del identificador (dns-01 en el laboratorio) | Se emiten certificados a quien no corresponde. | Los desafíos por DNS requieren delegar permisos de DNS; se acotan. | V01 |
| Renovación anticipada | `antes del vencimiento, con alerta si falla` | renovar con margen suficiente y alertar si falla mientras el certificado sigue vigente | Caídas por certificados vencidos. | Renovar con demasiada frecuencia carga a la CA y a la operación. | V02 |
| Clave privada local protegida | `local` | la clave privada se genera y permanece en el endpoint, protegida con permisos mínimos, y nunca viaja a la CA ni al cliente | La clave se copia o filtra y se suplanta al servicio. | Claves en un módulo seguro añaden costo; se aplican según criticidad. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Clave de cuenta distinta de la del certificado | `claves separadas` | la clave de la cuenta no se usa como clave del certificado y la CA rechaza un CSR con la clave de la cuenta | Una debilidad del protocolo que usa el certificado, como un oráculo de firma, compromete la cuenta entera. | Dos claves por servicio añaden una gestión más; el costo es pequeño frente al riesgo. | V05 |
| Petición firmada con nonce de un solo uso | `firma de la cuenta y nonce en cada petición` | cada petición lleva la firma de la cuenta y un nonce emitido por la CA que se acepta una sola vez | Una petición capturada se repite o se falsifica y alguien actúa como la cuenta. | Un nonce de un solo uso obliga a reintentar con uno nuevo ante un rechazo; el cliente lo maneja. | V06 |
| Token del desafío elegido por la CA con 128 bits | `128 bits como mínimo, elegido por la CA` | el token lo genera la CA con al menos 128 bits de entropía y no lo elige el cliente | Un token corto o elegible permite reutilizar respuestas ajenas o adivinar el desafío. | Un token más largo no tiene costo apreciable. | V07 |
| Consultas DNS de validación con DNSSEC | `resolutor propio que valida DNSSEC` | la CA resuelve con un resolutor propio que valida DNSSEC y rechaza una respuesta sin firma en una zona firmada | Una respuesta DNS falsificada lleva a emitir un certificado a quien no controla el dominio. | Una zona con DNSSEC mal operado deja de validar y bloquea las emisiones hasta corregirlo. | V08 |
| Validación solo hacia destinos públicos | `solo destinos públicos` | la CA solo envía consultas de validación a destinos públicos, también después de una redirección | La CA se usa para consultar servicios internos y extraer lo que responden. | Un destino interno legítimo no se puede validar con este método y exige otro desafío. | V09 |
| Límite de peticiones por cuenta | `50 por cuenta y día (laboratorio)` | la CA limita las órdenes por cuenta y por día y responde rateLimited al superarlo | Un cliente o muchas cuentas saturan la CA y las consultas de validación. | Un límite bajo frena una renovación masiva legítima; se dimensiona con el inventario. | V10 |
| Cadena PEM solo con certificados | `rechazar todo lo que no sea un certificado` | el endpoint rechaza una cadena que contenga algo distinto de certificados | Una cadena con una clave privada hace que el endpoint use una clave que eligió otro. | Una cadena con elementos legítimos no estándar se rechaza y exige otro formato. | V11 |
| Correspondencia entre clave y certificado | `verificar antes de desplegar` | antes de desplegar, el endpoint comprueba que la clave pública del certificado es la de su clave privada local | Se instala un certificado que no corresponde y el servicio falla o usa una clave ajena. | Poco costo; la verificación es automática. | V12 |
| Margen de renovación | `un tercio de la vida restante (laboratorio: 90 días de vida)` | la renovación empieza cuando queda un tercio de la vida del certificado (entre una décima parte y la mitad) | Un margen corto deja sin tiempo para reintentar si la CA o el DNS fallan. | Un margen muy largo renueva con demasiada frecuencia y carga a la CA. | V13 |
| Política de emisión por dominios aprobados | `solo dominios aprobados` | la CA solo emite para los dominios que la política de la organización aprobó | Se emite un certificado para un nombre que la organización no aprobó, como uno parecido al propio. | Una lista corta frena un servicio nuevo hasta que se aprueba el dominio. | V14 |
| Cambio de política aprobado y registrado | `aprobado por otra persona y registrado` | un cambio de dominios o de desafíos permitidos lo aprueba una persona distinta de quien lo pide y deja un evento | Una política ampliada sin aprobación vacía el control de emisión sin que nadie lo vea. | Exigir aprobación retrasa el alta urgente de un dominio. | V15 |
| Campos del evento de emisión | `nueve campos` | cada decisión deja un evento con marca de tiempo, correlación, cuenta, decisión, motivo, versión de política, orden, identificador y certificado | Sin esos campos no se puede reconstruir qué se emitió, a quién y por qué. | Más campos exigen cuidado para no registrar secretos; se usan referencias. | V16 |
| Error sin contenido del servidor validado | `solo código de motivo` | la respuesta de error trae el identificador, la decisión y un código de motivo, sin lo que la CA leyó en el servidor validado | La respuesta devuelve contenido de servidores que la CA alcanza y el cliente no. | Un error sin detalle dificulta corregir un desafío fallido; se compensa con un código de motivo documentado. | V17 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| CA | [Parámetros del componente](config.yaml) | [Desafío de control del identificador](Validacion.md#v01)<br>[Petición firmada con nonce de un solo uso](Validacion.md#v06)<br>[Token del desafío elegido por la CA con 128 bits](Validacion.md#v07)<br>[Consultas DNS de validación con DNSSEC](Validacion.md#v08)<br>[Validación solo hacia destinos públicos](Validacion.md#v09)<br>[Límite de peticiones por cuenta](Validacion.md#v10)<br>[Política de emisión por dominios aprobados](Validacion.md#v14)<br>[Error sin contenido del servidor validado](Validacion.md#v17) |
| Cliente ACME | [Parámetros del componente](config.yaml) | [Renovación anticipada](Validacion.md#v02)<br>[Margen de renovación](Validacion.md#v13) |
| Endpoint TLS | [Parámetros del componente](config.yaml) | [Clave privada local protegida](Validacion.md#v03)<br>[Clave de cuenta distinta de la del certificado](Validacion.md#v05)<br>[Cadena PEM solo con certificados](Validacion.md#v11)<br>[Correspondencia entre clave y certificado](Validacion.md#v12) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del evento de emisión](Validacion.md#v16) |
| Administración de la política de emisión | [Parámetros del componente](config.yaml) | [Cambio de política aprobado y registrado](Validacion.md#v15) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_acme_simulado.py`](pruebas/test_acme_simulado.py) | Criterio de V01 a V17 contra una CA ACME simulada en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), y contra variantes defectuosas de `config.yaml`. Las claves de cuenta y del certificado se generan al ejecutar, son efímeras y no se guardan; la firma es un HMAC de modelo, no un JWS; el DNS, los destinos y los certificados son diccionarios y cadenas sintéticas en memoria. No contacta a ninguna CA real. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1
```

## Operación y escenarios de fallo

- CA no disponible: renovar con margen; no se cae a certificados autofirmados. Si falla la renovación, hay alerta con el certificado todavía vigente (V02).
- Clave comprometida: revocar y reemitir con una clave nueva; SP 800-57 5.5 pide cesar su uso y tener un plan de recuperación documentado.
- Clave de la cuenta comprometida: quien la tiene puede emitir con las autorizaciones existentes, revocar y cambiar la clave de la cuenta (RFC 8555 11.1); se crea una cuenta nueva con una clave nueva.
- Desafío por DNS falla: revisar permisos y propagación; si la zona tiene DNSSEC, revisar que las firmas estén vigentes (V08).
- Límite de peticiones alcanzado: la CA responde rateLimited con el momento del reintento; no se insiste en ráfaga (V10).
- Destino interno que se debe validar: no se usa el desafío HTTP desde la CA; se usa otro desafío o una CA interna que lo permita (V09).
- Dominio nuevo: se agrega a la política con el cambio aprobado de F08, no con una excepción en la CA (V15).

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; RFC 8555 y NIST SP 800-57 con su texto (leídos en prefijos que no figuran en `sources.json`: la RFC 8555 y el PDF de SP 800-57); la hoja de registros de OWASP con su texto. OSA se leyó en una tarjeta local y no tiene un patrón equivalente. OWASP API Security no aplica a este patrón, que no es una API.
- **Uso del OWASP Cheat Sheet Series como fuente:** decisión abierta del programa ([ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md)). Solo lo usa «Datos excluidos del registro»; sin su aprobación queda apoyado solo en AU-3, que no cubre la exclusión.
- **Aplicabilidad:** SP 800-53 y SP 800-57 son publicaciones de NIST para sistemas federales de Estados Unidos; fuera de ellos son referencia y no requisito. RFC 8555 es un estándar de la IETF y no es obligatoria por sí sola.
- **Valores:** las 50 órdenes por cuenta y día (tope de las pruebas 100), el tercio de la vida restante (rango de las pruebas 0,1 a 0,5), la vida de 90 días de las pruebas y todos los valores de `config.yaml` son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo y no contacta a ninguna CA real.
- **Lo que el modelo no demuestra:** que la CA real valide DNSSEC, filtre sus destinos de validación o limite las peticiones como dicen sus documentos. Si la CA es de un proveedor, esas condiciones son contractuales y no se leyó ninguna.
- **Transparencia:** F06 se declara sin análisis STRIDE; ninguna fuente de transparencia se leyó y los nombres de los certificados quedan publicados, también los de servicios internos si se emiten con una CA pública.
- **CSR y revocación:** la validez del CSR y la revocación quedan fuera; solo se cita que el CSR no puede traer la clave de la cuenta.
- **Dependencias:** la gestión de las claves y el cifrado (capacidades «Gestión de Claves» y «Cifrado», mismo dominio 08), la red, el DNS y la PKI corporativa (dominio 06, si existen), la identidad del administrador y del aprobador (dominio 04) y los acuerdos con el proveedor de la CA (dominio 03) son de otros patrones y dominios, y solo se registran.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.
- **OSA:** SP-046 se leyó; ver «Estándares y fundamentos técnicos».
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Inventariar certificados y los dominios que la política de emisión aprueba.
2. Generar la clave en el endpoint y separar la clave de la cuenta ACME.
3. Exigir el desafío por DNS con un resolutor que valide DNSSEC y destinos de validación públicos.
4. Automatizar la renovación con margen y alertar las renovaciones fallidas.
5. Comprobar la cadena y la correspondencia entre clave y certificado antes de desplegar.
6. Definir el límite de peticiones y la aprobación de los cambios de política.
7. Guardar los nueve campos del evento, sin credenciales ni tokens.
8. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-17, SC-12, SC-13, IA-5, SC-23, SC-20, SC-21, SC-5, CM-3, CM-5, AU-3, AU-12 y SI-11. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-26; la página de csrc.nist.gov no se leyó. SC-17 se conserva para el desafío y la política, pero ya no se cita para la renovación: no la trata.
- [RFC 8555, Automatic Certificate Management Environment (ACME)](https://www.rfc-editor.org/rfc/rfc8555): se leyó el texto completo el 2026-12-26 en www.rfc-editor.org (la RFC 8555 no figura en `sources.json`; falta el prefijo de esa RFC), los apartados 6.1, 6.2, 6.5, 6.6, 7.4, 8.1, 8.4, 10, 10.3, 10.4, 10.5, 11.1, 11.2, 11.3 y 11.4.
- [NIST SP 800-57 Parte 1 Rev.5](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final): se leyó el PDF en nvlpubs.nist.gov (nvlpubs.nist.gov no figura en `sources.json`; falta el prefijo del PDF de SP 800-57), los apartados 3.7, 5.3.4, 5.3.6 y 5.5.
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): se leyó el texto completo el 2026-12-26 (host registrado), la parte de datos que no se registran directamente.
- [OSA SP-046 External Attack Surface Management](../../../../osa/patterns/sp-046.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-046/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta local. No hay un patrón de OSA equivalente. Trae T-EASM-004 (certificados TLS vencidos o mal configurados que permiten interceptar o interrumpir el servicio; SC-23, SC-20, IA-09, CA-07), que este patrón cubre con la renovación anticipada, la alerta y la comprobación de la cadena, y no cubre el descubrimiento de certificados fuera del inventario.
- Los demás valores (50 órdenes por día, un tercio de la vida, vida de 90 días y nueve campos del evento) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
