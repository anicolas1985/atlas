# Declaración y coordinación de incidente

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Un incidente se declara con criterios de severidad, tiene un coordinador con autoridad y todas las decisiones quedan en un registro.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Matriz de severidad, autoridad de acciones, registro de decisiones, coordinación entre equipos y notificaciones por jurisdicción |
| Fuera de alcance | Detección y análisis técnico detallado |

## Aplicabilidad

**Úsalo cuando:** los incidentes se atienden de manera improvisada, sin claridad de severidad, autoridad ni registro de decisiones.

**No lo uses (o adáptalo) cuando:** la organización es pequeña y un solo equipo atiende todo con registro propio.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un incidente grave se atiende por el chat. No hay una severidad acordada, tres personas dan órdenes contradictorias y nadie registra qué se decidió. Dos días después, Legal descubre que debía notificarse a un regulador en un plazo que ya venció.

**La idea.** El SOC escala con evidencia; el coordinador confirma el alcance, la severidad según una matriz aprobada y la autoridad para actuar. Las tareas se asignan por equipo, cada decisión se registra y las notificaciones legales las hacen los responsables de cada jurisdicción.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El SOC escala con evidencia**

Incluye alerta, evidencia inicial y activos afectados.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORI["SOC<br/>&nbsp;"]
  A["🔭 SOC<br/>escala con evidencia"]
 end
 subgraph COO["Coordinador de incidentes<br/>&nbsp;"]
  B["🛡️ Coordinador de incidentes"]
 end
 A -->|"F01 · escalamiento del SOC"| B
 B -->|"F03 · resultado"| A
 style ORI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style COO fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | SOC → Coordinador de incidentes | Ticket de escalamiento autenticado | case_id, asset_id, severity, evidence_ref, impact | 🔒 interno | El coordinador confirma alcance, severidad y autoridad de acciones, y preserva la evidencia. |
| F03 | Coordinador de incidentes → SOC | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se declara y se clasifica**

El coordinador asigna severidad y autoridad; la declaración queda registrada.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph COO["Coordinador de incidentes<br/>&nbsp;"]
  B["🛡️ Coordinador de incidentes"]
  SEV{{"🌡️ Clasificación de severidad"}}
  AUT[/"📜 Autoridad y roles"/]
 end
 B -->|"F05 · clasificar severidad"| SEV
 B -->|"F06 · asignar autoridad y roles"| AUT
 style COO fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Coordinador de incidentes → Clasificación de severidad | Clasificación | impacto, alcance | 🔒 interno | La severidad se documenta |
| F06 | Coordinador de incidentes → Autoridad y roles | Asignación | rol, persona | 🔒 interno | Un solo mando por incidente |

**3. Se coordinan equipos y notificaciones**

Las tareas se asignan con responsable y plazo; gobierno decide las notificaciones.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph COO["Coordinador de incidentes<br/>&nbsp;"]
  B["🛡️ Coordinador de incidentes"]
 end
 subgraph EQU["Equipos y gobierno<br/>&nbsp;"]
  C["🧑‍💻 Equipos técnicos<br/>y gobierno"]
 end
 subgraph OPS["Evidencia protegida<br/>&nbsp;"]
  L["🗄️ Registro del incidente"]
 end
 B -->|"F02 · registro y tareas"| C
 B -.->|"F04 · decisión y correlación"| L
 style COO fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style EQU fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Coordinador de incidentes → Equipos técnicos | Registro de incidente y tarea | incident_id, owner, action, decision_ref | 🔒 interno | El equipo acepta la tarea y confirma el resultado; las notificaciones legales las hace el rol competente. |
| F04 | Coordinador de incidentes → Registro del incidente | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 🔭 SOC<br/>escala con evidencia
 participant n_B as 🛡️ Coordinador de incidentes
 participant n_SEV as 🌡️ Clasificación de severidad
 participant n_AUT as 📜 Autoridad y roles
 participant n_C as 🧑‍💻 Equipos técnicos<br/>y gobierno
 participant n_L as 🗄️ Registro del incidente
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. El SOC escala con evidencia
 n_A->>n_B: F01 · escalamiento del SOC
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_AUT: 2. Se declara y se clasifica
 n_B->>n_SEV: F05 · clasificar severidad
 n_B->>n_AUT: F06 · asignar autoridad y roles
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se coordinan equipos y notificaciones
 n_B->>n_C: F02 · registro y tareas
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
 subgraph S1["1 · Clasificar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Matriz de severidad aprobada"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Decidir"]
  direction TB
  sp2[" "]:::sep
  c2_1["Registro de decisiones obligatorio"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Notificar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Notificación según jurisdicción"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Severidad inconsistente y respuesta tardía"]:::amen
  g1_2["Acciones sin autoridad definida"]:::amen
  g1_3["Decisiones sin registro"]:::amen
  g1_4["Una notificación legal fuera de plazo"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · IR-4"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · IR-5"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · IR-6"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Clasificar** — _¿Qué severidad?_<br>Si falla: clasificaciones dispares.
- **2 · Decidir** — _¿Quién autoriza?_<br>Si falla: órdenes contradictorias.
- **3 · Notificar** — _¿A quién y cuándo?_<br>Si falla: plazos vencidos.
- **4 · Registrar** — _¿Qué pasó?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Clasificar | Matriz de severidad aprobada | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Decidir | Registro de decisiones obligatorio | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Notificar | Notificación según jurisdicción | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Severidad inconsistente y respuesta tardía](Validacion.md#v01) · [Acciones sin autoridad definida](Validacion.md#v01) · [Decisiones sin registro](Validacion.md#v02) · [Una notificación legal fuera de plazo](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · IR-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-6](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | D · Denegación de servicio | Severidad inconsistente y respuesta tardía | Matriz de severidad aprobada | Matriz de severidad aprobada | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | E · Elevación de privilegios | Acciones sin autoridad definida | Autoridad de acciones definida | Matriz de severidad aprobada | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | R · Repudio | Decisiones sin registro | Registro de decisiones obligatorio | Registro de decisiones obligatorio | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | Una notificación legal fuera de plazo | Notificación por jurisdicción | Notificación según jurisdicción | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | SOC → Coordinador de incidentes | Ticket de escalamiento autenticado | case_id, asset_id, severity, evidence_ref, impact | 🔒 interno | El coordinador confirma alcance, severidad y autoridad de acciones, y preserva la evidencia. |
| F05 | Coordinador de incidentes → Clasificación de severidad | Clasificación | impacto, alcance | 🔒 interno | La severidad se documenta |
| F06 | Coordinador de incidentes → Autoridad y roles | Asignación | rol, persona | 🔒 interno | Un solo mando por incidente |
| F02 | Coordinador de incidentes → Equipos técnicos | Registro de incidente y tarea | incident_id, owner, action, decision_ref | 🔒 interno | El equipo acepta la tarea y confirma el resultado; las notificaciones legales las hace el rol competente. |
| F03 | Coordinador de incidentes → SOC | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Coordinador de incidentes → Registro del incidente | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"incident_id": "INC-01", "severity": "alta", "owner": "<rol-redacted>", "action": "contener", "decision_ref": "DEC-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Matriz de severidad aprobada | `aprobada` | Coordinador de incidentes | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: Incident Handling; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-5: Incident Monitoring | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Registro de decisiones obligatorio | `requerido` | Coordinador de incidentes | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-5: Incident Monitoring; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: Content of Audit Records | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Notificación según jurisdicción | `por jurisdicción` | Equipos técnicos y gobierno | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-6: Incident Reporting | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Matriz de severidad aprobada | `aprobada` | la severidad se asigna con una matriz aprobada de impacto y alcance | Cada persona clasifica a su manera. | Una matriz muy compleja se ignora. | V01 |
| Registro de decisiones obligatorio | `requerido` | cada decisión se registra con quién, cuándo y por qué | Nadie sabe qué se decidió ni quién autorizó. | Registrar durante la crisis resta tiempo; se asigna un escriba. | V02 |
| Notificación según jurisdicción | `por jurisdicción` | las notificaciones externas siguen los plazos y destinatarios de cada jurisdicción | Notificaciones tardías o ausentes. | Notificar de más genera costos y alarma innecesaria. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Coordinador de incidentes | [Parámetros del componente](config.yaml) | [Matriz de severidad aprobada](Validacion.md#v01)<br>[Registro de decisiones obligatorio](Validacion.md#v02) |
| Equipos técnicos y gobierno | [Parámetros del componente](config.yaml) | [Notificación según jurisdicción](Validacion.md#v03) |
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

- Canal primario no disponible: canal alternativo.
- Autoridad ausente: suplente definido.
- Incidente que cambia de severidad: reclasificar y registrar.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Aprobar la matriz.
2. Definir roles y suplentes.
3. Asignar la notificación por jurisdicción.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IR-4: Incident Handling. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IR-5: Incident Monitoring. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AU-3: Content of Audit Records. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IR-6: Incident Reporting. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
