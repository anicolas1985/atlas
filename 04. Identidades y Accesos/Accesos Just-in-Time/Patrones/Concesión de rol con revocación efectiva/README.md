# Concesión de rol con revocación efectiva

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Un permiso elevado se concede por un tiempo acotado y solo cuenta como vencido cuando el rol se retiró y las sesiones abiertas se cerraron; no prescribe un producto de acceso temporal.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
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
 style SOL fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style IGA fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Solicitante → Motor JIT | Solicitud autenticada | request_id, subject, role, resource, duration_seconds, task_ref | 🔒 interno | El motor verifica la tarea, el rol pedido, la aprobación, el límite de duración y los conflictos de permisos. |
| F05 | Motor JIT → Política de roles elegibles | Consulta de política | role, duración, justificación | 🔒 interno | Se rechaza un rol no elegible o una duración mayor al máximo |
| F06 | Motor JIT → Aprobador del dueño | Solicitud de aprobación | request_id, rol, recurso | 🔒 interno | El aprobador no puede ser el solicitante |
| F03 | Motor JIT → Solicitante | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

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

_Zonas: 🟥 Zona no confiable · 🟨 Gobierno y decisión · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F08 se detallan en «Detalle de interfaces y datos»._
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

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Pedir con motivo"]
  direction TB
  sp1[" "]:::sep
  c1_1["Aprobación y tarea obligatorias"]:::ctl
  c1_2["Duración máxima de la concesión"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Conceder con vencimiento"]
  direction TB
  sp2[" "]:::sep
  c2_1["Denegación por defecto"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Revocar de verdad"]
  direction TB
  sp3[" "]:::sep
  c3_1["Confirmación de revocación y cierre de sesión"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Dejar evidencia"]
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/Validacion.md#v05" "Abrir en el repositorio" _blank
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
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 · AC-2(2), AC-6, AC-12, AC-3, AU-3"]:::fund
  gsp2 ~~~ g2_1
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Pedir con motivo** — _¿Hay tarea, aprobación y duración justificada?_<br>Si falla: concesiones sin responsable ni límite.
- **2 · Conceder con vencimiento** — _¿La concesión nace con fecha de fin?_<br>Si falla: permisos que se vuelven permanentes.
- **3 · Revocar de verdad** — _¿El rol se retiró y las sesiones se cerraron?_<br>Si falla: accesos huérfanos tras el vencimiento.
- **4 · Dejar evidencia** — _¿Se puede demostrar quién tuvo qué y cuándo?_<br>Si falla: no hay trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Pedir con motivo | Aprobación y tarea obligatorias | [Validacion.md#v02](Validacion.md#v02) |
|  | Duración máxima de la concesión | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Conceder con vencimiento | Denegación por defecto | [Validacion.md#v04](Validacion.md#v04) |
| 3 · Revocar de verdad | Confirmación de revocación y cierre de sesión | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Dejar evidencia | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Permisos que no vencen](Validacion.md#v01) · [Sesión que sobrevive al rol](Validacion.md#v03) · [Concesión sin aprobación](Validacion.md#v02)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 · AC-2(2), AC-6, AC-12, AC-3, AU-3](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Pedir un rol mayor al necesario o por más tiempo | Rol mínimo y duración máxima validados contra la tarea | Duración máxima de la concesión | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | S · Suplantación | Solicitud a nombre de otra persona | Sujeto tomado de la autenticación, no del cuerpo | Aprobación y tarea obligatorias | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | El rol sigue asignado o la sesión sigue abierta tras el vencimiento | Revocar el rol, cerrar sesiones y confirmar con el destino | Confirmación de revocación y cierre de sesión | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | El retiro falla y nadie se entera | Reintento acotado y alerta; no se da por revocada sin confirmación | Confirmación de revocación y cierre de sesión | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar quién tuvo qué acceso y cuándo | Evento por concesión, vencimiento y revocación | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda tokens o credenciales | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
<!-- /atlas:stride -->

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
| Duración máxima de la concesión | `900 s (15 min)` | Motor JIT | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-2(2): gestión automática de cuentas temporales y de emergencia | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Aprobación y tarea obligatorias | `requeridas` | Motor JIT | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: privilegio mínimo | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Confirmación de revocación y cierre de sesión | `requerida` | Sistema de destino | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-12: terminación de sesión | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Denegación por defecto | `deny` | Motor JIT | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: cumplimiento de acceso | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
<!-- /atlas:parametros -->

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
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Motor JIT | [Duración, aprobación y política por defecto](config.yaml) | [Duración máxima de la concesión](Validacion.md#v01)<br>[Aprobación y tarea obligatorias](Validacion.md#v02)<br>[Denegación por defecto](Validacion.md#v04) |
| Sistema de destino | [Retiro de rol y sesiones](config.yaml) | [Confirmación de revocación y cierre de sesión](Validacion.md#v03) |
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

- Destino no disponible al vencer: reintentar con límite y alertar; no se da por revocada sin confirmación.
- Motor caído: sin concesiones nuevas; la vía de emergencia es explícita, auditada y de corta duración.
- Tarea que se extiende: nueva solicitud con aprobación; no se prolonga en silencio.
- Registro no disponible: no se concede acceso elevado sin evidencia.

## Riesgo residual y límites

- **Sesiones ya abiertas:** el cierre depende de que el destino lo soporte; se verifica por separado.
- **Marcos:** NIST SP 800-53 contrastado con OSCAL 5.2.0. OWASP no aplica: el patrón no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Definir los roles elevados y su duración máxima por riesgo.
2. Conectar el motor al sistema de aprobación y al de destino.
3. Implementar la confirmación de retiro y el cierre de sesión.
4. Medir concesiones vencidas sin confirmación.
5. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-2(2), AC-3, AC-6 y AC-12 y AU-3. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
