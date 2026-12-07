# Política declarativa de admisión

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Una política declarativa y versionada decide si un cambio se admite, y el punto de aplicación bloquea y registra con correlación.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Política versionada, pruebas de la política, decisión por regla y aplicación en el punto de admisión |
| Fuera de alcance | Definición de qué políticas debe tener la organización |

## Aplicabilidad

**Úsalo cuando:** las reglas de seguridad de infraestructura viven en documentos y se aplican a mano o por revisión.

**No lo uses (o adáptalo) cuando:** hay muy pocas reglas y una revisión manual con evidencia.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Una regla dice «los almacenamientos no deben ser públicos», pero solo está en un documento. Un cambio de laboratorio la incumple y se despliega porque nadie lo revisa. Al implementarla como código, una regla mal escrita deja pasar casi todo y nadie lo nota porque no tiene pruebas.

**La idea.** La regla se expresa como política versionada y con pruebas. El punto de aplicación consulta al motor para cada cambio: si la regla deniega, bloquea y registra con una correlación. Si el motor no responde, el comportamiento es explícito (fallar cerrado para esta regla).
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se solicita crear o cambiar un recurso**

El solicitante envía la definición del recurso al punto de aplicación.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SOL["Solicitante de recurso<br/>&nbsp;"]
  A["👤 Solicitante de recurso<br/>propone un recurso"]
 end
 subgraph MOT["Motor de políticas<br/>&nbsp;"]
  B["🛡️ Motor de políticas<br/>regla versionada y probada"]
 end
 A -->|"F01 · objeto y contexto"| B
 style SOL fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style MOT fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Solicitante de recurso → Motor de políticas | JSON del objeto y su contexto | kind, public_access, namespace, policy_version | 🔒 interno | El motor valida la entrada y la regla versionada; el punto de aplicación verifica la decisión y maneja la indisponibilidad. |

**2. El motor evalúa la política**

Compara la definición con la política versionada y las excepciones vigentes.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph MOT["Motor de políticas<br/>&nbsp;"]
  B["🛡️ Motor de políticas<br/>regla versionada y probada"]
  POL[/"📜 Política declarativa versionada"/]
  EXC[/"📝 Excepción acotada"/]
 end
 B -->|"F05 · leer política versionada"| POL
 B -->|"F06 · buscar excepción vigente"| EXC
 style MOT fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Motor de políticas → Política declarativa versionada | Lectura de política | policy_version | 🔒 interno | Solo políticas aprobadas |
| F06 | Motor de políticas → Excepción acotada | Consulta de excepción | recurso, alcance | 🔒 interno | Excepción vencida: no aplica |

**3. El punto de aplicación obedece**

Admite o rechaza y devuelve el motivo.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SOL["Solicitante de recurso<br/>&nbsp;"]
  A["👤 Solicitante de recurso<br/>propone un recurso"]
 end
 subgraph MOT["Motor de políticas<br/>&nbsp;"]
  B["🛡️ Motor de políticas<br/>regla versionada y probada"]
 end
 subgraph PUN["Punto de aplicación<br/>&nbsp;"]
  C[("⚙️ Punto de aplicación<br/>bloquea o admite")]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · decisión"| C
 B -->|"F03 · resultado"| A
 B -.->|"F04 · decisión y correlación"| L
 style SOL fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style MOT fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style PUN fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Motor de políticas → Punto de aplicación | Respuesta de decisión | allow, reason, policy_version | 🔒 interno | El punto de aplicación bloquea el cambio y registra la correlación. |
| F03 | Motor de políticas → Solicitante de recurso | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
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
 participant n_A as 👤 Solicitante de recurso<br/>propone un recurso
 participant n_B as 🛡️ Motor de políticas<br/>regla versionada y probada
 participant n_POL as 📜 Política declarativa versionada
 participant n_EXC as 📝 Excepción acotada
 participant n_C as ⚙️ Punto de aplicación<br/>bloquea o admite
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se solicita crear o cambiar un recurso
 n_A->>n_B: F01 · objeto y contexto
 end
 rect rgb(236,253,245)
 Note over n_B,n_EXC: 2. El motor evalúa la política
 n_B->>n_POL: F05 · leer política versionada
 n_B->>n_EXC: F06 · buscar excepción vigente
 end
 rect rgb(255,244,229)
 Note over n_A,n_L: 3. El punto de aplicación obedece
 n_B->>n_C: F02 · decisión
 n_B->>n_A: F03 · resultado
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
 subgraph S1["1 · Escribir la regla"]
  direction TB
  sp1[" "]:::sep
  c1_1["Pruebas de política obligatorias"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Imponer"]
  direction TB
  sp2[" "]:::sep
  c2_1["Modo de aplicación en laboratorio"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Fallar con criterio"]
  direction TB
  sp3[" "]:::sep
  c3_1["Denegación por defecto para esta regla"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un objeto que incumple la regla se admite"]:::amen
  g1_2["Una regla mal escrita deja pasar casi todo"]:::amen
  g1_3["El motor no responde y se admite todo"]:::amen
  g1_4["No se sabe qué versión de la política decidió"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CM-6"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · CM-7"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SA-11"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Escribir la regla** — _¿Qué se prohíbe?_<br>Si falla: reglas sin dueño.
- **2 · Imponer** — _¿Se aplica en admisión?_<br>Si falla: reglas que no bloquean.
- **3 · Fallar con criterio** — _¿Qué pasa si el motor cae?_<br>Si falla: admisión abierta por falla.
- **4 · Registrar** — _¿Qué regla decidió?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Escribir la regla | Pruebas de política obligatorias | [Validacion.md#v03](Validacion.md#v03) |
| 2 · Imponer | Modo de aplicación en laboratorio | [Validacion.md#v01](Validacion.md#v01) |
| 3 · Fallar con criterio | Denegación por defecto para esta regla | [Validacion.md#v02](Validacion.md#v02) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Un objeto que incumple la regla se admite](Validacion.md#v01) · [Una regla mal escrita deja pasar casi todo](Validacion.md#v03) · [El motor no responde y se admite todo](Validacion.md#v02) · [No se sabe qué versión de la política decidió](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · CM-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Un objeto que incumple la regla se admite | Regla aplicada en el punto de admisión | Modo de aplicación en laboratorio | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | T · Manipulación | Una regla mal escrita deja pasar casi todo | Pruebas obligatorias de la política | Pruebas de política obligatorias | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | El motor no responde y se admite todo | Denegar por defecto para esta regla | Denegación por defecto para esta regla | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | R · Repudio | No se sabe qué versión de la política decidió | Versión de política en la decisión | Pruebas de política obligatorias | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Solicitante de recurso → Motor de políticas | JSON del objeto y su contexto | kind, public_access, namespace, policy_version | 🔒 interno | El motor valida la entrada y la regla versionada; el punto de aplicación verifica la decisión y maneja la indisponibilidad. |
| F05 | Motor de políticas → Política declarativa versionada | Lectura de política | policy_version | 🔒 interno | Solo políticas aprobadas |
| F06 | Motor de políticas → Excepción acotada | Consulta de excepción | recurso, alcance | 🔒 interno | Excepción vencida: no aplica |
| F02 | Motor de políticas → Punto de aplicación | Respuesta de decisión | allow, reason, policy_version | 🔒 interno | El punto de aplicación bloquea el cambio y registra la correlación. |
| F03 | Motor de políticas → Solicitante de recurso | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Motor de políticas → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"kind": "Storage", "public_access": true, "namespace": "lab", "policy_version": "v1", "allow": false, "reason": "public-storage"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Modo de aplicación en laboratorio | `imponer en laboratorio` | Punto de aplicación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-6: Configuration Settings; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-7: Least Functionality | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Denegación por defecto para esta regla | `deny` | Motor de políticas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-11: Developer Testing and Evaluation | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Pruebas de política obligatorias | `requeridas` | Motor de políticas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: Configuration Change Control | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Modo de aplicación en laboratorio | `imponer en laboratorio` | imponer la regla en laboratorio antes de generalizar; modo auditoría solo temporal | Una regla en modo auditoría nunca bloquea. | Imponer sin ensayar rompe despliegues legítimos. | V01 |
| Denegación por defecto para esta regla | `deny` | si el motor falla o no hay decisión, esta regla deniega | Una caída del motor deja pasar lo prohibido. | Una denegación por caída bloquea despliegues legítimos. | V02 |
| Pruebas de política obligatorias | `requeridas` | cada regla tiene casos que permiten y que deniegan, y se ejecutan en cada cambio | Una regla errónea no se detecta. | Mantener casos requiere esfuerzo. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Punto de aplicación | [Parámetros del componente](config.yaml) | [Modo de aplicación en laboratorio](Validacion.md#v01) |
| Motor de políticas | [Parámetros del componente](config.yaml) | [Denegación por defecto para esta regla](Validacion.md#v02)<br>[Pruebas de política obligatorias](Validacion.md#v03) |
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

- Motor caído: la regla deniega; nunca se admite lo prohibido por ausencia.
- Regla con falsos positivos: excepción acotada con vencimiento.
- Cambio de la regla: probado y desplegado por etapas.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Escribir las reglas como código.
2. Añadir las pruebas.
3. Aplicarlas en la admisión.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-6: Configuration Settings. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-7: Least Functionality. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SA-11: Developer Testing and Evaluation. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-3: Configuration Change Control. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
