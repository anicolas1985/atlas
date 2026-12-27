# Copia segregada y prueba de restauración

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Las copias de seguridad están segregadas del entorno de producción y solo cuentan como válidas cuando una restauración de prueba demuestra que funcionan.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-27, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Copia aislada y cifrada, administración separada de producción con doble autorización para borrar, copia en un sitio y un dominio separados, clave custodiada aparte y recuperable, integridad y escaneo de cada copia con catálogo, retención aprobada, inmutabilidad según el contexto, alerta ante fallas y prueba de restauración funcional en un entorno aislado |
| Fuera de alcance | Estrategia de continuidad y recuperación ante desastres |
| Fuera de alcance ampliado (versión 0.2) | El almacenamiento, el gestor de copias y el entorno de restauración reales; la emisión y el almacén de las credenciales de administración y de la clave (dominio 04); el algoritmo de cifrado y la clasificación de los datos (dominio 08); la retención por requisito legal o de privacidad (dominio 08); las cuentas separadas en una nube pública (dominio 09); el aislamiento de red del sitio y del entorno de restauración (dominio 06); la frecuencia de las copias y el RPO; la copia fuera de línea con aislamiento físico (SP 800-209 IS-SS-R8); la restauración ordenada de un servicio (capacidad Disaster Recovery) |

## Aplicabilidad

**Úsalo cuando:** las copias existen pero nadie ha probado restaurarlas, o viven en el mismo entorno que puede ser comprometido.

**No lo uses (o adáptalo) cuando:** los datos son efímeros y reproducibles sin copia.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un ataque de cifrado destruye la base de datos de producción y también las copias, porque estaban en el mismo almacenamiento con las mismas credenciales de administración. Al fin se encuentra una copia fuera, pero al restaurar descubre que está corrupta: nadie había probado jamás restaurar.

**La idea.** El gestor de copias aislado recibe los datos por un canal autenticado, los cifra, verifica integridad y retención y se administra con credenciales separadas de producción y doble autorización para borrar. Una copia vive en un sitio y un dominio separados, y su clave se custodia aparte con un segundo custodio. Periódicamente se restaura a un entorno aislado y no solo se verifica el checksum: se prueba el funcionamiento de la aplicación y se escanea la copia.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se copia a un dominio separado**

La copia sale del dominio del servicio, se cifra, se guarda de forma inmutable y se replica a un sitio separado.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORI["Servicio de datos<br/>&nbsp;"]
  A["🗄 Servicio de datos<br/>origen de la copia"]
 end
 subgraph BAK["Gestor de backup aislado<br/>&nbsp;"]
  B["🛡 Gestor de backup aislado<br/>integridad y retención"]
  INM[("🔒 Copia inmutable<br/>administración separada")]
 end
 subgraph SIT["Sitio y dominio separados<br/>&nbsp;"]
  ALT[("🏢 Copia en sitio separado<br/>fuera de producción")]
 end
 A -->|"F01 · copia de datos 🔒"| B
 B -->|"F05 · guardar copia inmutable 🔒"| INM
 INM -->|"F09 · copiar al sitio separado 🔒"| ALT
 B -->|"F03 · resultado"| A
 style ORI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style BAK fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style SIT fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Servicio de datos → Gestor de backup aislado | Canal autenticado de copia | dataset_id, backup_id, cutoff, checksum_ref | 🔒 confidencial | El gestor verifica alcance, permisos, integridad y retención; la administración está separada de producción. |
| F05 | Gestor de backup aislado → Copia inmutable | Escritura única | copia, retención | 🔒 confidencial | Los administradores del origen no pueden borrarla |
| F09 | Copia inmutable → Copia en sitio separado | Réplica al sitio y dominio separados | backup_id, destino, huella | 🔒 confidencial | La copia se replica a un sitio y un dominio de administración distintos de los de producción. |
| F03 | Gestor de backup aislado → Servicio de datos | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se verifica la integridad**

Cada copia tiene hash, escaneo y retención definidos, y queda en un catálogo.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph BAK["Gestor de backup aislado<br/>&nbsp;"]
  B["🛡 Gestor de backup aislado<br/>integridad y retención"]
  INT{{"#⃣ Verificación de integridad"}}
  CAT[("📒 Catálogo de copias<br/>verificación y escaneo")]
 end
 B -->|"F06 · verificar integridad"| INT
 INT -->|"F10 · registrar verificación y escaneo"| CAT
 style BAK fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Gestor de backup aislado → Verificación de integridad | Verificación | hash, fecha | 🔒 interno | Una copia sin verificar no cuenta |
| F10 | Verificación de integridad → Catálogo de copias | Registro en el catálogo | backup_id, verificada, escaneo, fecha | 🔒 interno | Una copia sin escaneo registrado no se da por válida y una infectada no se restaura. |

**3. Se prueba la restauración**

Una restauración periódica a un entorno aislado comprueba que el dato es utilizable, no solo que la copia existe.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph BAK["Gestor de backup aislado<br/>&nbsp;"]
  B["🛡 Gestor de backup aislado<br/>integridad y retención"]
 end
 subgraph RES["Entorno de restauración<br/>&nbsp;"]
  C["🧪 Restauración de prueba<br/>con prueba funcional"]
 end
 subgraph OPS["Evidencia protegida<br/>&nbsp;"]
  L[("🗄 Registro protegido")]
  ALR["🔔 Alerta de falla de copia"]
 end
 B -->|"F02 · restauración de prueba 🔒"| C
 B -.->|"F04 · decisión y correlación"| L
 B -.->|"F11 · falla de la copia"| ALR
 style BAK fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style RES fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Gestor de backup aislado → Restauración de prueba | Restauración autorizada a un entorno aislado | backup_id, restore_ref, checksum_verified, functional_test | 🔒 confidencial | El operador comprueba la consistencia de la aplicación, no solo el checksum. |
| F04 | Gestor de backup aislado → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F11 | Gestor de backup aislado → Alerta de falla de copia | Alerta de falla de copia | job_id, backup_id, motivo | 🔒 interno | Toda copia que falla genera una alerta con su identificador. |

**4. Se administra aparte y se custodia la clave**

La administración usa credenciales separadas y doble autorización para borrar; la clave vive aparte, con un segundo custodio.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ADM["Administración del respaldo<br/>&nbsp;"]
  ADN["🔐 Administración del respaldo<br/>credenciales y doble autorización"]
 end
 subgraph CLV["Custodia de claves<br/>&nbsp;"]
  KEY[("🔑 Custodia de claves<br/>principal y segundo custodio")]
 end
 subgraph BAK["Gestor de backup aislado<br/>&nbsp;"]
  B["🛡 Gestor de backup aislado<br/>integridad y retención"]
 end
 ADN -.->|"F07 · órdenes de administración 🔒"| B
 KEY -.->|"F08 · clave de las copias 🔒"| B
 style ADM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style CLV fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style BAK fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#0891b2,stroke-width:1.6px
 linkStyle 1 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Administración del respaldo → Gestor de backup aislado | Órdenes administrativas autenticadas | acción, backup_id, cuenta, autorizaciones | 🔒 confidencial | El gestor rechaza órdenes de cuentas de producción y exige dos autorizaciones distintas para borrar o acortar la retención. |
| F08 | Custodia de claves → Gestor de backup aislado | Clave efímera de custodia | key_ref, custodio, vigencia | 🔒 confidencial | La clave no se guarda con la copia, ni en el registro, y existe un segundo custodio que la recupera. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟧 Borde · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F11 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 🗄 Servicio de datos<br/>origen de la copia
 participant n_ADN as 🔐 Administración del respaldo<br/>credenciales y doble autorización
 participant n_KEY as 🔑 Custodia de claves<br/>principal y segundo custodio
 participant n_B as 🛡 Gestor de backup aislado<br/>integridad y retención
 participant n_INM as 🔒 Copia inmutable<br/>administración separada
 participant n_INT as #⃣ Verificación de integridad
 participant n_CAT as 📒 Catálogo de copias<br/>verificación y escaneo
 participant n_ALT as 🏢 Copia en sitio separado<br/>fuera de producción
 participant n_C as 🧪 Restauración de prueba<br/>con prueba funcional
 participant n_L as 🗄 Registro protegido
 participant n_ALR as 🔔 Alerta de falla de copia
 rect rgb(224,242,254)
 Note over n_A,n_ALT: 1. Se copia a un dominio separado
 n_A->>n_B: F01 · copia de datos 🔒
 n_B->>n_INM: F05 · guardar copia inmutable 🔒
 n_INM->>n_ALT: F09 · copiar al sitio separado 🔒
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_CAT: 2. Se verifica la integridad
 n_B->>n_INT: F06 · verificar integridad
 n_INT->>n_CAT: F10 · registrar verificación y escaneo
 end
 rect rgb(255,244,229)
 Note over n_B,n_ALR: 3. Se prueba la restauración
 n_B->>n_C: F02 · restauración de prueba 🔒
 n_B-->>n_L: F04 · decisión y correlación
 n_B-->>n_ALR: F11 · falla de la copia
 end
 rect rgb(245,243,255)
 Note over n_ADN,n_B: 4. Se administra aparte y se custodia la clave
 n_ADN-->>n_B: F07 · órdenes de administración 🔒
 n_KEY-->>n_B: F08 · clave de las copias 🔒
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una copia

El servicio de datos entrega la copia al gestor aislado por un canal autenticado (F01). El gestor la cifra con una clave que recibe de una custodia aparte, con un segundo custodio que la recupera si el principal se pierde (F08), y la guarda de forma inmutable durante su bloqueo mínimo si es crítica (F05). La replica a un sitio y un dominio separados de producción (F09). Verifica su huella (F06) y la escanea; el resultado queda en el catálogo y una copia alterada o infectada no cuenta ni se restaura (F10). Quien administra el respaldo usa credenciales distintas de las de producción, y borrar o acortar la retención exige la autorización de dos personas autenticadas y distintas (F07). Periódicamente se restaura una copia a un entorno aislado, sin montarla en producción, y no solo se compara el checksum: la aplicación pasa su prueba funcional (F02). Una copia que falla o una prueba vencida generan una alerta (F11). El servicio recibe solo la decisión y un código de motivo (F03), y el registro guarda cada decisión sin credenciales ni claves (F04).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Segregar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Administración de la copia separada de producción"]:::ctl
  c1_2["Copia en un dominio y un sitio separados"]:::ctl
  c1_3["Doble autorización para borrar copias"]:::ctl
  c1_4["Copias cifradas"]:::ctl
  c1_5["Clave de las copias custodiada aparte y recuperable"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3 ~~~ c1_4 ~~~ c1_5
 end
 subgraph S2["2 · Retener"]
  direction TB
  sp2[" "]:::sep
  c2_1["Retención aprobada"]:::ctl
  c2_2["Inmutabilidad según el contexto"]:::ctl
  c2_3["Integridad verificada de cada copia"]:::ctl
  c2_4["Copia escaneada y catalogada"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3 ~~~ c2_4
 end
 subgraph S3["3 · Probar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Prueba de restauración obligatoria"]:::ctl
  c3_2["Restauración en un entorno aislado"]:::ctl
  c3_3["Falla de la copia alertada"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c1_4 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c1_5 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c2_4 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Las copias se cifran o borran junto con producción"]:::amen
  g1_2["La copia se altera"]:::amen
  g1_3["Quien roba una copia lee los datos"]:::amen
  g1_4["Una copia crítica se borra durante su bloqueo"]:::amen
  g1_5["Una copia se conserva fuera de la retención aprobada o se elimina antes de tiempo"]:::amen
  g1_6["Un siniestro o un ataque en producción alcanza también a las copias"]:::amen
  g1_7["Una copia corrupta o alterada se acepta como válida"]:::amen
  g1_8["Una copia envenenada con malware se da por válida y se restaura"]:::amen
  g1_9["Una cuenta de administración de producción borra o cambia la retención de las copias"]:::amen
  g1_10["Una sola persona borra o acorta la retención de una copia"]:::amen
  g1_11["La clave se guarda junto a la copia y quien roba la copia la descifra"]:::amen
  g1_12["Se pierde la clave y ninguna copia se puede leer"]:::amen
  g1_13["La clave queda en el registro"]:::amen
  g1_14["La copia no se puede restaurar cuando se necesita"]:::amen
  g1_15["El checksum es correcto pero la aplicación no funciona"]:::amen
  g1_16["La restauración sobrescribe producción o monta la copia en un host de producción"]:::amen
  g1_17["La respuesta revela por qué falló la validación"]:::amen
  g1_18["No se puede demostrar qué decisión se tomó y por qué"]:::amen
  g1_19["El registro guarda credenciales o tokens"]:::amen
  g1_20["Una copia falla en silencio y no se descubre hasta restaurar"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14 ~~~ g1_15 ~~~ g1_16 ~~~ g1_17 ~~~ g1_18 ~~~ g1_19 ~~~ g1_20
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-209, SP 800-34 Rev.1, CSF 2.0 e IR 8374r1 con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CP-4"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · CP-6"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CP-9"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CP-9(1)"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · CP-9(2)"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · CP-9(3)"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · CP-9(7)"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · CP-9(8)"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · SC-12"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · SC-28"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · SI-7"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_14["NIST SP 800-53 Rev.5 · AU-9"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_15 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_16 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_17 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_18 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_19 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_20 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Segregar** — _¿Quién puede borrar o cifrar las copias?_<br>Si falla: las copias caen con producción.
- **2 · Retener** — _¿Cuánto se conserva y qué se puede borrar?_<br>Si falla: se pierde el punto necesario o se acumula riesgo.
- **3 · Probar** — _¿La copia se restaura y funciona?_<br>Si falla: copias inservibles descubiertas en el desastre.
- **4 · Registrar** — _¿Quedó evidencia sin secretos?_<br>Si falla: no se puede demostrar ni investigar.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Segregar | Administración de la copia separada de producción | [Validacion.md#v05](Validacion.md#v05) |
|  | Copia en un dominio y un sitio separados | [Validacion.md#v06](Validacion.md#v06) |
|  | Doble autorización para borrar copias | [Validacion.md#v07](Validacion.md#v07) |
|  | Copias cifradas | [Validacion.md#v09](Validacion.md#v09) |
|  | Clave de las copias custodiada aparte y recuperable | [Validacion.md#v10](Validacion.md#v10) |
| 2 · Retener | Retención aprobada | [Validacion.md#v01](Validacion.md#v01) |
|  | Inmutabilidad según el contexto | [Validacion.md#v02](Validacion.md#v02) |
|  | Integridad verificada de cada copia | [Validacion.md#v08](Validacion.md#v08) |
|  | Copia escaneada y catalogada | [Validacion.md#v12](Validacion.md#v12) |
| 3 · Probar | Prueba de restauración obligatoria | [Validacion.md#v03](Validacion.md#v03) |
|  | Restauración en un entorno aislado | [Validacion.md#v11](Validacion.md#v11) |
|  | Falla de la copia alertada | [Validacion.md#v13](Validacion.md#v13) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Las copias se cifran o borran junto con producción](Validacion.md#v05) · [La copia se altera](Validacion.md#v02) · [Quien roba una copia lee los datos](Validacion.md#v09) · [Una copia crítica se borra durante su bloqueo](Validacion.md#v02) · [Una copia se conserva fuera de la retención aprobada o se elimina antes de tiempo](Validacion.md#v01) · [Un siniestro o un ataque en producción alcanza también a las copias](Validacion.md#v06) · [Una copia corrupta o alterada se acepta como válida](Validacion.md#v08) · [Una copia envenenada con malware se da por válida y se restaura](Validacion.md#v12) · [Una cuenta de administración de producción borra o cambia la retención de las copias](Validacion.md#v05) · [Una sola persona borra o acorta la retención de una copia](Validacion.md#v07) · [La clave se guarda junto a la copia y quien roba la copia la descifra](Validacion.md#v10) · [Se pierde la clave y ninguna copia se puede leer](Validacion.md#v10) · [La clave queda en el registro](Validacion.md#v04) · [La copia no se puede restaurar cuando se necesita](Validacion.md#v03) · [El checksum es correcto pero la aplicación no funciona](Validacion.md#v03) · [La restauración sobrescribe producción o monta la copia en un host de producción](Validacion.md#v11) · [La respuesta revela por qué falló la validación](Validacion.md#v04) · [No se puede demostrar qué decisión se tomó y por qué](Validacion.md#v04) · [El registro guarda credenciales o tokens](Validacion.md#v04) · [Una copia falla en silencio y no se descubre hasta restaurar](Validacion.md#v13)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-209, SP 800-34 Rev.1, CSF 2.0 e IR 8374r1 con su texto):** [NIST SP 800-53 Rev.5 · CP-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-9(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-9(2)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-9(3)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-9(7)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-9(8)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-28](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Las copias se cifran o borran junto con producción | Copia segregada con administración separada | Administración de la copia separada de producción | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | La copia se altera | Inmutabilidad según el contexto | Inmutabilidad según el contexto | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | I · Divulgación de información | Quien roba una copia lee los datos | Copias cifradas en reposo | Copias cifradas | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F05 | D · Denegación de servicio | Una copia crítica se borra durante su bloqueo | Bloqueo de la copia crítica durante su retención mínima | Inmutabilidad según el contexto | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F05 | D · Denegación de servicio | Una copia se conserva fuera de la retención aprobada o se elimina antes de tiempo | Retención aprobada aplicada por política | Retención aprobada | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F09 | D · Denegación de servicio | Un siniestro o un ataque en producción alcanza también a las copias | Una copia en un sitio y un dominio separados | Copia en un dominio y un sitio separados | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F06 | T · Manipulación | Una copia corrupta o alterada se acepta como válida | Verificar la huella de cada copia al crearla y antes de usarla | Integridad verificada de cada copia | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F10 | T · Manipulación | Una copia envenenada con malware se da por válida y se restaura | Escaneo antes de dar la copia por válida, con resultado en el catálogo | Copia escaneada y catalogada | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | Una cuenta de administración de producción borra o cambia la retención de las copias | Cuentas y sistema de gestión distintos de los de producción | Administración de la copia separada de producción | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | Una sola persona borra o acorta la retención de una copia | Doble autorización de personas autenticadas y distintas | Doble autorización para borrar copias | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F08 | I · Divulgación de información | La clave se guarda junto a la copia y quien roba la copia la descifra | Clave fuera de la copia, en una custodia aparte | Clave de las copias custodiada aparte y recuperable | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F08 | D · Denegación de servicio | Se pierde la clave y ninguna copia se puede leer | Segundo custodio que recupera la clave | Clave de las copias custodiada aparte y recuperable | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F08 | I · Divulgación de información | La clave queda en el registro | Excluir credenciales y claves del registro | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | La copia no se puede restaurar cuando se necesita | Prueba de restauración periódica | Prueba de restauración obligatoria | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | El checksum es correcto pero la aplicación no funciona | Prueba funcional, no solo de integridad | Prueba de restauración obligatoria | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | La restauración sobrescribe producción o monta la copia en un host de producción | Restauración a un entorno aislado, sin montaje | Restauración en un entorno aislado | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F11 | D · Denegación de servicio | Una copia falla en silencio y no se descubre hasta restaurar | Alerta ante toda falla de una copia | Falla de la copia alertada | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Etiquetas STRIDE.** Las copias que se borran o cifran con producción (F01), la copia alterada (F01), la copia corrupta que se acepta como válida (F06) y la copia envenenada que se da por válida (F10) son manipulación. Quien roba una copia y la lee (F01), la clave guardada junto a la copia (F08), la respuesta con detalle (F03) y el registro con credenciales o claves (F04, F08) son divulgación. Una cuenta de producción que borra copias, una sola persona que borra (F07) y una restauración sobre producción (F02) son elevación de privilegios. El borrado de una copia crítica o de una copia dentro de su retención (F05), el siniestro que alcanza también a las copias (F09), la clave perdida (F08), la copia que no se restaura (F02) y la copia que falla en silencio (F11) son denegación de servicio. No poder demostrar qué se decidió (F04) es repudio. **Por qué F06 y F10 tienen filas STRIDE:** son flujos internos del gestor y no llevan secretos ni administración, pero la integridad de las copias (que una copia alterada o envenenada no se dé por válida) es el activo que el patrón protege; sin esa razón no habría fila.

**Qué es nuevo y qué se conservó.** Se conservaron los flujos F01 a F06 y las siete filas STRIDE, con tres correcciones: la fila de F01 «Las copias se cifran o borran junto con producción» citaba «Retención aprobada» (V01), que prueba otra cosa; ahora cita «Administración de la copia separada de producción» (V05). La cita de «Inmutabilidad según el contexto» era CP-9(8), que trata de protección criptográfica y no de inmutabilidad; ahora cita SP 800-209 e IR 8374r1. Los flujos F05 y F06, que no tenían análisis STRIDE ni razón, ahora lo tienen. Son nuevos los flujos F07 a F11, las zonas «Administración del respaldo», «Custodia de claves» y «Sitio y dominio separados», los nodos «Catálogo de copias» y «Alerta de falla de copia» y las demás filas.

Ningún flujo queda sin análisis STRIDE.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Servicio de datos → Gestor de backup aislado | Canal autenticado de copia | dataset_id, backup_id, cutoff, checksum_ref | 🔒 confidencial | El gestor verifica alcance, permisos, integridad y retención; la administración está separada de producción. |
| F05 | Gestor de backup aislado → Copia inmutable | Escritura única | copia, retención | 🔒 confidencial | Los administradores del origen no pueden borrarla |
| F09 | Copia inmutable → Copia en sitio separado | Réplica al sitio y dominio separados | backup_id, destino, huella | 🔒 confidencial | La copia se replica a un sitio y un dominio de administración distintos de los de producción. |
| F06 | Gestor de backup aislado → Verificación de integridad | Verificación | hash, fecha | 🔒 interno | Una copia sin verificar no cuenta |
| F10 | Verificación de integridad → Catálogo de copias | Registro en el catálogo | backup_id, verificada, escaneo, fecha | 🔒 interno | Una copia sin escaneo registrado no se da por válida y una infectada no se restaura. |
| F07 | Administración del respaldo → Gestor de backup aislado | Órdenes administrativas autenticadas | acción, backup_id, cuenta, autorizaciones | 🔒 confidencial | El gestor rechaza órdenes de cuentas de producción y exige dos autorizaciones distintas para borrar o acortar la retención. |
| F08 | Custodia de claves → Gestor de backup aislado | Clave efímera de custodia | key_ref, custodio, vigencia | 🔒 confidencial | La clave no se guarda con la copia, ni en el registro, y existe un segundo custodio que la recupera. |
| F02 | Gestor de backup aislado → Restauración de prueba | Restauración autorizada a un entorno aislado | backup_id, restore_ref, checksum_verified, functional_test | 🔒 confidencial | El operador comprueba la consistencia de la aplicación, no solo el checksum. |
| F03 | Gestor de backup aislado → Servicio de datos | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Gestor de backup aislado → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F11 | Gestor de backup aislado → Alerta de falla de copia | Alerta de falla de copia | job_id, backup_id, motivo | 🔒 interno | Toda copia que falla genera una alerta con su identificador. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"dataset_id": "D-01", "backup_id": "B-01", "cutoff": "2030-01-01T00:00:00Z", "checksum_ref": "sha256:<synthetic>", "restore_ref": "R-01", "functional_test": "pass"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Retención aprobada | `aprobada; 35 días en el laboratorio` | Gestor de backup aislado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-9: hacer copias de la información de usuario, de sistema y de la documentación, y proteger su confidencialidad, integridad y disponibilidad; la guía menciona firmas digitales y hashes criptográficos para proteger la integridad (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-209](https://csrc.nist.gov/pubs/sp/800/209/final) · DP-SS-R1: el plan de protección de datos especifica la frecuencia y la retención por nivel (por ejemplo 48 copias horarias y 30 diarias), el tipo, los medios y la gestión del ciclo de vida, que incluye el seguimiento de las copias frente a la política y el borrado afirmativo de las que ya no se necesitan (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-209](https://csrc.nist.gov/pubs/sp/800/209/final) · RA-SS-R7: fijar los requisitos de retención y de frecuencia de copia de cada activo de datos y diseñar la tecnología para cumplirlos (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Inmutabilidad según el contexto | `copias críticas inmutables durante 14 días` | Gestor de backup aislado | [NIST SP 800-209](https://csrc.nist.gov/pubs/sp/800/209/final) · Definición: la inmutabilidad es la capacidad de bloquear los datos después de crearlos para impedir que se alteren o se borren; IS-SS-R10: considerar el almacenamiento inmutable (bloqueo de retención, bloqueo de bóveda, políticas de inmutabilidad) para aislar y proteger los datos de recuperación (contrastada con el texto del documento, leído el 2026-12-27); [NIST IR 8374r1](https://csrc.nist.gov/pubs/ir/8374/r1/final) · PR.DS-11 aplicado al ransomware: las copias deberían tener una copia fuera de línea (el texto dice «should», una recomendación) o de otro modo fuera del alcance del atacante o de la infección; entre las medidas se menciona guardar los datos en un formato inmutable (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V02 |
| Prueba de restauración obligatoria | `requerida; al menos cada 30 días en datos críticos` | Entorno de restauración | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-9(1): probar la información de las copias para verificar la fiabilidad del medio y la integridad de la información; la guía sugiere descifrar y llevar una muestra de archivos al sitio primario para compararla (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-9(2): usar una muestra de la información de las copias en la restauración de funciones seleccionadas del sistema como parte de las pruebas del plan de contingencia (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-209](https://csrc.nist.gov/pubs/sp/800/209/final) · DP-SS-R3(b): probar periódicamente las copias (al menos cada mes en datos críticos) para verificar su integridad y que se pueden restaurar; con requisitos estrictos de velocidad, una restauración completa de punta a punta, por ejemplo del conjunto de datos a un entorno aislado de recuperación (contrastada con el texto del documento, leído el 2026-12-27); [NIST CSF 2.0](https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final) · PR.DS-11: las copias de los datos se crean, protegen, mantienen y prueban (contrastada con el texto del documento (CSWP 29, 26 de febrero de 2024), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría y las herramientas de registro contra el acceso, la modificación y el borrado no autorizados, y alertar si se detectan (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.AN-06 (R1 y N2): proteger la confidencialidad y la integridad de los registros de la respuesta y dejar el acceso solo a personal autorizado, porque pueden contener información sensible (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Administración de la copia separada de producción | `credenciales y sistema de gestión distintos de producción` | Gestor de backup aislado | [NIST SP 800-209](https://csrc.nist.gov/pubs/sp/800/209/final) · IS-SS-R2: los sistemas que guardan las copias de recuperación ante un ciberataque se gestionan desde sistemas de gestión designados y separados de producción y de todo lo conectado a producción, y no se puede acceder a ellos con credenciales normales (de producción ni de copias normales) (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-209](https://csrc.nist.gov/pubs/sp/800/209/final) · IS-SS-R3(b): los derechos de acceso a los archivos y copias de largo plazo son distintos de los de otras tareas de administración de almacenamiento, con identificadores de usuario, cuentas y credenciales separados (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-209](https://csrc.nist.gov/pubs/sp/800/209/final) · DP-SS-R4: la configuración de la protección de datos se gestiona de forma central y separada del plano de consumo de datos, y los servidores y clientes no pueden cambiar su propia configuración de protección (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Copia en un dominio y un sitio separados | `una copia fuera del sitio y del dominio de producción` | Gestor de backup aislado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-6: establecer un sitio alterno de almacenamiento con acuerdos para guardar y recuperar las copias, con controles equivalentes a los del sitio primario (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-6(1): identificar un sitio alterno de almacenamiento suficientemente separado del primario para reducir la exposición a las mismas amenazas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-9(3): guardar copias de la información crítica en una instalación separada o en un contenedor resistente al fuego que no esté en el mismo lugar que el sistema operativo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-209](https://csrc.nist.gov/pubs/sp/800/209/final) · IS-SS-R1(a) e IS-SS-R4: las copias de recuperación ante un ciberataque se crean en entornos de almacenamiento separados (sistemas físicamente separados en nubes privadas, cuentas separadas en nubes públicas) y se guardan fuera del sitio donde está producción (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Doble autorización para borrar copias | `dos personas autenticadas y distintas` | Gestor de backup aislado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-9(7): exigir doble autorización para borrar o destruir las copias definidas; la guía lo llama también control de dos personas y sugiere rotar a quienes autorizan para reducir la colusión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: dividir funciones entre personas o roles distintos para reducir el riesgo de abuso de privilegios sin colusión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Integridad verificada de cada copia | `verificar cada copia al crearla y antes de usarla` | Gestor de backup aislado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-9: hacer copias de la información de usuario, de sistema y de la documentación, y proteger su confidencialidad, integridad y disponibilidad; la guía menciona firmas digitales y hashes criptográficos para proteger la integridad (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-9(1): probar la información de las copias para verificar la fiabilidad del medio y la integridad de la información; la guía sugiere descifrar y llevar una muestra de archivos al sitio primario para compararla (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7: emplear herramientas de verificación de integridad para detectar cambios no autorizados en el software, el firmware y la información, y actuar cuando se detecten; la guía incluye sumas de verificación y hashes criptográficos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST CSF 2.0](https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final) · RC.RP-03: verificar la integridad de las copias y de otros activos de restauración antes de usarlos para restaurar (contrastada con el texto del documento (CSWP 29, 26 de febrero de 2024), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Copias cifradas | `cifrado requerido en reposo` | Gestor de backup aislado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-9(8): aplicar mecanismos criptográficos para evitar la divulgación y la modificación de las copias definidas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-28: proteger la confidencialidad y la integridad de la información en reposo, con mecanismos como el cifrado, tanto de la información de usuario como de la de sistema (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-209](https://csrc.nist.gov/pubs/sp/800/209/final) · DP-SS-R1(c): los métodos de cifrado de los datos de las copias deberían ser al menos tan seguros (el texto dice «should», una recomendación) como el cifrado de los datos protegidos, y se considera la retención y la rotación de las claves (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Clave de las copias custodiada aparte y recuperable | `clave fuera de la copia y con un segundo custodio` | Gestor de backup aislado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-12: establecer y gestionar las claves criptográficas cuando se usa criptografía, según los requisitos de gestión de claves definidos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-34 Rev.1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final) · §5.1.2: las claves se guardan separadas de los datos cifrados de la copia primaria, pero accesibles, y hace falta un proceso sólido de gestión de claves para que los datos cifrados estén disponibles cuando se necesiten (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-209](https://csrc.nist.gov/pubs/sp/800/209/final) · RA-SS-R1: incluir entre los elementos protegidos y respaldados los certificados y las claves de cifrado para que la restauración sea completa (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Restauración en un entorno aislado | `entorno aislado de preparación, sin montaje en producción` | Entorno de restauración | [NIST SP 800-209](https://csrc.nist.gov/pubs/sp/800/209/final) · IS-SS-R7(a): las copias de recuperación ante un ciberataque no se montan, exportan ni mapean a un host o aplicación, y se restauran (se empujan) a un entorno aislado de preparación y no directamente a los equipos de destino (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-209](https://csrc.nist.gov/pubs/sp/800/209/final) · RA-SS-R9: separar los datos de la aplicación para poder restaurar los datos sin restaurar código o software infectado (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
| Copia escaneada y catalogada | `escaneo antes de dar la copia por válida y registro en el catálogo` | Entorno de restauración | [NIST SP 800-209](https://csrc.nist.gov/pubs/sp/800/209/final) · DP-SS-R3(c): mantener un catálogo de recuperación actualizado que registre cada copia y con qué herramientas antimalware se escaneó y con qué resultado; para datos sensibles, escanear periódicamente al menos un subconjunto de las copias pasadas para identificar copias envenenadas (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-209](https://csrc.nist.gov/pubs/sp/800/209/final) · RA-SS-R11: en la información crítica, escanear las copias de recuperación con varias herramientas antimalware; si no es posible escanearlas todas, escanear un subconjunto y llevar el registro de las escaneadas (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
| Falla de la copia alertada | `alerta ante toda falla de una copia` | Gestor de backup aislado | [NIST SP 800-209](https://csrc.nist.gov/pubs/sp/800/209/final) · DP-SS-R3(a): vigilar la ejecución de las copias según la política y los mecanismos de notificación asociados (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-209](https://csrc.nist.gov/pubs/sp/800/209/final) · RA-SS-R8: validar periódicamente que las copias están en buen estado, incluida la comprobación de que no hay errores registrados y de que el medio está sano (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V13 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

El catálogo OSCAL 5.2.0 (copia local) se leyó el 2026-12-27 para CP-4, CP-6, CP-6(1), CP-9, CP-9(1), CP-9(2), CP-9(3), CP-9(7), CP-9(8), AC-5, SC-12, SC-28, SI-7, AU-3 y AU-9. Se extrajo el texto de los PDF de NIST SP 800-209 (2020), SP 800-34 Rev. 1 (2010), NIST CSF 2.0 (CSWP 29, 2024), NIST IR 8374r1 (2026) y SP 800-61 Rev. 3 (2025) y se leyeron los pasajes citados. No se leyeron el Reglamento DORA (EUR-Lex devolvió una respuesta vacía), ISO 22301 ni ISO/IEC 27001 (de pago) ni NIST SP 1800-11 (el PDF llegó dañado). Las citas dicen qué texto se leyó y qué no cubre. Convención de lectura: cuando una cita dice «pide», «conviene» o «debería», la fuente usa «should» (recomendación) y no «must» o «shall» (requisito); en los pasajes de SP 800-209 (IS-SS, RA-SS y DP-SS) la fuente enuncia recomendaciones, de modo que un verbo en indicativo («se restauran», «se gestionan», «se guarda») no las convierte en requisito.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Retención aprobada | CP-9 pide copias que reflejen los requisitos del plan de contingencia; SP 800-209 DP-SS-R1 y RA-SS-R7 piden fijar la frecuencia y la retención y dar seguimiento al ciclo de vida, incluido el borrado de lo que ya no se necesita. **Parcial:** ninguna fija un valor; los 35 días son del laboratorio |
| Inmutabilidad según el contexto | SP 800-209 define la inmutabilidad (bloquear los datos para impedir que se alteren o se borren) y en IS-SS-R10 pide considerarla; IR 8374r1 (PR.DS-11) pide una copia fuera del alcance del atacante. **Hipótesis:** ninguna dice qué copias son críticas ni cuántos días se bloquean; los 14 días son del laboratorio. Corrige la cita anterior a CP-9(8), que no trata de inmutabilidad |
| Prueba de restauración obligatoria | CP-9(1) y CP-9(2) piden probar la fiabilidad y restaurar funciones con una muestra; SP 800-209 DP-SS-R3(b) pide probar al menos cada mes en datos críticos y, si la velocidad importa, una restauración completa a un entorno aislado; CSF 2.0 PR.DS-11 pide copias probadas. **Parcial:** ninguna pide la prueba funcional de la aplicación ni alertar una prueba vencida |
| Datos excluidos del registro | AU-3 dice qué contiene un registro, AU-9 pide protegerlo y RS.AN-06 de SP 800-61 Rev. 3 pide proteger los registros de respuesta. **Parcial:** ninguna enumera las exclusiones |
| Administración de la copia separada de producción | SP 800-209 IS-SS-R2, IS-SS-R3(b) y DP-SS-R4 piden sistemas de gestión separados de producción, credenciales distintas y una configuración que los servidores y clientes no puedan cambiar. **Parcial:** IS-SS-R2 y R3 hablan de las copias de recuperación ante un ciberataque; aplicarlo a toda copia es del patrón |
| Copia en un dominio y un sitio separados | CP-6, CP-6(1) y CP-9(3) piden un sitio alterno suficientemente separado e instalaciones separadas; SP 800-209 IS-SS-R1(a) e IS-SS-R4 piden entornos de almacenamiento separados y fuera del sitio. **Parcial:** CP-6(1) deja a la organización decidir el grado de separación |
| Doble autorización para borrar copias | CP-9(7) pide doble autorización para borrar o destruir las copias definidas y sugiere rotar a los autorizadores; AC-5 pide dividir funciones. **Parcial:** qué copias cubre lo define la organización |
| Integridad verificada de cada copia | CP-9 y CP-9(1) piden proteger y probar la integridad, SI-7 detectar cambios no autorizados y CSF 2.0 RC.RP-03 verificar antes de restaurar. **Parcial:** ninguna dice que una copia sin verificar no cuente |
| Copias cifradas | CP-9(8) y SC-28 piden proteger la información de las copias con mecanismos criptográficos; SP 800-209 DP-SS-R1(c) pide un cifrado al menos tan fuerte como el de los datos protegidos. **Parcial:** el algoritmo es del dominio 08 |
| Clave de las copias custodiada aparte y recuperable | SC-12 pide gestionar las claves; SP 800-34 §5.1.2 pide guardarlas separadas de los datos cifrados pero accesibles; SP 800-209 RA-SS-R1 pide respaldar las claves de cifrado. **Hipótesis:** ninguna pide un segundo custodio; es del patrón (OSA SP-034 trae la pérdida de claves como amenaza) |
| Restauración en un entorno aislado | SP 800-209 IS-SS-R7(a) pide restaurar a un entorno aislado de preparación y no montar la copia en un host, y RA-SS-R9 separar los datos de la aplicación. **Parcial:** IS-SS-R7 habla de las copias de recuperación ante un ciberataque; aplicarlo a toda restauración es del patrón |
| Copia escaneada y catalogada | SP 800-209 DP-SS-R3(c) y RA-SS-R11 piden un catálogo con los escaneos antimalware de cada copia y escanear al menos un subconjunto. **Parcial:** ninguna exige el escaneo antes de dar la copia por válida |
| Falla de la copia alertada | SP 800-209 DP-SS-R3(a) pide vigilar la ejecución de las copias con notificaciones y RA-SS-R8 validar que estén sanas. **Parcial:** ninguna dice que toda falla genere una alerta |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Retención aprobada | `aprobada; 35 días en el laboratorio` | la retención se define por tipo de dato y requisito, con revisión periódica; lo que vence se elimina según la política y lo que no vence se conserva | Se conserva poco y no se puede volver a un punto necesario, o demasiado y se acumula riesgo. | Retener mucho cuesta y aumenta la exposición. Los 35 días son del laboratorio; las fuentes piden fijar la retención, no un valor. | V01 |
| Inmutabilidad según el contexto | `copias críticas inmutables durante 14 días` | las copias críticas son inmutables durante su retención mínima; el resto según el riesgo | Un ataque o error borra las copias. | La inmutabilidad dificulta corregir errores y aumenta el costo. Las fuentes piden considerarla; qué copias son críticas y los 14 días de bloqueo del laboratorio son del patrón. | V02 |
| Prueba de restauración obligatoria | `requerida; al menos cada 30 días en datos críticos` | la restauración se prueba de forma periódica, con verificación funcional, y una prueba vencida se alerta | Copias inservibles descubiertas en el desastre. | Probar cuesta capacidad y tiempo. SP 800-209 pide al menos una prueba mensual en datos críticos; la prueba funcional de la aplicación va más allá del checksum y es del patrón. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. Ninguna fuente enumera las exclusiones. | V04 |
| Administración de la copia separada de producción | `credenciales y sistema de gestión distintos de producción` | quien administra las copias no usa credenciales de producción, y un administrador o un servidor de producción no puede borrar ni cambiar la retención de las copias | Con las credenciales de producción comprometidas, el atacante borra o cifra también las copias. | Una administración separada exige más personas y credenciales y puede demorar una restauración urgente; se compensa con un procedimiento de emergencia ensayado. Quién emite esas credenciales es del dominio 04. | V05 |
| Copia en un dominio y un sitio separados | `una copia fuera del sitio y del dominio de producción` | al menos una copia vive en un sitio y un dominio de administración distintos de los de producción | Un siniestro o un ataque en producción alcanza también a las copias. | Un sitio separado cuesta y alarga la restauración si hay que traer los datos. Que la separación sea de sitio y de dominio a la vez es la forma del patrón. | V06 |
| Doble autorización para borrar copias | `dos personas autenticadas y distintas` | borrar o acortar la retención de una copia exige la autorización de dos personas autenticadas y distintas | Una persona, por error o por sabotaje, borra copias que nadie más ve. | Dos personas por cada borrado frenan la limpieza rutinaria; se compensa con una política de vencimiento automático dentro de la retención. CP-9(7) deja a la organización definir qué copias cubre. | V07 |
| Integridad verificada de cada copia | `verificar cada copia al crearla y antes de usarla` | cada copia lleva una huella; una copia con huella distinta no cuenta como válida ni se restaura | Una copia corrupta o alterada se acepta como válida y se descubre al restaurar. | Verificar cada copia consume tiempo y lectura de almacenamiento; se compensa con la verificación al crear y una muestra periódica. Las fuentes piden verificar; la regla de no restaurar una copia sin verificar es del patrón. | V08 |
| Copias cifradas | `cifrado requerido en reposo` | las copias se cifran en reposo con un método al menos tan fuerte como el de los datos protegidos | Quien roba una copia lee los datos. | El cifrado añade gestión de claves y puede alargar la restauración. Qué algoritmo y qué longitud se usan lo fijan los patrones de criptografía. | V09 |
| Clave de las copias custodiada aparte y recuperable | `clave fuera de la copia y con un segundo custodio` | la clave no se guarda con la copia y existe un segundo custodio que la recupera si el principal se pierde | La clave junto a la copia permite a quien la roba descifrarla, y una clave perdida vuelve inservibles todas las copias. | Un segundo custodio amplía la superficie de la clave; se compensa con acceso de dos personas. Las fuentes piden guardarla separada y accesible; el segundo custodio es del patrón (OSA SP-034 trae la pérdida de claves como amenaza). | V10 |
| Restauración en un entorno aislado | `entorno aislado de preparación, sin montaje en producción` | la restauración, también la de prueba, se hace a un entorno aislado y nunca sobre producción ni montando la copia en un host de producción | Una restauración de prueba sobrescribe producción o introduce una copia infectada en ella. | Un entorno aislado cuesta capacidad y no reproduce todo el tráfico. Las fuentes lo piden para las copias de recuperación ante un ciberataque; aplicarlo a toda restauración es del patrón. | V11 |
| Copia escaneada y catalogada | `escaneo antes de dar la copia por válida y registro en el catálogo` | una copia no es válida hasta que se escanea; el resultado queda en el catálogo y una copia infectada no se restaura | Una copia envenenada se restaura y reintroduce el malware. | Escanear todas las copias es lento y caro; se compensa con un subconjunto registrado. Las fuentes aceptan escanear un subconjunto; exigirlo antes de dar la copia por válida es más estricto y es del patrón. | V12 |
| Falla de la copia alertada | `alerta ante toda falla de una copia` | una copia que falla genera una alerta con su identificador; el silencio no cuenta como éxito | La copia falla durante semanas y se descubre al restaurar. | Alertar toda falla produce ruido ante fallas breves y reintentables; se compensa con agrupar por trabajo. Las fuentes piden vigilar; la regla de alertar cada falla es del patrón. | V13 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Gestor de backup aislado | [Parámetros del componente](config.yaml) | [Retención aprobada](Validacion.md#v01)<br>[Inmutabilidad según el contexto](Validacion.md#v02)<br>[Administración de la copia separada de producción](Validacion.md#v05)<br>[Copia en un dominio y un sitio separados](Validacion.md#v06)<br>[Doble autorización para borrar copias](Validacion.md#v07)<br>[Integridad verificada de cada copia](Validacion.md#v08)<br>[Copias cifradas](Validacion.md#v09)<br>[Clave de las copias custodiada aparte y recuperable](Validacion.md#v10)<br>[Falla de la copia alertada](Validacion.md#v13) |
| Entorno de restauración | [Parámetros del componente](config.yaml) | [Prueba de restauración obligatoria](Validacion.md#v03)<br>[Restauración en un entorno aislado](Validacion.md#v11)<br>[Copia escaneada y catalogada](Validacion.md#v12) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_copia_simulada.py`](pruebas/test_copia_simulada.py) | Criterio de V01 a V13 contra un gestor de copias simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), con copias, claves efímeras, sitios y cuentas sintéticos en memoria y un cifrado sintético, y contra variantes defectuosas de `config.yaml`. No hay almacenamiento, copia, restauración ni credencial reales: ninguna prueba copia, borra ni restaura datos reales. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1 y datos en memoria
```

## Operación y escenarios de fallo

- Prueba fallida: tratar la copia como inválida, alertar y corregir antes de confiar en ella.
- Restauración parcial: comprobar la consistencia entre datos y aplicación con la prueba funcional.
- Copia comprometida o infectada: no restaurarla; usar la anterior verificada y escaneada.
- Credencial de producción comprometida: no alcanza a las copias; el gestor rechaza órdenes de cuentas de producción y exige dos autorizaciones para borrar.
- Pérdida de la clave principal: se recupera con el segundo custodio; sin él, las copias son ilegibles.
- Sitio de producción perdido: se restaura desde el sitio separado, a un entorno aislado.
- Copia que falla en silencio: la alerta de F11 obliga a revisarla; sin alerta no se da por buena.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; SP 800-209, SP 800-34 Rev. 1, CSF 2.0, IR 8374r1 y SP 800-61 Rev. 3 con su PDF. OWASP no aplica: el patrón no es una API ni una aplicación. No se leyó el Reglamento DORA (EUR-Lex devolvió una respuesta vacía); ISO 22301 e ISO/IEC 27001 son de pago y no se contrastaron; SP 1800-11 no se leyó (PDF dañado).
- **Valores:** 35 días de retención, 14 de bloqueo y 30 de intervalo entre pruebas son hipótesis de laboratorio; los fija el dueño con base en el riesgo y los requisitos aplicables. El intervalo de 30 días sale de la recomendación mensual de SP 800-209 para datos críticos, pero no es un requisito.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real. El simulador comprueba que `config.yaml` active las reglas del patrón, no que un gestor real las cumpla. Quedan manuales el calendario real de retención (V01), el bloqueo real y qué copias son críticas (V02), la restauración y la prueba funcional reales (V03), el registro real (V04), la separación real de credenciales y de sistemas de gestión (V05), la separación física y de cuentas (V06), la autenticación real y la rotación de autorizadores (V07), la herramienta y el medio de la verificación (V08), el algoritmo y el almacenamiento (V09), la custodia real de la clave (V10), la red y los permisos del entorno aislado (V11), las herramientas antimalware (V12) y el canal de alertas (V13).
- **No modelado:** la frecuencia de las copias y el RPO (SP 800-209 DP-SS-R1 y DP-SS-R10), la copia base independiente de producción (IS-SS-R5), la copia fuera de línea con aislamiento físico (IS-SS-R8) y la revisión periódica del aislamiento (IS-SS-R9). IR 8374r1 y la guía de la CISA recomiendan mantener una copia fuera de línea; el patrón la trata como una decisión del dueño.
- **Dependencia con el dominio 04:** las credenciales de administración, la identidad de los autorizadores y la custodia de la clave dependen de los patrones de identidades y de gestión de secretos. Solo se registra.
- **Dependencia con el dominio 08:** el algoritmo de cifrado, la clasificación de los datos y la retención por requisito legal o de privacidad (que puede chocar con la conservación de copias). Solo se registra.
- **Dependencia con el dominio 09:** en una nube pública, la separación se logra con cuentas separadas. Solo se registra.
- **Dependencia con el dominio 06:** el aislamiento de red del sitio separado y del entorno de restauración. Solo se registra.
- **Dependencia con Disaster Recovery y Resiliencia ante Ransomware (dominio 13):** el orden de restauración de un servicio y la recuperación con credenciales independientes son de esas capacidades. Solo se registra.
- **Citas:** no tuvieron revisión independiente.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.

## Adopción

1. Separar la administración de las copias de la de producción y exigir dos autorizaciones para borrar.
2. Definir la retención por tipo de dato, qué copias son críticas y cuántos días se bloquean.
3. Cifrar las copias y guardar la clave aparte, con un segundo custodio.
4. Replicar al menos una copia a un sitio y un dominio separados.
5. Verificar y escanear cada copia y llevar el catálogo.
6. Alertar toda falla de copia.
7. Programar pruebas de restauración funcionales a un entorno aislado, al menos cada mes en datos críticos.
8. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CP-4, CP-6, CP-6(1), CP-9, CP-9(1), CP-9(2), CP-9(3), CP-9(7), CP-9(8), AC-5, SC-12, SC-28, SI-7, AU-3 y AU-9. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-27; la página de csrc.nist.gov no se leyó.
- [NIST SP 800-209](https://csrc.nist.gov/pubs/sp/800/209/final): DP-SS-R1, DP-SS-R3, DP-SS-R4, IS-SS-R1 a IS-SS-R4, IS-SS-R7, IS-SS-R10, RA-SS-R1, RA-SS-R7 a RA-SS-R9 y RA-SS-R11. Se leyeron los pasajes citados del PDF el 2026-12-27.
- [NIST SP 800-34 Rev.1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final): §5.1.2. Se leyó el pasaje citado del PDF el 2026-12-27.
- [NIST CSF 2.0](https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final): PR.DS-11 y RC.RP-03. Se leyó el texto de los resultados en el PDF el 2026-12-27.
- [NIST IR 8374r1](https://csrc.nist.gov/pubs/ir/8374/r1/final) (junio de 2026): PR.DS-11 aplicado al ransomware. Se leyó el pasaje del PDF el 2026-12-27.
- [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final): RS.AN-06. Se leyó el pasaje citado del PDF el 2026-12-27.
- [CISA #StopRansomware Guide](https://www.cisa.gov/stopransomware/ransomware-guide) (fuente no registrada en sources.json): se leyó la sección de preparación el 2026-12-27; recomienda copias cifradas y fuera de línea y probar su disponibilidad e integridad. No se usa como cita de un parámetro.
- [OSA SP-034 Cyber Resilience](../../../../osa/patterns/sp-034.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-034/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta local. Es el equivalente más cercano: trata de resiliencia ante ciberataques, no solo de copias. Trae T-CR-001 (ransomware que cifra datos y sistemas; CP-09, CP-06, SC-28, CP-10), T-CR-003 (compromiso de la infraestructura de copias; SC-07, AC-02, CP-06, SC-32), T-CR-006 (sabotaje interno de la recuperación; AC-05, AC-02, AU-02, CP-09), T-CR-007 (ataque coordinado a producción y a las copias; SC-07, SC-32, CP-06, CP-07) y T-CR-009 (pérdida de claves que impide leer las copias; SC-12, SC-13, CP-09, CP-06). Coinciden con este patrón en CP-9, CP-6, SC-28, SC-12 y AC-5.
- Los demás valores (35, 14 y 30 días, la regla de dos autorizaciones, el segundo custodio y el escaneo antes de dar la copia por válida) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
