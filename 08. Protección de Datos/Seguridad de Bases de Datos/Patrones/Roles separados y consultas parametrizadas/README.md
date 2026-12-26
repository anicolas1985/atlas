# Roles separados y consultas parametrizadas

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. La aplicación usa roles de base de datos con permisos mínimos y separados por función, cada uno con su credencial, consultas parametrizadas y una conexión cifrada y verificada.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-26, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Roles separados de lectura y escritura, consultas parametrizadas, TLS verificado y auditoría sin datos sensibles |
| Alcance ampliado (versión 0.2) | Rol de escritura sin cambios de esquema, rol de lectura limitado a sus tablas, una credencial por servicio y rol, cambios de esquema con aprobación, identificadores dinámicos por lista permitida, respuesta mínima y nueve campos del evento |
| Fuera de alcance | Cifrado en reposo y respaldos |
| Fuera de alcance ampliado (versión 0.2) | La base de datos, el controlador y el sistema de secretos reales, la validación del esquema de entrada (patrón del dominio 07), el filtro por tenant y objeto (patrón del dominio 04), el cifrado de campos y de tablas, las bases no relacionales y el endurecimiento del servidor de base |

## Aplicabilidad

**Úsalo cuando:** una aplicación usa una sola cuenta con permisos amplios y arma consultas con texto del usuario.

**No lo uses (o adáptalo) cuando:** la base es de solo lectura pública sin datos sensibles.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** El servicio de reportes usa la misma cuenta que el de escritura y puede modificar cualquier tabla. Una falla en una consulta permite ejecutar un `UPDATE` que nadie esperaba: un lector se convierte en escritor. La conexión además no verifica el certificado del servidor.

**La idea.** Cada función tiene su rol y su propia credencial: el de lectura no puede escribir ni leer tablas ajenas, el de escritura no cambia el esquema y solo el de administración lo hace, con aprobación. La aplicación valida tenant y objeto antes de consultar (patrón de autorización, dominio 04), usa sentencias preparadas y elige los identificadores dinámicos de una lista permitida. La conexión usa TLS con verificación del servidor, y la auditoría registra lo necesario sin valores ni datos sensibles.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El servicio se conecta con su rol**

El servicio de lectura usa una cuenta de solo lectura; nunca la de escritura ni la de administración, y cada rol tiene su propia credencial.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SRV["Servicio de lectura<br/>&nbsp;"]
  A["👤 Servicio de lectura<br/>consulta"]
 end
 subgraph ROL["Control de roles SQL<br/>&nbsp;"]
  B["🛡 Control de roles SQL<br/>rol, esquema, parámetros"]
  RLE{{"👁 Rol de lectura<br/>solo SELECT"}}
  RWR{{"✍ Rol de escritura<br/>INSERT, UPDATE, DELETE sin DDL"}}
 end
 A -->|"F01 · conexión y consulta"| B
 B -->|"F05 · autenticar con el rol de lectura 🔒"| RLE
 B -->|"F07 · autenticar con el rol de escritura 🔒"| RWR
 B -->|"F03 · resultado"| A
 style SRV fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style ROL fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Servicio de lectura → Control de roles SQL | Conexión TLS autenticada y sentencia preparada | db_role, operation, tenant_id, resource_id | 🔒 interno | La base valida rol y esquema; la aplicación valida tenant y objeto antes de consultar (patrón de autorización, dominio 04) y los identificadores dinámicos salen de una lista permitida. |
| F05 | Control de roles SQL → Rol de lectura | Autenticación de base | usuario, rol, credencial | 🔒 confidencial | El rol no puede alterar datos ni esquema; su credencial es propia del servicio y no está en el código. |
| F07 | Control de roles SQL → Rol de escritura | Autenticación de base | usuario, rol, credencial | 🔒 confidencial | El rol escribe solo en sus tablas y no puede cambiar el esquema ni los permisos. |
| F03 | Control de roles SQL → Servicio de lectura | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Cada consulta va parametrizada**

La base ejecuta plantillas con parámetros y no acepta SQL construido por concatenación; la conexión verifica al servidor.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ROL["Control de roles SQL<br/>&nbsp;"]
  B["🛡 Control de roles SQL<br/>rol, esquema, parámetros"]
 end
 subgraph BAS["Base de datos<br/>&nbsp;"]
  C[("⚙ Base de datos<br/>limita lo que ve")]
 end
 B -->|"F02 · resultado y auditoría 🔒"| C
 style ROL fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style BAS fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Control de roles SQL → Base de datos | Resultado y auditoría | query_ref, row_count, decision, session_ref | 🔒 confidencial | La aplicación filtra la respuesta; la auditoría excluye datos sensibles innecesarios. |

**3. La administración queda aparte**

Los cambios de esquema los hace otro rol, con otro ciclo de aprobación, y el registro no recibe valores.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ROL["Control de roles SQL<br/>&nbsp;"]
  B["🛡 Control de roles SQL<br/>rol, esquema, parámetros"]
  RDM(["🧑🔧 Rol de administración<br/>DDL"])
 end
 subgraph BAS["Base de datos<br/>&nbsp;"]
  C[("⚙ Base de datos<br/>limita lo que ve")]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄 Registro protegido")]
 end
 RDM -->|"F06 · cambios de esquema (DDL) 🔒"| C
 B -.->|"F04 · decisión y correlación"| L
 style ROL fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style BAS fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Rol de administración → Base de datos | Cambio de esquema | migración, aprobación | 🔒 interno | Solo el rol de administración, con la aprobación de una persona distinta de quien escribió la migración. |
| F04 | Control de roles SQL → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, operation, db_role, query_ref | 🔒 interno | El registro valida identidad, integridad y minimización; guarda una referencia de la consulta y no sus valores. |

_Zonas: 🟩 Aplicación · 🟦 Identidad · 🟪 Datos · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F07 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Servicio de lectura<br/>consulta
 participant n_B as 🛡 Control de roles SQL<br/>rol, esquema, parámetros
 participant n_RLE as 👁 Rol de lectura<br/>solo SELECT
 participant n_RWR as ✍ Rol de escritura<br/>INSERT, UPDATE, DELETE sin DDL
 actor n_RDM as 🧑🔧 Rol de administración<br/>DDL
 participant n_C as ⚙ Base de datos<br/>limita lo que ve
 participant n_L as 🗄 Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_RWR: 1. El servicio se conecta con su rol
 n_A->>n_B: F01 · conexión y consulta
 n_B->>n_RLE: F05 · autenticar con el rol de lectura 🔒
 n_B->>n_RWR: F07 · autenticar con el rol de escritura 🔒
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_C: 2. Cada consulta va parametrizada
 n_B->>n_C: F02 · resultado y auditoría 🔒
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. La administración queda aparte
 n_RDM->>n_C: F06 · cambios de esquema (DDL) 🔒
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una consulta con roles separados

El servicio de lectura pide la conexión con su rol y su credencial propia (F01, F05); la escritura usa otro rol y otra credencial (F07). Antes de consultar, la aplicación valida tenant y objeto, con el patrón de autorización del dominio 04, y arma la consulta con una plantilla, parámetros y, si el usuario elige una columna o un orden, un valor de una lista permitida (F01). La conexión hacia la base verifica el certificado y el nombre del servidor, y la base ejecuta la consulta con el permiso del rol, sobre las tablas que su función necesita (F02). La aplicación recibe el identificador, la decisión y un código de motivo, sin el mensaje de la base (F03). Cada decisión deja un evento con nueve campos, con la referencia de la consulta y sin valores (F04). Los cambios de esquema los hace el rol de administración, con la aprobación de otra persona y con una credencial que la aplicación no tiene (F06).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Separar roles"]
  direction TB
  sp1[" "]:::sep
  c1_1["Rol de lectura sin escritura"]:::ctl
  c1_2["Rol de escritura sin cambios de esquema"]:::ctl
  c1_3["Rol de lectura limitado a sus tablas"]:::ctl
  c1_4["Credencial propia por servicio y rol"]:::ctl
  c1_5["Cambios de esquema aprobados"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3 ~~~ c1_4 ~~~ c1_5
 end
 subgraph S2["2 · Parametrizar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Consultas parametrizadas"]:::ctl
  c2_2["Identificadores dinámicos por lista permitida"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Conectar con confianza"]
  direction TB
  sp3[" "]:::sep
  c3_1["Verificación TLS del servidor obligatoria"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Auditar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Datos excluidos del registro"]:::ctl
  c4_2["Campos del evento de consulta"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c1_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c1_5 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/Validacion.md#v10" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un rol de lectura escribe datos"]:::amen
  g1_2["Inyección por consultas concatenadas"]:::amen
  g1_3["Un impostor se hace pasar por el servidor de base"]:::amen
  g1_4["La auditoría guarda datos sensibles"]:::amen
  g1_5["El rol de escritura puede cambiar el esquema"]:::amen
  g1_6["El rol de lectura lee tablas ajenas a su función"]:::amen
  g1_7["Una credencial compartida entre servicios"]:::amen
  g1_8["Una migración sin aprobar cambia la estructura"]:::amen
  g1_9["Un identificador elegido por el usuario altera la consulta"]:::amen
  g1_10["La respuesta revela por qué falló la validación"]:::amen
  g1_11["No se puede demostrar qué decisión se tomó"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; las hojas de OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SC-8"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · SC-23"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · SI-10"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · IA-5"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · CM-5"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Separar roles** — _¿Quién puede escribir?_<br>Si falla: lectores que escriben.
- **2 · Parametrizar** — _¿Se concatena?_<br>Si falla: inyección.
- **3 · Conectar con confianza** — _¿Es el servidor correcto?_<br>Si falla: suplantación.
- **4 · Auditar** — _¿Qué queda?_<br>Si falla: registros que filtran.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Separar roles | Rol de lectura sin escritura | [Validacion.md#v01](Validacion.md#v01) |
|  | Rol de escritura sin cambios de esquema | [Validacion.md#v05](Validacion.md#v05) |
|  | Rol de lectura limitado a sus tablas | [Validacion.md#v06](Validacion.md#v06) |
|  | Credencial propia por servicio y rol | [Validacion.md#v07](Validacion.md#v07) |
|  | Cambios de esquema aprobados | [Validacion.md#v08](Validacion.md#v08) |
| 2 · Parametrizar | Consultas parametrizadas | [Validacion.md#v03](Validacion.md#v03) |
|  | Identificadores dinámicos por lista permitida | [Validacion.md#v09](Validacion.md#v09) |
| 3 · Conectar con confianza | Verificación TLS del servidor obligatoria | [Validacion.md#v02](Validacion.md#v02) |
| 4 · Auditar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
|  | Campos del evento de consulta | [Validacion.md#v11](Validacion.md#v11) |
|  | Respuesta mínima al origen | [Validacion.md#v10](Validacion.md#v10) |

**Riesgos cubiertos:** [Un rol de lectura escribe datos](Validacion.md#v01) · [Inyección por consultas concatenadas](Validacion.md#v03) · [Un impostor se hace pasar por el servidor de base](Validacion.md#v02) · [La auditoría guarda datos sensibles](Validacion.md#v04) · [El rol de escritura puede cambiar el esquema](Validacion.md#v05) · [El rol de lectura lee tablas ajenas a su función](Validacion.md#v06) · [Una credencial compartida entre servicios](Validacion.md#v07) · [Una migración sin aprobar cambia la estructura](Validacion.md#v08) · [Un identificador elegido por el usuario altera la consulta](Validacion.md#v09) · [La respuesta revela por qué falló la validación](Validacion.md#v10) · [No se puede demostrar qué decisión se tomó](Validacion.md#v11)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; las hojas de OWASP con su texto):** [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-23](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Un rol de lectura escribe datos | Rol de lectura sin escritura | Rol de lectura sin escritura | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Inyección por consultas concatenadas | Consultas parametrizadas | Consultas parametrizadas | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F01 | I · Divulgación de información | El rol de lectura lee tablas o columnas ajenas a su función | Permisos de lectura solo sobre las tablas o vistas que la función necesita | Rol de lectura limitado a sus tablas | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Un nombre de columna o un orden elegido por el usuario altera la estructura de la consulta | Los identificadores dinámicos se eligen de una lista permitida de valores fijos | Identificadores dinámicos por lista permitida | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F05 | S · Suplantación | La credencial del rol está en el código o la comparte otro servicio, y quien la obtiene se conecta como ese servicio | Una credencial por servicio y rol, guardada fuera del código | Credencial propia por servicio y rol | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | El rol de escritura puede cambiar el esquema o los permisos de la base | Rol de escritura sin permisos de esquema | Rol de escritura sin cambios de esquema | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F02 | S · Suplantación | Un impostor se hace pasar por el servidor de base | Verificar el certificado del servidor | Verificación TLS del servidor obligatoria | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F06 | T · Manipulación | Una migración sin aprobar cambia la estructura o los permisos de la base | Cambios de esquema solo por el rol de administración y con aprobación | Cambios de esquema aprobados | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F06 | E · Elevación de privilegios | La aplicación se conecta con la credencial de administración y ejecuta cambios de esquema | Una credencial de administración distinta de las de lectura y escritura, que el rol de administración presenta solo desde el servicio de migraciones; dónde se guarda y quién puede leerla queda como práctica manual | Credencial propia por servicio y rol | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al origen | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión, con la operación, el rol de base y la referencia de la consulta | Campos del evento de consulta | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales, tokens o valores sensibles | Excluir credenciales, tokens y valores sensibles | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Etiquetas STRIDE.** En F01 el rol de lectura que escribe y, en F07, el rol de escritura que cambia el esquema son elevación de privilegios; la inyección y el identificador elegido por el usuario son manipulación de la consulta; el rol de lectura que lee tablas ajenas es divulgación. La de F05 es suplantación: quien obtiene la credencial se conecta como ese servicio. En F02 el servidor falso es suplantación. En F06 la migración sin aprobar es manipulación y la aplicación con la credencial de administración es elevación de privilegios. La de F03 es divulgación (el mensaje de la base), la de F04 sobre la decisión es repudio y la del registro con credenciales, tokens o valores sensibles es divulgación.

**Filas reasignadas y nuevas.** La fila de F03 citaba «Datos excluidos del registro» (V04) para una respuesta con detalle: ahora cita «Respuesta mínima al origen» (V10). La de F04 sobre la decisión citaba lo mismo para la falta de evidencia: ahora cita «Campos del evento de consulta» (V11). Se conservan las de F01 sobre el rol de lectura (V01) y la inyección (V03), la de F02 sobre el servidor falso (V02) y la de F04 sobre el registro con datos sensibles (V04). La fila de F02 sobre la auditoría con datos sensibles se quitó porque duplicaba la de F04 con el mismo parámetro y el mismo caso, y el registro se escribe en F04. Son nuevas las demás filas y el flujo F07 con el nodo «Rol de escritura».

### Flujos sin análisis STRIDE

Ninguno: todos los flujos cruzan un límite de confianza o tocan identidad, secretos, claves o datos sensibles, y tienen filas STRIDE (ADR-003 y ADR-010).

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Servicio de lectura → Control de roles SQL | Conexión TLS autenticada y sentencia preparada | db_role, operation, tenant_id, resource_id | 🔒 interno | La base valida rol y esquema; la aplicación valida tenant y objeto antes de consultar (patrón de autorización, dominio 04) y los identificadores dinámicos salen de una lista permitida. |
| F05 | Control de roles SQL → Rol de lectura | Autenticación de base | usuario, rol, credencial | 🔒 confidencial | El rol no puede alterar datos ni esquema; su credencial es propia del servicio y no está en el código. |
| F07 | Control de roles SQL → Rol de escritura | Autenticación de base | usuario, rol, credencial | 🔒 confidencial | El rol escribe solo en sus tablas y no puede cambiar el esquema ni los permisos. |
| F02 | Control de roles SQL → Base de datos | Resultado y auditoría | query_ref, row_count, decision, session_ref | 🔒 confidencial | La aplicación filtra la respuesta; la auditoría excluye datos sensibles innecesarios. |
| F06 | Rol de administración → Base de datos | Cambio de esquema | migración, aprobación | 🔒 interno | Solo el rol de administración, con la aprobación de una persona distinta de quien escribió la migración. |
| F03 | Control de roles SQL → Servicio de lectura | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Control de roles SQL → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, operation, db_role, query_ref | 🔒 interno | El registro valida identidad, integridad y minimización; guarda una referencia de la consulta y no sus valores. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"db_role": "read", "operation": "select", "tenant_id": "t-01", "resource_id": "r-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Rol de lectura sin escritura | `denegar` | Control de roles SQL | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el mínimo privilegio, con solo los accesos autorizados que sean necesarios para las tareas asignadas, también a procesos que actúan en nombre de usuarios (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP SQL Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html) · las cuentas que solo necesitan leer reciben solo permiso de lectura sobre las tablas que necesitan; no se asigna acceso de DBA ni de administrador a las cuentas de la aplicación (contrastada con el texto de la hoja, leída el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Verificación TLS del servidor obligatoria | `requerida` | Servicio de lectura | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-8: proteger la confidencialidad y la integridad de la información transmitida; la guía dice que la protección lógica se logra con cifrado (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-23: proteger la autenticidad de las sesiones de comunicación; la guía incluye la protección contra ataques de intermediario (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Database Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Database_Security_Cheat_Sheet.html) · configurar la base para aceptar solo conexiones cifradas, instalar un certificado digital de confianza en el servidor, y que la aplicación cliente conecte con TLS 1.2 o superior y verifique que el certificado sea correcto (contrastada con el texto de la hoja, leída el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Consultas parametrizadas | `siempre` | Servicio de lectura | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-10: comprobar la validez de las entradas; la guía advierte que las entradas de un atacante pueden construir mensajes estructurados como consultas. Cobertura parcial: trata de validar entradas y no nombra las sentencias preparadas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP SQL Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html) · la defensa principal es definir la estructura de la consulta por separado de los valores y enlazar los valores mediante la API de la base; concatenar valores no confiables antes de preparar la consulta anula la protección (contrastada con el texto de la hoja, leída el 2026-12-26); [OWASP Query Parameterization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Query_Parameterization_Cheat_Sheet.html) · la parametrización debe hacerse en el servidor: muchas bibliotecas del lado del cliente arman la consulta por concatenación y envían SQL en bruto (contrastada con el texto de la hoja, leída el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales, tokens y valores sensibles` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría: qué ocurrió, cuándo, dónde, fuente, resultado e identidad asociada; la guía pide considerar que el registro puede revelar información de personas. Cobertura parcial: dice qué contiene un registro y no qué excluir (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · los tokens de acceso, los valores de identificación de sesión, las contraseñas y los datos personales sensibles no se registran directamente: se eliminan, enmascaran, sanean, resumen o cifran (contrastada con el texto de la hoja, leída el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Rol de escritura sin cambios de esquema | `sin DDL` | Control de roles SQL | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el mínimo privilegio; la guía pide considerar crear roles y cuentas adicionales para lograrlo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP SQL Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html) · rara vez, o nunca, se concede a las cuentas de la base acceso de creación o de borrado; no se asigna acceso de DBA ni de administrador a las cuentas de la aplicación (contrastada con el texto de la hoja, leída el 2026-12-26); [OWASP Database Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Database_Security_Cheat_Sheet.html) · no se concede a la cuenta de la aplicación derecho administrativo sobre la instancia, y la cuenta no debería ser la propietaria de la base porque eso puede llevar a escalada de privilegios; la mayoría de las aplicaciones solo necesita SELECT, UPDATE y DELETE (contrastada con el texto de la hoja, leída el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Rol de lectura limitado a sus tablas | `solo las tablas o vistas necesarias` | Control de roles SQL | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el mínimo privilegio, con solo los accesos autorizados que sean necesarios para las tareas asignadas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP SQL Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html) · si una cuenta solo necesita parte de una tabla, conviene una vista que limite ese acceso y conceder acceso a la vista y no a la tabla subyacente; las vistas permiten limitar la lectura a ciertos campos (contrastada con el texto de la hoja, leída el 2026-12-26); [OWASP Database Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Database_Security_Cheat_Sheet.html) · las aplicaciones de seguridad crítica aplican permisos más granulares: por tabla, por columna, por fila y mediante vistas restringidas, con acceso bloqueado a las tablas subyacentes (contrastada con el texto de la hoja, leída el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Credencial propia por servicio y rol | `una por servicio y rol, fuera del código` | Control de roles SQL | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5: gestionar los autenticadores: verificar la identidad de quien recibe el autenticador, cambiar los de fábrica antes del primer uso, protegerlos de la divulgación y revocarlos; la guía dice no compartir autenticadores con otros. El refuerzo IA-5(7) pide que no haya autenticadores estáticos sin cifrar embebidos en aplicaciones ni en almacenamiento estático (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Database Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Database_Security_Cheat_Sheet.html) · las cuentas de la base deberían tener contraseñas fuertes y únicas, ser usadas por una sola aplicación o servicio y tener los permisos mínimos; las credenciales no se guardan nunca en el código fuente sino en un archivo de configuración fuera de la raíz web, con permisos de lectura solo para quien lo necesita y fuera de los repositorios (contrastada con el texto de la hoja, leída el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Cambios de esquema aprobados | `rol de administración con aprobación` | Control de roles SQL | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: revisar los cambios propuestos a la configuración controlada y aprobarlos o rechazarlos con consideración explícita del impacto en seguridad y privacidad; la guía incluye los cambios a los ajustes de configuración. Cobertura parcial: no trata de esquemas de base de datos ni de quién aprueba (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-5: definir, documentar, aprobar y hacer cumplir las restricciones de acceso lógico y físico asociadas a los cambios al sistema; la guía dice que solo personas calificadas y autorizadas inician cambios. Cobertura parcial: no menciona bases de datos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Identificadores dinámicos por lista permitida | `lista permitida` | Servicio de lectura | [OWASP SQL Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html) · los marcadores de parámetro representan valores y no nombres de tablas, columnas ni palabras como ASC y DESC; cuando el usuario elige entre estructuras, su elección se asigna a un conjunto pequeño de valores fijos de la aplicación y se rechaza cualquier otro; escapar entradas a mano es propenso a errores y se desaconseja (contrastada con el texto de la hoja, leída el 2026-12-26); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-10: comprobar la validez de las entradas, incluidos los valores aceptables. Cobertura parcial: no menciona identificadores de consultas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Respuesta mínima al origen | `solo el código de motivo` | Servicio de lectura | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para corregir sin revelar información explotable, y mostrarlos solo a quien defina la organización. Cobertura parcial: trata de errores de sistemas y no de respuestas de un servicio de consultas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Campos del evento de consulta | `nueve campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: el registro establece qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados. Cobertura parcial: no fija nueve campos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría con el contenido definido en AU-3 para los tipos de evento definidos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-26; la página de csrc.nist.gov de SP 800-53 no se leyó. De OWASP se leyeron las hojas Database Security, SQL Injection Prevention, Query Parameterization y Logging en cheatsheetseries.owasp.org (host registrado). No se leyeron la documentación de ninguna base de datos concreta ni los benchmarks de CIS, ni ASVS de forma directa: las referencias a ASVS que traen las hojas de OWASP no se contrastaron. Se leyeron las tarjetas locales de OSA SP-008, SP-012 y SP-026, sin un patrón equivalente. Las citas dicen qué texto se leyó y qué no cubre.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Rol de lectura sin escritura | AC-6 y AC-3 piden mínimo privilegio y hacer cumplir autorizaciones; OWASP pide que las cuentas que solo leen reciban solo permiso de lectura y que las de la aplicación no sean de administración. **Parcial:** ninguna fuente nombra «rol de lectura sin escritura»; es la forma del patrón |
| Verificación TLS del servidor obligatoria | SC-8 y SC-23 piden proteger la transmisión y la autenticidad de la sesión; la hoja de seguridad de bases de datos de OWASP pide que el cliente use TLS 1.2 o superior y verifique el certificado. **Parcial:** NIST no nombra el protocolo ni la verificación del nombre |
| Consultas parametrizadas | OWASP las pone como defensa principal contra la inyección y pide hacerlas en el servidor; SI-10 trata de validar entradas. **Parcial:** SI-10 no nombra las sentencias preparadas. La hoja aclara que enlazar un valor no decide si quien llama puede acceder al objeto; eso es del patrón de autorización (dominio 04) |
| Datos excluidos del registro | **Parcial.** La hoja de registros de OWASP nombra los tokens de acceso, los identificadores de sesión, las contraseñas y los datos personales sensibles; AU-3 dice qué debe contener un registro y no qué excluir. Depende de una fuente cuyo uso es una decisión abierta (ADR-009) |
| Rol de escritura sin cambios de esquema | AC-6 pide mínimo privilegio; OWASP pide no dar a las cuentas de la aplicación derechos de administrador ni, casi nunca, acceso de creación o de borrado, y señala que la mayoría de las aplicaciones solo necesita SELECT, UPDATE y DELETE. **Parcial:** NIST no habla de DDL |
| Rol de lectura limitado a sus tablas | AC-6 pide mínimo privilegio y OWASP propone permisos por tabla, columna y fila y vistas que limiten la lectura. **Parcial:** qué tablas necesita cada función lo decide el dueño |
| Credencial propia por servicio y rol | IA-5 pide proteger y no compartir los autenticadores, y su refuerzo (7) que no haya autenticadores estáticos sin cifrar embebidos en aplicaciones; OWASP pide una cuenta por aplicación o servicio y credenciales fuera del código. **Parcial:** que haya una credencial por servicio y rol, y que la de administración sea solo del servicio de migraciones, es la forma del patrón. Depende en parte de una fuente cuyo uso es una decisión abierta (ADR-009) |
| Cambios de esquema aprobados | **Hipótesis.** CM-3 pide revisar y aprobar los cambios de configuración y CM-5 restringir quién los inicia; ninguna trata de esquemas de bases de datos ni dice que apruebe una persona distinta de quien lo escribió. Es una regla del patrón |
| Identificadores dinámicos por lista permitida | **Parcial.** OWASP dice que los marcadores de parámetro no sirven para nombres de columnas ni órdenes, y que se asignen a valores fijos de la aplicación; SI-10 trata de validar valores aceptables. Depende de una fuente cuyo uso es una decisión abierta (ADR-009) |
| Respuesta mínima al origen | **Hipótesis.** SI-11 pide mensajes de error sin información explotable; no trata de errores de una base de datos |
| Campos del evento de consulta | **Hipótesis (valor).** AU-3 y AU-12 dicen qué debe contener un registro y que se genere; los nueve campos y la referencia de la consulta sin valores son criterio del patrón |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Rol de lectura sin escritura | `denegar` | el rol de lectura no tiene permisos de escritura ni de esquema | Un fallo de lectura se convierte en modificación de datos. | Más roles que gestionar. | V01 |
| Verificación TLS del servidor obligatoria | `requerida` | la aplicación valida el certificado y el nombre del servidor de base | Un impostor recibe credenciales y datos. | Entornos con certificados propios requieren una raíz de laboratorio. | V02 |
| Consultas parametrizadas | `siempre` | toda consulta usa sentencias preparadas; nada se concatena | Una inyección expone datos. | Consultas dinámicas requieren listas permitidas. | V03 |
| Datos excluidos del registro | `credenciales, tokens y valores sensibles` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens, valores de las consultas ni contenido sensible | El registro se convierte en otra fuente de secretos y de datos de clientes. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Rol de escritura sin cambios de esquema | `sin DDL` | el rol de escritura puede insertar, actualizar y borrar en sus tablas, y no puede crear, alterar ni borrar objetos ni cambiar permisos | Una inyección en una escritura cambia la estructura o los permisos de la base. | Los despliegues que cambian el esquema necesitan un camino aparte de migración. | V05 |
| Rol de lectura limitado a sus tablas | `solo las tablas o vistas necesarias` | el rol de lectura solo puede leer las tablas o vistas que su función necesita | Una cuenta comprometida lee todo lo que la base guarda. | Permisos por tabla o vista aumentan el mantenimiento de cada cambio de esquema. | V06 |
| Credencial propia por servicio y rol | `una por servicio y rol, fuera del código` | cada servicio usa su propia credencial para cada rol, y la credencial de administración, distinta de las de lectura y escritura, la presenta solo el servicio de migraciones; dónde se guarda y quién puede leerla queda como práctica manual | Una credencial compartida permite que un servicio comprometido use los roles de otro. | Más credenciales que guardar y rotar. | V07 |
| Cambios de esquema aprobados | `rol de administración con aprobación` | un cambio de esquema lo ejecuta el rol de administración y lo aprueba una persona distinta de quien lo escribió | Un cambio sin revisión altera estructura o permisos sin que nadie lo vea. | La aprobación demora los despliegues y exige tener quien apruebe. | V08 |
| Identificadores dinámicos por lista permitida | `lista permitida` | los nombres de columna, de tabla y el orden que elige el usuario se toman de una lista permitida de valores fijos | Un identificador elegido por el usuario cambia la estructura de la consulta. | Una lista permitida exige actualizarla con cada columna nueva. | V09 |
| Respuesta mínima al origen | `solo el código de motivo` | el origen recibe el identificador, la decisión y un código de motivo; el detalle (mensajes de la base, esquema) queda solo en el registro | Un mensaje de error de la base revela tablas, columnas y la estructura de la consulta. | Un mensaje demasiado genérico dificulta corregir una llamada; se compensa con un código de motivo documentado. | V10 |
| Campos del evento de consulta | `nueve campos` | cada decisión deja un evento con marca de tiempo, correlación, sujeto, decisión, motivo, versión de política, operación, rol de base y referencia de la consulta (no los valores) | Sin esos campos no se puede reconstruir qué rol hizo qué consulta ni por qué se rechazó. | Más campos exigen más cuidado para no registrar valores de clientes. | V11 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Control de roles SQL | [Parámetros del componente](config.yaml) | [Rol de lectura sin escritura](Validacion.md#v01)<br>[Rol de escritura sin cambios de esquema](Validacion.md#v05)<br>[Rol de lectura limitado a sus tablas](Validacion.md#v06)<br>[Credencial propia por servicio y rol](Validacion.md#v07)<br>[Cambios de esquema aprobados](Validacion.md#v08) |
| Servicio de lectura | [Parámetros del componente](config.yaml) | [Verificación TLS del servidor obligatoria](Validacion.md#v02)<br>[Consultas parametrizadas](Validacion.md#v03)<br>[Identificadores dinámicos por lista permitida](Validacion.md#v09)<br>[Respuesta mínima al origen](Validacion.md#v10) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del evento de consulta](Validacion.md#v11) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_roles_sql_simulado.py`](pruebas/test_roles_sql_simulado.py) | Criterio de V01 a V11 contra un servicio simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`) que consulta una base SQLite en memoria, con permisos por rol aplicados con el autorizador de SQLite, y contra variantes defectuosas de `config.yaml`. Los datos y las credenciales son sintéticos y efímeros, generados al ejecutar y nunca guardados; no hay base de datos, controlador ni red reales. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1 y SQLite en memoria
```

## Operación y escenarios de fallo

- Rol con permisos de más descubierto: reducir y revisar su uso; la actividad queda en el registro.
- Certificado del servidor vencido: la conexión falla; no se desactiva la verificación.
- Consulta dinámica necesaria: lista permitida de identificadores, que se actualiza con cada columna nueva.
- Credencial de un servicio comprometida: se revoca y se rota esa credencial; las de los demás servicios y roles no cambian.
- Migración rechazada o sin aprobador: el despliegue espera; no se usa la credencial de administración desde la aplicación.
- Base no disponible: el servicio falla cerrado y devuelve el código de motivo; no cambia a otra cuenta con más permisos.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y las hojas de OWASP con su texto. OSA se leyó en tarjetas locales y no tiene un patrón equivalente. OWASP API Security no aplica a este patrón, que no es una API.
- **Uso del OWASP Cheat Sheet Series como fuente:** decisión abierta del programa ([ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md)). Lo usan, como apoyo principal, «Datos excluidos del registro», «Identificadores dinámicos por lista permitida» y, en parte, «Credencial propia por servicio y rol»; sin su aprobación quedan apoyados solo en AU-3, SI-10 e IA-5, que cubren el objetivo de forma parcial (AU-3 no dice qué excluir, SI-10 no nombra identificadores e IA-5 no dice que haya una credencial por servicio y rol). Los demás parámetros combinan una fuente NIST sustantiva con la hoja y no dependen de ella para el valor.
- **Valores:** los de `config.yaml` son hipótesis de laboratorio. Los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real. El simulador usa SQLite en memoria con su autorizador de permisos, que es una base real pero no la del entorno: comprueba que `config.yaml` active las reglas del patrón, no que una base de producción las cumpla. V07 depende de que el simulador ligue cada credencial a su servicio y su rol; una credencial de base real es portadora, así que la prueba no cubre una credencial robada, y dónde se guarda la de administración y quién puede leerla queda manual. La verificación del certificado se modela con la comparación de dos nombres y no ejecuta TLS.
- **Dependencia con el dominio 07:** el patrón «Validación en servidor y consultas parametrizadas» trata la validación del esquema de entrada, las consultas parametrizadas desde la aplicación y el rol de base de datos mínimo. Este patrón tiene la parte de la base: roles por función, credenciales y cambios de esquema. Los dos coinciden en «consultas parametrizadas» y en el rol mínimo; no se editó ninguno de los dos y queda por decidir si se unifican.
- **Dependencia con el dominio 04:** el patrón «Autorización por objeto y tenant» trata el filtro por tenant en el repositorio y el rol del repositorio sin omisión del filtro. Enlazar un valor no decide si quien llama puede acceder al objeto (OWASP); eso no lo resuelve este patrón. Solo se registra; no se editó el patrón del dominio 04.
- **Permisos reales:** los permisos por columna, por fila y por vista, los privilegios heredados y los dueños de los objetos dependen de cada base y quedan manuales.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Inventariar las cuentas de base de datos de cada servicio y sus permisos.
2. Crear un rol por función (lectura, escritura, administración) y una credencial por servicio y rol, fuera del código.
3. Limitar el rol de lectura a las tablas o vistas que necesita y quitar el DDL al rol de escritura.
4. Pasar todas las consultas a sentencias preparadas y los identificadores dinámicos a una lista permitida.
5. Exigir TLS con verificación del certificado y del nombre del servidor.
6. Definir quién aprueba los cambios de esquema y registrar cada decisión sin valores.
7. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-6, AC-3, SC-8, SC-23, SI-10, IA-5 (con el refuerzo IA-5(7)), CM-3, CM-5, AU-3, AU-12 y SI-11. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-26; la página de csrc.nist.gov no se leyó.
- [OWASP Database Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Database_Security_Cheat_Sheet.html), [OWASP SQL Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html), [OWASP Query Parameterization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Query_Parameterization_Cheat_Sheet.html) y [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): se leyeron los textos completos el 2026-12-26 (host registrado). Las referencias a ASVS que traen las hojas no se contrastaron.
- [OSA SP-008 Public Web Server Pattern](../../../../osa/patterns/sp-008.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-008/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)), [OSA SP-012 Secure Software Development Lifecycle](../../../../osa/patterns/sp-012.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-012/), misma licencia) y [OSA SP-026 PCI Full Environment](../../../../osa/patterns/sp-026.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-026/), misma licencia): se leyeron las tarjetas locales. No hay un patrón de OSA equivalente a este. SP-008 trae T-WS-001 (inyección SQL y de comandos; AC-03, SA-08, SA-10, RA-05), SP-012 trae T-SDLC-001 (inyección en producción; SI-10, SA-11, SA-08, AT-03) y T-SDLC-003 (credenciales en el código; IA-05, SA-11, SA-15, CM-04), que coinciden con las amenazas de F01 y F05; SP-026 trae T-PC-001 (robo de datos en reposo por compromiso de la base; SC-13, SC-12, AC-06, MP-06). Estas tarjetas no traen SC-23, CM-3 ni CM-5 asociados a una amenaza de bases de datos.
- Los demás valores (los nueve campos del evento) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
