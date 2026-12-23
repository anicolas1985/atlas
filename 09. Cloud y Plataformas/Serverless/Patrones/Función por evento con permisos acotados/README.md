# Función por evento con permisos acotados

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Una función se activa por eventos de orígenes verificados, valida lo que recibe, es idempotente, tiene límites de consumo y de gasto y usa permisos mínimos con una credencial corta sobre sus recursos; no prescribe un proveedor de nube concreto.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-23, citas de OWASP (API4, hoja de registro y hoja de gestión de secretos) leídas en sus sitios y de NIST SP 800-53 (catálogo OSCAL 5.2.0) contrastadas por un agente (ola 4, tanda 1); sin revisión humana ni revisión independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Origen del evento, validación de esquema, idempotencia, límites de tiempo y concurrencia, y permisos mínimos |
| Cobertura de la ola 4 | Además del alcance: esquema y tamaño del evento, autenticación del productor, operaciones permitidas por origen, límite de gasto, reintentos con tope y cola de fallidos protegida, respuesta genérica al origen, credencial del rol de vigencia corta y quién cambia roles, límites y orígenes |
| Fuera de alcance | Seguridad del código de la función y de la plataforma, el emisor de las credenciales y la identidad de las funciones (04), la clasificación y protección de los datos que procesa (08) y el bus de eventos o el proveedor concretos |

## Aplicabilidad

**Úsalo cuando:** las funciones se activan por eventos de varios orígenes y usan un rol con permisos amplios.

**No lo uses (o adáptalo) cuando:** no se usa cómputo por evento.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Una función que procesa pedidos recibe un evento duplicado y cobra dos veces. Otra acepta eventos de cualquier fuente que pueda publicar en el bus, y un atacante con acceso a otra aplicación le envía órdenes falsas. Su rol, además, puede leer toda la base de datos.

**La idea.** El disparador comprueba el origen del evento; la función valida el esquema, deduplica por identificador y comprueba el permiso de la operación. Sus límites de tiempo y concurrencia acotan el daño, y su rol solo permite la acción sobre el recurso necesario.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El evento llega al disparador**

El productor envía un evento; el disparador verifica origen y esquema.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph PRO["Productor de eventos<br/>&nbsp;"]
  A["👤 Productor de eventos<br/>emite eventos"]
 end
 subgraph FUN["Disparador y función<br/>&nbsp;"]
  B["🛡 Disparador y función<br/>origen, esquema, idempotencia"]
 end
 A -->|"F01 · evento"| B
 B -->|"F03 · resultado"| A
 style PRO fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style FUN fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Productor de eventos → Disparador y función | Evento JSON por un bus autenticado | event_id, source, type, resource_id, action | 🔒 interno | El disparador comprueba el origen y su autenticación; la función valida esquema y tamaño, duplicados y que ese origen pueda pedir esa operación. |
| F03 | Disparador y función → Productor de eventos | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. La función corre con permisos acotados**

Con un rol propio limitado a lo necesario, credencial corta y tiempo y memoria acotados.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph FUN["Disparador y función<br/>&nbsp;"]
  B["🛡 Disparador y función<br/>origen, esquema, idempotencia"]
  ROL["🔐 Rol de ejecución<br/>mínimo privilegio"]
 end
 B -->|"F05 · asumir el rol de ejecución 🔒"| ROL
 style FUN fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Disparador y función → Rol de ejecución | Credencial corta | rol, vigencia | 🔒 confidencial | El rol solo permite lo necesario y la credencial caduca |

**3. El resultado llega al destino**

La función actúa sobre el destino; los eventos fallidos van a una cola para revisar.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph FUN["Disparador y función<br/>&nbsp;"]
  B["🛡 Disparador y función<br/>origen, esquema, idempotencia"]
  DLQ[("📥 Cola de fallidos")]
 end
 subgraph DES["Servicio de destino<br/>&nbsp;"]
  C[("⚙ Servicio de destino<br/>autoriza el rol de la función")]
  L[("🗄 Registro protegido")]
 end
 B -->|"F02 · llamada al destino 🔒"| C
 B -->|"F06 · eventos fallidos 🔒"| DLQ
 B -.->|"F04 · decisión y correlación"| L
 style FUN fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style DES fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Disparador y función → Servicio de destino | API autenticada con la identidad de la función | event_id, resource_id, action | 🔒 confidencial | El destino autoriza el rol de la función solo para el recurso permitido y registra el resultado. |
| F06 | Disparador y función → Cola de fallidos | Cola de reintentos | evento, error | 🔒 confidencial | Nada se pierde en silencio y los reintentos tienen tope |
| F04 | Disparador y función → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

**4. Administración: quién cambia los permisos**

La administración de plataforma cambia el rol, los límites y los orígenes; nadie más.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph FUN["Disparador y función<br/>&nbsp;"]
  B["🛡 Disparador y función<br/>origen, esquema, idempotencia"]
 end
 subgraph ADM["Plano de administración<br/>&nbsp;"]
  PLA(["🧑‍💻 Administrador de plataforma<br/>roles, límites y orígenes"])
 end
 PLA -->|"F07 · cambiar rol, límites y orígenes permitidos 🔒"| B
 style FUN fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style ADM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Administrador de plataforma → Disparador y función | Petición administrativa a la plataforma | identidad, acción, función, rol o límite | 🔒 identidad | Solo la administración de plataforma cambia el rol, los límites y los orígenes de una función; la función no modifica su propio rol. |

_Zonas: 🟥 Zona no confiable · 🟩 Aplicación · 🟦 Identidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F07 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Productor de eventos<br/>emite eventos
 participant n_B as 🛡 Disparador y función<br/>origen, esquema, idempotencia
 participant n_ROL as 🔐 Rol de ejecución<br/>mínimo privilegio
 participant n_DLQ as 📥 Cola de fallidos
 participant n_C as ⚙ Servicio de destino<br/>autoriza el rol de la función
 participant n_L as 🗄 Registro protegido
 actor n_PLA as 🧑‍💻 Administrador de plataforma<br/>roles, límites y orígenes
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. El evento llega al disparador
 n_A->>n_B: F01 · evento
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_ROL: 2. La función corre con permisos acotados
 n_B->>n_ROL: F05 · asumir el rol de ejecución 🔒
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. El resultado llega al destino
 n_B->>n_C: F02 · llamada al destino 🔒
 n_B->>n_DLQ: F06 · eventos fallidos 🔒
 n_B-->>n_L: F04 · decisión y correlación
 end
 rect rgb(245,243,255)
 Note over n_B,n_PLA: 4. Administración: quién cambia los permisos
 n_PLA->>n_B: F07 · cambiar rol, límites y orígenes permitidos 🔒
 end
```
<!-- /atlas:secuencia -->

## El recorrido de un evento

Un productor de la lista (`app-a`) publica un evento con su credencial en el bus (F01). El disparador comprueba el tamaño y el esquema cerrado, que el origen figure en la lista y que su credencial corresponda al origen declarado, y la función comprueba que `app-a` pueda pedir esa operación (solo `read-metadata`). Si el identificador ya se vio, no repite el efecto. Antes de ejecutar cuenta el gasto contra el tope de la cuenta (con una alerta cuando se alcanza), respeta el tiempo máximo y la concurrencia máxima, y asume su propio rol con una credencial que vence en minutos (F05). Con esa credencial llama al destino (F02), que autoriza el rol solo para el recurso de la función y no para el de otra. Si el destino falla, la función reintenta hasta el tope y deja el evento en la cola de fallidos (F06), que solo leen operaciones, está cifrada y borra lo antiguo. Al productor solo le llega la correlación, la decisión y un código genérico, pero no qué campo ni qué regla falló (F03). El registro guarda identificadores, decisión y código del motivo, sin credenciales, tokens ni contenido del evento (F04). Quien mantiene la función no puede ampliar su rol, subir sus límites ni agregar orígenes: eso lo hace la administración de plataforma, y la propia función tampoco puede modificar su rol (F07).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Verificar el origen"]
  direction TB
  sp1[" "]:::sep
  c1_1["Origen del evento verificado"]:::ctl
  c1_2["Permiso de la operación por origen"]:::ctl
  c1_3["Esquema y tamaño máximo del evento"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3
 end
 subgraph S2["2 · No repetir"]
  direction TB
  sp2[" "]:::sep
  c2_1["Idempotencia por identificador de evento"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Acotar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Límites de tiempo y concurrencia"]:::ctl
  c3_2["Límite de gasto y alerta de facturación"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Permisos"]
  direction TB
  sp4[" "]:::sep
  c4_1["Rol mínimo de la función"]:::ctl
  c4_2["Vigencia de la credencial del rol"]:::ctl
  c4_3["Cambios solo por la plataforma"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3
 end
 subgraph S5["5 · Fallar y registrar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Reintentos máximos y cola de fallidos"]:::ctl
  c5_2["Cola de fallidos protegida"]:::ctl
  c5_3["Respuesta genérica al origen"]:::ctl
  c5_4["Datos excluidos del registro"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c5_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v05" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Eventos de un origen no autorizado o suplantado"]:::amen
  g1_2["Eventos duplicados que repiten una operación"]:::amen
  g1_3["Eventos malformados o enormes"]:::amen
  g1_4["Un origen legítimo pide una operación que no le corresponde"]:::amen
  g1_5["La función con permisos amplios accede a todo"]:::amen
  g1_6["Una ráfaga agota los recursos o genera costos"]:::amen
  g1_7["Gasto sin tope"]:::amen
  g1_8["Eventos fallidos reintentados sin fin o perdidos"]:::amen
  g1_9["La cola de fallidos expone datos sensibles"]:::amen
  g1_10["La respuesta revela el motivo del rechazo"]:::amen
  g1_11["Credencial del rol de larga vigencia"]:::amen
  g1_12["La función o su mantenedor amplía su propio rol"]:::amen
  g1_13["El registro guarda credenciales o contenido del evento"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SI-10"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SC-5"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AC-6(1)"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · IA-9"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · SC-8"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · SC-28"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · IA-5"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · CM-5"]:::fund
  g2_13["OWASP API Security Top 10 2023 · API4"]:::fund
  g2_14["OWASP Logging Cheat Sheet"]:::fund
  g2_15["OWASP Secrets Management Cheat Sheet"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14 ~~~ g2_15
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_15 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Verificar el origen** — _¿Quién emitió el evento y qué puede pedir?_<br>Si falla: eventos falsos y operaciones ajenas.
- **2 · No repetir** — _¿Es un duplicado?_<br>Si falla: operaciones duplicadas.
- **3 · Acotar** — _¿Cuánto puede consumir y gastar?_<br>Si falla: agotamiento y costo.
- **4 · Permisos** — _¿Qué puede tocar y por cuánto tiempo?_<br>Si falla: poder excesivo.
- **5 · Fallar y registrar** — _¿Qué queda de lo que falla?_<br>Si falla: pérdidas, fugas y falta de rastro.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Verificar el origen | Origen del evento verificado | [Validacion.md#v04](Validacion.md#v04) |
|  | Permiso de la operación por origen | [Validacion.md#v07](Validacion.md#v07) |
|  | Esquema y tamaño máximo del evento | [Validacion.md#v06](Validacion.md#v06) |
| 2 · No repetir | Idempotencia por identificador de evento | [Validacion.md#v01](Validacion.md#v01) |
| 3 · Acotar | Límites de tiempo y concurrencia | [Validacion.md#v02](Validacion.md#v02) |
|  | Límite de gasto y alerta de facturación | [Validacion.md#v08](Validacion.md#v08) |
| 4 · Permisos | Rol mínimo de la función | [Validacion.md#v03](Validacion.md#v03) |
|  | Vigencia de la credencial del rol | [Validacion.md#v12](Validacion.md#v12) |
|  | Cambios solo por la plataforma | [Validacion.md#v13](Validacion.md#v13) |
| 5 · Fallar y registrar | Reintentos máximos y cola de fallidos | [Validacion.md#v09](Validacion.md#v09) |
|  | Cola de fallidos protegida | [Validacion.md#v10](Validacion.md#v10) |
|  | Respuesta genérica al origen | [Validacion.md#v11](Validacion.md#v11) |
|  | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Eventos de un origen no autorizado o suplantado](Validacion.md#v04) · [Eventos duplicados que repiten una operación](Validacion.md#v01) · [Eventos malformados o enormes](Validacion.md#v06) · [Un origen legítimo pide una operación que no le corresponde](Validacion.md#v07) · [La función con permisos amplios accede a todo](Validacion.md#v03) · [Una ráfaga agota los recursos o genera costos](Validacion.md#v02) · [Gasto sin tope](Validacion.md#v08) · [Eventos fallidos reintentados sin fin o perdidos](Validacion.md#v09) · [La cola de fallidos expone datos sensibles](Validacion.md#v10) · [La respuesta revela el motivo del rechazo](Validacion.md#v11) · [Credencial del rol de larga vigencia](Validacion.md#v12) · [La función o su mantenedor amplía su propio rol](Validacion.md#v13) · [El registro guarda credenciales o contenido del evento](Validacion.md#v05)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SI-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-28](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-5](README.md#estándares-y-fundamentos-técnicos) · [OWASP API Security Top 10 2023 · API4](README.md#estándares-y-fundamentos-técnicos) · [OWASP Logging Cheat Sheet](README.md#estándares-y-fundamentos-técnicos) · [OWASP Secrets Management Cheat Sheet](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | S · Suplantación | Un tercero publica eventos haciéndose pasar por un origen autorizado, o un origen que no está en la lista activa la función | Lista explícita de orígenes y autenticación del productor en el disparador | Origen del evento verificado | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Eventos duplicados que repiten una operación (la entrega puede repetirse) | Idempotencia por identificador de evento | Idempotencia por identificador de evento | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Un evento malformado o enorme llega a la lógica de la función y se procesa a medias o consume recursos | Validar esquema y tamaño máximo antes de procesar y rechazar lo que no encaja | Esquema y tamaño máximo del evento | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Un origen legítimo pide una operación que no le corresponde (por ejemplo, escribir cuando solo debía leer) | La función autoriza cada operación según el origen del evento | Permiso de la operación por origen | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F05 | E · Elevación de privilegios | Una credencial de larga vigencia que se filtra permite actuar con el rol mucho después de la invocación | Credencial de vigencia corta que se renueva en cada ejecución | Vigencia de la credencial del rol | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F05 | I · Divulgación de información | La credencial del rol se copia al registro, a la cola de fallidos o a la respuesta | Excluir credenciales y tokens del registro | Datos excluidos del registro | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | La función con permisos amplios accede a todo | Rol mínimo por función, sin comodines | Rol mínimo de la función | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | Una ráfaga agota los recursos o genera costos | Tiempo y concurrencia limitados | Límites de tiempo y concurrencia | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | Una ráfaga o un bucle de eventos genera un gasto sin tope en la cuenta o en servicios de terceros | Límite de gasto, o alerta de facturación cuando no se pueda fijar | Límite de gasto y alerta de facturación | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F06 | D · Denegación de servicio | Un evento que falla siempre se reintenta sin fin o se pierde sin dejar rastro | Reintentos con tope y cola de fallidos para lo que sigue fallando | Reintentos máximos y cola de fallidos | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F06 | I · Divulgación de información | La cola de fallidos guarda el evento y el error con datos sensibles y los puede leer cualquiera con acceso a la plataforma | Acceso solo de operaciones, cifrado en reposo y retención limitada | Cola de fallidos protegida | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación (campos, orígenes permitidos, detalle del error) | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta genérica al origen | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales, tokens o el contenido del evento | Excluir credenciales, tokens y contenido del evento | Datos excluidos del registro | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F07 | T · Manipulación | Quien despliega o mantiene la función amplía su rol, sube sus límites o agrega orígenes sin revisión | Solo la administración de plataforma cambia roles, límites y orígenes | Cambios solo por la plataforma | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | La función, con su propio rol, modifica su rol y se da más permisos | El rol de la función no incluye permisos para modificar roles | Cambios solo por la plataforma; Rol mínimo de la función | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) por flujo.** Los siete flujos llevan análisis STRIDE y ninguno se declara «sin análisis». F01 cruza del productor, no confiable, al disparador; F05 entrega la credencial del rol, es decir, identidad y secretos; F02 es la llamada al destino con esa identidad; F06 lleva el evento y su error a la cola, con datos que pueden ser sensibles; F03 devuelve la respuesta al productor no confiable; F04 lleva el rastro de la decisión a un registro que puede acumular secretos; y F07 es administrativo (cambia roles, límites y orígenes).

**Filas que cambiaron de parámetro o de caso.** F01 S («eventos de un origen no autorizado») respaldaba «Idempotencia por identificador de evento» y V01, que no atienden esa amenaza; ahora lo hace «Origen del evento verificado» (V04), que no tenía fila. F03 I respaldaba «Datos excluidos del registro» y V05, que trata el registro y no la respuesta; ahora lo hace «Respuesta genérica al origen» (V11). F05 y F06 no tenían filas, aunque F05 lleva una credencial; «Límites de tiempo y concurrencia» (V02) y «Rol mínimo de la función» (V03) siguen en F02. F06 pasó de «interno» a «confidencial» porque la cola guarda el evento y su error.

### Flujos sin análisis STRIDE

No hay: los siete flujos cruzan un límite de confianza o tocan identidad, secretos o datos sensibles. Lo que queda fuera de las filas, con su riesgo residual, está en «Riesgo residual y límites».

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Productor de eventos → Disparador y función | Evento JSON por un bus autenticado | event_id, source, type, resource_id, action | 🔒 interno | El disparador comprueba el origen y su autenticación; la función valida esquema y tamaño, duplicados y que ese origen pueda pedir esa operación. |
| F05 | Disparador y función → Rol de ejecución | Credencial corta | rol, vigencia | 🔒 confidencial | El rol solo permite lo necesario y la credencial caduca |
| F02 | Disparador y función → Servicio de destino | API autenticada con la identidad de la función | event_id, resource_id, action | 🔒 confidencial | El destino autoriza el rol de la función solo para el recurso permitido y registra el resultado. |
| F06 | Disparador y función → Cola de fallidos | Cola de reintentos | evento, error | 🔒 confidencial | Nada se pierde en silencio y los reintentos tienen tope |
| F03 | Disparador y función → Productor de eventos | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Disparador y función → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F07 | Administrador de plataforma → Disparador y función | Petición administrativa a la plataforma | identidad, acción, función, rol o límite | 🔒 identidad | Solo la administración de plataforma cambia el rol, los límites y los orígenes de una función; la función no modifica su propio rol. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"event_id": "EV-01", "source": "pedidos", "type": "pedido-creado", "resource_id": "res-01", "action": "write"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Idempotencia por identificador de evento | `obligatoria` | Disparador y función | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-10: Cobertura parcial. comprobar la validez de las entradas del sistema (sintaxis y semántica, longitud, valores aceptables); la guía no menciona los duplicados, así que identificar cada evento y no repetir su efecto es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Límites de tiempo y concurrencia | `5 s y 10 (laboratorio)` | Disparador y función | [OWASP API Security Top 10 2023](https://api-security.owasp.org/editions/2023/en/0xa4-unrestricted-resource-consumption) · API4:2023 Unrestricted Resource Consumption: la API es vulnerable si falta un límite o está mal fijado, entre ellos los tiempos de ejecución y la memoria máxima asignable; para prevenirlo pide una solución que limite memoria, CPU y reinicios, y nombra el código sin servidor (por ejemplo, Lambdas); Cobertura parcial: no nombra la concurrencia, que solo cubre de forma general SC-5 y la prevención por límites de velocidad (contrastada con la fuente, leída en api-security.owasp.org el 2026-12-23); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-5: proteger contra los efectos de eventos de denegación de servicio o limitarlos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V02 |
| Rol mínimo de la función | `por función` | Servicio de destino | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: mínimo privilegio: solo los accesos autorizados que las tareas necesitan, también para los procesos que actúan por los usuarios (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Origen del evento verificado | `lista de orígenes y productor autenticado` | Disparador y función | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-9: identificar y autenticar de forma única los servicios o aplicaciones antes de establecer comunicaciones con ellos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-8: Cobertura parcial. proteger la confidencialidad o integridad de la información transmitida; la guía habla de canales internos y externos, no de listas de orígenes (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales, tokens y contenido del evento` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: Cobertura parcial. el registro establece qué ocurrió, cuándo, dónde, el origen, el resultado y la identidad asociada; dice qué incluir, no qué excluir (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · Data to exclude: tokens de acceso, contraseñas, claves y otros secretos, y datos personales sensibles normalmente no deben registrarse directamente, sino quitarse, enmascararse, anonimizarse con un hash o cifrarse (contrastada con la fuente, leída en cheatsheetseries.owasp.org el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Esquema y tamaño máximo del evento | `esquema estricto y 64 KiB (laboratorio)` | Disparador y función | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-10: comprobar la validez sintáctica y semántica de las entradas, incluidos longitud, rango numérico y valores aceptables, para que coincidan con las definiciones de formato y contenido; el tamaño máximo en bytes es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Permiso de la operación por origen | `por origen` | Disparador y función | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: Cobertura parcial. hacer cumplir las autorizaciones aprobadas para el acceso lógico; la guía lo aplica también en el nivel de aplicación y servicio, y no habla de eventos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: mínimo privilegio: solo los accesos autorizados que las tareas necesitan (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Límite de gasto y alerta de facturación | `límite de gasto con alerta (50 unidades en laboratorio)` | Disparador y función | [OWASP API Security Top 10 2023](https://api-security.owasp.org/editions/2023/en/0xa4-unrestricted-resource-consumption) · API4:2023 Unrestricted Resource Consumption: pide configurar límites de gasto para todos los proveedores e integraciones y, cuando no se pueda, alertas de facturación; su tercer escenario describe una factura que sube de unos 13 a unos 8 mil dólares sin alertas de consumo ni un máximo de costo (contrastada con la fuente, leída en api-security.owasp.org el 2026-12-23) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Reintentos máximos y cola de fallidos | `3 reintentos y cola de fallidos (laboratorio)` | Disparador y función | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Cola de fallidos protegida | `solo operaciones, cifrada, 14 días (laboratorio)` | Cola de fallidos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a los recursos del sistema (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-28: Cobertura parcial. proteger la confidencialidad o integridad de la información en reposo, incluidas bases de datos y almacenes; qué información y por cuánto tiempo son decisiones de la organización (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Respuesta genérica al origen | `mensaje genérico` | Disparador y función | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para corregir sin revelar información que se pueda explotar, y mostrarlos solo a quien defina la organización (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
| Vigencia de la credencial del rol | `15 minutos (laboratorio)` | Rol de ejecución | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5: Cobertura parcial. cambiar o refrescar los autenticadores con la periodicidad o los eventos que defina la organización y protegerlos de su divulgación; no fija una vigencia (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · Dynamic secrets y Expiration: generar credenciales efímeras por carga con leases cortos y revocarlas cuando no se necesiten, y aplicar límites de validez explícitos; un TTL solo expira la credencial si el servicio de destino valida su vigencia (contrastada con la fuente, leída en cheatsheetseries.owasp.org el 2026-12-23) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Cambios solo por la plataforma | `solo administración de plataforma` | Rol de ejecución | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-5: definir, documentar, aprobar y hacer cumplir las restricciones de acceso lógico asociadas a los cambios del sistema (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6(1): autorizar el acceso a las funciones de seguridad, incluida la configuración de permisos, solo a quien defina la organización (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V13 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Se leyeron en sus sitios el 2026-12-23: OWASP API4:2023 Unrestricted Resource Consumption (api-security.owasp.org), el Logging Cheat Sheet (sección «Data to exclude») y el Secrets Management Cheat Sheet (secciones de secretos dinámicos, expiración y distribución). Los controles NIST se contrastaron con el catálogo OSCAL 5.2.0. La documentación de AWS Lambda, Azure Functions y Google Cloud Functions no se leyó y su sitio no figura en `sources.json`: ningún parámetro la cita.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Idempotencia por identificador de evento | **Parcial.** SI-10 pide comprobar la validez de las entradas (sintaxis, longitud, valores aceptables) y no menciona duplicados. Identificar cada evento y no repetir su efecto es criterio del patrón |
| Límites de tiempo y concurrencia | **Hipótesis (valor).** API4 dice que la API es vulnerable si falta o está mal fijado un límite, entre ellos los tiempos de ejecución y la memoria máxima, y recomienda soluciones que los limiten, como contenedores o código sin servidor (Lambdas). SC-5 pide proteger contra la denegación de servicio. Los 5 s y 10 son hipótesis de laboratorio |
| Rol mínimo de la función | AC-6 (mínimo privilegio, también para procesos) y AC-3 (hacer cumplir las autorizaciones). Falta el contenido de un rol real de cada proveedor: es de 04 |
| Origen del evento verificado | **Parcial.** IA-9 pide identificar y autenticar los servicios antes de comunicarse con ellos; SC-8 protege la información transmitida y su guía no habla de listas de orígenes. La lista es criterio del patrón. Antes citaba IA-3, que trata dispositivos: se cambió por IA-9 |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe tener un registro, no qué excluir. La hoja de registro dice que tokens de acceso, contraseñas, claves y secretos, y datos personales sensibles normalmente no deben registrarse, o hay que quitarlos, enmascararlos, aplicarles un hash o cifrarlos. «Contenido del evento» como dato excluido es criterio del patrón |
| Esquema y tamaño máximo del evento | **Hipótesis (valor).** SI-10 pide comprobar la validez de las entradas, con longitud, rango y valores aceptables. Un esquema cerrado y un máximo en bytes son criterio del patrón; los 64 KiB son hipótesis de laboratorio. API4 también pide un tamaño máximo de las cargas y no se cita aquí para limitar el uso de una fuente de APIs |
| Permiso de la operación por origen | **Parcial.** AC-3 y AC-6; la guía de AC-3 aplica el control también en el nivel de aplicación y servicio. Ninguna fuente leída habla de eventos y operaciones por origen |
| Límite de gasto y alerta de facturación | **Hipótesis (valor).** API4 pide configurar límites de gasto para proveedores e integraciones y, si no se puede, alertas de facturación; su tercer escenario es una factura que pasa de unos 13 a unos 8 mil dólares por falta de alertas y de un máximo. Las 50 unidades son hipótesis de laboratorio |
| Reintentos máximos y cola de fallidos | **Hipótesis.** API4 menciona limitar el número de reinicios, pero no los reintentos de eventos ni una cola de fallidos; la cita no se sostiene y no se pone. La documentación de los proveedores diría cómo reintentan sus disparadores y no se leyó |
| Cola de fallidos protegida | **Hipótesis (valor).** **Parcial.** AC-3 y SC-28 (proteger la información en reposo; qué información y por cuánto tiempo son decisiones de la organización). Quién la lee, el cifrado y los 14 días son criterio del patrón |
| Respuesta genérica al origen | SI-11 pide mensajes de error que den lo necesario para corregir sin revelar información explotable y mostrarlos solo a quien defina la organización |
| Vigencia de la credencial del rol | **Hipótesis (valor).** **Parcial.** IA-5 pide cambiar o refrescar los autenticadores y protegerlos, sin fijar una vigencia; la hoja de secretos pide credenciales efímeras con leases cortos y límites de validez explícitos, y avisa de que un TTL solo expira la credencial si el destino valida la vigencia. Los 15 minutos son hipótesis de laboratorio |
| Cambios solo por la plataforma | CM-5 (restricciones de acceso a los cambios) y AC-6(1) (autorizar las funciones de seguridad, incluida la configuración de permisos, solo a roles definidos). Ninguna nombra roles de funciones |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Idempotencia por identificador de evento | `obligatoria` | cada evento tiene identificador y un duplicado no repite el efecto | Operaciones duplicadas (dobles cobros). | Guardar identificadores requiere almacenamiento y retención. | V01 |
| Límites de tiempo y concurrencia | `5 s y 10 (laboratorio)` | tiempo y concurrencia máximos definidos desde la carga esperada | Una ráfaga agota recursos o genera costos. | Límites bajos descartan trabajo legítimo. | V02 |
| Rol mínimo de la función | `por función` | cada función tiene su propio rol, sin comodines, con permisos solo sobre sus recursos | Una función comprometida controla toda la cuenta. | Un rol por función añade mantenimiento. | V03 |
| Origen del evento verificado | `lista de orígenes y productor autenticado` | solo se aceptan eventos de orígenes explícitos y autenticados | Un tercero activa la función con eventos falsos. | Una lista rígida retrasa la integración de nuevos orígenes. | V04 |
| Datos excluidos del registro | `credenciales, tokens y contenido del evento` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
| Esquema y tamaño máximo del evento | `esquema estricto y 64 KiB (laboratorio)` | el evento se valida contra un esquema cerrado y un tamaño máximo antes de procesarlo | Un evento malformado o enorme se procesa a medias o agota la memoria. | Un esquema muy cerrado rechaza eventos legítimos de productores que evolucionan. | V06 |
| Permiso de la operación por origen | `por origen` | cada origen tiene una lista de operaciones permitidas y la función rechaza las demás | Un origen autenticado pide operaciones que no le tocan (escalada horizontal). | Mantener la lista por origen exige coordinar con cada equipo productor. | V07 |
| Límite de gasto y alerta de facturación | `límite de gasto con alerta (50 unidades en laboratorio)` | límite de gasto en la cuenta y en los servicios de terceros, y alerta de facturación cuando el límite no se pueda fijar | Una ráfaga o un bucle genera una factura sin tope antes de que alguien lo note. | Un límite bajo corta el servicio legítimo en una temporada alta. | V08 |
| Reintentos máximos y cola de fallidos | `3 reintentos y cola de fallidos (laboratorio)` | reintentos con tope y espera creciente, y una cola de fallidos para lo que sigue fallando, sin descartar el evento en silencio | Un evento que falla siempre se reintenta sin fin, repite efectos y consume capacidad. | Un tope bajo manda a la cola eventos que habrían funcionado con otro intento. | V09 |
| Cola de fallidos protegida | `solo operaciones, cifrada, 14 días (laboratorio)` | la cola de fallidos la lee solo operaciones, está cifrada en reposo y borra lo antiguo | La cola acumula datos sensibles que lee cualquiera con acceso a la plataforma. | Menos eventos disponibles para reprocesar y más trabajo para recuperar un fallo. | V10 |
| Respuesta genérica al origen | `mensaje genérico` | al origen solo llegan la correlación, la decisión y un código genérico; el detalle va al registro | El origen aprende qué campos, orígenes o reglas existen y ajusta su ataque. | Quien integra tarda más en depurar; se compensa con el identificador de correlación. | V11 |
| Vigencia de la credencial del rol | `15 minutos (laboratorio)` | credencial efímera por ejecución, con una vigencia corta que el destino valida | Una credencial filtrada sirve durante horas o días. | Una vigencia muy corta falla en ejecuciones largas y aumenta las renovaciones. | V12 |
| Cambios solo por la plataforma | `solo administración de plataforma` | solo la administración de plataforma cambia roles, límites y orígenes; la función no puede modificar su propio rol | Quien despliega la función se da más permisos o agrega orígenes sin revisión. | Cada cambio de permisos pasa por la plataforma y tarda más. | V13 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Disparador y función | [Parámetros del componente](config.yaml) | [Idempotencia por identificador de evento](Validacion.md#v01)<br>[Límites de tiempo y concurrencia](Validacion.md#v02)<br>[Origen del evento verificado](Validacion.md#v04)<br>[Esquema y tamaño máximo del evento](Validacion.md#v06)<br>[Permiso de la operación por origen](Validacion.md#v07)<br>[Límite de gasto y alerta de facturación](Validacion.md#v08)<br>[Reintentos máximos y cola de fallidos](Validacion.md#v09)<br>[Respuesta genérica al origen](Validacion.md#v11) |
| Rol de ejecución | [Parámetros del componente](config.yaml) | [Vigencia de la credencial del rol](Validacion.md#v12)<br>[Cambios solo por la plataforma](Validacion.md#v13) |
| Servicio de destino | [Parámetros del componente](config.yaml) | [Rol mínimo de la función](Validacion.md#v03) |
| Cola de fallidos | [Parámetros del componente](config.yaml) | [Cola de fallidos protegida](Validacion.md#v10) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v05) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado. El script define las verificaciones de las reglas, de parámetro a caso y de coherencia; se prevé que cada copia con un valor relajado, una por regla, haga fallar una regla. |
| [`pruebas/test_serverless_simulado.py`](pruebas/test_serverless_simulado.py) | Escrito a mano, no generado. Levanta una plataforma de funciones simulada en 127.0.0.1 que lee `config.yaml`: disparador con esquema, tamaño, origen y operaciones por origen; función con idempotencia, tope de gasto, tiempo y concurrencia máximos (con hilos reales y un semáforo), credencial del rol que vence, reintentos con tope y cola de fallidos con cifrado, lectores y retención; un destino que autoriza el rol; un registro con campos y exclusiones; y un plano de administración. Orígenes, tokens, credenciales, recursos y datos son inventados y el reloj es un número de minutos que la prueba mueve. Comprueba por HTTP el criterio de V01 a V13; cada prueba exige que las variantes defectuosas (idempotencia apagada, concurrencia y tiempo sin tope, rol amplio o compartido, origen cualquiera o sin autenticar, exclusiones quitadas, esquema o tamaño sin control, operación sin autorización, gasto sin límite, reintentos sin tope o sin cola, cola legible por la función, sin cifrado o sin retención, respuesta con detalle, vigencia larga, cambios por el mantenedor o por la propia función) incumplan el criterio. | Propuesto, sintético, no ejecutado. Define 40 verificaciones: 13 del conjunto conforme, 26 variantes defectuosas y la comprobación de que solo escucha en 127.0.0.1. |

Casos que siguen en parte manuales contra un entorno real (modo «Parcial»): la plataforma real, su saturación, sus reintentos y su entrega repetida (V01, V02 y V09), el bus y la autenticación reales de productores (V04), el esquema real del productor (V06), los roles reales y los permisos de los equipos (V03, V07 y V13), los servicios reales de registro, cola, facturación y credenciales (V05, V08, V10 y V12) y las respuestas reales de la plataforma (V11). No se ejecutó nada contra una nube.


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_serverless_simulado.py -v   # offline, simulador en 127.0.0.1

```

## Operación y escenarios de fallo

- Evento con esquema inválido o demasiado grande: se rechaza antes de procesarlo, con respuesta genérica y motivo en el registro; no se procesa a medias.
- Falla del destino: reintento con tope y sin duplicar el efecto; lo que sigue fallando va a la cola de fallidos, que solo leen operaciones, y se reprocesa o se descarta con registro.
- Rol comprometido: revocar la credencial, rotar el rol y revisar los recursos afectados; la credencial corta limita la ventana.
- Ráfaga o bucle de eventos: el tope de concurrencia y de tiempo acota el consumo y el límite de gasto corta el costo; la alerta avisa a la administración de plataforma.
- Origen nuevo o cambio de operaciones: lo agrega la administración de plataforma con revisión; el equipo de la función no modifica la lista ni su propio rol.
- Entrega repetida de la plataforma: la idempotencia por identificador evita repetir el efecto dentro de la ventana de retención de identificadores.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; OWASP API4:2023, el Logging Cheat Sheet y el Secrets Management Cheat Sheet se leyeron en sus sitios. La herramienta de medición marca como sospechosa toda cita a «OWASP API Security» fuera de Seguridad de APIs; API4 se mantiene porque su texto nombra el código sin servidor y los límites de tiempo, memoria y gasto, y el aviso queda como residual de la herramienta, no de la fuente.
- **Documentación de los proveedores:** AWS Lambda, Azure Functions y Google Cloud Functions no se leyeron; el patrón no describe cómo reintenta, escala ni emite credenciales cada plataforma. Los reintentos de «Reintentos máximos y cola de fallidos» son hipótesis por esa razón.
- **Identidad (04):** cómo se emiten, federan y revocan las credenciales y los roles de las funciones no se modela; el patrón solo decide el alcance del rol, su vigencia y quién lo cambia.
- **Datos que procesa la función (08):** qué eventos llevan datos sensibles y cómo se clasifican, minimizan y retienen es de 08; aquí solo se evita que lleguen al registro y se protege la cola de fallidos.
- **Ventana de deduplicación:** el patrón exige identificador, no fija cuánto tiempo se guardan los identificadores vistos; un evento repetido después de esa ventana vuelve a ejecutarse. No se modela ni se parametriza.
- **Seguridad del código y de la cadena de suministro de la función:** fuera de alcance; las dependencias, el despliegue y las capas compartidas no se tratan.
- **Otros riesgos de la cola:** que el evento fallido se reprocese con el mismo efecto no autorizado o que un productor lo reenvíe a propósito para llenar la cola no se parametriza.
- **Integridad del registro:** el patrón fija campos y exclusiones, no que el registro sea de solo agregado ni que no se pierdan eventos.
- **Valores:** 5 s, 10, 64 KiB, 50 unidades, 3 reintentos, 14 días y 15 minutos son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra una nube real y el simulador es un modelo.
- **OSA:** SP-011 (Cloud Computing) se leyó; no hay un patrón de OSA específico de funciones sin servidor entre las tarjetas locales. Las correspondencias están en «Estándares y fundamentos técnicos» y son parciales.
- **`Baseline.md` y `contrato.json`:** son el material original; `contrato.json` numera sus flujos y pruebas con otro criterio que `arquitectura.json` y `casos.json`. No se alinearon para no romper sus enlaces e IDs.

## Adopción

1. Definir los orígenes permitidos, cómo se autentica cada productor y qué operaciones puede pedir cada uno.
2. Definir el esquema cerrado y el tamaño máximo del evento.
3. Hacer las funciones idempotentes por identificador de evento.
4. Fijar tiempo y concurrencia máximos desde la carga esperada, y el límite de gasto o la alerta de facturación en la cuenta y en los servicios de terceros.
5. Dar a cada función su propio rol, sin comodines y con una credencial de vigencia corta; reservar a la administración de plataforma los cambios de roles, límites y orígenes.
6. Configurar los reintentos con tope y la cola de fallidos: lectores, cifrado y retención.
7. Responder al origen con un mensaje genérico y definir los campos del registro y sus exclusiones.
8. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [OWASP API Security Top 10 2023 · API4:2023 Unrestricted Resource Consumption](https://api-security.owasp.org/editions/2023/en/0xa4-unrestricted-resource-consumption): límites de tiempo de ejecución y memoria, límites de gasto con alertas y código sin servidor como ejemplo de solución. Leída completa el 2026-12-23.
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): sección «Data to exclude». Leída el 2026-12-23 (la sección citada).
- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html): secretos dinámicos, expiración, distribución y variables de entorno. Leída el 2026-12-23 (las secciones citadas).
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-10, SC-5, AC-6, AC-6(1), AC-3, IA-9, SC-8, AU-3, SC-28, SI-11, IA-5 y CM-5. Texto y guía contrastados con el catálogo OSCAL 5.2.0.
- [OSA SP-011 Cloud Computing Pattern](../../../../osa/patterns/sp-011.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-011/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): la tarjeta lista amenazas con sus controles NIST, sin cláusulas. Correspondencia: T-CC-002 (compromiso de credenciales y acceso no autorizado al plano de gestión; IA-02, IA-05, AC-02, AC-03) con «Vigencia de la credencial del rol» (V12), «Cambios solo por la plataforma» (V13) y «Rol mínimo de la función» (V03); T-CC-009 (denegación de servicio contra aplicaciones en la nube; SC-05, SC-06, CP-01, SC-07) con «Límites de tiempo y concurrencia» (V02) y «Límite de gasto y alerta de facturación» (V08); T-CC-003 (exfiltración de datos desde almacenamiento o bases de datos; AC-04, SC-08, SC-09, AU-06) con «Cola de fallidos protegida» (V10) y «Datos excluidos del registro» (V05); y T-CC-007 (criptominería por cuentas comprometidas; IA-02, AC-02, SI-04, AU-06) con «Límite de gasto y alerta de facturación» (V08). Todas en parte. Ninguna de las amenazas leídas corresponde a «Esquema y tamaño máximo del evento» (V06), «Permiso de la operación por origen» (V07), «Idempotencia por identificador de evento» (V01), «Reintentos máximos y cola de fallidos» (V09) ni «Respuesta genérica al origen» (V11). Correspondencias orientativas.
- Documentación pública de AWS Lambda, Azure Functions y Google Cloud Functions sobre roles de ejecución, reintentos y límites: no se leyó; su sitio no figura en `sources.json` y ningún parámetro la cita (ver las propuestas en las notas de la ola).
- Los demás valores (5 s y 10, 64 KiB, 50 unidades, 3 reintentos, 14 días y 15 minutos) son criterio de ingeniería sin cláusula citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a OWASP y a los controles de NIST citados en este apartado se leyeron el 2026-12-23. Current/Target/GAP corporativos no establecidos.
