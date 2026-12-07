# Sesión administrativa intermediada por PAM

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Un administrador no recibe la credencial: la sesión pasa por un intermediario que verifica, presta el acceso y registra. No prescribe un producto de gestión de accesos privilegiados.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Solicitud, aprobación, préstamo de acceso, sesión intermediada, registro y acceso de emergencia |
| Fuera de alcance | Concesión temporal de roles (otro patrón) y gestión del ciclo de vida de identidades |

## Aplicabilidad

**Úsalo cuando:** los administradores usan cuentas privilegiadas compartidas o con credenciales conocidas, y no hay forma de saber quién hizo qué en un servidor.

**No lo uses (o adáptalo) cuando:** los sistemas administrados no admiten intermediación, o el riesgo no justifica el costo y la fricción; documentar las mitigaciones equivalentes.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Cinco administradores conocen la contraseña de la cuenta «root» de un servidor. Un cambio de configuración deja caído un servicio crítico y nadie puede decir quién lo hizo: todos entraron con la misma cuenta. Además, una de esas personas cambió de área hace seis meses y la contraseña nunca se rotó.

**La idea.** El administrador se autentica con un factor fuerte ante un intermediario, que verifica la aprobación y la ventana, abre la sesión en su nombre sin entregar la credencial y registra la actividad. El acceso directo al sistema queda bloqueado; solo existe una vía de emergencia, auditada.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El administrador se autentica y pide la sesión**

Inicia sesión con MFA y declara el motivo; el broker verifica la política y la ventana.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ADM["Administrador<br/>&nbsp;"]
  A["👤 Administrador autenticado<br/>identidad con factor fuerte"]
  IDP["🔑 Proveedor de identidad<br/>MFA"]
 end
 subgraph PAM["Bóveda y broker PAM<br/>&nbsp;"]
  B["🛡️ Broker PAM<br/>aprobación, ventana, registro"]
  POL[/"📜 Política de sesión<br/>motivo y ventana"/]
 end
 A -.->|"F05 · autenticación con MFA"| IDP
 A -->|"F01 · solicitud de sesión"| B
 B -->|"F06 · verificar motivo y ventana"| POL
 style ADM fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style PAM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#0891b2,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Administrador autenticado → Proveedor de identidad | Autenticación fuerte | identidad, MFA | 🔒 interno | El broker exige sesión con MFA reciente |
| F01 | Administrador autenticado → Broker PAM | Solicitud con autenticación fuerte | request_id, subject, target, role, reason, ventana | 🔒 interno | El broker verifica la identidad con factor fuerte, la aprobación, la ventana y el recurso; la credencial no se entrega a la persona. |
| F06 | Broker PAM → Política de sesión | Consulta de política | motivo, ventana, sistema | 🔒 interno | Se rechaza una sesión sin motivo o fuera de ventana |

**2. El broker abre la sesión sin revelar la credencial**

El broker toma la credencial de la bóveda y conecta; el administrador nunca la ve.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ADM["Administrador<br/>&nbsp;"]
  A["👤 Administrador autenticado<br/>identidad con factor fuerte"]
 end
 subgraph PAM["Bóveda y broker PAM<br/>&nbsp;"]
  B["🛡️ Broker PAM<br/>aprobación, ventana, registro"]
  VAU[("🗝️ Bóveda de credenciales<br/>rotación tras uso")]
 end
 subgraph SYS["Sistemas administrados<br/>&nbsp;"]
  C[("⚙️ Sistema administrado<br/>solo acepta al broker")]
 end
 B -->|"F07 · obtener credencial efímera 🔒"| VAU
 B -->|"F02 · sesión intermediada 🔒"| C
 B -->|"F03 · resultado"| A
 style ADM fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style PAM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style SYS fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Broker PAM → Bóveda de credenciales | Retiro de credencial | secreto, lease | 🔒 confidencial | La credencial no se muestra y se rota al terminar |
| F02 | Broker PAM → Sistema administrado | SSH o RDP a través del broker | session_ref, target, privilege, lease_ref | 🔒 confidencial (sesión administrativa) | El destino acepta solo conexiones del broker; el broker graba la sesión según la política de privacidad. |
| F03 | Broker PAM → Administrador autenticado | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Se graba y se rota**

La sesión se graba, se registra y la credencial se rota al terminar.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph PAM["Bóveda y broker PAM<br/>&nbsp;"]
  B["🛡️ Broker PAM<br/>aprobación, ventana, registro"]
 end
 subgraph REG["Grabación y auditoría<br/>&nbsp;"]
  REC[("🎥 Grabación de sesión")]
  L[("🗄️ Registro protegido")]
 end
 B -.->|"F08 · grabar la sesión"| REC
 B -.->|"F04 · decisión y correlación"| L
 style PAM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style REG fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#d97706,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Broker PAM → Grabación de sesión | Flujo de grabación | sesión, comandos | 🔒 interno | La grabación es inmutable y de acceso restringido |
| F04 | Broker PAM → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea punteada azul = consulta de identidad · línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Administrador autenticado<br/>identidad con factor fuerte
 participant n_IDP as 🔑 Proveedor de identidad<br/>MFA
 participant n_B as 🛡️ Broker PAM<br/>aprobación, ventana, registro
 participant n_VAU as 🗝️ Bóveda de credenciales<br/>rotación tras uso
 participant n_POL as 📜 Política de sesión<br/>motivo y ventana
 participant n_C as ⚙️ Sistema administrado<br/>solo acepta al broker
 participant n_REC as 🎥 Grabación de sesión
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_POL: 1. El administrador se autentica y pide la sesión
 n_A-->>n_IDP: F05 · autenticación con MFA
 n_A->>n_B: F01 · solicitud de sesión
 n_B->>n_POL: F06 · verificar motivo y ventana
 end
 rect rgb(236,253,245)
 Note over n_A,n_C: 2. El broker abre la sesión sin revelar la credencial
 n_B->>n_VAU: F07 · obtener credencial efímera 🔒
 n_B->>n_C: F02 · sesión intermediada 🔒
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se graba y se rota
 n_B-->>n_REC: F08 · grabar la sesión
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
 subgraph S1["1 · Verificar a la persona"]
  direction TB
  sp1[" "]:::sep
  c1_1["Autenticación fuerte previa"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Aprobar y acotar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Aprobación y ventana"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Prestar, no entregar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Acceso directo denegado"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Registro de la sesión"]:::ctl
  c4_2["Acceso de emergencia auditado"]:::ctl
  c4_3["Datos excluidos del registro"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v06" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Credencial compartida"]:::amen
  g1_2["Suplantación de administrador"]:::amen
  g1_3["Sesión sin atribución"]:::amen
  g1_4["Puerta trasera de emergencia"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 · IA-2(1), AC-6, AC-6(9), AC-17, AU-3"]:::fund
  gsp2 ~~~ g2_1
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Verificar a la persona** — _¿Se autenticó con un factor fuerte?_<br>Si falla: identidad suplantada.
- **2 · Aprobar y acotar** — _¿Hay aprobación y ventana?_<br>Si falla: sesiones sin límite.
- **3 · Prestar, no entregar** — _¿Solo se entra por el broker?_<br>Si falla: acceso directo sin registro.
- **4 · Registrar** — _¿Queda atribuida y registrada?_<br>Si falla: no se puede investigar.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Verificar a la persona | Autenticación fuerte previa | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Aprobar y acotar | Aprobación y ventana | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Prestar, no entregar | Acceso directo denegado | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Registro de la sesión | [Validacion.md#v04](Validacion.md#v04) |
|  | Acceso de emergencia auditado | [Validacion.md#v05](Validacion.md#v05) |
|  | Datos excluidos del registro | [Validacion.md#v06](Validacion.md#v06) |

**Riesgos cubiertos:** [Credencial compartida](Validacion.md#v03) · [Suplantación de administrador](Validacion.md#v01) · [Sesión sin atribución](Validacion.md#v04) · [Puerta trasera de emergencia](Validacion.md#v05)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 · IA-2(1), AC-6, AC-6(9), AC-17, AU-3](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | S · Suplantación | Alguien usa la identidad de otro administrador | Factor fuerte previo a la sesión | Autenticación fuerte previa | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | E · Elevación de privilegios | Sesión con más privilegio del necesario o sin aprobación | Aprobación, ventana y rol mínimo | Aprobación y ventana | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Acceso directo al sistema que se salta al broker | Bloquear el acceso directo y las cuentas locales compartidas | Acceso directo denegado | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | R · Repudio | Acción administrativa sin atribución a una persona | Credencial prestada y sesión registrada por persona | Registro de la sesión | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F02 | I · Divulgación de información | El registro de la sesión expone secretos tecleados | Registro con política de privacidad y acceso restringido | Registro de la sesión | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V06](Validacion.md#v06) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar quién hizo qué en un sistema privilegiado | Evento correlacionado por decisión | Datos excluidos del registro | [V06](Validacion.md#v06) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V06](Validacion.md#v06) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Administrador autenticado → Proveedor de identidad | Autenticación fuerte | identidad, MFA | 🔒 interno | El broker exige sesión con MFA reciente |
| F01 | Administrador autenticado → Broker PAM | Solicitud con autenticación fuerte | request_id, subject, target, role, reason, ventana | 🔒 interno | El broker verifica la identidad con factor fuerte, la aprobación, la ventana y el recurso; la credencial no se entrega a la persona. |
| F06 | Broker PAM → Política de sesión | Consulta de política | motivo, ventana, sistema | 🔒 interno | Se rechaza una sesión sin motivo o fuera de ventana |
| F07 | Broker PAM → Bóveda de credenciales | Retiro de credencial | secreto, lease | 🔒 confidencial | La credencial no se muestra y se rota al terminar |
| F02 | Broker PAM → Sistema administrado | SSH o RDP a través del broker | session_ref, target, privilege, lease_ref | 🔒 confidencial (sesión administrativa) | El destino acepta solo conexiones del broker; el broker graba la sesión según la política de privacidad. |
| F08 | Broker PAM → Grabación de sesión | Flujo de grabación | sesión, comandos | 🔒 interno | La grabación es inmutable y de acceso restringido |
| F03 | Broker PAM → Administrador autenticado | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Broker PAM → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético de una solicitud de sesión (valores ficticios):

```json
{"request_id": "R-01", "subject": "<rol-redacted>", "target": "srv-lab-01", "role": "sysadmin", "reason": "INC-0001", "window": "2030-01-01T00:00Z/PT1H"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Autenticación fuerte previa | `factor fuerte obligatorio` | Broker PAM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-2(1): autenticación multifactor para cuentas privilegiadas | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Aprobación y ventana | `requeridas` | Broker PAM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: privilegio mínimo | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Acceso directo denegado | `deny` | Sistema administrado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-17: acceso remoto | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Registro de la sesión | `según política de privacidad` | Broker PAM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6(9): registro del uso de funciones privilegiadas | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Acceso de emergencia auditado | `permitido con alerta` | Broker PAM | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Autenticación fuerte previa | `factor fuerte obligatorio` | exigir autenticación multifactor para toda sesión privilegiada | Una contraseña robada abre acceso administrativo. | Fricción en emergencias; se compensa con una vía de emergencia explícita. | V01 |
| Aprobación y ventana | `requeridas` | aprobación acorde al riesgo y ventana horaria acotada | Sesiones sin responsable ni límite. | Aprobaciones lentas empujan a saltarse el broker. | V02 |
| Acceso directo denegado | `deny` | el sistema administrado solo acepta conexiones del broker; sin cuentas locales compartidas | Se puede entrar sin pasar por el broker y sin registro. | Si el broker cae, nadie administra; se cubre con acceso de emergencia. | V03 |
| Registro de la sesión | `según política de privacidad` | registrar la actividad de la sesión con retención y acceso definidos; recorte de datos sensibles | Sin registro no hay atribución ni investigación. | Registrar todo captura secretos y datos personales; se acota por política. | V04 |
| Acceso de emergencia auditado | `permitido con alerta` | una vía de emergencia solo con alerta inmediata y revisión posterior | Una puerta trasera sin control se vuelve la vía habitual. | Sin vía de emergencia, una caída del broker paraliza la operación. | V05 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V06 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Broker PAM | [Autenticación, aprobación y registro](config.yaml) | [Autenticación fuerte previa](Validacion.md#v01)<br>[Aprobación y ventana](Validacion.md#v02)<br>[Registro de la sesión](Validacion.md#v04)<br>[Acceso de emergencia auditado](Validacion.md#v05) |
| Sistema administrado | [Acceso solo desde el broker](config.yaml) | [Acceso directo denegado](Validacion.md#v03) |
| Registro protegido | [Campos y exclusiones](config.yaml) | [Datos excluidos del registro](Validacion.md#v06) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado: pasa; se comprobó que falla si se relaja un valor. |


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Broker caído: acceso de emergencia con alerta y revisión posterior; no se restauran cuentas compartidas.
- Registro de sesión no disponible: no se abre una sesión privilegiada sin registro.
- Aprobador no disponible: delegado definido; sin delegado, no hay sesión.
- Rotación: las credenciales prestadas se rotan después de cada uso.

## Riesgo residual y límites

- **Cuentas locales ocultas:** si quedan cuentas con acceso directo, el intermediario se esquiva.
- **Privacidad:** grabar sesiones captura datos sensibles; la política debe acotarlo.
- **Marcos:** NIST SP 800-53 contrastado con OSCAL 5.2.0. OWASP no aplica: el patrón no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Inventariar cuentas privilegiadas y sistemas administrados.
2. Bloquear el acceso directo y las cuentas compartidas.
3. Integrar el broker con el factor fuerte y la aprobación.
4. Definir el acceso de emergencia y su revisión.
5. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IA-2(1), AC-6, AC-6(9), AC-17 y AU-3. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
