# Decisión delegada y registro de autoridad

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Cada decisión de seguridad la toma un comité o rol con mandato vigente, queda en un acta versionada y tiene fecha de revisión.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Mandato y delegación vigentes, quórum, conflictos de interés, acta versionada y fecha de revisión |
| Fuera de alcance | Ejecución técnica de las decisiones |

## Aplicabilidad

**Úsalo cuando:** las decisiones de seguridad se toman sin mandato claro o se aprueban por quien ya no tiene la autoridad.

**No lo uses (o adáptalo) cuando:** la organización es muy pequeña y una persona decide todo.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Una excepción de seguridad la aprobó un gerente que había cambiado de puesto tres meses atrás. Nadie revisó su vigencia. Cuando hay un incidente, se descubre que la decisión no estaba bajo su mandato y no se puede defender ante el regulador.

**La idea.** La secretaría arma el expediente con la decisión, el alcance y el riesgo. Cotejó el mandato, la delegación, la vigencia y el quórum; los miembros declaran conflictos. La decisión queda en un acta versionada con responsable y fecha de revisión.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El expediente llega al comité**

La secretaría arma el expediente con el alcance y el riesgo; coteja mandato, delegación, vigencia y quórum.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SEC["Secretaría de gobierno<br/>&nbsp;"]
  A["👤 Secretaría de gobierno<br/>arma el expediente"]
 end
 subgraph COM["Comité con mandato<br/>&nbsp;"]
  B["🛡️ Comité con mandato<br/>mandato, vigencia, quórum"]
  MAN[/"📜 Mandato y delegaciones<br/>vigencia y quórum"/]
 end
 A -->|"F05 · cotejar mandato y vigencia"| MAN
 A -->|"F01 · expediente"| B
 style SEC fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style COM fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Secretaría de gobierno → Mandato y delegaciones | Consulta de mandato | authority_ref, vigencia, quórum | 🔒 interno | Se rechaza una delegación vencida o sin quórum |
| F01 | Secretaría de gobierno → Comité con mandato | Expediente y flujo de aprobación | decision_id, scope, authority_ref, risk_ref | 🔒 interno | La secretaría coteja mandato, delegación, vigencia y quórum; los miembros declaran conflictos. |

**2. El comité decide con mandato**

Cada miembro declara conflictos y la decisión la toma el rol que el mandato define.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SEC["Secretaría de gobierno<br/>&nbsp;"]
  A["👤 Secretaría de gobierno<br/>arma el expediente"]
 end
 subgraph COM["Comité con mandato<br/>&nbsp;"]
  B["🛡️ Comité con mandato<br/>mandato, vigencia, quórum"]
  CI{{"⚠️ Declaración de conflicto de interés"}}
 end
 subgraph REG["Registro de decisiones<br/>&nbsp;"]
  C[("⚙️ Registro de decisiones<br/>acta versionada")]
 end
 B -->|"F06 · declarar conflictos"| CI
 B -->|"F02 · acta"| C
 B -->|"F03 · resultado"| A
 style SEC fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style COM fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style REG fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Comité con mandato → Declaración de conflicto de interés | Declaración | miembro, conflicto, abstención | 🔒 interno | El miembro conflictuado no vota |
| F02 | Comité con mandato → Registro de decisiones | Acta versionada con control de acceso | decision_id, status, owner, review_date | 🔒 interno | El custodio comprueba que los aprobadores estén autorizados y preserva la versión. |
| F03 | Comité con mandato → Secretaría de gobierno | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. El acta queda versionada y revisable**

La decisión se registra con responsable y fecha de revisión.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph COM["Comité con mandato<br/>&nbsp;"]
  B["🛡️ Comité con mandato<br/>mandato, vigencia, quórum"]
 end
 subgraph REG["Registro de decisiones<br/>&nbsp;"]
  C[("⚙️ Registro de decisiones<br/>acta versionada")]
  L[("🗄️ Registro protegido")]
  REV{{"⏱️ Agenda de revisión"}}
 end
 C -->|"F07 · fijar fecha de revisión"| REV
 B -.->|"F04 · decisión y correlación"| L
 style COM fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style REG fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Registro de decisiones → Agenda de revisión | Evento programado | decision_id, review_date | 🔒 interno | Una decisión sin fecha de revisión se rechaza |
| F04 | Comité con mandato → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟨 Gobierno y decisión · 🟪 Datos. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Secretaría de gobierno<br/>arma el expediente
 participant n_B as 🛡️ Comité con mandato<br/>mandato, vigencia, quórum
 participant n_MAN as 📜 Mandato y delegaciones<br/>vigencia y quórum
 participant n_CI as ⚠️ Declaración de conflicto de interés
 participant n_C as ⚙️ Registro de decisiones<br/>acta versionada
 participant n_L as 🗄️ Registro protegido
 participant n_REV as ⏱️ Agenda de revisión
 rect rgb(224,242,254)
 Note over n_A,n_MAN: 1. El expediente llega al comité
 n_A->>n_MAN: F05 · cotejar mandato y vigencia
 n_A->>n_B: F01 · expediente
 end
 rect rgb(236,253,245)
 Note over n_A,n_C: 2. El comité decide con mandato
 n_B->>n_CI: F06 · declarar conflictos
 n_B->>n_C: F02 · acta
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_REV: 3. El acta queda versionada y revisable
 n_C->>n_REV: F07 · fijar fecha de revisión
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
 subgraph S1["1 · Verificar el mandato"]
  direction TB
  sp1[" "]:::sep
  c1_1["Registro de delegaciones obligatorio"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Decidir"]
  direction TB
  sp2[" "]:::sep
  c2_1["Rol de aprobación definido por el mandato"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Registrar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Fecha de revisión obligatoria"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Revisar"]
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Aprueba quien no tiene mandato vigente"]:::amen
  g1_2["Se decide sin quórum"]:::amen
  g1_3["Una decisión no se puede atribuir"]:::amen
  g1_4["Una decisión envejece sin revisarse"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · PM-2"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · PM-1"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · PM-3"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CA-2"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Verificar el mandato** — _¿Quién puede decidir?_<br>Si falla: aprobaciones sin autoridad.
- **2 · Decidir** — _¿Con qué rol?_<br>Si falla: roles no autorizados.
- **3 · Registrar** — _¿Queda el acta?_<br>Si falla: decisiones perdidas.
- **4 · Revisar** — _¿Sigue vigente?_<br>Si falla: decisiones eternas.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Verificar el mandato | Registro de delegaciones obligatorio | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Decidir | Rol de aprobación definido por el mandato | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Registrar | Fecha de revisión obligatoria | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Revisar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Aprueba quien no tiene mandato vigente](Validacion.md#v01) · [Se decide sin quórum](Validacion.md#v02) · [Una decisión no se puede atribuir](Validacion.md#v03) · [Una decisión envejece sin revisarse](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · PM-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PM-1](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PM-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-2](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Aprueba quien no tiene mandato vigente | Registro de delegaciones | Registro de delegaciones obligatorio | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | T · Manipulación | Se decide sin quórum | Quórum verificado | Rol de aprobación definido por el mandato | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | R · Repudio | Una decisión no se puede atribuir | Acta versionada | Fecha de revisión obligatoria | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | Una decisión envejece sin revisarse | Fecha de revisión | Fecha de revisión obligatoria | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Secretaría de gobierno → Mandato y delegaciones | Consulta de mandato | authority_ref, vigencia, quórum | 🔒 interno | Se rechaza una delegación vencida o sin quórum |
| F01 | Secretaría de gobierno → Comité con mandato | Expediente y flujo de aprobación | decision_id, scope, authority_ref, risk_ref | 🔒 interno | La secretaría coteja mandato, delegación, vigencia y quórum; los miembros declaran conflictos. |
| F06 | Comité con mandato → Declaración de conflicto de interés | Declaración | miembro, conflicto, abstención | 🔒 interno | El miembro conflictuado no vota |
| F02 | Comité con mandato → Registro de decisiones | Acta versionada con control de acceso | decision_id, status, owner, review_date | 🔒 interno | El custodio comprueba que los aprobadores estén autorizados y preserva la versión. |
| F07 | Registro de decisiones → Agenda de revisión | Evento programado | decision_id, review_date | 🔒 interno | Una decisión sin fecha de revisión se rechaza |
| F03 | Comité con mandato → Secretaría de gobierno | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Comité con mandato → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"decision_id": "D-01", "scope": "excepción", "authority_ref": "MAN-01", "risk_ref": "R-01", "status": "approved", "review_date": "2030-01-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Registro de delegaciones obligatorio | `requerido` | Comité con mandato | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-2: Information Security Program Leadership Role; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-1: Information Security Program Plan | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Rol de aprobación definido por el mandato | `definido por mandato` | Comité con mandato | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-2: Information Security Program Leadership Role; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-3: Information Security and Privacy Resources | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Fecha de revisión obligatoria | `obligatoria` | Registro de decisiones | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-1: Information Security Program Plan; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-2: Control Assessments | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Registro de delegaciones obligatorio | `requerido` | existe un registro vigente de quién puede decidir qué y hasta cuándo | Delegaciones que nadie puede comprobar. | Mantener el registro cuesta trabajo continuo. | V01 |
| Rol de aprobación definido por el mandato | `definido por mandato` | el rol que aprueba cada tipo de decisión surge del mandato, no de la costumbre | Se aprueba con roles no autorizados. | Un mandato muy rígido bloquea decisiones urgentes. | V02 |
| Fecha de revisión obligatoria | `obligatoria` | toda decisión tiene una fecha de revisión | Decisiones que nunca se reconsideran. | Revisar con demasiada frecuencia genera carga sin valor. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Comité con mandato | [Parámetros del componente](config.yaml) | [Registro de delegaciones obligatorio](Validacion.md#v01)<br>[Rol de aprobación definido por el mandato](Validacion.md#v02) |
| Registro de decisiones | [Parámetros del componente](config.yaml) | [Fecha de revisión obligatoria](Validacion.md#v03) |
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

- Cambio de cargo: se revoca la delegación.
- Conflicto de interés: el miembro se abstiene.
- Decisión urgente: procedimiento extraordinario con ratificación.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Redactar el mandato.
2. Crear el registro de delegaciones.
3. Programar las revisiones.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): PM-2: Information Security Program Leadership Role. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): PM-1: Information Security Program Plan. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): PM-3: Information Security and Privacy Resources. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CA-2: Control Assessments. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
