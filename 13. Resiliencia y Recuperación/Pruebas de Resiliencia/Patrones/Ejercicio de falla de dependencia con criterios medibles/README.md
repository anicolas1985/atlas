# Ejercicio de falla de dependencia con criterios medibles

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Un ejercicio de falla controlada mide tiempos reales contra objetivos aprobados, con alcance autorizado y condiciones de parada.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Plan autorizado, condiciones de parada, medición de RTO y RPO, comparación con objetivos y repetición tras corregir |
| Fuera de alcance | Diseño de la arquitectura resiliente |

## Aplicabilidad

**Úsalo cuando:** se afirma que un servicio resiste la falla de una dependencia, pero nunca se ha probado con una medición.

**No lo uses (o adáptalo) cuando:** no existe un entorno autorizado ni objetivos medibles.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** El equipo asegura que el servicio sobrevive a la caída de la base de datos secundaria. Nunca lo probaron. Cuando ocurre, tarda cuarenta minutos en recuperar y un cliente pierde datos de media hora: el objetivo era cinco minutos.

**La idea.** El coordinador define un escenario, un alcance autorizado y condiciones de parada. Un observador mide los tiempos reales de recuperación y de pérdida de datos. El evaluador los compara con los objetivos aprobados y confirma la evidencia; las mejoras entran al backlog y se repite la prueba tras corregir.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se diseña con criterios medibles**

El ejercicio define la dependencia, el criterio de éxito y la condición de parada.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORI["Coordinación del ejercicio<br/>&nbsp;"]
  A["🧑‍💼 Coordinador de ejercicio<br/>define el ejercicio"]
 end
 subgraph ENT["Entorno y observador<br/>&nbsp;"]
  B["🛡️ Entorno autorizado y observador"]
  CRI[/"🎯 Criterios medibles"/]
 end
 A -->|"F01 · plan de ejercicio"| B
 B -->|"F05 · definir criterios"| CRI
 B -->|"F03 · resultado"| A
 style ORI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style ENT fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Coordinador de ejercicio → Entorno autorizado y observador | Plan de prueba y autorización | exercise_id, scenario, target, objective_ref, stop_condition | 🔒 interno | El coordinador verifica alcance y condiciones de parada; el observador registra los tiempos. |
| F05 | Entorno autorizado y observador → Criterios medibles | Definición | métrica, umbral | 🔒 interno | Sin criterio medible no hay ejercicio |
| F03 | Entorno autorizado y observador → Coordinador de ejercicio | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se ejecuta en entorno autorizado**

Un observador mide tiempos y resultados; ante la condición de parada se detiene.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ENT["Entorno y observador<br/>&nbsp;"]
  B["🛡️ Entorno autorizado y observador"]
  PAR{{"🛑 Condición de parada"}}
 end
 subgraph OPS["Evidencia protegida<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F06 · evaluar condición de parada"| PAR
 B -.->|"F04 · decisión y correlación"| L
 style ENT fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Entorno autorizado y observador → Condición de parada | Evaluación | impacto, tiempo | 🔒 interno | La parada tiene precedencia |
| F04 | Entorno autorizado y observador → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

**3. Se registran mejoras y retest**

Los hallazgos van a un backlog con dueño y fecha de nueva prueba.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ENT["Entorno y observador<br/>&nbsp;"]
  B["🛡️ Entorno autorizado y observador"]
 end
 subgraph BKL["Backlog<br/>&nbsp;"]
  C["📋 Backlog de mejoras y retest"]
 end
 B -->|"F02 · resultado medido"| C
 style ENT fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style BKL fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Entorno autorizado y observador → Backlog de mejoras y retest | Resultado medido | exercise_id, observed_rto_seconds, observed_rpo_seconds, target_ref, status | 🔒 interno | El evaluador compara con objetivos aprobados y confirma la evidencia; no usa números inventados. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 🧑‍💼 Coordinador de ejercicio<br/>define el ejercicio
 participant n_B as 🛡️ Entorno autorizado y observador
 participant n_CRI as 🎯 Criterios medibles
 participant n_PAR as 🛑 Condición de parada
 participant n_C as 📋 Backlog de mejoras y retest
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_CRI: 1. Se diseña con criterios medibles
 n_A->>n_B: F01 · plan de ejercicio
 n_B->>n_CRI: F05 · definir criterios
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_L: 2. Se ejecuta en entorno autorizado
 n_B->>n_PAR: F06 · evaluar condición de parada
 n_B-->>n_L: F04 · decisión y correlación
 end
 rect rgb(255,244,229)
 Note over n_B,n_C: 3. Se registran mejoras y retest
 n_B->>n_C: F02 · resultado medido
 end
```
<!-- /atlas:secuencia -->

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Autorizar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Alcance de prueba autorizado"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Acotar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Condición de parada obligatoria"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Medir"]
  direction TB
  sp3[" "]:::sep
  c3_1["Retest tras la corrección"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["El ejercicio afecta a sistemas fuera del alcance"]:::amen
  g1_2["El ejercicio excede el impacto aceptado"]:::amen
  g1_3["Un resultado sin medición real"]:::amen
  g1_4["Las correcciones no se verifican"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CP-4"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · CA-8"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CA-5"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Autorizar** — _¿Qué se prueba?_<br>Si falla: pruebas con daño real.
- **2 · Acotar** — _¿Cuándo se detiene?_<br>Si falla: impacto excesivo.
- **3 · Medir** — _¿Cuánto tardó?_<br>Si falla: afirmaciones sin datos.
- **4 · Registrar** — _¿Qué se encontró?_<br>Si falla: sin evidencia.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Autorizar | Alcance de prueba autorizado | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Acotar | Condición de parada obligatoria | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Medir | Retest tras la corrección | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [El ejercicio afecta a sistemas fuera del alcance](Validacion.md#v01) · [El ejercicio excede el impacto aceptado](Validacion.md#v02) · [Un resultado sin medición real](Validacion.md#v01) · [Las correcciones no se verifican](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · CP-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-5](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | El ejercicio afecta a sistemas fuera del alcance | Alcance autorizado | Alcance de prueba autorizado | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | D · Denegación de servicio | El ejercicio excede el impacto aceptado | Condición de parada | Condición de parada obligatoria | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | R · Repudio | Un resultado sin medición real | Medición por observador | Alcance de prueba autorizado | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | Las correcciones no se verifican | Repetir tras corregir | Retest tras la corrección | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Coordinador de ejercicio → Entorno autorizado y observador | Plan de prueba y autorización | exercise_id, scenario, target, objective_ref, stop_condition | 🔒 interno | El coordinador verifica alcance y condiciones de parada; el observador registra los tiempos. |
| F05 | Entorno autorizado y observador → Criterios medibles | Definición | métrica, umbral | 🔒 interno | Sin criterio medible no hay ejercicio |
| F06 | Entorno autorizado y observador → Condición de parada | Evaluación | impacto, tiempo | 🔒 interno | La parada tiene precedencia |
| F02 | Entorno autorizado y observador → Backlog de mejoras y retest | Resultado medido | exercise_id, observed_rto_seconds, observed_rpo_seconds, target_ref, status | 🔒 interno | El evaluador compara con objetivos aprobados y confirma la evidencia; no usa números inventados. |
| F03 | Entorno autorizado y observador → Coordinador de ejercicio | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Entorno autorizado y observador → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"exercise_id": "EX-01", "scenario": "falla de dependencia", "observed_rto_seconds": 300, "observed_rpo_seconds": 60, "target_ref": "OBJ-01", "status": "pass"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Alcance de prueba autorizado | `autorizado` | Entorno autorizado y observador | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-4: Contingency Plan Testing; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-8: Penetration Testing | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Condición de parada obligatoria | `requerida` | Coordinador de ejercicio | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-4: Contingency Plan Testing | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Retest tras la corrección | `requerido` | Backlog de mejoras | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-4: Contingency Plan Testing; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-5: Plan of Action and Milestones | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Alcance de prueba autorizado | `autorizado` | el ejercicio solo toca los sistemas autorizados, en la ventana acordada | Un ejercicio provoca una caída real. | Un alcance estrecho puede dejar sin probar interacciones. | V01 |
| Condición de parada obligatoria | `requerida` | todo ejercicio define cuándo se detiene para limitar el impacto | El ejercicio causa más daño que el beneficio. | Paradas muy sensibles cortan el ejercicio antes de aprender. | V02 |
| Retest tras la corrección | `requerido` | tras corregir una brecha, se repite la prueba para comprobar la mejora | Mejoras que nunca se verifican. | Repetir consume capacidad y tiempo. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Entorno autorizado y observador | [Parámetros del componente](config.yaml) | [Alcance de prueba autorizado](Validacion.md#v01) |
| Coordinador de ejercicio | [Parámetros del componente](config.yaml) | [Condición de parada obligatoria](Validacion.md#v02) |
| Backlog de mejoras | [Parámetros del componente](config.yaml) | [Retest tras la corrección](Validacion.md#v03) |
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

- Impacto inesperado: parada inmediata y análisis.
- Objetivo incumplido: mejora priorizada y retest.
- Falta de observador: no se ejecuta.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Definir objetivos medibles.
2. Montar el entorno autorizado.
3. Repetir tras corregir.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CP-4: Contingency Plan Testing. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CA-8: Penetration Testing. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CA-5: Plan of Action and Milestones. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
