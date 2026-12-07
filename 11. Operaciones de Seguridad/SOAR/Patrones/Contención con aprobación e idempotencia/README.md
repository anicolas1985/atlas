# Contención con aprobación e idempotencia

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Una acción automática de contención se ejecuta una sola vez, solo tras verificar precondiciones y aprobación, y se confirma su resultado.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Verificación de precondiciones, aprobación por impacto, idempotencia y confirmación del resultado |
| Fuera de alcance | Detección y análisis del incidente |

## Aplicabilidad

**Úsalo cuando:** se automatiza la contención (aislar equipos, bloquear cuentas) y hay riesgo de repetirla o de ejecutarla por error.

**No lo uses (o adáptalo) cuando:** las acciones son siempre manuales y poco frecuentes.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un webhook se reenvía por una falla de red y la automatización aísla dos veces el mismo equipo; la segunda orden revierte el estado. En otro caso, una alerta falsa bloquea la cuenta de la directora general porque no hubo aprobación según su impacto.

**La idea.** El orquestador verifica el activo, las precondiciones, la aprobación según impacto, los duplicados y el alcance antes de actuar. Cada acción lleva una clave de idempotencia (caso, acción y activo): repetirla no tiene efecto. Tras ejecutar, confirma el estado en la herramienta y prevé reversión.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se confirma la alerta**

Un analista confirma la detección antes de actuar.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ALE["Alerta confirmada<br/>&nbsp;"]
  A["👤 Alerta confirmada<br/>origen de la acción"]
 end
 subgraph SOA["Orquestador SOAR<br/>&nbsp;"]
  B["🛡️ Orquestador SOAR<br/>precondiciones, aprobación, duplicados"]
 end
 A -->|"F01 · caso y acción solicitada"| B
 B -->|"F03 · resultado"| A
 style ALE fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style SOA fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Alerta confirmada → Orquestador SOAR | Webhook autenticado del caso | case_id, asset_id, action, approval_ref | 🔒 interno | El orquestador verifica el activo, las precondiciones, la aprobación, los duplicados y el alcance. |
| F03 | Orquestador SOAR → Alerta confirmada | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se aprueba y se evita duplicar**

Las acciones destructivas piden aprobación; la clave de idempotencia evita ejecutarlas dos veces.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SOA["Orquestador SOAR<br/>&nbsp;"]
  B["🛡️ Orquestador SOAR<br/>precondiciones, aprobación, duplicados"]
  APR["✅ Aprobación humana"]
  IDM{{"🔁 Clave de idempotencia"}}
 end
 B -->|"F05 · pedir aprobación"| APR
 B -->|"F06 · registrar clave de idempotencia"| IDM
 style SOA fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Orquestador SOAR → Aprobación humana | Solicitud de aprobación | acción, activo, impacto | 🔒 interno | Solo aprueba un humano autorizado |
| F06 | Orquestador SOAR → Clave de idempotencia | Registro | action_id | 🔒 interno | Una acción repetida no se ejecuta otra vez |

**3. Se ejecuta y se puede revertir**

La consola EDR ejecuta; toda contención tiene una reversión probada.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SOA["Orquestador SOAR<br/>&nbsp;"]
  B["🛡️ Orquestador SOAR<br/>precondiciones, aprobación, duplicados"]
 end
 subgraph EDR["Consola EDR<br/>&nbsp;"]
  C[("⚙️ Consola EDR<br/>aplica y confirma")]
  REV{{"↩️ Reversión de la contención"}}
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · acción en el EDR 🔒"| C
 C -->|"F07 · reversión disponible"| REV
 B -.->|"F04 · decisión y correlación"| L
 style SOA fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style EDR fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Orquestador SOAR → Consola EDR | API autenticada del EDR | action_id, device_id, action | 🔒 confidencial | El EDR aplica el control y confirma el estado; el orquestador verifica el resultado y la reversión. |
| F07 | Consola EDR → Reversión de la contención | Orden de reversión | action_id, activo | 🔒 interno | La reversión se prueba |
| F04 | Orquestador SOAR → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Alerta confirmada<br/>origen de la acción
 participant n_B as 🛡️ Orquestador SOAR<br/>precondiciones, aprobación, duplicados
 participant n_APR as ✅ Aprobación humana
 participant n_IDM as 🔁 Clave de idempotencia
 participant n_C as ⚙️ Consola EDR<br/>aplica y confirma
 participant n_REV as ↩️ Reversión de la contención
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se confirma la alerta
 n_A->>n_B: F01 · caso y acción solicitada
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_IDM: 2. Se aprueba y se evita duplicar
 n_B->>n_APR: F05 · pedir aprobación
 n_B->>n_IDM: F06 · registrar clave de idempotencia
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se ejecuta y se puede revertir
 n_B->>n_C: F02 · acción en el EDR 🔒
 n_C->>n_REV: F07 · reversión disponible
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
 subgraph S1["1 · Verificar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Aprobación según impacto"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · No repetir"]
  direction TB
  sp2[" "]:::sep
  c2_1["Idempotencia por caso, acción y activo"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Esperar con límite"]
  direction TB
  sp3[" "]:::sep
  c3_1["Tiempo de espera según contexto"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Registrar"]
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un webhook repetido ejecuta la acción dos veces"]:::amen
  g1_2["Una acción de alto impacto sin aprobación"]:::amen
  g1_3["La acción se queda sin respuesta y se reintenta sin control"]:::amen
  g1_4["No se sabe qué acción se ejecutó y por quién"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · IR-4"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SI-10"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Verificar** — _¿Se cumplen las precondiciones?_<br>Si falla: acciones por alertas falsas.
- **2 · No repetir** — _¿Ya se ejecutó?_<br>Si falla: acciones duplicadas.
- **3 · Esperar con límite** — _¿Qué si no responde?_<br>Si falla: reintentos sin fin.
- **4 · Registrar** — _¿Quién ejecutó qué?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Verificar | Aprobación según impacto | [Validacion.md#v02](Validacion.md#v02) |
| 2 · No repetir | Idempotencia por caso, acción y activo | [Validacion.md#v01](Validacion.md#v01) |
| 3 · Esperar con límite | Tiempo de espera según contexto | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Un webhook repetido ejecuta la acción dos veces](Validacion.md#v01) · [Una acción de alto impacto sin aprobación](Validacion.md#v02) · [La acción se queda sin respuesta y se reintenta sin control](Validacion.md#v03) · [No se sabe qué acción se ejecutó y por quién](Validacion.md#v01)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · IR-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Un webhook repetido ejecuta la acción dos veces | Clave de idempotencia por caso, acción y activo | Idempotencia por caso, acción y activo | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | E · Elevación de privilegios | Una acción de alto impacto sin aprobación | Aprobación según el impacto | Aprobación según impacto | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | La acción se queda sin respuesta y se reintenta sin control | Tiempo de espera y reintentos acotados | Tiempo de espera según contexto | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | R · Repudio | No se sabe qué acción se ejecutó y por quién | Registro de acción, aprobación y resultado | Idempotencia por caso, acción y activo | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Alerta confirmada → Orquestador SOAR | Webhook autenticado del caso | case_id, asset_id, action, approval_ref | 🔒 interno | El orquestador verifica el activo, las precondiciones, la aprobación, los duplicados y el alcance. |
| F05 | Orquestador SOAR → Aprobación humana | Solicitud de aprobación | acción, activo, impacto | 🔒 interno | Solo aprueba un humano autorizado |
| F06 | Orquestador SOAR → Clave de idempotencia | Registro | action_id | 🔒 interno | Una acción repetida no se ejecuta otra vez |
| F02 | Orquestador SOAR → Consola EDR | API autenticada del EDR | action_id, device_id, action | 🔒 confidencial | El EDR aplica el control y confirma el estado; el orquestador verifica el resultado y la reversión. |
| F07 | Consola EDR → Reversión de la contención | Orden de reversión | action_id, activo | 🔒 interno | La reversión se prueba |
| F03 | Orquestador SOAR → Alerta confirmada | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Orquestador SOAR → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"case_id": "C-01", "asset_id": "A-01", "action": "isolate", "approval_ref": "AP-01", "action_id": "ACT-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Idempotencia por caso, acción y activo | `clave única` | Orquestador SOAR | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: Incident Handling; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-10: Information Input Validation | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Aprobación según impacto | `según el activo y la acción` | Orquestador SOAR | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: Incident Handling; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: Separation of Duties | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Tiempo de espera según contexto | `por acción` | Orquestador SOAR | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: Incident Handling | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Idempotencia por caso, acción y activo | `clave única` | cada acción se identifica por caso, acción y activo; un duplicado no repite el efecto | La acción se repite y revierte o duplica el efecto. | Guardar claves requiere almacenamiento y retención. | V01 |
| Aprobación según impacto | `según el activo y la acción` | las acciones de alto impacto exigen aprobación; las de bajo impacto pueden ser automáticas | Se aísla un servicio crítico por una alerta falsa. | Exigir aprobación en todo retrasa la contención. | V02 |
| Tiempo de espera según contexto | `por acción` | cada acción tiene un tiempo de espera y un número limitado de reintentos | Reintentos sin fin o acciones colgadas. | Tiempos cortos reintentan acciones lentas legítimas. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Orquestador SOAR | [Parámetros del componente](config.yaml) | [Idempotencia por caso, acción y activo](Validacion.md#v01)<br>[Aprobación según impacto](Validacion.md#v02)<br>[Tiempo de espera según contexto](Validacion.md#v03) |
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

- EDR no disponible: la acción queda pendiente con alerta; no se declara contenida.
- Acción errónea: reversión definida.
- Alerta falsa: cierre con motivo y retroalimentación a la detección.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Definir las acciones automáticas y su impacto.
2. Aplicar idempotencia.
3. Probar la reversión.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IR-4: Incident Handling. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-10: Information Input Validation. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-5: Separation of Duties. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
