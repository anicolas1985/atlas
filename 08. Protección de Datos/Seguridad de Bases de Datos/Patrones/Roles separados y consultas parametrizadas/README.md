# Roles separados y consultas parametrizadas

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. La aplicación usa roles de base de datos con permisos mínimos y separados por función, consultas parametrizadas y una conexión cifrada y verificada.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Roles separados de lectura y escritura, consultas parametrizadas, TLS verificado y auditoría sin datos sensibles |
| Fuera de alcance | Cifrado en reposo y respaldos |

## Aplicabilidad

**Úsalo cuando:** una aplicación usa una sola cuenta con permisos amplios y arma consultas con texto del usuario.

**No lo uses (o adáptalo) cuando:** la base es de solo lectura pública sin datos sensibles.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** El servicio de reportes usa la misma cuenta que el de escritura y puede modificar cualquier tabla. Una falla en una consulta permite ejecutar un `UPDATE` que nadie esperaba: un lector se convierte en escritor. La conexión además no verifica el certificado del servidor.

**La idea.** Cada función tiene su rol: el de lectura no puede escribir. La aplicación valida tenant y objeto antes de consultar y usa sentencias preparadas. La conexión usa TLS con verificación del servidor, y la auditoría registra lo necesario sin datos sensibles.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El servicio se conecta con su rol**

El servicio de lectura usa una cuenta de solo lectura; nunca la de administración.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SRV["Servicio de lectura<br/>&nbsp;"]
  A["👤 Servicio de lectura<br/>consulta"]
 end
 subgraph ROL["Control de roles SQL<br/>&nbsp;"]
  B["🛡️ Control de roles SQL<br/>rol, esquema, parámetros"]
  RLE{{"👁️ Rol de lectura<br/>solo SELECT"}}
 end
 A -->|"F01 · conexión y consulta"| B
 B -->|"F05 · autenticar con el rol de lectura 🔒"| RLE
 B -->|"F03 · resultado"| A
 style SRV fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style ROL fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Servicio de lectura → Control de roles SQL | Conexión TLS autenticada y sentencia preparada | db_role, operation, tenant_id, resource_id | 🔒 interno | La base valida rol y esquema; la aplicación valida tenant y objeto antes de consultar. |
| F05 | Control de roles SQL → Rol de lectura | Autenticación de base | usuario, rol | 🔒 confidencial | El rol no puede alterar datos ni esquema |
| F03 | Control de roles SQL → Servicio de lectura | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Cada consulta va parametrizada**

La base ejecuta plantillas con parámetros y no acepta SQL construido por concatenación.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ROL["Control de roles SQL<br/>&nbsp;"]
  B["🛡️ Control de roles SQL<br/>rol, esquema, parámetros"]
 end
 subgraph BAS["Base de datos<br/>&nbsp;"]
  C[("⚙️ Base de datos<br/>limita lo que ve")]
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

Los cambios de esquema los hace otro rol, con otro ciclo de aprobación.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ROL["Control de roles SQL<br/>&nbsp;"]
  B["🛡️ Control de roles SQL<br/>rol, esquema, parámetros"]
  RDM(["🧑‍🔧 Rol de administración<br/>DDL"])
 end
 subgraph BAS["Base de datos<br/>&nbsp;"]
  C[("⚙️ Base de datos<br/>limita lo que ve")]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 RDM -->|"F06 · cambios de esquema (DDL)"| C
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
| F06 | Rol de administración → Base de datos | Cambio de esquema | migración, aprobación | 🔒 interno | Solo el rol de administración con aprobación |
| F04 | Control de roles SQL → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟩 Aplicación · 🟦 Identidad · 🟪 Datos · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Servicio de lectura<br/>consulta
 participant n_B as 🛡️ Control de roles SQL<br/>rol, esquema, parámetros
 participant n_RLE as 👁️ Rol de lectura<br/>solo SELECT
 actor n_RDM as 🧑‍🔧 Rol de administración<br/>DDL
 participant n_C as ⚙️ Base de datos<br/>limita lo que ve
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_RLE: 1. El servicio se conecta con su rol
 n_A->>n_B: F01 · conexión y consulta
 n_B->>n_RLE: F05 · autenticar con el rol de lectura 🔒
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_C: 2. Cada consulta va parametrizada
 n_B->>n_C: F02 · resultado y auditoría 🔒
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. La administración queda aparte
 n_RDM->>n_C: F06 · cambios de esquema (DDL)
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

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
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Parametrizar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Consultas parametrizadas"]:::ctl
  sp2 ~~~ c2_1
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
  sp4 ~~~ c4_1
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/Validacion.md#v04" "Abrir en el repositorio" _blank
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
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SC-8"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · SC-23"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · SI-10"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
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
| 2 · Parametrizar | Consultas parametrizadas | [Validacion.md#v03](Validacion.md#v03) |
| 3 · Conectar con confianza | Verificación TLS del servidor obligatoria | [Validacion.md#v02](Validacion.md#v02) |
| 4 · Auditar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Un rol de lectura escribe datos](Validacion.md#v01) · [Inyección por consultas concatenadas](Validacion.md#v03) · [Un impostor se hace pasar por el servidor de base](Validacion.md#v02) · [La auditoría guarda datos sensibles](Validacion.md#v04)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-23](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-10](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Un rol de lectura escribe datos | Rol de lectura sin escritura | Rol de lectura sin escritura | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | T · Manipulación | Inyección por consultas concatenadas | Consultas parametrizadas | Consultas parametrizadas | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | S · Suplantación | Un impostor se hace pasar por el servidor de base | Verificar el certificado del servidor | Verificación TLS del servidor obligatoria | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | I · Divulgación de información | La auditoría guarda datos sensibles | Excluir datos sensibles de la auditoría | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Servicio de lectura → Control de roles SQL | Conexión TLS autenticada y sentencia preparada | db_role, operation, tenant_id, resource_id | 🔒 interno | La base valida rol y esquema; la aplicación valida tenant y objeto antes de consultar. |
| F05 | Control de roles SQL → Rol de lectura | Autenticación de base | usuario, rol | 🔒 confidencial | El rol no puede alterar datos ni esquema |
| F02 | Control de roles SQL → Base de datos | Resultado y auditoría | query_ref, row_count, decision, session_ref | 🔒 confidencial | La aplicación filtra la respuesta; la auditoría excluye datos sensibles innecesarios. |
| F06 | Rol de administración → Base de datos | Cambio de esquema | migración, aprobación | 🔒 interno | Solo el rol de administración con aprobación |
| F03 | Control de roles SQL → Servicio de lectura | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Control de roles SQL → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"db_role": "app_reader", "operation": "SELECT", "tenant_id": "T-A", "decision": "allow", "row_count": 1}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Rol de lectura sin escritura | `denegar` | Control de roles SQL | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: Least Privilege; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: Access Enforcement | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Verificación TLS del servidor obligatoria | `requerida` | Servicio de lectura | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-8: Transmission Confidentiality and Integrity; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-23: Session Authenticity | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Consultas parametrizadas | `siempre` | Servicio de lectura | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-10: Information Input Validation | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Rol de lectura sin escritura | `denegar` | el rol de lectura no tiene permisos de escritura ni de esquema | Un fallo de lectura se convierte en modificación de datos. | Más roles que gestionar. | V01 |
| Verificación TLS del servidor obligatoria | `requerida` | la aplicación valida el certificado y el nombre del servidor de base | Un impostor recibe credenciales y datos. | Entornos con certificados propios requieren una raíz de laboratorio. | V02 |
| Consultas parametrizadas | `siempre` | toda consulta usa sentencias preparadas; nada se concatena | Una inyección expone datos. | Consultas dinámicas requieren listas permitidas. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Control de roles SQL | [Parámetros del componente](config.yaml) | [Rol de lectura sin escritura](Validacion.md#v01) |
| Servicio de lectura | [Parámetros del componente](config.yaml) | [Verificación TLS del servidor obligatoria](Validacion.md#v02)<br>[Consultas parametrizadas](Validacion.md#v03) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado: pasa; se comprobó que falla si se relaja un valor. |


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Rol con permisos de más descubierto: reducir y revisar su uso.
- Certificado del servidor vencido: la conexión falla; no se desactiva la verificación.
- Consulta dinámica necesaria: lista permitida de identificadores.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Crear roles por función.
2. Reemplazar consultas concatenadas.
3. Activar la verificación TLS.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-6: Least Privilege. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-3: Access Enforcement. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-8: Transmission Confidentiality and Integrity. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-23: Session Authenticity. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-10: Information Input Validation. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
