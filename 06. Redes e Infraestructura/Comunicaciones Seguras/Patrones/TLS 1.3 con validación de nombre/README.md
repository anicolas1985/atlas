# TLS 1.3 con validación de nombre

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Las conexiones usan TLS 1.3 y el cliente comprueba que el certificado corresponde al nombre al que se conecta.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Versión de TLS, validación de cadena y nombre, política de confianza y excepciones para sistemas heredados |
| Fuera de alcance | Gestión del ciclo de vida de certificados y cifrado de datos en reposo |

## Aplicabilidad

**Úsalo cuando:** los servicios se comunican por TLS pero los clientes no verifican el certificado, o aceptan versiones antiguas.

**No lo uses (o adáptalo) cuando:** no hay comunicaciones entre sistemas.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un servicio interno se conecta a otro con TLS pero configurado con «no verificar certificado» porque «daba error en pruebas». Un atacante en la red presenta un certificado cualquiera y el servicio le entrega las credenciales: el cifrado protegía contra espías, pero no contra un impostor.

**La idea.** El cliente exige TLS 1.3 y valida la cadena, el nombre y la vigencia contra un conjunto de confianza definido; el servidor prueba posesión de la clave. Las versiones antiguas solo se admiten como excepción explícita y con vencimiento.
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
| F01 | Cliente TLS → Handshake autenticado | TLS 1.3 | server_name, supported_versions, key_share | 🔒 interno | El cliente valida cadena, nombre, vigencia y política de confianza; el servidor demuestra posesión de la clave. |

**2. El cliente valida la identidad del servidor**

Valida la cadena contra el almacén de confianza y que el nombre coincida con el certificado.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CLI["Cliente TLS<br/>&nbsp;"]
  A["👤 Cliente TLS<br/>verifica al servidor"]
  TRU[/"📜 Almacén de confianza<br/>CA permitidas"/]
 end
 subgraph HAN["Handshake autenticado<br/>&nbsp;"]
  B["🛡️ Handshake autenticado<br/>versión, cadena, nombre"]
  NOM{{"🔎 Validación de nombre"}}
 end
 subgraph SRV["Servidor TLS<br/>&nbsp;"]
  CER[/"📄 Certificado del servidor<br/>y cadena"/]
 end
 B -->|"F05 · presentar certificado y cadena"| CER
 B -->|"F06 · validar la cadena"| TRU
 B -->|"F07 · comparar nombre con SAN"| NOM
 B -->|"F03 · resultado"| A
 style CLI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style HAN fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style SRV fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Handshake autenticado → Certificado del servidor | Certificado | cadena, SAN, validez | 🔒 interno | Se rechaza un certificado vencido o de otra CA |
| F06 | Handshake autenticado → Almacén de confianza | Comprobación de confianza | CA raíz, revocación | 🔒 interno | Solo CA del almacén permitido |
| F07 | Handshake autenticado → Validación de nombre | Comprobación de nombre | host, SAN | 🔒 interno | Si el nombre no coincide se rechaza |
| F03 | Handshake autenticado → Cliente TLS | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Se protege el canal**

Con las claves derivadas, los datos viajan cifrados y autenticados.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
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
 B -.->|"F04 · decisión y correlación"| L
 style HAN fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style SRV fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Handshake autenticado → Servidor TLS | Canal cifrado con datos de aplicación | tls_version, peer, application_data | 🔒 confidencial | La aplicación mantiene su propia autenticación y autorización y no registra claves de sesión. |
| F04 | Handshake autenticado → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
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
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. El cliente inicia el handshake
 n_A->>n_B: F01 · handshake TLS
 end
 rect rgb(236,253,245)
 Note over n_A,n_CER: 2. El cliente valida la identidad del servidor
 n_B->>n_CER: F05 · presentar certificado y cadena
 n_B->>n_TRU: F06 · validar la cadena
 n_B->>n_NOM: F07 · comparar nombre con SAN
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se protege el canal
 n_B->>n_C: F02 · canal cifrado 🔒
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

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
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Verificar al servidor"]
  direction TB
  sp2[" "]:::sep
  c2_1["Verificación del par obligatoria"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Excepciones"]
  direction TB
  sp3[" "]:::sep
  c3_1["Excepciones heredadas explícitas"]:::ctl
  sp3 ~~~ c3_1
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/Validacion.md#v04" "Abrir en el repositorio" _blank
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
  g1_3["Las claves de sesión quedan en los registros"]:::amen
  g1_4["Una excepción heredada se vuelve permanente"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SC-8"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SC-8(1)"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SC-23"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CA-5"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Negociar** — _¿Qué versión?_<br>Si falla: degradación.
- **2 · Verificar al servidor** — _¿Es quien dice ser?_<br>Si falla: impostores.
- **3 · Excepciones** — _¿Hay heredados?_<br>Si falla: excepciones permanentes.
- **4 · Registrar** — _¿Qué se conectó?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Negociar | Versión preferida TLS 1.3 | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Verificar al servidor | Verificación del par obligatoria | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Excepciones | Excepciones heredadas explícitas | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Un impostor presenta un certificado de otro nombre](Validacion.md#v02) · [Degradación a una versión antigua](Validacion.md#v01) · [Las claves de sesión quedan en los registros](Validacion.md#v03) · [Una excepción heredada se vuelve permanente](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SC-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-8(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-23](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-5](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | S · Suplantación | Un impostor presenta un certificado de otro nombre | Validar el nombre del certificado | Verificación del par obligatoria | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F01 | T · Manipulación | Degradación a una versión antigua | Exigir TLS 1.3 salvo excepción | Versión preferida TLS 1.3 | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | I · Divulgación de información | Las claves de sesión quedan en los registros | No registrar claves de sesión | Excepciones heredadas explícitas | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Una excepción heredada se vuelve permanente | Excepción con vencimiento | Excepciones heredadas explícitas | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Cliente TLS → Handshake autenticado | TLS 1.3 | server_name, supported_versions, key_share | 🔒 interno | El cliente valida cadena, nombre, vigencia y política de confianza; el servidor demuestra posesión de la clave. |
| F05 | Handshake autenticado → Certificado del servidor | Certificado | cadena, SAN, validez | 🔒 interno | Se rechaza un certificado vencido o de otra CA |
| F06 | Handshake autenticado → Almacén de confianza | Comprobación de confianza | CA raíz, revocación | 🔒 interno | Solo CA del almacén permitido |
| F07 | Handshake autenticado → Validación de nombre | Comprobación de nombre | host, SAN | 🔒 interno | Si el nombre no coincide se rechaza |
| F02 | Handshake autenticado → Servidor TLS | Canal cifrado con datos de aplicación | tls_version, peer, application_data | 🔒 confidencial | La aplicación mantiene su propia autenticación y autorización y no registra claves de sesión. |
| F03 | Handshake autenticado → Cliente TLS | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Handshake autenticado → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"server_name": "api.lab.example", "tls_version": "1.3", "peer_verified": true}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Versión preferida TLS 1.3 | `1.3` | Cliente TLS | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-8: Transmission Confidentiality and Integrity; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-8(1): Cryptographic Protection | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Verificación del par obligatoria | `requerida` | Cliente TLS | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-23: Session Authenticity | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Excepciones heredadas explícitas | `con vencimiento` | Servidor TLS | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-5: Plan of Action and Milestones | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Versión preferida TLS 1.3 | `1.3` | exigir TLS 1.3; versiones anteriores solo por excepción documentada | Un atacante fuerza una versión débil. | Sistemas antiguos dejan de conectar hasta migrarse. | V01 |
| Verificación del par obligatoria | `requerida` | el cliente valida cadena, nombre y vigencia; nunca desactiva la verificación | Un impostor intercepta el tráfico cifrado. | Entornos de pruebas con certificados propios requieren una raíz de confianza de laboratorio. | V02 |
| Excepciones heredadas explícitas | `con vencimiento` | toda excepción para sistemas antiguos tiene responsable, motivo y fecha límite | Excepciones permanentes y olvidadas. | Plazos muy cortos obligan a renovaciones automáticas sin revisión. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Cliente TLS | [Parámetros del componente](config.yaml) | [Versión preferida TLS 1.3](Validacion.md#v01)<br>[Verificación del par obligatoria](Validacion.md#v02) |
| Servidor TLS | [Parámetros del componente](config.yaml) | [Excepciones heredadas explícitas](Validacion.md#v03) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado: pasa; se comprobó que falla si se relaja un valor. |


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Certificado vencido: la conexión falla; no se desactiva la verificación.
- Servidor heredado: excepción con fecha de migración.
- Raíz de confianza comprometida: retirarla del conjunto de confianza.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Inventariar conexiones y versiones.
2. Activar la verificación obligatoria.
3. Gestionar las excepciones con vencimiento.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-8: Transmission Confidentiality and Integrity. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-8(1): Cryptographic Protection. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-23: Session Authenticity. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CA-5: Plan of Action and Milestones. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
