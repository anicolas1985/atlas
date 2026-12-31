# Dynamic Secrets

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución contra entornos reales. Un servicio obtiene una credencial de base de datos temporal, de mínimo privilegio, que se revoca al terminar su lease; no existe una credencial persistente que robar.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-22, citas de NIST SP 800-53 (catálogo OSCAL 5.2.0), RFC 8725 y las hojas de Secrets Management y de Logging de OWASP leídas contra su texto por un agente (ola 2, tanda 2); sin revisión humana ni revisión independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Emisión bajo demanda tras autenticar la identidad de la carga de trabajo, lease acotado, permisos mínimos y revocación al expirar |
| Fuera de alcance | Rotación de secretos estáticos y gestión de claves criptográficas |

## Aplicabilidad

**Úsalo cuando:** una aplicación se conecta a una base de datos con una contraseña fija compartida que nadie rota y que permanece válida aunque la aplicación termine.

**No lo uses (o adáptalo) cuando:** el destino soporta identidad directa de carga de trabajo, que es preferible a emitir credenciales.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Una contraseña de base de datos se guardó en la configuración de una aplicación y se copió a otros entornos. Un desarrollador la compartió en un chat. Cuando se filtró, nadie sabía cuántas copias existían, y rotarla implicaba detener todos los servicios.

**La idea.** La aplicación prueba su identidad ante el proveedor de identidad y presenta ese token al gestor de secretos. El gestor valida emisor, audiencia y vigencia, crea una credencial en la base con el rol mínimo y la entrega con un lease. Al vencer, la revoca y verifica que no queden sesiones abiertas.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. La aplicación prueba su identidad**

La carga de trabajo obtiene un token firmado y lo presenta al gestor de secretos.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph APZ["Aplicación (workload)<br/>&nbsp;"]
  A["👤 Aplicación (workload)<br/>pide una credencial"]
  IDP["🔑 Proveedor de identidad<br/>token de la carga de trabajo"]
 end
 subgraph SEC["Gestor de secretos<br/>&nbsp;"]
  B["🛡️ Gestor de secretos<br/>valida identidad, emite, revoca"]
 end
 IDP -->|"F05 · token firmado de la carga 🔒"| A
 A -->|"F01 · solicitud de credencial 🔒"| B
 style APZ fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style SEC fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Proveedor de identidad → Aplicación (workload) | Emisión de token | sub, aud, exp | 🔒 confidencial | El gestor valida emisor, audiencia y vigencia |
| F01 | Aplicación (workload) → Gestor de secretos | Token firmado de la carga de trabajo | assertion, role, audience, lease_request | 🔒 confidencial | El gestor valida emisor, audiencia, vigencia y rol; no acepta identidades no declaradas. |

**2. El gestor emite una credencial temporal**

Valida emisor, audiencia y rol y crea en la base una credencial de mínimo privilegio con lease.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph APZ["Aplicación (workload)<br/>&nbsp;"]
  A["👤 Aplicación (workload)<br/>pide una credencial"]
 end
 subgraph SEC["Gestor de secretos<br/>&nbsp;"]
  B["🛡️ Gestor de secretos<br/>valida identidad, emite, revoca"]
  POL[/"📜 Rol de base de datos<br/>mínimo privilegio"/]
 end
 subgraph DAT["Base de datos<br/>&nbsp;"]
  C[("⚙️ Base de datos<br/>recibe la credencial temporal")]
 end
 B -->|"F06 · elegir el rol de la aplicación"| POL
 B -->|"F02 · emisión y revocación 🔒"| C
 B -->|"F03 · resultado"| A
 B -->|"F09 · credencial con lease 🔒"| A
 style APZ fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style SEC fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style DAT fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Gestor de secretos → Rol de base de datos | Consulta de rol | rol solicitado, aplicación | 🔒 interno | El rol no puede exceder el mínimo definido |
| F02 | Gestor de secretos → Base de datos | Creación y revocación de credencial en la base | lease_id, db_role, duration, revocation | 🔒 confidencial | El gestor crea la credencial con permisos mínimos, la entrega con lease y la revoca al vencer. |
| F03 | Gestor de secretos → Aplicación (workload) | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F09 | Gestor de secretos → Aplicación (workload) | Entrega de la credencial temporal | username, password, lease_id, duración | 🔒 secreto | El gestor entrega la credencial solo por un canal cifrado y solo a la identidad validada. |

**3. Se usa y se revoca al vencer**

La aplicación se conecta por TLS; al vencer el lease el gestor revoca y cierra sesiones.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph APZ["Aplicación (workload)<br/>&nbsp;"]
  A["👤 Aplicación (workload)<br/>pide una credencial"]
 end
 subgraph SEC["Gestor de secretos<br/>&nbsp;"]
  B["🛡️ Gestor de secretos<br/>valida identidad, emite, revoca"]
  LEA{{"⏱️ Lease y revocación"}}
 end
 subgraph DAT["Base de datos<br/>&nbsp;"]
  C[("⚙️ Base de datos<br/>recibe la credencial temporal")]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F07 · registrar lease"| LEA
 LEA -->|"F08 · revocar al vencer"| C
 B -.->|"F04 · decisión y correlación"| L
 A -->|"F10 · conexión con la credencial temporal 🔒"| C
 style APZ fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style SEC fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style DAT fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Gestor de secretos → Lease y revocación | Evento programado | lease_id, duración | 🔒 interno | El lease tiene duración máxima |
| F08 | Lease y revocación → Base de datos | Revocación | db_user, sesiones | 🔒 interno | Se cierran las sesiones abiertas |
| F04 | Gestor de secretos → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F10 | Aplicación (workload) → Base de datos | Autenticación en la base de datos | username, password | 🔒 secreto | La base acepta la conexión solo por un canal cifrado, con los permisos del rol y mientras la credencial no esté vencida ni revocada. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟪 Datos · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Aplicación (workload)<br/>pide una credencial
 participant n_IDP as 🔑 Proveedor de identidad<br/>token de la carga de trabajo
 participant n_B as 🛡️ Gestor de secretos<br/>valida identidad, emite, revoca
 participant n_POL as 📜 Rol de base de datos<br/>mínimo privilegio
 participant n_LEA as ⏱️ Lease y revocación
 participant n_C as ⚙️ Base de datos<br/>recibe la credencial temporal
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. La aplicación prueba su identidad
 n_IDP->>n_A: F05 · token firmado de la carga 🔒
 n_A->>n_B: F01 · solicitud de credencial 🔒
 end
 rect rgb(236,253,245)
 Note over n_A,n_C: 2. El gestor emite una credencial temporal
 n_B->>n_POL: F06 · elegir el rol de la aplicación
 n_B->>n_C: F02 · emisión y revocación 🔒
 n_B->>n_A: F03 · resultado
 n_B->>n_A: F09 · credencial con lease 🔒
 end
 rect rgb(255,244,229)
 Note over n_A,n_L: 3. Se usa y se revoca al vencer
 n_B->>n_LEA: F07 · registrar lease
 n_LEA->>n_C: F08 · revocar al vencer
 n_B-->>n_L: F04 · decisión y correlación
 n_A->>n_C: F10 · conexión con la credencial temporal 🔒
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una petición

Una aplicación obtiene un token de su proveedor de identidad y lo presenta al gestor de secretos por un canal cifrado. El gestor valida emisor, audiencia y vigencia, comprueba que el rol pedido sea el de esa aplicación y crea en la base una credencial con los permisos de ese rol y un lease corto. La entrega por un canal cifrado y la base solo acepta conexiones cifradas. Renovar el lease exige volver a presentar una identidad válida. Al vencer, el gestor revoca la credencial en la base, que cierra las sesiones abiertas; si la base no confirma, el gestor alerta y deja la credencial como no revocada. Cada paso queda en el registro sin credenciales. Los controles de cada etapa:

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Identificar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Validación de identidad de la carga"]:::ctl
  c1_2["Respuesta de error genérica"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Limitar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Rol de base de datos de mínimo privilegio"]:::ctl
  c2_2["Canal cifrado en la entrega y la conexión"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Acotar el tiempo"]
  direction TB
  sp3[" "]:::sep
  c3_1["Duración máxima del lease"]:::ctl
  c3_2["Renovación del lease con identidad válida"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Revocar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Revocación al expirar"]:::ctl
  c4_2["Alerta ante revocación fallida"]:::ctl
  c4_3["Campos del evento de decisión"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/Validacion.md#v05" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Una carga de trabajo suplanta a otra"]:::amen
  g1_2["Se solicita un rol con más privilegios"]:::amen
  g1_3["Una credencial vencida sigue válida"]:::amen
  g1_4["La credencial se usa con el lease vencido"]:::amen
  g1_5["La credencial viaja sin cifrar"]:::amen
  g1_6["Lease renovado con identidad vencida"]:::amen
  g1_7["Revocación fallida sin aviso"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7
 end
 subgraph G2["Fundamentos (NIST SP 800-53, OWASP y RFC 8725, cláusulas leídas)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["OWASP · Secrets Management Cheat Sheet"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · IA-9"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_6["IETF RFC 8725 · JWT BCP"]:::fund
  g2_7["OWASP · Logging Cheat Sheet"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Identificar** — _¿Quién pide?_<br>Si falla: suplantación de la carga.
- **2 · Limitar** — _¿Qué permisos tendrá?_<br>Si falla: privilegios excesivos.
- **3 · Acotar el tiempo** — _¿Cuánto dura?_<br>Si falla: credenciales de larga vida.
- **4 · Revocar** — _¿Se cierra al terminar?_<br>Si falla: credenciales vencidas que siguen vivas.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Identificar | Validación de identidad de la carga | [Validacion.md#v01](Validacion.md#v01) |
|  | Respuesta de error genérica | [Validacion.md#v09](Validacion.md#v09) |
| 2 · Limitar | Rol de base de datos de mínimo privilegio | [Validacion.md#v02](Validacion.md#v02) |
|  | Canal cifrado en la entrega y la conexión | [Validacion.md#v06](Validacion.md#v06) |
| 3 · Acotar el tiempo | Duración máxima del lease | [Validacion.md#v03](Validacion.md#v03) |
|  | Renovación del lease con identidad válida | [Validacion.md#v07](Validacion.md#v07) |
| 4 · Revocar | Revocación al expirar | [Validacion.md#v04](Validacion.md#v04) |
|  | Alerta ante revocación fallida | [Validacion.md#v10](Validacion.md#v10) |
|  | Campos del evento de decisión | [Validacion.md#v08](Validacion.md#v08) |
|  | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Una carga de trabajo suplanta a otra](Validacion.md#v01) · [Se solicita un rol con más privilegios](Validacion.md#v02) · [Una credencial vencida sigue válida](Validacion.md#v04) · [La credencial se usa con el lease vencido](Validacion.md#v03) · [La credencial viaja sin cifrar](Validacion.md#v06) · [Lease renovado con identidad vencida](Validacion.md#v07) · [Revocación fallida sin aviso](Validacion.md#v10)

**Fundamentos (NIST SP 800-53, OWASP y RFC 8725, cláusulas leídas):** [OWASP · Secrets Management Cheat Sheet](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [IETF RFC 8725 · JWT BCP](README.md#estándares-y-fundamentos-técnicos) · [OWASP · Logging Cheat Sheet](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | S · Suplantación | Una carga de trabajo suplanta a otra con un token ajeno, emitido para otro destinatario o por otro emisor | Validar emisor, audiencia y vigencia antes de emitir | Validación de identidad de la carga | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Se solicita un rol con más privilegios que el de la aplicación | Rol de mínimo privilegio por aplicación | Rol de base de datos de mínimo privilegio | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Un token vencido o revocado renueva un lease que ya no le corresponde | Renovar el lease solo si la identidad sigue siendo válida | Renovación del lease con identidad válida | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | La credencial creada en la base tiene más permisos que el rol aprobado | El gestor crea la credencial solo con los permisos del rol de la aplicación | Rol de base de datos de mínimo privilegio | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Una credencial vencida sigue válida en la base | Revocación al expirar el lease y cierre de las sesiones abiertas | Revocación al expirar | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F08 | E · Elevación de privilegios | Una sesión abierta con la credencial sigue activa tras la revocación | Revocar la credencial y cerrar las sesiones abiertas al vencer el lease | Revocación al expirar | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F08 | D · Denegación de servicio | La revocación falla y nadie se entera | Alerta ante una revocación que la base no confirma | Alerta ante revocación fallida | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta de error genérica | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó, para quién y por qué | Evento correlacionado por decisión con los campos mínimos | Campos del evento de decisión | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales, tokens y contenido de sesión | Datos excluidos del registro | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F09 | I · Divulgación de información | La credencial se intercepta o se filtra durante la entrega | Entrega solo por un canal cifrado con autenticación del servidor | Canal cifrado en la entrega y la conexión | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F10 | I · Divulgación de información | La credencial viaja en claro en la conexión a la base | La base exige un canal cifrado | Canal cifrado en la entrega y la conexión | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F10 | E · Elevación de privilegios | Con la credencial temporal se ejecuta una operación fuera del rol | Los permisos de la credencial son los del rol de la aplicación | Rol de base de datos de mínimo privilegio | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F10 | E · Elevación de privilegios | Una credencial con el lease vencido se sigue usando para conectar | Lease corto y revocación al vencer | Duración máxima del lease | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F10 | E · Elevación de privilegios | Credenciales vencidas que siguen funcionando. | Revocación al expirar | Revocación al expirar | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) por flujo.** F01 (token de la aplicación al gestor), F09 (entrega de la credencial), F10 (conexión a la base), F02 y F08 (creación y revocación en la base), F03 (resultado a la aplicación) y F04 (eventos al registro) cruzan zonas o llevan identidad o secretos. F05, F06 y F07 quedan declarados en «Flujos sin análisis STRIDE».

**Flujos nuevos.** F09 (entrega de la credencial con lease) y F10 (conexión de la aplicación a la base) se agregaron porque el patrón decía que la aplicación recibía la credencial y se conectaba por TLS, y ningún flujo lo representaba. Corresponden a los flujos de entrega y de autenticación en la base del modelo `.engineering/flows.yaml`, que numera sus flujos con otro criterio.

**Filas que comparten parámetro.** «Rol de base de datos de mínimo privilegio» (V02) respalda tres filas: F01 (pedir un rol ajeno), F02 (credencial creada con más permisos) y F10 (operación fuera del rol); las tres se comprueban en el mismo caso. «Revocación al expirar» (V04) respalda F02 y F08. «Campos del evento de decisión» (V08) respalda F04 R y «Datos excluidos del registro» (V05), F04 I; antes ambas citaban el mismo parámetro, y la fila I de F02 («se filtra en registros o almacenamiento», con el parámetro de la duración del lease) pasó a F09 y F10 con «Canal cifrado en la entrega y la conexión». La fila «credencial vencida sigue válida» de F02 pasó de la categoría D a E: es un acceso que persiste más allá de su autorización, no una denegación de servicio.

### Flujos sin análisis STRIDE

| Flujo | Razón declarada en `arquitectura.json` | Riesgo residual |
|---|---|---|
| F05 · token firmado de la carga | Ambos extremos están en la zona «Aplicación (workload)»; la emisión del token es del proveedor de identidad, fuera de alcance. Su validación se analiza en F01 (V01) | Un token robado se puede presentar mientras sea válido; el patrón no fija su vigencia |
| F06 · elegir el rol de la aplicación | Ambos extremos están en la zona «Gestor de secretos»; no cruza un límite ni lleva secretos. La amenaza de pedir más privilegios se analiza en F01 y F02 (V02) | Quien edita la definición de los roles cambia lo que cada aplicación puede recibir; no hay parámetro ni caso sobre esa edición |
| F07 · registrar lease | Ambos extremos están en la zona «Gestor de secretos»; no cruza un límite ni lleva secretos. Que el lease no se revoque se analiza en F02 y F08 (V04 y V10) | Si el registro de leases pierde su estado (reinicio, falla), una credencial puede quedar sin revocar; el patrón no parametriza su persistencia |

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Proveedor de identidad → Aplicación (workload) | Emisión de token | sub, aud, exp | 🔒 confidencial | El gestor valida emisor, audiencia y vigencia |
| F01 | Aplicación (workload) → Gestor de secretos | Token firmado de la carga de trabajo | assertion, role, audience, lease_request | 🔒 confidencial | El gestor valida emisor, audiencia, vigencia y rol; no acepta identidades no declaradas. |
| F06 | Gestor de secretos → Rol de base de datos | Consulta de rol | rol solicitado, aplicación | 🔒 interno | El rol no puede exceder el mínimo definido |
| F02 | Gestor de secretos → Base de datos | Creación y revocación de credencial en la base | lease_id, db_role, duration, revocation | 🔒 confidencial | El gestor crea la credencial con permisos mínimos, la entrega con lease y la revoca al vencer. |
| F07 | Gestor de secretos → Lease y revocación | Evento programado | lease_id, duración | 🔒 interno | El lease tiene duración máxima |
| F08 | Lease y revocación → Base de datos | Revocación | db_user, sesiones | 🔒 interno | Se cierran las sesiones abiertas |
| F03 | Gestor de secretos → Aplicación (workload) | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Gestor de secretos → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F09 | Gestor de secretos → Aplicación (workload) | Entrega de la credencial temporal | username, password, lease_id, duración | 🔒 secreto | El gestor entrega la credencial solo por un canal cifrado y solo a la identidad validada. |
| F10 | Aplicación (workload) → Base de datos | Autenticación en la base de datos | username, password | 🔒 secreto | La base acepta la conexión solo por un canal cifrado, con los permisos del rol y mientras la credencial no esté vencida ni revocada. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"role": "app-readonly", "lease_id": "lease-01", "lease_seconds": 900, "db_user": "<redacted>", "revoked": true}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Validación de identidad de la carga | `emisor, audiencia y vigencia` | Gestor de secretos | [IETF RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.html) · Sección 3.8: cuando el JWT trae «iss», la aplicación debe validar que las claves usadas pertenecen al emisor y rechazarlo si no; sección 3.9: si el emisor emite para varias aplicaciones, la aplicación debe validar la audiencia y rechazar el JWT cuando falta o no es la suya. Cobertura parcial: el RFC 8725 no trata el vencimiento («exp», RFC 7519) ni el rol (contrastada con el texto del RFC, leído el 2026-12-22); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-9: identificar y autenticar de forma única los servicios antes de establecer comunicaciones. Cobertura parcial: no habla de emisor, audiencia ni vigencia (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Rol de base de datos de mínimo privilegio | `mínimo` | Base de datos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: permitir solo los accesos que los usuarios y procesos necesitan para las tareas asignadas; AC-3: hacer cumplir las autorizaciones aprobadas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · sección 2.3 (control de acceso): aplicar mínimo privilegio con políticas de acceso detalladas, acotadas a los secretos y operaciones que cada carga de trabajo o rol necesita. Cobertura parcial: no habla de roles de base de datos (contrastada con la hoja de Secrets Management de OWASP leída el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Duración máxima del lease | `15 minutos (ejemplo)` | Gestor de secretos | [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · sección 2.4 (secretos dinámicos): configurar duraciones de lease cortas y revocar de forma explícita las credenciales cuando ya no hagan falta; sección 2.7 (expiración): fijar límites de validez y TTL. Cobertura parcial: no da un valor; 15 minutos es hipótesis de laboratorio (contrastada con la hoja de Secrets Management de OWASP leída el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Revocación al expirar | `obligatoria` | Gestor de secretos | [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · sección 2.7 (expiración): un TTL configurado en el gestor solo vence el lease en el gestor; la expiración de la credencial no se hace cumplir salvo que el servicio de destino valide las ventanas de validez o el gestor revoque explícitamente la credencial al vencer el lease; sección 2.7 (revocación): revocar de forma explícita e inmediata los secretos que ya no hacen falta. Cobertura parcial: no habla de cerrar las sesiones abiertas; eso es criterio del patrón (contrastada con la hoja de Secrets Management de OWASP leída el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · sección «Data to exclude»: por lo general no deberían registrarse directamente los tokens de acceso, las cadenas de conexión a bases de datos, las contraseñas de autenticación ni las claves de cifrado y otros secretos primarios, sino eliminarse, enmascararse, aplicarles hash o cifrarse. Cobertura parcial: no nombra el contenido de una sesión de base de datos (contrastada con la hoja de Logging de OWASP leída el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Canal cifrado en la entrega y la conexión | `TLS obligatorio` | Gestor de secretos | [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · secciones 2.7 (distribución) y 2.8: entregar los secretos a las cargas autorizadas por canales criptográficamente seguros con autenticación del servidor, integridad y confidencialidad (como TLS), y no transmitirlos nunca por canales sin cifrar. Cobertura parcial: no nombra la conexión a la base de datos (contrastada con la hoja de Secrets Management de OWASP leída el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Renovación del lease con identidad válida | `identidad vigente` | Gestor de secretos | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Campos del evento de decisión | `identificadores, decisión, motivo y versión de la política` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: el registro debe permitir establecer qué ocurrió, cuándo, dónde, la fuente, el resultado y la identidad asociada. Cobertura parcial: no nombra `correlation_id`, `reason_code` ni la versión de política (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · sección 2.6 (auditoría): los registros deben capturar las solicitudes de acceso a un secreto, sus aprobaciones y rechazos con la identidad solicitante, el secreto y el rol, y las creaciones, rotaciones y revocaciones. Cobertura parcial: no fija campos (contrastada con la hoja de Secrets Management de OWASP leída el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Respuesta de error genérica | `sin detalle de la validación` | Gestor de secretos | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Alerta ante revocación fallida | `alerta inmediata` | Gestor de secretos | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Validación de identidad de la carga | RFC 8725 respalda emisor (3.8) y audiencia (3.9); IA-9 pide autenticar los servicios antes de comunicar. Ninguno trata el vencimiento (`exp`, RFC 7519) ni el rol. Antes se citaba IA-5, que no habla de validar tokens |
| Rol de base de datos de mínimo privilegio | AC-6 y AC-3 lo respaldan en general y la hoja de Secrets Management (2.3) pide mínimo privilegio por carga de trabajo; ninguna habla de roles de base de datos |
| Duración máxima del lease | La hoja de Secrets Management (2.4 y 2.7) pide leases cortos y límites de validez; no da un valor. 15 minutos es hipótesis de laboratorio. Antes se citaba IA-5(1), que trata las contraseñas memorizadas y no los leases |
| Revocación al expirar | La hoja (2.7) dice que un TTL del gestor solo vence el lease en el gestor y que la credencial deja de valer solo si el destino valida sus ventanas o el gestor la revoca al vencer el lease; pide revocar de forma explícita e inmediata. No habla de cerrar sesiones abiertas. Antes se citaban IA-4 y AC-2, que tratan identificadores y cuentas |
| Datos excluidos del registro | La hoja de Logging nombra tokens de acceso, cadenas de conexión a bases de datos, contraseñas y claves; no nombra el contenido de una sesión. Antes se citaba AU-3, que dice qué incluir y no qué excluir. Uso de la hoja sujeto a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md) |
| Canal cifrado en la entrega y la conexión | La hoja de Secrets Management (2.7 y 2.8) pide entregar los secretos por canales cifrados con autenticación del servidor; no nombra la conexión a la base |
| Renovación del lease con identidad válida | **Hipótesis.** Ninguna fuente leída dice cuándo renovar un lease dinámico |
| Campos del evento de decisión | AU-3 pide tipo, cuándo, dónde, fuente, resultado e identidad; la hoja (2.6) pide registrar solicitudes, aprobaciones y rechazos con identidad, secreto y rol, y las revocaciones; ninguna nombra `correlation_id`, `reason_code` ni la versión de política |
| Respuesta de error genérica | **Hipótesis.** Ninguna fuente registrada dice qué mostrar a quien presenta un token |
| Alerta ante revocación fallida | **Hipótesis.** La hoja pide revocar de forma explícita; no dice nada sobre alertar si falla |

Quedan tres hipótesis declaradas: «Renovación del lease con identidad válida», «Respuesta de error genérica» y «Alerta ante revocación fallida». Los demás parámetros tienen una cláusula leída con la cobertura parcial dicha en la cita; el valor de 15 minutos sigue siendo hipótesis de laboratorio.

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Validación de identidad de la carga | `emisor, audiencia y vigencia` | el gestor valida emisor, audiencia, vigencia y rol antes de emitir | Cualquier carga con un token ajeno obtiene credenciales. | Validaciones muy estrictas pueden rechazar cargas legítimas tras un cambio de configuración. | V01 |
| Rol de base de datos de mínimo privilegio | `mínimo` | cada aplicación recibe un rol con solo los permisos que necesita | Una credencial filtrada permite acceso a toda la base. | Roles muy finos aumentan el mantenimiento. | V02 |
| Duración máxima del lease | `15 minutos (ejemplo)` | el lease es corto y se renueva solo si la identidad sigue siendo válida | Una credencial robada sirve durante mucho tiempo. | Leases muy cortos aumentan la carga y las renovaciones; muy largos ofrecen más ventana de uso. | V03 |
| Revocación al expirar | `obligatoria` | al terminar el lease se revoca la credencial y se cierran las sesiones abiertas | Credenciales vencidas que siguen funcionando. | Cerrar sesiones activas puede cortar operaciones en curso; se aceptan por seguridad. | V04 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
| Canal cifrado en la entrega y la conexión | `TLS obligatorio` | el gestor solo entrega la credencial por TLS y la base solo acepta conexiones por TLS | Un intermediario en la red lee la credencial en la entrega o en la conexión. | Gestionar certificados en el gestor y en la base y diagnosticar fallos de TLS. | V06 |
| Renovación del lease con identidad válida | `identidad vigente` | el gestor renueva un lease solo si la carga vuelve a presentar una identidad válida; un token vencido o revocado no renueva | Una carga cuya identidad ya no es válida mantiene su credencial indefinidamente. | Una carga que pierde su identidad un momento pierde también su acceso a la base. | V07 |
| Campos del evento de decisión | `identificadores, decisión, motivo y versión de la política` | cada emisión, renovación, rechazo y revocación lleva timestamp, correlation_id, subject_ref, decision, reason_code y policy_version | No se puede reconstruir qué carga recibió qué credencial ni cuándo se revocó. | Más volumen de registro; se acota con la exclusión de credenciales. | V08 |
| Respuesta de error genérica | `sin detalle de la validación` | la carga recibe un mensaje único de solicitud rechazada; el motivo detallado va al registro | La respuesta le dice a quien prueba tokens ajenos qué comprobación falló (emisor, audiencia, vigencia, rol). | Una carga mal configurada no sabe por qué se rechaza y depende del registro para diagnosticar. | V09 |
| Alerta ante revocación fallida | `alerta inmediata` | si la base no confirma la revocación al vencer el lease, el gestor alerta y deja la credencial como no revocada | Una credencial vencida sigue viva en la base sin que nadie lo sepa. | Alertas por fallos transitorios de la base; se acotan con reintentos que este patrón no fija. | V10 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Gestor de secretos | [Parámetros del componente](config.yaml) | [Validación de identidad de la carga](Validacion.md#v01)<br>[Duración máxima del lease](Validacion.md#v03)<br>[Revocación al expirar](Validacion.md#v04)<br>[Canal cifrado](Validacion.md#v06)<br>[Renovación con identidad válida](Validacion.md#v07)<br>[Error genérico](Validacion.md#v09)<br>[Revocación que falla](Validacion.md#v10) |
| Base de datos | [Parámetros del componente](config.yaml) | [Rol de base de datos de mínimo privilegio](Validacion.md#v02) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v05)<br>[Campos del evento de decisión](Validacion.md#v08) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado sin conexión el 2026-12-22: 25 verificaciones pasan (11 reglas, 10 de parámetro a caso y 4 de coherencia). En copias con un valor relajado cada vez (`dynsec.identity_validation`, `db_role`, `lease_seconds`, `revocation`, `require_tls`, `renew_requires_valid_identity`, `generic_error_to_user`, `alert_on_revocation_failure`, `audit.exclude` y `audit.fields` con `credentials` agregado y sin los campos mínimos), una regla falla por cada modificación, once en total. |
| [`pruebas/test_gestor_simulado.py`](pruebas/test_gestor_simulado.py) | Escrito a mano, no generado. Levanta un gestor de secretos y una base de datos simulados en 127.0.0.1, con usuarios, permisos y sesiones en memoria, que leen `config.yaml`; el token es un registro sin firma, el canal cifrado es un indicador de la solicitud y el reloj lo mueve la prueba. Comprueba por HTTP el criterio de V01 a V10; cada prueba exige que las variantes defectuosas (sin validar la identidad, rol sin restricción, lease largo o sin revocación, credenciales en el registro, sin canal cifrado, renovación con token vencido, evento incompleto, error con detalle, revocación fallida sin alerta) incumplan el criterio. | Ejecutado sin conexión el 2026-12-22: 10 pruebas pasan (el conjunto conforme cumple y cada defectuoso incumple). No prueba Vault, una base real ni la firma de un token. |

Casos que siguen en parte manuales contra un entorno real (modo «Parcial»): la validación de una firma de token (V01), la creación y revocación reales de usuarios en una base (V02, V03 y V04), el TLS real (V06) y el almacén y el registro reales (V05 y V08). No se ejecutó nada contra un entorno real.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_gestor_simulado.py -v   # offline, gestor y base simulados en 127.0.0.1
```

## Operación y escenarios de fallo

- Gestor de secretos no disponible: la aplicación no obtiene credencial nueva y se degrada de forma controlada.
- Base de datos sin soporte de credenciales dinámicas: se evalúa identidad directa.
- Revocación fallida: alerta (V10) y limpieza manual; la credencial queda como no revocada hasta confirmarlo.
- Renovación con una identidad vencida: se rechaza (V07); la carga debe obtener un token nuevo.
- Las instrucciones de [Operación](Operacion.md) e [Implementación](Implementacion.md) son material original sin revisar en esta ronda.

## Riesgo residual y límites

- **Base que no valida ventanas de validez:** la hoja de Secrets Management advierte que un TTL del gestor solo vence el lease en el gestor; si la base no valida la vigencia y el gestor no revoca, la credencial sigue sirviendo. V03 y V04 lo prueban solo contra una base simulada.
- **Estado del registro de leases:** si el gestor pierde su estado, una credencial puede quedar sin revocar (F07 sin análisis STRIDE).
- **Flujos sin análisis STRIDE:** F05, F06 y F07 (sección «Flujos sin análisis STRIDE»). La emisión del token es del proveedor de identidad y un token robado sirve mientras sea válido.
- **Credencial del gestor con la base:** la conexión administrativa con la que el gestor crea y revoca usuarios es un secreto estático que el patrón no parametriza; la hoja de Secrets Management señala que crear secretos dinámicos suele requerir secretos estáticos de larga vida.
- **Tres hipótesis declaradas:** «Renovación del lease con identidad válida», «Respuesta de error genérica» y «Alerta ante revocación fallida» no tienen cláusula en las fuentes leídas.
- **Valores:** 15 minutos es hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables. Las cláusulas de NIST SP 800-53 (OSCAL 5.2.0), RFC 8725 y las hojas de Secrets Management y de Logging de OWASP se contrastaron con su texto el 2026-12-22. Las hojas de OWASP están sujetas a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md). OWASP API Security no aplica: el patrón no es una API.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real.
- **`Baseline.md` y `.engineering/`:** son el material original; `.engineering/flows.yaml` numera sus flujos F01 a F11 con otro criterio que `arquitectura.json`. No se alinearon para no romper sus enlaces e IDs.

## Adopción

1. Definir los roles por aplicación.
2. Fijar la duración del lease.
3. Probar la revocación.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html): secciones 2.3, 2.4, 2.6, 2.7 y 2.8. Respalda los secretos dinámicos con leases cortos, la revocación explícita, la distribución cifrada y la auditoría. No da valores de duración. Uso sujeto a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md).
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IA-9, AC-6, AC-3 y AU-3. Texto y guía contrastados con el catálogo OSCAL 5.2.0. Ningún control habla de leases ni de credenciales de base de datos; IA-5(1), IA-4 y AC-12, citados antes, se retiraron porque no respaldan lo que decían.
- [IETF RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.html): secciones 3.8 y 3.9, leídas en su texto. No trata el vencimiento.
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): «Data to exclude». Uso sujeto a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md).
- [OSA SP-037 Privileged User Management](../../../../osa/patterns/sp-037.md), [OSA SP-028 Secure DevOps Pipeline](../../../../osa/patterns/sp-028.md) y [OSA SP-010 Identity Management](../../../../osa/patterns/sp-010.md): las tarjetas listan amenazas con sus controles NIST, sin cláusulas. Correspondencia: T-PUM-012 (credenciales fijas en código o configuración expuestas por una fuga de repositorio; IA-05, SA-04, CM-02, SC-28) y T-PUM-004 (compromiso de cuentas de servicio con acceso persistente; IA-05, CM-02, SA-04, AC-02) con el problema que el patrón resuelve y con «Duración máxima del lease» (V03) y «Revocación al expirar» (V04), en parte; T-DSO-002 (secretos expuestos en registros o artefactos de compilación; IA-05, SC-12, SC-28, AU-03) con «Datos excluidos del registro» (V05), en parte; T-IM-007 (compromiso de identidades de máquina: claves de API y certificados; la tarjeta no lista controles) con el patrón en general. OSA no trata la renovación del lease, el error genérico ni la alerta de revocación fallida: «Renovación del lease con identidad válida» (V07), «Respuesta de error genérica» (V09) y «Alerta ante revocación fallida» (V10) no tienen respaldo en OSA. Correspondencias orientativas.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
