# Bóveda reversible con permiso de destokenización

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Un valor sensible se sustituye por un token y recuperar el original exige un permiso distinto, una finalidad definida, un tope por identidad y un destino aprobado.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-26, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Tokenización, bóveda de asociaciones, destokenización autorizada y alcance por propósito |
| Alcance ampliado (versión 0.2) | Identidad del solicitante, canal cifrado, token no derivable y distinguible, clave de la bóveda separada, destokenización por finalidad con tope por identidad y destino aprobado, administración separada de los permisos, respuesta mínima y nueve campos del evento |
| Fuera de alcance | Cifrado de datos y gestión de claves |
| Fuera de alcance ampliado (versión 0.2) | El servicio de tokenización, la bóveda y el sistema de claves reales, la rotación y el respaldo de la clave de la bóveda, el cumplimiento de PCI DSS y la reducción de su alcance (el patrón no afirma ninguno), los tokens que valen como medio de pago y la tokenización con cifrado que preserva el formato |

## Aplicabilidad

**Úsalo cuando:** se necesita usar un dato sensible (por ejemplo, un documento de identidad) en sistemas que no deben verlo en claro, y a veces recuperarlo para un fin definido.

**No lo uses (o adáptalo) cuando:** el dato no es sensible o puede eliminarse por completo, o cuando se pretende reducir el alcance de una norma de pago sin una evaluación aparte.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un sistema de reportes necesita agrupar clientes por su documento pero no verlo en claro. Guarda el documento original por «comodidad». Un desarrollador con acceso de lectura lo descarga completo: el sistema de reportes se volvió otro lugar con datos sensibles.

**La idea.** La aplicación pide un token a un servicio que la autentica por un canal cifrado y verifica propósito y alcance, guarda la asociación cifrada en una bóveda con la clave guardada aparte y devuelve solo el token. El consumidor trabaja con tokens; recuperar el original requiere otro permiso, para una finalidad acotada, con un tope por identidad y hacia un destino aprobado, y deja evidencia sin guardar el valor.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se tokeniza el dato sensible**

El originador envía el dato por un canal cifrado y recibe un token sin valor intrínseco; el original queda en la bóveda, cifrado con una clave guardada aparte.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORI["Aplicación originadora<br/>&nbsp;"]
  A["👤 Aplicación originadora<br/>tiene el valor original"]
 end
 subgraph TOK["Servicio de tokenización<br/>&nbsp;"]
  B["🛡 Servicio de tokenización<br/>identidad, propósito, bóveda"]
  BOV[("🗄 Bóveda de valores originales")]
  KEY[("🗝 Clave de la bóveda<br/>fuera de la bóveda")]
 end
 A -->|"F01 · solicitud de tokenización 🔒"| B
 B -->|"F05 · guardar el valor original 🔒"| BOV
 B -->|"F07 · usar la clave de la bóveda 🔒"| KEY
 B -->|"F03 · resultado"| A
 style ORI fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style TOK fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Aplicación originadora → Servicio de tokenización | API autenticada | value, context, request_id | 🔒 confidencial | El servicio autentica a quien llama y exige un canal cifrado; la bóveda verifica identidad, propósito y alcance, y cifra la asociación bajo una clave controlada. |
| F05 | Servicio de tokenización → Bóveda de valores originales | Almacenamiento seguro | valor cifrado, token | 🔒 confidencial | La bóveda está aislada y cifrada; solo el servicio la lee. |
| F07 | Servicio de tokenización → Clave de la bóveda | Operación de clave | key_ref, operación | 🔒 confidencial | La clave de la bóveda se guarda fuera de ella y el servicio la usa sin exportarla. |
| F03 | Servicio de tokenización → Aplicación originadora | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. El consumidor trabaja con el token**

Los sistemas posteriores usan solo el token, válido para su propósito, y no ven el dato original.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph TOK["Servicio de tokenización<br/>&nbsp;"]
  B["🛡 Servicio de tokenización<br/>identidad, propósito, bóveda"]
 end
 subgraph CON["Consumidor del token<br/>&nbsp;"]
  C[("⚙ Consumidor de token<br/>solo recibe tokens")]
 end
 B -->|"F02 · entrega del token"| C
 style TOK fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style CON fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Servicio de tokenización → Consumidor de token | Respuesta de token | token, context, reversible | 🔒 interno | El consumidor solo recibe el token; destokenizar requiere otra autorización. |

**3. Destokenizar exige permiso**

Un permiso explícito por finalidad, un tope por identidad, un destino aprobado y un registro de cada recuperación.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph TOK["Servicio de tokenización<br/>&nbsp;"]
  B["🛡 Servicio de tokenización<br/>identidad, propósito, bóveda"]
  PER{{"🔐 Permiso de destokenización<br/>por finalidad"}}
 end
 subgraph CON["Consumidor del token<br/>&nbsp;"]
  C[("⚙ Consumidor de token<br/>solo recibe tokens")]
 end
 subgraph DES["Destino autorizado<br/>&nbsp;"]
  DST(["🔓 Solicitante autorizado<br/>recibe el valor original"])
 end
 subgraph REG["Registro<br/>&nbsp;"]
  L[("🗄 Registro protegido")]
 end
 C -->|"F06 · solicitar destokenización 🔒"| PER
 B -->|"F09 · entregar el valor original 🔒"| DST
 B -.->|"F04 · decisión y correlación"| L
 style TOK fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style CON fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style DES fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style REG fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Consumidor de token → Permiso de destokenización | Solicitud de destokenización | token, finalidad | 🔒 confidencial | Solo roles con permiso y finalidad; el número de solicitudes por identidad tiene un tope. |
| F09 | Servicio de tokenización → Solicitante autorizado | Respuesta de destokenización | valor original, finalidad, destino | 🔒 confidencial | El valor original solo se entrega a un destino aprobado y por un canal cifrado. |
| F04 | Servicio de tokenización → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, operation, purpose_ref, token_ref | 🔒 interno | El registro valida identidad, integridad y minimización; no recibe valores originales. |

**4. Se administran los permisos**

Un rol distinto del que destokeniza asigna y retira los permisos.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph TOK["Servicio de tokenización<br/>&nbsp;"]
  B["🛡 Servicio de tokenización<br/>identidad, propósito, bóveda"]
 end
 subgraph ADM["Administración de permisos<br/>&nbsp;"]
  ADN(["🧑🔧 Administrador de permisos<br/>asigna, no destokeniza"])
 end
 ADN -->|"F08 · asignar el permiso de destokenización 🔒"| B
 style TOK fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style ADM fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Administrador de permisos → Servicio de tokenización | Consola o API de administración de permisos | objetivo, finalidad, approver_ref | 🔒 interno | Quien asigna permisos no puede recibirlos para sí; cada asignación queda en el registro. |

_Zonas: 🟩 Aplicación · 🟦 Identidad · 🟨 Gobierno y decisión · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F09 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Aplicación originadora<br/>tiene el valor original
 participant n_B as 🛡 Servicio de tokenización<br/>identidad, propósito, bóveda
 participant n_PER as 🔐 Permiso de destokenización<br/>por finalidad
 participant n_BOV as 🗄 Bóveda de valores originales
 participant n_KEY as 🗝 Clave de la bóveda<br/>fuera de la bóveda
 participant n_C as ⚙ Consumidor de token<br/>solo recibe tokens
 actor n_DST as 🔓 Solicitante autorizado<br/>recibe el valor original
 actor n_ADN as 🧑🔧 Administrador de permisos<br/>asigna, no destokeniza
 participant n_L as 🗄 Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_KEY: 1. Se tokeniza el dato sensible
 n_A->>n_B: F01 · solicitud de tokenización 🔒
 n_B->>n_BOV: F05 · guardar el valor original 🔒
 n_B->>n_KEY: F07 · usar la clave de la bóveda 🔒
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_C: 2. El consumidor trabaja con el token
 n_B->>n_C: F02 · entrega del token
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Destokenizar exige permiso
 n_C->>n_PER: F06 · solicitar destokenización 🔒
 n_B->>n_DST: F09 · entregar el valor original 🔒
 n_B-->>n_L: F04 · decisión y correlación
 end
 rect rgb(245,243,255)
 Note over n_B,n_ADN: 4. Se administran los permisos
 n_ADN->>n_B: F08 · asignar el permiso de destokenización 🔒
 end
```
<!-- /atlas:secuencia -->

## El recorrido de un valor tokenizado y recuperado

La aplicación originadora envía el valor por un canal cifrado con su identidad (F01). El servicio la autentica, busca si ya existe un token para ese valor y propósito o asigna uno al azar, y guarda la asociación cifrada en la bóveda (F05) con una clave que vive en otro sistema (F07). La aplicación recibe solo el token (F03) y el consumidor lo usa para su propósito sin ver el valor (F02).

Para recuperar el original, un solicitante con el permiso de destokenización pide el valor con una finalidad (F06). El servicio comprueba el rol, la finalidad y el tope de la identidad, y entrega el valor solo a un destino aprobado (F09). Cada decisión deja un evento con nueve campos y una referencia opaca del token, sin el valor ni credenciales (F04). Un administrador de permisos, que no puede destokenizar, asigna y retira los permisos (F08).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Tokenizar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Alcance del token por propósito"]:::ctl
  c1_2["Identidad autenticada del solicitante"]:::ctl
  c1_3["Canal cifrado y autenticado"]:::ctl
  c1_4["Token no derivable del valor"]:::ctl
  c1_5["Token distinguible del valor"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3 ~~~ c1_4 ~~~ c1_5
 end
 subgraph S2["2 · Proteger la bóveda"]
  direction TB
  sp2[" "]:::sep
  c2_1["Acceso a la bóveda restringido"]:::ctl
  c2_2["Clave de la bóveda separada"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Separar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Rol de destokenización separado"]:::ctl
  c3_2["Permiso de destokenización por finalidad"]:::ctl
  c3_3["Límite de destokenizaciones por identidad"]:::ctl
  c3_4["Valor original solo a destinos aprobados"]:::ctl
  c3_5["Administración separada de la destokenización"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3 ~~~ c3_4 ~~~ c3_5
 end
 subgraph S4["4 · Registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Datos excluidos del registro"]:::ctl
  c4_2["Campos del evento de destokenización"]:::ctl
  c4_3["Respuesta mínima al origen"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c1_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c1_5 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c3_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c3_5 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v13" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un consumidor destokeniza sin permiso"]:::amen
  g1_2["Un token se usa para otro propósito"]:::amen
  g1_3["La asociación valor y token queda accesible"]:::amen
  g1_4["El registro guarda credenciales o tokens"]:::amen
  g1_5["El token revela el valor original"]:::amen
  g1_6["Un permiso dado para una finalidad se usa para otra"]:::amen
  g1_7["Una identidad destokeniza en masa"]:::amen
  g1_8["Quien administra permisos se da el de destokenizar"]:::amen
  g1_9["Otra aplicación se hace pasar por el originador"]:::amen
  g1_10["La clave de la bóveda queda junto a ella"]:::amen
  g1_11["El valor sensible viaja por un canal sin protección"]:::amen
  g1_12["El valor original sale hacia un destino no aprobado"]:::amen
  g1_13["La respuesta revela por qué falló la validación"]:::amen
  g1_14["No se puede demostrar qué decisión se tomó"]:::amen
  g1_15["Un valor original se confunde con un token"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14 ~~~ g1_15
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; las hojas de OWASP y el suplemento PCI de tokenización con su texto, este último sin marcarse como verificado)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · PT-2"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · PT-3"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · SC-28"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · AU-6"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · IA-9"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · SC-12"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · SC-8"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · AC-4"]:::fund
  g2_14["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_15 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v15" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Tokenizar** — _¿Qué valor y para qué?_<br>Si falla: valores en claro por todas partes.
- **2 · Proteger la bóveda** — _¿Quién llega a la asociación?_<br>Si falla: bóveda como punto único.
- **3 · Separar** — _¿Quién recupera el original?_<br>Si falla: destokenización libre.
- **4 · Registrar** — _¿Quién recuperó qué?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Tokenizar | Alcance del token por propósito | [Validacion.md#v02](Validacion.md#v02) |
|  | Identidad autenticada del solicitante | [Validacion.md#v09](Validacion.md#v09) |
|  | Canal cifrado y autenticado | [Validacion.md#v11](Validacion.md#v11) |
|  | Token no derivable del valor | [Validacion.md#v05](Validacion.md#v05) |
|  | Token distinguible del valor | [Validacion.md#v15](Validacion.md#v15) |
| 2 · Proteger la bóveda | Acceso a la bóveda restringido | [Validacion.md#v03](Validacion.md#v03) |
|  | Clave de la bóveda separada | [Validacion.md#v10](Validacion.md#v10) |
| 3 · Separar | Rol de destokenización separado | [Validacion.md#v01](Validacion.md#v01) |
|  | Permiso de destokenización por finalidad | [Validacion.md#v06](Validacion.md#v06) |
|  | Límite de destokenizaciones por identidad | [Validacion.md#v07](Validacion.md#v07) |
|  | Valor original solo a destinos aprobados | [Validacion.md#v12](Validacion.md#v12) |
|  | Administración separada de la destokenización | [Validacion.md#v08](Validacion.md#v08) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
|  | Campos del evento de destokenización | [Validacion.md#v14](Validacion.md#v14) |
|  | Respuesta mínima al origen | [Validacion.md#v13](Validacion.md#v13) |

**Riesgos cubiertos:** [Un consumidor destokeniza sin permiso](Validacion.md#v01) · [Un token se usa para otro propósito](Validacion.md#v02) · [La asociación valor y token queda accesible](Validacion.md#v03) · [El registro guarda credenciales o tokens](Validacion.md#v04) · [El token revela el valor original](Validacion.md#v05) · [Un permiso dado para una finalidad se usa para otra](Validacion.md#v06) · [Una identidad destokeniza en masa](Validacion.md#v07) · [Quien administra permisos se da el de destokenizar](Validacion.md#v08) · [Otra aplicación se hace pasar por el originador](Validacion.md#v09) · [La clave de la bóveda queda junto a ella](Validacion.md#v10) · [El valor sensible viaja por un canal sin protección](Validacion.md#v11) · [El valor original sale hacia un destino no aprobado](Validacion.md#v12) · [La respuesta revela por qué falló la validación](Validacion.md#v13) · [No se puede demostrar qué decisión se tomó](Validacion.md#v14) · [Un valor original se confunde con un token](Validacion.md#v15)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; las hojas de OWASP y el suplemento PCI de tokenización con su texto, este último sin marcarse como verificado):** [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PT-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PT-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-28](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | S · Suplantación | Otra aplicación se hace pasar por el originador y obtiene tokens de valores ajenos | El servicio autentica a quien llama antes de tokenizar | Identidad autenticada del solicitante | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F01 | I · Divulgación de información | El valor sensible viaja por un canal sin protección y se intercepta | Solo se acepta el valor por un canal cifrado y autenticado | Canal cifrado y autenticado | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F05 | I · Divulgación de información | La asociación valor y token queda accesible | Acceso a la bóveda solo para el servicio, con cifrado y registro | Acceso a la bóveda restringido | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F07 | I · Divulgación de información | La clave de la bóveda queda junto a ella y quien lee la bóveda descifra todas las asociaciones | Guardar la clave en otro sistema, separada de la bóveda | Clave de la bóveda separada | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Un token se usa para otro propósito | Token válido solo para el propósito con el que se emitió | Alcance del token por propósito | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F02 | I · Divulgación de información | El token revela el valor original | Token sin relación derivable con el valor: se asigna al azar y se guarda en la bóveda | Token no derivable del valor | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F02 | I · Divulgación de información | Un valor original se confunde con un token y circula sin protección | Los tokens se distinguen de los valores originales con un mecanismo comprobable | Token distinguible del valor | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F06 | E · Elevación de privilegios | Un consumidor destokeniza sin permiso | Rol de destokenización distinto del de tokenizar y consumir | Rol de destokenización separado | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F06 | E · Elevación de privilegios | Un permiso dado para una finalidad se usa para otra | El permiso lleva la finalidad y el servicio la comprueba en cada solicitud | Permiso de destokenización por finalidad | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F06 | I · Divulgación de información | Una identidad con permiso destokeniza en masa y se lleva el catálogo de valores | Tope de destokenizaciones por identidad y por hora, con alerta | Límite de destokenizaciones por identidad | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F09 | I · Divulgación de información | El valor original sale hacia un destino que no está aprobado | Entrega solo a destinos aprobados | Valor original solo a destinos aprobados | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F08 | E · Elevación de privilegios | Quien administra los permisos se asigna el de destokenizar | Roles separados: quien administra permisos no destokeniza | Administración separada de la destokenización | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al origen | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión, con la operación, la finalidad y una referencia opaca del token | Campos del evento de destokenización | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales, tokens de acceso y valores sensibles | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Etiquetas STRIDE.** En F01 el servicio que se hace pasar por el originador es suplantación y el valor por un canal sin protección es divulgación. La de F05 es divulgación (la bóveda legible) y la de F07 también (clave junto a la bóveda). En F02 el token usado para otro propósito es elevación de privilegios, y el token que revela el valor y el valor confundido con un token son divulgación. En F06 el consumidor sin permiso y el permiso usado para otra finalidad son elevación de privilegios, y la destokenización en masa es divulgación (el daño es llevarse el catálogo). La de F09 es divulgación (destino no aprobado). La de F08 es elevación de privilegios (el administrador se da el permiso). La de F03 es divulgación (el motivo del rechazo), la de F04 sobre la decisión es repudio y la de credenciales es divulgación.

**Filas reasignadas y nuevas.** La fila de «La asociación valor y token queda accesible» estaba en F01 y pasó a F05, que es el flujo que guarda en la bóveda; su caso (V03) no cambia. La de «Un consumidor destokeniza sin permiso» estaba en F01 y pasó a F06, que es la solicitud de destokenización; su caso (V01) no cambia. La de «El token revela el valor original» citaba «Alcance del token por propósito» (V02), que no la prueba: ahora cita «Token no derivable del valor» (V05). La de F03 citaba «Datos excluidos del registro» (V04) para una respuesta con detalle y la de F04 sobre la decisión citaba lo mismo para la falta de evidencia: ahora citan «Respuesta mínima al origen» (V13) y «Campos del evento de destokenización» (V14). Se conservan la de F02 sobre el propósito (V02) y la de F04 sobre credenciales (V04). Son nuevas las demás filas y los flujos F07, F08 y F09, con los nodos de la clave, del solicitante autorizado y del administrador de permisos; el registro (L) pasó a una zona propia («Registro») y ningún ID cambia.

### Flujos sin análisis STRIDE

Ninguno: todos los flujos cruzan un límite de confianza o tocan identidad, secretos, claves o datos sensibles, y tienen filas STRIDE (ADR-003 y ADR-010).

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Aplicación originadora → Servicio de tokenización | API autenticada | value, context, request_id | 🔒 confidencial | El servicio autentica a quien llama y exige un canal cifrado; la bóveda verifica identidad, propósito y alcance, y cifra la asociación bajo una clave controlada. |
| F05 | Servicio de tokenización → Bóveda de valores originales | Almacenamiento seguro | valor cifrado, token | 🔒 confidencial | La bóveda está aislada y cifrada; solo el servicio la lee. |
| F07 | Servicio de tokenización → Clave de la bóveda | Operación de clave | key_ref, operación | 🔒 confidencial | La clave de la bóveda se guarda fuera de ella y el servicio la usa sin exportarla. |
| F02 | Servicio de tokenización → Consumidor de token | Respuesta de token | token, context, reversible | 🔒 interno | El consumidor solo recibe el token; destokenizar requiere otra autorización. |
| F06 | Consumidor de token → Permiso de destokenización | Solicitud de destokenización | token, finalidad | 🔒 confidencial | Solo roles con permiso y finalidad; el número de solicitudes por identidad tiene un tope. |
| F09 | Servicio de tokenización → Solicitante autorizado | Respuesta de destokenización | valor original, finalidad, destino | 🔒 confidencial | El valor original solo se entrega a un destino aprobado y por un canal cifrado. |
| F08 | Administrador de permisos → Servicio de tokenización | Consola o API de administración de permisos | objetivo, finalidad, approver_ref | 🔒 interno | Quien asigna permisos no puede recibirlos para sí; cada asignación queda en el registro. |
| F03 | Servicio de tokenización → Aplicación originadora | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Servicio de tokenización → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, operation, purpose_ref, token_ref | 🔒 interno | El registro valida identidad, integridad y minimización; no recibe valores originales. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"value": "<redacted>", "context": "reportes", "request_id": "R-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Rol de destokenización separado | `separado` | Servicio de tokenización | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: definir autorizaciones de acceso que respalden la separación de funciones; la guía incluye repartir funciones entre personas o roles distintos. Cobertura parcial: no menciona la destokenización (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el mínimo privilegio, con solo los accesos autorizados que sean necesarios para las tareas asignadas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [PCI SSC, PCI DSS Tokenization Guidelines (Information Supplement, agosto de 2011)](https://listings.pcisecuritystandards.org/documents/Tokenization_Guidelines_Info_Supplement.pdf) · apartado 2.1.2: recuperar el valor original a cambio de un token debería quedar restringido a personas, aplicaciones o sistemas expresamente autorizados; el apartado 2.2 añade que, para reducir la presencia del dato en un entorno, el comerciante no necesitaría ni tendría la capacidad de recuperar el valor una vez generado el token (lectura propia del PDF el 2026-12-26; norma de pago, no se marca como verificada; fuente no registrada: listings.pcisecuritystandards.org no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V01 |
| Alcance del token por propósito | `por propósito` | Servicio de tokenización | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PT-3: restringir el tratamiento de la información personal a lo compatible con los propósitos identificados. Cobertura parcial: trata del tratamiento de información personal, no de la validez de un token (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PT-2: restringir el tratamiento de la información personal a lo autorizado. Cobertura parcial: no menciona tokens (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V02 |
| Acceso a la bóveda restringido | `restringido` | Servicio de tokenización | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-28: proteger la confidencialidad y la integridad de la información en reposo; la guía incluye bases de datos como componentes. Cobertura parcial: no dice quién puede leer una bóveda (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales, tokens de acceso y valores sensibles` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría: qué ocurrió, cuándo, dónde, fuente, resultado e identidad asociada; la guía pide considerar que el registro puede revelar información de personas. Cobertura parcial: dice qué contiene un registro y no qué excluir (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · los tokens de acceso, los valores de identificación de sesión, las contraseñas y los datos personales sensibles no se registran directamente: se eliminan, enmascaran, sanean, resumen o cifran (contrastada con el texto de la hoja, leída el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Token no derivable del valor | `aleatorio, guardado en la bóveda` | Servicio de tokenización | [PCI SSC, PCI DSS Tokenization Guidelines (Information Supplement, agosto de 2011)](https://listings.pcisecuritystandards.org/documents/Tokenization_Guidelines_Info_Supplement.pdf) · apartado 2.1.1: sea cual sea el método de generación, recuperar el valor original no debe ser computacionalmente factible conociendo solo el token o varios tokens, y, como recomendación, el acceso a varios pares token y valor no debería permitir predecir otros valores; entre las formas de generación figura asignar un índice, un número de secuencia o un número aleatorio no derivado matemáticamente del valor. Un token generado con una función de resumen es fácil de reconstruir si el atacante tiene también la versión truncada del valor (lectura propia del PDF el 2026-12-26; norma de pago, no se marca como verificada; fuente no registrada: listings.pcisecuritystandards.org no figura en sources.json); [OWASP Cryptographic Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html) · los valores que deben ser impredecibles (claves, IV, identificadores de sesión y tokens de restablecimiento) se generan con un generador de números pseudoaleatorios criptográficamente seguro. Cobertura parcial: no trata de tokens que sustituyen datos (contrastada con el texto de la hoja, leída el 2026-12-26) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Permiso de destokenización por finalidad | `finalidad obligatoria` | Servicio de tokenización | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PT-3: restringir el tratamiento de la información personal a lo compatible con los propósitos identificados. Cobertura parcial: trata del tratamiento y no de permisos por solicitud (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico. Cobertura parcial: no menciona finalidades (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Límite de destokenizaciones por identidad | `20 por hora (laboratorio)` | Servicio de tokenización | [PCI SSC, PCI DSS Tokenization Guidelines (Information Supplement, agosto de 2011)](https://listings.pcisecuritystandards.org/documents/Tokenization_Guidelines_Info_Supplement.pdf) · apartado 2.3.3: el monitoreo debería ser suficiente para detectar y alertar sobre solicitudes de token a valor o de valor a token anómalas, y algunos sistemas pueden limitar o rechazar peticiones anormales para reducir la exposición. Cobertura parcial: no fija un número (lectura propia del PDF el 2026-12-26; norma de pago, no se marca como verificada; fuente no registrada: listings.pcisecuritystandards.org no figura en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-6: revisar y analizar los registros de auditoría para detectar actividad inadecuada o inusual y reportar los hallazgos. Cobertura parcial: trata de revisión, no de un tope (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Administración separada de la destokenización | `roles separados` | Servicio de tokenización | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: la guía dice que la separación de funciones reduce el riesgo de actividad maliciosa sin colusión. Cobertura parcial: no menciona permisos de destokenización (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Identidad autenticada del solicitante | `autenticada y autorizada` | Servicio de tokenización | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-9: identificar y autenticar de forma única a los servicios y aplicaciones antes de establecer comunicaciones con ellos; la guía incluye aplicaciones que consultan bases de datos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) · negar por defecto y validar el permiso en cada petición, venga de donde venga (contrastada con el texto de la hoja, leída el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Clave de la bóveda separada | `separada de la bóveda` | Servicio de tokenización | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-12: establecer y gestionar las claves según los requisitos de la organización. Cobertura parcial: no dice dónde se guarda la clave de una bóveda (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Cryptographic Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html) · las claves de cifrado se guardan, si es posible, en un lugar distinto del de los datos cifrados, y la clave que cifra a otra clave (KEK) se guarda separada de la clave de datos y es al menos tan fuerte como ella (contrastada con el texto de la hoja, leída el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Canal cifrado y autenticado | `cifrado y autenticado` | Servicio de tokenización | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-8: proteger la confidencialidad y la integridad de la información transmitida; la guía dice que la protección lógica se logra con cifrado. Cobertura parcial: no nombra un protocolo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
| Valor original solo a destinos aprobados | `solo destinos aprobados` | Servicio de tokenización | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-4: hacer cumplir las autorizaciones aprobadas para controlar el flujo de información dentro del sistema y entre sistemas conectados; la guía lo distingue de quién accede a la información. Cobertura parcial: no habla de tokenización (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
| Respuesta mínima al origen | `solo el código de motivo` | Servicio de tokenización | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para corregir sin revelar información explotable, y mostrarlos solo a quien defina la organización. Cobertura parcial: trata de errores de sistemas y no de respuestas de un servicio de tokenización (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
| Campos del evento de destokenización | `nueve campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: el registro establece qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados. Cobertura parcial: no fija nueve campos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría con el contenido definido en AU-3 para los tipos de evento definidos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V14 |
| Token distinguible del valor | `distinguible` | Servicio de tokenización | [PCI SSC, PCI DSS Tokenization Guidelines (Information Supplement, agosto de 2011)](https://listings.pcisecuritystandards.org/documents/Tokenization_Guidelines_Info_Supplement.pdf) · apartado 2.3.4: la solución debería incluir un mecanismo para distinguir los tokens de los valores reales, porque sin él se puede no notar que la tokenización no funciona, o confundir un valor con un token y dejarlo sin protección; algunos tokens imitan el formato del original y pueden requerir una herramienta para verificarlos (lectura propia del PDF el 2026-12-26; norma de pago, no se marca como verificada; fuente no registrada: listings.pcisecuritystandards.org no figura en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V15 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-26; la página de csrc.nist.gov de SP 800-53 no se leyó. De OWASP se leyeron las hojas Authorization, Cryptographic Storage y Logging en cheatsheetseries.owasp.org (host registrado). Del suplemento «PCI DSS Tokenization Guidelines» (PCI Security Standards Council, versión 2.0, agosto de 2011, 23 páginas) se leyó el PDF completo en listings.pcisecuritystandards.org, que es público; ese host no figura en `sources.json` y cada cláusula lo declara. Por ser una norma del sector de pagos, el patrón no marca esas citas como verificadas ni afirma conformidad con PCI DSS: el suplemento es informativo y dice que no reemplaza ni modifica los requisitos de PCI DSS, de los que no se leyó ninguno. Se leyó la tarjeta local de OSA SP-026 (PCI Full Environment), que no es un patrón equivalente. Las citas dicen qué texto se leyó y qué no cubre.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Rol de destokenización separado | **Hipótesis.** El suplemento PCI pide restringir la recuperación a autorizados (2.1.2) y, como nota condicional, que para minimizar la presencia del dato el comerciante no necesitaría ni tendría la capacidad de recuperar el valor (2.2); AC-5 y AC-6 son generales y no mencionan la destokenización. Esa fuente no está registrada |
| Alcance del token por propósito | **Hipótesis.** PT-3 y PT-2 restringen el tratamiento de información personal a lo autorizado y compatible con los propósitos; ninguna dice que un token valga solo para un propósito. Es una regla del patrón |
| Acceso a la bóveda restringido | SC-28 y AC-3 piden proteger la información en reposo y hacer cumplir autorizaciones. **Parcial:** ninguna dice quién puede leer una bóveda; que sea solo el servicio es la forma del patrón |
| Datos excluidos del registro | **Parcial.** La hoja de registros de OWASP nombra los tokens de acceso, los identificadores de sesión, las contraseñas y los datos personales sensibles; AU-3 dice qué debe contener un registro y no qué excluir. Depende de una fuente cuyo uso es una decisión abierta (ADR-009) |
| Token no derivable del valor | **Hipótesis.** Solo el suplemento PCI 2.1.1 lo dice (la recuperación no debe ser factible conociendo solo el token, y una función de resumen es fácil de reconstruir); OWASP apoya el generador aleatorio seguro, no el caso de los tokens. Esa fuente no está registrada |
| Permiso de destokenización por finalidad | **Hipótesis.** PT-3 trata de propósitos de tratamiento de información personal y AC-3 de hacer cumplir autorizaciones; que cada solicitud lleve una finalidad que el permiso incluya es diseño del patrón |
| Límite de destokenizaciones por identidad | **Hipótesis (valor).** PCI 2.3.3 dice que se vigilen las peticiones anómalas y que algunos sistemas las limitan o rechazan, y AU-6 pide revisar registros; ninguna fija un número. Los 20 por hora y el tope de 100 de las pruebas son del laboratorio |
| Administración separada de la destokenización | **Hipótesis.** La guía de AC-5 habla de reducir el riesgo de actividad maliciosa sin colusión; ninguna fuente leída dice que quien asigna permisos de destokenización no pueda recibirlos |
| Identidad autenticada del solicitante | AC-3, IA-9 y OWASP piden autorizar en cada petición y autenticar a los servicios. **Parcial:** cómo se autentican las aplicaciones reales queda fuera del patrón (dominio 04) |
| Clave de la bóveda separada | **Parcial.** OWASP pide guardar las claves separadas de los datos cifrados y la KEK separada de la DEK; SC-12 no dice dónde se guarda la clave de una bóveda. Depende de una fuente cuyo uso es una decisión abierta (ADR-009) |
| Canal cifrado y autenticado | SC-8 pide proteger la información transmitida y su guía admite el cifrado como medio. **Parcial:** ninguna nombra un protocolo |
| Valor original solo a destinos aprobados | AC-4 trata del control del flujo de información entre sistemas. **Parcial:** la lista de destinos aprobados es del patrón |
| Respuesta mínima al origen | **Hipótesis.** SI-11 pide mensajes de error sin información explotable; no trata de respuestas de un servicio de tokenización |
| Campos del evento de destokenización | **Hipótesis (valor).** AU-3 y AU-12 dicen qué debe contener un registro y que se genere; los nueve campos y la referencia opaca del token son criterio del patrón |
| Token distinguible del valor | **Hipótesis.** Solo el suplemento PCI 2.3.4 lo dice (un mecanismo para distinguir tokens de valores reales y una herramienta si el token imita el formato). Esa fuente no está registrada |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Rol de destokenización separado | `separado` | destokenizar requiere un permiso distinto del de tokenizar y consumir | Quien usa el token puede recuperar el original. | Más roles que mantener. | V01 |
| Alcance del token por propósito | `por propósito` | un token solo vale para el propósito para el que se emitió | Un token se reutiliza en contextos no previstos. | Tokens por propósito multiplican las asociaciones. | V02 |
| Acceso a la bóveda restringido | `restringido` | la bóveda de asociaciones es accesible solo para el servicio, con cifrado y registro | La bóveda se convierte en el mayor objetivo. | Una bóveda muy aislada complica la operación. | V03 |
| Datos excluidos del registro | `credenciales, tokens de acceso y valores sensibles` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens de acceso, valores originales ni contenido sensible | El registro se convierte en otra fuente de secretos y de valores originales. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Token no derivable del valor | `aleatorio, guardado en la bóveda` | el token se asigna al azar, no se calcula a partir del valor, y el mismo valor y propósito recuperan el mismo token | Un token derivado permite a quien tenga un valor candidato comprobar si existe y reconstruir los demás. | Un token solo aleatorio exige la bóveda para cada consulta y no sirve sin ella. | V05 |
| Permiso de destokenización por finalidad | `finalidad obligatoria` | cada solicitud de destokenización lleva una finalidad y solo se acepta si el permiso incluye esa finalidad | Un permiso amplio sirve para recuperar valores con cualquier fin. | Muchas finalidades multiplican los permisos que mantener. | V06 |
| Límite de destokenizaciones por identidad | `20 por hora (laboratorio)` | un tope de destokenizaciones por identidad y por hora, con alerta al superarlo | Una identidad con permiso exfiltra todo el catálogo sin que nada lo frene. | Un tope bajo rechaza procesos legítimos por lote. | V07 |
| Administración separada de la destokenización | `roles separados` | quien asigna los permisos de destokenización no puede recibirlos | Un administrador se da el permiso y recupera valores sin que nadie más intervenga. | Separar roles retrasa una asignación urgente si falta quien administre. | V08 |
| Identidad autenticada del solicitante | `autenticada y autorizada` | quien pide tokenizar o destokenizar se autentica y está autorizado para esa operación | Una aplicación ajena tokeniza o destokeniza como si fuera la autorizada. | La autenticación de cada aplicación suma credenciales que rotar. | V09 |
| Clave de la bóveda separada | `separada de la bóveda` | la clave que cifra la bóveda se guarda fuera de ella y quien lee la bóveda no obtiene la clave | Quien copia la bóveda descifra todas las asociaciones. | Una clave aparte exige otro sistema que operar y respaldar. | V10 |
| Canal cifrado y autenticado | `cifrado y autenticado` | el valor y la respuesta viajan solo por un canal cifrado y autenticado | Un atacante en la red lee valores originales y tokens. | Cifrar cada salto añade certificados que gestionar. | V11 |
| Valor original solo a destinos aprobados | `solo destinos aprobados` | el valor original solo se entrega a destinos de una lista aprobada | El valor recuperado llega a un sistema que no debía tenerlo. | Una lista cerrada de destinos exige actualizarla con cada sistema nuevo. | V12 |
| Respuesta mínima al origen | `solo el código de motivo` | el origen recibe el identificador, la decisión y un código de motivo; el detalle queda solo en el registro | La respuesta indica si falló la identidad, el propósito o la finalidad y ayuda a probar combinaciones. | Un mensaje demasiado genérico dificulta corregir una llamada; se compensa con un código de motivo documentado. | V13 |
| Campos del evento de destokenización | `nueve campos` | cada decisión deja un evento con marca de tiempo, correlación, sujeto, decisión, motivo, versión de política, operación, finalidad y referencia opaca del token | Sin esos campos no se puede reconstruir quién destokenizó qué ni para qué. | Más campos exigen más cuidado para no registrar valores sensibles. | V14 |
| Token distinguible del valor | `distinguible` | el servicio puede decir si un valor es un token y los tokens llevan un rasgo que los distingue de los valores originales | Valores originales circulan por sistemas que creen tener solo tokens. | Un token con rasgo visible revela que el dato está tokenizado; los formatos que imitan el original piden herramienta de verificación. | V15 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Servicio de tokenización | [Parámetros del componente](config.yaml) | [Rol de destokenización separado](Validacion.md#v01)<br>[Alcance del token por propósito](Validacion.md#v02)<br>[Acceso a la bóveda restringido](Validacion.md#v03)<br>[Token no derivable del valor](Validacion.md#v05)<br>[Permiso de destokenización por finalidad](Validacion.md#v06)<br>[Límite de destokenizaciones por identidad](Validacion.md#v07)<br>[Administración separada de la destokenización](Validacion.md#v08)<br>[Identidad autenticada del solicitante](Validacion.md#v09)<br>[Clave de la bóveda separada](Validacion.md#v10)<br>[Canal cifrado y autenticado](Validacion.md#v11)<br>[Valor original solo a destinos aprobados](Validacion.md#v12)<br>[Respuesta mínima al origen](Validacion.md#v13)<br>[Token distinguible del valor](Validacion.md#v15) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del evento de destokenización](Validacion.md#v14) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_tokenizacion_simulado.py`](pruebas/test_tokenizacion_simulado.py) | Criterio de V01 a V15 contra un servicio de tokenización simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), con la bóveda en memoria, y contra variantes defectuosas de `config.yaml`. Los valores son sintéticos y las credenciales y claves son efímeras, generadas al ejecutar y nunca guardadas; el «cifrado» es un modelo con HMAC de la biblioteca estándar, no cifrado real. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1
```

## Operación y escenarios de fallo

- Servicio no disponible: los consumidores operan con tokens; no se recurre al valor en claro.
- Bóveda comprometida: sin la clave, que vive aparte, las asociaciones siguen cifradas; se rota la clave, se revisan las asociaciones y se avisa a los dueños de los datos.
- Destokenización masiva: el tope por identidad la frena y la alerta lleva a revisión; el tope alto de un proceso por lote se acuerda de antemano.
- Clave de la bóveda perdida: los valores originales son irrecuperables; el respaldo y la rotación de esa clave no los cubre este patrón.
- Identidad con permiso comprometida: se revoca el permiso (F08); lo que ya recuperó queda en el registro con su finalidad.
- Aplicación originadora comprometida: puede tokenizar valores propios y no recuperar nada sin el permiso aparte.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; las hojas de OWASP con su texto; el suplemento de tokenización de PCI SSC se leyó completo en un host que no figura en `sources.json` y no se marca como verificado. OSA se leyó en una tarjeta local y no tiene un patrón equivalente. OWASP API Security no aplica a este patrón, que no es una API.
- **Pagos:** el patrón no afirma conformidad con PCI DSS ni reducción de su alcance. El suplemento informativo dice que el alcance depende de cada implementación y que un sistema desde el que se pueda recuperar el valor sigue dentro del alcance; los tokens que valen como medio de pago exigen consultar al adquirente. Ninguna norma de pago se contrastó.
- **Uso del OWASP Cheat Sheet Series como fuente:** decisión abierta del programa ([ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md)). Lo usan, como apoyo principal, «Datos excluidos del registro» y «Clave de la bóveda separada»; sin su aprobación quedan apoyados solo en AU-3 y SC-12, que cubren el objetivo de forma parcial. Los demás parámetros combinan una fuente NIST con la hoja o el suplemento y no dependen de la hoja para el valor.
- **Fuente no registrada:** cuatro parámetros citan el suplemento PCI, que está en un host fuera de `sources.json`, y los cuatro quedan «hipotesis» (rol de destokenización separado, token no derivable, tope de destokenizaciones y token distinguible). Los apartados 2.1.3, 2.1.4, 2.2, 2.3.2 y 2.3.5 también se leyeron y orientaron el diseño de los demás parámetros, pero esos parámetros ya tienen apoyo en NIST u OWASP y no los citan, para no depender de una fuente no registrada.
- **Valores:** el tope de 20 destokenizaciones por hora (tope de las pruebas 100) y el resto de `config.yaml` son hipótesis de laboratorio. Los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real. El simulador es un modelo: comprueba que `config.yaml` active las reglas del patrón, no que un servicio real las cumpla. El canal se modela con un indicador y no verifica TLS.
- **Tokens y registro:** en `audit.exclude`, «tokens» son los tokens de acceso y de sesión; el evento guarda una referencia opaca del token de datos y nunca el token ni el valor.
- **Dependencias:** otros patrones de la capacidad, la gestión de claves (otro patrón del dominio 08: rotación y respaldo de la clave de la bóveda), la identidad de las aplicaciones (dominio 04) y el registro de auditoría de la plataforma (dominio 10) se registran y no se tocan.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Identificar los valores a tokenizar y sus propósitos.
2. Definir los roles de destokenización y las finalidades, y separar a quien administra los permisos.
3. Guardar la bóveda aparte de su clave y limitar su lectura al servicio.
4. Fijar el tope de destokenizaciones y la lista de destinos aprobados.
5. Exigir autenticación y canal cifrado a toda aplicación que pida tokenizar o destokenizar.
6. Revisar registros y respuestas por valores, credenciales y tokens de acceso.
7. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-5, AC-6, PT-2, PT-3, SC-28, AC-3, AU-3, AU-12, AU-6, IA-9, SC-12, SC-8, AC-4 y SI-11. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-26; la página de csrc.nist.gov no se leyó.
- [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html), [OWASP Cryptographic Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html) y [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): se leyeron los textos completos el 2026-12-26 (host registrado). OWASP no tiene una hoja de tokenización.
- [PCI SSC, PCI DSS Tokenization Guidelines](https://listings.pcisecuritystandards.org/documents/Tokenization_Guidelines_Info_Supplement.pdf) (suplemento informativo, versión 2.0, agosto de 2011): se leyó el PDF completo (host no registrado en `sources.json`): los apartados 2.1.1 a 2.1.4 (generación de tokens, asociación, bóveda y claves), 2.2 (operaciones de tokenización y destokenización), 2.3.1 a 2.3.5 (segmentación, autenticación, monitoreo, distinguibilidad y características de un sistema conforme), 4.1 y 4.2. Los parámetros citan 2.1.1, 2.1.2, 2.2, 2.3.3 y 2.3.4. El documento es un suplemento, no la norma; no se marca como verificado.
- [OSA SP-026 PCI Full Environment](../../../../osa/patterns/sp-026.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-026/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta local. No hay un patrón de OSA equivalente a este. SP-026 cubre un entorno completo de datos de titular de tarjeta y dice que no se use cuando se planea reducir el alcance con tokenización; su amenaza T-PC-001 (robo de datos de titular en reposo; SC-13, SC-12, AC-06, MP-06) coincide con el objetivo de la bóveda y de su clave. No trae PT-3, AC-4 ni IA-9 asociados a una amenaza de tokenización.
- Los demás valores (20 destokenizaciones por hora y los nueve campos del evento) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
