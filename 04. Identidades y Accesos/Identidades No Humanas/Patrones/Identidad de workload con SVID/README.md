# Identidad de workload con SVID (SPIFFE)

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución contra entornos reales. Cada workload recibe una identidad verificable y de vida corta, sin credenciales estáticas; no prescribe SPIRE ni otro emisor concreto.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-22, citas de la especificación SPIFFE, NIST SP 800-207, NIST SP 800-53 (catálogo OSCAL 5.2.0) y la hoja de Logging de OWASP leídas contra su texto por un agente (ola 2, tanda 2); sin revisión humana ni revisión independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Emisión, uso y rotación de identidades de workload (X.509-SVID) con atestación, mTLS entre servicios y autorización por identidad |
| Fuera de alcance | Identidad de personas, gestión de secretos de aplicación y federación entre organizaciones |

## Aplicabilidad

**Úsalo cuando:** muchos servicios, contenedores o funciones se llaman entre sí y hoy se identifican con secretos compartidos, claves en variables de entorno o direcciones IP.

**No lo uses (o adáptalo) cuando:** hay pocos servicios estables y una identidad gestionada por la plataforma ya cubre el caso, o no se puede ejecutar un agente de identidad junto a los workloads.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un servicio de pagos llama al de inventario con una clave API que vive en una variable de entorno desde hace dos años. Nadie sabe quién más la tiene; rotarla rompería diez servicios, así que no se rota. Quien la obtenga se hace pasar por el servicio de pagos sin que nada lo distinga.

**La idea.** El workload no guarda ningún secreto: un agente local comprueba qué es (atestación) y le entrega un certificado de vida corta con un nombre verificable. Los servicios se hablan por mTLS y autorizan por ese nombre, y la rotación es continua y automática.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se atesta y se emite el SVID**

El agente atesta el nodo y el proceso; el emisor firma un SVID de vida corta.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph WL["Nodo del workload<br/>&nbsp;"]
  W(["📦 Workload"])
  A["🛂 Agente local<br/>atesta y entrega la identidad"]
  ATT{{"🔍 Atestación del nodo y del proceso"}}
 end
 subgraph IAM["Emisión de identidad<br/>&nbsp;"]
  E["🏛️ Emisor de identidad<br/>firma los SVID"]
  CA[("🗝️ Autoridad raíz<br/>clave protegida")]
 end
 W -->|"F01 · pedir identidad"| A
 A -->|"F06 · atestar nodo y proceso"| ATT
 A -.->|"F02 · solicitud de firma"| E
 E -.->|"F07 · firmar con la autoridad"| CA
 A -->|"F03 · SVID y bundle 🔒"| W
 style WL fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style IAM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#0891b2,stroke-width:1.6px
 linkStyle 3 stroke:#0891b2,stroke-width:1.6px
 linkStyle 4 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Workload → Agente local | Solicitud de identidad | pid, selector | ✅ canal local | El agente verifica el proceso |
| F06 | Agente local → Atestación del nodo y del proceso | Atestación | nodo, selectores | 🔒 interno | Sin atestación no hay identidad |
| F02 | Agente local → Emisor de identidad | Solicitud de firma | CSR, identidad | 🔒 interno | Se emite solo a lo atestado |
| F07 | Emisor de identidad → Autoridad raíz | Firma | certificado | 🔒 interno | La clave raíz no sale de su límite |
| F03 | Agente local → Workload | Entrega | SVID, bundle | 🔒 secreto | Vida corta, rotación automática |

**2. mTLS entre workloads**

El workload presenta su SVID y el receptor lo valida contra el bundle de confianza.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph WL["Nodo del workload<br/>&nbsp;"]
  W(["📦 Workload"])
 end
 subgraph RCV["Servicio receptor<br/>&nbsp;"]
  R["⚙️ Servicio receptor<br/>mTLS y autorización"]
  BUN[/"📚 Bundle de confianza"/]
 end
 W -->|"F04 · mTLS con SVID 🔒"| R
 R -->|"F08 · validar contra el bundle"| BUN
 style WL fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style RCV fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F04 | Workload → Servicio receptor | mTLS | SVID, ID de servicio | 🔒 identidad | El receptor autoriza por identidad |
| F08 | Servicio receptor → Bundle de confianza | Validación | cadena, vigencia | 🔒 interno | Un certificado fuera del bundle se rechaza |

**3. Rotación y registro**

El SVID se rota antes de vencer; los eventos no incluyen material criptográfico.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph WL["Nodo del workload<br/>&nbsp;"]
  A["🛂 Agente local<br/>atesta y entrega la identidad"]
 end
 subgraph RCV["Servicio receptor<br/>&nbsp;"]
  R["⚙️ Servicio receptor<br/>mTLS y autorización"]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("📈 Registro protegido")]
 end
 A -.->|"F05 · evento sin material criptográfico"| L
 R -.->|"F09 · decisión de autorización"| L
 style WL fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style RCV fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#d97706,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Agente local → Registro protegido | Evento | identidad, resultado | evento sin secretos | Nunca se registra la clave |
| F09 | Servicio receptor → Registro protegido | Evento de decisión | identidad, par, decisión, motivo | evento sin secretos | Cada decisión del receptor queda registrada con las dos identidades y sin material criptográfico. |

_Zonas: 🟩 Aplicación · 🟦 Identidad · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F09 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 actor n_W as 📦 Workload
 participant n_A as 🛂 Agente local<br/>atesta y entrega la identidad
 participant n_ATT as 🔍 Atestación del nodo y del proceso
 participant n_E as 🏛️ Emisor de identidad<br/>firma los SVID
 participant n_CA as 🗝️ Autoridad raíz<br/>clave protegida
 participant n_R as ⚙️ Servicio receptor<br/>mTLS y autorización
 participant n_BUN as 📚 Bundle de confianza
 participant n_L as 📈 Registro protegido
 rect rgb(224,242,254)
 Note over n_W,n_CA: 1. Se atesta y se emite el SVID
 n_W->>n_A: F01 · pedir identidad
 n_A->>n_ATT: F06 · atestar nodo y proceso
 n_A-->>n_E: F02 · solicitud de firma
 n_E-->>n_CA: F07 · firmar con la autoridad
 n_A->>n_W: F03 · SVID y bundle 🔒
 end
 rect rgb(236,253,245)
 Note over n_W,n_BUN: 2. mTLS entre workloads
 n_W->>n_R: F04 · mTLS con SVID 🔒
 n_R->>n_BUN: F08 · validar contra el bundle
 end
 rect rgb(255,244,229)
 Note over n_A,n_L: 3. Rotación y registro
 n_A-->>n_L: F05 · evento sin material criptográfico
 n_R-->>n_L: F09 · decisión de autorización
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una petición

Un workload arranca sin ningún secreto y pide identidad al agente de su nodo. El agente no cree lo que el workload dice ser: lo identifica por la plataforma (proceso, espacio de nombres, cuenta de servicio) y solo después pide al emisor un SVID de vida corta, firmado con la clave del dominio de confianza. El workload llama a otro servicio por mTLS con ese SVID. El receptor exige el certificado, comprueba que sea una hoja con un solo nombre, que el dominio sea el suyo, que la cadena cierre contra su bundle vigente y que no haya vencido, y decide por el nombre de la identidad con denegación por defecto. El agente renueva el SVID antes de que venza y cada emisión, rotación y decisión queda en el registro sin material criptográfico. Los controles de cada etapa:

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · El workload no guarda secretos"]
  direction TB
  sp1[" "]:::sep
  c1_1["Sin credenciales estáticas"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Atestación"]
  direction TB
  sp2[" "]:::sep
  c2_1["Atestación obligatoria"]:::ctl
  c2_2["Permisos del socket"]:::ctl
  c2_3["Clave de autoridad por dominio"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3
 end
 subgraph S3["3 · Identidad de vida corta"]
  direction TB
  sp3[" "]:::sep
  c3_1["Vigencia corta del SVID"]:::ctl
  c3_2["Rotación continua"]:::ctl
  c3_3["Bundle actualizado"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
 end
 subgraph S4["4 · mTLS y autorización por identidad"]
  direction TB
  sp4[" "]:::sep
  c4_1["mTLS obligatorio"]:::ctl
  c4_2["Validación de la hoja"]:::ctl
  c4_3["Dominio de confianza"]:::ctl
  c4_4["Autorización por identidad"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3 ~~~ c4_4
 end
 subgraph S5["5 · Queda registrado"]
  direction TB
  sp5[" "]:::sep
  c5_1["Evento sin material criptográfico"]:::ctl
  c5_2["Campos del evento de decisión"]:::ctl
  sp5 ~~~ c5_1 ~~~ c5_2
 end
 S1 --> S2 --> S3 --> S4 --> S5
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S5 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v12" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Amenazas cubiertas"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Suplantación de servicio"]:::amen
  g1_2["Credencial estática filtrada"]:::amen
  g1_3["Identidad de otro dominio"]:::amen
  g1_4["Identidad vencida"]:::amen
  g1_5["Llamada sin identidad"]:::amen
  g1_6["Certificado de firma como identidad"]:::amen
  g1_7["Clave retirada que sigue aceptada"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7
 end
 subgraph G2["Fundamentos (SPIFFE, NIST SP 800-207 y SP 800-53, cláusulas leídas)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["SPIFFE · SVID"]:::fund
  g2_2["NIST SP 800-207 · Zero Trust"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · IA-5"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · IA-9"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · El workload no guarda secretos** — _¿Qué credencial estática tiene el workload?_<br>Si falla: una clave filtrada permite hacerse pasar por el servicio.
- **2 · Atestación** — _¿Quién verifica qué es este workload antes de darle identidad?_<br>Si falla: otro proceso obtiene una identidad que no le corresponde.
- **3 · Identidad de vida corta** — _¿La identidad vence pronto y se renueva sola?_<br>Si falla: una identidad robada sirve durante mucho tiempo.
- **4 · mTLS y autorización por identidad** — _¿El receptor verifica la identidad y decide qué puede hacer?_<br>Si falla: una identidad válida llama a lo que no debía, o una de otro dominio entra.
- **5 · Queda registrado** — _¿Emisión, rotación y decisiones dejan rastro sin claves?_<br>Si falla: no se puede atribuir ni investigar.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · El workload no guarda secretos | Sin credenciales estáticas | [Validacion.md#v03](Validacion.md#v03) |
| 2 · Atestación | Atestación obligatoria | [Validacion.md#v02](Validacion.md#v02) |
|  | Permisos del socket | [Validacion.md#v02](Validacion.md#v02) |
|  | Clave de autoridad por dominio | [Validacion.md#v11](Validacion.md#v11) |
| 3 · Identidad de vida corta | Vigencia corta del SVID | [Validacion.md#v03](Validacion.md#v03) |
|  | Rotación continua | [Validacion.md#v06](Validacion.md#v06) |
|  | Bundle actualizado | [Validacion.md#v10](Validacion.md#v10) |
| 4 · mTLS y autorización por identidad | mTLS obligatorio | [Validacion.md#v08](Validacion.md#v08) |
|  | Validación de la hoja | [Validacion.md#v09](Validacion.md#v09) |
|  | Dominio de confianza | [Validacion.md#v04](Validacion.md#v04) |
|  | Autorización por identidad | [Validacion.md#v05](Validacion.md#v05) |
| 5 · Queda registrado | Evento sin material criptográfico | [Validacion.md#v07](Validacion.md#v07) |
|  | Campos del evento de decisión | [Validacion.md#v12](Validacion.md#v12) |

**Amenazas cubiertas:** [Suplantación de servicio](Validacion.md#v02) · [Credencial estática filtrada](Validacion.md#v03) · [Identidad de otro dominio](Validacion.md#v04) · [Identidad vencida](Validacion.md#v06) · [Llamada sin identidad](Validacion.md#v08) · [Certificado de firma como identidad](Validacion.md#v09) · [Clave retirada que sigue aceptada](Validacion.md#v10)

**Fundamentos (SPIFFE, NIST SP 800-207 y SP 800-53, cláusulas leídas):** [SPIFFE · SVID](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-207 · Zero Trust](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | S · Suplantación | Un proceso de otro grupo del nodo abre el socket del agente y pide identidad | Permisos del socket: solo el grupo del workload puede conectar | Permisos del socket del agente | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Un proceso no registrado declara los selectores de otro workload para que el agente le dé su identidad | El agente identifica al llamante por la plataforma y no por los selectores que el llamante declara | Atestación obligatoria | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Emisión de una identidad no registrada o más amplia que la atestada | Registro explícito de identidades y selectores; el emisor firma solo lo atestado | Atestación obligatoria | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F07 | S · Suplantación | La misma clave de la autoridad firma SVID de dos entornos (por ejemplo, pruebas y producción) y la identidad de uno se acepta en el otro | Una clave de autoridad por dominio de confianza | Clave de autoridad por dominio de confianza | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La clave privada del SVID queda en una imagen, variable de entorno o archivo y se filtra | Sin credenciales estáticas en el workload y vida corta del SVID, que acota el uso de una clave filtrada | Vigencia del SVID; Sin credenciales estáticas | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F04 | S · Suplantación | Un servicio presenta una identidad de otro dominio de confianza | El receptor solo acepta el dominio de confianza configurado y verifica la cadena contra su bundle | Dominio de confianza | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | E · Elevación de privilegios | Un servicio válido llama a una función que no le corresponde | Autorización por identidad con lista de pares permitidos y denegación por defecto | Autorización por identidad | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F04 | S · Suplantación | Uso de una identidad vencida | Rechazar SVID vencidos y renovar antes del vencimiento | Rotación del SVID; Vigencia del SVID | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F04 | S · Suplantación | Una llamada sin certificado de cliente se acepta y el receptor no sabe quién llama | mTLS obligatorio: sin SVID no hay conexión | mTLS entre servicios | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F04 | S · Suplantación | El receptor acepta como identidad un certificado de firma (CA) o uno con más de un URI SAN | Validar que sea una hoja, con un solo URI SAN y esquema spiffe | Validación de la hoja del SVID | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | El receptor sigue confiando en una clave retirada de la autoridad porque su bundle no se actualiza | Indicación de refresco del bundle y actualización del bundle del receptor en ese plazo | Actualización del bundle de confianza | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F05 | R · Repudio | Las emisiones y las rotaciones no se pueden atribuir a una identidad | Evento por emisión y rotación con los campos mínimos | Campos del evento de decisión | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F05 | I · Divulgación de información | El evento guarda la clave privada del SVID o un encabezado de autorización | El evento excluye claves privadas y cabeceras | Datos excluidos de la telemetría | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F09 | R · Repudio | Una decisión del receptor, permitida o denegada, no se puede atribuir a una identidad | Evento por decisión con los campos mínimos | Campos del evento de decisión | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) por flujo.** F01 (workload al agente), F02 (agente al emisor), F03 (entrega del SVID y la clave), F04 (llamada mTLS entre zonas), F05 y F09 (eventos al registro) y F08 (receptor y su bundle de confianza) cruzan zonas o llevan identidad o secretos. F07 (emisor a la autoridad raíz) tiene ambos extremos en la zona «Emisión de identidad» y se analiza por llevar la firma que sostiene el aislamiento entre dominios. F06 queda declarado en «Flujos sin análisis STRIDE».

**Filas que comparten parámetro.** «Atestación obligatoria» (V02) respalda F01 (selector declarado por el llamante) y F02 (emisión de una identidad más amplia que la atestada): la primera comprueba al llamante y la segunda lo que el emisor firma. «Campos del evento de decisión» (V12) respalda F05 R (emisiones y rotaciones) y F09 R (decisiones del receptor). F09 es un flujo nuevo, agregado porque las decisiones del receptor, que V01 y V05 esperan en el registro, no tenían flujo ni fila STRIDE. En F05, la fila I (claves en el evento) pasa a «Datos excluidos de la telemetría» (V07); antes ambas filas citaban ese parámetro.

### Flujos sin análisis STRIDE

| Flujo | Razón declarada en `arquitectura.json` | Riesgo residual |
|---|---|---|
| F06 · agente a la atestación del nodo y del proceso | Ambos extremos están en la zona «Nodo del workload»; no cruza un límite de confianza ni lleva secretos. La amenaza de un selector declarado por el llamante se analiza en F01 (V02) | La fuerza de la atestación depende de lo que el agente puede verificar del nodo y del proceso; el patrón no parametriza esa verificación |

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Workload → Agente local | Solicitud de identidad | pid, selector | ✅ canal local | El agente verifica el proceso |
| F06 | Agente local → Atestación del nodo y del proceso | Atestación | nodo, selectores | 🔒 interno | Sin atestación no hay identidad |
| F02 | Agente local → Emisor de identidad | Solicitud de firma | CSR, identidad | 🔒 interno | Se emite solo a lo atestado |
| F07 | Emisor de identidad → Autoridad raíz | Firma | certificado | 🔒 interno | La clave raíz no sale de su límite |
| F03 | Agente local → Workload | Entrega | SVID, bundle | 🔒 secreto | Vida corta, rotación automática |
| F04 | Workload → Servicio receptor | mTLS | SVID, ID de servicio | 🔒 identidad | El receptor autoriza por identidad |
| F08 | Servicio receptor → Bundle de confianza | Validación | cadena, vigencia | 🔒 interno | Un certificado fuera del bundle se rechaza |
| F05 | Agente local → Registro protegido | Evento | identidad, resultado | evento sin secretos | Nunca se registra la clave |
| F09 | Servicio receptor → Registro protegido | Evento de decisión | identidad, par, decisión, motivo | evento sin secretos | Cada decisión del receptor queda registrada con las dos identidades y sin material criptográfico. |
<!-- /atlas:interfaces -->

Ejemplo sintético de identidad (los valores son ficticios): el SVID es un certificado X.509 cuyo nombre alternativo (URI SAN) es el identificador del workload.

```text
spiffe://example.invalid/ns/pagos/sa/facturador
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Sin credenciales estáticas | `evitar` | Emisor de identidad | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5 (f) y (g): cambiar o refrescar los autenticadores según el período o los eventos que se definan y protegerlos contra divulgación y modificación. Cobertura parcial: el control no prohíbe los secretos de larga vida; `evitar` es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Dominio de confianza | `explícito` | Emisor de identidad | [SPIFFE · Trust Domain and Bundle](https://github.com/spiffe/spiffe/blob/main/standards/SPIFFE_Trust_Domain_and_Bundle.md) · sección 6.2: cuando la autenticación no distingue dominios de confianza y acepta todo SVID que encadene a una raíz de confianza, las políticas de autorización necesitan configurarse explícitamente para comprobar el nombre del dominio de confianza del SVID; y conviene mantener una correspondencia uno a uno entre dominio de confianza y clave raíz (contrastada con el texto de la especificación SPIFFE en github.com/spiffe/spiffe, leída el 2026-12-22); [SPIFFE · Workload API](https://github.com/spiffe/spiffe/blob/main/standards/SPIFFE_Workload_API.md) · sección 4.6: quien autentica elige el bundle del dominio de confianza que presenta el SVID; si no hay un bundle que coincida, el par no es de confianza (contrastada con el texto de la especificación SPIFFE en github.com/spiffe/spiffe, leída el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Atestación obligatoria | `activa` | Agente local | [SPIFFE · Workload Endpoint](https://github.com/spiffe/spiffe/blob/main/standards/SPIFFE_Workload_Endpoint.md) · sección 5: el endpoint no debe exigir autenticación directa al cliente y, en su lugar, los implementadores deberían (SHOULD) hacer comprobaciones externas de autenticidad, como la inspección del kernel o la consulta al orquestador. Cobertura parcial: la especificación lo dice como recomendación (SHOULD); que el patrón lo exija es criterio propio (contrastada con el texto de la especificación SPIFFE en github.com/spiffe/spiffe, leída el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Permisos del socket del agente | `0660, solo el grupo del workload` | Agente local | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V02 |
| Vigencia del SVID | `3600 s` | Emisor de identidad | [SPIFFE · SPIFFE ID](https://github.com/spiffe/spiffe/blob/main/standards/SPIFFE-ID.md) · sección 4.1.1: los SVID valen por un período limitado, sobre todo para reducir la probabilidad de una clave comprometida y el daño asociado. Cobertura parcial: no da un valor; 3600 s es hipótesis de laboratorio (contrastada con el texto de la especificación SPIFFE en github.com/spiffe/spiffe, leída el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Rotación del SVID | `a la mitad de la vigencia` | Agente local | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| mTLS entre servicios | `obligatorio` | Servicio receptor | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-9: identificar y autenticar de forma única los servicios antes de establecer comunicaciones; la guía menciona los certificados digitales. Cobertura parcial: no nombra TLS mutuo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · sección 2.1, principio 2: toda comunicación debería hacerse de la forma más segura disponible, proteger la confidencialidad y la integridad y dar autenticación de origen (es una recomendación, should, no una exigencia). Cobertura parcial: no nombra TLS mutuo (contrastada con el texto de NIST SP 800-207 leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Autorización por identidad | `lista explícita de pares` | Servicio receptor | [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · sección 2.1, principios 3 y 4: la autorización a un recurso no concede automáticamente acceso a otro, y la identidad del cliente puede incluir la identidad de un servicio como parte de la política de acceso. Cobertura parcial: no habla de lista de pares ni de denegación por defecto; son criterio del patrón (contrastada con el texto de NIST SP 800-207 leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Datos excluidos de la telemetría | `claves privadas y cabeceras` | Telemetría y registro | [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · sección «Data to exclude»: por lo general no deberían registrarse directamente los tokens de acceso, las claves de cifrado y otros secretos primarios ni las contraseñas de autenticación, sino eliminarse, enmascararse, aplicarles hash o cifrarse. Cobertura parcial: no nombra los encabezados de autorización ni el material privado del SVID (contrastada con la hoja de Logging de OWASP leída el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Validación de la hoja del SVID | `hoja, un solo URI SAN, esquema spiffe` | Servicio receptor | [SPIFFE · X509-SVID](https://github.com/spiffe/spiffe/blob/main/standards/X509-SVID.md) · sección 5.2: quien valida debe asegurar que cA sea false y que keyCertSign y cRLSign no estén activos, que el esquema sea spiffe, que el SPIFFE ID tenga una ruta que no sea la raíz y rechazar los SVID con más de un URI SAN (contrastada con el texto de la especificación SPIFFE en github.com/spiffe/spiffe, leída el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Clave de autoridad por dominio de confianza | `una clave por dominio` | Emisor de identidad | [SPIFFE · Trust Domain and Bundle](https://github.com/spiffe/spiffe/blob/main/standards/SPIFFE_Trust_Domain_and_Bundle.md) · secciones 2 y 6.2: se aconseja con fuerza que cada clave de autoridad se use en un solo dominio de confianza; compartirla degrada el aislamiento (por ejemplo, entre pruebas y producción) y la buena práctica es mantener una correspondencia uno a uno entre dominio y clave raíz. Cobertura parcial: la especificación lo recomienda y admite compartir con comprobaciones adicionales (contrastada con el texto de la especificación SPIFFE en github.com/spiffe/spiffe, leída el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
| Actualización del bundle de confianza | `refresco cada 300 s` | Servicio receptor | [SPIFFE · Trust Domain and Bundle](https://github.com/spiffe/spiffe/blob/main/standards/SPIFFE_Trust_Domain_and_Bundle.md) · secciones 4.1.2 y 6.1: el parámetro spiffe_refresh_hint debería (SHOULD) fijarse; omitirlo probablemente afecta la capacidad de revocar de prisa las claves comprometidas, y sin indicación el cliente debería usar un intervalo relativamente bajo (por ejemplo, cinco minutos). Cobertura parcial: el valor de 300 s toma ese ejemplo y es hipótesis de laboratorio; la especificación no fija un plazo (contrastada con el texto de la especificación SPIFFE en github.com/spiffe/spiffe, leída el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Campos del evento de decisión | `identidad, par, decisión, motivo y versión de la política` | Telemetría y registro | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: el registro debe permitir establecer qué ocurrió, cuándo, dónde, la fuente, el resultado y la identidad asociada. Cobertura parcial: no nombra `request_id`, `peer_spiffe_id`, `reason_code` ni la versión de política (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Sin credenciales estáticas | IA-5 (f) y (g) piden cambiar o refrescar los autenticadores y protegerlos; no prohíben los secretos de larga vida. `evitar` es criterio del patrón |
| Dominio de confianza | La sección 6.2 de la especificación de dominios y bundles dice que, si la autenticación no distingue dominios, las políticas de autorización necesitan comprobar el dominio de forma explícita y aconseja un dominio por clave raíz; la sección 4.6 de la Workload API dice que sin bundle que coincida el par no es de confianza |
| Atestación obligatoria | La especificación del Workload Endpoint (sección 5) dice que el endpoint no debe exigir autenticación al cliente y que los implementadores **deberían** (SHOULD) hacer comprobaciones externas, como la inspección del kernel o la consulta al orquestador. Que el patrón la exija es criterio propio |
| Permisos del socket del agente | **Hipótesis.** La especificación (secciones 2 y 3) pide que el endpoint se exponga localmente (SHOULD) y prefiere el socket de dominio Unix; no dice nada sobre el modo del archivo |
| Vigencia del SVID | La sección 4.1.1 de la especificación de SPIFFE ID dice que los SVID valen por un período limitado para reducir el riesgo de una clave comprometida; no da un valor. 3600 s es hipótesis de laboratorio |
| Rotación del SVID | **Hipótesis.** Ninguna fuente leída fija cuándo renovar; la fracción de la vigencia es criterio de ingeniería |
| mTLS entre servicios | IA-9 pide autenticar los servicios antes de comunicar y su guía menciona los certificados; el principio 2 de SP 800-207 recomienda (should) protección y autenticación de origen. Ninguno nombra TLS mutuo |
| Autorización por identidad | SP 800-207 (principios 3 y 4) dice que la autorización a un recurso no concede automáticamente otro y que la identidad del cliente puede ser la de un servicio. Lista de pares y denegación por defecto son criterio del patrón |
| Datos excluidos de la telemetría | La hoja de Logging nombra tokens de acceso, claves de cifrado y otros secretos primarios, y contraseñas; no nombra los encabezados de autorización ni el material privado del SVID. Uso de la hoja sujeto a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md) |
| Validación de la hoja del SVID | La sección 5.2 de la especificación X509-SVID lo dice (MUST) para cA, keyCertSign, cRLSign, esquema, ruta y URI SAN múltiples |
| Clave de autoridad por dominio de confianza | La especificación lo aconseja con fuerza y admite compartir la clave si emisor y receptores comprueban el dominio; no lo exige |
| Actualización del bundle de confianza | La especificación dice que `spiffe_refresh_hint` debería fijarse y, sin indicación, sugiere un intervalo relativamente bajo, por ejemplo cinco minutos; no fija un plazo. 300 s es hipótesis de laboratorio |
| Campos del evento de decisión | AU-3 pide tipo, cuándo, dónde, fuente, resultado e identidad; no nombra `request_id`, `peer_spiffe_id`, `reason_code` ni la versión de política |

Quedan dos hipótesis declaradas: «Permisos del socket del agente» y «Rotación del SVID». Los demás parámetros tienen una cláusula leída con la cobertura parcial dicha en la cita; los valores numéricos (3600 s, 300 s, la mitad de la vigencia) siguen siendo hipótesis de laboratorio. El caso V04 citaba el parámetro «Dominio de confianza explícito», que no existía; ahora cita «Dominio de confianza».

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Sin credenciales estáticas | `evitar` | el workload no guarda claves ni secretos de larga vida; la identidad se obtiene al ejecutarse | Una clave estática filtrada se usa sin límite de tiempo. | Exige desplegar agente y emisor; migrar servicio a servicio. | V03 |
| Dominio de confianza | `explícito` | un dominio de confianza definido; los receptores rechazan identidades de otros dominios | Se aceptan identidades de dominios no previstos. | La federación entre dominios requiere configurarse a propósito. | V04 |
| Atestación obligatoria | `activa` | la identidad solo se emite tras comprobar qué es el workload por la plataforma (por ejemplo, espacio de nombres y cuenta de servicio), no por los selectores que el llamante declara | Cualquier proceso obtiene una identidad. | Más registros que mantener y selectores que acertar. | V02 |
| Permisos del socket del agente | `0660, solo el grupo del workload` | el socket local solo es accesible por los workloads previstos | Otro proceso del nodo usa el agente. | Un permiso demasiado estricto impide que el workload obtenga identidad. | V02 |
| Vigencia del SVID | `3600 s` | corta, del orden de minutos a pocas horas; no hay un valor normativo único (hipótesis) | Una identidad robada sirve durante más tiempo. | Más firmas, más carga y más dependencia del emisor. | V03 |
| Rotación del SVID | `a la mitad de la vigencia` | renovar antes del vencimiento (por ejemplo, a la mitad de la vigencia); la fracción es criterio de ingeniería | Si se renueva tarde, el workload pierde identidad por un fallo transitorio. | Renovar demasiado pronto multiplica la carga sobre el emisor. | V06 |
| mTLS entre servicios | `obligatorio` | toda llamada entre servicios usa mTLS con el SVID | Llamadas sin identidad verificable. | Impacto en latencia y en herramientas de depuración. | V08 |
| Autorización por identidad | `lista explícita de pares` | el receptor decide por el nombre de la identidad con denegación por defecto | Cualquier servicio con identidad válida llama a todo. | Mantener la lista de pares permitidos. | V05 |
| Datos excluidos de la telemetría | `claves privadas y cabeceras` | nunca registrar claves ni material de identidad | El registro expone material utilizable. | Menos contexto forense: se compensa con el identificador de la identidad. | V07 |
| Validación de la hoja del SVID | `hoja, un solo URI SAN, esquema spiffe` | el receptor valida que el certificado sea una hoja con un solo URI SAN de esquema spiffe y ruta no vacía antes de autorizar | Un certificado de firma o uno con varios nombres se acepta como identidad de servicio. | Una biblioteca que no expone estos campos obliga a validar a mano; un certificado atípico legítimo se rechaza. | V09 |
| Clave de autoridad por dominio de confianza | `una clave por dominio` | cada dominio de confianza tiene su propia clave de autoridad; si se comparte, el emisor y los receptores comprueban el dominio de cada identidad | Una implementación que solo comprueba la cadena acepta identidades de cualquier dominio que use la misma clave. | Más claves que custodiar y rotar, una por dominio. | V11 |
| Actualización del bundle de confianza | `refresco cada 300 s` | el receptor actualiza su bundle como máximo cada 300 s (hipótesis de laboratorio; el tope de la política es una hora) | Una clave retirada por compromiso sigue aceptada hasta el siguiente refresco. | Más consultas al publicador del bundle y más dependencia de su disponibilidad. | V10 |
| Campos del evento de decisión | `identidad, par, decisión, motivo y versión de la política` | cada emisión, rotación y decisión lleva timestamp, request_id, spiffe_id, peer_spiffe_id, decision, reason_code y policy_version | No se puede reconstruir quién llamó a quién ni con qué resultado. | Más volumen de registro; se acota con la exclusión de material criptográfico. | V12 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Agente local | [Atestación y permisos del socket](config.yaml) | [Otro proceso pide identidad](Validacion.md#v02) |
| Emisor de identidad | [Dominio de confianza y vigencia](config.yaml) | [Vigencia y credenciales estáticas](Validacion.md#v03)<br>[Rotación](Validacion.md#v06)<br>[Clave de autoridad por dominio](Validacion.md#v11) |
| Servicio receptor | [mTLS y autorización por identidad](config.yaml) | [Identidad de otro dominio](Validacion.md#v04)<br>[Identidad no autorizada](Validacion.md#v05)<br>[Llamada sin certificado de cliente](Validacion.md#v08)<br>[Certificado que no es una hoja](Validacion.md#v09)<br>[Bundle desactualizado](Validacion.md#v10)<br>[Identidad válida](Validacion.md#v01) |
| Telemetría y registro | [Campos y exclusiones](config.yaml) | [Registro sin claves](Validacion.md#v07)<br>[Campos del evento de decisión](Validacion.md#v12) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado sin conexión el 2026-12-22: 34 verificaciones pasan (17 reglas, 13 de parámetro a caso y 4 de coherencia). En copias con un valor relajado cada vez (`identity.trust_domain`, `static_credentials`, `svid_ttl_seconds`, `rotate_at_fraction_of_ttl`, `authority_key_scope`, `attestation.required`, `selectors`, `agent_socket_mode`, `authorization.mtls_required`, `authorize_by`, `allowed_peers`, `default_decision`, `validate_leaf`, `bundle.refresh_hint_seconds`, `telemetry.exclude` y `telemetry.fields` con `private_key` agregado y sin los campos mínimos), una regla falla por cada modificación, diecisiete en total. |
| [`pruebas/test_workload_simulado.py`](pruebas/test_workload_simulado.py) | Escrito a mano, no generado. Levanta un agente y un receptor simulados en 127.0.0.1, con un emisor y un nodo en memoria, que leen `config.yaml`; los certificados son registros JSON con los campos que la validación mira, no X.509 reales, y el reloj lo mueve la prueba. Comprueba por HTTP el criterio de V01 a V12; cada prueba exige que las variantes defectuosas (socket abierto, sin atestación o confiando en el selector declarado, credencial estática o vigencia sin tope, sin dominio explícito, autorización por defecto abierta o sin lista, renovación tardía, claves en el evento, mTLS opcional, sin validar la hoja, bundle sin refresco, una clave para dos dominios, evento incompleto) incumplan el criterio. | Ejecutado sin conexión el 2026-12-22: 12 pruebas pasan (el conjunto conforme cumple y cada defectuoso incumple; V01 no tiene variante). No prueba SPIRE, un apretón de manos TLS ni un X.509 real. |

Casos que siguen en parte manuales contra un entorno real (modo «Parcial»): el permiso real del socket y la identificación del proceso por el kernel (V02), el apretón de manos mTLS (V04 y V08), el análisis de un X.509 real (V09: el esquema distinto de spiffe y la ruta vacía solo los exige la variante conforme) y la distribución real del bundle (V10). No se ejecutó nada contra un entorno real.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_workload_simulado.py -v   # offline, agente y receptor simulados en 127.0.0.1
```

## Operación y escenarios de fallo

- Emisor no disponible: los SVID vigentes siguen sirviendo hasta vencer; después los workloads pierden identidad. Dimensionar vida y disponibilidad del emisor en conjunto.
- Agente caído: el workload no puede renovar; alertar antes de que venza el SVID.
- Workload comprometido: se retira su registro y su identidad deja de renovarse; el impacto dura hasta el vencimiento del SVID.
- Rotación del bundle de confianza: debe distribuirse antes de usar la nueva autoridad. Una clave retirada por compromiso sigue aceptada hasta que el receptor refresca su bundle (V10).
- Un certificado con forma inesperada (de firma, con varios nombres) se rechaza y queda registrado (V09).

## Riesgo residual y límites

- **Revocación:** los SVID de vida corta limitan el daño, pero no se revocan al instante; la sección 4.1.1 de la especificación de SPIFFE ID dice que cambiar o revocar una afirmación en un sistema vivo es lento porque todos los SVID con la afirmación anterior deben vencer. La mitigación es la vigencia corta.
- **Ventana del bundle:** tras retirar una clave, el receptor la acepta hasta su siguiente refresco (V10 documenta esa ventana).
- **Dependencia del emisor y del agente:** si fallan, los workloads pierden identidad. La disponibilidad queda ligada a ellos. No hay parámetro ni caso sobre una avalancha de solicitudes al emisor.
- **Atestación:** su fuerza depende de lo que el agente puede verificar del workload (por ejemplo, la plataforma que lo ejecuta). Un workload comprometido del mismo nodo con el mismo selector obtiene la misma identidad.
- **Clave de la autoridad:** el patrón no parametriza su custodia ni su exposición; solo el aislamiento entre dominios (V11).
- **Flujo sin análisis STRIDE:** F06 (sección «Flujos sin análisis STRIDE»).
- **Dos hipótesis declaradas:** «Permisos del socket del agente» y «Rotación del SVID» no tienen cláusula en las fuentes leídas.
- **Valores:** 3600 s, 300 s y la renovación a la mitad de la vigencia son hipótesis de laboratorio. Las cláusulas de la especificación SPIFFE, NIST SP 800-207, NIST SP 800-53 (OSCAL 5.2.0) y la hoja de Logging de OWASP se contrastaron con su texto el 2026-12-22. La hoja de Logging está sujeta a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md). Ninguna prueba se ejecutó contra un entorno real.
- **Supuestos:** el dominio de confianza está bien definido y el socket local del agente solo es accesible por su workload.
- **`Baseline.md` y `contrato.json`:** son el material original; `contrato.json` numera sus flujos F01 a F04 con otro criterio que `arquitectura.json` y el contrato habla de un «Agente y emisor SPIFFE» único. No se alinearon para no romper sus enlaces e IDs.

## Adopción

1. Definir el dominio de confianza y la convención de nombres de identidad.
2. Desplegar el emisor y los agentes en un entorno de pruebas.
3. Registrar los workloads con sus criterios de atestación.
4. Migrar un par de servicios a mTLS con autorización por identidad y retirar sus claves estáticas.
5. Medir rotación y fallos antes de extender.
6. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [SPIFFE](https://spiffe.io/docs/latest/spiffe-about/overview/): identidad de workload, SVID y Workload API. Cláusulas leídas en las especificaciones publicadas en [github.com/spiffe/spiffe](https://github.com/spiffe/spiffe/tree/main/standards) el 2026-12-22: SPIFFE ID (sección 4.1.1), X509-SVID (sección 5.2), Trust Domain and Bundle (secciones 2, 4.1.2, 6.1 y 6.2), Workload API (sección 4.6) y Workload Endpoint (secciones 2, 3 y 5). La especificación no fija vigencias ni modo de archivo del socket; la atestación del llamante la dice como recomendación (SHOULD).
- [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final): principios 2, 3 y 4 de la sección 2.1, leídos en el texto oficial. Cobertura parcial dicha en cada cita; no habla de lista de pares ni de denegación por defecto.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IA-5 (f) y (g), IA-9 y AU-3. Texto y guía contrastados con el catálogo OSCAL 5.2.0. IA-5 no prohíbe los secretos de larga vida e IA-9 no nombra TLS mutuo.
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): «Data to exclude». Uso sujeto a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md).
- [OSA SP-010 Identity Management](../../../../osa/patterns/sp-010.md) y [OSA SP-029 Zero Trust Architecture](../../../../osa/patterns/sp-029.md): las tarjetas listan amenazas con sus controles NIST, sin cláusulas. Correspondencia: T-IM-007 (compromiso de identidades de máquina: claves de API y certificados; la tarjeta no lista controles) con «Sin credenciales estáticas» y «Vigencia del SVID» (V03), en parte; T-ZTA-002 (robo y repetición de credenciales; IA-02, IA-05, SC-08, AC-12) con «mTLS entre servicios» (V08) y «Rotación del SVID» (V06), en parte; T-ZTA-005 (intermediario en la red interna; SC-08, SC-13, SC-23, IA-08) con «mTLS entre servicios» (V08), en parte. OSA no trata la validación de la hoja, el aislamiento de la clave por dominio, el refresco del bundle ni la atestación: «Validación de la hoja del SVID» (V09), «Clave de autoridad por dominio de confianza» (V11), «Actualización del bundle de confianza» (V10) y «Atestación obligatoria» (V02) no tienen respaldo en OSA. Correspondencias orientativas.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
