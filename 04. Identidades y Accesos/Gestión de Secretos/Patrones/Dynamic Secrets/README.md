# Dynamic Secrets

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Un servicio obtiene una credencial de base de datos temporal, de mínimo privilegio, que se revoca al terminar su lease; no existe una credencial persistente que robar.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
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
 style APZ fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style SEC fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style DAT fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Gestor de secretos → Rol de base de datos | Consulta de rol | rol solicitado, aplicación | 🔒 interno | El rol no puede exceder el mínimo definido |
| F02 | Gestor de secretos → Base de datos | Creación y revocación de credencial en la base | lease_id, db_role, duration, revocation | 🔒 confidencial | El gestor crea la credencial con permisos mínimos, la entrega con lease y la revoca al vencer. |
| F03 | Gestor de secretos → Aplicación (workload) | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Se usa y se revoca al vencer**

La aplicación se conecta por TLS; al vencer el lease el gestor revoca y cierra sesiones.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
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
 style SEC fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style DAT fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Gestor de secretos → Lease y revocación | Evento programado | lease_id, duración | 🔒 interno | El lease tiene duración máxima |
| F08 | Lease y revocación → Base de datos | Revocación | db_user, sesiones | 🔒 interno | Se cierran las sesiones abiertas |
| F04 | Gestor de secretos → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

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
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se usa y se revoca al vencer
 n_B->>n_LEA: F07 · registrar lease
 n_LEA->>n_C: F08 · revocar al vencer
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
 subgraph S1["1 · Identificar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Validación de identidad de la carga"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Limitar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Rol de base de datos de mínimo privilegio"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Acotar el tiempo"]
  direction TB
  sp3[" "]:::sep
  c3_1["Duración máxima del lease"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Revocar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Revocación al expirar"]:::ctl
  c4_2["Datos excluidos del registro"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/Validacion.md#v05" "Abrir en el repositorio" _blank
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
  g1_4["La credencial se filtra en registros o almacenamiento"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · IA-5"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · IA-9"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · IA-5(1)"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · AC-12"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · IA-4"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · AC-2"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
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
| 2 · Limitar | Rol de base de datos de mínimo privilegio | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Acotar el tiempo | Duración máxima del lease | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Revocar | Revocación al expirar | [Validacion.md#v04](Validacion.md#v04) |
|  | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Una carga de trabajo suplanta a otra](Validacion.md#v01) · [Se solicita un rol con más privilegios](Validacion.md#v02) · [Una credencial vencida sigue válida](Validacion.md#v04) · [La credencial se filtra en registros o almacenamiento](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · IA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-5(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-2](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | S · Suplantación | Una carga de trabajo suplanta a otra | Validar emisor, audiencia, vigencia y rol | Validación de identidad de la carga | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | E · Elevación de privilegios | Se solicita un rol con más privilegios | Rol de mínimo privilegio por aplicación | Rol de base de datos de mínimo privilegio | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | Una credencial vencida sigue válida | Revocación al expirar y cierre de sesiones | Revocación al expirar | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F02 | I · Divulgación de información | La credencial se filtra en registros o almacenamiento | TLS, sin registrar el secreto | Duración máxima del lease | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
<!-- /atlas:stride -->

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
| Validación de identidad de la carga | `emisor, audiencia y vigencia` | Gestor de secretos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5: Authenticator Management; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-9: Service Identification and Authentication | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Rol de base de datos de mínimo privilegio | `mínimo` | Base de datos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: Least Privilege; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: Access Enforcement | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Duración máxima del lease | `15 minutos (ejemplo)` | Gestor de secretos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5(1): Password-based Authentication; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-12: Session Termination | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Revocación al expirar | `obligatoria` | Gestor de secretos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-4: Identifier Management; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-2: Account Management | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
<!-- /atlas:parametros -->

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
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Gestor de secretos | [Parámetros del componente](config.yaml) | [Validación de identidad de la carga](Validacion.md#v01)<br>[Duración máxima del lease](Validacion.md#v03)<br>[Revocación al expirar](Validacion.md#v04) |
| Base de datos | [Parámetros del componente](config.yaml) | [Rol de base de datos de mínimo privilegio](Validacion.md#v02) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v05) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado: pasa; se comprobó que falla si se relaja un valor. |


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Gestor de secretos no disponible: la aplicación no obtiene credencial nueva y se degrada de forma controlada.
- Base de datos sin soporte de credenciales dinámicas: se evalúa identidad directa.
- Revocación fallida: alerta y limpieza manual.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Definir los roles por aplicación.
2. Fijar la duración del lease.
3. Probar la revocación.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IA-5: Authenticator Management. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IA-9: Service Identification and Authentication. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-6: Least Privilege. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-3: Access Enforcement. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IA-5(1): Password-based Authentication. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-12: Session Termination. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IA-4: Identifier Management. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-2: Account Management. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
