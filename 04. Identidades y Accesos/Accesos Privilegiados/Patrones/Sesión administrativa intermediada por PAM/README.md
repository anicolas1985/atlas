# Sesión administrativa intermediada por PAM

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución contra entornos reales. Un administrador no recibe la credencial: la sesión pasa por un intermediario que verifica, presta el acceso y registra. No prescribe un producto de gestión de accesos privilegiados.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-22, citas de NIST SP 800-53 (catálogo OSCAL 5.2.0) y de la hoja de Logging de OWASP leídas contra su texto por un agente (ola 2, tanda 1); sin revisión humana ni revisión independiente |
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

El broker toma la credencial de la bóveda y conecta; el administrador nunca la ve. Si el broker no está, la vía de emergencia deja alerta y revisión.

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
 A -.->|"F09 · acceso de emergencia con credencial sellada 🔒"| C
 style ADM fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style PAM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style SYS fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Broker PAM → Bóveda de credenciales | Retiro de credencial | secreto, lease | 🔒 confidencial | La credencial no se muestra y se rota al terminar |
| F02 | Broker PAM → Sistema administrado | SSH o RDP a través del broker | session_ref, target, privilege, lease_ref | 🔒 confidencial (sesión administrativa) | El destino acepta solo conexiones del broker; el broker graba la sesión según la política de privacidad. |
| F03 | Broker PAM → Administrador autenticado | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F09 | Administrador autenticado → Sistema administrado | Conexión directa con credencial de emergencia | credencial de emergencia, sistema, motivo | 🔒 confidencial | El sistema administrado acepta la credencial de emergencia, genera una alerta inmediata y deja la revisión posterior pendiente. |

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

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea punteada azul = consulta de identidad · línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F09 se detallan en «Detalle de interfaces y datos»._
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
 n_A-->>n_C: F09 · acceso de emergencia con credencial sellada 🔒
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se graba y se rota
 n_B-->>n_REC: F08 · grabar la sesión
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una petición

Un administrador se autentica con segundo factor y pide una sesión sobre un sistema, con motivo y ventana. El broker comprueba el factor, que exista una aprobación vigente de otra persona, el motivo y que la ventana no supere el máximo. Si la grabación no está disponible, no abre la sesión. Retira la credencial de la bóveda y conecta con el sistema, que solo acepta al broker; el administrador no ve la credencial. Cada comando se graba, atribuido a la persona y con las contraseñas enmascaradas, en un almacén que ni el propio administrador puede modificar ni leer. Al vencer la ventana o al cerrar, la bóveda rota la credencial. Si el broker no está, la vía de emergencia deja una alerta inmediata y una revisión pendiente. Los controles de cada etapa:

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Verificar a la persona"]
  direction TB
  sp1[" "]:::sep
  c1_1["Autenticación fuerte previa"]:::ctl
  c1_2["Respuesta de error genérica"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Aprobar y acotar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Aprobación y ventana"]:::ctl
  c2_2["Aprobador distinto del solicitante"]:::ctl
  c2_3["Duración máxima de la sesión"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3
 end
 subgraph S3["3 · Prestar, no entregar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Acceso directo denegado"]:::ctl
  c3_2["Credencial no entregada a la persona"]:::ctl
  c3_3["Rotación de la credencial tras el uso"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
 end
 subgraph S4["4 · Registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Registro de la sesión"]:::ctl
  c4_2["Acceso de emergencia auditado"]:::ctl
  c4_3["Datos excluidos del registro"]:::ctl
  c4_4["Sin grabación, no hay sesión"]:::ctl
  c4_5["Grabación inmutable y de acceso restringido"]:::ctl
  c4_6["Campos del evento de decisión"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3 ~~~ c4_4 ~~~ c4_5 ~~~ c4_6
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c4_5 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c4_6 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v13" "Abrir en el repositorio" _blank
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
  g1_5["Autoaprobación"]:::amen
  g1_6["Credencial copiada o reutilizada"]:::amen
  g1_7["Sesión que no termina"]:::amen
  g1_8["Grabación borrada o ausente"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; hoja de Logging con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · IA-2(1)"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-2"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AC-6(9)"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · AC-12"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · AC-17"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · IA-5"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · AU-5"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · AU-9"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · AU-14"]:::fund
  g2_13["OWASP Logging Cheat Sheet · Data to exclude"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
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
|  | Respuesta de error genérica | [Validacion.md#v14](Validacion.md#v14) |
| 2 · Aprobar y acotar | Aprobación y ventana | [Validacion.md#v02](Validacion.md#v02) |
|  | Aprobador distinto del solicitante | [Validacion.md#v07](Validacion.md#v07) |
|  | Duración máxima de la sesión | [Validacion.md#v10](Validacion.md#v10) |
| 3 · Prestar, no entregar | Acceso directo denegado | [Validacion.md#v03](Validacion.md#v03) |
|  | Credencial no entregada a la persona | [Validacion.md#v08](Validacion.md#v08) |
|  | Rotación de la credencial tras el uso | [Validacion.md#v09](Validacion.md#v09) |
| 4 · Registrar | Registro de la sesión | [Validacion.md#v04](Validacion.md#v04) |
|  | Acceso de emergencia auditado | [Validacion.md#v05](Validacion.md#v05) |
|  | Datos excluidos del registro | [Validacion.md#v06](Validacion.md#v06) |
|  | Sin grabación, no hay sesión | [Validacion.md#v11](Validacion.md#v11) |
|  | Grabación inmutable y de acceso restringido | [Validacion.md#v12](Validacion.md#v12) |
|  | Campos del evento de decisión | [Validacion.md#v13](Validacion.md#v13) |

**Riesgos cubiertos:** [Credencial compartida](Validacion.md#v03) · [Suplantación de administrador](Validacion.md#v01) · [Sesión sin atribución](Validacion.md#v04) · [Puerta trasera de emergencia](Validacion.md#v05) · [Autoaprobación](Validacion.md#v07) · [Credencial copiada o reutilizada](Validacion.md#v09) · [Sesión que no termina](Validacion.md#v10) · [Grabación borrada o ausente](Validacion.md#v12)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; hoja de Logging con su texto):** [NIST SP 800-53 Rev.5 · IA-2(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6(9)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-17](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-14](README.md#estándares-y-fundamentos-técnicos) · [OWASP Logging Cheat Sheet · Data to exclude](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | S · Suplantación | Credenciales robadas de un administrador se usan ante el proveedor de identidad sin segundo factor | El broker solo acepta sesiones con factor fuerte | Autenticación fuerte previa | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Alguien usa la identidad de otro administrador | Factor fuerte previo a la sesión | Autenticación fuerte previa | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Sesión con más privilegio del necesario o sin aprobación | Aprobación, ventana y rol mínimo | Aprobación y ventana | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | La misma persona pide y aprueba su propia sesión privilegiada | El aprobador debe ser una persona distinta del solicitante | Aprobador distinto del solicitante | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F07 | I · Divulgación de información | La credencial retirada de la bóveda llega a la persona, a la respuesta o al registro | El broker conecta con la credencial y no la entrega ni la graba | Credencial no entregada a la persona | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | Una credencial ya usada sigue sirviendo después de la sesión | La bóveda rota la credencial al terminar la sesión | Rotación de la credencial tras el uso | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Acceso directo al sistema que se salta al broker | Bloquear el acceso directo y las cuentas locales compartidas | Acceso directo denegado | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | R · Repudio | Acción administrativa sin atribución a una persona | Credencial prestada y sesión registrada por persona | Registro de la sesión | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F02 | I · Divulgación de información | El registro de la sesión expone secretos tecleados | Registro según política de privacidad, con los secretos tecleados enmascarados (criterio del patrón) y acceso restringido | Registro de la sesión | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | La sesión sigue abierta cuando termina la ventana aprobada | El broker cierra la sesión al vencer la ventana y no admite ventanas mayores que el máximo | Duración máxima de la sesión | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F08 | D · Denegación de servicio | La grabación no está disponible y la sesión privilegiada se abre sin registro | Sin grabación disponible el broker no abre la sesión | Sin grabación, no hay sesión | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | Un administrador modifica o borra la grabación de su propia sesión | La grabación no se modifica ni se borra | Grabación inmutable y de acceso restringido | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F08 | I · Divulgación de información | Quien no es auditor lee la grabación, que contiene la actividad de la sesión | Solo los auditores leen la grabación | Grabación inmutable y de acceso restringido | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta de error genérica | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar quién hizo qué en un sistema privilegiado | Evento correlacionado por decisión con los campos mínimos | Campos del evento de decisión | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F09 | E · Elevación de privilegios | La vía de emergencia se usa como vía habitual o sin que nadie se entere | Alerta inmediata en cada uso y revisión posterior obligatoria | Acceso de emergencia auditado | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) por flujo.** F05 (administrador al proveedor de identidad), F01 (solicitud al broker), F02 (broker al sistema administrado), F03 (resultado al administrador), F08 (broker al almacén de grabaciones), F04 (broker al registro) y F09 (acceso de emergencia al sistema, que se salta al broker) cruzan zonas y llevan identidad o datos sensibles. F07 (broker a la bóveda) tiene ambos extremos en la zona «Bóveda y broker PAM» y se analiza por llevar secretos. F06 queda declarado en «Flujos sin análisis STRIDE».

**Filas que comparten parámetro.** «Autenticación fuerte previa» (V01) respalda F05 y F01 S: la primera comprueba el segundo factor ante el proveedor de identidad y la segunda en el broker. «Registro de la sesión» (V04) respalda las filas R e I de F02 (atribución y secretos tecleados). «Campos del evento de decisión» (V13) respalda F04 R y «Datos excluidos del registro» (V06), F04 I; antes ambas citaban el mismo parámetro. F09 es un flujo nuevo, agregado porque el acceso de emergencia (V05) no tenía flujo ni fila STRIDE.

### Flujos sin análisis STRIDE

| Flujo | Razón declarada en `arquitectura.json` | Riesgo residual |
|---|---|---|
| F06 · verificar motivo y ventana | Ambos extremos están en la zona «Bóveda y broker PAM»; no cruza un límite ni lleva secretos. El motivo se valida con la ventana en V02 sin parámetro propio | Quien administra la política de sesión puede cambiar el motivo y la ventana exigidos; no hay parámetro ni caso sobre esa edición |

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
| F09 | Administrador autenticado → Sistema administrado | Conexión directa con credencial de emergencia | credencial de emergencia, sistema, motivo | 🔒 confidencial | El sistema administrado acepta la credencial de emergencia, genera una alerta inmediata y deja la revisión posterior pendiente. |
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
| Autenticación fuerte previa | `factor fuerte obligatorio` | Broker PAM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-2(1) Multi-factor Authentication to Privileged Accounts: implementar autenticación multifactor para el acceso a cuentas privilegiadas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Aprobación y ventana | `requeridas` | Broker PAM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6 Least Privilege: permitir solo los accesos que las tareas necesitan; no habla de aprobaciones ni de ventanas horarias (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-2 Account Management, guía: los usuarios que requieren privilegios administrativos reciben escrutinio adicional de quienes aprueban esas cuentas y el acceso privilegiado. Cobertura parcial: el control pide aprobaciones para crear cuentas, no para abrir cada sesión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Acceso directo denegado | `deny` | Sistema administrado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-17 Remote Access: documentar restricciones y autorizar cada tipo de acceso remoto antes de permitir la conexión; no dice que el sistema solo acepte al broker (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-2 Account Management, guía: entre los tipos de cuenta que las organizaciones pueden querer prohibir por su riesgo figuran las compartidas (la guía también lista ahí las de emergencia, temporales, anónimas, de grupo y de invitado; la guía no distingue las de emergencia, y la vía de emergencia de este patrón es un parámetro propio, V05, con control compensatorio, criterio del patrón y no respaldado por esta cláusula); también pide cambiar los autenticadores compartidos cuando alguien sale del grupo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Registro de la sesión | `según política de privacidad` | Broker PAM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6(9) Log Use of Privileged Functions: registrar la ejecución de funciones privilegiadas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-14 Session Audit: capacidad de registrar el contenido de una sesión, con desarrollo y uso «in consultation with legal counsel» y conforme a las normas aplicables; la guía menciona teclas y transferencias de archivos y advierte que puede revelar información sobre las personas. Ningún texto pide enmascarar contraseñas: el enmascarado de secretos tecleados (`recording.mask_secrets`, V04) es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Acceso de emergencia auditado | `permitido con alerta` | Broker PAM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-2 Account Management, guía: las cuentas de emergencia se crean ante una crisis, su activación «may bypass normal account authorization processes» y son de uso breve; AC-2(2) pide deshabilitarlas automáticamente tras un período. Cobertura parcial: ningún texto pide alerta inmediata ni revisión posterior, y el patrón no fija la vigencia de la vía de emergencia (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · «Data to exclude»: lo que «usually» no debe registrarse directamente e incluye «Authentication passwords», «Access tokens» y «Encryption keys and other primary secrets». No nombra las credenciales prestadas por una bóveda (contrastada con el texto de la hoja, leído el 2026-12-22; uso sujeto a ADR-009) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Aprobador distinto del solicitante | `obligatorio` | Broker PAM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5 Separation of Duties: identificar y documentar los deberes que requieren separación y definir autorizaciones que la apoyen; la guía habla de dividir funciones entre personas o roles. Cobertura parcial: no menciona aprobar una sesión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Credencial no entregada a la persona | `no se entrega` | Broker PAM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5 Authenticator Management, punto g: proteger el contenido del autenticador contra divulgación y modificación no autorizadas. Cobertura parcial: no dice que el administrador no deba ver la credencial (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Rotación de la credencial tras el uso | `cada sesión` | Broker PAM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5 Authenticator Management, puntos f e i: cambiar o refrescar los autenticadores con el período o los eventos que se definan, y cambiar los de cuentas de grupo o rol cuando cambia la membresía. Cobertura parcial: no pide rotar tras cada uso (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Duración máxima de la sesión | `60 minutos` | Broker PAM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-12 Session Termination: terminar automáticamente una sesión tras el período que se defina; no da un valor. 60 minutos es hipótesis de laboratorio (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Sin grabación, no hay sesión | `cerrado` | Broker PAM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-5 Response to Audit Logging Process Failures: alertar a los roles definidos ante un fallo del registro y tomar las acciones adicionales definidas; la guía cita detener el sistema como ejemplo y admite no tomar acciones adicionales. Cobertura parcial: no exige impedir la actividad (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
| Grabación inmutable y de acceso restringido | `sin modificación ni borrado; solo auditores` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9 Protection of Audit Information: proteger la información de auditoría y las herramientas de registro contra acceso, modificación y borrado no autorizados, y alertar ante su detección. Cobertura parcial: no dice quién debe leer las grabaciones (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
| Campos del evento de decisión | `seis campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3 Content of Audit Records: tipo de evento, cuándo, dónde, fuente, resultado e identidad de los sujetos asociados; no nombra «correlation_id», «reason_code» ni la versión de política (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V13 |
| Respuesta de error genérica | `sin detalle de la política` | Broker PAM | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V14 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Autenticación fuerte previa | IA-2(1) lo dice: autenticación multifactor para el acceso a cuentas privilegiadas |
| Aprobación y ventana | AC-6 no habla de aprobaciones ni de ventanas; la guía de AC-2 menciona el escrutinio de quienes aprueban el acceso privilegiado y el control pide aprobaciones para crear cuentas, no para abrir cada sesión. El valor es criterio del patrón |
| Acceso directo denegado | AC-17 pide autorizar cada tipo de acceso remoto y documentar sus restricciones; no dice que el sistema solo acepte al broker. La guía de AC-2 menciona las cuentas compartidas entre las que conviene prohibir; la vía de emergencia de este patrón es otro parámetro (V05), no la respalda esa guía |
| Registro de la sesión | AC-6(9) pide registrar las funciones privilegiadas y AU-14 la capacidad de registrar el contenido de una sesión en consulta con asesoría legal; el valor «según política de privacidad» sigue ese texto. No nombra las contraseñas tecleadas: el enmascarado de secretos tecleados (`recording.mask_secrets`, V04) es criterio del patrón |
| Acceso de emergencia auditado | La guía de AC-2 describe las cuentas de emergencia como de uso breve que pueden saltarse la autorización normal; AC-2(2) pide deshabilitarlas automáticamente. Ningún texto pide alerta inmediata ni revisión posterior, y el patrón no fija la vigencia de la vía de emergencia. Antes figuraba como hipótesis |
| Datos excluidos del registro | La hoja de Logging nombra contraseñas, tokens y claves; no nombra las credenciales prestadas por una bóveda. Antes se citaba AU-3, que dice qué incluir y no qué excluir. Uso de la hoja sujeto a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md) |
| Aprobador distinto del solicitante | AC-5 respalda separar funciones entre personas; no menciona aprobar una sesión |
| Credencial no entregada a la persona | IA-5 (g) pide proteger el contenido del autenticador; no dice que el administrador no deba verlo |
| Rotación de la credencial tras el uso | IA-5 (f) e (i) piden cambiar los autenticadores según el período o los eventos que se definan y al cambiar la membresía de una cuenta de grupo; no piden rotar tras cada uso |
| Duración máxima de la sesión | AC-12 pide terminar la sesión tras un período definido y no da un valor; 60 minutos es hipótesis de laboratorio |
| Sin grabación, no hay sesión | AU-5 pide alertar ante un fallo del registro y tomar las acciones definidas; la guía cita detener el sistema y admite no tomar acciones. El patrón elige cerrar |
| Grabación inmutable y de acceso restringido | AU-9 pide proteger la información de auditoría contra acceso, modificación y borrado no autorizados; no dice quién debe leerla |
| Campos del evento de decisión | AU-3 pide tipo, cuándo, dónde, fuente, resultado e identidad; no nombra `correlation_id`, `reason_code` ni la versión de política |
| Respuesta de error genérica | **Hipótesis.** Ninguna fuente registrada dice qué mostrar a quien pide la sesión |

Queda una hipótesis declarada, «Respuesta de error genérica». Los demás parámetros tienen una cláusula leída con la cobertura parcial dicha en la cita; el valor de 60 minutos sigue siendo hipótesis de laboratorio.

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
| Aprobador distinto del solicitante | `obligatorio` | quien aprueba una sesión es una persona distinta de quien la pide, con su propia identidad autenticada | Una sola persona se concede privilegios sin control, o una cuenta robada se aprueba a sí misma. | En equipos pequeños o de guardia puede no haber otra persona disponible; hace falta un delegado definido. | V07 |
| Credencial no entregada a la persona | `no se entrega` | el broker retira la credencial y conecta; ni la respuesta, ni la grabación ni el registro la contienen | La persona copia la credencial y la usa fuera del broker y de la ventana. | Las herramientas que necesitan la credencial en claro (clientes propios, transferencias) deben pasar por el broker. | V08 |
| Rotación de la credencial tras el uso | `cada sesión` | la bóveda cambia la credencial del sistema al terminar la sesión; la anterior deja de funcionar | Una credencial capturada durante la sesión sigue sirviendo después. | Cada sesión exige cambiar la credencial en el sistema administrado; falla si el sistema no admite el cambio. | V09 |
| Duración máxima de la sesión | `60 minutos` | la ventana pedida no supera el máximo y la sesión se cierra al vencer; una tarea más larga pide una nueva aprobación | Una sesión olvidada o robada sigue abierta con privilegio. | Las tareas largas se cortan a mitad; la persona pide ventanas nuevas y aumenta la carga de aprobación. | V10 |
| Sin grabación, no hay sesión | `cerrado` | si la grabación no está disponible el broker no abre sesiones privilegiadas (ver la excepción de emergencia) | Se administra sin rastro mientras el registro está caído. | Una caída del almacén de grabaciones detiene la administración; se cubre con la vía de emergencia. | V11 |
| Grabación inmutable y de acceso restringido | `sin modificación ni borrado; solo auditores` | nadie modifica ni borra una grabación; solo los auditores la leen, y no quien administró esa sesión | Un administrador borra la evidencia de lo que hizo. | Una grabación con datos personales no se puede corregir ni borrar antes de su retención; hace falta una política de retención. | V12 |
| Campos del evento de decisión | `seis campos` | timestamp, correlation_id, subject_ref, decision, reason_code y policy_version en cada decisión del broker | No se puede atribuir una sesión a una persona ni a una aprobación. | Más volumen y más datos del sujeto que proteger. | V13 |
| Respuesta de error genérica | `sin detalle de la política` | la persona recibe un mensaje único de solicitud rechazada; el motivo detallado va al registro y al aprobador | La respuesta le dice a un atacante con credenciales robadas qué falta (aprobación, ventana, motivo) para pasar. | Quien pide la sesión no sabe por qué se rechazó y consulta al aprobador o a soporte. | V14 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Broker PAM | [Autenticación, aprobación y registro](config.yaml) | [Autenticación fuerte previa](Validacion.md#v01)<br>[Aprobación y ventana](Validacion.md#v02)<br>[Registro de la sesión](Validacion.md#v04)<br>[Acceso de emergencia auditado](Validacion.md#v05)<br>[Aprobador distinto](Validacion.md#v07)<br>[Credencial no entregada](Validacion.md#v08)<br>[Rotación tras el uso](Validacion.md#v09)<br>[Duración máxima](Validacion.md#v10)<br>[Sin grabación, no hay sesión](Validacion.md#v11)<br>[Error genérico](Validacion.md#v14) |
| Sistema administrado | [Acceso solo desde el broker](config.yaml) | [Acceso directo denegado](Validacion.md#v03) |
| Registro protegido | [Campos y exclusiones](config.yaml) | [Datos excluidos del registro](Validacion.md#v06)<br>[Grabación inmutable](Validacion.md#v12)<br>[Campos del evento](Validacion.md#v13) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado sin conexión el 2026-12-22: 37 verificaciones pasan (19 reglas, 14 de parámetro a caso y 4 de coherencia). En copias con un valor relajado cada vez (`pam.strong_authentication_required`, `approval_required`, `max_window_minutes`, `credential_delivered_to_user`, `approver_must_differ`, `generic_error_to_user`, `vault.rotate_after_use`, `target.direct_access`, `shared_local_accounts`, `recording.enabled`, `mask_secrets`, `fail_closed`, `immutable`, `restricted_access`, `break_glass.alert_immediately`, `post_review_required`, `audit.exclude` y `audit.fields` con `credentials` agregado y sin los campos mínimos), una regla falla por cada modificación, diecinueve en total. |
| [`pruebas/test_broker_simulado.py`](pruebas/test_broker_simulado.py) | Escrito a mano, no generado. Levanta un broker PAM y un sistema administrado simulados en 127.0.0.1, con una bóveda y un almacén de grabaciones en memoria, que leen `config.yaml`; el factor fuerte es un indicador de la solicitud, las aprobaciones son registros y el reloj lo mueve la prueba. Comprueba por HTTP el criterio de V01 a V14; cada prueba exige que las variantes defectuosas (sin factor fuerte, sin aprobación, acceso directo o cuenta local compartida permitidos, sin grabación o sin enmascarar secretos, emergencia sin alerta o sin revisión, secretos en el registro, autoaprobación, credencial entregada, sin rotación, ventana sin máximo, sesión sin grabación, grabación borrable o legible por el administrador, evento incompleto, error con detalle) incumplan el criterio. | Ejecutado sin conexión el 2026-12-22: 14 pruebas pasan (el conjunto conforme cumple y cada defectuoso incumple). No prueba ningún producto de PAM ni sistema real. |

Casos que siguen en parte manuales contra un entorno real (modo «Parcial»): la segmentación de red real (V03), el cambio real de la credencial en un sistema (V09), el almacén y el registro reales (V06, V11, V12 y V13) y el uso de emergencia con el broker caído de verdad (V05). No se ejecutó nada contra un entorno real.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_broker_simulado.py -v   # offline, broker y sistema simulados en 127.0.0.1
```

## Operación y escenarios de fallo

- Broker caído: acceso de emergencia con alerta y revisión posterior; no se restauran cuentas compartidas.
- Registro de sesión no disponible: no se abre una sesión privilegiada sin registro.
- Aprobador no disponible: delegado definido; sin delegado, no hay sesión.
- Rotación: las credenciales prestadas se rotan después de cada uso (V09).
- Sesión que supera la ventana: el broker rechaza el siguiente comando (V10).
- Autoaprobación o aprobador no disponible: se rechaza; con un delegado definido otra persona aprueba (V07).
- Uso de emergencia: alerta en el momento y revisión pendiente (V05); el patrón no fija cuánto dura la vía de emergencia.

## Riesgo residual y límites

- **Cuentas locales ocultas:** si quedan cuentas con acceso directo, el intermediario se esquiva; V03 solo prueba la verificación de un sistema simulado.
- **Privacidad:** grabar sesiones captura datos sensibles; AU-14 pide desarrollarlo en consulta con asesoría legal y la política debe acotarlo. El enmascarado de contraseñas solo cubre el patrón `password=` de la prueba.
- **Flujo sin análisis STRIDE:** F06 (sección «Flujos sin análisis STRIDE»). Quien edita la política de sesión no tiene parámetro ni caso.
- **Una hipótesis declarada:** «Respuesta de error genérica» no tiene cláusula en las fuentes registradas.
- **Vía de emergencia:** el patrón no fija su vigencia (AC-2(2) pide deshabilitar las cuentas de emergencia tras un período) ni modela la alerta como flujo; F09 solo se analiza como acceso. Con la vía de emergencia el sistema acepta una credencial que no pasa por el broker.
- **Compromiso del broker o de la bóveda:** OSA T-PUM-010 trata el compromiso de la plataforma PAM; este patrón no lo parametriza.
- **Cuentas sin broker:** las cuentas de servicio y las credenciales en código quedan fuera de alcance (OSA T-PUM-004 y T-PUM-012).
- **Valores:** 60 minutos de duración máxima es hipótesis de laboratorio; AC-12 no da un valor. Las cláusulas de NIST SP 800-53 (OSCAL 5.2.0) y de la hoja de Logging de OWASP se contrastaron con su texto el 2026-12-22. La hoja de Logging está sujeta a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md). Ninguna prueba se ejecutó contra un entorno real.
- **`Baseline.md` y `contrato.json`:** son el material original; `contrato.json` numera sus flujos F01 a F04 con otro criterio que `arquitectura.json`. No se alinearon para no romper sus enlaces e IDs.

## Adopción

1. Inventariar cuentas privilegiadas y sistemas administrados.
2. Bloquear el acceso directo y las cuentas compartidas.
3. Integrar el broker con el factor fuerte y la aprobación.
4. Definir el acceso de emergencia y su revisión.
5. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IA-2(1), AC-2 (guía y AC-2(2)), AC-5, AC-6, AC-6(9), AC-12, AC-17, IA-5, AU-3, AU-5, AU-9 y AU-14. Texto y guía contrastados con el catálogo OSCAL 5.2.0. Ningún control pide aprobar cada sesión ni rotar la credencial tras cada uso; AC-17 no dice que el sistema solo acepte al broker; AU-5 no obliga a cerrar; AU-9 no dice quién lee las grabaciones. Cobertura parcial dicha en cada cita.
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): «Data to exclude». Uso sujeto a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md).
- [OSA SP-037 Privileged User Management](../../../../osa/patterns/sp-037.md): la tarjeta lista amenazas con sus controles NIST, sin cláusulas. Correspondencia: T-PUM-007 (credencial compartida sin atribución individual; IA-02, IA-05, AU-02, AU-03, AC-02) con «Acceso directo denegado» (V03), «Registro de la sesión» (V04) y «Campos del evento de decisión» (V13), en parte; T-PUM-008 (uso indebido de las credenciales de emergencia; AU-02, AC-02, IR-04, PM-14) con «Acceso de emergencia auditado» (V05); T-PUM-005 (abuso interno por administradores; AC-12, AU-03, AU-12, AU-06, PM-12, AC-05) con «Duración máxima de la sesión» (V10), «Aprobador distinto del solicitante» (V07) y «Campos del evento de decisión» (V13), en parte; IA-05 (T-PUM-001, 004, 007, 010, 012) con «Rotación de la credencial tras el uso» (V09), en parte. T-PUM-010 (compromiso de la plataforma PAM) queda fuera de este patrón. OSA no trata la grabación inmutable, el cierre sin grabación ni el error genérico: «Grabación inmutable y de acceso restringido» (V12), «Sin grabación, no hay sesión» (V11) y «Respuesta de error genérica» (V14) no tienen respaldo en OSA (AU-05, AU-09 y AU-14 no figuran en su lista). Correspondencias orientativas.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
