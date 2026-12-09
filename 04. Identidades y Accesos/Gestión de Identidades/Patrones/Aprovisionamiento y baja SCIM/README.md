# Aprovisionamiento y baja SCIM

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Las altas y bajas parten de la fuente autoritativa de personas y se propagan a las aplicaciones por SCIM; la baja solo cuenta cuando la cuenta y las sesiones quedaron cerradas. No prescribe un producto de gestión de identidades.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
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
 style IAM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style APP fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Orquestador IAM → Aplicación SCIM | HTTPS SCIM PATCH sobre el usuario | op, path, value, externalId | 🔒 confidencial (identidad de persona) | El proveedor SCIM autentica al cliente y verifica el recurso; el orquestador confirma la baja y la revocación de sesiones. |
| F07 | Aplicación SCIM → Sesiones y tokens activos | Revocación | subject, sesiones | 🔒 interno | La baja se verifica por aplicación |
| F04 | Orquestador IAM → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟨 Gobierno y decisión · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F07 se detallan en «Detalle de interfaces y datos»._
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
 end
```
<!-- /atlas:secuencia -->

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Evento confiable"]
  direction TB
  sp1[" "]:::sep
  c1_1["Idempotencia por identificador de evento"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Propagar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Confirmación de la baja"]:::ctl
  sp2 ~~~ c2_1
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/Validacion.md#v05" "Abrir en el repositorio" _blank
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
  g1_3["Sesión que sobrevive a la baja"]:::amen
  g1_4["Cuentas huérfanas"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 · AC-2, AC-2(3), AC-12, AU-3"]:::fund
  gsp2 ~~~ g2_1
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Evento confiable** — _¿El evento viene de la fuente y no se repite?_<br>Si falla: bajas falsas o reactivaciones.
- **2 · Propagar** — _¿Cada aplicación aplicó el cambio?_<br>Si falla: cuentas sin dar de baja.
- **3 · Cerrar sesiones** — _¿Las sesiones se revocaron?_<br>Si falla: acceso residual.
- **4 · Reconciliar y registrar** — _¿Hay cuentas que no deberían existir?_<br>Si falla: cuentas huérfanas.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Evento confiable | Idempotencia por identificador de evento | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Propagar | Confirmación de la baja | [Validacion.md#v04](Validacion.md#v04) |
| 3 · Cerrar sesiones | Revocación de sesiones separada | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Reconciliar y registrar | Reconciliación obligatoria | [Validacion.md#v02](Validacion.md#v02) |
|  | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Cuenta de ex empleado activa](Validacion.md#v04) · [Reactivación por evento repetido](Validacion.md#v01) · [Sesión que sobrevive a la baja](Validacion.md#v03) · [Cuentas huérfanas](Validacion.md#v02)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 · AC-2, AC-2(3), AC-12, AU-3](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Evento duplicado o fuera de orden que reactiva a una persona dada de baja | Idempotencia por identificador del evento y orden por fecha efectiva | Idempotencia por identificador de evento | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | S · Suplantación | Evento falso que da de alta o baja cuentas | Autenticar la fuente y verificar integridad del evento | Reconciliación obligatoria | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | La cuenta se deshabilita pero las sesiones siguen abiertas | Revocar sesiones y tokens como paso explícito | Revocación de sesiones separada | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | La aplicación responde con error a la baja y nadie se entera | Reintento acotado, alerta y reconciliación | Reconciliación obligatoria | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar cuándo se dio de baja a una persona y en qué aplicaciones | Evento correlacionado por decisión | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
<!-- /atlas:stride -->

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
| Idempotencia por identificador de evento | `obligatoria` | Orquestador IAM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-2: gestión de cuentas | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Reconciliación obligatoria | `periódica` | Orquestador IAM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-2(3): deshabilitar cuentas | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Revocación de sesiones separada | `explícita` | Aplicación SCIM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-12: terminación de sesión | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Confirmación de la baja | `requerida del destino` | Orquestador IAM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-2: gestión de cuentas | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Idempotencia por identificador de evento | `obligatoria` | cada evento tiene un identificador único; un duplicado no tiene efecto y un evento anterior al último aplicado no lo revierte | Un reenvío reactiva cuentas dadas de baja. | Guardar el historial de eventos exige almacenamiento y retención. | V01 |
| Reconciliación obligatoria | `periódica` | comparar periódicamente las cuentas de cada aplicación con la fuente autoritativa y tratar las diferencias | Cuentas huérfanas que sobreviven a una baja fallida. | Reconciliaciones muy frecuentes cargan las aplicaciones; la frecuencia se ajusta por riesgo. | V02 |
| Revocación de sesiones separada | `explícita` | la baja incluye la revocación de sesiones y tokens como paso explícito y verificado | Una cuenta deshabilitada conserva sesiones válidas. | Cerrar sesiones de golpe puede perder trabajo; se avisa cuando es posible. | V03 |
| Confirmación de la baja | `requerida del destino` | la baja se da por completa solo con confirmación de la aplicación; si responde con error, se reintenta y se alerta | Se declara baja una cuenta que sigue activa. | Aplicaciones lentas retrasan el cierre del proceso; se reintenta sin bloquear a las demás. | V04 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Orquestador IAM | [Eventos, confirmación y reconciliación](config.yaml) | [Idempotencia por identificador de evento](Validacion.md#v01)<br>[Confirmación de la baja](Validacion.md#v04)<br>[Reconciliación obligatoria](Validacion.md#v02) |
| Aplicación SCIM | [Cuenta y sesiones](config.yaml) | [Revocación de sesiones separada](Validacion.md#v03) |
| Registro protegido | [Campos y exclusiones](config.yaml) | [Datos excluidos del registro](Validacion.md#v05) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado: pasa; se comprobó que falla si se relaja un valor. |


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Aplicación no disponible: la baja queda pendiente con reintento acotado y alerta; no se declara completa.
- Evento fuera de orden: se aplica por fecha efectiva, no por llegada.
- Fuente no disponible: no se inventan bajas; la reconciliación se pospone y se registra.
- Datos personales: el evento lleva lo mínimo y se retiene según política.

## Riesgo residual y límites

- **Cuentas sin SCIM:** las aplicaciones sin SCIM requieren un proceso alterno con la misma evidencia.
- **Marcos:** NIST SP 800-53 contrastado con OSCAL 5.2.0. OWASP no aplica: el patrón no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Inventariar aplicaciones y su soporte de SCIM.
2. Definir la fuente autoritativa y el identificador único de persona.
3. Implementar la confirmación, los reintentos y la revocación de sesiones.
4. Programar la reconciliación y medir las diferencias.
5. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-2, AC-2(3), AC-12 y AU-3. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
