# Aprovisionamiento y baja SCIM

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución contra entornos reales. Las altas y bajas parten de la fuente autoritativa de personas y se propagan a las aplicaciones por SCIM; la baja solo cuenta cuando la cuenta y las sesiones quedaron cerradas. No prescribe un producto de gestión de identidades.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-22, citas de NIST SP 800-53 (catálogo OSCAL 5.2.0), RFC 7643 y 7644 y la hoja de Logging de OWASP leídas contra su texto por un agente (ola 2, tanda 3); sin revisión humana ni revisión independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Evento de alta, cambio o baja, orquestación, propagación SCIM, reconciliación, revocación de sesiones y registro |
| Fuera de alcance | Autenticación, autorización fina y gobierno de accesos (recertificación) |

## Aplicabilidad

**Úsalo cuando:** las cuentas se crean y se dan de baja a mano en cada aplicación y hay ex empleados con cuentas activas.

**No lo uses (o adáptalo) cuando:** hay pocas aplicaciones y personas, y el control manual con revisión periódica es suficiente y está evidenciado.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Una persona deja la empresa un viernes. RR. HH. la da de baja en el sistema de personal, pero la baja en la aplicación de facturación depende de un correo que nadie lee. Tres meses después, esa cuenta sigue activa y alguien la usa desde fuera de la organización.

**La idea.** La fuente autoritativa de personas emite un evento con identificador único. El orquestador lo verifica, evita procesarlo dos veces y lo propaga por SCIM a cada aplicación. La baja se considera completa solo cuando la aplicación confirma y las sesiones se revocaron; una reconciliación periódica detecta cuentas que no deberían existir.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. La fuente de personas informa un evento**

Alta, cambio o baja llegan firmados desde la fuente autoritativa.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph RH["Fuente autoritativa de personas<br/>&nbsp;"]
  A["👤 Fuente autoritativa de personas<br/>autoritativa, pero externa"]
 end
 subgraph IAM["Orquestador IAM<br/>&nbsp;"]
  B["🛡️ Orquestador IAM<br/>origen, orden, idempotencia"]
 end
 A -->|"F01 · evento de alta, cambio o baja 🔒"| B
 B -->|"F03 · resultado"| A
 style RH fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style IAM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Fuente autoritativa de personas → Orquestador IAM | Evento autenticado y reconciliación | person_id, event_id, employment_status, effective_at | 🔒 interno; datos personales mínimos | El orquestador verifica el origen, el orden de los eventos, la identidad única y el mapeo de cuenta. |
| F03 | Orquestador IAM → Fuente autoritativa de personas | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. El orquestador aplica las reglas**

Reglas por evento; los cambios sensibles piden aprobación.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph IAM["Orquestador IAM<br/>&nbsp;"]
  B["🛡️ Orquestador IAM<br/>origen, orden, idempotencia"]
  REG[/"📋 Reglas de ciclo de vida<br/>entrada · cambio · baja"/]
  APR{{"✅ Aprobación de cambios sensibles"}}
 end
 B -->|"F05 · resolver reglas del evento"| REG
 B -->|"F06 · cambio sensible: pedir aprobación"| APR
 style IAM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Orquestador IAM → Reglas de ciclo de vida | Consulta de reglas | evento, atributos, aplicaciones | 🔒 interno | Un evento sin regla no se ejecuta |
| F06 | Orquestador IAM → Aprobación de cambios sensibles | Solicitud de aprobación | person_ref, cambio | 🔒 interno | La aprobación la da un rol distinto al solicitante |

**3. Se provisiona y se da de baja en cada aplicación**

Operaciones SCIM; en la baja también se cierran sesiones y tokens.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph IAM["Orquestador IAM<br/>&nbsp;"]
  B["🛡️ Orquestador IAM<br/>origen, orden, idempotencia"]
  REC["⏱ Reloj de reconciliación"]
 end
 subgraph APP["Aplicaciones (SCIM)<br/>&nbsp;"]
  C[("⚙️ Aplicación SCIM<br/>cuenta y sesiones")]
  SES[("🔌 Sesiones y tokens activos")]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · cambio en la cuenta por SCIM 🔒"| C
 C -->|"F07 · bloquear sesiones y tokens en la baja"| SES
 B -.->|"F04 · decisión y correlación"| L
 B -->|"F08 · programar reconciliación"| REC
 REC -->|"F09 · cuentas fuera de la fuente"| B
 style IAM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style APP fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
 linkStyle 4 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Orquestador IAM → Aplicación SCIM | HTTPS SCIM PATCH sobre el usuario | op, path, value, externalId | 🔒 confidencial (identidad de persona) | El proveedor SCIM autentica al cliente y verifica el recurso; el orquestador confirma la baja y la revocación de sesiones. |
| F07 | Aplicación SCIM → Sesiones y tokens activos | Revocación | subject, sesiones | 🔒 interno | La baja se verifica por aplicación |
| F04 | Orquestador IAM → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F08 | Orquestador IAM → Reloj de reconciliación | Agenda interna | periodo y fuente de identidad | interno | La reconciliación corre aunque no llegue un evento de baja. |
| F09 | Reloj de reconciliación → Orquestador IAM | Resultado de la comparación | cuentas presentes en el destino y ausentes en la fuente | interno | Una cuenta que la fuente ya no tiene se confirma dada de baja. |

_Zonas: 🟨 Gobierno y decisión · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F09 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Fuente autoritativa de personas<br/>autoritativa, pero externa
 participant n_B as 🛡️ Orquestador IAM<br/>origen, orden, idempotencia
 participant n_REG as 📋 Reglas de ciclo de vida<br/>entrada · cambio · baja
 participant n_APR as ✅ Aprobación de cambios sensibles
 participant n_REC as ⏱ Reloj de reconciliación
 participant n_C as ⚙️ Aplicación SCIM<br/>cuenta y sesiones
 participant n_SES as 🔌 Sesiones y tokens activos
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. La fuente de personas informa un evento
 n_A->>n_B: F01 · evento de alta, cambio o baja 🔒
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_APR: 2. El orquestador aplica las reglas
 n_B->>n_REG: F05 · resolver reglas del evento
 n_B->>n_APR: F06 · cambio sensible: pedir aprobación
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se provisiona y se da de baja en cada aplicación
 n_B->>n_C: F02 · cambio en la cuenta por SCIM 🔒
 n_C->>n_SES: F07 · bloquear sesiones y tokens en la baja
 n_B-->>n_L: F04 · decisión y correlación
 n_B->>n_REC: F08 · programar reconciliación
 n_REC->>n_B: F09 · cuentas fuera de la fuente
 end
```
<!-- /atlas:secuencia -->

## El recorrido de un evento de baja

La fuente autoritativa envía un evento firmado con identificador y fecha efectiva. El orquestador verifica la firma, descarta un evento ya aplicado o con fecha efectiva anterior a la del último aplicado a esa persona, y pide la aprobación de otro rol si el cambio es sensible. Luego pide a cada aplicación, por SCIM sobre TLS 1.2 o superior y con un token de vida limitada, que deshabilite la cuenta. Con «active» en falso la cuenta queda suspendida, pero RFC 7643 deja el significado de «active» al proveedor y no habla de sesiones: por eso el orquestador lee el recurso para confirmar la baja, revoca las sesiones y los tokens como paso aparte y, si la aplicación falla, reintenta un número acotado de veces y alerta. Una reconciliación periódica deshabilita las cuentas sin persona activa. Cada decisión queda en el registro sin credenciales ni tokens y cualquier rechazo recibe el mismo mensaje. Los controles de cada etapa:

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Evento confiable"]
  direction TB
  sp1[" "]:::sep
  c1_1["Autenticación de la fuente de eventos"]:::ctl
  c1_2["Idempotencia por identificador de evento"]:::ctl
  c1_3["Aprobación de cambios sensibles"]:::ctl
  c1_4["Respuesta de error genérica"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3 ~~~ c1_4
 end
 subgraph S2["2 · Propagar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Autenticación del cliente SCIM"]:::ctl
  c2_2["Canal cifrado en SCIM"]:::ctl
  c2_3["Confirmación de la baja"]:::ctl
  c2_4["Reintentos acotados y alerta ante fallo"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3 ~~~ c2_4
 end
 subgraph S3["3 · Cerrar sesiones"]
  direction TB
  sp3[" "]:::sep
  c3_1["Revocación de sesiones separada"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Reconciliar y registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Reconciliación obligatoria"]:::ctl
  c4_2["Campos del evento de decisión"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c1_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c2_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/Validacion.md#v05" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Cuenta de ex empleado activa"]:::amen
  g1_2["Reactivación por evento repetido"]:::amen
  g1_3["Evento falso de la fuente"]:::amen
  g1_4["Petición SCIM no autenticada"]:::amen
  g1_5["Sesión que sobrevive a la baja"]:::amen
  g1_6["Cuentas huérfanas"]:::amen
  g1_7["Baja fallida sin aviso"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7
 end
 subgraph G2["Fundamentos (NIST SP 800-53, RFC 7643 y 7644, hoja de Logging de OWASP; cláusulas leídas)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["IETF RFC 7644 · 2, 3.6, 7.2, 7.4 y RFC 7643 · 4.1.1"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-2"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AC-2(3)"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · PS-4"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_7["OWASP · Logging Cheat Sheet"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Evento confiable** — _¿El evento viene de la fuente y no se repite?_<br>Si falla: bajas falsas o reactivaciones.
- **2 · Propagar** — _¿Cada aplicación aplicó el cambio?_<br>Si falla: cuentas sin dar de baja.
- **3 · Cerrar sesiones** — _¿Las sesiones se revocaron?_<br>Si falla: acceso residual.
- **4 · Reconciliar y registrar** — _¿Hay cuentas que no deberían existir?_<br>Si falla: cuentas huérfanas.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Evento confiable | Autenticación de la fuente de eventos | [Validacion.md#v06](Validacion.md#v06) |
|  | Idempotencia por identificador de evento | [Validacion.md#v01](Validacion.md#v01) |
|  | Aprobación de cambios sensibles | [Validacion.md#v10](Validacion.md#v10) |
|  | Respuesta de error genérica | [Validacion.md#v12](Validacion.md#v12) |
| 2 · Propagar | Autenticación del cliente SCIM | [Validacion.md#v07](Validacion.md#v07) |
|  | Canal cifrado en SCIM | [Validacion.md#v08](Validacion.md#v08) |
|  | Confirmación de la baja | [Validacion.md#v04](Validacion.md#v04) |
|  | Reintentos acotados y alerta ante fallo | [Validacion.md#v09](Validacion.md#v09) |
| 3 · Cerrar sesiones | Revocación de sesiones separada | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Reconciliar y registrar | Reconciliación obligatoria | [Validacion.md#v02](Validacion.md#v02) |
|  | Campos del evento de decisión | [Validacion.md#v11](Validacion.md#v11) |
|  | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Cuenta de ex empleado activa](Validacion.md#v04) · [Reactivación por evento repetido](Validacion.md#v01) · [Evento falso de la fuente](Validacion.md#v06) · [Petición SCIM no autenticada](Validacion.md#v07) · [Sesión que sobrevive a la baja](Validacion.md#v03) · [Cuentas huérfanas](Validacion.md#v02) · [Baja fallida sin aviso](Validacion.md#v09)

**Fundamentos (NIST SP 800-53, RFC 7643 y 7644, hoja de Logging de OWASP; cláusulas leídas):** [IETF RFC 7644 · 2, 3.6, 7.2, 7.4 y RFC 7643 · 4.1.1](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-2(3)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PS-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [OWASP · Logging Cheat Sheet](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Un evento duplicado o fuera de orden reactiva a una persona dada de baja | Idempotencia por identificador del evento y orden por fecha efectiva | Idempotencia por identificador de evento | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Un evento falso da de alta o de baja cuentas | Autenticar la fuente y verificar la integridad del evento | Autenticación de la fuente de eventos | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F06 | E · Elevación de privilegios | El solicitante de un cambio sensible lo aprueba él mismo o se aplica sin aprobación | La aprobación la da un rol distinto al solicitante | Aprobación de cambios sensibles | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F02 | S · Suplantación | Una petición SCIM falsa o con un token robado o vencido crea, modifica o da de baja cuentas | Autenticar al cliente SCIM con un token de vida limitada | Autenticación del cliente SCIM | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F02 | I · Divulgación de información | Los datos de la persona viajan sin cifrar hacia la aplicación | TLS obligatorio en la comunicación SCIM | Canal cifrado en SCIM | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | La aplicación responde con error a la baja y nadie se entera | Reintento acotado y alerta cuando se agotan | Reintentos acotados y alerta ante fallo | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | La cuenta se deshabilita pero las sesiones y los tokens siguen abiertos | Revocar sesiones y tokens como paso explícito y verificado | Revocación de sesiones separada | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta de error genérica | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar cuándo se dio de baja a una persona y en qué aplicaciones | Evento correlacionado por decisión con los campos mínimos | Campos del evento de decisión | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales, tokens y contenido de sesión | Datos excluidos del registro | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F08 | E · Elevación de privilegios | Una cuenta sin persona activa sobrevive porque la baja falló o nunca se envió | Reconciliación periódica con la fuente autoritativa | Reconciliación obligatoria | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F09 | E · Elevación de privilegios | Se declara completa una baja que la aplicación no aplicó | Confirmar la baja leyendo el recurso en la aplicación | Confirmación de la baja | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) por flujo.** F01 (evento de la fuente), F06 (aprobación), F02 (SCIM), F07 (sesiones), F03 (resultado) y F04 (registro) tienen filas. F05 queda declarado en «Flujos sin análisis STRIDE».

**Cambios respecto de la versión anterior.** F05, F06 y F07 no tenían análisis ni declaración. La fila «evento falso» de F01 citaba «Reconciliación obligatoria», que no autentica eventos; ahora usa «Autenticación de la fuente de eventos». La fila de sesiones abiertas pasó de F02 a F07, el flujo que las revoca. F02 pasa de dos a cinco filas: suplantación del cliente SCIM (V07), datos sin cifrar (V08), baja declarada sin aplicarse (V04), error sin aviso (V09, con el parámetro de reintentos y alerta, que antes figuraba bajo «Reconciliación obligatoria» sin respaldarlo) y cuenta huérfana (V02).

**Filas que comparten parámetro.** «Datos excluidos del registro» (V05) respalda solo F04 I; antes respaldaba también F03 y F04 R. «Campos del evento de decisión» (V11) respalda F04 R y «Respuesta de error genérica» (V12), F03 I.

### Flujos sin análisis STRIDE

| Flujo | Razón declarada en `arquitectura.json` | Riesgo residual |
|---|---|---|
| F05 · resolver reglas del evento | Ambos extremos están en la zona «Orquestador IAM»: el flujo no cruza un límite de confianza, consulta las reglas del ciclo de vida y no lleva secretos | Quien edita las reglas cambia qué hace el orquestador con cada evento; el patrón no parametriza esa edición ni prueba que un evento sin regla no se ejecute |

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Fuente autoritativa de personas → Orquestador IAM | Evento autenticado y reconciliación | person_id, event_id, employment_status, effective_at | 🔒 interno; datos personales mínimos | El orquestador verifica el origen, el orden de los eventos, la identidad única y el mapeo de cuenta. |
| F05 | Orquestador IAM → Reglas de ciclo de vida | Consulta de reglas | evento, atributos, aplicaciones | 🔒 interno | Un evento sin regla no se ejecuta |
| F06 | Orquestador IAM → Aprobación de cambios sensibles | Solicitud de aprobación | person_ref, cambio | 🔒 interno | La aprobación la da un rol distinto al solicitante |
| F02 | Orquestador IAM → Aplicación SCIM | HTTPS SCIM PATCH sobre el usuario | op, path, value, externalId | 🔒 confidencial (identidad de persona) | El proveedor SCIM autentica al cliente y verifica el recurso; el orquestador confirma la baja y la revocación de sesiones. |
| F07 | Aplicación SCIM → Sesiones y tokens activos | Revocación | subject, sesiones | 🔒 interno | La baja se verifica por aplicación |
| F03 | Orquestador IAM → Fuente autoritativa de personas | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Orquestador IAM → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F08 | Orquestador IAM → Reloj de reconciliación | Agenda interna | periodo y fuente de identidad | interno | La reconciliación corre aunque no llegue un evento de baja. |
| F09 | Reloj de reconciliación → Orquestador IAM | Resultado de la comparación | cuentas presentes en el destino y ausentes en la fuente | interno | Una cuenta que la fuente ya no tiene se confirma dada de baja. |
<!-- /atlas:interfaces -->

Ejemplo sintético de un evento de baja (valores ficticios):

```json
{"person_id": "P-01", "event_id": "E-0001", "employment_status": "terminated", "effective_at": "2030-01-01T18:00:00Z"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Idempotencia por identificador de evento | `obligatoria, con orden por fecha efectiva` | Orquestador IAM | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V01 |
| Reconciliación obligatoria | `periódica, cada 24 h` | Orquestador IAM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-2(3): deshabilitar las cuentas dentro de un plazo definido por la organización cuando ya no estén asociadas a un usuario o individuo, entre otros casos; AC-2: revisar las cuentas para comprobar que cumplen los requisitos de gestión. Cobertura parcial: ninguno nombra la comparación con una fuente autoritativa; el intervalo de 24 horas es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Revocación de sesiones separada | `explícita y verificada` | Aplicación SCIM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PS-4: al terminar el empleo de una persona, deshabilitar su acceso al sistema y terminar o revocar los autenticadores y credenciales asociados. Cobertura parcial: no nombra sesiones ni tokens; AC-12 trata la terminación automática de sesiones tras un período o ante eventos, no tras deshabilitar una cuenta (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [IETF RFC 7643 (SCIM, esquema)](https://www.rfc-editor.org/rfc/rfc7643.html#section-4.1.1) · sección 4.1.1: «active» indica el estado administrativo del usuario y su significado definitivo lo determina el proveedor de servicio; el ejemplo típico es que «false» implica que la cuenta está suspendida. No dice que se cierren las sesiones, y por eso el patrón las revoca aparte (contrastada con el texto del RFC, leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Confirmación de la baja | `lectura del recurso tras la baja` | Orquestador IAM | [IETF RFC 7644 (SCIM, protocolo)](https://www.rfc-editor.org/rfc/rfc7644.html#section-3.6) · sección 3.6: tras un DELETE el proveedor puede no borrar el recurso pero debe devolver 404 en todas las operaciones sobre él; RFC 7643, sección 4.1.1: «active» en falso indica cuenta suspendida. Cobertura parcial: ninguno exige que el cliente confirme; leer el recurso y exigir 404 o «active» en falso es criterio del patrón (contrastada con el texto del RFC, leído el 2026-12-23); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PS-4: deshabilitar el acceso al terminar el empleo. Cobertura parcial: no dice cómo comprobar que se deshabilitó (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales, tokens y contenido de sesión` | Registro protegido | [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · sección «Data to exclude»: por lo general no deberían registrarse directamente los valores de identificación de sesión, los tokens de acceso ni las contraseñas de autenticación, sino eliminarse, enmascararse, aplicarles hash o cifrarse. Cobertura parcial: no nombra los atributos de una persona (contrastada con la hoja de Logging de OWASP leída el 2026-12-22); [IETF RFC 7644 (SCIM, protocolo)](https://www.rfc-editor.org/rfc/rfc7644.html#section-7.2) · sección 7.2: los recursos SCIM contienen información sensible, incluidas contraseñas; sección 7.5.1: aplicar las consideraciones de privacidad de RFC 7643. Cobertura parcial: no habla del registro (contrastada con el texto del RFC, leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Autenticación de la fuente de eventos | `evento firmado por la fuente` | Orquestador IAM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-9: identificar y autenticar de forma única los servicios antes de establecer comunicaciones; la guía incluye entre los métodos la firma de información o de código y las firmas electrónicas que indican el origen de los servicios. Cobertura parcial: no habla de eventos de ciclo de vida ni de firmar cada evento; que el evento venga firmado y se rechace el que no verifica es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Autenticación del cliente SCIM | `token de vida limitada sobre TLS` | Aplicación SCIM | [IETF RFC 7644 (SCIM, protocolo)](https://www.rfc-editor.org/rfc/rfc7644.html#section-2) · sección 2: el proveedor SCIM debe poder asociar al cliente autenticado con una política de control de acceso; sección 7.4: los tokens bearer deben tener una vida limitada y contener entropía suficiente, y deben intercambiarse por TLS. Cobertura parcial: no fija el valor de la vida; 1 hora es hipótesis de laboratorio (contrastada con el texto del RFC, leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Canal cifrado en SCIM | `TLS 1.2 o superior` | Aplicación SCIM | [IETF RFC 7644 (SCIM, protocolo)](https://www.rfc-editor.org/rfc/rfc7644.html#section-7.2) · sección 7.2: los clientes y los proveedores SCIM deben exigir un mecanismo de seguridad en la capa de transporte; el proveedor debe soportar TLS 1.2 y el cliente debe comprobar la identidad del servidor. Cobertura parcial: la especificación exige que el proveedor soporte TLS 1.2 y permite otros mecanismos de transporte; no fija un mínimo ni prohíbe versiones anteriores. Aceptar solo TLS 1.2 o superior es criterio del patrón (contrastada con el texto del RFC, leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Reintentos acotados y alerta ante fallo | `hasta 5 reintentos y alerta` | Orquestador IAM | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Aprobación de cambios sensibles | `por un rol distinto al solicitante` | Orquestador IAM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: identificar y documentar los deberes que requieren separación y definir autorizaciones de acceso que la respalden; AC-2: exigir aprobaciones para las solicitudes de creación de cuentas. Cobertura parcial: ninguno define qué cambios son sensibles ni exige que el aprobador sea otro rol en el flujo de aprovisionamiento (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Campos del evento de decisión | `identificadores, decisión, motivo y versión de la política` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: el registro debe permitir establecer qué ocurrió, cuándo, dónde, la fuente, el resultado y la identidad asociada. Cobertura parcial: no nombra `event_id`, `person_ref`, `reason_code` ni la versión de política (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
| Respuesta de error genérica | `sin detalle de la validación` | Orquestador IAM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error que den la información necesaria para las acciones correctivas sin revelar información que pueda explotarse, y mostrarlos solo a los destinatarios definidos; la guía cita como información explotable los detalles de implementación. Cobertura parcial: no habla de eventos de aprovisionamiento ni de un único mensaje de rechazo; ese mensaje único y el motivo detallado en el registro son criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

| Parámetro | Qué se leyó y qué falta |
|---|---|
| Idempotencia por identificador de evento | **Hipótesis.** RFC 7644 no trata la idempotencia de eventos y AC-2, citado antes, no la respalda. El valor (identificador único y orden por fecha efectiva) es criterio del patrón |
| Autenticación de la fuente de eventos | **Hipótesis.** RFC 7644 trata la autenticación del cliente SCIM, no la de la fuente de personas. Antes, esta amenaza se atribuía a «Reconciliación obligatoria» |
| Reconciliación obligatoria | AC-2(3) pide deshabilitar cuentas ya no asociadas a un usuario dentro de un plazo definido por la organización y AC-2 pide revisar las cuentas. Ninguno nombra la comparación con una fuente autoritativa; las 24 horas son criterio del patrón |
| Revocación de sesiones separada | PS-4 pide deshabilitar el acceso y terminar o revocar autenticadores y credenciales. RFC 7643 (4.1.1) deja el significado de «active» al proveedor y no habla de sesiones. AC-12, citado antes, trata la terminación de sesiones tras un período o ante eventos y no tras deshabilitar una cuenta |
| Confirmación de la baja | RFC 7644 (3.6) exige 404 en las operaciones sobre un recurso borrado y RFC 7643 describe «active» en falso como cuenta suspendida. Ninguno exige que el cliente confirme; leer el recurso es criterio del patrón |
| Autenticación del cliente SCIM | RFC 7644 (2) pide asociar al cliente autenticado con una política de acceso y (7.4) tokens de vida limitada con entropía suficiente. No da un valor de vida; 1 hora es hipótesis de laboratorio |
| Canal cifrado en SCIM | RFC 7644 (7.2): exigir TLS, que el proveedor soporte TLS 1.2 (puede soportar otros mecanismos) y verificar la identidad del servidor. No fija un mínimo ni prohíbe versiones anteriores: aceptar solo TLS 1.2 o superior es criterio del patrón |
| Reintentos acotados y alerta ante fallo | **Hipótesis.** Ninguna fuente leída trata los reintentos ni las alertas; 5 reintentos es criterio de laboratorio |
| Aprobación de cambios sensibles | AC-5 pide documentar los deberes que requieren separación y AC-2 pide aprobaciones para crear cuentas. Ninguno define qué es un cambio sensible ni que el aprobador sea otro rol en este flujo |
| Datos excluidos del registro | Hoja de Logging de OWASP («Data to exclude»): identificadores de sesión, tokens de acceso y contraseñas. RFC 7644 (7.2 y 7.5.1) reconoce que los recursos SCIM contienen datos sensibles. Antes se citaba AU-3, que dice qué incluir y no qué excluir |
| Campos del evento de decisión | AU-3 pide qué, cuándo, dónde, fuente, resultado e identidad; no nombra `event_id`, `person_ref`, `reason_code` ni la versión de política |
| Respuesta de error genérica | **Hipótesis.** Ninguna fuente leída dice qué responder a la fuente de eventos |

Quedan dos hipótesis declaradas: «Idempotencia por identificador de evento» y «Reintentos acotados y alerta ante fallo». «Autenticación de la fuente de eventos» (IA-9) y «Respuesta de error genérica» (SI-11) tienen una cláusula NIST con cobertura parcial. Las cláusulas que se apoyan en WebAuthn L3, RFC 7643 o RFC 7644 están contrastadas con el texto de cada RFC. RFC 7643 y 7644 están registrados en `sources.json` (inhabilitados, solo para trazabilidad; ver «Estándares y fundamentos técnicos»).

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Idempotencia por identificador de evento | `obligatoria, con orden por fecha efectiva` | cada evento tiene un identificador único; un duplicado no tiene efecto y un evento con fecha efectiva anterior a la del último aplicado a esa persona no lo revierte | Un reenvío o un evento tardío reactiva cuentas dadas de baja. | Guardar el historial de eventos exige almacenamiento y retención; un evento legítimo con fecha efectiva anterior queda descartado y requiere revisión. | V01 |
| Reconciliación obligatoria | `periódica, cada 24 h` | comparar periódicamente las cuentas de cada aplicación con la fuente autoritativa y deshabilitar o tratar las que no tengan persona activa | Cuentas huérfanas que sobreviven a una baja fallida. | Reconciliaciones muy frecuentes cargan las aplicaciones; la frecuencia se ajusta por riesgo. | V02 |
| Revocación de sesiones separada | `explícita y verificada` | la baja incluye la revocación de sesiones y tokens como paso explícito, y se verifica en la aplicación que ya no sirven | Una cuenta deshabilitada conserva sesiones válidas. | Cerrar sesiones de golpe puede perder trabajo; se avisa cuando es posible. | V03 |
| Confirmación de la baja | `lectura del recurso tras la baja` | la baja se da por completa solo si la lectura posterior del recurso devuelve 404 o «active» en falso; si la aplicación responde con error o no cambia, queda pendiente | Se declara baja una cuenta que sigue activa. | Aplicaciones lentas retrasan el cierre del proceso; se reintenta sin bloquear a las demás. | V04 |
| Datos excluidos del registro | `credenciales, tokens y contenido de sesión` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
| Autenticación de la fuente de eventos | `evento firmado por la fuente` | el orquestador acepta solo eventos cuya firma o credencial de la fuente verifica, y rechaza el resto | Un evento falso da de baja a personas o da de alta cuentas. | Una rotación de claves de la fuente mal coordinada detiene los eventos legítimos. | V06 |
| Autenticación del cliente SCIM | `token de vida limitada sobre TLS` | la aplicación rechaza las peticiones SCIM sin token o con un token vencido; el token del orquestador vence en una hora o menos | Una petición anónima o un token robado y de larga vida crea o da de baja cuentas. | Tokens muy cortos obligan a renovar a menudo y fallan si el emisor de tokens no está disponible. | V07 |
| Canal cifrado en SCIM | `TLS 1.2 o superior` | la aplicación solo acepta SCIM por TLS 1.2 o superior (criterio del patrón; la especificación exige soportar TLS 1.2) y el orquestador verifica la identidad del servidor | Los datos de la persona y los tokens se leen o se alteran en la red. | Aplicaciones antiguas sin TLS 1.2 quedan fuera y necesitan un proceso alterno. | V08 |
| Reintentos acotados y alerta ante fallo | `hasta 5 reintentos y alerta` | ante un error de la aplicación, reintentar un número acotado de veces; si se agotan, dejar la baja pendiente y alertar | Una baja fallida queda sin atender y sin aviso, o se reintenta sin límite y satura la aplicación. | Pocos reintentos generan alertas por fallos transitorios. | V09 |
| Aprobación de cambios sensibles | `por un rol distinto al solicitante` | un cambio sensible solo se ejecuta con la aprobación de una persona o rol distinto del solicitante | Quien pide un cambio sensible lo aprueba y obtiene privilegios sin control. | Esperar al aprobador retrasa cambios urgentes; se define un plazo y un suplente. | V10 |
| Campos del evento de decisión | `identificadores, decisión, motivo y versión de la política` | cada alta, cambio, baja, rechazo y reconciliación lleva timestamp, correlation_id, subject_ref, decision, reason_code, policy_version, event_id y person_ref | No se puede demostrar cuándo se dio de baja a una persona ni en qué aplicaciones. | Más volumen y más datos de personas en el registro; se acota con referencias en lugar de atributos. | V11 |
| Respuesta de error genérica | `sin detalle de la validación` | la fuente recibe un único mensaje de evento rechazado; el motivo detallado va al registro | Quien prueba eventos falsos aprende qué comprobación falló (firma, orden, regla). | Quien opera la fuente depende del registro para diagnosticar rechazos. | V12 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Orquestador IAM | [Eventos, confirmación y reconciliación](config.yaml) | [Idempotencia por identificador de evento](Validacion.md#v01)<br>[Confirmación de la baja](Validacion.md#v04)<br>[Reconciliación obligatoria](Validacion.md#v02)<br>[Autenticación de la fuente de eventos](Validacion.md#v06)<br>[Reintentos acotados y alerta](Validacion.md#v09)<br>[Aprobación de cambios sensibles](Validacion.md#v10)<br>[Respuesta de error genérica](Validacion.md#v12) |
| Aplicación SCIM | [Cuenta y sesiones](config.yaml) | [Revocación de sesiones separada](Validacion.md#v03)<br>[Autenticación del cliente SCIM](Validacion.md#v07)<br>[Canal cifrado en SCIM](Validacion.md#v08) |
| Registro protegido | [Campos y exclusiones](config.yaml) | [Datos excluidos del registro](Validacion.md#v05)<br>[Campos del evento de decisión](Validacion.md#v11) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado sin conexión el 2026-12-22: 35 verificaciones pasan (19 reglas, 12 de parámetro a caso y 4 de coherencia). Con un valor relajado cada vez en una copia de `config.yaml`, falla una regla por cada modificación: 19 de 19. |
| [`pruebas/test_orquestador_simulado.py`](pruebas/test_orquestador_simulado.py) | Escrito a mano, no generado. Levanta un orquestador y una aplicación SCIM simulados en 127.0.0.1 que leen `config.yaml`. La firma de la fuente es un HMAC con clave sintética, el token es un registro con vencimiento sin firma, TLS es un indicador con su versión y el reloj lo mueve la prueba; la aplicación no cierra sesiones al deshabilitar una cuenta, como permite RFC 7643. Comprueba por HTTP el criterio de V01 a V12; cada prueba exige que las variantes defectuosas (sin idempotencia ni orden, sin reconciliación, sin revocar sesiones, sin confirmar, registro con secretos, fuente o cliente sin autenticar, token largo, sin TLS o con TLS viejo, reintentos sin límite o sin alerta, autoaprobación, evento incompleto, error con detalle) incumplan el criterio. | Ejecutado sin conexión el 2026-12-22: 12 pruebas pasan (el conjunto conforme cumple y cada defectuoso incumple). No prueba SCIM real, un proveedor de identidad ni TLS real. |

Casos que siguen en parte manuales (modo «Parcial»): la propagación real a una aplicación SCIM y la lectura de su recurso (V03, V04 y V09), la firma real de la fuente (V06), TLS real (V08), la fuente de personas y el registro reales (V02, V05 y V11). No se ejecutó nada contra un entorno real.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_orquestador_simulado.py -v   # offline, orquestador y aplicación simulados en 127.0.0.1
```

## Operación y escenarios de fallo

- Aplicación no disponible: la baja queda pendiente con reintento acotado y alerta; no se declara completa.
- Evento fuera de orden: si su fecha efectiva es anterior a la del último aplicado a esa persona, no lo revierte; se rechaza y se registra para revisión (V01).
- Aplicación que responde bien y no cambia la cuenta: la baja no se da por completa hasta leer el recurso (V04).
- Token SCIM vencido: la aplicación rechaza la petición (V07) y el orquestador obtiene un token nuevo antes de reintentar.
- Fuente no disponible: no se inventan bajas; la reconciliación se pospone y se registra.
- Datos personales: el evento lleva lo mínimo y se retiene según política.

## Riesgo residual y límites

- **Cuentas sin SCIM:** las aplicaciones sin SCIM requieren un proceso alterno con la misma evidencia.
- **Qué hace «active» en falso:** RFC 7643 deja su significado al proveedor; cada aplicación debe comprobarse (V03 y V04) porque el estándar no dice que cierre sesiones ni tokens.
- **Flujo sin análisis STRIDE:** F05 (sección «Flujos sin análisis STRIDE»). La edición de las reglas del ciclo de vida queda fuera del alcance del patrón y no se parametriza.
- **Dos hipótesis declaradas:** «Idempotencia por identificador de evento» y «Reintentos acotados y alerta ante fallo» no tienen cláusula en las fuentes leídas. «Autenticación de la fuente de eventos» (IA-9) y «Respuesta de error genérica» (SI-11) se apoyan solo en parte en el catálogo NIST; el valor concreto sigue siendo criterio del patrón.
- **Fuera del patrón:** la recertificación de accesos y la autorización fina (ficha); un acceso concedido por fuera del flujo SCIM no se detecta salvo por la reconciliación.
- **Marcos:** NIST SP 800-53 (OSCAL 5.2.0), RFC 7643, RFC 7644 y la hoja de Logging de OWASP se contrastaron con su texto el 2026-12-22. La hoja de OWASP está sujeta a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md). RFC 7643 y 7644 no están en `sources.json`. OWASP API Security no aplica: el patrón no es una API.
- **Valores:** son hipótesis de laboratorio (24 horas, 5 reintentos, 1 hora de token); los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real.
- **`Baseline.md` y `contrato.json`:** son el material original; no se alinearon con `arquitectura.json` para no romper sus enlaces e IDs.

## Adopción

1. Inventariar aplicaciones y su soporte de SCIM.
2. Definir la fuente autoritativa y el identificador único de persona.
3. Implementar la confirmación, los reintentos y la revocación de sesiones.
4. Programar la reconciliación y medir las diferencias.
5. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [IETF RFC 7644 (SCIM, protocolo)](https://www.rfc-editor.org/rfc/rfc7644) y [RFC 7643 (SCIM, esquema)](https://www.rfc-editor.org/rfc/rfc7643): RFC 7644 secciones 2, 3.6, 7.2, 7.4 y 7.5.1, y RFC 7643 sección 4.1.1, leídas en su texto. Fuentes registradas en `sources.json` (inhabilitadas, solo para trazabilidad); cláusulas contrastadas con el texto leído el 2026-12-23. RFC 7642 (casos de uso) se descargó y no se citó.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-2, AC-2(3), AC-5, PS-4 y AU-3. Texto y guía contrastados con el catálogo OSCAL 5.2.0. AC-12, citado antes, se retiró porque no respalda lo que decía.
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): «Data to exclude», leída en su texto Markdown de `OWASP/CheatSheetSeries` (rama master). Uso sujeto a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md).
- [OSA SP-044 SaaS Identity Lifecycle Management](../../../../osa/patterns/sp-044.md): la tarjeta lista amenazas con sus controles NIST, sin cláusulas. Correspondencia: T-SIL-001 (cuentas huérfanas tras la salida de un empleado; PS-04, AC-02, IA-04) y T-SIL-006 (baja tardía que deja una ventana explotable; PS-04, AC-02, CA-07) con el problema que el patrón resuelve y con la confirmación, los reintentos y la reconciliación (V02, V04 y V09), en parte; T-SIL-012 (aprobación esquivada con aprovisionamiento de emergencia sin revisión posterior; PM-10, AU-02, AC-02) con «Aprobación de cambios sensibles» (V10), en parte. T-SIL-002 (acumulación de privilegios por cambios de rol) y T-SIL-005 (cuentas con exceso de acceso por plantilla) no están cubiertas: el patrón no revisa derechos. OSA no trata la autenticación de la fuente, el cliente SCIM ni TLS, la idempotencia, la revocación de sesiones ni el error genérico. Correspondencias orientativas.

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
