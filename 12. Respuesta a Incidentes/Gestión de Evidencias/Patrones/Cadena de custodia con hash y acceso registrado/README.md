# Cadena de custodia con hash y acceso registrado

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Cada evidencia se carga con su hash, se accede solo por caso y cada transferencia queda registrada, con el original inmutable.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-27, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Carga con manifiesto completo, hora en UTC y firma del recolector, hash recalculado, sello de tiempo de la huella, acceso por caso, registro de cada acceso y de cada transferencia en un registro de solo agregar, administración separada de la custodia, transferencia verificada por el receptor, inmutabilidad del original, bloqueo legal y alerta ante todo intento no autorizado |
| Fuera de alcance | Análisis forense de la evidencia y gestión del incidente |
| Fuera de alcance ampliado (versión 0.2) | El repositorio, el almacenamiento de solo agregar y la autoridad de sello de tiempo reales; la emisión y custodia de las claves de firma y de las credenciales de los roles (dominio 04); el algoritmo de hash y de firma, la clasificación de la evidencia y la retención por requisito legal o de privacidad (dominio 08); el canal real de alertas y quién responde (dominio 11); la copia de seguridad de la propia evidencia (capacidad Backup y Restauración, dominio 13); la custodia física de los medios; la adquisición y el análisis de la evidencia (patrón Adquisición y análisis de copia verificada); la declaración y la coordinación del incidente |

## Aplicabilidad

**Úsalo cuando:** se necesita que la evidencia de un incidente sea utilizable ante una auditoría, una investigación o un proceso legal.

**No lo uses (o adáptalo) cuando:** no hay necesidad de custodia formal de evidencia.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Después de un incidente, la evidencia queda en una carpeta compartida que muchas personas pueden editar. Meses más tarde, alguien modificó un archivo y nadie sabe quién ni cuándo; el hash original no se había registrado. La evidencia ya no se puede usar.

**La idea.** El recolector carga cada evidencia con un manifiesto firmado (hash, origen, caso, clasificación, hora en UTC). El repositorio recalcula el hash, verifica la firma, sella la huella con una autoridad de tiempo y limita el acceso al caso. Cada acceso y cada transferencia entre roles se registra en un registro de solo agregar, el receptor verifica el hash, el original queda inmutable y respeta los bloqueos legales, y quien administra la plataforma no toca la evidencia.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se ingresa con hash**

La evidencia entra con caso, clasificación, hash, firma del recolector y sello de tiempo de la huella.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORI["Recolector<br/>&nbsp;"]
  A["🧑🔬 Recolector autorizado<br/>origen de la evidencia"]
 end
 subgraph REP["Repositorio de evidencia<br/>&nbsp;"]
  B["🗃 Repositorio de evidencia<br/>hash, caso, clasificación"]
  HSH[("#⃣ Hash al ingreso")]
 end
 subgraph TSZ["Autoridad de sello de tiempo<br/>&nbsp;"]
  TSA["🕒 Autoridad de sello de tiempo<br/>solo recibe la huella"]
 end
 A -->|"F01 · carga de evidencia 🔒"| B
 B -->|"F05 · calcular y guardar hash"| HSH
 B -->|"F08 · sello de tiempo de la huella"| TSA
 B -->|"F03 · resultado"| A
 style ORI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style REP fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style TSZ fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Recolector autorizado → Repositorio de evidencia | Carga autenticada con manifiesto firmado | evidence_id, case_id, sha256, hash_algorithm, origin, collector_ref, collected_at (UTC), clock_offset_s, firma | 🔒 confidencial | El repositorio valida hash, identidad, firma, caso, clasificación y metadatos. |
| F05 | Repositorio de evidencia → Hash al ingreso | Cálculo de hash | sha256, hora | 🔒 interno | Sin hash no se acepta; el repositorio recalcula el hash y lo compara con el declarado. |
| F08 | Repositorio de evidencia → Autoridad de sello de tiempo | Solicitud de sello de tiempo (RFC 3161) | imprint, hash_algorithm, nonce | 🔒 interno | Solo sale la huella; el repositorio verifica que el sello corresponda a la huella y al algoritmo. |
| F03 | Repositorio de evidencia → Recolector autorizado | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se controla el acceso**

Solo acceden roles autorizados al caso; cada acceso queda registrado y todo intento no autorizado se alerta.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph REP["Repositorio de evidencia<br/>&nbsp;"]
  B["🗃 Repositorio de evidencia<br/>hash, caso, clasificación"]
  ACL{{"🔑 Acceso por rol y caso"}}
 end
 subgraph OPS["Evidencia protegida<br/>&nbsp;"]
  L["🗄 Registro de custodia"]
  ALR["🔔 Alerta de acceso no autorizado"]
 end
 B -->|"F06 · autorizar acceso"| ACL
 B -.->|"F09 · intento no autorizado"| ALR
 B -.->|"F04 · decisión y correlación"| L
 style REP fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Repositorio de evidencia → Acceso por rol y caso | Evaluación de acceso | rol, caso | 🔒 interno | Acceso por mínimo necesario |
| F09 | Repositorio de evidencia → Alerta de acceso no autorizado | Alerta de acceso no autorizado | actor_ref, evidence_id, acción | 🔒 interno | Todo intento no autorizado genera una alerta con el actor y la evidencia afectada, sin credenciales. |
| F04 | Repositorio de evidencia → Registro de custodia | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

**3. Se transfiere con verificación**

Cada transferencia verifica el hash y registra quién entrega y quién recibe.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph REP["Repositorio de evidencia<br/>&nbsp;"]
  B["🗃 Repositorio de evidencia<br/>hash, caso, clasificación"]
 end
 subgraph REV["Custodio y revisor<br/>&nbsp;"]
  C["🧑⚖ Custodio y revisor"]
 end
 B -->|"F02 · transferencia controlada 🔒"| C
 style REP fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style REV fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Repositorio de evidencia → Custodio y revisor | Transferencia controlada y registro | evidence_id, from_role, to_role, transfer_ref, sha256 | 🔒 confidencial | El receptor verifica hash, permiso y registro, y confirma la recepción; el original queda inmutable según la política. |

**4. Se administra sin tocar la evidencia**

Quien administra la plataforma no puede leer, editar ni borrar la evidencia ni su registro.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ADM["Administración del repositorio<br/>&nbsp;"]
  ADN["🔐 Administración del repositorio<br/>sin acceso a la evidencia"]
 end
 subgraph REP["Repositorio de evidencia<br/>&nbsp;"]
  B["🗃 Repositorio de evidencia<br/>hash, caso, clasificación"]
 end
 ADN -.->|"F07 · administración de la plataforma 🔒"| B
 style ADM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style REP fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Administración del repositorio → Repositorio de evidencia | Órdenes administrativas autenticadas | acción, cuenta, objeto, motivo | 🔒 confidencial | El repositorio permite configurar la plataforma pero rechaza que una cuenta de administración lea, edite o borre evidencia o su registro. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟧 Borde · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría · línea punteada azul = consulta de identidad; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F09 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 🧑🔬 Recolector autorizado<br/>origen de la evidencia
 participant n_ADN as 🔐 Administración del repositorio<br/>sin acceso a la evidencia
 participant n_B as 🗃 Repositorio de evidencia<br/>hash, caso, clasificación
 participant n_HSH as #⃣ Hash al ingreso
 participant n_ACL as 🔑 Acceso por rol y caso
 participant n_TSA as 🕒 Autoridad de sello de tiempo<br/>solo recibe la huella
 participant n_C as 🧑⚖ Custodio y revisor
 participant n_L as 🗄 Registro de custodia
 participant n_ALR as 🔔 Alerta de acceso no autorizado
 rect rgb(224,242,254)
 Note over n_A,n_TSA: 1. Se ingresa con hash
 n_A->>n_B: F01 · carga de evidencia 🔒
 n_B->>n_HSH: F05 · calcular y guardar hash
 n_B->>n_TSA: F08 · sello de tiempo de la huella
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_ALR: 2. Se controla el acceso
 n_B->>n_ACL: F06 · autorizar acceso
 n_B-->>n_ALR: F09 · intento no autorizado
 n_B-->>n_L: F04 · decisión y correlación
 end
 rect rgb(255,244,229)
 Note over n_B,n_C: 3. Se transfiere con verificación
 n_B->>n_C: F02 · transferencia controlada 🔒
 end
 rect rgb(245,243,255)
 Note over n_ADN,n_B: 4. Se administra sin tocar la evidencia
 n_ADN-->>n_B: F07 · administración de la plataforma 🔒
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una evidencia

El recolector autorizado carga la evidencia con un manifiesto que trae el caso, el origen, el recolector, la hora en UTC con el desfase del reloj y el hash, y lo firma con su identidad (F01). El repositorio recalcula el hash y lo compara con el declarado (F05), verifica la firma y la completitud del manifiesto y pide a una autoridad de sello de tiempo que selle solo la huella (F08). Cada lectura se decide por caso y por rol (F06), queda en el registro de custodia, que solo admite agregar y encadena cada evento con el hash del anterior (F04), y todo intento no autorizado genera una alerta (F09). Para transferir la evidencia a otro custodio, el receptor recalcula el hash de lo recibido, lo compara con el del manifiesto y confirma la recepción; si no coincide, la evidencia queda en disputa (F02). El original no se modifica ni se elimina bajo un bloqueo legal ni dentro de su retención. Quien administra la plataforma no puede leer, editar ni borrar la evidencia ni su registro (F07). El recolector recibe solo la decisión y un código de motivo (F03), y el registro guarda cada decisión sin credenciales ni tokens.

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Cargar con hash"]
  direction TB
  sp1[" "]:::sep
  c1_1["Hash obligatorio"]:::ctl
  c1_2["Manifiesto con procedencia y hora en UTC"]:::ctl
  c1_3["Firma del manifiesto por el recolector"]:::ctl
  c1_4["Sello de tiempo de la huella"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3 ~~~ c1_4
 end
 subgraph S2["2 · Limitar el acceso"]
  direction TB
  sp2[" "]:::sep
  c2_1["Acceso por caso"]:::ctl
  c2_2["Administración del repositorio separada de la custodia"]:::ctl
  c2_3["Acceso no autorizado alertado"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3
 end
 subgraph S3["3 · Proteger el original"]
  direction TB
  sp3[" "]:::sep
  c3_1["Original inmutable"]:::ctl
  c3_2["Transferencia verificada por el receptor"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Retener"]
  direction TB
  sp4[" "]:::sep
  c4_1["Retención legal y por caso"]:::ctl
  c4_2["Registro de cada acceso y de cada transferencia"]:::ctl
  c4_3["Registro de custodia protegido contra alteración"]:::ctl
  c4_4["Datos excluidos del registro"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3 ~~~ c4_4
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c1_4 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v05" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Se carga una evidencia sin hash o con un hash erróneo"]:::amen
  g1_2["Acceso a evidencia de otro caso"]:::amen
  g1_3["Un tercero carga evidencia haciéndose pasar por el recolector"]:::amen
  g1_4["La evidencia llega sin procedencia o con horas que no se pueden comparar"]:::amen
  g1_5["El hash declarado por el origen se acepta sin recalcular y no corresponde a los datos"]:::amen
  g1_6["Un sello de otra huella o de una TSA no confiable se acepta"]:::amen
  g1_7["El pedido de sello revela el contenido de la evidencia a un tercero"]:::amen
  g1_8["Un rol sin asignación al caso lee la evidencia"]:::amen
  g1_9["Una lectura de evidencia queda sin registro"]:::amen
  g1_10["Un intento no autorizado de acceder, modificar o borrar evidencia pasa sin alerta"]:::amen
  g1_11["Un administrador de la plataforma lee, edita o borra evidencia o su registro"]:::amen
  g1_12["Una acción administrativa queda sin registro"]:::amen
  g1_13["Una modificación posterior no se detecta"]:::amen
  g1_14["La evidencia se destruye en contra de un bloqueo legal"]:::amen
  g1_15["La evidencia llega alterada al receptor y se acepta, o el receptor niega haberla recibido"]:::amen
  g1_16["La respuesta revela por qué falló la validación"]:::amen
  g1_17["No se puede demostrar qué decisión se tomó y por qué"]:::amen
  g1_18["El registro guarda credenciales o tokens"]:::amen
  g1_19["Se altera o se borra un evento del registro de custodia"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14 ~~~ g1_15 ~~~ g1_16 ~~~ g1_17 ~~~ g1_18 ~~~ g1_19
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-86, SP 800-61 Rev.3, RFC 3227 y RFC 3161 con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AU-8"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · AU-9"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · AU-9(2)"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · AU-9(3)"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · AU-9(4)"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · AU-10"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · AU-11"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · SI-7"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · SI-12"]:::fund
  g2_14["NIST SP 800-53 Rev.5 · MP-5"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_15 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_16 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_17 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_18 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_19 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Cargar con hash** — _¿Qué es y de dónde viene?_<br>Si falla: evidencia sin respaldo.
- **2 · Limitar el acceso** — _¿Quién la ve?_<br>Si falla: acceso amplio.
- **3 · Proteger el original** — _¿Puede cambiar?_<br>Si falla: alteración.
- **4 · Retener** — _¿Hasta cuándo?_<br>Si falla: destrucción o acumulación.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Cargar con hash | Hash obligatorio | [Validacion.md#v02](Validacion.md#v02) |
|  | Manifiesto con procedencia y hora en UTC | [Validacion.md#v06](Validacion.md#v06) |
|  | Firma del manifiesto por el recolector | [Validacion.md#v07](Validacion.md#v07) |
|  | Sello de tiempo de la huella | [Validacion.md#v08](Validacion.md#v08) |
| 2 · Limitar el acceso | Acceso por caso | [Validacion.md#v01](Validacion.md#v01) |
|  | Administración del repositorio separada de la custodia | [Validacion.md#v11](Validacion.md#v11) |
|  | Acceso no autorizado alertado | [Validacion.md#v13](Validacion.md#v13) |
| 3 · Proteger el original | Original inmutable | [Validacion.md#v03](Validacion.md#v03) |
|  | Transferencia verificada por el receptor | [Validacion.md#v12](Validacion.md#v12) |
| 4 · Retener | Retención legal y por caso | [Validacion.md#v04](Validacion.md#v04) |
|  | Registro de cada acceso y de cada transferencia | [Validacion.md#v09](Validacion.md#v09) |
|  | Registro de custodia protegido contra alteración | [Validacion.md#v10](Validacion.md#v10) |
|  | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Se carga una evidencia sin hash o con un hash erróneo](Validacion.md#v02) · [Acceso a evidencia de otro caso](Validacion.md#v01) · [Un tercero carga evidencia haciéndose pasar por el recolector](Validacion.md#v07) · [La evidencia llega sin procedencia o con horas que no se pueden comparar](Validacion.md#v06) · [El hash declarado por el origen se acepta sin recalcular y no corresponde a los datos](Validacion.md#v02) · [Un sello de otra huella o de una TSA no confiable se acepta](Validacion.md#v08) · [El pedido de sello revela el contenido de la evidencia a un tercero](Validacion.md#v08) · [Un rol sin asignación al caso lee la evidencia](Validacion.md#v01) · [Una lectura de evidencia queda sin registro](Validacion.md#v09) · [Un intento no autorizado de acceder, modificar o borrar evidencia pasa sin alerta](Validacion.md#v13) · [Un administrador de la plataforma lee, edita o borra evidencia o su registro](Validacion.md#v11) · [Una acción administrativa queda sin registro](Validacion.md#v09) · [Una modificación posterior no se detecta](Validacion.md#v03) · [La evidencia se destruye en contra de un bloqueo legal](Validacion.md#v04) · [La evidencia llega alterada al receptor y se acepta, o el receptor niega haberla recibido](Validacion.md#v12) · [La respuesta revela por qué falló la validación](Validacion.md#v05) · [No se puede demostrar qué decisión se tomó y por qué](Validacion.md#v05) · [El registro guarda credenciales o tokens](Validacion.md#v05) · [Se altera o se borra un evento del registro de custodia](Validacion.md#v10)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-86, SP 800-61 Rev.3, RFC 3227 y RFC 3161 con su texto):** [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9(2)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9(3)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9(4)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · MP-5](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Se carga una evidencia sin hash o con un hash erróneo | Hash obligatorio en el manifiesto | Hash obligatorio | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Acceso a evidencia de otro caso | Acceso por caso | Acceso por caso | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Un tercero carga evidencia haciéndose pasar por el recolector | Manifiesto firmado por la identidad del recolector | Firma del manifiesto por el recolector | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F01 | R · Repudio | La evidencia llega sin procedencia o con horas que no se pueden comparar | Manifiesto completo con hora en UTC y desfase del reloj | Manifiesto con procedencia y hora en UTC | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F05 | T · Manipulación | El hash declarado por el origen se acepta sin recalcular y no corresponde a los datos | El repositorio recalcula el hash y lo compara con el declarado | Hash obligatorio | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | Un sello de otra huella o de una TSA no confiable se acepta | El repositorio verifica huella, algoritmo y firma del sello y lo rechaza si falla | Sello de tiempo de la huella | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F08 | I · Divulgación de información | El pedido de sello revela el contenido de la evidencia a un tercero | Solo sale la huella, nunca los datos | Sello de tiempo de la huella | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F06 | E · Elevación de privilegios | Un rol sin asignación al caso lee la evidencia | Acceso por caso y por rol | Acceso por caso | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F06 | R · Repudio | Una lectura de evidencia queda sin registro | Cada lectura, también la rechazada, deja un evento | Registro de cada acceso y de cada transferencia | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F09 | R · Repudio | Un intento no autorizado de acceder, modificar o borrar evidencia pasa sin alerta | Alerta ante todo intento no autorizado | Acceso no autorizado alertado | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | Un administrador de la plataforma lee, edita o borra evidencia o su registro | Administración separada de la custodia | Administración del repositorio separada de la custodia | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F07 | R · Repudio | Una acción administrativa queda sin registro | Toda acción administrativa deja un evento en el registro de custodia | Registro de cada acceso y de cada transferencia | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F02 | R · Repudio | Una modificación posterior no se detecta | Original inmutable y verificación del hash | Original inmutable | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | La evidencia se destruye en contra de un bloqueo legal | Respetar bloqueos legales | Retención legal y por caso | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | La evidencia llega alterada al receptor y se acepta, o el receptor niega haberla recibido | El receptor recalcula el hash y confirma la recepción | Transferencia verificada por el receptor | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F04 | T · Manipulación | Se altera o se borra un evento del registro de custodia | Registro de solo agregar, encadenado por hash y verificado | Registro de custodia protegido contra alteración | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Etiquetas STRIDE.** Un hash erróneo que se acepta (F01), un hash declarado que no se recalcula (F05), un sello de otra huella (F08), una evidencia alterada que llega al receptor (F02) y un registro de custodia alterado (F04) son manipulación. Quien carga evidencia como si fuera el recolector (F01) es suplantación. Acceder a la evidencia de otro caso (F01, F06) y un administrador que lee, edita o borra evidencia o su registro (F07) son elevación de privilegios. La respuesta con detalle (F03), el registro con credenciales (F04) y el pedido de sello que revela los datos (F08) son divulgación. Una evidencia destruida contra un bloqueo legal (F02) es denegación de servicio. No poder demostrar el origen o la hora (F01), una modificación que no se detecta (F02), una lectura o una acción administrativa sin registro (F06, F07), un intento no autorizado sin alerta (F09) y no poder demostrar qué se decidió (F04) son repudio. **Por qué F05 y F06 tienen filas STRIDE:** son flujos internos del repositorio, pero el hash recalculado y la decisión de acceso protegen directamente la integridad y la confidencialidad de la evidencia.

**Qué es nuevo y qué se conservó.** Se conservaron los flujos F01 a F06, las siete filas STRIDE, los casos V01 a V05 con sus ids, las cuatro etapas por nombre, las tres vistas (más una cuarta, «adm») y los nombres de las zonas y los nodos. Hay cuatro correcciones de cita: «Hash obligatorio» citaba AU-10 (no repudio), que pasó a «Firma del manifiesto por el recolector»; «Original inmutable» y «Acceso por caso» citaban AU-9, que protege la información de auditoría y no la evidencia, y ahora citan SP 800-86 y RFC 3227 (AU-9 sostiene ahora el registro de custodia); «Retención legal y por caso» agrega SP 800-61 Rev. 3 (RS.AN-07). Los flujos F05 y F06, que no tenían análisis STRIDE ni razón, ahora lo tienen. Son nuevos los flujos F07 a F09, las zonas «Administración del repositorio» y «Autoridad de sello de tiempo», el nodo «Alerta de acceso no autorizado» y las demás filas.

Ningún flujo queda sin análisis STRIDE.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Recolector autorizado → Repositorio de evidencia | Carga autenticada con manifiesto firmado | evidence_id, case_id, sha256, hash_algorithm, origin, collector_ref, collected_at (UTC), clock_offset_s, firma | 🔒 confidencial | El repositorio valida hash, identidad, firma, caso, clasificación y metadatos. |
| F05 | Repositorio de evidencia → Hash al ingreso | Cálculo de hash | sha256, hora | 🔒 interno | Sin hash no se acepta; el repositorio recalcula el hash y lo compara con el declarado. |
| F08 | Repositorio de evidencia → Autoridad de sello de tiempo | Solicitud de sello de tiempo (RFC 3161) | imprint, hash_algorithm, nonce | 🔒 interno | Solo sale la huella; el repositorio verifica que el sello corresponda a la huella y al algoritmo. |
| F06 | Repositorio de evidencia → Acceso por rol y caso | Evaluación de acceso | rol, caso | 🔒 interno | Acceso por mínimo necesario |
| F09 | Repositorio de evidencia → Alerta de acceso no autorizado | Alerta de acceso no autorizado | actor_ref, evidence_id, acción | 🔒 interno | Todo intento no autorizado genera una alerta con el actor y la evidencia afectada, sin credenciales. |
| F07 | Administración del repositorio → Repositorio de evidencia | Órdenes administrativas autenticadas | acción, cuenta, objeto, motivo | 🔒 confidencial | El repositorio permite configurar la plataforma pero rechaza que una cuenta de administración lea, edite o borre evidencia o su registro. |
| F02 | Repositorio de evidencia → Custodio y revisor | Transferencia controlada y registro | evidence_id, from_role, to_role, transfer_ref, sha256 | 🔒 confidencial | El receptor verifica hash, permiso y registro, y confirma la recepción; el original queda inmutable según la política. |
| F03 | Repositorio de evidencia → Recolector autorizado | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Repositorio de evidencia → Registro de custodia | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"evidence_id": "EV-01", "case_id": "C-01", "sha256": "<synthetic>", "hash_algorithm": "SHA-256", "collector_ref": "collector-01", "collected_at": "2030-01-01T00:00:00Z", "clock_offset_s": 0, "from_role": "recolector", "to_role": "custodio", "transfer_ref": "TR-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Acceso por caso | `por caso y por rol` | Repositorio de evidencia | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el mínimo privilegio, con solo los accesos autorizados que sean necesarios para las tareas asignadas, también a procesos que actúan en nombre de usuarios (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [RFC 3227](https://www.rfc-editor.org/rfc/rfc3227) · §4.2: el acceso a la evidencia debe ser muy restringido y quedar claramente documentado, y debe ser posible detectar el acceso no autorizado (contrastada con el texto del RFC, leído el 2026-12-27; fuente no registrada en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Hash obligatorio | `SHA-256 (ejemplo)` | Repositorio de evidencia | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7: emplear herramientas de verificación de integridad para detectar cambios no autorizados en el software, el firmware y la información, y actuar cuando se detecten; la guía incluye sumas de verificación y hashes criptográficos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [RFC 3227](https://www.rfc-editor.org/rfc/rfc3227) · §3.2: cuando sea factible, conviene generar sumas de verificación y firmar criptográficamente la evidencia recolectada, porque así es más fácil preservar una cadena de evidencia sólida, sin alterar la evidencia al hacerlo (contrastada con el texto del RFC, leído el 2026-12-27; fuente no registrada en sources.json); [NIST SP 800-86](https://csrc.nist.gov/pubs/sp/800/86/final) · §3.1.2: tras adquirir los datos hay que verificar su integridad, y para ello se calcula el resumen (message digest) del original y de la copia y se comparan (contrastada con el texto del documento (2006), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Original inmutable | `inmutable; las correcciones de metadatos son versiones nuevas` | Repositorio de evidencia | [NIST SP 800-86](https://csrc.nist.gov/pubs/sp/800/86/final) · §3.1.2: seguir una cadena de custodia definida implica guardar la evidencia en un lugar seguro cuando no se usa, hacer una copia y examinar solo la copia, y verificar la integridad del original y de la copia (contrastada con el texto del documento (2006), leído el 2026-12-27); [RFC 3227](https://www.rfc-editor.org/rfc/rfc3227) · §2: se debe minimizar el cambio de los datos al recolectarlos y hacer una copia a nivel de bits de los medios; para el análisis forense conviene una copia de la copia de evidencia, porque el análisis casi seguro altera los tiempos de acceso (contrastada con el texto del RFC, leído el 2026-12-27; fuente no registrada en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7: emplear herramientas de verificación de integridad para detectar cambios no autorizados en el software, el firmware y la información, y actuar cuando se detecten; la guía incluye sumas de verificación y hashes criptográficos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Retención legal y por caso | `según el caso y la ley; bloqueo legal impide borrar` | Repositorio de evidencia | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-11: retener los registros de auditoría por el plazo definido para apoyar la investigación posterior de incidentes y cumplir requisitos regulatorios y de la organización; la guía menciona citaciones y acciones de las autoridades (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12: gestionar y retener la información del sistema y la que este produce según las leyes, reglamentos, políticas y requisitos operativos aplicables (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.AN-07 (R1): recolectar y conservar la evidencia de un incidente según los procedimientos de preservación y las políticas de retención de la organización, considerando la posibilidad de un proceso judicial y el costo de conservar los datos y los equipos para acceder a ellos (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27); [NIST SP 800-86](https://csrc.nist.gov/pubs/sp/800/86/final) · §3.1.2: si no está claro si hay que preservar la evidencia, por defecto en general conviene preservarla (contrastada con el texto del documento (2006), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría y las herramientas de registro contra el acceso, la modificación y el borrado no autorizados, y alertar si se detectan (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.AN-06 (R1 y N2): proteger la confidencialidad y la integridad de los registros de la respuesta y dejar el acceso solo a personal autorizado, porque pueden contener información sensible (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Manifiesto con procedencia y hora en UTC | `evidence_id, case_id, sha256, algoritmo, origen, recolector, collected_at en UTC y desfase del reloj` | Repositorio de evidencia | [RFC 3227](https://www.rfc-editor.org/rfc/rfc3227) · §4.1: hay que documentar dónde, cuándo y por quién se descubrió y recolectó la evidencia, dónde, cuándo y por quién se manejó o examinó, y quién la tuvo bajo custodia y durante qué período (contrastada con el texto del RFC, leído el 2026-12-27; fuente no registrada en sources.json); [RFC 3227](https://www.rfc-editor.org/rfc/rfc3227) · §2 y §3.2: indicar si cada marca de tiempo está en UTC o en hora local, anotar la diferencia entre el reloj del sistema y UTC y registrar la deriva del reloj (contrastada con el texto del RFC, leído el 2026-12-27; fuente no registrada en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-8: usar los relojes internos para generar las marcas de tiempo de los registros y expresarlas en UTC, con un desfase fijo respecto de UTC o con el desfase local incluido (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.AN-07: los datos y metadatos del incidente se recolectan y se preservan su integridad y su procedencia (contrastada con el texto del documento (abril de 2025), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Firma del manifiesto por el recolector | `manifiesto firmado por la identidad del recolector (ejemplo)` | Repositorio de evidencia | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-10: dar evidencia irrefutable de que una persona o un proceso realizó una acción definida; la guía menciona las firmas digitales y los acuses digitales como técnicas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9(3): usar mecanismos criptográficos para proteger la integridad de la información y de las herramientas de auditoría; la guía menciona funciones hash firmadas con criptografía asimétrica (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [RFC 3227](https://www.rfc-editor.org/rfc/rfc3227) · §3.2: cuando sea factible, conviene firmar criptográficamente la evidencia recolectada para preservar una cadena de evidencia sólida, sin alterar la evidencia al hacerlo (contrastada con el texto del RFC, leído el 2026-12-27; fuente no registrada en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Sello de tiempo de la huella | `sello RFC 3161 sobre la huella, verificado al cargar` | Repositorio de evidencia | [RFC 3161](https://www.rfc-editor.org/rfc/rfc3161) · §2 y §2.1: una autoridad de sellado de tiempo (TSA) crea tokens que indican que un dato existía en un instante, y solo sella la huella (un resumen con una función hash) sin examinar el dato ni identificar a quien lo pide (contrastada con el texto del RFC, leído el 2026-12-27; fuente no registrada en sources.json); [RFC 3161](https://www.rfc-editor.org/rfc/rfc3161) · §2.2: quien pide el sello DEBE verificar el estado de la respuesta, que la huella sellada y el algoritmo correspondan a lo pedido, la identidad del certificado de la TSA y la firma del token, y DEBE rechazar el token si alguna verificación falla (contrastada con el texto del RFC, leído el 2026-12-27; fuente no registrada en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Registro de cada acceso y de cada transferencia | `quién, cuándo, para qué y de qué custodio a cuál` | Registro protegido | [RFC 3227](https://www.rfc-editor.org/rfc/rfc3227) · §4.1: hay que poder describir cómo se encontró la evidencia, cómo se manejó y todo lo que le ocurrió, incluido quién la tuvo bajo custodia y cuándo, y cuándo y cómo se transfirió la custodia (contrastada con el texto del RFC, leído el 2026-12-27; fuente no registrada en sources.json); [NIST SP 800-86](https://csrc.nist.gov/pubs/sp/800/86/final) · §3.1.2: seguir una cadena de custodia implica llevar un registro de cada persona que tuvo la custodia, documentar las acciones que realizó sobre la evidencia y cuándo (contrastada con el texto del documento (2006), leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · MP-5: proteger y controlar los medios durante el transporte fuera de las áreas controladas, mantener la responsabilidad sobre ellos, documentar las actividades del transporte y limitarlas al personal autorizado (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Registro de custodia protegido contra alteración | `solo agregar, encadenado por hash y en un sistema aparte` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría y las herramientas de registro contra el acceso, la modificación y el borrado no autorizados, y alertar si se detectan (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9(2): guardar los registros de auditoría en un repositorio que sea parte de un sistema o componente físicamente distinto del que se audita; la guía dice que así un compromiso del sistema auditado no alcanza también a los registros (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9(3): usar mecanismos criptográficos para proteger la integridad de la información y de las herramientas de auditoría; la guía menciona funciones hash firmadas con criptografía asimétrica (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Administración del repositorio separada de la custodia | `los administradores no leen, editan ni borran evidencia ni el registro` | Repositorio de evidencia | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: dividir funciones entre personas o roles distintos para reducir el riesgo de abuso de privilegios sin colusión; la guía dice que quien administra el control de acceso no debe administrar también la auditoría (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9(4): autorizar la gestión de la función de registro solo a un subconjunto definido de usuarios; la guía dice que quien es auditado y tiene privilegios puede afectar la fiabilidad de los registros (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el mínimo privilegio, con solo los accesos autorizados que sean necesarios para las tareas asignadas, también a procesos que actúan en nombre de usuarios (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
| Transferencia verificada por el receptor | `el receptor recalcula el hash y confirma la recepción` | Repositorio de evidencia | [NIST SP 800-86](https://csrc.nist.gov/pubs/sp/800/86/final) · §3.1.2: la cadena de custodia incluye verificar la integridad del original y de la copia (contrastada con el texto del documento (2006), leído el 2026-12-27); [RFC 3227](https://www.rfc-editor.org/rfc/rfc3227) · §4.1: cuando la evidencia cambia de custodia hay que documentar cuándo y cómo ocurrió la transferencia (contrastada con el texto del RFC, leído el 2026-12-27; fuente no registrada en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-10: dar evidencia irrefutable de que una persona o un proceso realizó una acción definida; la guía menciona las firmas digitales y los acuses digitales como técnicas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
| Acceso no autorizado alertado | `alerta ante todo intento no autorizado de acceder, modificar o borrar` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría y las herramientas de registro contra el acceso, la modificación y el borrado no autorizados, y alertar si se detectan (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [RFC 3227](https://www.rfc-editor.org/rfc/rfc3227) · §4.2: debe ser posible detectar el acceso no autorizado a la evidencia (contrastada con el texto del RFC, leído el 2026-12-27; fuente no registrada en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V13 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

El catálogo OSCAL 5.2.0 (copia local) se leyó el 2026-12-27 para AC-3, AC-5, AC-6, AU-3, AU-8, AU-9, AU-9(2), AU-9(3), AU-9(4), AU-10, AU-11, SI-7, SI-12 y MP-5. Se extrajo el texto de los PDF de NIST SP 800-86 (2006) y SP 800-61 Rev. 3 (2025) y de los textos de RFC 3227 (2002) y RFC 3161 (2001), y se leyeron los pasajes citados. No se leyeron ISO/IEC 27037 (de pago), SWGDE ni NIST CFTT, ni los artículos 33 y 34 del RGPD. RFC 3227 y RFC 3161 no están registrados en `sources.json` (solo lo están otros RFC): se proponen como fuentes nuevas. Las citas dicen qué texto se leyó y qué no cubre. Convención de lectura: SP 800-86 enuncia recomendaciones («should»); RFC 3227 declara en su §1.1 las palabras clave de RFC 2119 pero redacta con «should» y «must» en minúscula, y aquí «conviene» y «debe» recogen cada verbo tal como está; RFC 3161 usa SHALL, SHOULD y MUST en mayúscula y esos verbos se conservan como «DEBE» y «conviene».

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Acceso por caso | AC-3 y AC-6 piden hacer cumplir las autorizaciones y el mínimo privilegio; RFC 3227 §4.2 pide acceso muy restringido, documentado y detectable si no es autorizado. **Parcial:** ninguna define el caso como unidad de acceso; es del patrón. Corrige la cita anterior a AU-9 |
| Hash obligatorio | SI-7 pide verificar la integridad con hashes; RFC 3227 §3.2 pide, cuando sea factible, generar sumas de verificación y firmar; SP 800-86 §3.1.2 pide comparar el resumen del original y de la copia. **Parcial:** SP 800-86 nombra MD5 y SHA-1, algoritmos que el patrón no adopta; el algoritmo es del dominio 08 y SHA-256 es un ejemplo de laboratorio. Ninguna pide que el repositorio recalcule el hash declarado |
| Original inmutable | SP 800-86 §3.1.2 describe la cadena de custodia con el original guardado en un lugar seguro y el examen sobre la copia; RFC 3227 §2 pide minimizar los cambios y trabajar sobre una copia de la copia; SI-7 pide detectar cambios. **Parcial:** ninguna pide inmutabilidad técnica ni versiones de metadatos; son del patrón. Corrige la cita anterior a AU-9 |
| Retención legal y por caso | AU-11 y SI-12 piden retener según los requisitos aplicables; SP 800-61 Rev. 3 RS.AN-07 (R1) pide conservar la evidencia según los procedimientos y la política de retención considerando un posible proceso judicial; SP 800-86 §3.1.2 dice que ante la duda conviene preservar. **Parcial:** ninguna define el bloqueo legal ni fija plazos; los fija el responsable legal |
| Datos excluidos del registro | AU-3 dice qué contiene un registro, AU-9 pide protegerlo y RS.AN-06 de SP 800-61 Rev. 3 pide proteger los registros de respuesta. **Parcial:** ninguna enumera las exclusiones |
| Manifiesto con procedencia y hora en UTC | RFC 3227 §4.1 lista qué documentar (dónde, cuándo y por quién se recolectó y manejó, quién tuvo la custodia); §2 y §3.2 piden indicar UTC o local, anotar la diferencia con UTC y registrar la deriva del reloj; AU-8 pide marcas de tiempo en UTC o con su desfase; RS.AN-07 pide preservar la procedencia. **Parcial:** ninguna da la lista exacta de campos del manifiesto; es del patrón |
| Firma del manifiesto por el recolector | AU-10 pide evidencia irrefutable de que alguien hizo una acción y menciona firmas y acuses digitales; AU-9(3) menciona funciones hash firmadas; RFC 3227 §3.2 pide considerar firmar la evidencia cuando sea factible. **Parcial:** ninguna obliga a firmar el manifiesto ni rechazar una firma de otra identidad; es del patrón |
| Sello de tiempo de la huella | RFC 3161 §2 describe la TSA, que sella solo una huella, y §2.2 pide verificar huella, algoritmo, certificado y firma del token y rechazarlo si algo falla. **Hipótesis:** ninguna fuente de custodia pide sellar la evidencia; exigir el sello es del patrón. No se probó una TSA real |
| Registro de cada acceso y de cada transferencia | RFC 3227 §4.1 pide poder describir todo lo que le ocurrió a la evidencia, con custodios, períodos y transferencias; SP 800-86 §3.1.2 pide registrar a cada persona con custodia y sus acciones; MP-5 pide responsabilidad y documentación del transporte de medios; AU-3 define el contenido. **Parcial:** MP-5 habla de medios en transporte físico, y registrar también las lecturas rechazadas es del patrón |
| Registro de custodia protegido contra alteración | AU-9 pide proteger los registros y alertar, AU-9(2) guardarlos en un componente distinto del auditado y AU-9(3) proteger su integridad con mecanismos criptográficos. **Parcial:** el encadenado por hash de eventos es la forma del patrón |
| Administración del repositorio separada de la custodia | AC-5 pide dividir funciones y su guía separa a quien administra el control de acceso de quien administra la auditoría; AU-9(4) limita la gestión del registro a un subconjunto; AC-6 pide el mínimo privilegio. **Parcial:** ninguna dice que un administrador de plataforma no lea la evidencia; es del patrón |
| Transferencia verificada por el receptor | SP 800-86 §3.1.2 incluye verificar la integridad del original y de la copia; RFC 3227 §4.1 pide documentar cuándo y cómo se transfirió la custodia; AU-10 menciona los acuses digitales. **Parcial:** ninguna pide que el receptor recalcule el hash ni dejar la evidencia en disputa; es del patrón |
| Acceso no autorizado alertado | AU-9 pide alertar ante accesos, modificaciones o borrados no autorizados de la información de auditoría; RFC 3227 §4.2 pide que sea posible detectar el acceso no autorizado a la evidencia. **Parcial:** aplicar la alerta de AU-9 a la evidencia es del patrón; quién responde es del dominio 11 |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Acceso por caso | `por caso y por rol` | el acceso se otorga por caso y por rol, con el mínimo necesario, y cada lectura queda registrada | Cualquiera con acceso al repositorio lee la evidencia de todos los casos. | Un acceso estrecho retrasa a los equipos que colaboran; se compensa con una asignación rápida y registrada de roles al caso. Ninguna fuente define el caso como unidad de acceso: es del patrón. | V01 |
| Hash obligatorio | `SHA-256 (ejemplo)` | toda evidencia lleva su hash desde la carga; el repositorio lo recalcula, lo compara con el declarado y lo vuelve a verificar en cada transferencia | No se puede probar que la evidencia no cambió, o se acepta un hash declarado que no corresponde a los datos. | Calcular el hash de archivos muy grandes consume tiempo. SP 800-86 (2006) nombra MD5 y SHA-1; el patrón usa SHA-256 como ejemplo y deja el algoritmo al dominio 08. | V02 |
| Original inmutable | `inmutable; las correcciones de metadatos son versiones nuevas` | el original no se puede modificar ni eliminar durante su retención; una corrección de metadatos crea una versión nueva y conserva el original | Se altera la evidencia y no se puede demostrar qué cambió. | La inmutabilidad dificulta corregir metadatos; se manejan con versiones. Qué mecanismo hace inmutable un original (medio de escritura única, bloqueo del almacenamiento) es de implementación. | V03 |
| Retención legal y por caso | `según el caso y la ley; bloqueo legal impide borrar` | la retención sigue el caso y los bloqueos legales; nada bajo bloqueo se elimina, y una eliminación posterior al vencimiento deja un registro de disposición | Se destruye evidencia exigida o se conserva sin límite. | Retener de más aumenta el riesgo y el costo, y puede chocar con la privacidad (dominio 08). Ninguna fuente fija los plazos: los define el responsable legal. | V04 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. Ninguna fuente enumera las exclusiones. | V05 |
| Manifiesto con procedencia y hora en UTC | `evidence_id, case_id, sha256, algoritmo, origen, recolector, collected_at en UTC y desfase del reloj` | toda carga trae un manifiesto completo con la hora en UTC y el desfase del reloj; sin manifiesto completo no se acepta | La evidencia llega sin procedencia, o con horas que no se pueden comparar, y no se puede defender como auténtica. | Exigir todos los campos retrasa la carga de urgencia; se compensa con una plantilla que el recolector completa en el momento. La lista exacta de campos es del patrón. | V06 |
| Firma del manifiesto por el recolector | `manifiesto firmado por la identidad del recolector (ejemplo)` | el manifiesto lo firma el recolector con una identidad autenticada, y el repositorio rechaza una firma ausente o de otra identidad | Un tercero carga evidencia haciéndose pasar por el recolector, o el recolector niega haberla cargado. | Firmar exige gestionar las claves del recolector (dominio 04) y puede frenar una carga urgente. RFC 3227 dice que conviene considerarlo cuando sea factible; hacerlo obligatorio es del patrón. | V07 |
| Sello de tiempo de la huella | `sello RFC 3161 sobre la huella, verificado al cargar` | la huella se sella con una TSA de confianza, solo la huella sale del repositorio, y un sello que no corresponde a la huella se rechaza | Se puede discutir cuándo existía la evidencia con ese contenido. | Depender de un tercero agrega un punto de falla y un costo; una TSA caída frena la carga. **Hipótesis:** RFC 3161 describe el protocolo y la verificación del sello, no pide sellar la evidencia; exigirlo es del patrón. | V08 |
| Registro de cada acceso y de cada transferencia | `quién, cuándo, para qué y de qué custodio a cuál` | cada carga, lectura, transferencia y acción administrativa deja un evento con actor, hora, motivo y, en una transferencia, quien entrega y quien recibe, también si se rechazó | No se puede reconstruir quién tuvo la evidencia ni cuándo. | Registrar cada lectura agrega volumen y puede revelar patrones de conducta (RFC 3227 §2.3). MP-5 habla de medios en transporte físico; aplicarlo a una transferencia lógica es del patrón. | V09 |
| Registro de custodia protegido contra alteración | `solo agregar, encadenado por hash y en un sistema aparte` | el registro de custodia solo admite agregar, cada evento incluye el hash del anterior, y una verificación periódica detecta cualquier cambio | Quien tiene acceso al almacenamiento edita el registro y borra su rastro. | El encadenado y la separación agregan operación y costo. AU-9(3) menciona funciones hash firmadas; el encadenado de eventos es la forma del patrón. | V10 |
| Administración del repositorio separada de la custodia | `los administradores no leen, editan ni borran evidencia ni el registro` | quien administra la plataforma del repositorio no tiene acceso a la evidencia ni puede editar o borrar su registro, y el custodio no administra la plataforma | Un administrador con privilegios amplios altera o borra evidencia y su registro. | Separar roles exige más personas y puede demorar un cambio urgente de la plataforma. Qué cuentas son administradoras se define con los patrones de identidades (dominio 04). | V11 |
| Transferencia verificada por el receptor | `el receptor recalcula el hash y confirma la recepción` | el receptor recalcula el hash de lo recibido, lo compara con el del manifiesto y confirma la recepción; si no coincide, la evidencia queda en disputa y se alerta | La evidencia llega alterada o incompleta y se acepta, o el receptor niega haberla recibido. | Verificar y confirmar en cada traspaso suma tiempo; se compensa con la verificación automática. Ninguna fuente exige que el receptor recalcule: SP 800-86 pide verificar la integridad y RFC 3227 documentar la transferencia. | V12 |
| Acceso no autorizado alertado | `alerta ante todo intento no autorizado de acceder, modificar o borrar` | todo intento no autorizado de leer, modificar o borrar evidencia o su registro genera una alerta con el actor y la evidencia afectada | Un acceso no autorizado pasa sin que nadie lo vea. | Alertar todo intento puede generar ruido; se compensa con alertas por tipo y con el umbral que fije el SOC (dominio 11). Quién responde a la alerta es del dominio 11. | V13 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Repositorio de evidencia | [Parámetros del componente](config.yaml) | [Acceso por caso](Validacion.md#v01)<br>[Hash obligatorio](Validacion.md#v02)<br>[Original inmutable](Validacion.md#v03)<br>[Retención legal y por caso](Validacion.md#v04)<br>[Manifiesto con procedencia y hora en UTC](Validacion.md#v06)<br>[Firma del manifiesto por el recolector](Validacion.md#v07)<br>[Sello de tiempo de la huella](Validacion.md#v08)<br>[Administración del repositorio separada de la custodia](Validacion.md#v11)<br>[Transferencia verificada por el receptor](Validacion.md#v12) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v05)<br>[Registro de cada acceso y de cada transferencia](Validacion.md#v09)<br>[Registro de custodia protegido contra alteración](Validacion.md#v10)<br>[Acceso no autorizado alertado](Validacion.md#v13) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_custodia_simulada.py`](pruebas/test_custodia_simulada.py) | Criterio de V01 a V13 contra un repositorio de evidencia simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), con evidencia, casos, cuentas, claves y una autoridad de sello de tiempo sintéticos y efímeros en memoria, y contra variantes defectuosas de `config.yaml`. No hay evidencia, almacenamiento, cuenta ni autoridad de sellado reales: ninguna prueba toca evidencia real ni notifica a nadie. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1 y datos en memoria
```

## Operación y escenarios de fallo

- Hash que no coincide en la recepción: la evidencia queda en disputa, se alerta y se investiga antes de usarla; la copia verificada anterior sigue siendo la referencia.
- Evidencia sin firma o con firma de otra identidad: no se acepta; se pide la carga al recolector autorizado.
- Autoridad de sello de tiempo caída: la carga que exige sello no se acepta; ese riesgo se decide con el dueño (continuar sin sello con una excepción registrada o esperar).
- Registro de custodia con la cadena rota: se trata como incidente, se conserva una copia del registro y se reconstruye con las fuentes externas.
- Solicitud de acceso extraordinario: aprobación del custodio y registro; el administrador de la plataforma no la concede.
- Bloqueo legal vigente: no se elimina nada, aunque venza la retención; el levantamiento queda registrado.
- Caso cerrado: retención según política y registro de la disposición.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; SP 800-86, SP 800-61 Rev. 3, RFC 3227 y RFC 3161 con su texto. OWASP no aplica: el patrón no es una API ni una aplicación. ISO/IEC 27037 es de pago y no se contrastó; SWGDE, NIST CFTT y los artículos 33 y 34 del RGPD no se leyeron. RFC 3227 y RFC 3161 son fuentes no registradas en `sources.json`.
- **Valores:** los valores del laboratorio (SHA-256, sello requerido, registro encadenado) son hipótesis; los fija el dueño con base en el riesgo y los requisitos aplicables. Los plazos de retención y los bloqueos legales los fija el responsable legal.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real. El simulador comprueba que `config.yaml` active las reglas del patrón, no que un repositorio real las cumpla. Quedan manuales la asignación real de roles (V01), la herramienta de hash (V02), el bloqueo del almacenamiento (V03), los plazos y bloqueos legales (V04), el registro real (V05), la plantilla del manifiesto (V06), las claves reales (V07), una autoridad de sellado real (V08), la custodia física (V09), el almacenamiento de solo agregar (V10), los privilegios reales (V11), el canal de transferencia (V12) y el canal de alertas (V13).
- **Hash y firma:** SP 800-86 es de 2006 y nombra MD5 y SHA-1. El patrón no adopta esos algoritmos; elegir el algoritmo y la longitud es del dominio 08.
- **No modelado:** la custodia física de los medios y su transporte (MP-5 más allá del registro lógico), la validez legal de la evidencia en una jurisdicción concreta (RFC 3227 §1 pide confirmar los procedimientos con las autoridades), la adquisición de la evidencia y la evidencia volátil (patrón de Análisis Forense).
- **Dependencia con el dominio 04:** los roles, las credenciales y las claves de firma del recolector dependen de los patrones de identidades y de gestión de secretos. Solo se registra.
- **Dependencia con el dominio 08:** el algoritmo de hash y de firma, la clasificación de la evidencia y la retención por requisito legal o de privacidad (que puede chocar con la conservación). Solo se registra.
- **Dependencia con el dominio 11:** el canal de alertas y quién responde. Solo se registra.
- **Dependencia con Backup y Restauración (dominio 13):** la copia de seguridad de la propia evidencia. Solo se registra.
- **Relación con otros patrones del dominio 12:** Adquisición y análisis de copia verificada produce la evidencia que este patrón custodia, y Aislamiento reversible y verificación debe preservarla.
- **Citas:** no tuvieron revisión independiente.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.

## Adopción

1. Definir el manifiesto y la plantilla que completa el recolector, con la hora en UTC y el desfase del reloj.
2. Asignar roles al caso y separar la administración de la plataforma de la custodia.
3. Activar la inmutabilidad del original y el registro de solo agregar, encadenado.
4. Definir con el responsable legal los plazos de retención y el procedimiento de bloqueo.
5. Decidir si se sella la huella con una autoridad de tiempo.
6. Registrar cada acceso y cada transferencia y alertar todo intento no autorizado.
7. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-3, AC-5, AC-6, AU-3, AU-8, AU-9, AU-9(2), AU-9(3), AU-9(4), AU-10, AU-11, SI-7, SI-12 y MP-5. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-27; la página de csrc.nist.gov no se leyó.
- [NIST SP 800-86](https://csrc.nist.gov/pubs/sp/800/86/final) (2006): §3.1.2. Se leyeron los pasajes citados del PDF el 2026-12-27.
- [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final): RS.AN-06 y RS.AN-07. Se leyeron los pasajes citados del PDF el 2026-12-27.
- [RFC 3227](https://www.rfc-editor.org/rfc/rfc3227) (Evidence Collection and Archiving, 2002; fuente no registrada en sources.json): §2, §3.2, §4.1 y §4.2. Se leyó el texto el 2026-12-27.
- [RFC 3161](https://www.rfc-editor.org/rfc/rfc3161) (Time-Stamp Protocol, 2001; fuente no registrada en sources.json): §2, §2.1 y §2.2. Se leyó el texto el 2026-12-27.
- [OSA SP-036 Incident Response](../../../../osa/patterns/sp-036.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-036/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta local. Es el equivalente más cercano: trata de la respuesta a incidentes de punta a punta, no solo de la custodia. Trae T-IR-006 (amenaza interna que exige preservar la evidencia para procesos legales; AU-09, IR-04, PS-04, AU-06) y T-IR-009 (destrucción de evidencia por acciones de contención prematuras; AU-09, IR-04, IR-02, AT-03). Coinciden con este patrón en AU-9 e IR-4.
- Los demás valores (SHA-256, el sello requerido, el encadenado por hash, la administración separada y la alerta ante todo intento) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
