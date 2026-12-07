# Evaluación de política con excepciones acotadas

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. El gate evalúa los resultados de seguridad contra una política versionada y solo admite excepciones con alcance y vencimiento.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Integridad de resultados, evaluación de política, excepciones acotadas y decisión por digest |
| Fuera de alcance | Ejecución de las pruebas y corrección de vulnerabilidades |

## Aplicabilidad

**Úsalo cuando:** los resultados de varias herramientas se interpretan a mano y las excepciones se acumulan sin control.

**No lo uses (o adáptalo) cuando:** hay un solo control sencillo y no se admiten excepciones.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Una vulnerabilidad bloqueante recibe una excepción «temporal» para cumplir un lanzamiento. Nadie la vuelve a revisar: dieciocho meses después sigue activa y cubre también versiones nuevas del componente, donde el problema empeoró.

**La idea.** El motor de política recibe resultados íntegros, los evalúa con reglas versionadas y decide por digest. Una excepción solo cubre un hallazgo concreto, sobre un artefacto concreto y hasta una fecha; vencida, vuelve a bloquear.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Las herramientas entregan hallazgos**

Escáneres y pruebas envían hallazgos con severidad y artefacto.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph HER["Herramientas de seguridad<br/>&nbsp;"]
  A["👤 Herramientas de seguridad<br/>resultados a verificar"]
 end
 subgraph MOT["Motor de políticas<br/>&nbsp;"]
  B["🛡️ Motor de políticas<br/>reglas versionadas y excepciones"]
 end
 A -->|"F01 · hallazgos y resultados"| B
 B -->|"F03 · resultado"| A
 style HER fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style MOT fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Herramientas de seguridad → Motor de políticas | JSON de hallazgos y resultados | finding_id, severity, exploitable, artifact_digest, test_status | 🔒 interno | El motor valida la integridad del resultado, la política, el riesgo y la excepción por digest. |
| F03 | Motor de políticas → Herramientas de seguridad | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. El motor evalúa política y excepciones**

Compara con la política versionada; una excepción aplica solo si está vigente y dentro de su alcance.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph MOT["Motor de políticas<br/>&nbsp;"]
  B["🛡️ Motor de políticas<br/>reglas versionadas y excepciones"]
  POL[/"📜 Política como código<br/>versionada"/]
  EXC[/"📝 Excepción acotada<br/>dueño · alcance · vencimiento"/]
 end
 B -->|"F05 · cargar política versionada"| POL
 B -->|"F06 · buscar excepción vigente"| EXC
 style MOT fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Motor de políticas → Política como código | Lectura de política | policy_version | 🔒 interno | Solo políticas aprobadas |
| F06 | Motor de políticas → Excepción acotada | Consulta de excepciones | control, alcance, vencimiento | 🔒 interno | La excepción vencida no aplica |

**3. Se decide la promoción**

Bloquea, advierte o permite, y deja la regla y la excepción usadas.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph MOT["Motor de políticas<br/>&nbsp;"]
  B["🛡️ Motor de políticas<br/>reglas versionadas y excepciones"]
 end
 subgraph PRO["Control de promoción<br/>&nbsp;"]
  C[("⚙️ Control de promoción<br/>decisión por digest")]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · decisión versionada"| C
 B -.->|"F04 · decisión y correlación"| L
 style MOT fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style PRO fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Motor de políticas → Control de promoción | Decisión versionada | decision_id, result, rule_id, exception_ref | 🔒 interno | El desplegador comprueba la decisión para el digest exacto y no acepta resultados de otro build. |
| F04 | Motor de políticas → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Herramientas de seguridad<br/>resultados a verificar
 participant n_B as 🛡️ Motor de políticas<br/>reglas versionadas y excepciones
 participant n_POL as 📜 Política como código<br/>versionada
 participant n_EXC as 📝 Excepción acotada<br/>dueño · alcance · vencimiento
 participant n_C as ⚙️ Control de promoción<br/>decisión por digest
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Las herramientas entregan hallazgos
 n_A->>n_B: F01 · hallazgos y resultados
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_EXC: 2. El motor evalúa política y excepciones
 n_B->>n_POL: F05 · cargar política versionada
 n_B->>n_EXC: F06 · buscar excepción vigente
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se decide la promoción
 n_B->>n_C: F02 · decisión versionada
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
 subgraph S1["1 · Verificar resultados"]
  direction TB
  sp1[" "]:::sep
  c1_1["Versión de política obligatoria"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Evaluar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Resultado requerido ausente"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Excepcionar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Excepciones con alcance y vencimiento"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un resultado alterado o de otro build se acepta"]:::amen
  g1_2["Falta un resultado requerido"]:::amen
  g1_3["Excepción vencida o de alcance mayor al necesario"]:::amen
  g1_4["No se puede reconstruir por qué se aprobó"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · CA-5"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SA-11"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Verificar resultados** — _¿Los resultados son íntegros y del digest correcto?_<br>Si falla: resultados falsos o ajenos.
- **2 · Evaluar** — _¿Qué falta o incumple?_<br>Si falla: ausencias tratadas como éxito.
- **3 · Excepcionar** — _¿La excepción es acotada?_<br>Si falla: excepciones permanentes.
- **4 · Registrar** — _¿Se puede reproducir la decisión?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Verificar resultados | Versión de política obligatoria | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Evaluar | Resultado requerido ausente | [Validacion.md#v03](Validacion.md#v03) |
| 3 · Excepcionar | Excepciones con alcance y vencimiento | [Validacion.md#v02](Validacion.md#v02) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Un resultado alterado o de otro build se acepta](Validacion.md#v01) · [Falta un resultado requerido](Validacion.md#v03) · [Excepción vencida o de alcance mayor al necesario](Validacion.md#v02) · [No se puede reconstruir por qué se aprobó](Validacion.md#v01)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-11](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Un resultado alterado o de otro build se acepta | Vincular resultados al digest | Versión de política obligatoria | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | D · Denegación de servicio | Falta un resultado requerido | Un resultado requerido ausente bloquea | Resultado requerido ausente | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Excepción vencida o de alcance mayor al necesario | Excepción por hallazgo, artefacto y fecha | Excepciones con alcance y vencimiento | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | R · Repudio | No se puede reconstruir por qué se aprobó | Decisión con regla y versión de política | Versión de política obligatoria | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Herramientas de seguridad → Motor de políticas | JSON de hallazgos y resultados | finding_id, severity, exploitable, artifact_digest, test_status | 🔒 interno | El motor valida la integridad del resultado, la política, el riesgo y la excepción por digest. |
| F05 | Motor de políticas → Política como código | Lectura de política | policy_version | 🔒 interno | Solo políticas aprobadas |
| F06 | Motor de políticas → Excepción acotada | Consulta de excepciones | control, alcance, vencimiento | 🔒 interno | La excepción vencida no aplica |
| F02 | Motor de políticas → Control de promoción | Decisión versionada | decision_id, result, rule_id, exception_ref | 🔒 interno | El desplegador comprueba la decisión para el digest exacto y no acepta resultados de otro build. |
| F03 | Motor de políticas → Herramientas de seguridad | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Motor de políticas → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"decision_id": "D-01", "result": "deny", "rule_id": "R-blocking", "exception_ref": null, "policy_version": "v1"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Versión de política obligatoria | `requerida` | Motor de políticas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: Configuration Change Control | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Excepciones con alcance y vencimiento | `hallazgo, artefacto y fecha` | Motor de políticas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-5: Plan of Action and Milestones | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Resultado requerido ausente | `denegar` | Motor de políticas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-11: Developer Testing and Evaluation | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Versión de política obligatoria | `requerida` | cada decisión indica la versión de la política aplicada, de modo que se pueda reproducir | Decisiones que no se pueden explicar ni reproducir. | Versionar la política añade proceso de cambio. | V01 |
| Excepciones con alcance y vencimiento | `hallazgo, artefacto y fecha` | una excepción cubre un hallazgo en un artefacto concreto y vence en una fecha definida | Excepciones amplias y permanentes. | Excepciones muy estrechas multiplican las solicitudes. | V02 |
| Resultado requerido ausente | `denegar` | si falta un resultado requerido, el gate deniega; la ausencia no es aprobación | Un escáner caído equivale a «sin hallazgos». | Más bloqueos cuando una herramienta falla; se mitiga con redundancia. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Motor de políticas | [Parámetros del componente](config.yaml) | [Versión de política obligatoria](Validacion.md#v01)<br>[Excepciones con alcance y vencimiento](Validacion.md#v02)<br>[Resultado requerido ausente](Validacion.md#v03) |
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

- Herramienta caída: el gate deniega salvo decisión explícita con vencimiento.
- Política en conflicto con una fecha crítica: excepción formal; no se relaja la regla por defecto.
- Discrepancia entre herramientas: se aplica la regla más estricta hasta resolverla.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Versionar la política.
2. Definir excepciones por hallazgo y artefacto.
3. Medir excepciones vencidas y bloqueos.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-3: Configuration Change Control. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CA-5: Plan of Action and Milestones. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SA-11: Developer Testing and Evaluation. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
