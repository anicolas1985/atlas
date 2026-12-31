# Concesión de rol con revocación efectiva

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución contra entornos reales. Un permiso elevado se concede por un tiempo acotado y solo cuenta como vencido cuando el rol se retiró y las sesiones abiertas se cerraron; no prescribe un producto de acceso temporal.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-22, citas de NIST SP 800-53 (catálogo OSCAL 5.2.0) y de la hoja de Logging de OWASP leídas contra su texto por un agente (ola 2, tanda 2); sin revisión humana ni revisión independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Solicitud, aprobación, concesión temporal, vencimiento, revocación verificada y cierre de sesiones activas |
| Fuera de alcance | Gestión de identidades permanentes, aprobación de negocio y acceso privilegiado intermediado (otro patrón) |

## Aplicabilidad

**Úsalo cuando:** los permisos elevados se necesitan de forma puntual y hoy se dejan asignados de forma permanente «por si acaso».

**No lo uses (o adáptalo) cuando:** el acceso es de bajo riesgo y de uso diario, o ya existe un mecanismo que retira rol y sesiones con evidencia equivalente.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Una persona de soporte recibe el rol de administrador de base de datos «por una hora» para corregir un problema. La concesión vence en el sistema de acceso, pero la sesión que abrió sigue activa y el rol sigue asignado en la base. Tres semanas después, esa sesión olvidada o ese rol aún asignado permite acceder a datos que ya no le correspondían.

**La idea.** La concesión nace con un vencimiento y un motivo. Al vencer (o al terminar la tarea), el motor retira el rol en el sistema de destino, confirma que el retiro ocurrió y cierra las sesiones activas. Hasta tener esa confirmación, la concesión no se da por revocada.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se solicita y se aprueba**

El solicitante pide un rol elegible con justificación; la política limita rol y duración y el dueño del recurso aprueba.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SOL["Solicitante<br/>&nbsp;"]
  A["👤 Solicitante<br/>no confiable hasta validar"]
 end
 subgraph IGA["Plano de gobierno de acceso<br/>&nbsp;"]
  B["🛡️ Motor JIT<br/>tarea, aprobación, vencimiento"]
  APR(["✅ Aprobador del dueño<br/>del recurso"])
  POL[/"📜 Política de roles elegibles<br/>duración máxima"/]
 end
 A -->|"F01 · solicitud de rol"| B
 B -->|"F05 · validar rol elegible y duración"| POL
 B -->|"F06 · pedir aprobación"| APR
 B -->|"F03 · resultado"| A
 APR -->|"F09 · decisión del aprobador"| B
 style SOL fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style IGA fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
 linkStyle 4 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Solicitante → Motor JIT | Solicitud autenticada | request_id, subject, role, resource, duration_seconds, task_ref | 🔒 interno | El motor verifica la tarea, el rol pedido, la aprobación, el límite de duración y los conflictos de permisos. |
| F05 | Motor JIT → Política de roles elegibles | Consulta de política | role, duración, justificación | 🔒 interno | Se rechaza un rol no elegible o una duración mayor al máximo |
| F06 | Motor JIT → Aprobador del dueño | Solicitud de aprobación | request_id, rol, recurso | 🔒 interno | El aprobador no puede ser el solicitante |
| F03 | Motor JIT → Solicitante | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F09 | Aprobador del dueño → Motor JIT | Respuesta del aprobador al servicio de concesión | decisión, aprobador y vencimiento | interno | Si el aprobador no responde, no hay concesión. |

**2. Se concede por tiempo limitado**

El motor crea la asignación con fecha de fin y la entrega al sistema de destino.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph IGA["Plano de gobierno de acceso<br/>&nbsp;"]
  B["🛡️ Motor JIT<br/>tarea, aprobación, vencimiento"]
 end
 subgraph DST["Sistema de destino<br/>&nbsp;"]
  C[("⚙️ Sistema de destino<br/>rol y sesiones")]
 end
 B -->|"F02 · concesión con vencimiento 🔒"| C
 style IGA fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style DST fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Motor JIT → Sistema de destino | API de administración autenticada | grant_id, subject, role, expires_at | 🔒 interno | El destino confirma la creación y el retiro; las sesiones activas se verifican por separado. |

**3. Vence y se revoca de forma efectiva**

Al vencer, además de quitar el rol se cierran sesiones y tokens ya emitidos y se verifica.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph IGA["Plano de gobierno de acceso<br/>&nbsp;"]
  B["🛡️ Motor JIT<br/>tarea, aprobación, vencimiento"]
 end
 subgraph DST["Sistema de destino<br/>&nbsp;"]
  C[("⚙️ Sistema de destino<br/>rol y sesiones")]
  REV{{"⏱️ Temporizador de revocación"}}
  SES[("🔌 Sesiones y tokens activos")]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 C -->|"F07 · programar fin de la asignación"| REV
 REV -->|"F08 · cerrar sesiones y tokens"| SES
 B -.->|"F04 · decisión y concesión"| L
 style IGA fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style DST fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Sistema de destino → Temporizador de revocación | Evento programado | assignment_id, fin | 🔒 interno | Toda asignación tiene fecha de fin |
| F08 | Temporizador de revocación → Sesiones y tokens activos | Revocación | subject, sesiones, tokens | 🔒 interno | Se verifica que no queden sesiones activas con el rol |
| F04 | Motor JIT → Registro protegido | Canal de auditoría aprobado | correlation_id, grant_id, subject_ref, decisión, expires_at, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟨 Gobierno y decisión · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F09 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Solicitante<br/>no confiable hasta validar
 participant n_B as 🛡️ Motor JIT<br/>tarea, aprobación, vencimiento
 actor n_APR as ✅ Aprobador del dueño<br/>del recurso
 participant n_POL as 📜 Política de roles elegibles<br/>duración máxima
 participant n_C as ⚙️ Sistema de destino<br/>rol y sesiones
 participant n_REV as ⏱️ Temporizador de revocación
 participant n_SES as 🔌 Sesiones y tokens activos
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_POL: 1. Se solicita y se aprueba
 n_A->>n_B: F01 · solicitud de rol
 n_B->>n_POL: F05 · validar rol elegible y duración
 n_B->>n_APR: F06 · pedir aprobación
 n_B->>n_A: F03 · resultado
 n_APR->>n_B: F09 · decisión del aprobador
 end
 rect rgb(236,253,245)
 Note over n_B,n_C: 2. Se concede por tiempo limitado
 n_B->>n_C: F02 · concesión con vencimiento 🔒
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Vence y se revoca de forma efectiva
 n_C->>n_REV: F07 · programar fin de la asignación
 n_REV->>n_SES: F08 · cerrar sesiones y tokens
 n_B-->>n_L: F04 · decisión y concesión
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una petición

Una persona autenticada pide un rol con una tarea y una duración. El motor toma el sujeto de la autenticación, comprueba que el rol esté en la lista elegible, que haya tarea, que la duración no supere el máximo y que otra persona haya aprobado. Si el servicio de aprobación no responde, no concede. Crea la asignación con fecha de fin en el sistema de destino. Prolongarla exige una solicitud y una aprobación nuevas. Al vencer, el motor retira el rol, cierra las sesiones y revoca los tokens emitidos, y solo da la concesión por revocada cuando el destino lo confirma; si no confirma, reintenta, alerta y la deja como no revocada. Cada paso queda en el registro sin credenciales. Los controles de cada etapa:

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Pedir con motivo"]
  direction TB
  sp1[" "]:::sep
  c1_1["Sujeto tomado de la autenticación"]:::ctl
  c1_2["Roles elegibles"]:::ctl
  c1_3["Aprobación y tarea obligatorias"]:::ctl
  c1_4["Aprobador distinto del solicitante"]:::ctl
  c1_5["Duración máxima de la concesión"]:::ctl
  c1_6["Respuesta de error genérica"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3 ~~~ c1_4 ~~~ c1_5 ~~~ c1_6
 end
 subgraph S2["2 · Conceder con vencimiento"]
  direction TB
  sp2[" "]:::sep
  c2_1["Denegación por defecto"]:::ctl
  c2_2["Renovación con nueva aprobación"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Revocar de verdad"]
  direction TB
  sp3[" "]:::sep
  c3_1["Confirmación de revocación y cierre de sesión"]:::ctl
  c3_2["Revocación de tokens emitidos"]:::ctl
  c3_3["Reintentos y alerta ante revocación fallida"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
 end
 subgraph S4["4 · Dejar evidencia"]
  direction TB
  sp4[" "]:::sep
  c4_1["Campos del evento de concesión"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c1_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c1_5 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_6 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/Validacion.md#v05" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Permisos que no vencen"]:::amen
  g1_2["Sesión que sobrevive al rol"]:::amen
  g1_3["Concesión sin aprobación"]:::amen
  g1_4["Autoaprobación"]:::amen
  g1_5["Token que sobrevive al rol"]:::amen
  g1_6["Renovación sin límite"]:::amen
  g1_7["Retiro fallido sin aviso"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7
 end
 subgraph G2["Fundamentos (NIST SP 800-53 y OWASP, cláusulas leídas)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · AC-2"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-2(2)"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AC-2(6)"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · AC-12"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · IA-2"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_10["OWASP · Logging Cheat Sheet"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Pedir con motivo** — _¿Hay tarea, aprobación y duración justificada?_<br>Si falla: concesiones sin responsable ni límite.
- **2 · Conceder con vencimiento** — _¿La concesión nace con fecha de fin?_<br>Si falla: permisos que se vuelven permanentes.
- **3 · Revocar de verdad** — _¿El rol se retiró y las sesiones se cerraron?_<br>Si falla: accesos huérfanos tras el vencimiento.
- **4 · Dejar evidencia** — _¿Se puede demostrar quién tuvo qué y cuándo?_<br>Si falla: no hay trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Pedir con motivo | Sujeto tomado de la autenticación | [Validacion.md#v06](Validacion.md#v06) |
|  | Roles elegibles | [Validacion.md#v12](Validacion.md#v12) |
|  | Aprobación y tarea obligatorias | [Validacion.md#v02](Validacion.md#v02) |
|  | Aprobador distinto del solicitante | [Validacion.md#v07](Validacion.md#v07) |
|  | Duración máxima de la concesión | [Validacion.md#v01](Validacion.md#v01) |
|  | Respuesta de error genérica | [Validacion.md#v13](Validacion.md#v13) |
| 2 · Conceder con vencimiento | Denegación por defecto | [Validacion.md#v04](Validacion.md#v04) |
|  | Renovación con nueva aprobación | [Validacion.md#v11](Validacion.md#v11) |
| 3 · Revocar de verdad | Confirmación de revocación y cierre de sesión | [Validacion.md#v03](Validacion.md#v03) |
|  | Revocación de tokens emitidos | [Validacion.md#v08](Validacion.md#v08) |
|  | Reintentos y alerta ante revocación fallida | [Validacion.md#v09](Validacion.md#v09) |
| 4 · Dejar evidencia | Campos del evento de concesión | [Validacion.md#v10](Validacion.md#v10) |
|  | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Permisos que no vencen](Validacion.md#v01) · [Sesión que sobrevive al rol](Validacion.md#v03) · [Concesión sin aprobación](Validacion.md#v02) · [Autoaprobación](Validacion.md#v07) · [Token que sobrevive al rol](Validacion.md#v08) · [Renovación sin límite](Validacion.md#v11) · [Retiro fallido sin aviso](Validacion.md#v09)

**Fundamentos (NIST SP 800-53 y OWASP, cláusulas leídas):** [NIST SP 800-53 Rev.5 · AC-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-2(2)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-2(6)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [OWASP · Logging Cheat Sheet](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Pedir una duración mayor a la necesaria para la tarea | Duración máxima validada contra la política | Duración máxima de la concesión | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Solicitud a nombre de otra persona | Sujeto tomado de la autenticación, no del cuerpo de la solicitud | Sujeto tomado de la autenticación | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Pedir un rol que la política no prevé para ese sujeto | Solo se conceden roles de la lista elegible | Roles elegibles | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Prolongar la concesión pidiéndola de nuevo sin una nueva aprobación | Toda renovación exige una aprobación nueva | Renovación con nueva aprobación | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Pedir el rol sin tarea o sin aprobación | Tarea y aprobación obligatorias; sin ellas, se rechaza | Aprobación y tarea obligatorias | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F06 | E · Elevación de privilegios | La misma persona pide y aprueba su propia concesión | El aprobador debe ser una persona distinta del solicitante | Aprobador distinto del solicitante | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | El rol sigue asignado o la sesión sigue abierta tras el vencimiento | Revocar el rol, cerrar sesiones y confirmar con el destino; no se da por revocada sin confirmación | Confirmación de revocación y cierre de sesión | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | El retiro falla y nadie se entera | Reintento acotado y alerta; no se da por revocada sin confirmación | Reintentos y alerta ante revocación fallida | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F08 | E · Elevación de privilegios | Un token emitido antes del vencimiento sigue sirviendo después de retirar el rol | Revocar también los tokens emitidos con la concesión | Revocación de tokens emitidos | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta de error genérica | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar quién tuvo qué acceso y cuándo | Evento por concesión, vencimiento y revocación con los campos mínimos | Campos del evento de concesión | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda tokens o credenciales | Excluir credenciales, tokens y contenido de sesión | Datos excluidos del registro | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F09 | E · Elevación de privilegios | El servicio de aprobación no responde y la concesión se da igual | Ante duda, falla o dependencia caída, no se concede | Denegación por defecto | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) por flujo.** F01 (solicitud de una persona no confiable al motor), F06 (aprobación), F02 (concesión al destino), F08 (cierre de sesiones y revocación de tokens), F03 (resultado a la persona) y F04 (eventos al registro) cruzan zonas o llevan identidad o acceso privilegiado. F05 y F07 quedan declarados en «Flujos sin análisis STRIDE».

**Filas que comparten parámetro.** «Aprobación y tarea obligatorias» (V02) respalda una fila de F01 (pedir el rol sin tarea o sin aprobación). «Confirmación de revocación y cierre de sesión» (V03) y «Reintentos y alerta ante revocación fallida» (V09) respaldan las dos filas de F02; antes la fila del retiro que falla citaba solo el primero. «Campos del evento de concesión» (V10) respalda F04 R y «Datos excluidos del registro» (V05), F04 I; antes ambas citaban el mismo parámetro. «Denegación por defecto» (V04) respalda ahora una fila de F06 (el servicio de aprobación no responde); antes no tenía fila.

### Flujos sin análisis STRIDE

| Flujo | Razón declarada en `arquitectura.json` | Riesgo residual |
|---|---|---|
| F05 · validar rol elegible y duración | Ambos extremos están en la zona «Plano de gobierno de acceso»; no cruza un límite ni lleva secretos. La comprobación se analiza en F01 (V01 y V12) | Quien edita la política de roles elegibles cambia lo que se puede conceder; no hay parámetro ni caso sobre esa edición |
| F07 · programar fin de la asignación | Ambos extremos están en la zona «Sistema de destino»; no cruza un límite ni lleva secretos. Que el vencimiento no dispare se analiza en F02 (V03 y V09) | Si el temporizador pierde su estado (reinicio, falla), la asignación puede quedar sin fin; el patrón no parametriza su persistencia |

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Solicitante → Motor JIT | Solicitud autenticada | request_id, subject, role, resource, duration_seconds, task_ref | 🔒 interno | El motor verifica la tarea, el rol pedido, la aprobación, el límite de duración y los conflictos de permisos. |
| F05 | Motor JIT → Política de roles elegibles | Consulta de política | role, duración, justificación | 🔒 interno | Se rechaza un rol no elegible o una duración mayor al máximo |
| F06 | Motor JIT → Aprobador del dueño | Solicitud de aprobación | request_id, rol, recurso | 🔒 interno | El aprobador no puede ser el solicitante |
| F02 | Motor JIT → Sistema de destino | API de administración autenticada | grant_id, subject, role, expires_at | 🔒 interno | El destino confirma la creación y el retiro; las sesiones activas se verifican por separado. |
| F07 | Sistema de destino → Temporizador de revocación | Evento programado | assignment_id, fin | 🔒 interno | Toda asignación tiene fecha de fin |
| F08 | Temporizador de revocación → Sesiones y tokens activos | Revocación | subject, sesiones, tokens | 🔒 interno | Se verifica que no queden sesiones activas con el rol |
| F03 | Motor JIT → Solicitante | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Motor JIT → Registro protegido | Canal de auditoría aprobado | correlation_id, grant_id, subject_ref, decisión, expires_at, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F09 | Aprobador del dueño → Motor JIT | Respuesta del aprobador al servicio de concesión | decisión, aprobador y vencimiento | interno | Si el aprobador no responde, no hay concesión. |
<!-- /atlas:interfaces -->

Ejemplo sintético de una concesión (valores ficticios):

```json
{"grant_id": "G-01", "subject": "<rol-redacted>", "role": "db-admin", "resource": "db-lab", "expires_at": "2030-01-01T00:15:00Z", "reason_code": "INC-0001"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Duración máxima de la concesión | `900 s (15 min)` | Motor JIT | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-2(2): gestionar de forma automática las cuentas temporales y de emergencia, retirándolas o deshabilitándolas pasado un período definido. La guía de AC-2 dice que las cuentas temporales y de emergencia están pensadas para uso de corto plazo. Cobertura parcial: el control habla de cuentas, no de asignaciones de rol, y no da un valor; 900 s es hipótesis de laboratorio (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Aprobación y tarea obligatorias | `requeridas` | Motor JIT | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: permitir solo los accesos que los usuarios necesitan para cumplir las tareas asignadas; respalda la tarea asociada. No habla de aprobaciones (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-2 (e) y guía: exigir aprobaciones para las solicitudes de crear cuentas; la guía añade que los usuarios que requieren privilegios administrativos reciben escrutinio adicional del personal responsable de aprobar esas cuentas y el acceso privilegiado. Cobertura parcial: el control habla de crear cuentas, no de cada concesión de rol (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Confirmación de revocación y cierre de sesión | `requerida` | Sistema de destino | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-2(6), guía: un ejemplo de gestión dinámica de privilegios es la revocación inmediata de privilegios en lugar de exigir que los usuarios cierren y reinicien sus sesiones (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-12: terminar de forma automática una sesión de usuario tras un período definido. Cobertura parcial: ningún control pide confirmar con el destino el retiro del rol; es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Denegación por defecto | `deny` | Motor JIT | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico. Cobertura parcial: no dice qué hacer ante una falla o una dependencia caída; negar es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · sección «Data to exclude»: por lo general no deberían registrarse directamente los tokens de acceso, los valores de identificación de sesión, las contraseñas de autenticación ni las claves de cifrado y otros secretos primarios, sino eliminarse, enmascararse, aplicarles hash o cifrarse. Cobertura parcial: no nombra el contenido de una sesión administrativa (contrastada con la hoja de Logging de OWASP leída el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Sujeto tomado de la autenticación | `el sujeto autenticado` | Motor JIT | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-2: identificar y autenticar de forma única a los usuarios y asociar esa identidad con los procesos que actúan en su nombre. Cobertura parcial: no dice que el sujeto de una solicitud se tome de la autenticación y no del cuerpo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Aprobador distinto del solicitante | `obligatorio` | Motor JIT | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: identificar y documentar las funciones que deben separarse y definir las autorizaciones de acceso que apoyan la separación de funciones. Cobertura parcial: no menciona aprobar una concesión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Roles elegibles | `lista explícita por política` | Motor JIT | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-2 (d): especificar los usuarios autorizados, la pertenencia a grupos y roles y las autorizaciones de acceso de cada cuenta; AC-6: permitir solo los accesos necesarios para las tareas asignadas. Cobertura parcial: ninguno habla de una lista de roles elegibles para una concesión temporal (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
| Renovación con nueva aprobación | `obligatoria` | Motor JIT | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Revocación de tokens emitidos | `con la concesión` | Sistema de destino | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-2(6), guía: la revocación inmediata de privilegios, en lugar de exigir reiniciar las sesiones, es un ejemplo de gestión dinámica de privilegios. Cobertura parcial: no nombra los tokens emitidos; que se revoquen junto con el rol es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Reintentos y alerta ante revocación fallida | `3 reintentos y alerta` | Motor JIT | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Campos del evento de concesión | `identificadores, decisión, motivo y vencimiento` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: el registro debe permitir establecer qué ocurrió, cuándo, dónde, la fuente, el resultado y la identidad asociada. Cobertura parcial: no nombra `correlation_id`, `grant_id`, `reason_code`, `expires_at` ni la versión de política (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Respuesta de error genérica | `sin detalle de la política` | Motor JIT | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Duración máxima de la concesión | AC-2(2) pide retirar o deshabilitar de forma automática las cuentas temporales y de emergencia pasado un período; habla de cuentas, no de asignaciones de rol, y no da un valor. 900 s es hipótesis de laboratorio |
| Aprobación y tarea obligatorias | AC-6 respalda la tarea (accesos necesarios para las tareas asignadas) y no habla de aprobaciones; AC-2 (e) pide aprobaciones para crear cuentas, no para cada concesión de rol. El valor es criterio del patrón |
| Confirmación de revocación y cierre de sesión | La guía de AC-2(6) da como ejemplo la revocación inmediata de privilegios en lugar de exigir reiniciar sesiones; AC-12 pide terminar sesiones tras un período. Ningún control pide confirmar con el destino el retiro del rol |
| Denegación por defecto | AC-3 pide hacer cumplir las autorizaciones aprobadas; no dice qué hacer ante una falla. Negar es criterio del patrón |
| Datos excluidos del registro | La hoja de Logging nombra tokens de acceso, identificadores de sesión, contraseñas y claves; no nombra el contenido de una sesión administrativa. Antes se citaba AU-3, que dice qué incluir y no qué excluir. Uso de la hoja sujeto a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md) |
| Sujeto tomado de la autenticación | IA-2 pide identificar y autenticar a los usuarios y asociar esa identidad con sus procesos; no habla del sujeto de una solicitud |
| Aprobador distinto del solicitante | AC-5 respalda separar funciones; no menciona aprobar una concesión |
| Roles elegibles | AC-2 (d) pide especificar la pertenencia a roles y AC-6 los accesos necesarios; ninguno habla de una lista de roles elegibles |
| Renovación con nueva aprobación | **Hipótesis.** Ninguna fuente leída dice cómo renovar una concesión temporal |
| Revocación de tokens emitidos | La guía de AC-2(6) habla de revocación inmediata de privilegios; no nombra tokens. Revocarlos con el rol es criterio del patrón |
| Reintentos y alerta ante revocación fallida | **Hipótesis.** Ninguna fuente leída fija reintentos ni alerta para un retiro fallido; 3 reintentos es hipótesis de laboratorio |
| Campos del evento de concesión | AU-3 pide tipo, cuándo, dónde, fuente, resultado e identidad; no nombra `grant_id`, `correlation_id`, `reason_code`, `expires_at` ni la versión de política |
| Respuesta de error genérica | **Hipótesis.** Ninguna fuente registrada dice qué mostrar a quien pide la concesión |

Quedan tres hipótesis declaradas: «Renovación con nueva aprobación», «Reintentos y alerta ante revocación fallida» y «Respuesta de error genérica». Los demás parámetros tienen una cláusula leída con la cobertura parcial dicha en la cita; los valores numéricos (900 s, 3 reintentos) siguen siendo hipótesis de laboratorio.

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Duración máxima de la concesión | `900 s (15 min)` | duración máxima corta, justificada por la tarea; renovable solo con nueva aprobación | Permisos que viven horas o días y se convierten en permanentes de hecho. | Tareas largas se interrumpen y se pide la renovación una y otra vez, lo que empuja a pedir más tiempo del necesario. | V01 |
| Aprobación y tarea obligatorias | `requeridas` | toda concesión lleva tarea asociada y aprobación acorde a su riesgo; sin ellas, se rechaza | Concesiones sin motivo ni responsable. | Aprobaciones lentas retrasan incidentes; se compensa con una vía de emergencia auditada. | V02 |
| Confirmación de revocación y cierre de sesión | `requerida` | el motor no da por revocada una concesión hasta que el destino confirma el retiro del rol y las sesiones abiertas se cerraron | Rol o sesión huérfanos que sobreviven al vencimiento. | Cerrar sesiones de golpe puede cortar trabajo en curso; se avisa antes del vencimiento. | V03 |
| Denegación por defecto | `deny` | ante duda, falla o dependencia caída, no se concede | Una caída del motor deja pasar solicitudes. | Más rechazos legítimos en una caída; se mitiga con una vía de emergencia auditada. | V04 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido de sesión | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
| Sujeto tomado de la autenticación | `el sujeto autenticado` | el sujeto de la concesión es el de la sesión autenticada; el sujeto que venga en el cuerpo se ignora o se rechaza | Una persona pide un rol a nombre de otra y deja la concesión y el rastro en una identidad ajena. | Quien pide en nombre de un equipo necesita un flujo propio de delegación. | V06 |
| Aprobador distinto del solicitante | `obligatorio` | quien aprueba es una persona distinta de quien solicita | Una persona se concede a sí misma un permiso elevado. | Equipos pequeños sin otro aprobador disponible retrasan la tarea; se define un delegado. | V07 |
| Roles elegibles | `lista explícita por política` | solo se conceden los roles de una lista elegible definida por la política | Se pide y se concede cualquier rol del destino, incluso uno que nunca se previó como temporal. | Un rol nuevo exige actualizar la política antes de poder concederse. | V12 |
| Renovación con nueva aprobación | `obligatoria` | una concesión se extiende solo con una solicitud y una aprobación nuevas; no se prolonga en silencio | Una concesión de 15 minutos se renueva sin límite con la aprobación original y se vuelve permanente de hecho. | Una tarea larga se interrumpe mientras se espera la nueva aprobación. | V11 |
| Revocación de tokens emitidos | `con la concesión` | al retirar el rol se revocan los tokens emitidos con él y el destino deja de aceptarlos | Un token obtenido antes del vencimiento sigue dando el acceso elevado. | Revocar tokens corta el trabajo en curso de las aplicaciones que los usan. | V08 |
| Reintentos y alerta ante revocación fallida | `3 reintentos y alerta` | si el destino no confirma, se reintenta hasta 3 veces y, si sigue sin confirmar, se alerta y la concesión queda como no revocada | Un retiro que falla pasa inadvertido y el rol queda asignado. | Demasiados reintentos cargan al destino cuando ya está degradado. | V09 |
| Campos del evento de concesión | `identificadores, decisión, motivo y vencimiento` | cada concesión, vencimiento y revocación lleva timestamp, correlation_id, grant_id, subject_ref, decision, reason_code, expires_at y policy_version | No se puede reconstruir quién tuvo qué acceso ni cuándo se retiró. | Más volumen de registro; se acota con la exclusión de credenciales. | V10 |
| Respuesta de error genérica | `sin detalle de la política` | la persona recibe un mensaje único de solicitud rechazada; el motivo detallado va al registro | La respuesta le dice a quien prueba qué falta (tarea, aprobación, rol elegible, duración) para pasar. | Quien pide la concesión no sabe por qué se rechazó y consulta al aprobador o a soporte. | V13 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Motor JIT | [Duración, aprobación y política por defecto](config.yaml) | [Duración máxima de la concesión](Validacion.md#v01)<br>[Aprobación y tarea obligatorias](Validacion.md#v02)<br>[Denegación por defecto](Validacion.md#v04)<br>[Sujeto de la solicitud](Validacion.md#v06)<br>[Autoaprobación](Validacion.md#v07)<br>[Retiro que falla](Validacion.md#v09)<br>[Renovación en silencio](Validacion.md#v11)<br>[Rol no elegible](Validacion.md#v12)<br>[Error genérico](Validacion.md#v13) |
| Sistema de destino | [Retiro de rol y sesiones](config.yaml) | [Confirmación de revocación y cierre de sesión](Validacion.md#v03)<br>[Token emitido antes del vencimiento](Validacion.md#v08) |
| Registro protegido | [Campos y exclusiones](config.yaml) | [Datos excluidos del registro](Validacion.md#v05)<br>[Campos del evento de concesión](Validacion.md#v10) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado sin conexión el 2026-12-22: 34 verificaciones pasan (17 reglas, 13 de parámetro a caso y 4 de coherencia). En copias con un valor relajado cada vez (`jit.max_duration_seconds`, `approval_required`, `task_required`, `default`, `subject_from_auth`, `approver_must_differ`, `eligible_roles`, `renewal_requires_approval`, `generic_error_to_user`, `revocation.confirmation_required`, `close_active_sessions`, `revoke_tokens`, `retry_max`, `alert_on_failure`, `audit.exclude` y `audit.fields` con `credentials` agregado y sin los campos mínimos), una regla falla por cada modificación, diecisiete en total. |
| [`pruebas/test_motor_simulado.py`](pruebas/test_motor_simulado.py) | Escrito a mano, no generado. Levanta un motor JIT y un sistema de destino simulados en 127.0.0.1, con aprobaciones, roles, sesiones y tokens en memoria, que leen `config.yaml`; la identidad autenticada es un campo de la solicitud y el reloj lo mueve la prueba. Comprueba por HTTP el criterio de V01 a V13; cada prueba exige que las variantes defectuosas (duración sin tope, sin aprobación o sin tarea, sesiones sin cerrar, revocación sin confirmación, concesión por defecto, credenciales en el registro, sujeto tomado del cuerpo, autoaprobación, tokens sin revocar, un solo intento o sin alerta, evento incompleto, renovación sin aprobación, cualquier rol, error con detalle) incumplan el criterio. | Ejecutado sin conexión el 2026-12-22: 13 pruebas pasan (el conjunto conforme cumple y cada defectuoso incumple). No prueba ningún producto de acceso temporal ni un destino real. |

Casos que siguen en parte manuales contra un entorno real (modo «Parcial»): el retiro real de un rol y el cierre real de sesiones y tokens en un destino (V03 y V08), la caída real del servicio de aprobación (V04) y el almacén y el registro reales (V05 y V10). No se ejecutó nada contra un entorno real.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_motor_simulado.py -v   # offline, motor y destino simulados en 127.0.0.1
```

## Operación y escenarios de fallo

- Destino no disponible al vencer: reintentar con límite y alertar; no se da por revocada sin confirmación.
- Motor caído: sin concesiones nuevas; la vía de emergencia es explícita, auditada y de corta duración.
- Tarea que se extiende: nueva solicitud con aprobación; no se prolonga en silencio (V11).
- Destino sin confirmar el retiro: reintentos acotados, alerta y concesión marcada como no revocada (V09).
- Autoaprobación o aprobador no disponible: se rechaza; el patrón no define un delegado (V07).
- Registro no disponible: no se concede acceso elevado sin evidencia.

## Riesgo residual y límites

- **Sesiones ya abiertas:** el cierre depende de que el destino lo soporte; la guía de AC-2(6) habla de revocar privilegios sin reiniciar sesiones, pero el patrón no sabe si un destino concreto lo logra. V03 y V08 solo prueban el cierre en un destino simulado.
- **Tokens que el destino no puede revocar:** si el destino no ofrece cómo invalidar un token ya emitido, solo queda esperar su vencimiento; el patrón no modela esa vigencia.
- **Flujos sin análisis STRIDE:** F05 y F07 (sección «Flujos sin análisis STRIDE»). Quien edita la política de roles elegibles no tiene parámetro ni caso, y el estado del temporizador de vencimiento no se modela.
- **Tres hipótesis declaradas:** «Renovación con nueva aprobación», «Reintentos y alerta ante revocación fallida» y «Respuesta de error genérica» no tienen cláusula en las fuentes leídas.
- **Vía de emergencia:** la denegación por defecto la menciona como compensación, pero este patrón no la modela; AC-2 advierte que las cuentas de emergencia pueden saltarse la autorización normal.
- **Acceso privilegiado intermediado:** queda en otro patrón («Sesión administrativa intermediada por PAM»); este no graba sesiones.
- **Marcos:** NIST SP 800-53 contrastado con OSCAL 5.2.0 y la hoja de Logging de OWASP con su texto, el 2026-12-22. OWASP API Security no aplica: el patrón no es una API. La hoja de Logging está sujeta a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md).
- **Valores:** 900 s y 3 reintentos son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real.
- **`Baseline.md` y `contrato.json`:** son el material original; no se alinearon con `arquitectura.json` para no romper sus enlaces e IDs.

## Adopción

1. Definir los roles elevados y su duración máxima por riesgo.
2. Conectar el motor al sistema de aprobación y al de destino.
3. Implementar la confirmación de retiro y el cierre de sesión.
4. Medir concesiones vencidas sin confirmación.
5. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-2 (declaración y guía), AC-2(2), AC-2(6), AC-3, AC-5, AC-6, AC-12, IA-2 y AU-3. Texto y guía contrastados con el catálogo OSCAL 5.2.0. Ningún control habla de concesiones temporales de rol ni pide confirmar el retiro con el destino; AC-2(2) habla de cuentas; AC-3 no dice qué hacer ante una falla. Cobertura parcial dicha en cada cita.
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): «Data to exclude». Uso sujeto a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md).
- [OSA SP-037 Privileged User Management](../../../../osa/patterns/sp-037.md): la tarjeta incluye el acceso just-in-time en su alcance y lista amenazas con sus controles NIST, sin cláusulas. Correspondencia: T-PUM-003 (escalada por roles mal configurados; AC-06, CA-02, CM-02, AC-02) y T-PUM-009 (escalada por encadenar roles o política mal configurada; AC-02, AC-06, SA-09, CA-07) con «Roles elegibles» (V12) y «Aprobación y tarea obligatorias» (V02), en parte; T-PUM-005 (abuso por administradores; entre otros AC-12, AU-03, AU-12, AU-06, PM-12 y AC-05) con «Aprobador distinto del solicitante» (V07), «Campos del evento de concesión» (V10) y «Duración máxima de la concesión» (V01), en parte; T-PUM-011 (cuentas privilegiadas huérfanas tras la salida de una persona; AC-02, PS-04, PS-05, IA-04) con la revocación al vencer (V03), en parte, porque la amenaza es la salida de personal y no el vencimiento. OSA no trata la revocación de tokens, la renovación, los reintentos de retiro, el sujeto tomado de la autenticación ni el error genérico: «Revocación de tokens emitidos» (V08), «Renovación con nueva aprobación» (V11), «Reintentos y alerta ante revocación fallida» (V09), «Sujeto tomado de la autenticación» (V06) y «Respuesta de error genérica» (V13) no tienen respaldo en OSA. Correspondencias orientativas.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
