# Guardrail organizacional de creación de recursos

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Una política organizacional limita lo que se puede crear en las cuentas de trabajo, aunque el permiso individual lo permita.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Política de límites a nivel de organización, denegaciones explícitas contextuales y verificación del rechazo real |
| Fuera de alcance | Permisos individuales de cada cuenta y gestión de la cuenta de administración |

## Aplicabilidad

**Úsalo cuando:** los equipos tienen cuentas cloud con libertad para crear recursos y necesitas límites que no dependan de cada equipo.

**No lo uses (o adáptalo) cuando:** hay una sola cuenta y un equipo, con controles equivalentes a nivel de cuenta.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un equipo crea un recurso de almacenamiento público en una región no autorizada. Nada lo impedía: el rol del equipo tenía permiso de crear almacenamiento y no existía ningún límite superior. El hallazgo llegó semanas después, en una revisión.

**La idea.** Una política a nivel de organización fija el máximo de lo que cualquier cuenta miembro puede hacer (por ejemplo, regiones permitidas y servicios prohibidos). El permiso individual sigue siendo necesario, pero no basta: si la política deniega, la acción falla. La plataforma verifica que el rechazo ocurra de verdad.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. La organización define guardrails**

Políticas preventivas heredadas por todas las cuentas: regiones, servicios y configuraciones prohibidas.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORG["Organización y control de cuenta<br/>&nbsp;"]
  B["🛡️ Organización y control de cuenta<br/>política máxima y denegaciones"]
  SCP[/"🚧 Política preventiva<br/>guardrail"/]
 end
 B -->|"F05 · aplicar política preventiva"| SCP
 style ORG fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Organización y control de cuenta → Política preventiva | Política de organización | regla, alcance | 🔒 interno | Heredada por todas las cuentas |

**2. El equipo crea recursos**

Una solicitud que viola el guardrail se deniega antes de crearse.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph PLA["Equipo de plataforma<br/>&nbsp;"]
  A["👤 Equipo de plataforma<br/>define límites"]
 end
 subgraph ORG["Organización y control de cuenta<br/>&nbsp;"]
  B["🛡️ Organización y control de cuenta<br/>política máxima y denegaciones"]
 end
 subgraph WRK["Cuenta de workload<br/>&nbsp;"]
  C[("⚙️ Cuenta de workload<br/>sujeta al límite")]
 end
 A -->|"F01 · política y asignación"| B
 B -->|"F02 · acción y evento de auditoría"| C
 B -->|"F03 · resultado"| A
 style PLA fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style ORG fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style WRK fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Equipo de plataforma → Organización y control de cuenta | API cloud autenticada | account_ref, action, region, principal | 🔒 interno | La política limita los permisos máximos de las cuentas miembro; el permiso IAM sigue requiriendo autorización. |
| F02 | Organización y control de cuenta → Cuenta de workload | API cloud y evento de auditoría | action, decision, policy_ref | 🔒 interno | El servicio de auditoría registra el evento; la plataforma verifica que el rechazo ocurra de verdad. |
| F03 | Organización y control de cuenta → Equipo de plataforma | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Las excepciones son acotadas**

Una excepción tiene alcance, dueño y vencimiento y queda registrada.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph PLA["Equipo de plataforma<br/>&nbsp;"]
  A["👤 Equipo de plataforma<br/>define límites"]
 end
 subgraph ORG["Organización y control de cuenta<br/>&nbsp;"]
  B["🛡️ Organización y control de cuenta<br/>política máxima y denegaciones"]
  EXC[/"📝 Excepción con vencimiento"/]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 A -->|"F06 · solicitar excepción"| EXC
 B -.->|"F04 · decisión y correlación"| L
 style PLA fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style ORG fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Equipo de plataforma → Excepción con vencimiento | Solicitud de excepción | recurso, alcance, motivo | 🔒 interno | La excepción vence y tiene dueño |
| F04 | Organización y control de cuenta → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟨 Gobierno y decisión · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Equipo de plataforma<br/>define límites
 participant n_B as 🛡️ Organización y control de cuenta<br/>política máxima y denegaciones
 participant n_SCP as 🚧 Política preventiva<br/>guardrail
 participant n_EXC as 📝 Excepción con vencimiento
 participant n_C as ⚙️ Cuenta de workload<br/>sujeta al límite
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_B,n_SCP: 1. La organización define guardrails
 n_B->>n_SCP: F05 · aplicar política preventiva
 end
 rect rgb(236,253,245)
 Note over n_A,n_C: 2. El equipo crea recursos
 n_A->>n_B: F01 · política y asignación
 n_B->>n_C: F02 · acción y evento de auditoría
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_A,n_L: 3. Las excepciones son acotadas
 n_A->>n_EXC: F06 · solicitar excepción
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
 subgraph S1["1 · Fijar el límite"]
  direction TB
  sp1[" "]:::sep
  c1_1["Alcance de la política en las cuentas miembro"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Denegar con contexto"]
  direction TB
  sp2[" "]:::sep
  c2_1["Denegaciones explícitas contextuales"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Reconocer lo no cubierto"]
  direction TB
  sp3[" "]:::sep
  c3_1["Cuenta de administración no cubierta"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un permiso individual excede lo que la organización permite"]:::amen
  g1_2["Una denegación demasiado amplia bloquea operaciones legítimas"]:::amen
  g1_3["La política no se aplica a la cuenta de administración"]:::amen
  g1_4["No se verifica que la política realmente deniegue"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · CM-7"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Fijar el límite** — _¿Qué se puede hacer como máximo?_<br>Si falla: cuentas sin techo.
- **2 · Denegar con contexto** — _¿Qué se prohíbe?_<br>Si falla: límites amplios o ausentes.
- **3 · Reconocer lo no cubierto** — _¿Qué queda fuera?_<br>Si falla: falsa sensación de cobertura.
- **4 · Registrar** — _¿Qué se denegó?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Fijar el límite | Alcance de la política en las cuentas miembro | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Denegar con contexto | Denegaciones explícitas contextuales | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Reconocer lo no cubierto | Cuenta de administración no cubierta | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Un permiso individual excede lo que la organización permite](Validacion.md#v01) · [Una denegación demasiado amplia bloquea operaciones legítimas](Validacion.md#v02) · [La política no se aplica a la cuenta de administración](Validacion.md#v03) · [No se verifica que la política realmente deniegue](Validacion.md#v01)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Un permiso individual excede lo que la organización permite | Política máxima en la organización | Alcance de la política en las cuentas miembro | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | D · Denegación de servicio | Una denegación demasiado amplia bloquea operaciones legítimas | Denegaciones explícitas contextuales | Denegaciones explícitas contextuales | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | La política no se aplica a la cuenta de administración | Documentar la cuenta de administración como no cubierta | Cuenta de administración no cubierta | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | R · Repudio | No se verifica que la política realmente deniegue | Prueba de rechazo real | Alcance de la política en las cuentas miembro | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Organización y control de cuenta → Política preventiva | Política de organización | regla, alcance | 🔒 interno | Heredada por todas las cuentas |
| F01 | Equipo de plataforma → Organización y control de cuenta | API cloud autenticada | account_ref, action, region, principal | 🔒 interno | La política limita los permisos máximos de las cuentas miembro; el permiso IAM sigue requiriendo autorización. |
| F02 | Organización y control de cuenta → Cuenta de workload | API cloud y evento de auditoría | action, decision, policy_ref | 🔒 interno | El servicio de auditoría registra el evento; la plataforma verifica que el rechazo ocurra de verdad. |
| F06 | Equipo de plataforma → Excepción con vencimiento | Solicitud de excepción | recurso, alcance, motivo | 🔒 interno | La excepción vence y tiene dueño |
| F03 | Organización y control de cuenta → Equipo de plataforma | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Organización y control de cuenta → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"account_ref": "acct-lab", "action": "s3:CreateBucket", "region": "region-no-permitida", "decision": "deny", "policy_ref": "SCP-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Alcance de la política en las cuentas miembro | `unidades de las cuentas miembro` | Organización y control de cuenta | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: Access Enforcement; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-7: Least Functionality | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Denegaciones explícitas contextuales | `por contexto` | Organización y control de cuenta | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-7: Least Functionality | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Cuenta de administración no cubierta | `documentada` | Organización y control de cuenta | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: Least Privilege | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Alcance de la política en las cuentas miembro | `unidades de las cuentas miembro` | aplicar la política a las unidades que contienen cuentas de trabajo | Cuentas fuera del alcance escapan al límite. | Un alcance sin pruebas puede romper cuentas existentes. | V01 |
| Denegaciones explícitas contextuales | `por contexto` | denegar por servicio, región o condición, con excepciones por unidades | Un solo límite amplio impide el trabajo y se desactiva. | Demasiadas excepciones lo debilitan. | V02 |
| Cuenta de administración no cubierta | `documentada` | la política no restringe a la cuenta de administración; esa cuenta debe tener otros controles y uso mínimo | Se asume cobertura que no existe. | Controles extra sobre esa cuenta añaden operación. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Organización y control de cuenta | [Parámetros del componente](config.yaml) | [Alcance de la política en las cuentas miembro](Validacion.md#v01)<br>[Denegaciones explícitas contextuales](Validacion.md#v02)<br>[Cuenta de administración no cubierta](Validacion.md#v03) |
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

- Política rompe una operación legítima: excepción por unidad con revisión.
- Cuenta nueva: se incorpora al alcance automáticamente.
- Cambio de la política: probado en una unidad de prueba antes.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Definir el límite máximo.
2. Aplicarlo por unidades.
3. Probar el rechazo real.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-3: Access Enforcement. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-7: Least Functionality. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-6: Least Privilege. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
