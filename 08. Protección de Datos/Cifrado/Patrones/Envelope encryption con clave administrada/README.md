# Envelope encryption con clave administrada

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Los datos se cifran con claves de datos propias de cada objeto, que a su vez protege una clave maestra administrada que no sale del servicio de claves; se verifica la autenticidad antes de usarlos y la clave maestra se rota y se destruye con un plazo, por un rol que no puede descifrar.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-26, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Clave de datos, clave administrada, nonce único, datos asociados y verificación de autenticidad |
| Alcance ampliado (versión 0.2) | Clave de datos por objeto, clave de datos solo en memoria, contexto de la clave envuelta, clave maestra sin exportación, identidad autorizada para usar la clave, rotación de la clave maestra, administración separada del uso, espera antes de destruir la clave, respuesta mínima y ocho campos del evento |
| Fuera de alcance | Gestión del ciclo de vida de claves (otro patrón) y cifrado de disco |
| Fuera de alcance ampliado (versión 0.2) | El servicio de claves, el módulo de seguridad de hardware y la biblioteca criptográfica reales, la custodia y el respaldo de la clave maestra, el cifrado en tránsito, el cifrado de campo en una base de datos y la criptografía poscuántica |

## Aplicabilidad

**Úsalo cuando:** se cifran datos pero la clave está junto a ellos o se reutilizan nonces, con riesgo de perder confidencialidad e integridad.

**No lo uses (o adáptalo) cuando:** los datos no son sensibles o el almacenamiento ya cifra con evidencia equivalente.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Una aplicación cifra registros con una clave que guarda en el mismo repositorio. Quien accede al repositorio lee todo. Además reutiliza el valor de inicialización: en un modo como GCM, repetirlo con la misma clave permite recuperar claves y falsificar datos.

**La idea.** Cada objeto se cifra con una clave de datos propia y esa clave se guarda cifrada con una clave administrada en un servicio de claves, que valida identidad y propósito y no exporta la clave maestra. Se usa cifrado autenticado con un nonce único y datos asociados coherentes; antes de usar un dato, se verifica su autenticidad. La clave maestra se rota con un plazo máximo y se destruye solo tras una espera, por un rol que no puede descifrar.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. La aplicación cifra con una clave de datos**

Pide una clave de datos al KMS y cifra localmente con AEAD.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph APL["Aplicación<br/>&nbsp;"]
  A["👤 Aplicación<br/>maneja datos en claro"]
  AEA{{"🔐 Biblioteca AEAD<br/>AES-GCM"}}
 end
 A -->|"F05 · cifrar con la clave de datos 🔒"| AEA
 style APL fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Aplicación → Biblioteca AEAD | Cifrado local | plaintext, DEK, nonce | 🔒 confidencial | Nonce único por mensaje; la clave de datos en claro no se escribe en disco ni en registros |

**2. La clave de datos se envuelve**

El KMS cifra la clave de datos con la clave maestra; la clave maestra nunca sale.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph APL["Aplicación<br/>&nbsp;"]
  A["👤 Aplicación<br/>maneja datos en claro"]
 end
 subgraph KMS["KMS y claves<br/>&nbsp;"]
  B["🛡 KMS y biblioteca AEAD<br/>identidad, propósito, nonce"]
  KEK[("🗝 Clave maestra KEK<br/>no sale del KMS")]
 end
 A -->|"F01 · operación criptográfica"| B
 B -->|"F06 · envolver con la clave maestra 🔒"| KEK
 B -->|"F03 · resultado"| A
 style APL fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style KMS fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Aplicación → KMS y biblioteca AEAD | API criptográfica autenticada | key_ref, context, plaintext_ref, operation | 🔒 interno | El servicio de claves valida identidad y propósito; la aplicación usa un nonce único y datos asociados coherentes. |
| F06 | KMS y biblioteca AEAD → Clave maestra KEK | Operación de KMS | DEK, contexto | 🔒 confidencial | La clave maestra no se exporta; envolver y desenvolver ocurren dentro del servicio |
| F03 | KMS y biblioteca AEAD → Aplicación | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Se guarda el dato cifrado y su clave envuelta**

Al leer, se pide al KMS descifrar la clave de datos con autorización y registro.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph KMS["KMS y claves<br/>&nbsp;"]
  B["🛡 KMS y biblioteca AEAD<br/>identidad, propósito, nonce"]
 end
 subgraph ALM["Almacenamiento<br/>&nbsp;"]
  C[("⚙ Almacenamiento<br/>guarda solo cifrado")]
  DEK[/"📦 Clave de datos cifrada"/]
  L[("🗄 Registro protegido")]
 end
 B -->|"F02 · objeto cifrado 🔒"| C
 C -->|"F07 · guardar la clave envuelta"| DEK
 B -.->|"F04 · decisión y correlación"| L
 style KMS fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style ALM fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | KMS y biblioteca AEAD → Almacenamiento | Objeto cifrado | ciphertext, encrypted_dek, nonce, aad_ref, key_ref | 🔒 confidencial | El consumidor verifica la autenticidad antes de usar el dato en claro y no persiste la clave de datos en claro. |
| F07 | Almacenamiento → Clave de datos cifrada | Almacenamiento | dek_cifrada, ciphertext, contexto | 🔒 interno | Nunca se guarda la clave en claro; la clave envuelta lleva el contexto del objeto |
| F04 | KMS y biblioteca AEAD → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, operation, key_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |

**4. Se lee el dato: la clave de datos se desenvuelve**

El KMS comprueba identidad, propósito y contexto antes de devolver la clave de datos.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph APL["Aplicación<br/>&nbsp;"]
  A["👤 Aplicación<br/>maneja datos en claro"]
 end
 subgraph KMS["KMS y claves<br/>&nbsp;"]
  B["🛡 KMS y biblioteca AEAD<br/>identidad, propósito, nonce"]
 end
 A -->|"F08 · desenvolver la clave de datos 🔒"| B
 style APL fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style KMS fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Aplicación → KMS y biblioteca AEAD | API criptográfica autenticada | key_ref, context, encrypted_dek, operation | 🔒 confidencial | El servicio devuelve la clave de datos solo si identidad, propósito y contexto coinciden con los de la clave envuelta. |

**5. Se administra la clave maestra**

Un rol distinto del que usa la clave la rota o la destruye, con un plazo de espera.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph KMS["KMS y claves<br/>&nbsp;"]
  B["🛡 KMS y biblioteca AEAD<br/>identidad, propósito, nonce"]
 end
 subgraph ADM["Administración de claves<br/>&nbsp;"]
  ADN["👤 Administrador de claves<br/>rota y destruye, no descifra"]
 end
 ADN -->|"F09 · rotar o destruir la clave maestra 🔒"| B
 style KMS fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style ADM fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F09 | Administrador de claves → KMS y biblioteca AEAD | Consola o API de administración de claves | key_ref, action, approver_ref, wait_days | 🔒 confidencial | Solo el rol administrador rota o destruye; no descifra datos; la destrucción espera un plazo. |

_Zonas: 🟩 Aplicación · 🟦 Identidad · 🟨 Gobierno y decisión · 🟪 Datos. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F09 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Aplicación<br/>maneja datos en claro
 participant n_AEA as 🔐 Biblioteca AEAD<br/>AES-GCM
 participant n_B as 🛡 KMS y biblioteca AEAD<br/>identidad, propósito, nonce
 participant n_KEK as 🗝 Clave maestra KEK<br/>no sale del KMS
 participant n_ADN as 👤 Administrador de claves<br/>rota y destruye, no descifra
 participant n_C as ⚙ Almacenamiento<br/>guarda solo cifrado
 participant n_DEK as 📦 Clave de datos cifrada
 participant n_L as 🗄 Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_AEA: 1. La aplicación cifra con una clave de datos
 n_A->>n_AEA: F05 · cifrar con la clave de datos 🔒
 end
 rect rgb(236,253,245)
 Note over n_A,n_KEK: 2. La clave de datos se envuelve
 n_A->>n_B: F01 · operación criptográfica
 n_B->>n_KEK: F06 · envolver con la clave maestra 🔒
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se guarda el dato cifrado y su clave envuelta
 n_B->>n_C: F02 · objeto cifrado 🔒
 n_C->>n_DEK: F07 · guardar la clave envuelta
 n_B-->>n_L: F04 · decisión y correlación
 end
 rect rgb(245,243,255)
 Note over n_A,n_B: 4. Se lee el dato: la clave de datos se desenvuelve
 n_A->>n_B: F08 · desenvolver la clave de datos 🔒
 end
 rect rgb(241,245,249)
 Note over n_B,n_ADN: 5. Se administra la clave maestra
 n_ADN->>n_B: F09 · rotar o destruir la clave maestra 🔒
 end
```
<!-- /atlas:secuencia -->

## El recorrido de un objeto cifrado

La aplicación pide una clave de datos al servicio de claves con una identidad autenticada y para un propósito (F01). El servicio comprueba que esté autorizada para esa clave, que el propósito coincida y que la clave maestra no haya vencido, y entrega una clave de datos nueva para ese objeto. La aplicación cifra con esa clave, con un nonce que no se repite y con datos asociados (F05), y la clave en claro vive solo en memoria. El servicio envuelve la clave de datos con la clave maestra, que no sale de él, y la liga al contexto del objeto (F06). El almacenamiento guarda el objeto cifrado y la clave envuelta (F02, F07).

Al leer, la aplicación pide desenvolver la clave de datos (F08): el servicio exige la misma identidad autorizada y el mismo contexto, y el consumidor verifica la autenticidad antes de usar el dato. La aplicación recibe el identificador, la decisión y un código de motivo, sin el detalle (F03); cada decisión deja un evento con ocho campos y sin credenciales ni tokens (F04). Un administrador, que no puede descifrar, rota la clave maestra dentro de su plazo y programa su destrucción con una espera (F09).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Elegir bien"]
  direction TB
  sp1[" "]:::sep
  c1_1["Algoritmo autenticado"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Parámetros seguros"]
  direction TB
  sp2[" "]:::sep
  c2_1["Nonce único por clave"]:::ctl
  c2_2["Clave de datos por objeto"]:::ctl
  c2_3["Clave de datos en claro solo en memoria"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3
 end
 subgraph S3["3 · Claves"]
  direction TB
  sp3[" "]:::sep
  c3_1["Clave administrada por propósito"]:::ctl
  c3_2["Identidad autorizada para usar la clave"]:::ctl
  c3_3["Contexto de la clave envuelta"]:::ctl
  c3_4["Clave maestra no exportable"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3 ~~~ c3_4
 end
 subgraph S4["4 · Administrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Rotación de la clave maestra"]:::ctl
  c4_2["Administración separada del uso"]:::ctl
  c4_3["Espera para destruir la clave"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3
 end
 subgraph S5["5 · No filtrar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Material de claves fuera de los registros"]:::ctl
  c5_2["Datos excluidos del registro"]:::ctl
  c5_3["Respuesta mínima al origen"]:::ctl
  c5_4["Campos del evento de clave"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c3_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c5_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v15" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Una aplicación usa una clave para otro propósito"]:::amen
  g1_2["Reutilizar un nonce con la misma clave"]:::amen
  g1_3["Alteración del dato cifrado o de sus datos asociados"]:::amen
  g1_4["Claves o datos en claro en los registros"]:::amen
  g1_5["Una sola clave de datos protege muchos objetos"]:::amen
  g1_6["La clave maestra sale del servicio de claves"]:::amen
  g1_7["La clave de datos en claro queda en disco o en un registro"]:::amen
  g1_8["Se cambia la clave envuelta de un objeto por la de otro"]:::amen
  g1_9["Otra aplicación se hace pasar por la autorizada"]:::amen
  g1_10["Una clave maestra comprometida no se rota"]:::amen
  g1_11["Quien administra la clave también descifra"]:::amen
  g1_12["Se destruye la clave maestra sin espera"]:::amen
  g1_13["La respuesta revela por qué falló la validación"]:::amen
  g1_14["No se puede demostrar qué decisión se tomó"]:::amen
  g1_15["El registro guarda credenciales o tokens"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14 ~~~ g1_15
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-38D, 800-57 y 800-88 y las hojas de OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SC-13"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SC-28"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SC-12"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v15" "Abrir en el repositorio" _blank
 click g1_15 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Elegir bien** — _¿Cifrado autenticado?_<br>Si falla: cifrado sin integridad.
- **2 · Parámetros seguros** — _¿Nonce único y clave de datos por objeto?_<br>Si falla: compromiso de clave.
- **3 · Claves** — _¿Quién puede usarlas y para qué?_<br>Si falla: uso indebido.
- **4 · Administrar** — _¿Quién rota o destruye la clave maestra?_<br>Si falla: claves eternas o destruidas por error.
- **5 · No filtrar** — _¿Qué queda en registros y respuestas?_<br>Si falla: material expuesto.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Elegir bien | Algoritmo autenticado | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Parámetros seguros | Nonce único por clave | [Validacion.md#v02](Validacion.md#v02) |
|  | Clave de datos por objeto | [Validacion.md#v06](Validacion.md#v06) |
|  | Clave de datos en claro solo en memoria | [Validacion.md#v08](Validacion.md#v08) |
| 3 · Claves | Clave administrada por propósito | [Validacion.md#v03](Validacion.md#v03) |
|  | Identidad autorizada para usar la clave | [Validacion.md#v10](Validacion.md#v10) |
|  | Contexto de la clave envuelta | [Validacion.md#v09](Validacion.md#v09) |
|  | Clave maestra no exportable | [Validacion.md#v07](Validacion.md#v07) |
| 4 · Administrar | Rotación de la clave maestra | [Validacion.md#v11](Validacion.md#v11) |
|  | Administración separada del uso | [Validacion.md#v12](Validacion.md#v12) |
|  | Espera para destruir la clave | [Validacion.md#v13](Validacion.md#v13) |
| 5 · No filtrar | Material de claves fuera de los registros | [Validacion.md#v04](Validacion.md#v04) |
|  | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |
|  | Respuesta mínima al origen | [Validacion.md#v14](Validacion.md#v14) |
|  | Campos del evento de clave | [Validacion.md#v15](Validacion.md#v15) |

**Riesgos cubiertos:** [Una aplicación usa una clave para otro propósito](Validacion.md#v03) · [Reutilizar un nonce con la misma clave](Validacion.md#v02) · [Alteración del dato cifrado o de sus datos asociados](Validacion.md#v01) · [Claves o datos en claro en los registros](Validacion.md#v04) · [Una sola clave de datos protege muchos objetos](Validacion.md#v06) · [La clave maestra sale del servicio de claves](Validacion.md#v07) · [La clave de datos en claro queda en disco o en un registro](Validacion.md#v08) · [Se cambia la clave envuelta de un objeto por la de otro](Validacion.md#v09) · [Otra aplicación se hace pasar por la autorizada](Validacion.md#v10) · [Una clave maestra comprometida no se rota](Validacion.md#v11) · [Quien administra la clave también descifra](Validacion.md#v12) · [Se destruye la clave maestra sin espera](Validacion.md#v13) · [La respuesta revela por qué falló la validación](Validacion.md#v14) · [No se puede demostrar qué decisión se tomó](Validacion.md#v15) · [El registro guarda credenciales o tokens](Validacion.md#v05)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-38D, 800-57 y 800-88 y las hojas de OWASP con su texto):** [NIST SP 800-53 Rev.5 · SC-13](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-28](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Una aplicación usa una clave para otro propósito | Política de la clave por propósito | Clave administrada por propósito | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Reutilizar un nonce con la misma clave | Nonce único por clave | Nonce único por clave | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Otra aplicación se hace pasar por la autorizada para obtener una clave de datos | El servicio autentica a quien llama y comprueba que esté autorizado para esa clave | Identidad autorizada para usar la clave | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F01 | I · Divulgación de información | Una sola clave de datos protege muchos objetos y su compromiso los expone a todos | Una clave de datos nueva por cada objeto | Clave de datos por objeto | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F05 | I · Divulgación de información | La clave de datos en claro queda en disco, en una caché o en un registro | Mantener la clave de datos en claro solo en memoria y descartarla tras cifrar | Clave de datos en claro solo en memoria | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F06 | I · Divulgación de información | La clave maestra sale del servicio de claves y se copia | Operaciones de envolver y desenvolver dentro del servicio, sin exportación | Clave maestra no exportable | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | Alteración del dato cifrado o de sus datos asociados | Cifrado autenticado verificado antes de usar | Algoritmo autenticado | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F02 | I · Divulgación de información | Claves o datos en claro en los registros | No registrar material de claves | Material de claves fuera de los registros | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F07 | T · Manipulación | Se cambia la clave envuelta de un objeto por la de otro y el desenvolver la acepta | La clave envuelta lleva un contexto que el servicio comprueba al desenvolver | Contexto de la clave envuelta | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F08 | S · Suplantación | Una identidad ajena pide desenvolver la clave de datos de otro objeto | El servicio autentica a quien llama y comprueba que esté autorizado para esa clave | Identidad autorizada para usar la clave | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F08 | I · Divulgación de información | La clave de datos se desenvuelve para un contexto distinto del del objeto | Desenvolver solo con el mismo contexto con el que se envolvió | Contexto de la clave envuelta | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al origen | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión, con la operación y la referencia de la clave | Campos del evento de clave | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F09 | E · Elevación de privilegios | Quien administra la clave maestra también la usa para descifrar datos | Roles separados: el administrador no usa la clave y la aplicación no la administra | Administración separada del uso | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F09 | D · Denegación de servicio | Se destruye la clave maestra sin espera y los datos cifrados quedan irrecuperables | Espera antes de la destrucción, con posibilidad de cancelar | Espera para destruir la clave | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F09 | I · Divulgación de información | Una clave maestra comprometida sigue protegiendo datos nuevos sin límite de tiempo | Rotación de la clave maestra con un plazo máximo; las claves de datos se reenvuelven | Rotación de la clave maestra | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Etiquetas STRIDE.** Las filas de F01 sobre el propósito y la identidad son elevación de privilegios y suplantación; la del nonce es manipulación, porque repetirlo permite falsificar datos; la de la clave de datos compartida es divulgación, porque el daño de un compromiso crece con los objetos que protege. La de F05 es divulgación (clave de datos en claro en disco o en un registro) y la de F06 también (clave maestra copiada). En F02 la alteración es manipulación y los registros con claves son divulgación. La de F07 es manipulación: se sustituye la clave envuelta de un objeto por la de otro. En F08 la identidad ajena es suplantación y el contexto distinto es divulgación. En F09 la administración con acceso a descifrar es elevación de privilegios, la destrucción sin espera es denegación (los datos quedan irrecuperables) y la clave maestra que no se rota es divulgación sostenida en el tiempo.

**Filas reasignadas y nuevas.** La fila de F03 y la de F04 sobre la decisión citaban «Datos excluidos del registro» (V05) para una respuesta con detalle y para la falta de evidencia de la decisión: ahora citan «Respuesta mínima al origen» (V14) y «Campos del evento de clave» (V15); V05 conserva las credenciales y los tokens. Se conservan las cuatro filas de F01 y F02 (V01 a V04) y la de F04 sobre credenciales (V05). Son nuevas las demás filas de F01, F05, F06, F07, F08 y F09, y los flujos F08 y F09 con la zona y el nodo de administración de claves.

### Flujos sin análisis STRIDE

Ninguno: todos los flujos cruzan un límite de confianza o tocan identidad, secretos, claves o datos sensibles, y tienen filas STRIDE (ADR-003 y ADR-010).

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Aplicación → KMS y biblioteca AEAD | API criptográfica autenticada | key_ref, context, plaintext_ref, operation | 🔒 interno | El servicio de claves valida identidad y propósito; la aplicación usa un nonce único y datos asociados coherentes. |
| F05 | Aplicación → Biblioteca AEAD | Cifrado local | plaintext, DEK, nonce | 🔒 confidencial | Nonce único por mensaje; la clave de datos en claro no se escribe en disco ni en registros |
| F06 | KMS y biblioteca AEAD → Clave maestra KEK | Operación de KMS | DEK, contexto | 🔒 confidencial | La clave maestra no se exporta; envolver y desenvolver ocurren dentro del servicio |
| F02 | KMS y biblioteca AEAD → Almacenamiento | Objeto cifrado | ciphertext, encrypted_dek, nonce, aad_ref, key_ref | 🔒 confidencial | El consumidor verifica la autenticidad antes de usar el dato en claro y no persiste la clave de datos en claro. |
| F07 | Almacenamiento → Clave de datos cifrada | Almacenamiento | dek_cifrada, ciphertext, contexto | 🔒 interno | Nunca se guarda la clave en claro; la clave envuelta lleva el contexto del objeto |
| F08 | Aplicación → KMS y biblioteca AEAD | API criptográfica autenticada | key_ref, context, encrypted_dek, operation | 🔒 confidencial | El servicio devuelve la clave de datos solo si identidad, propósito y contexto coinciden con los de la clave envuelta. |
| F03 | KMS y biblioteca AEAD → Aplicación | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | KMS y biblioteca AEAD → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, operation, key_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F09 | Administrador de claves → KMS y biblioteca AEAD | Consola o API de administración de claves | key_ref, action, approver_ref, wait_days | 🔒 confidencial | Solo el rol administrador rota o destruye; no descifra datos; la destrucción espera un plazo. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"ciphertext": "<redacted>", "encrypted_dek": "<redacted>", "nonce": "<unique>", "aad_ref": "ctx-01", "key_ref": "key-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Algoritmo autenticado | `AES-GCM (ejemplo)` | KMS y biblioteca AEAD | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-13: determinar los usos criptográficos e implementar los tipos de criptografía requeridos para cada uno. Cobertura parcial: no nombra un algoritmo ni exige un modo autenticado (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-28: proteger la confidencialidad y la integridad de la información en reposo; el refuerzo SC-28(1) pide mecanismos criptográficos contra la divulgación y la modificación no autorizadas. Cobertura parcial: no dice qué modo usar (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-38D](https://csrc.nist.gov/pubs/sp/800/38/d/final) · GCM da confidencialidad y asegura la autenticidad de los datos cifrados; el descifrado autenticado devuelve el texto o un error FAIL (apartados 3 y 5.2.2) (contrastada con el texto de la publicación, leído el 2026-12-26 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [OWASP Cryptographic Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html) · usar modos autenticados, que dan integridad y autenticidad además de confidencialidad; GCM y CCM como primera preferencia (contrastada con el texto de la hoja, leída el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Nonce único por clave | `único; con nonce aleatorio, como máximo 2^32 cifrados por clave` | KMS y biblioteca AEAD | [NIST SP 800-38D](https://csrc.nist.gov/pubs/sp/800/38/d/final) · apartado 8: la probabilidad de invocar el cifrado con el mismo IV y la misma clave sobre dos entradas distintas no supera 2^-32, y repetir un IV expone a ataques de falsificación; apartado 8.3: con IV generado de forma aleatoria el total de invocaciones con una clave no supera 2^32 (contrastada con el texto de la publicación, leído el 2026-12-26 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-13: implementar la criptografía requerida para cada uso. Cobertura parcial: no trata de nonces (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Clave administrada por propósito | `por propósito` | KMS y biblioteca AEAD | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-12: establecer y gestionar las claves según los requisitos que define la organización. Cobertura parcial: no dice que cada clave tenga un solo propósito (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-57 Parte 1 Rev. 5](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final) · apartado 5.2: en general una clave se usa para un solo propósito (cifrado, autenticación de integridad, envoltura de claves, generación de bits aleatorios o firmas), porque limitar el uso limita el daño si se compromete (contrastada con el texto de la publicación, leído el 2026-12-26 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [OWASP Key Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Key_Management_Cheat_Sheet.html) · apartado Key Usage: una sola clave debe usarse para un solo propósito (contrastada con el texto de la hoja, leída el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Material de claves fuera de los registros | `denegar` | Almacenamiento | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría; la guía pide considerar que el registro puede revelar información de personas. Cobertura parcial: no trata de claves (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · las claves de cifrado y otros secretos primarios no se registran directamente: se eliminan, enmascaran, sanean, resumen o cifran (contrastada con el texto de la hoja, leída el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría. Cobertura parcial: dice qué contiene un registro, no qué excluir (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · los valores de identificación de sesión, los tokens de acceso y las contraseñas de autenticación no se registran directamente (contrastada con el texto de la hoja, leída el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Clave de datos por objeto | `una por objeto` | KMS y biblioteca AEAD | [NIST SP 800-57 Parte 1 Rev. 5](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final) · apartado 5.2: limitar el uso de una clave limita el daño si se compromete. Cobertura parcial: habla de un propósito por clave, no de una clave por objeto (contrastada con el texto de la publicación, leído el 2026-12-26 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [OWASP Cryptographic Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html) · la clave de cifrado de datos (DEK) cifra los datos y la clave de cifrado de claves (KEK) cifra la DEK. Cobertura parcial: no fija la granularidad de la DEK (contrastada con el texto de la hoja, leída el 2026-12-26) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Clave maestra no exportable | `sin exportación` | KMS y biblioteca AEAD | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-12: establecer y gestionar las claves. Cobertura parcial: no dice que la clave maestra no se exporte (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Key Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Key_Management_Cheat_Sheet.html) · las claves y las operaciones criptográficas se hacen dentro del almacén protegido (acceso a claves, cifrado, descifrado, firma). Cobertura parcial: describe un almacén protegido, no una política de exportación (contrastada con el texto de la hoja, leída el 2026-12-26); [OWASP Cryptographic Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html) · la KEK se guarda separada de la DEK, en otro sistema, y debe ser al menos tan fuerte como la DEK (contrastada con el texto de la hoja, leída el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Clave de datos en claro solo en memoria | `solo en memoria` | Biblioteca AEAD | [OWASP Key Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Key_Management_Cheat_Sheet.html) · el código de aplicación no debe leer ni usar claves en bruto y las operaciones se hacen en el almacén protegido. Cobertura parcial: el patrón sí entrega la clave de datos a la aplicación durante el cifrado, así que esta cita apoya reducir su tiempo de vida y no el modelo (contrastada con el texto de la hoja, leída el 2026-12-26); [NIST SP 800-57 Parte 1 Rev. 5](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final) · apartado 8.3.4: todas las copias de una clave secreta se destruyen en cuanto no se necesitan. Cobertura parcial: no menciona la memoria de una aplicación (contrastada con el texto de la publicación, leído el 2026-12-26 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Contexto de la clave envuelta | `contexto obligatorio` | KMS y biblioteca AEAD | [NIST SP 800-38D](https://csrc.nist.gov/pubs/sp/800/38/d/final) · GCM también autentica datos adicionales que no se cifran (apartado 3). Cobertura parcial: no trata de ligar una clave envuelta a un objeto (contrastada con el texto de la publicación, leído el 2026-12-26 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Identidad autorizada para usar la clave | `autenticada y autorizada` | KMS y biblioteca AEAD | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos. Cobertura parcial: no trata de claves ni de identidades de aplicaciones (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el principio de mínimo privilegio, con los accesos necesarios para las tareas asignadas, también a procesos que actúan en nombre de usuarios (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Key Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Key_Management_Cheat_Sheet.html) · el acceso a las claves y a su gestión se restringe a los roles, servicios y cargas autorizados con una necesidad operativa verificada (contrastada con el texto de la hoja, leída el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Rotación de la clave maestra | `365 días (tope de las pruebas: 730)` | KMS y biblioteca AEAD | [NIST SP 800-57 Parte 1 Rev. 5](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final) · tabla 1: para una clave simétrica de envoltura se sugiere un periodo de uso del originador menor de 2 años y uno del receptor menor que ese periodo más 3 años; pueden convenir periodos más largos o más cortos según el entorno. Cobertura parcial: no fija 365 días (contrastada con el texto de la publicación, leído el 2026-12-26 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [OWASP Key Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Key_Management_Cheat_Sheet.html) · para retirar una KEK se reenvuelven las DEK con la KEK nueva antes de destruir la anterior; los periodos se definen con una evaluación de riesgo (contrastada con el texto de la hoja, leída el 2026-12-26) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Administración separada del uso | `roles separados` | Administración de claves | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: identificar y documentar las funciones que se separan y definir autorizaciones de acceso que la respalden; la guía incluye repartir las funciones de apoyo entre personas o roles distintos. Cobertura parcial: no menciona administrar claves frente a usarlas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: mínimo privilegio para usuarios y procesos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Espera para destruir la clave | `7 días` | Administración de claves | [NIST SP 800-57 Parte 1 Rev. 5](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final) · apartado 8.3.4: las copias de una clave secreta se destruyen en cuanto no se necesitan y de un modo que no deje rastros. Cobertura parcial: no fija una espera (contrastada con el texto de la publicación, leído el 2026-12-26 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [NIST SP 800-88 Rev. 1](https://csrc.nist.gov/pubs/sp/800/88/r1/final) · apartado 2.6: el borrado criptográfico sanea los datos al sanear la clave que los cifra; solo conviene cuando se sabe que todas las copias de la clave se sanean. Cobertura parcial: no trata de una espera previa (contrastada con el texto de la publicación, leído el 2026-12-26 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
| Respuesta mínima al origen | `solo el código de motivo` | KMS y biblioteca AEAD | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para corregir sin revelar información explotable, y mostrarlos solo a quien defina la organización. Cobertura parcial: trata de errores de sistemas y no de respuestas de un servicio de claves (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V14 |
| Campos del evento de clave | `ocho campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: el registro establece qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados. Cobertura parcial: no fija ocho campos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría con el contenido definido en AU-3 para los tipos de evento definidos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V15 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-26; la página de csrc.nist.gov de SP 800-53 no se leyó. De NIST SP 800-38D, SP 800-57 Parte 1 Rev. 5 y SP 800-88 Rev. 1 se leyó el PDF completo en nvlpubs.nist.gov (host no registrado en `sources.json`), y las cláusulas lo dicen. De OWASP se leyeron las hojas Cryptographic Storage, Key Management y Logging en cheatsheetseries.owasp.org (host registrado). De SP 800-38D se leyeron la introducción, el apartado 5.2 y los apartados 8 y 8.3; de SP 800-57, los apartados 5.2, 5.3, la tabla 1 y 8.3.4. No se leyeron SP 800-111 (cifrado del almacenamiento) ni SP 800-133 (generación de claves), ni ASVS de forma directa: las referencias a ASVS que traen las hojas de OWASP no se contrastaron. Se contrastó con las tarjetas locales de OSA SP-013 y SP-039 (no hay un patrón de OSA equivalente). Las citas dicen qué texto se leyó y qué no cubre.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Algoritmo autenticado | SC-13 y SC-28 piden proteger con criptografía la información en reposo sin nombrar un algoritmo; SP 800-38D describe GCM, con su verificación de autenticidad y el resultado FAIL, y OWASP lo pone como primera preferencia. «AES-GCM (ejemplo)» es un ejemplo del laboratorio, no una exigencia |
| Nonce único por clave | SP 800-38D apartado 8 exige que no se repita el par IV y clave, con una probabilidad máxima de 2^-32 de repetirlo, y el apartado 8.3 limita a 2^32 las invocaciones por clave con IV aleatorio. El tope de `config.yaml` es ese número; que el nonce sea «único por clave» es la forma del patrón de cumplirlo |
| Clave administrada por propósito | SP 800-57 apartado 5.2 dice que en general una clave se usa para un solo propósito, y OWASP lo repite. SC-12 no lo dice. Qué propósitos existen y quién usa cada clave lo define el dueño |
| Material de claves fuera de los registros | **Parcial.** La hoja de registros de OWASP nombra las claves de cifrado y otros secretos primarios entre lo que no se registra; AU-3 dice qué debe contener un registro y no qué excluir |
| Datos excluidos del registro | **Parcial.** La hoja de registros de OWASP nombra los tokens de acceso, los identificadores de sesión y las contraseñas; AU-3 no dice qué excluir |
| Clave de datos por objeto | **Hipótesis.** SP 800-57 apartado 5.2 apoya limitar el uso de una clave para limitar el daño y 8.3 limita las invocaciones por clave; ninguna fija una clave por objeto. Es una decisión del patrón con su costo en claves envueltas |
| Clave maestra no exportable | **Parcial.** OWASP describe que las operaciones se hagan dentro del almacén protegido y que la KEK esté separada de la DEK; ninguna lectura exige que la clave maestra sea no exportable, que es la forma del patrón. SC-12 no la trata |
| Clave de datos en claro solo en memoria | **Hipótesis.** OWASP prefiere que el código de la aplicación no use claves en bruto, y SP 800-57 pide destruir las copias de una clave secreta cuando no se necesitan; el envelope entrega la clave de datos a la aplicación, así que el patrón la limita a memoria y a la duración de la operación |
| Contexto de la clave envuelta | **Hipótesis.** SP 800-38D dice que GCM autentica datos adicionales; ligar una clave envuelta a un objeto con ese tipo de dato es diseño del patrón, y ninguna fuente leída lo pide |
| Identidad autorizada para usar la clave | AC-3 y AC-6 piden hacer cumplir autorizaciones y mínimo privilegio, y OWASP pide restringir el acceso a las claves a roles, servicios y cargas con necesidad verificada. **Parcial:** autenticar a la aplicación que llama no está en esas lecturas |
| Rotación de la clave maestra | **Hipótesis (valor).** SP 800-57 tabla 1 sugiere menos de 2 años de uso para una clave de envoltura y admite periodos distintos; OWASP dice reenvolver las claves de datos antes de destruir la clave anterior. Ninguna fija 365 días: el valor y el tope de 730 son del laboratorio |
| Administración separada del uso | **Hipótesis.** AC-5 trata de separar funciones y AC-6 de mínimo privilegio, en general; ninguna dice que quien administra una clave no pueda usarla. Es una regla del patrón |
| Espera para destruir la clave | **Hipótesis (valor).** SP 800-57 pide destruir las copias cuando no se necesitan y SP 800-88 explica que sanear la clave sanea los datos cifrados, con la condición de conocer todas las copias; ninguna habla de una espera previa. Los 7 días son del laboratorio |
| Respuesta mínima al origen | **Hipótesis.** SI-11 pide mensajes de error sin información explotable; no trata de respuestas de un servicio de claves |
| Campos del evento de clave | **Hipótesis (valor).** AU-3 y AU-12 dicen qué debe contener un registro y que se genere; los ocho campos y la referencia de la clave son criterio del patrón |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Algoritmo autenticado | `AES-GCM (ejemplo)` | un cifrado autenticado con parámetros probados, de una biblioteca revisada | Un cifrado sin autenticación permite modificar datos sin que se note. | Algoritmos menos comunes tienen peor soporte. | V01 |
| Nonce único por clave | `único; con nonce aleatorio, como máximo 2^32 cifrados por clave` | el nonce no se repite con la misma clave y el número de cifrados por clave tiene un tope; se genera de forma segura o por contador | Una repetición compromete clave e integridad en modos como GCM. | Gestionar contadores añade complejidad; se prefiere generación aleatoria con rotación de clave. | V02 |
| Clave administrada por propósito | `por propósito` | cada clave tiene un propósito y solo ciertas identidades la usan | Una aplicación usa una clave que no le corresponde. | Muchas claves añaden operación. | V03 |
| Material de claves fuera de los registros | `denegar` | nunca registrar claves, claves de datos ni datos en claro | El registro se convierte en la mayor fuga. | Menos detalle para diagnosticar; se compensa con referencias. | V04 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
| Clave de datos por objeto | `una por objeto` | cada objeto se cifra con una clave de datos nueva | Una clave compartida por muchos objetos expone a todos si se compromete y acerca el tope de usos del apartado 8.3 de SP 800-38D. | Una clave por objeto multiplica las claves envueltas que se guardan y se reenvuelven al rotar. | V06 |
| Clave maestra no exportable | `sin exportación` | la clave maestra no sale del servicio de claves; envolver y desenvolver son operaciones del servicio | Una copia de la clave maestra permite desenvolver todas las claves de datos fuera de control. | Sin exportación no hay copia de respaldo propia; se depende de la réplica del servicio. | V07 |
| Clave de datos en claro solo en memoria | `solo en memoria` | la clave de datos en claro vive solo en memoria durante la operación y no se escribe en disco, caché ni registros | Una clave en claro en disco o en un volcado expone los datos aunque la clave maestra esté protegida. | Descartar la clave tras cada operación obliga a desenvolverla de nuevo y suma llamadas al servicio. | V08 |
| Contexto de la clave envuelta | `contexto obligatorio` | al envolver se liga la clave de datos a un contexto (objeto y propósito) y al desenvolver se exige el mismo contexto | Sin contexto, la clave envuelta de un objeto sirve para otro y se puede sustituir. | Un contexto que cambia con el tiempo impide descifrar; se fija a identificadores estables. | V09 |
| Identidad autorizada para usar la clave | `autenticada y autorizada` | quien pide generar o desenvolver una clave de datos se autentica y está autorizado para esa clave | Una aplicación ajena obtiene claves de datos que no le corresponden. | Una autorización por clave multiplica las políticas que mantener. | V10 |
| Rotación de la clave maestra | `365 días (tope de las pruebas: 730)` | la clave maestra se rota dentro de un plazo máximo y las claves de datos se reenvuelven con la clave nueva antes de destruir la anterior | Una clave maestra sin límite de uso protege datos nuevos aunque haya sido comprometida. | Rotar muy seguido cuesta reenvolver todas las claves de datos y aumenta el riesgo de una pérdida. | V11 |
| Administración separada del uso | `roles separados` | el rol que rota o destruye la clave maestra no puede usarla para desenvolver, y quien la usa no la administra | Un administrador con acceso a descifrar lee todos los datos sin que nadie más intervenga. | Separar roles retrasa una rotación urgente si falta quien administre. | V12 |
| Espera para destruir la clave | `7 días` | la destrucción de una clave maestra espera un plazo y se puede cancelar dentro de él | Destruir sin espera vuelve irrecuperables los datos si fue un error o un ataque. | Una espera larga mantiene viva una clave que debería haber desaparecido. | V13 |
| Respuesta mínima al origen | `solo el código de motivo` | la aplicación recibe el identificador, la decisión y un código de motivo; el detalle queda solo en el registro | La respuesta indica si falló la identidad, el propósito o el contexto y ayuda a probar combinaciones. | Un mensaje demasiado genérico dificulta corregir una llamada; se compensa con un código de motivo documentado. | V14 |
| Campos del evento de clave | `ocho campos` | cada decisión deja un evento con marca de tiempo, correlación, sujeto, decisión, motivo, versión de política, operación y referencia de la clave | Sin esos campos no se puede reconstruir quién usó qué clave ni por qué se rechazó. | Más campos exigen más cuidado para no registrar contenido sensible. | V15 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| KMS y biblioteca AEAD | [Parámetros del componente](config.yaml) | [Algoritmo autenticado](Validacion.md#v01)<br>[Nonce único por clave](Validacion.md#v02)<br>[Clave administrada por propósito](Validacion.md#v03)<br>[Clave de datos por objeto](Validacion.md#v06)<br>[Clave maestra no exportable](Validacion.md#v07)<br>[Contexto de la clave envuelta](Validacion.md#v09)<br>[Identidad autorizada para usar la clave](Validacion.md#v10)<br>[Rotación de la clave maestra](Validacion.md#v11)<br>[Respuesta mínima al origen](Validacion.md#v14) |
| Almacenamiento | [Parámetros del componente](config.yaml) | [Material de claves fuera de los registros](Validacion.md#v04) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v05)<br>[Campos del evento de clave](Validacion.md#v15) |
| Biblioteca AEAD | [Parámetros del componente](config.yaml) | [Clave de datos en claro solo en memoria](Validacion.md#v08) |
| Administración de claves | [Parámetros del componente](config.yaml) | [Administración separada del uso](Validacion.md#v12)<br>[Espera para destruir la clave](Validacion.md#v13) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_envelope_simulado.py`](pruebas/test_envelope_simulado.py) | Criterio de V01 a V15 contra un servicio de claves simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), y contra variantes defectuosas de `config.yaml`. El cifrado del simulador es un modelo con HMAC de la biblioteca estándar, no cifrado real, y las claves son efímeras, generadas al ejecutar y nunca guardadas; no hay servicio de claves, biblioteca criptográfica ni datos reales. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1
```

## Operación y escenarios de fallo

- Servicio de claves caído: sin descifrado hasta recuperarlo; no se guardan claves locales de emergencia.
- Dato alterado: se rechaza y se investiga.
- Rotación: nuevas escrituras con la clave nueva; las claves de datos se reenvuelven con la clave nueva antes de destruir la anterior (V11); se recifra lo antiguo según riesgo.
- Clave maestra comprometida: se revoca, se deja de usar para datos nuevos y se reenvuelven las claves de datos; el material comprometido se destruye tras la espera.
- Destrucción pedida por error: se cancela dentro de la espera; cumplida la espera, los datos cifrados con esa clave son irrecuperables.
- Administrador ausente: la rotación vence y el servicio rechaza cifrar con la clave vencida (409); otro administrador con el mismo rol la rota.
- Identidad de una aplicación comprometida: se revoca su autorización para la clave; lo que ya descifró no se puede retirar.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; SP 800-38D, SP 800-57 Parte 1 Rev. 5 y SP 800-88 Rev. 1 con su texto (leído en un host que no figura en `sources.json`); las hojas de OWASP con su texto. OSA se leyó en tarjetas locales y no tiene un patrón equivalente. OWASP API Security no aplica a este patrón, que no es una API.
- **Aplicabilidad:** SP 800-57 y SP 800-88 son publicaciones de NIST para sistemas federales de Estados Unidos; fuera de ellos son referencia y no requisito.
- **Valores:** el tope de 2^32 cifrados viene de SP 800-38D apartado 8.3; los 365 días de rotación (tope de las pruebas 730), los 7 días de espera y el resto de `config.yaml` son hipótesis de laboratorio. Los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real. El simulador es un modelo y no cifra de verdad: comprueba que `config.yaml` active las reglas del patrón, no que una biblioteca real las cumpla.
- **La aplicación ve la clave de datos:** el envelope entrega la clave de datos a la aplicación mientras cifra; OWASP prefiere que el código de aplicación no use claves en bruto. El patrón reduce su tiempo de vida (V08) y no lo elimina; si el riesgo no lo admite, conviene que el servicio de claves cifre directamente.
- **Copias de la clave maestra:** el servicio puede replicar o respaldar la clave maestra y la destrucción debe alcanzar todas las copias (SP 800-57 y SP 800-88); ningún caso lo prueba contra un servicio real.
- **Lo que no se puede probar desde dentro:** la autenticación real de las aplicaciones, quién ocupa cada rol, la calidad del generador de nonces y de claves de la biblioteca real y la integridad del registro quedan manuales.
- **Dependencias:** la gestión del ciclo de vida de claves (capacidad «Gestión de Claves», otro patrón), la identidad de las aplicaciones (dominio 04) y el registro de auditoría de la plataforma son de otros patrones y dominios, y solo se registran.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.
- **OSA:** SP-013 y SP-039 se leyeron; ver «Estándares y fundamentos técnicos».
- **Uso del OWASP Cheat Sheet Series como fuente:** decisión abierta del programa ([ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md)). Lo usan «Material de claves fuera de los registros», «Datos excluidos del registro» y «Clave maestra no exportable». Sin su aprobación, quedan apoyados solo en SC-12 y AU-3, que cubren el objetivo de forma parcial: AU-3 no dice qué excluir y SC-12 no dice que la clave maestra no se exporte. Los tres siguen marcados como revisada por el contraste con NIST; el valor de cada uno depende de esa decisión. Los demás parámetros combinan una fuente NIST sustantiva con la hoja y no dependen de ella para el valor.
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Inventariar los datos cifrados y dónde está cada clave.
2. Usar una biblioteca revisada con cifrado autenticado y un servicio de claves que no exporte la clave maestra.
3. Generar una clave de datos por objeto, ligada a su contexto, y guardarla solo envuelta.
4. Autorizar por clave a cada aplicación y separar el rol que administra del que usa.
5. Fijar el plazo de rotación y la espera para destruir una clave.
6. Revisar registros y respuestas por material de claves, credenciales y tokens.
7. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-13, SC-28 (con el refuerzo SC-28(1)), SC-12, AU-3, AU-12, AC-3, AC-5, AC-6 y SI-11. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-26; la página de csrc.nist.gov no se leyó.
- [NIST SP 800-38D](https://csrc.nist.gov/pubs/sp/800/38/d/final): se leyó el PDF en nvlpubs.nist.gov (host no registrado en `sources.json`): la introducción (GCM y los datos asociados), el apartado 5.2 (cifrado y descifrado autenticados, FAIL) y los apartados 8 y 8.3 (unicidad del IV y tope de 2^32 invocaciones).
- [NIST SP 800-57 Parte 1 Rev. 5](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final): se leyó el PDF en nvlpubs.nist.gov (host no registrado): el apartado 5.2 (un propósito por clave), el 5.3 y la tabla 1 (periodos de uso), el 8.3.4 (destrucción de claves) y las definiciones de clave de envoltura.
- [NIST SP 800-88 Rev. 1](https://csrc.nist.gov/pubs/sp/800/88/r1/final): se leyó el PDF en nvlpubs.nist.gov (host no registrado): el apartado 2.6 (borrado criptográfico, cuándo usarlo y cuándo no).
- [OWASP Cryptographic Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html), [OWASP Key Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Key_Management_Cheat_Sheet.html) y [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): se leyeron los textos completos el 2026-12-26 (host registrado). Las referencias a ASVS que traen las hojas no se contrastaron.
- [OSA SP-013 Data Security Pattern](../../../../osa/patterns/sp-013.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-013/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)) y [OSA SP-039 Client-Side Encryption and Data Privacy](../../../../osa/patterns/sp-039.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-039/), misma licencia): se leyeron las tarjetas locales. No hay un patrón de OSA equivalente. SP-039 trata del cifrado del lado del cliente: su amenaza T-CE-001 (filtración de datos en reposo en el servidor; SC-12, SC-13, SC-28) coincide con el objetivo de este patrón, y T-CE-005 (pérdida de la clave) se parece a la destrucción sin espera (V13). SP-013 trae T-DS-001 (exfiltración de datos; AC-03, AC-04, SC-07, SC-13) y menciona SC-13 como control importante. Estas tarjetas no traen AC-5, AU-12 ni SI-11 asociados a una amenaza de claves.
- Los demás valores (365 días, 7 días de espera y los ocho campos del evento) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
