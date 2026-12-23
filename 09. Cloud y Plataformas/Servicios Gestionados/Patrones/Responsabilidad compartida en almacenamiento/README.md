# Responsabilidad compartida en almacenamiento gestionado

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Deja explícito qué protege el proveedor de un almacenamiento gestionado y qué configura y verifica el cliente; no prescribe un proveedor.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-23, controles NIST SP 800-53 contrastados con el catálogo OSCAL 5.2.0, páginas de Amazon S3 leídas en docs.aws.amazon.com (host no registrado en `sources.json`), portada de la guía de Cloud Security Alliance leída y tarjeta OSA SP-011 leída por un agente (ola 4, tanda 3); sin revisión humana ni revisión independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Configuración de acceso, cifrado, versionado, registro y retención de un almacenamiento de objetos gestionado, y el reparto de responsabilidades con el proveedor |
| Cobertura de la ola 4 | Además del alcance original: credenciales temporales, cambio de configuración aprobado por otra persona, excepción de acceso público con responsable, alcance de un bucket y vencimiento, clave separada del acceso a datos, registro de solo adición y alerta cuando se apaga el registro |
| Fuera de alcance | Seguridad del proveedor (centros de datos, hipervisor), bases de datos gestionadas, clasificación y cifrado del dato como política (dominio 08), emisión de identidades y credenciales (dominio 04) y elección del proveedor (dominio 03) |

## Aplicabilidad

**Úsalo cuando:** se guardan datos de la organización en un servicio de almacenamiento gestionado y hay que dejar claro quién responde de qué.

**No lo uses (o adáptalo) cuando:** el almacenamiento es local y propio (el reparto de responsabilidades es otro), o los datos son públicos por diseño y sin valor.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un equipo crea un bucket de almacenamiento para reportes. Por comodidad queda con acceso público «temporal» que nadie retira. El proveedor garantiza que el servicio está bien operado, pero la configuración era del equipo: un buscador indexa los reportes y aparecen datos de clientes en Internet.

**La idea.** El proveedor protege la infraestructura; el cliente responde de la configuración y del acceso. El patrón convierte esa frontera en una lista: qué se bloquea por defecto, quién accede con qué mínimo, cómo se cifra, cómo se recupera y qué se registra, y cada punto tiene una prueba.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El cliente controla el acceso**

Permisos mínimos, bloqueo del acceso público y cambios aprobados por otra persona son del cliente.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph PRN["Principales<br/>&nbsp;"]
  P(["👤 Usuario o servicio"])
  ADM(["👤 Administrador del almacenamiento<br/>propone cambios y excepciones"])
  APR(["👤 Aprobador del cambio<br/>otra persona"])
 end
 subgraph CLI["Responsabilidad del cliente<br/>&nbsp;"]
  IAM["🔑 Control de acceso<br/>permisos y bloqueo público"]
 end
 subgraph PRV["Responsabilidad del proveedor<br/>&nbsp;"]
  S["🗄️ Almacenamiento gestionado<br/>infraestructura del proveedor"]
 end
 P -->|"F01 · solicitud de lectura o escritura 🔒"| IAM
 IAM -->|"F02 · operación sobre el objeto 🔒"| S
 ADM -->|"F07 · cambio de configuración o excepción 🔒"| IAM
 APR -.->|"F08 · aprobación del cambio 🔒"| IAM
 style PRN fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style CLI fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style PRV fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Usuario o servicio → Control de acceso | Solicitud autenticada | principal, objeto, acción | 🔒 identidad | Mínimo privilegio |
| F02 | Control de acceso → Almacenamiento gestionado | Operación sobre objeto | objeto, versión | 🔒 dato del cliente | Acceso público bloqueado |
| F07 | Administrador del almacenamiento → Control de acceso | Solicitud administrativa autenticada | cambio, bucket, responsable, vencimiento | 🔒 identidad | Aprobación de otra persona |
| F08 | Aprobador del cambio → Control de acceso | Aprobación autenticada | cambio_id, aprobador | 🔒 identidad | El aprobador no es el solicitante |

**2. El proveedor protege la infraestructura**

El proveedor opera el servicio; el cliente decide cifrado, claves y versiones.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CLI["Responsabilidad del cliente<br/>&nbsp;"]
  K[("🗝️ Gestión de claves del cliente")]
 end
 subgraph PRV["Responsabilidad del proveedor<br/>&nbsp;"]
  S["🗄️ Almacenamiento gestionado<br/>infraestructura del proveedor"]
 end
 S -.->|"F03 · cifrado y descifrado 🔒"| K
 style CLI fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style PRV fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F03 | Almacenamiento gestionado → Gestión de claves del cliente | Operación de clave | clave_id | 🔒 clave | La clave es del cliente |

**3. Se registra y se puede recuperar**

El acceso queda registrado; las versiones permiten recuperar borrados.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CLI["Responsabilidad del cliente<br/>&nbsp;"]
  IAM["🔑 Control de acceso<br/>permisos y bloqueo público"]
  POL[/"📜 Política de retención y versiones"/]
 end
 subgraph PRV["Responsabilidad del proveedor<br/>&nbsp;"]
  S["🗄️ Almacenamiento gestionado<br/>infraestructura del proveedor"]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("📈 Registro de acceso a datos")]
 end
 S -.->|"F04 · evento de acceso a datos"| L
 IAM -->|"F05 · borrado y versiones 🔒"| S
 IAM -->|"F06 · aplicar retención"| POL
 style CLI fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style PRV fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#d97706,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F04 | Almacenamiento gestionado → Registro de acceso a datos | Evento | principal, objeto, resultado | evento sin secretos | Se registra la lectura y la escritura |
| F05 | Control de acceso → Almacenamiento gestionado | Gestión de versiones | objeto, versión | 🔒 dato del cliente | El borrado exige control adicional |
| F06 | Control de acceso → Política de retención y versiones | Política | retención, versiones | 🔒 interno | La retención es obligatoria |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F08 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 actor n_P as 👤 Usuario o servicio
 actor n_ADM as 👤 Administrador del almacenamiento<br/>propone cambios y excepciones
 actor n_APR as 👤 Aprobador del cambio<br/>otra persona
 participant n_IAM as 🔑 Control de acceso<br/>permisos y bloqueo público
 participant n_K as 🗝️ Gestión de claves del cliente
 participant n_POL as 📜 Política de retención y versiones
 participant n_S as 🗄️ Almacenamiento gestionado<br/>infraestructura del proveedor
 participant n_L as 📈 Registro de acceso a datos
 rect rgb(224,242,254)
 Note over n_P,n_S: 1. El cliente controla el acceso
 n_P->>n_IAM: F01 · solicitud de lectura o escritura 🔒
 n_IAM->>n_S: F02 · operación sobre el objeto 🔒
 n_ADM->>n_IAM: F07 · cambio de configuración o excepción 🔒
 n_APR-->>n_IAM: F08 · aprobación del cambio 🔒
 end
 rect rgb(236,253,245)
 Note over n_K,n_S: 2. El proveedor protege la infraestructura
 n_S-->>n_K: F03 · cifrado y descifrado 🔒
 end
 rect rgb(255,244,229)
 Note over n_IAM,n_L: 3. Se registra y se puede recuperar
 n_S-->>n_L: F04 · evento de acceso a datos
 n_IAM->>n_S: F05 · borrado y versiones 🔒
 n_IAM->>n_POL: F06 · aplicar retención
 end
```
<!-- /atlas:secuencia -->

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Cerrar lo público"]
  direction TB
  sp1[" "]:::sep
  c1_1["Bloqueo de acceso público"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Permisos mínimos"]
  direction TB
  sp2[" "]:::sep
  c2_1["Permisos mínimos"]:::ctl
  c2_2["Credenciales de corta duración"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Proteger el dato"]
  direction TB
  sp3[" "]:::sep
  c3_1["TLS obligatorio"]:::ctl
  c3_2["Cifrado en reposo"]:::ctl
  c3_3["Clave separada del acceso a datos"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
 end
 subgraph S4["4 · Poder recuperar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Versionado y retención"]:::ctl
  c4_2["Purga con aprobación"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 subgraph S5["5 · Registrar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Registro de acceso a datos"]:::ctl
  c5_2["Registro de solo adición"]:::ctl
  c5_3["Alerta de registro desactivado"]:::ctl
  sp5 ~~~ c5_1 ~~~ c5_2 ~~~ c5_3
 end
 subgraph S6["6 · Gobernar el cambio"]
  direction TB
  sp6[" "]:::sep
  c6_1["Cambio con aprobación"]:::ctl
  c6_2["Excepción acotada"]:::ctl
  sp6 ~~~ c6_1 ~~~ c6_2
 end
 S1 --> S2 --> S3 --> S4 --> S5 --> S6
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S5 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S6 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c6_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c6_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v10" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Amenazas cubiertas"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Exposición pública"]:::amen
  g1_2["Permisos excesivos"]:::amen
  g1_3["Lectura en tránsito o en reposo"]:::amen
  g1_4["Borrado sin recuperación"]:::amen
  g1_5["Credencial estática filtrada"]:::amen
  g1_6["Cambio o excepción sin control"]:::amen
  g1_7["Clave y datos con la misma identidad"]:::amen
  g1_8["Registro alterado o apagado"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; CSA sin contrastar; Amazon S3 leído en un host no registrado)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["Responsabilidad compartida (CSA, sin contrastar; proveedor, leído)"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · CM-6"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · SC-8"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · SC-28"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · SC-12"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · CP-9"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · AU-2"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · AU-9"]:::fund
  g2_14["NIST SP 800-53 Rev.5 · IA-5"]:::fund
  g2_15["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  g2_16["NIST SP 800-53 Rev.5 · CM-5"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14 ~~~ g2_15 ~~~ g2_16
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_15 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_16 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Cerrar lo público** — _¿Puede alguien sin identidad leer este almacenamiento?_<br>Si falla: los datos aparecen en Internet.
- **2 · Permisos mínimos** — _¿Cada identidad tiene solo lo que necesita?_<br>Si falla: una identidad comprometida lee todo.
- **3 · Proteger el dato** — _¿Está cifrado en tránsito y en reposo?_<br>Si falla: se lee el dato en la red o en el medio.
- **4 · Poder recuperar** — _¿Se puede volver atrás tras un borrado?_<br>Si falla: una pérdida es definitiva.
- **5 · Registrar** — _¿Cada acceso a datos deja rastro sin el contenido?_<br>Si falla: no se puede investigar un incidente.
- **6 · Gobernar el cambio** — _¿Cada cambio y cada excepción tiene responsable, plazo y otra persona que lo apruebe?_<br>Si falla: un cambio o una excepción olvidada deja el almacenamiento abierto.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Cerrar lo público | Bloqueo de acceso público | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Permisos mínimos | Permisos mínimos | [Validacion.md#v02](Validacion.md#v02) |
|  | Credenciales de corta duración | [Validacion.md#v08](Validacion.md#v08) |
| 3 · Proteger el dato | TLS obligatorio | [Validacion.md#v03](Validacion.md#v03) |
|  | Cifrado en reposo | [Validacion.md#v04](Validacion.md#v04) |
|  | Clave separada del acceso a datos | [Validacion.md#v11](Validacion.md#v11) |
| 4 · Poder recuperar | Versionado y retención | [Validacion.md#v05](Validacion.md#v05) |
|  | Purga con aprobación | [Validacion.md#v06](Validacion.md#v06) |
| 5 · Registrar | Registro de acceso a datos | [Validacion.md#v07](Validacion.md#v07) |
|  | Registro de solo adición | [Validacion.md#v12](Validacion.md#v12) |
|  | Alerta de registro desactivado | [Validacion.md#v13](Validacion.md#v13) |
| 6 · Gobernar el cambio | Cambio con aprobación | [Validacion.md#v09](Validacion.md#v09) |
|  | Excepción acotada | [Validacion.md#v10](Validacion.md#v10) |

**Amenazas cubiertas:** [Exposición pública](Validacion.md#v01) · [Permisos excesivos](Validacion.md#v02) · [Lectura en tránsito o en reposo](Validacion.md#v04) · [Borrado sin recuperación](Validacion.md#v05) · [Credencial estática filtrada](Validacion.md#v08) · [Cambio o excepción sin control](Validacion.md#v09) · [Clave y datos con la misma identidad](Validacion.md#v11) · [Registro alterado o apagado](Validacion.md#v12)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; CSA sin contrastar; Amazon S3 leído en un host no registrado):** [Responsabilidad compartida (CSA, sin contrastar; proveedor, leído)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-28](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-5](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | I · Divulgación de información | Exposición pública del contenido por una configuración permisiva | Bloqueo de acceso público a nivel de cuenta | Bloqueo de acceso público | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Identidades con permisos de sobra o principales con comodín | Permisos mínimos y sin comodines | Permisos mínimos | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Un tercero usa una credencial estática robada de un servicio para hacerse pasar por él | Credenciales temporales y sin claves estáticas de larga duración | Credenciales de corta duración | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F02 | I · Divulgación de información | Lectura del tráfico en tránsito | TLS obligatorio | TLS obligatorio | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | Datos legibles si se accede al medio físico o a una copia | Cifrado en reposo con clave gestionada y rotación | Cifrado en reposo; Rotación de la clave | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F03 | E · Elevación de privilegios | Quien administra los datos también administra la clave y la usa o la deshabilita para leer o destruir | La administración de la clave está separada del acceso a los datos | Clave separada del acceso a datos | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F04 | R · Repudio | Accesos a datos sin rastro | Registro de eventos de datos activado | Registro de acceso a datos | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda el contenido de los objetos o claves de acceso y se vuelve otra copia de datos sensibles | El registro excluye contenido y claves de acceso | Datos excluidos del registro | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F04 | T · Manipulación | Quien accedió edita o borra los eventos que lo delatan | Registro de solo adición, en una zona de observabilidad segregada | Registro de solo adición | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F04 | T · Manipulación | Alguien apaga el registro de datos y los accesos siguientes no dejan rastro | Alerta cuando el registro de datos se desactiva | Alerta de registro desactivado | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F05 | T · Manipulación | Borrado o sobrescritura accidental o maliciosa | Versionado y retención definida | Versionado y retención | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F05 | T · Manipulación | Una cuenta comprometida purga las versiones y destruye también las copias | La purga de versiones exige aprobación | Purga con aprobación | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F06 | T · Manipulación | Se acorta la retención o se suspende el versionado sin control para forzar una pérdida de datos | El cambio de retención o de versionado se aprueba y se registra | Cambio de configuración con aprobación | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | Un administrador cambia el bloqueo público, los permisos o la retención sin que nadie lo revise | El cambio de configuración lo aprueba otra persona y queda registrado con quién lo pidió y quién lo aprobó | Cambio de configuración con aprobación | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | Una excepción de acceso público sin responsable, sin límite de alcance o sin vencimiento se queda para siempre | Excepción con responsable, alcance de un bucket y vencimiento | Excepción de acceso público acotada | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F08 | E · Elevación de privilegios | Quien pide el cambio o la excepción se aprueba a sí mismo | El aprobador debe ser una persona distinta del solicitante | Cambio de configuración con aprobación | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F08 | R · Repudio | Después nadie sabe quién pidió ni quién aprobó el cambio | El evento del cambio nombra al solicitante y al aprobador | Cambio de configuración con aprobación | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Qué cambió respecto de la versión anterior.** La fila de F05 citaba «Versionado y retención» y «Purga con aprobación» con V05, que solo prueba la recuperación; ahora son dos filas (V05 y V06). Filas nuevas: F01 (suplantación con credencial estática, V08), F03 (clave y datos con la misma identidad, V11), F04 (contenido en el registro, V07; registro editable, V12; registro apagado, V13), F06 (retención acortada sin control, V09), F07 (cambio sin revisión, V09; excepción sin límite, V10) y F08 (autoaprobación y falta de rastro, V09). F07 y F08 son flujos nuevos (el administrador y el aprobador); los flujos F01 a F06, los nodos, las vistas y los casos V01 a V07 conservan su ID. F03 y F05 pasan a `confidencial: true` porque la clave y el dato del cliente son confidenciales aunque `campos` solo lleve referencias. Tras la revisión v1: la fila de F06 cita solo «Cambio de configuración con aprobación» (V09), porque «Versionado y retención» se prueba con V05 y ya está en F05; la fila de F04 sobre apagar el registro pasa de D a T (manipular la configuración de auditoría, no negar el servicio); V06 fija un resultado por entrada (sin aprobación queda pendiente, con autoaprobación se rechaza, con la de otra persona se ejecuta).

### Flujos sin análisis STRIDE

Ninguno. Los ocho flujos cruzan un límite de confianza, tocan identidad, claves o datos del cliente, o son administrativos (F06, F07 y F08); no se declaró ningún `sin_stride`. Riesgo residual: no se analiza el interior del servicio del proveedor (fuera de alcance) ni la emisión de las identidades (dominio 04).

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Usuario o servicio → Control de acceso | Solicitud autenticada | principal, objeto, acción | 🔒 identidad | Mínimo privilegio |
| F02 | Control de acceso → Almacenamiento gestionado | Operación sobre objeto | objeto, versión | 🔒 dato del cliente | Acceso público bloqueado |
| F03 | Almacenamiento gestionado → Gestión de claves del cliente | Operación de clave | clave_id | 🔒 clave | La clave es del cliente |
| F04 | Almacenamiento gestionado → Registro de acceso a datos | Evento | principal, objeto, resultado | evento sin secretos | Se registra la lectura y la escritura |
| F05 | Control de acceso → Almacenamiento gestionado | Gestión de versiones | objeto, versión | 🔒 dato del cliente | El borrado exige control adicional |
| F06 | Control de acceso → Política de retención y versiones | Política | retención, versiones | 🔒 interno | La retención es obligatoria |
| F07 | Administrador del almacenamiento → Control de acceso | Solicitud administrativa autenticada | cambio, bucket, responsable, vencimiento | 🔒 identidad | Aprobación de otra persona |
| F08 | Aprobador del cambio → Control de acceso | Aprobación autenticada | cambio_id, aprobador | 🔒 identidad | El aprobador no es el solicitante |
<!-- /atlas:interfaces -->

Ejemplo sintético de política que bloquea el acceso público (los valores son ficticios):

```json
{"bucket": "reportes-example", "public_access": "blocked", "encryption": "enabled", "versioning": "enabled", "log_data_events": true}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Bloqueo de acceso público | `activo a nivel de cuenta` | Control de acceso del cliente | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-6: establecer y documentar ajustes de configuración que reflejen el modo más restrictivo coherente con los requisitos operativos, e identificar, documentar y aprobar las desviaciones (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no habla de acceso público a un almacenamiento; [Amazon S3 (docs.aws.amazon.com, host no registrado en sources.json)](https://docs.aws.amazon.com/AmazonS3/latest/userguide/security.html) · Security in Amazon S3: en Amazon S3 la responsabilidad del cliente incluye gestionar sus datos (propiedad de los objetos y cifrado), clasificar sus activos, gestionar el acceso con roles de IAM y otras configuraciones del servicio y habilitar controles detectivos como CloudTrail o GuardDuty; AWS responde de la seguridad de la nube. Cobertura parcial: no menciona el bloqueo de acceso público por su nombre (cláusula contrastada con la página leída completa con web_fetch el 2026-12-23; host no registrado en sources.json, no se registra); [Amazon S3 (docs.aws.amazon.com, host no registrado en sources.json)](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html) · Blocking public access to your Amazon S3 storage: Block Public Access ofrece cuatro ajustes (BlockPublicAcls, IgnorePublicAcls, BlockPublicPolicy y RestrictPublicBuckets) para puntos de acceso, buckets y cuentas, y la documentación recomienda activar los cuatro en la cuenta; si los niveles difieren se aplica la combinación más restrictiva y S3 rechaza la solicitud que viole alguno; los ajustes no modifican políticas ni ACL existentes, así que quitar el bloqueo vuelve a exponer lo que ya era público (cláusula contrastada con la página leída completa con web_fetch el 2026-12-23; host no registrado en sources.json, no se registra); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no menciona el acceso sin identidad | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Permisos mínimos | `por identidad, sin comodines` | Control de acceso del cliente | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: emplear el principio de mínimo privilegio, permitiendo solo los accesos autorizados que sean necesarios para las tareas asignadas (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [Amazon S3 (docs.aws.amazon.com, host no registrado en sources.json)](https://docs.aws.amazon.com/AmazonS3/latest/userguide/security-best-practices.html) · Security best practices for Amazon S3: recomienda conceder solo los permisos necesarios para cada tarea y revisar las políticas de bucket que permitan un principal comodín («*») o una acción comodín («*») (cláusula contrastada con la página leída completa con web_fetch el 2026-12-23; host no registrado en sources.json, no se registra); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no habla de comodines | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| TLS obligatorio | `requerido` | Control de acceso del cliente | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-8: proteger la confidencialidad e integridad de la información transmitida (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no dice cómo obligar a usar TLS; [Amazon S3 (docs.aws.amazon.com, host no registrado en sources.json)](https://docs.aws.amazon.com/AmazonS3/latest/userguide/security-best-practices.html) · Security best practices for Amazon S3: recomienda permitir solo conexiones cifradas por HTTPS (TLS) con la condición aws:SecureTransport en las políticas de bucket, y alarmas por intentos HTTP; no se leyó una versión mínima de TLS (cláusula contrastada con la página leída completa con web_fetch el 2026-12-23; host no registrado en sources.json, no se registra) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Cifrado en reposo | `activo` | Almacenamiento y claves | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-28: proteger la información en reposo (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: el enunciado deja la propiedad (confidencialidad, integridad) y la información a proteger como parámetros de la organización; [Amazon S3 (docs.aws.amazon.com, host no registrado en sources.json)](https://docs.aws.amazon.com/AmazonS3/latest/userguide/security-best-practices.html) · Security best practices for Amazon S3: los buckets cifran por defecto los objetos nuevos con claves administradas por S3 (SSE-S3), con opciones SSE-KMS, DSSE-KMS y SSE-C; quién controla la clave lo decide el cliente según el riesgo (cláusula contrastada con la página leída completa con web_fetch el 2026-12-23; host no registrado en sources.json, no se registra) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Rotación de la clave | `365 días` | Almacenamiento y claves | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-12: establecer y gestionar las claves criptográficas según los requisitos de gestión que defina la organización (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no fija un plazo de rotación; los 365 días son hipótesis de laboratorio | sugerido | hipótesis de laboratorio, sin fundamento normativo | V04 |
| Versionado y retención | `90 días` | Almacenamiento y claves | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-9: realizar copias de respaldo de la información de usuario y proteger su confidencialidad, integridad y disponibilidad (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no habla de versionado de objetos ni fija plazos. Los 90 días de retención son hipótesis de laboratorio; [Amazon S3 (docs.aws.amazon.com, host no registrado en sources.json)](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html) · Retaining multiple versions of objects with S3 Versioning: el versionado conserva y permite restaurar cada versión de cada objeto; al borrar un objeto S3 inserta un marcador de borrado en vez de eliminarlo; por defecto está desactivado y, una vez activado, solo se puede suspender; cada versión se factura completa (cláusula contrastada con la página leída completa con web_fetch el 2026-12-23; host no registrado en sources.json, no se registra) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Purga con aprobación | `requerida` | Almacenamiento y claves | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: identificar y documentar las funciones que deben separarse y definir las autorizaciones de acceso que apoyan la separación de funciones (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no dice que una purga necesite aprobación de otra persona; es la forma que elige el patrón; [Amazon S3 (docs.aws.amazon.com, host no registrado en sources.json)](https://docs.aws.amazon.com/AmazonS3/latest/userguide/MultiFactorAuthenticationDelete.html) · Configuring MFA delete: MFA delete exige un segundo factor para borrar definitivamente una versión o cambiar el estado del versionado; es autenticación adicional del mismo titular, no la aprobación de otra persona, y solo la puede activar el propietario del bucket mediante la CLI o la API (cláusula contrastada con la página leída completa con web_fetch el 2026-12-23; host no registrado en sources.json, no se registra) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Registro de acceso a datos | `activo` | Registro de acceso | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-2: identificar los tipos de evento que el sistema puede registrar y especificar cuáles se registran, con la justificación de que bastan para investigar incidentes (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no dice qué eventos de un almacenamiento; [Amazon S3 (docs.aws.amazon.com, host no registrado en sources.json)](https://docs.aws.amazon.com/AmazonS3/latest/userguide/cloudtrail-logging.html) · Logging Amazon S3 API calls using AWS CloudTrail: los eventos de datos de CloudTrail registran la actividad por objeto (por ejemplo GetObject, DeleteObject y PutObject) y hay que configurarlos al crear el trail; cada evento dice quién hizo la solicitud, cuándo y detalles adicionales (cláusula contrastada con la página leída completa con web_fetch el 2026-12-23; host no registrado en sources.json, no se registra); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: proveer la capacidad de generar registros de auditoría para los eventos definidos en AU-2 con el contenido definido en AU-3 (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Datos excluidos del registro | `contenido y claves de acceso` | Registro de acceso | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: asegurar que los registros de auditoría establezcan qué ocurrió, cuándo, dónde, el origen, el resultado y la identidad de los sujetos u objetos asociados (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: dice qué debe contener un registro, no qué excluir. No se leyó si los eventos de CloudTrail o los registros de acceso de S3 pueden incluir el contenido de un objeto | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Credenciales de corta duración | `temporales, sin claves estáticas` | Control de acceso del cliente | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5: gestionar los autenticadores del sistema, incluido su cambio o renovación y su revocación cuando se pierden o se comprometen (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no dice que deban ser temporales. Que el patrón pida credenciales temporales es criterio de ingeniería; cómo se emiten es del dominio 04; [Amazon S3 (docs.aws.amazon.com, host no registrado en sources.json)](https://docs.aws.amazon.com/AmazonS3/latest/userguide/security-best-practices.html) · Security best practices for Amazon S3: recomienda no guardar credenciales de AWS en la aplicación ni en la instancia, porque son credenciales de larga duración que no rotan solas y causan un gran impacto si se comprometen (cláusula contrastada con la página leída completa con web_fetch el 2026-12-23; host no registrado en sources.json, no se registra) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Cambio de configuración con aprobación | `aprobado por otra persona y registrado` | Gobierno del cambio | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: revisar los cambios propuestos a la configuración controlada y aprobarlos o rechazarlos con consideración explícita de su impacto en seguridad y privacidad, documentar las decisiones y conservar los registros (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: habla del sistema; que el aprobador sea otra persona es del patrón; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-5: definir, documentar, aprobar y hacer cumplir las restricciones de acceso lógico y físico asociadas a los cambios del sistema (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: identificar y documentar las funciones que deben separarse (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no dice que quien pide no pueda aprobar; es la forma habitual de aplicarlo; [Amazon S3 (docs.aws.amazon.com, host no registrado en sources.json)](https://docs.aws.amazon.com/AmazonS3/latest/userguide/security-best-practices.html) · Security best practices for Amazon S3: CloudTrail registra quién hizo cada solicitud y la documentación sugiere identificar las llamadas PutBucketAcl, PutObjectAcl, PutBucketPolicy y PutBucketWebsite, que afectan el acceso (cláusula contrastada con la página leída completa con web_fetch el 2026-12-23; host no registrado en sources.json, no se registra) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Excepción de acceso público acotada | `un bucket, con responsable, 30 días máximo` | Gobierno del cambio | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-6: identificar, documentar y aprobar las desviaciones respecto de los ajustes de configuración establecidos (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no fija plazos ni alcance. Los 30 días son hipótesis de laboratorio; [Amazon S3 (docs.aws.amazon.com, host no registrado en sources.json)](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html) · Blocking public access to your Amazon S3 storage: indica que, si hace falta algún acceso público (por ejemplo, un sitio web estático), se pueden personalizar los ajustes individuales; no habla de vencimiento (cláusula contrastada con la página leída completa con web_fetch el 2026-12-23; host no registrado en sources.json, no se registra) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Clave separada del acceso a datos | `administración de la clave distinta de la lectura de datos` | Almacenamiento y claves | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: identificar y documentar las funciones que deben separarse y definir las autorizaciones que apoyan la separación de funciones (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no menciona claves; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-12: establecer y gestionar las claves criptográficas según los requisitos que defina la organización (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no habla de quién administra la clave frente a quién lee los datos; es criterio del patrón | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Registro de solo adición | `solo adición, en una zona segregada` | Registro de acceso | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría y las herramientas de registro del acceso, la modificación y el borrado no autorizados, y alertar ante su detección (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: «solo adición» es la forma que elige el patrón; [Amazon S3 (docs.aws.amazon.com, host no registrado en sources.json)](https://docs.aws.amazon.com/AmazonS3/latest/userguide/security-best-practices.html) · Security best practices for Amazon S3: S3 Object Lock ofrece un modelo de una sola escritura y muchas lecturas para evitar el borrado accidental o inapropiado, y la documentación lo menciona para proteger los registros de CloudTrail (cláusula contrastada con la página leída completa con web_fetch el 2026-12-23; host no registrado en sources.json, no se registra) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
| Alerta de registro desactivado | `alerta al apagarlo` | Registro de acceso | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: alertar ante la detección de acceso, modificación o borrado no autorizados de la información de auditoría (cláusula contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0). Cobertura parcial: no menciona desactivar el registro; es una extensión del patrón; [Amazon S3 (docs.aws.amazon.com, host no registrado en sources.json)](https://docs.aws.amazon.com/AmazonS3/latest/userguide/security-best-practices.html) · Security best practices for Amazon S3: propone alarmas de CloudWatch sobre llamadas PUT o DELETE de políticas, ciclo de vida y replicación de un bucket; no se leyó una alarma específica para el apagado del registro (cláusula contrastada con la página leída completa con web_fetch el 2026-12-23; host no registrado en sources.json, no se registra) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local `_rev/NIST_SP-800-53_rev5_catalog.json`, fuera del repositorio; procedencia: `nist.gov/SP800-53/rev5/json/NIST_SP-800-53_rev5_catalog.json` de `usnistgov/oscal-content`, versión 5.2.0, SHA-256 `64ca6b4161de51ab6af098a7d101d326f14c95e1abf721396cd8a049e8115eeb`) el 2026-12-23; no se leyó la página de csrc.nist.gov de SP 800-53. De Amazon S3 se leyeron con `web_fetch` el 2026-12-23, en docs.aws.amazon.com (**host no registrado en `sources.json`; no se registró**), «Blocking public access» (completa), «Security best practices» (completa), «Security in Amazon S3» (completa), «Retaining multiple versions of objects» (completa), «Configuring MFA delete» (completa) y «Logging Amazon S3 API calls using AWS CloudTrail» (completa). Cada lectura de Amazon S3 es una entrada propia de fundamento (marco «Amazon S3», host no registrado), separada de NIST. La guía de Cloud Security Alliance (`cloudsecurityalliance.org/research/guidance`, host registrado) queda solo como puntero, sin entrada en la parametría: se leyó la portada, que solo resume la guía, y el documento Security Guidance v5 no se leyó, así que no se atribuye a CSA ninguna cláusula. La documentación de Amazon S3 es un ejemplo de proveedor; el patrón es genérico. No se leyeron la de Azure Storage ni la de Google Cloud Storage.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Bloqueo de acceso público | **CSA solo como puntero, sin cláusula.** La portada de la guía no formula que la configuración sea del cliente y el documento v5 no se leyó; no hay entrada de CSA en la parametría. CM-6 y AC-3 solo en parte (no hablan de acceso público). «Blocking public access» de Amazon S3 contrasta los cuatro ajustes de Block Public Access, la combinación más restrictiva entre niveles y que quitar el bloqueo vuelve a exponer lo que ya era público. «Security in Amazon S3» contrasta que el cliente responde de gestionar sus datos, el acceso y los controles detectivos; que el bloqueo público sea parte de esa configuración es lectura del patrón |
| Permisos mínimos | AC-6 (texto contrastado). Amazon S3 recomienda mínimo privilegio y revisar principales y acciones comodín. AC-3 no habla de comodines |
| TLS obligatorio | **Parcial.** SC-8 no dice cómo obligar a usar TLS. Amazon S3 recomienda la condición `aws:SecureTransport`. No se leyó una versión mínima de TLS; la fija la política de la organización |
| Cifrado en reposo | **Parcial.** SC-28 deja la propiedad y la información a proteger como parámetros de la organización. Amazon S3: cifrado por defecto con claves administradas por S3 y opciones con KMS o claves del cliente |
| Rotación de la clave | **Hipótesis (valor numérico).** SC-12 pide gestionar las claves, sin plazo. Los 365 días son hipótesis de laboratorio. No se leyó la documentación de rotación de claves del proveedor |
| Versionado y retención | **Hipótesis (valor numérico).** CP-9 no habla de versionado ni de plazos. Amazon S3: el versionado conserva y restaura versiones, el borrado inserta un marcador, está desactivado por defecto y no se puede volver a «sin versionado». Los 90 días son de laboratorio. No se leyó la configuración de ciclo de vida |
| Purga con aprobación | **Hipótesis (criterio del patrón).** AC-5 no dice que una purga necesite a otra persona. MFA delete exige un segundo factor del mismo titular: no es aprobación de otra persona |
| Registro de acceso a datos | AU-2 y AU-12 (texto contrastado, sin decir qué eventos de un almacenamiento). Amazon S3: los eventos de datos de CloudTrail registran la actividad por objeto y hay que configurarlos |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe contener un registro, no qué excluir. No se leyó si CloudTrail o los registros de acceso de S3 pueden incluir el contenido de un objeto |
| Credenciales de corta duración | **Hipótesis (criterio del patrón).** IA-5 habla de gestionar y renovar autenticadores. Amazon S3 desaconseja guardar credenciales de larga duración en la aplicación. Que sean temporales es criterio del patrón; su emisión es del dominio 04 |
| Cambio de configuración con aprobación | **Parcial.** CM-3 y CM-5 hablan de cambios al sistema; que el aprobador sea otra persona y que se aplique a la configuración de un almacenamiento es del patrón. CloudTrail registra quién hizo cada solicitud |
| Excepción de acceso público acotada | **Hipótesis (valor numérico).** CM-6 pide identificar, documentar y aprobar las desviaciones, sin plazos ni alcance. Los 30 días son de laboratorio (el patrón de Guardrail de Cloud Landing Zones y el de Policy as Code usan 30; el de Contenedores, 90) |
| Clave separada del acceso a datos | **Hipótesis (criterio del patrón).** AC-5 y SC-12 no hablan de quién administra la clave frente a quién lee los datos; es criterio del patrón |
| Registro de solo adición | **Parcial.** AU-9 pide proteger el registro; «solo adición» es la forma del patrón. Amazon S3 Object Lock ofrece un modelo de escritura única |
| Alerta de registro desactivado | **Hipótesis.** AU-9 pide alertar ante modificación o borrado no autorizados del registro; no menciona apagarlo. Amazon S3 sugiere alarmas sobre cambios de políticas; no se leyó una alarma para el apagado del registro |

No se leyeron la sintaxis de políticas de bucket más allá de los ejemplos de la página de bloqueo público, la política de rotación del servicio de claves ni la documentación de Azure Storage y de Google Cloud Storage. OWASP API Security no aplica a este patrón, que no es una API.

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Bloqueo de acceso público | `activo a nivel de cuenta` | bloquear el acceso público a nivel de cuenta; las excepciones, por aprobación y con caducidad | Datos expuestos en Internet por una configuración local. | Casos legítimos de publicación necesitan un camino de excepción; antes de activar el bloqueo hay que comprobar que las aplicaciones funcionan sin acceso público. | V01 |
| Permisos mínimos | `por identidad, sin comodines` | permisos por identidad y por operación; sin principales con «*» | Una identidad comprometida accede a todo. | Más políticas que mantener. | V02 |
| TLS obligatorio | `requerido` | rechazar las conexiones sin TLS; la versión mínima la fija la política de la organización | El tráfico se lee o altera en la red. | Clientes antiguos dejan de conectar. | V03 |
| Cifrado en reposo | `activo` | cifrar en reposo con una clave gestionada; quién controla la clave lo decide el riesgo | Los datos son legibles desde una copia o el medio. | Dependencia de la gestión de claves. | V04 |
| Rotación de la clave | `365 días` | rotación periódica; el plazo es criterio de ingeniería (hipótesis) | Una clave comprometida sirve durante años. | Rotar con frecuencia aumenta la carga operativa. | V04 |
| Versionado y retención | `90 días` | versionado activo y retención definida; el plazo lo fija el requisito aplicable (criterio a resolver) | Un borrado o sobrescritura no se puede recuperar. | Retener de más aumenta el costo y la exposición de datos. | V05 |
| Purga con aprobación | `requerida` | purgar versiones o desactivar el versionado exige aprobación | Una cuenta comprometida destruye los datos y las copias. | Demora operativa en limpiezas legítimas. | V06 |
| Registro de acceso a datos | `activo` | registrar lecturas y escrituras de objetos con el principal y la operación | No se puede investigar quién accedió. | Volumen y costo del registro. | V07 |
| Datos excluidos del registro | `contenido y claves de acceso` | nunca registrar el contenido del objeto ni claves de acceso | El registro se vuelve otra copia de datos sensibles. | Menos contexto forense: se compensa con la referencia del objeto. | V07 |
| Credenciales de corta duración | `temporales, sin claves estáticas` | los servicios y las personas acceden con credenciales temporales emitidas por el proveedor de identidad; el almacenamiento no acepta claves estáticas de larga duración | Una clave estática filtrada da acceso indefinido a quien la tenga. | Emitir y renovar credenciales temporales exige integrar cada servicio con el proveedor de identidad. | V08 |
| Cambio de configuración con aprobación | `aprobado por otra persona y registrado` | todo cambio del bloqueo público, los permisos, la retención o el versionado lo aprueba una persona distinta de quien lo pide, y el evento nombra a ambas | Un administrador, o una cuenta comprometida, abre el almacenamiento o acorta la retención sin que nadie lo vea. | Cada cambio espera una aprobación; una corrección urgente tarda más y empuja a evitar el proceso. | V09 |
| Excepción de acceso público acotada | `un bucket, con responsable, 30 días máximo` | la excepción cubre un solo bucket, tiene responsable, vence a los 30 días como máximo de laboratorio y la aprueba otra persona | Una excepción sin responsable, sin vencimiento o de toda la cuenta deja expuesto el almacenamiento de forma permanente. | Una excepción corta obliga a renovarla; un camino de excepción engorroso empuja a publicar sin avisar. | V10 |
| Clave separada del acceso a datos | `administración de la clave distinta de la lectura de datos` | quien administra la clave no recibe permiso de lectura de los datos, y quien lee datos no administra la clave | Una sola identidad comprometida puede descifrar los datos o inutilizar la clave. | Más roles y más personas con tareas separadas; en equipos pequeños es difícil de cumplir. | V11 |
| Registro de solo adición | `solo adición, en una zona segregada` | nadie edita ni borra un evento ya escrito; los intentos quedan registrados | Quien accedió a los datos borra los eventos que lo delatan. | Un error de registro no se puede corregir a mano; hay que añadir un evento de corrección. | V12 |
| Alerta de registro desactivado | `alerta al apagarlo` | apagar el registro de datos genera una alerta con el actor, que llega a quien no tiene permiso de apagarlo | Un atacante apaga el registro y sigue sin dejar rastro, sin que nadie lo note. | Alertas de más (apagados legítimos por mantenimiento) cansan a quien las recibe. | V13 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Control de acceso del cliente | [Bloqueo público y permisos](config.yaml) | [Acceso público](Validacion.md#v01)<br>[Permisos excesivos](Validacion.md#v02)<br>[Conexión sin TLS](Validacion.md#v03)<br>[Credenciales de corta duración](Validacion.md#v08) |
| Gobierno del cambio | [Cambios y excepciones](config.yaml) | [Cambio con aprobación](Validacion.md#v09)<br>[Excepción acotada](Validacion.md#v10) |
| Almacenamiento y claves | [Cifrado, versionado y retención](config.yaml) | [Cifrado y rotación](Validacion.md#v04)<br>[Borrado y recuperación](Validacion.md#v05)<br>[Purga con aprobación](Validacion.md#v06)<br>[Clave separada del acceso a datos](Validacion.md#v11) |
| Registro de acceso | [Campos y exclusiones](config.yaml) | [Registro sin contenido](Validacion.md#v07)<br>[Registro de solo adición](Validacion.md#v12)<br>[Alerta de registro desactivado](Validacion.md#v13) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado. El script define las verificaciones de las reglas, de parámetro a caso y de coherencia. |
| [`pruebas/test_almacenamiento_simulado.py`](pruebas/test_almacenamiento_simulado.py) | Escrito a mano, no generado. Levanta un almacenamiento gestionado simulado en 127.0.0.1 que lee `config.yaml`: implementa en pocas líneas la decisión de acceso según credencial, TLS, permisos y bloqueo público, las políticas públicas o con comodín, el cifrado y la rotación, el versionado con marcador de borrado y vencimiento con reloj sintético, la purga y la suspensión del versionado con aprobación, los cambios y las excepciones con aprobador distinto, la separación de roles de la clave, el evento de acceso sin contenido ni claves, el registro de solo adición y la alerta al apagarlo. Buckets, objetos, identidades, credenciales y claves son inventados. Comprueba por HTTP el criterio de V01 a V13; cada prueba exige que las variantes defectuosas (acceso público permitido o política pública aceptada, permisos amplios o comodín, sin TLS, sin cifrado o con rotación de 3650 días, sin versionado o sin retención, purga sin aprobación, registro apagado, con contenido y claves o sin principal, credencial estática aceptada, cambio sin aprobación o autoaprobado, excepción larga, sin responsable, amplia o autoaprobada, rol de clave y de datos en la misma identidad, registro editable y apagado sin alerta) incumplan el criterio del caso. | Propuesto, sintético, no ejecutado. Es un modelo de comportamiento, no una prueba contra una cuenta de proveedor real. |

Casos que siguen en parte manuales contra un entorno real (modo «Parcial»): el bloqueo real de la cuenta (V01), las políticas y permisos reales (V02), TLS real (V03), el cifrado y la rotación reales (V04), el historial de versiones real (V05), el mecanismo real de aprobación o MFA delete (V06), el registro real (V07 y V12), la emisión real de credenciales temporales (V08, dominio 04), el flujo real de aprobación (V09), el mecanismo real de excepciones (V10), las políticas reales de la clave (V11) y la alarma real (V13). No se ejecutó nada contra un entorno real.


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_almacenamiento_simulado.py -v   # offline, simulador en 127.0.0.1

```

## Operación y escenarios de fallo

- Clave no disponible: no se puede leer el objeto; la gestión de claves debe tener su propia disponibilidad y recuperación.
- Borrado accidental o malicioso: el versionado y la retención permiten recuperar; definir quién puede purgar.
- Cambio de configuración: pasa por revisión; una desviación (por ejemplo, acceso público) se detecta y se corrige.
- Registro desactivado: se pierde la trazabilidad; el apagado genera una alerta con el actor. Los accesos hechos mientras estuvo apagado no se recuperan.
- Excepción de acceso público vencida: el bucket vuelve a bloquearse; si el sitio dependía de la excepción, deja de ser accesible hasta renovarla con otra aprobación.
- Credencial temporal vencida: el servicio solicita una nueva al proveedor de identidad; si este no responde, el acceso falla cerrado.

## Riesgo residual y límites

- **Frontera de responsabilidad:** depende del proveedor y del servicio; este patrón no la define por proveedor, hay que contrastarla con su modelo documentado.
- **Alcance:** no clasifica los datos ni cubre la seguridad interna del proveedor.
- **Configuración del proveedor:** los nombres y valores varían; los parámetros son semánticos, no sintaxis de un proveedor.
- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0. Cloud Security Alliance queda como puntero sin cláusula: se leyó la portada, que no formula lo que se buscaba, y no hay entrada suya en la parametría. Las páginas de Amazon S3 se leyeron en un host no registrado en `sources.json` y cada una es una entrada de fundamento propia, con el host declarado. No se leyeron Azure Storage ni Google Cloud Storage. Las citas no tuvieron revisión independiente.
- **Valores:** retención (90 días), rotación de la clave (365 días) y vencimiento de una excepción (30 días) son hipótesis de laboratorio, y también el resto de `config.yaml`; ninguna prueba se ejecutó contra un servicio real. El simulador es un modelo y un servicio real puede comportarse distinto (por ejemplo, la propagación del bloqueo entre regiones).
- **Contraste con OSA SP-011:** se leyó la tarjeta (amenazas con sus controles NIST, sin cláusulas). T-CC-001 (configuración errónea, almacenamiento público; CM-02, CM-04, CA-07, CM-03) corresponde a V01, V09 y V10, en parte: el patrón evita la configuración pública y controla su cambio, pero no hace la evaluación continua de CA-07 ni el análisis de impacto de CM-04. T-CC-003 (exfiltración desde almacenamiento; AC-04, SC-08, SC-09, AU-06) corresponde a V03, V07 y V12, en parte: no modela el control del flujo de información (AC-04) ni la revisión periódica del registro (AU-06). T-CC-002 (credenciales comprometidas; IA-02, IA-05, AC-02, AC-03) corresponde a V02 y V08, en parte (la autenticación y el ciclo de vida de las cuentas son del dominio 04). T-CC-008 (soberanía de datos por replicación entre regiones) no se modela. El resto de la tarjeta no se modela.
- **Dependencia del dominio 08 (clasificación y cifrado de datos):** qué datos van en el almacenamiento, su clasificación y la política de cifrado y de claves de la organización no se modelan; el patrón recibe esas decisiones como valores.
- **Dependencia del dominio 04 (acceso):** la emisión de identidades y de credenciales temporales y el control de acceso al almacenamiento como servicio de identidad no se modelan; V08 y V02 solo comprueban el efecto.
- **Dependencia del dominio 03 (proveedor):** la frontera real de responsabilidad depende del modelo del proveedor y del servicio; este patrón es genérico.
- **Quién aprueba:** el patrón exige que el aprobador sea otra persona; no modela la autoridad que decide quién puede aprobar ni una vía de emergencia auditada.
- **Registro:** el patrón exige un registro de solo adición y la alerta al apagarlo; no define su retención ni la estrategia si el registro cae (dominio 11).
- **Entre regiones:** no se modela la replicación ni la soberanía de datos.
- **`Baseline.md` y `contrato.json`:** son el material original; `Baseline.md` solo lista tres parámetros. No se alinearon para no romper sus enlaces e IDs.
- **Supuestos:** hay un dueño del dato, una clave gestionada y un registro protegido.

## Adopción

1. Inventariar los almacenamientos y sus dueños.
2. Bloquear el acceso público a nivel de cuenta y revisar excepciones.
3. Aplicar permisos mínimos por identidad con credenciales temporales y exigir TLS.
4. Activar cifrado, versionado y registro de acceso a datos.
5. Definir retención y quién puede purgar, con la aprobación de otra persona; separar la administración de la clave del acceso a datos.
   Los cambios de configuración y las excepciones de acceso público (un bucket, con responsable y vencimiento) las aprueba otra persona; el registro es de solo adición y su apagado genera una alerta.
6. Ejecutar los casos de `Validacion.md` en una cuenta de laboratorio autorizada y guardar la evidencia.

## Estándares y fundamentos técnicos

- [Cloud Security Alliance · guía de seguridad](https://cloudsecurityalliance.org/research/guidance): modelo de responsabilidad compartida. **Solo puntero, sin cláusula:** se leyó la portada (host registrado en `sources.json`), que solo resume la guía; el documento v5 no se leyó y no se cita texto suyo.
- Modelo de responsabilidad compartida del proveedor elegido: es la fuente de la frontera real. Para Amazon S3 se leyó «Security in Amazon S3» en docs.aws.amazon.com (host no registrado en `sources.json`): AWS responde de la seguridad *de* la nube y el cliente de la seguridad *en* la nube, que para S3 incluye los datos y su cifrado, la clasificación, la gestión de acceso y los controles de detección. Hay que contrastar el servicio concreto.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-6 (Configuration Settings), AC-3 (Access Enforcement), AC-6 (Least Privilege), SC-8 (Transmission Confidentiality and Integrity), SC-28 (Protection of Information at Rest), SC-12 (Cryptographic Key Establishment and Management), CP-9 (System Backup), AC-5 (Separation of Duties), AU-2 (Event Logging), AU-12 (Audit Record Generation), AU-3 (Content of Audit Records), AU-9 (Protection of Audit Information), IA-5 (Authenticator Management), CM-3 (Configuration Change Control) y CM-5 (Access Restrictions for Change). Texto contrastado con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov no se leyó.
- [OSA SP-011 Cloud Computing Pattern](../../../../osa/patterns/sp-011.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-011/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta, sin cláusulas. Correspondencia en «Riesgo residual y límites».
- Los demás valores (90 días de retención, 365 de rotación, 30 de excepción, siete campos del evento, solo adición) son criterio de ingeniería sin cláusula citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo la portada de CSA, las páginas de Amazon S3 indicadas (leídas) y el catálogo OSCAL local. Current/Target/GAP corporativos no establecidos.
