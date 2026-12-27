# Descubrimiento pasivo y asignación de propietario

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. La superficie expuesta se descubre con fuentes pasivas autorizadas y cada activo se asigna a un propietario antes de actuar sobre él.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-26, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Descubrimiento pasivo, verificación de propiedad y alcance, asignación de dueño y remediación por proceso autorizado |
| Alcance ampliado (versión 0.2) | Lista cerrada de fuentes pasivas, frescura de la observación, unión por identificador único de activo, alcance con aprobación registrada, autorización de una prueba activa por activo, confirmación solo del dueño asignado, cierre con un cambio autorizado, plazo y escalamiento, respuesta mínima, ocho campos del evento y registro de solo anexar |
| Fuera de alcance | Escaneos activos y pruebas de penetración |
| Fuera de alcance ampliado (versión 0.2) | La CMDB real y su calidad; el escaneo, la priorización y el seguimiento de vulnerabilidades (capacidad Gestión de Vulnerabilidades); el proceso de cambios real; la autenticación del canal del dueño; cualquier consulta real a DNS, a registros de certificados o a fuentes de terceros |

## Aplicabilidad

**Úsalo cuando:** se desconoce qué activos de la organización están expuestos a Internet y quién responde por cada uno.

**No lo uses (o adáptalo) cuando:** el inventario ya es completo y se mantiene con evidencia.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un equipo despliega un portal de pruebas en la nube con un dominio propio y lo olvida. Meses después aparece en una lista pública con una versión vulnerable. Nadie sabía que existía, y cuando se encuentra, nadie sabe a quién pertenece.

**La idea.** El correlador reúne datos de fuentes pasivas de una lista cerrada (registros de DNS, certificados) y propone activos expuestos. Verifica que el activo es de la organización y está en un alcance aprobado, lo une con otras observaciones del mismo activo y lo asigna a un dueño. Solo el dueño asignado confirma, y cierra como remediado con un cambio autorizado; si no responde en el plazo, el caso escala. No se hacen pruebas activas sin autorización del activo.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se descubren activos de forma pasiva**

Registros DNS, certificados y otras fuentes de una lista cerrada, sin escanear de manera intrusiva.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph FUE["Inventario DNS y certificados<br/>&nbsp;"]
  A["👤 Inventario DNS y certificados<br/>datos externos"]
 end
 subgraph COR["Correlador de exposición<br/>&nbsp;"]
  B["🛡 Correlador de exposición<br/>propiedad y alcance"]
 end
 A -->|"F01 · observaciones de fuentes pasivas"| B
 B -->|"F03 · resultado"| A
 style FUE fill:#f5f5f4,stroke:#78716c,stroke-width:1.5px,color:#1f2937
 style COR fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Inventario DNS y certificados → Correlador de exposición | Fuentes pasivas autorizadas | hostname, cert_ref, asset_ref, source, observed_at | 🔒 interno | El analista verifica propiedad y alcance; no ejecuta pruebas activas sobre terceros. |
| F03 | Correlador de exposición → Inventario DNS y certificados | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se acota con alcance y autorización**

Solo se actúa dentro del alcance aprobado; una prueba activa exige la autorización del activo.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ALZ["Alcance y autorización<br/>&nbsp;"]
  ALC[("📋 Alcance aprobado<br/>dominios y rangos")]
  AUT{{"✅ Autorización de prueba activa"}}
 end
 subgraph COR["Correlador de exposición<br/>&nbsp;"]
  B["🛡 Correlador de exposición<br/>propiedad y alcance"]
 end
 ALC -->|"F08 · alcance aprobado"| B
 B -->|"F09 · solicitar prueba activa"| AUT
 style ALZ fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style COR fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Alcance aprobado → Correlador de exposición | Lista de alcance | patron, aprobado_por | 🔒 interno | El correlador usa solo las entradas con una aprobación registrada. |
| F09 | Correlador de exposición → Autorización de prueba activa | Solicitud de autorización | asset_ref, autorizacion, solicitante | 🔒 interno | La autorización debe corresponder al activo solicitado. |

**3. Se correlaciona con la CMDB**

El correlador resuelve el activo con un identificador único y su propietario.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph COR["Correlador de exposición<br/>&nbsp;"]
  B["🛡 Correlador de exposición<br/>propiedad y alcance"]
  CMD[("🗂 CMDB y propiedad")]
  RES{{"🔗 Resolución de activo"}}
 end
 B -->|"F05 · resolver activo"| RES
 RES -->|"F06 · buscar propietario"| CMD
 style COR fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Correlador de exposición → Resolución de activo | Resolución | dominio, certificado, asset_ref | 🔒 interno | Un activo sin identificar se marca |
| F06 | Resolución de activo → CMDB y propiedad | Consulta de CMDB | asset_id, dueño | 🔒 interno | Sin dueño: escala |

**4. El dueño confirma o rechaza**

Solo el dueño asignado responde; sin respuesta en el plazo, el caso escala; el activo sin dueño queda marcado.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph COR["Correlador de exposición<br/>&nbsp;"]
  B["🛡 Correlador de exposición<br/>propiedad y alcance"]
 end
 subgraph DUE["Dueño del activo<br/>&nbsp;"]
  C[("⚙ Dueño de activo<br/>confirma y remedia")]
  SLA{{"⏱ Plazo de confirmación"}}
 end
 subgraph REG["Registro<br/>&nbsp;"]
  L[("🗄 Registro protegido")]
 end
 B -->|"F02 · hallazgo de activo"| C
 C -->|"F10 · confirmación o rechazo del dueño"| B
 C -->|"F07 · plazo de confirmación"| SLA
 B -.->|"F04 · decisión y correlación"| L
 style COR fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style DUE fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style REG fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Correlador de exposición → Dueño de activo | Hallazgo de activo | exposure_id, hostname, owner_status, verification | 🔒 interno | El dueño confirma el activo y la remediación por un proceso autorizado. |
| F10 | Dueño de activo → Correlador de exposición | Respuesta del dueño por canal autenticado | exposure_id, actor_ref, accion, change_ref, motivo | 🔒 interno | El correlador compara la identidad del canal con el dueño asignado y exige la referencia de cambio para cerrar como remediado. |
| F07 | Dueño de activo → Plazo de confirmación | Evento programado | caso, vencimiento | 🔒 interno | El silencio escala |
| F04 | Correlador de exposición → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, exposure_id, asset_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟫 Terceros · 🟨 Gobierno y decisión · 🟧 Borde · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Inventario DNS y certificados<br/>datos externos
 participant n_ALC as 📋 Alcance aprobado<br/>dominios y rangos
 participant n_AUT as ✅ Autorización de prueba activa
 participant n_B as 🛡 Correlador de exposición<br/>propiedad y alcance
 participant n_CMD as 🗂 CMDB y propiedad
 participant n_RES as 🔗 Resolución de activo
 participant n_C as ⚙ Dueño de activo<br/>confirma y remedia
 participant n_SLA as ⏱ Plazo de confirmación
 participant n_L as 🗄 Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se descubren activos de forma pasiva
 n_A->>n_B: F01 · observaciones de fuentes pasivas
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_ALC,n_B: 2. Se acota con alcance y autorización
 n_ALC->>n_B: F08 · alcance aprobado
 n_B->>n_AUT: F09 · solicitar prueba activa
 end
 rect rgb(255,244,229)
 Note over n_B,n_RES: 3. Se correlaciona con la CMDB
 n_B->>n_RES: F05 · resolver activo
 n_RES->>n_CMD: F06 · buscar propietario
 end
 rect rgb(245,243,255)
 Note over n_B,n_L: 4. El dueño confirma o rechaza
 n_B->>n_C: F02 · hallazgo de activo
 n_C->>n_B: F10 · confirmación o rechazo del dueño
 n_C->>n_SLA: F07 · plazo de confirmación
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de un descubrimiento

Una fuente pasiva de una lista cerrada, por ejemplo un registro de certificados o de DNS pasivo, informa un nombre de host con su fecha de observación (F01). El correlador comprueba la fuente, que el dominio pertenezca a la organización, que esté dentro de un alcance con aprobación registrada (F08) y que la observación no tenga más de 30 días. Une las observaciones del mismo activo con un identificador único (F05) y busca el dueño en la CMDB (F06). El hallazgo llega al dueño (F02): si no hay dueño, queda marcado como «sin dueño» y se escala al responsable del dominio; si el dueño no responde en 10 días, también se escala (F07). Solo el dueño asignado confirma o rechaza, y cierra como remediado con la referencia de un cambio autorizado (F10). Una prueba activa solo se solicita con la autorización de ese activo (F09, F01), y este patrón no la ejecuta. El origen recibe la decisión y un código de motivo (F03), y cada decisión deja un evento de ocho campos, sin datos personales ni secretos, en un registro de solo anexar (F04).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Descubrir sin tocar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Pruebas activas con autorización explícita"]:::ctl
  c1_2["Fuentes pasivas autorizadas"]:::ctl
  c1_3["Frescura de la observación"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3
 end
 subgraph S2["2 · Verificar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Verificación de propiedad obligatoria"]:::ctl
  c2_2["Identificador único de activo"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Acotar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Alcance aprobado"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Asignar y cerrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Propietario obligatorio por activo"]:::ctl
  c4_2["Confirmación del dueño asignado"]:::ctl
  c4_3["Plazo de confirmación y escalamiento"]:::ctl
  c4_4["Cierre con cambio autorizado"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3 ~~~ c4_4
 end
 subgraph S5["5 · Registrar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Datos excluidos del registro"]:::ctl
  c5_2["Campos del evento de descubrimiento"]:::ctl
  c5_3["Registro de solo anexar"]:::ctl
  c5_4["Respuesta mínima al origen"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c5_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v14" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Se actúa sobre un dominio que no pertenece a la organización"]:::amen
  g1_2["Un escaneo activo sin autorización"]:::amen
  g1_3["Una observación de una fuente no autorizada se toma como evidencia"]:::amen
  g1_4["No se puede demostrar cuándo se vio el activo y una observación vieja se trata como actual"]:::amen
  g1_5["El alcance se amplía sin aprobación y habilita actuar sobre dominios que nadie aprobó"]:::amen
  g1_6["Una autorización dada para un activo se usa para pedir una prueba sobre otro"]:::amen
  g1_7["Dos observaciones del mismo activo crean dos hallazgos y el dueño recibe duplicados o contradictorios"]:::amen
  g1_8["Activos expuestos sin dueño"]:::amen
  g1_9["No se sabe quién respondió"]:::amen
  g1_10["Alguien que no es el dueño asignado confirma o rechaza el hallazgo"]:::amen
  g1_11["Un hallazgo se cierra como remediado sin que nadie haya aprobado un cambio"]:::amen
  g1_12["El dueño no responde y el hallazgo queda abierto sin que nadie lo escale"]:::amen
  g1_13["La respuesta revela por qué falló la validación"]:::amen
  g1_14["No se puede demostrar qué decisión se tomó y por qué"]:::amen
  g1_15["El registro guarda credenciales o tokens"]:::amen
  g1_16["Se modifica o borra un hallazgo o un evento ya registrado"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14 ~~~ g1_15 ~~~ g1_16
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-115, SP 800-137, CSF 2.0 y ATT&CK con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · RA-5"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · CA-8"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CM-8"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CA-2"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · AU-9"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_15 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_16 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Descubrir sin tocar** — _¿Con qué fuentes?_<br>Si falla: pruebas sobre terceros o activos que no existen.
- **2 · Verificar** — _¿Es nuestro y es uno solo?_<br>Si falla: actuar sobre activos ajenos o duplicados.
- **3 · Acotar** — _¿Está en el alcance?_<br>Si falla: actividad fuera del alcance.
- **4 · Asignar y cerrar** — _¿Quién es el dueño y cómo cierra?_<br>Si falla: activos sin responsable o cerrados sin remediar.
- **5 · Registrar** — _¿Se puede auditar?_<br>Si falla: sin rastro, o con datos sensibles en el registro.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Descubrir sin tocar | Pruebas activas con autorización explícita | [Validacion.md#v01](Validacion.md#v01) |
|  | Fuentes pasivas autorizadas | [Validacion.md#v05](Validacion.md#v05) |
|  | Frescura de la observación | [Validacion.md#v08](Validacion.md#v08) |
| 2 · Verificar | Verificación de propiedad obligatoria | [Validacion.md#v02](Validacion.md#v02) |
|  | Identificador único de activo | [Validacion.md#v07](Validacion.md#v07) |
| 3 · Acotar | Alcance aprobado | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Asignar y cerrar | Propietario obligatorio por activo | [Validacion.md#v06](Validacion.md#v06) |
|  | Confirmación del dueño asignado | [Validacion.md#v09](Validacion.md#v09) |
|  | Plazo de confirmación y escalamiento | [Validacion.md#v13](Validacion.md#v13) |
|  | Cierre con cambio autorizado | [Validacion.md#v10](Validacion.md#v10) |
| 5 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
|  | Campos del evento de descubrimiento | [Validacion.md#v11](Validacion.md#v11) |
|  | Registro de solo anexar | [Validacion.md#v12](Validacion.md#v12) |
|  | Respuesta mínima al origen | [Validacion.md#v14](Validacion.md#v14) |

**Riesgos cubiertos:** [Se actúa sobre un dominio que no pertenece a la organización](Validacion.md#v02) · [Un escaneo activo sin autorización](Validacion.md#v01) · [Una observación de una fuente no autorizada se toma como evidencia](Validacion.md#v05) · [No se puede demostrar cuándo se vio el activo y una observación vieja se trata como actual](Validacion.md#v08) · [El alcance se amplía sin aprobación y habilita actuar sobre dominios que nadie aprobó](Validacion.md#v03) · [Una autorización dada para un activo se usa para pedir una prueba sobre otro](Validacion.md#v01) · [Dos observaciones del mismo activo crean dos hallazgos y el dueño recibe duplicados o contradictorios](Validacion.md#v07) · [Activos expuestos sin dueño](Validacion.md#v06) · [No se sabe quién respondió](Validacion.md#v11) · [Alguien que no es el dueño asignado confirma o rechaza el hallazgo](Validacion.md#v09) · [Un hallazgo se cierra como remediado sin que nadie haya aprobado un cambio](Validacion.md#v10) · [El dueño no responde y el hallazgo queda abierto sin que nadie lo escale](Validacion.md#v13) · [La respuesta revela por qué falló la validación](Validacion.md#v14) · [No se puede demostrar qué decisión se tomó y por qué](Validacion.md#v11) · [El registro guarda credenciales o tokens](Validacion.md#v04) · [Se modifica o borra un hallazgo o un evento ya registrado](Validacion.md#v12)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-115, SP 800-137, CSF 2.0 y ATT&CK con su texto):** [NIST SP 800-53 Rev.5 · RA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Se actúa sobre un dominio que no pertenece a la organización | Verificar propiedad antes de actuar | Verificación de propiedad obligatoria | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Un escaneo activo sin autorización | Pruebas activas solo con autorización explícita | Pruebas activas con autorización explícita | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Una observación de una fuente no autorizada se toma como evidencia | Aceptar solo fuentes de la lista cerrada | Fuentes pasivas autorizadas | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F01 | R · Repudio | No se puede demostrar cuándo se vio el activo y una observación vieja se trata como actual | Rechazar observaciones con más de 30 días | Frescura de la observación | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | El alcance se amplía sin aprobación y habilita actuar sobre dominios que nadie aprobó | Usar solo entradas de alcance con aprobación registrada | Alcance aprobado | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F09 | E · Elevación de privilegios | Una autorización dada para un activo se usa para pedir una prueba sobre otro | La autorización debe corresponder al activo | Pruebas activas con autorización explícita | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F05 | T · Manipulación | Dos observaciones del mismo activo crean dos hallazgos y el dueño recibe duplicados o contradictorios | Un identificador único por activo | Identificador único de activo | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | Activos expuestos sin dueño | Asignar propietario a cada activo y escalar si no lo hay | Propietario obligatorio por activo | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F02 | R · Repudio | No se sabe quién respondió | Registro de la propiedad, de la decisión y de quién respondió | Campos del evento de descubrimiento | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F10 | S · Suplantación | Alguien que no es el dueño asignado confirma o rechaza el hallazgo | Solo el dueño asignado responde; la identidad la entrega el canal | Confirmación del dueño asignado | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F10 | T · Manipulación | Un hallazgo se cierra como remediado sin que nadie haya aprobado un cambio | Cierre solo con referencia de un cambio autorizado | Cierre con cambio autorizado | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F07 | D · Denegación de servicio | El dueño no responde y el hallazgo queda abierto sin que nadie lo escale | Escalar al responsable del dominio al vencer el plazo | Plazo de confirmación y escalamiento | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al origen | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión, con el hallazgo y el activo | Campos del evento de descubrimiento | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales, tokens y datos personales del dueño | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | T · Manipulación | Se modifica o borra un hallazgo o un evento ya registrado | Registro de solo anexar | Registro de solo anexar | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Etiquetas STRIDE.** Una prueba activa sin autorización o con la de otro activo (F01, F09) es elevación de privilegios; una fuente fuera de la lista (F01) y la confirmación de quien no es el dueño (F10) son suplantación. Actuar sobre un dominio ajeno (F01), ampliar el alcance sin aprobación (F08), duplicar el inventario (F05), cerrar sin un cambio (F10) y modificar el registro (F04) afectan la integridad, es decir manipulación. La respuesta con detalle y el registro con secretos (F03, F04) son divulgación, y «no se sabe quién respondió» es repudio.

**Riesgos de proceso.** Cuatro filas no encajan del todo en la categoría STRIDE con que se etiquetan y se declaran aquí como riesgos de proceso, no como ataques: la fila R de F01 (una observación vieja se trata como actual, un riesgo de calidad del dato), las filas D de F02 y F07 (activos sin dueño y dueño sin respuesta, un riesgo de que el trabajo quede sin atender) y la fila T de F05 (duplicados en el inventario). Se mantienen con esa etiqueta porque cada una tiene mitigación, parámetro y caso (revisión v1 de la tanda 1, punto 8).

**Filas reasignadas y nuevas.** La fila D de F02 «Activos expuestos sin dueño» citaba «Alcance aprobado» (V03), que prueba otra cosa: ahora cita «Propietario obligatorio por activo» (V06). La fila R de F02 «No se sabe quién respondió» citaba «Verificación de propiedad obligatoria» (V02): ahora cita «Campos del evento de descubrimiento» (V11). La de F03 y la R de F04 citaban «Datos excluidos del registro» (V04) para una respuesta con detalle y para la falta de evidencia: ahora citan «Respuesta mínima al origen» (V14) y «Campos del evento de descubrimiento» (V11). Se conservan las filas T y E de F01 (V02, V01) y la I de F04 (V04). Son nuevas las demás filas, los flujos F08, F09 y F10 y los nodos «Alcance aprobado», «Autorización de prueba activa» y el registro, que pasó a su propia zona.

### Flujos sin análisis STRIDE

Un flujo, con razón declarada ([ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) y [ADR-010](../../../../.atlas/decisiones/ADR-010-lectura-de-flujos-sin-stride.md)):

- **F06 (CMDB):** consulta de lectura dentro de la misma zona; lleva el identificador del activo y una referencia al dueño, sin secretos. Riesgo residual: una CMDB con dueños desactualizados, que acota el caso de activo sin dueño (V06) y que F10 compensa porque solo el dueño asignado confirma (V09).

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Inventario DNS y certificados → Correlador de exposición | Fuentes pasivas autorizadas | hostname, cert_ref, asset_ref, source, observed_at | 🔒 interno | El analista verifica propiedad y alcance; no ejecuta pruebas activas sobre terceros. |
| F08 | Alcance aprobado → Correlador de exposición | Lista de alcance | patron, aprobado_por | 🔒 interno | El correlador usa solo las entradas con una aprobación registrada. |
| F09 | Correlador de exposición → Autorización de prueba activa | Solicitud de autorización | asset_ref, autorizacion, solicitante | 🔒 interno | La autorización debe corresponder al activo solicitado. |
| F05 | Correlador de exposición → Resolución de activo | Resolución | dominio, certificado, asset_ref | 🔒 interno | Un activo sin identificar se marca |
| F06 | Resolución de activo → CMDB y propiedad | Consulta de CMDB | asset_id, dueño | 🔒 interno | Sin dueño: escala |
| F02 | Correlador de exposición → Dueño de activo | Hallazgo de activo | exposure_id, hostname, owner_status, verification | 🔒 interno | El dueño confirma el activo y la remediación por un proceso autorizado. |
| F10 | Dueño de activo → Correlador de exposición | Respuesta del dueño por canal autenticado | exposure_id, actor_ref, accion, change_ref, motivo | 🔒 interno | El correlador compara la identidad del canal con el dueño asignado y exige la referencia de cambio para cerrar como remediado. |
| F07 | Dueño de activo → Plazo de confirmación | Evento programado | caso, vencimiento | 🔒 interno | El silencio escala |
| F03 | Correlador de exposición → Inventario DNS y certificados | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Correlador de exposición → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, exposure_id, asset_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"exposure_id": "EX-01", "hostname": "portal.lab.example", "asset_ref": "A-100", "owner_status": "assigned", "verification": "confirmed", "observed_at": "2030-01-21"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Pruebas activas con autorización explícita | `solo con autorización` | Correlador de exposición | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-5: analizar los resultados del monitoreo de vulnerabilidades y remediar las vulnerabilidades legítimas según una evaluación de riesgo de la organización (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-8: realizar pruebas de penetración con la frecuencia y sobre los sistemas que defina la organización; la guía las describe como una evaluación especializada que va más allá del escaneo automatizado de vulnerabilidades (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · §7.2: el plan de evaluación o las reglas de enfrentamiento (ROE) deben seguirse salvo que se obtenga un permiso específico para desviarse, normalmente por escrito (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Verificación de propiedad obligatoria | `requerida` | Correlador de exposición | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-8: mantener un inventario de componentes que refleje el sistema con exactitud, incluya todos sus componentes, no cuente dos veces ninguno y tenga la información necesaria para rendir cuentas de cada componente; revisarlo y actualizarlo con la frecuencia definida (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST CSF 2.0 (CSWP 29)](https://www.nist.gov/publications/nist-cybersecurity-framework-csf-20) · ID.AM-01 e ID.AM-02: se mantienen inventarios del hardware y del software, servicios y sistemas gestionados por la organización (contrastada con el texto del documento, leído el 2026-12-26); [NIST SP 800-137](https://csrc.nist.gov/pubs/sp/800/137/final) · capítulo 2, ejemplo del inventario de componentes (antes de §2.1): si el inventario resulta inexacto, se analiza la causa de la inexactitud y se responde, por ejemplo, actualizando el inventario (contrastada con el texto del documento, leído el 2026-12-26; apoyo parcial: trata de la exactitud del inventario, no de verificar la propiedad de un dominio) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Alcance aprobado | `aprobado` | Correlador de exposición | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-2: elaborar un plan de evaluación de controles que describa su alcance y asegurar que lo revise y apruebe el responsable de autorizar o su delegado antes de evaluar (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · Apéndice B, §1.2: el alcance de las reglas de enfrentamiento identifica los límites de la prueba en términos de acciones y resultados esperados (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales, tokens, contenido de sesión y contacto del dueño` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final) · §5.1.3: evitar registrar datos sensibles innecesarios, como contraseñas; cuando sea posible, configurar el registro para no guardarlos (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Fuentes pasivas autorizadas | `lista cerrada` | Correlador de exposición | [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · §4.1: el descubrimiento pasivo registra las direcciones de los equipos activos observando el tráfico sin enviar ningún paquete de sondeo, tarda más que el activo y puede no ver equipos que no emiten tráfico durante el período; la información recibida rara vez es del todo exacta (contrastada con el texto del documento, leído el 2026-12-26; apoyo parcial: describe el descubrimiento pasivo de red con un sniffer, no la consulta de registros DNS ni de certificados de terceros); [MITRE ATT&CK, técnica T1596](https://attack.mitre.org/techniques/T1596/) · los adversarios pueden buscar en bases de datos técnicas abiertas, como registros de dominios y certificados y colecciones públicas de datos de red, información sobre sus víctimas para usarla al apuntar (contrastada con el texto de la página, leída el 2026-12-26; apoyo parcial: describe el uso de esas fuentes por adversarios, no una lista de fuentes autorizadas) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Propietario obligatorio por activo | `un dueño por activo` | Correlador de exposición | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-8 (guía): la información necesaria para rendir cuentas de un componente incluye, entre otros datos, el nombre del sistema y los propietarios del software, y para componentes en red los nombres de máquina y las direcciones de red (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-8 (guía): la guía explica que evitar el doble conteo evita la falta de rendición de cuentas que ocurre cuando no se conoce el propietario del componente ni su sistema, y que para ello hace falta un identificador único por componente (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Identificador único de activo | `un identificador por activo` | Correlador de exposición | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-8: mantener un inventario de componentes que refleje el sistema con exactitud, incluya todos sus componentes, no cuente dos veces ninguno y tenga la información necesaria para rendir cuentas de cada componente; revisarlo y actualizarlo con la frecuencia definida (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-8 (guía): la guía explica que evitar el doble conteo evita la falta de rendición de cuentas que ocurre cuando no se conoce el propietario del componente ni su sistema, y que para ello hace falta un identificador único por componente (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Frescura de la observación | `30 días` | Correlador de exposición | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-8: mantener un inventario de componentes que refleje el sistema con exactitud, incluya todos sus componentes, no cuente dos veces ninguno y tenga la información necesaria para rendir cuentas de cada componente; revisarlo y actualizarlo con la frecuencia definida (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · §4.1: las herramientas de descubrimiento continuo o programado a intervalos regulares dan resultados más exactos que las ejecuciones esporádicas (contrastada con el texto del documento, leído el 2026-12-26; apoyo parcial: trata del descubrimiento de red, no del vencimiento de una observación) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Confirmación del dueño asignado | `solo el dueño asignado` | Dueño de activo | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Cierre con cambio autorizado | `referencia de cambio` | Dueño de activo | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: revisar los cambios propuestos sujetos a control de configuración y aprobarlos o rechazarlos considerando su impacto en seguridad y privacidad, documentar la decisión e implementar solo los cambios aprobados; la guía incluye entre estos cambios los que remedian vulnerabilidades (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-5: analizar los resultados del monitoreo de vulnerabilidades y remediar las vulnerabilidades legítimas según una evaluación de riesgo de la organización (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Campos del evento de descubrimiento | `ocho campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría con el contenido definido en AU-3 para los tipos de evento definidos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Registro de solo anexar | `solo anexar` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría y las herramientas de registro del acceso, la modificación y el borrado no autorizados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final) · §5.1.3: los usuarios no deben poder renombrar, borrar ni hacer otras operaciones sobre los archivos de registro (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
| Plazo de confirmación y escalamiento | `10 días` | Dueño de activo | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
| Respuesta mínima al origen | `código de motivo` | Correlador de exposición | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para corregir, sin revelar información que pueda explotarse, y mostrarlos solo a quien corresponda (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V14 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

El catálogo OSCAL 5.2.0 (copia local) se leyó el 2026-12-26 para RA-5, CA-8, CM-8, CA-2, CM-3, AC-3, AU-3, AU-9, AU-12 y SI-11. Se extrajo el texto de los PDF de NIST SP 800-115 (2008), SP 800-137 (2011), SP 800-92 (2006) y del NIST CSF 2.0 (CSWP 29, febrero de 2024) y se leyeron los pasajes citados; el estado vigente de SP 800-115, SP 800-137 y SP 800-92 no se verificó porque la página de csrc.nist.gov exige JavaScript. De MITRE ATT&CK se leyó la página de la técnica T1596. No se leyó D3FEND ni SP 800-61. Las citas dicen qué texto se leyó y qué no cubre.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Pruebas activas con autorización explícita | RA-5 y CA-8 tratan del escaneo y de las pruebas de penetración; SP 800-115 §7.2 pide seguir el plan o las reglas de enfrentamiento y obtener permiso específico, normalmente por escrito, para desviarse. **Parcial:** esas reglas son de quien evalúa; ninguna fuente dice que un correlador necesite la autorización de un activo concreto. Es la forma del patrón |
| Verificación de propiedad obligatoria | CM-8 pide un inventario exacto de los componentes de la organización; CSF 2.0 ID.AM-01 e ID.AM-02 piden inventarios de lo gestionado por la organización; SP 800-137 trata de la causa de un inventario inexacto. **Parcial:** ninguna define cómo se prueba que un dominio es propio |
| Alcance aprobado | CA-2 pide un plan con su alcance, aprobado antes de evaluar; SP 800-115, Apéndice B §1.2, define el alcance de las reglas de enfrentamiento. **Parcial:** ambas tratan de evaluaciones, no de un descubrimiento pasivo |
| Datos excluidos del registro | AU-3 dice qué debe contener un registro; SP 800-92 §5.1.3 pide evitar registrar datos sensibles innecesarios. **Parcial:** ninguna enumera el contacto del dueño, credenciales y tokens; esa lista es del patrón |
| Fuentes pasivas autorizadas | SP 800-115 §4.1 describe el descubrimiento pasivo de red; ATT&CK T1596 muestra que los registros de dominios y certificados informan sobre un objetivo. **Hipótesis:** ninguna dice qué fuentes autorizar; SP 800-115 trata de un sniffer en la red, no de registros de terceros |
| Propietario obligatorio por activo | La guía de CM-8 incluye a los propietarios del software entre la información de rendición de cuentas y explica el riesgo de no conocer el propietario. **Parcial:** no dice qué hacer con un activo sin dueño; escalarlo es del patrón |
| Identificador único de activo | CM-8 pide no contar dos veces un componente y su guía pide un identificador único. El criterio de unión entre nombre de host y certificado es del patrón |
| Frescura de la observación | CM-8 pide revisar y actualizar el inventario con la frecuencia definida; SP 800-115 §4.1 dice que el descubrimiento programado es más exacto que el esporádico. **Hipótesis (valor):** los 30 días son del laboratorio; ninguna fuente fija un número |
| Confirmación del dueño asignado | AC-3 pide hacer cumplir las autorizaciones aprobadas. **Hipótesis:** AC-3 no trata de dueños de activos ni de confirmar hallazgos |
| Cierre con cambio autorizado | CM-3 pide revisar y aprobar los cambios sujetos a control, y su guía incluye los que remedian vulnerabilidades; RA-5 pide remediar según una evaluación de riesgo. **Parcial:** ninguna pide una referencia de cambio para cerrar un hallazgo |
| Campos del evento de descubrimiento | AU-3 y AU-12 dicen qué debe contener un registro y que se genere. **Hipótesis (valor):** los ocho campos son criterio del patrón |
| Registro de solo anexar | AU-9 y SP 800-92 §5.1.3 piden proteger los registros de modificaciones y borrados. **Parcial:** «solo anexar» sale de SP 800-92 para archivos de registro, no para un registro de hallazgos |
| Plazo de confirmación y escalamiento | **Hipótesis sin cita:** el README ya decía que el caso escala sin respuesta en el plazo; los 10 días son del laboratorio |
| Respuesta mínima al origen | SI-11 pide mensajes de error sin información explotable y mostrados solo a quien corresponda. **Parcial:** no trata de fuentes de descubrimiento |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Pruebas activas con autorización explícita | `solo con autorización` | el descubrimiento es pasivo; una prueba activa exige una autorización explícita del dueño para ese activo | Pruebas activas contra activos de terceros o sin que el dueño lo sepa. | Solo pasivo puede dejar activos sin verificar; se compensa pidiendo la autorización. | V01 |
| Verificación de propiedad obligatoria | `requerida` | antes de asignar o actuar, se comprueba que el activo pertenece a la organización | Se asigna y se actúa sobre activos ajenos, por ejemplo un dominio parecido registrado por un tercero. | Verificar retrasa la asignación. Ninguna fuente define cómo se prueba la propiedad de un dominio: es una regla del patrón. | V02 |
| Alcance aprobado | `aprobado` | el descubrimiento se limita a dominios y rangos con una aprobación registrada | Actividad fuera del alcance legal o contractual. | Un alcance estrecho deja activos sin descubrir. CA-2 trata de evaluar controles y SP 800-115 de pruebas de seguridad; ninguno trata del alcance de un descubrimiento pasivo. | V03 |
| Datos excluidos del registro | `credenciales, tokens, contenido de sesión y contacto del dueño` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens, contenido de sesión ni el contacto personal del dueño | El registro se convierte en otra fuente de secretos y de datos personales. | Menos detalle para investigar; se compensa con referencias a la evidencia. Ninguna fuente enumera el contacto del dueño: es criterio del patrón. | V04 |
| Fuentes pasivas autorizadas | `lista cerrada` | el correlador acepta observaciones solo de las fuentes pasivas de una lista cerrada que aprueba el responsable del patrón | Una fuente no revisada introduce activos falsos o datos con restricciones de uso. | Una lista corta deja pasar activos que otra fuente sí vería. La lista es del patrón. | V05 |
| Propietario obligatorio por activo | `un dueño por activo` | cada activo tiene un dueño; sin dueño, se marca y se escala al responsable del dominio en lugar de asignarlo al azar | Hallazgos sobre activos que nadie atiende. | Exigir dueño frena activos legítimos mientras se completa la CMDB. Quién recibe la escalada lo decide la organización. | V06 |
| Identificador único de activo | `un identificador por activo` | varias observaciones del mismo activo (nombre de host, certificado) se unen en un solo hallazgo con un identificador único | Dos hallazgos del mismo activo llegan a dueños distintos o se cuentan dos veces. | Unir de más mezcla activos distintos. El criterio de unión es del patrón. | V07 |
| Frescura de la observación | `30 días` | una observación con más de 30 días no se asigna; se pide una observación nueva | Se asigna un activo que ya no existe o que cambió de dueño. | Un plazo corto rechaza fuentes que se actualizan poco. El valor es una hipótesis de laboratorio: ninguna fuente fija un número. | V08 |
| Confirmación del dueño asignado | `solo el dueño asignado` | solo el dueño asignado confirma, rechaza o remedia un hallazgo, y la identidad la entrega el canal autenticado | Cualquiera cierra un hallazgo ajeno y lo borra de la lista de pendientes. | Un solo dueño bloquea el cierre si no está disponible; se resuelve con un suplente registrado. AC-3 trata de hacer cumplir autorizaciones, no de dueños de activos. | V09 |
| Cierre con cambio autorizado | `referencia de cambio` | un hallazgo se cierra como remediado solo con la referencia de un cambio autorizado; rechazarlo como no propio exige un motivo | Un hallazgo se da por remediado sin que nadie haya cambiado nada. | Exigir un cambio retrasa el cierre de lo que se remedia con una acción menor. | V10 |
| Campos del evento de descubrimiento | `ocho campos` | cada decisión deja un evento con sello de tiempo, correlación, sujeto, decisión, motivo, versión de política, identificador del hallazgo y del activo | Sin esos campos no se reconstruye qué se decidió sobre qué activo. | Más campos exigen más cuidado para no registrar datos personales. AU-3 no fija ocho campos. | V11 |
| Registro de solo anexar | `solo anexar` | el registro de hallazgos y de decisiones solo admite anexar; modificar o borrar una entrada se rechaza | Un hallazgo incómodo se borra o se reescribe y no queda rastro. | Corregir un error exige una entrada nueva que referencie la anterior. | V12 |
| Plazo de confirmación y escalamiento | `10 días` | si el dueño no responde en 10 días, el hallazgo se escala al responsable del dominio y queda registrado | Un hallazgo sin respuesta queda abierto sin que nadie lo vea. | Un plazo corto escala hallazgos que el dueño sí atiende. Ninguna fuente fija un número: el valor es del laboratorio. | V13 |
| Respuesta mínima al origen | `código de motivo` | el origen recibe la decisión y un código de motivo; el detalle va al registro | La respuesta enseña por qué una observación se rechazó y cómo evitarlo. | Menos información para quien opera la fuente; el analista consulta el registro. | V14 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Correlador de exposición | [Parámetros del componente](config.yaml) | [Pruebas activas con autorización explícita](Validacion.md#v01)<br>[Verificación de propiedad obligatoria](Validacion.md#v02)<br>[Alcance aprobado](Validacion.md#v03)<br>[Fuentes pasivas autorizadas](Validacion.md#v05)<br>[Propietario obligatorio por activo](Validacion.md#v06)<br>[Identificador único de activo](Validacion.md#v07)<br>[Frescura de la observación](Validacion.md#v08)<br>[Respuesta mínima al origen](Validacion.md#v14) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del evento de descubrimiento](Validacion.md#v11)<br>[Registro de solo anexar](Validacion.md#v12) |
| Dueño de activo | [Parámetros del componente](config.yaml) | [Confirmación del dueño asignado](Validacion.md#v09)<br>[Cierre con cambio autorizado](Validacion.md#v10)<br>[Plazo de confirmación y escalamiento](Validacion.md#v13) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_descubrimiento_simulado.py`](pruebas/test_descubrimiento_simulado.py) | Criterio de V01 a V14 contra un correlador de exposición simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), con una CMDB, un alcance y fuentes sintéticos en memoria, y contra variantes defectuosas de `config.yaml`. No hay DNS, certificados, CMDB ni activos reales; nada se descubre, se escanea ni se ataca, y la solicitud de una prueba activa solo recibe una decisión. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1 y datos en memoria
```

## Operación y escenarios de fallo

- Activo sin dueño: se marca «sin dueño» y se escala al responsable del dominio; no se asigna al azar.
- Dueño sin respuesta: se escala a los 10 días y queda un evento.
- Falso positivo: el dueño asignado rechaza con un motivo y el hallazgo se cierra.
- Activo expuesto crítico: se escala al dueño con plazo; el cierre como remediado exige un cambio autorizado.
- Fuente que deja de informar: sus activos envejecen y pasan a «observación obsoleta»; se pide una observación nueva.
- Hallazgo mal registrado: se anexa una entrada que referencia la anterior; no se edita.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; SP 800-115, SP 800-137, SP 800-92 y CSF 2.0 con su PDF; ATT&CK con su página. OWASP API Security no aplica a este patrón, que no es una API.
- **MITRE D3FEND:** no se leyó y su host (`d3fend.mitre.org`) no está en `sources.json`: fuente no registrada. Se propone su registro en la nota de la ola; no se citó.
- **SP 800-115, SP 800-137 y SP 800-92:** son de 2008, 2011 y 2006; el estado vigente no se verificó. Se usan como criterio de ingeniería, no como requisito.
- **Valores:** los de `config.yaml` (30 días de frescura, 10 días de plazo) son hipótesis de laboratorio. Los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real. El simulador comprueba que `config.yaml` active las reglas del patrón, no que un correlador real las cumpla. Quedan manuales la autorización y la ejecución reales de una prueba activa (V01), la prueba real de propiedad de un dominio (V02), la aprobación real del alcance (V03), el registro real (V04, V11), la elección de las fuentes (V05), la CMDB real (V06), el criterio real de unión (V07), la frecuencia de cada fuente (V08), la autenticación del canal (V09), que el cambio exista y remedie (V10), la protección del almacenamiento (V12), el calendario y los días hábiles (V13) y los mensajes de error reales (V14).
- **Dependencia con Gestión de Vulnerabilidades:** el hallazgo confirmado y la prueba activa autorizada pasan a esa capacidad, que decide el escaneo y la priorización. Solo se registra; no se editó.
- **Dependencia con los dominios 04 y 09:** la identidad del dueño y su autenticación (dominio 04) y los activos en la nube (dominio 09) condicionan V06 y V09. Solo se registra.
- **Citas:** no tuvieron revisión independiente.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.

## Adopción

1. Reunir las fuentes pasivas y aprobar una lista cerrada.
2. Definir el alcance y registrar quién lo aprueba.
3. Asignar dueños por dominio y completar la CMDB de los activos expuestos.
4. Acordar el plazo de confirmación y a quién se escala.
5. Exigir la referencia de un cambio para cerrar como remediado.
6. Guardar las decisiones en un registro de solo anexar, con los ocho campos y sin datos personales.
7. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): RA-5, CA-8, CM-8, CA-2, CM-3, AC-3, AU-3, AU-9, AU-12 y SI-11. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-26; la página de csrc.nist.gov no se leyó.
- [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final): §4.1, §7.2 y Apéndice B §1.2. Se leyeron los pasajes citados del PDF el 2026-12-26; el estado vigente no se verificó.
- [NIST SP 800-137](https://csrc.nist.gov/pubs/sp/800/137/final): capítulo 2, ejemplo del inventario de componentes. Se leyó el pasaje citado del PDF el 2026-12-26.
- [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final): §5.1.3. Se leyó el pasaje citado del PDF el 2026-12-26.
- [NIST CSF 2.0](https://www.nist.gov/publications/nist-cybersecurity-framework-csf-20): ID.AM-01 e ID.AM-02. Se leyó el PDF CSWP 29 (nvlpubs.nist.gov) el 2026-12-26; el enlace apunta a la página de la publicación en nist.gov (host registrado).
- [MITRE ATT&CK, técnica T1596](https://attack.mitre.org/techniques/T1596/): versión 1.0 de la técnica, modificada el 24 de octubre de 2025. Se leyó la página el 2026-12-26 (host registrado).
- [OSA SP-046 External Attack Surface Management](../../../../osa/patterns/sp-046.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-046/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta local. Es un equivalente parcial: trata del descubrimiento continuo, la exposición y el gobierno del programa, y este patrón cubre solo el descubrimiento pasivo y la asignación de dueño. Coinciden en CM-8 y RA-5 como controles críticos y en la amenaza T-EASM-002 (activos expuestos fuera del control de cambios) y T-EASM-009 (dominios parecidos al de la organización). La tarjeta no trata de autorizar una prueba activa por activo ni de autenticar al dueño.
- Los demás valores (30 días, 10 días, los ocho campos) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
