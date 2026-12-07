# Comité de crisis y comunicaciones alternativas

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Un comité con criterios de activación y autoridad toma las decisiones de crisis y comunica por canales alternativos y mensajes autorizados.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Criterios de activación, roles y autoridad, validación legal de mensajes y canal alternativo |
| Fuera de alcance | Respuesta técnica al incidente |

## Aplicabilidad

**Úsalo cuando:** un incidente grave exige decisiones de negocio y comunicación externa con los canales habituales posiblemente afectados.

**No lo uses (o adáptalo) cuando:** la organización es muy pequeña y las decisiones las toma una sola persona.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un ataque inutiliza el correo corporativo. El comité intenta coordinarse por el mismo correo, no puede, y cada área comunica por su cuenta: un mensaje a clientes contradice el de otra área, y un portavoz declara un dato que Legal no había validado.

**La idea.** El comité se activa con criterios aprobados, con roles y autoridad definidos. Decide con un informe de situación controlado y comunica por un canal alternativo previamente acordado. Todo mensaje externo lo autoriza la función responsable y se registra su versión.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se activa el comité**

El coordinador informa la situación y el comité asume roles.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORI["Coordinación del incidente<br/>&nbsp;"]
  A["👤 Coordinador de incidente<br/>informa la situación"]
 end
 subgraph COM["Comité de crisis<br/>&nbsp;"]
  B["🛡️ Comité de crisis<br/>activación y roles"]
 end
 A -->|"F01 · informe de situación"| B
 B -->|"F03 · resultado"| A
 style ORI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style COM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Coordinador de incidente → Comité de crisis | Informe de situación controlado | crisis_id, incident_ref, impact, decision_needed | 🔒 interno | El comité verifica los criterios de activación, los roles y la autoridad; Legal valida el mensaje. |
| F03 | Comité de crisis → Coordinador de incidente | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se valida el mensaje**

Un solo mensaje validado por quien tiene autoridad, por un canal que no depende de lo comprometido.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph COM["Comité de crisis<br/>&nbsp;"]
  B["🛡️ Comité de crisis<br/>activación y roles"]
  MSG[/"📝 Mensaje validado"/]
  CAN{{"📡 Canal alterno fuera de banda"}}
 end
 B -->|"F05 · redactar y validar mensaje"| MSG
 B -->|"F06 · usar canal alterno"| CAN
 style COM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Comité de crisis → Mensaje validado | Aprobación | mensaje, aprobador | 🔒 interno | Nada sale sin validación |
| F06 | Comité de crisis → Canal alterno fuera de banda | Selección de canal | canal, destinatarios | 🔒 interno | El canal no depende de la infraestructura afectada |

**3. Se comunica y se registra**

Solo reciben información las partes autorizadas; cada comunicación queda registrada.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph COM["Comité de crisis<br/>&nbsp;"]
  B["🛡️ Comité de crisis<br/>activación y roles"]
 end
 subgraph PAR["Partes interesadas<br/>&nbsp;"]
  C["📣 Partes interesadas autorizadas"]
 end
 subgraph OPS["Evidencia protegida<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · comunicaciones y decisiones"| C
 B -.->|"F04 · decisión y correlación"| L
 style COM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style PAR fill:#f5f5f4,stroke:#78716c,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Comité de crisis → Partes interesadas autorizadas | Comunicaciones y decisiones | crisis_id, decision, message_ref, recipient_group | 🔒 interno | El canal confirma destinatarios y recepción; se registra la versión del mensaje. |
| F04 | Comité de crisis → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟫 Terceros · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Coordinador de incidente<br/>informa la situación
 participant n_B as 🛡️ Comité de crisis<br/>activación y roles
 participant n_MSG as 📝 Mensaje validado
 participant n_CAN as 📡 Canal alterno fuera de banda
 participant n_C as 📣 Partes interesadas autorizadas
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se activa el comité
 n_A->>n_B: F01 · informe de situación
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_CAN: 2. Se valida el mensaje
 n_B->>n_MSG: F05 · redactar y validar mensaje
 n_B->>n_CAN: F06 · usar canal alterno
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se comunica y se registra
 n_B->>n_C: F02 · comunicaciones y decisiones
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
 subgraph S1["1 · Activar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Activación por criterios aprobados"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Coordinar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Canal alternativo obligatorio"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Comunicar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Mensaje externo autorizado"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["El comité se activa sin criterio o sin autoridad"]:::amen
  g1_2["La falla del canal primario paraliza la coordinación"]:::amen
  g1_3["Un mensaje externo revela información no validada"]:::amen
  g1_4["No se sabe quién autorizó un mensaje"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · IR-8"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · IR-4"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CP-2"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CP-8"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · IR-6"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Activar** — _¿Cuándo y quién?_<br>Si falla: crisis sin comité.
- **2 · Coordinar** — _¿Por qué canal?_<br>Si falla: coordinación imposible.
- **3 · Comunicar** — _¿Quién autoriza?_<br>Si falla: mensajes contradictorios.
- **4 · Registrar** — _¿Qué se decidió?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Activar | Activación por criterios aprobados | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Coordinar | Canal alternativo obligatorio | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Comunicar | Mensaje externo autorizado | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [El comité se activa sin criterio o sin autoridad](Validacion.md#v01) · [La falla del canal primario paraliza la coordinación](Validacion.md#v02) · [Un mensaje externo revela información no validada](Validacion.md#v03) · [No se sabe quién autorizó un mensaje](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · IR-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-6](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | El comité se activa sin criterio o sin autoridad | Criterios de activación aprobados | Activación por criterios aprobados | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | D · Denegación de servicio | La falla del canal primario paraliza la coordinación | Canal alternativo | Canal alternativo obligatorio | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | I · Divulgación de información | Un mensaje externo revela información no validada | Mensajes autorizados antes de salir | Mensaje externo autorizado | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | R · Repudio | No se sabe quién autorizó un mensaje | Registro de la versión y de la autorización | Mensaje externo autorizado | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Coordinador de incidente → Comité de crisis | Informe de situación controlado | crisis_id, incident_ref, impact, decision_needed | 🔒 interno | El comité verifica los criterios de activación, los roles y la autoridad; Legal valida el mensaje. |
| F05 | Comité de crisis → Mensaje validado | Aprobación | mensaje, aprobador | 🔒 interno | Nada sale sin validación |
| F06 | Comité de crisis → Canal alterno fuera de banda | Selección de canal | canal, destinatarios | 🔒 interno | El canal no depende de la infraestructura afectada |
| F02 | Comité de crisis → Partes interesadas autorizadas | Comunicaciones y decisiones | crisis_id, decision, message_ref, recipient_group | 🔒 interno | El canal confirma destinatarios y recepción; se registra la versión del mensaje. |
| F03 | Comité de crisis → Coordinador de incidente | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Comité de crisis → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"crisis_id": "CR-01", "incident_ref": "INC-01", "decision": "comunicar", "message_ref": "MSG-01", "recipient_group": "clientes"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Activación por criterios aprobados | `aprobados` | Comité de crisis | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-8: Incident Response Plan; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: Incident Handling | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Canal alternativo obligatorio | `requerido` | Comité de crisis | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-2: Contingency Plan; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-8: Telecommunications Services | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Mensaje externo autorizado | `autorizado` | Comité de crisis | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-6: Incident Reporting | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Activación por criterios aprobados | `aprobados` | el comité se activa con criterios definidos (impacto, alcance, duración) | Crisis sin respuesta coordinada, o comités activados sin necesidad. | Criterios muy bajos activan el comité de forma excesiva. | V01 |
| Canal alternativo obligatorio | `requerido` | existe un canal alternativo fuera del habitual, probado y conocido por el comité | La coordinación depende del sistema que falló. | Mantener un canal paralelo cuesta y requiere ensayo. | V02 |
| Mensaje externo autorizado | `autorizado` | todo mensaje externo lo autoriza la función responsable y se registra la versión | Mensajes contradictorios o no validados. | La autorización demora comunicaciones urgentes; se prepararán plantillas. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Comité de crisis | [Parámetros del componente](config.yaml) | [Activación por criterios aprobados](Validacion.md#v01)<br>[Canal alternativo obligatorio](Validacion.md#v02)<br>[Mensaje externo autorizado](Validacion.md#v03) |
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

- Comité incompleto: suplentes definidos.
- Información cambiante: versiones numeradas.
- Presión externa: un solo portavoz.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Aprobar los criterios de activación.
2. Definir el canal alternativo.
3. Ensayar con ejercicios.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IR-8: Incident Response Plan. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IR-4: Incident Handling. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CP-2: Contingency Plan. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CP-8: Telecommunications Services. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IR-6: Incident Reporting. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
