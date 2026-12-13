# Identidad de workload con SVID (SPIFFE)

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Cada workload recibe una identidad verificable y de vida corta, sin credenciales estáticas; no prescribe SPIRE ni otro emisor concreto.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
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
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("📈 Registro protegido")]
 end
 A -.->|"F05 · evento sin material criptográfico"| L
 style WL fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Agente local → Registro protegido | Evento | identidad, resultado | evento sin secretos | Nunca se registra la clave |

_Zonas: 🟩 Aplicación · 🟦 Identidad · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F08 se detallan en «Detalle de interfaces y datos»._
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
 end
```
<!-- /atlas:secuencia -->

## Controles por etapa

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
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Identidad de vida corta"]
  direction TB
  sp3[" "]:::sep
  c3_1["Vigencia corta del SVID"]:::ctl
  c3_2["Rotación continua"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · mTLS y autorización por identidad"]
  direction TB
  sp4[" "]:::sep
  c4_1["Dominio de confianza"]:::ctl
  c4_2["Autorización por identidad"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 subgraph S5["5 · Queda registrado"]
  direction TB
  sp5[" "]:::sep
  c5_1["Evento sin material criptográfico"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v07" "Abrir en el repositorio" _blank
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
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (por tema, sin contrastar)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["SPIFFE · SVID"]:::fund
  g2_2["NIST SP 800-207 · Zero Trust"]:::fund
  g2_3["NIST SP 800-53 · IA-5"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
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
| 3 · Identidad de vida corta | Vigencia corta del SVID | [Validacion.md#v03](Validacion.md#v03) |
|  | Rotación continua | [Validacion.md#v06](Validacion.md#v06) |
| 4 · mTLS y autorización por identidad | Dominio de confianza | [Validacion.md#v04](Validacion.md#v04) |
|  | Autorización por identidad | [Validacion.md#v05](Validacion.md#v05) |
| 5 · Queda registrado | Evento sin material criptográfico | [Validacion.md#v07](Validacion.md#v07) |

**Amenazas cubiertas:** [Suplantación de servicio](Validacion.md#v02) · [Credencial estática filtrada](Validacion.md#v03) · [Identidad de otro dominio](Validacion.md#v04) · [Identidad vencida](Validacion.md#v06)

**Fundamentos (por tema, sin contrastar):** [SPIFFE · SVID](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-207 · Zero Trust](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 · IA-5](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | S · Suplantación | Otro proceso del nodo pide identidad usando el socket | Permisos del socket y atestación del llamante | Permisos del socket del agente; Atestación obligatoria | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Emisión de una identidad no registrada o más amplia | Registro explícito de identidades y selectores | Atestación obligatoria | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | Clave privada del SVID filtrada o guardada en claro | Vida corta y clave solo en memoria | Vigencia del SVID; Sin credenciales estáticas | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F04 | S · Suplantación | Un servicio presenta una identidad de otro dominio de confianza | Verificar el dominio de confianza y la cadena | Dominio de confianza | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | E · Elevación de privilegios | Un servicio válido llama a una función que no le corresponde | Autorización por identidad con lista de pares permitidos | Autorización por identidad | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | S · Suplantación | Uso de una identidad vencida | Rechazar SVID vencidos y rotar de forma continua | Rotación del SVID | [V06](Validacion.md#v06) | guía manual, no ejecutado |
| F05 | R · Repudio | Emisiones y decisiones sin atribución | Evento por emisión y rotación con la identidad | Datos excluidos de la telemetría | [V07](Validacion.md#v07) | guía manual, no ejecutado |
<!-- /atlas:stride -->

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
| Sin credenciales estáticas | `evitar` | Emisor de identidad | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5 Authenticator Management (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Dominio de confianza | `explícito` | Emisor de identidad | [SPIFFE · conceptos](https://spiffe.io/docs/latest/spiffe-about/overview/) · trust domain (versión sin contrastar) | sugerido | identificada, sin contrastar con la cláusula | V04 |
| Atestación obligatoria | `activa` | Agente local | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V02 |
| Permisos del socket del agente | `0660, solo el grupo del workload` | Agente local | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V02 |
| Vigencia del SVID | `3600 s` | Emisor de identidad | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V03 |
| Rotación del SVID | `a la mitad de la vigencia` | Agente local | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| mTLS entre servicios | `obligatorio` | Servicio receptor | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Autorización por identidad | `lista explícita de pares` | Servicio receptor | [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · decisión de acceso por identidad (sin contrastar) | sugerido | identificada, sin contrastar con la cláusula | V05 |
| Datos excluidos de la telemetría | `claves privadas y cabeceras` | Telemetría y registro | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Sin credenciales estáticas | `evitar` | el workload no guarda claves ni secretos de larga vida; la identidad se obtiene al ejecutarse | Una clave estática filtrada se usa sin límite de tiempo. | Exige desplegar agente y emisor; migrar servicio a servicio. | V03 |
| Dominio de confianza | `explícito` | un dominio de confianza definido; los receptores rechazan identidades de otros dominios | Se aceptan identidades de dominios no previstos. | La federación entre dominios requiere configurarse a propósito. | V04 |
| Atestación obligatoria | `activa` | la identidad solo se emite tras comprobar qué es el workload (por ejemplo, espacio de nombres y cuenta de servicio) | Cualquier proceso obtiene una identidad. | Más registros que mantener y selectores que acertar. | V02 |
| Permisos del socket del agente | `0660, solo el grupo del workload` | el socket local solo es accesible por los workloads previstos | Otro proceso del nodo usa el agente. | Un permiso demasiado estricto impide que el workload obtenga identidad. | V02 |
| Vigencia del SVID | `3600 s` | corta, del orden de minutos a pocas horas; no hay un valor normativo único (hipótesis) | Una identidad robada sirve durante más tiempo. | Más firmas, más carga y más dependencia del emisor. | V03 |
| Rotación del SVID | `a la mitad de la vigencia` | renovar antes del vencimiento (por ejemplo, a la mitad de la vigencia); la fracción es criterio de ingeniería | Si se renueva tarde, el workload pierde identidad por un fallo transitorio. | Renovar demasiado pronto multiplica la carga sobre el emisor. | V06 |
| mTLS entre servicios | `obligatorio` | toda llamada entre servicios usa mTLS con el SVID | Llamadas sin identidad verificable. | Impacto en latencia y en herramientas de depuración. | V05 |
| Autorización por identidad | `lista explícita de pares` | el receptor decide por el nombre de la identidad con denegación por defecto | Cualquier servicio con identidad válida llama a todo. | Mantener la lista de pares permitidos. | V05 |
| Datos excluidos de la telemetría | `claves privadas y cabeceras` | nunca registrar claves ni material de identidad | El registro expone material utilizable. | Menos contexto forense: se compensa con el identificador de la identidad. | V07 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Agente local | [Atestación y permisos del socket](config.yaml) | [Otro proceso pide identidad](Validacion.md#v02) |
| Emisor de identidad | [Dominio de confianza y vigencia](config.yaml) | [Vigencia y credenciales estáticas](Validacion.md#v03)<br>[Rotación](Validacion.md#v06) |
| Servicio receptor | [mTLS y autorización por identidad](config.yaml) | [Identidad de otro dominio](Validacion.md#v04)<br>[Identidad no autorizada](Validacion.md#v05)<br>[Identidad válida](Validacion.md#v01) |
| Telemetría y registro | [Campos y exclusiones](config.yaml) | [Registro sin claves](Validacion.md#v07) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado: pasa; se comprobó que falla si se relaja un valor. |


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Emisor no disponible: los SVID vigentes siguen sirviendo hasta vencer; después los workloads pierden identidad. Dimensionar vida y disponibilidad del emisor en conjunto.
- Agente caído: el workload no puede renovar; alertar antes de que venza el SVID.
- Workload comprometido: se retira su registro y su identidad deja de renovarse; el impacto dura hasta el vencimiento del SVID.
- Rotación del bundle de confianza: debe distribuirse antes de usar la nueva autoridad.

## Riesgo residual y límites

- **Revocación:** los SVID de vida corta limitan el daño, pero no se revocan al instante; la mitigación es la vigencia corta.
- **Dependencia del emisor y del agente:** si fallan, los workloads pierden identidad. La disponibilidad queda ligada a ellos.
- **Atestación:** su fuerza depende de lo que el agente puede verificar del workload (por ejemplo, la plataforma que lo ejecuta).
- **Valores:** vigencias y plazos son hipótesis de laboratorio; las referencias están sin contrastar; ninguna prueba se ejecutó.
- **Supuestos:** el dominio de confianza está bien definido y el socket local del agente solo es accesible por su workload.

## Adopción

1. Definir el dominio de confianza y la convención de nombres de identidad.
2. Desplegar el emisor y los agentes en un entorno de pruebas.
3. Registrar los workloads con sus criterios de atestación.
4. Migrar un par de servicios a mTLS con autorización por identidad y retirar sus claves estáticas.
5. Medir rotación y fallos antes de extender.
6. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [SPIFFE · conceptos](https://spiffe.io/docs/latest/spiffe-about/overview/): identidad de workload, SVID, Workload API. Especificaciones a contrastar con su versión vigente.
- [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final): arquitectura Zero Trust; identidad de workload como parte de la decisión de acceso. Correspondencia temática, sin contrastar.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IA-5 (gestión de autenticadores), SC-12 y SC-17. Controles contrastados con el catálogo OSCAL de NIST (Rev. 5.2.0).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
