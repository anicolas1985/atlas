# Detección de drift y verificación de cierre

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Se compara de forma continua la configuración real con la esperada, y un hallazgo solo se cierra cuando una nueva consulta lo confirma.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Cobertura de cuentas, evaluación contra línea base, hallazgos con dueño y verificación de cierre |
| Fuera de alcance | Corrección técnica de los hallazgos y respuesta a incidentes |

## Aplicabilidad

**Úsalo cuando:** la configuración cloud cambia a mano y nadie sabe qué cuentas están fuera de la línea base ni si las correcciones quedaron aplicadas.

**No lo uses (o adáptalo) cuando:** hay una cuenta pequeña con revisión manual evidenciada.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Se corrige un almacenamiento público y el hallazgo se marca como cerrado. Pero la fuente de inventario dejó de reportar esa cuenta: nadie nota que ya no se evalúa. Tres meses después el recurso vuelve a estar público y el panel sigue verde.

**La idea.** El evaluador revisa todas las cuentas autorizadas contra una línea base, identifica el dueño de cada hallazgo y, cuando los datos faltan, marca «desconocido» en lugar de «correcto». Un hallazgo se cierra solo después de volver a consultar la configuración y confirmar el cambio.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se lee el estado real**

El inventario entrega la configuración actual de los recursos.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph INV["Inventario cloud<br/>&nbsp;"]
  A["👤 Inventario cloud<br/>reporta el estado"]
 end
 subgraph EVA["Evaluador de postura<br/>&nbsp;"]
  B["🛡️ Evaluador de postura<br/>línea base, cobertura"]
 end
 A -->|"F01 · estado de los recursos"| B
 B -->|"F03 · resultado"| A
 style INV fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style EVA fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Inventario cloud → Evaluador de postura | API de lectura autenticada | resource_id, setting, observed, observed_at | 🔒 interno | El evaluador verifica cuenta, cobertura y línea base aplicable, e identifica al dueño. |
| F03 | Evaluador de postura → Inventario cloud | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se compara con la línea base**

El evaluador marca desviaciones y distingue excepciones vigentes de drift.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph EVA["Evaluador de postura<br/>&nbsp;"]
  B["🛡️ Evaluador de postura<br/>línea base, cobertura"]
  BAS[/"📐 Línea base de configuración"/]
  EXC[/"📝 Excepciones vigentes"/]
 end
 B -->|"F05 · comparar con la línea base"| BAS
 B -->|"F06 · ¿excepción vigente?"| EXC
 style EVA fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Evaluador de postura → Línea base de configuración | Comparación | recurso, control | 🔒 interno | Cada diferencia se clasifica |
| F06 | Evaluador de postura → Excepciones vigentes | Consulta de excepción | control, vencimiento | 🔒 interno | Una excepción vencida es drift |

**3. Se cierra solo con reevaluación**

Una desviación se remedia y el cierre exige una reevaluación que pase.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph EVA["Evaluador de postura<br/>&nbsp;"]
  B["🛡️ Evaluador de postura<br/>línea base, cobertura"]
 end
 subgraph BAC["Backlog de remediación<br/>&nbsp;"]
  C[("⚙️ Backlog de remediación<br/>dueño y cierre verificado")]
  RET{{"🔁 Reevaluación de cierre"}}
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · hallazgo y cierre"| C
 C -->|"F07 · solicitar reevaluación"| RET
 B -.->|"F04 · decisión y correlación"| L
 style EVA fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style BAC fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Evaluador de postura → Backlog de remediación | Hallazgo versionado | finding_id, resource_id, expected, observed, status | 🔒 interno | El dueño corrige mediante un cambio autorizado; el evaluador vuelve a consultar la configuración. |
| F07 | Backlog de remediación → Reevaluación de cierre | Evaluación | recurso, control | 🔒 interno | El cierre exige que la reevaluación pase |
| F04 | Evaluador de postura → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟨 Gobierno y decisión. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Inventario cloud<br/>reporta el estado
 participant n_B as 🛡️ Evaluador de postura<br/>línea base, cobertura
 participant n_BAS as 📐 Línea base de configuración
 participant n_EXC as 📝 Excepciones vigentes
 participant n_C as ⚙️ Backlog de remediación<br/>dueño y cierre verificado
 participant n_RET as 🔁 Reevaluación de cierre
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se lee el estado real
 n_A->>n_B: F01 · estado de los recursos
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_EXC: 2. Se compara con la línea base
 n_B->>n_BAS: F05 · comparar con la línea base
 n_B->>n_EXC: F06 · ¿excepción vigente?
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se cierra solo con reevaluación
 n_B->>n_C: F02 · hallazgo y cierre
 n_C->>n_RET: F07 · solicitar reevaluación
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
 subgraph S1["1 · Cubrir"]
  direction TB
  sp1[" "]:::sep
  c1_1["Alcance de todas las cuentas autorizadas"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · No asumir"]
  direction TB
  sp2[" "]:::sep
  c2_1["Dato faltante tratado como desconocido"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Cerrar de verdad"]
  direction TB
  sp3[" "]:::sep
  c3_1["Reevaluación obligatoria para cerrar"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Una cuenta deja de reportar y se considera correcta"]:::amen
  g1_2["Cuentas autorizadas fuera de la evaluación"]:::amen
  g1_3["Un hallazgo se cierra sin verificar"]:::amen
  g1_4["El recurso vuelve a la configuración insegura"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CA-7"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · CM-8"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CA-5"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · RA-5"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Cubrir** — _¿Qué cuentas se evalúan?_<br>Si falla: puntos ciegos.
- **2 · No asumir** — _¿Qué pasa si faltan datos?_<br>Si falla: ausencia leída como éxito.
- **3 · Cerrar de verdad** — _¿Se volvió a comprobar?_<br>Si falla: cierres falsos.
- **4 · Registrar** — _¿Quién corrigió qué?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Cubrir | Alcance de todas las cuentas autorizadas | [Validacion.md#v01](Validacion.md#v01) |
| 2 · No asumir | Dato faltante tratado como desconocido | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Cerrar de verdad | Reevaluación obligatoria para cerrar | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Una cuenta deja de reportar y se considera correcta](Validacion.md#v02) · [Cuentas autorizadas fuera de la evaluación](Validacion.md#v01) · [Un hallazgo se cierra sin verificar](Validacion.md#v03) · [El recurso vuelve a la configuración insegura](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · CA-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · RA-5](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | R · Repudio | Una cuenta deja de reportar y se considera correcta | Dato faltante es desconocido | Dato faltante tratado como desconocido | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F01 | D · Denegación de servicio | Cuentas autorizadas fuera de la evaluación | Alcance de todas las cuentas autorizadas | Alcance de todas las cuentas autorizadas | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | R · Repudio | Un hallazgo se cierra sin verificar | Cierre solo tras una nueva consulta | Reevaluación obligatoria para cerrar | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | T · Manipulación | El recurso vuelve a la configuración insegura | Evaluación continua | Reevaluación obligatoria para cerrar | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Inventario cloud → Evaluador de postura | API de lectura autenticada | resource_id, setting, observed, observed_at | 🔒 interno | El evaluador verifica cuenta, cobertura y línea base aplicable, e identifica al dueño. |
| F05 | Evaluador de postura → Línea base de configuración | Comparación | recurso, control | 🔒 interno | Cada diferencia se clasifica |
| F06 | Evaluador de postura → Excepciones vigentes | Consulta de excepción | control, vencimiento | 🔒 interno | Una excepción vencida es drift |
| F02 | Evaluador de postura → Backlog de remediación | Hallazgo versionado | finding_id, resource_id, expected, observed, status | 🔒 interno | El dueño corrige mediante un cambio autorizado; el evaluador vuelve a consultar la configuración. |
| F07 | Backlog de remediación → Reevaluación de cierre | Evaluación | recurso, control | 🔒 interno | El cierre exige que la reevaluación pase |
| F03 | Evaluador de postura → Inventario cloud | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Evaluador de postura → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"finding_id": "F-01", "resource_id": "res-01", "expected": "privado", "observed": "público", "status": "open"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Alcance de todas las cuentas autorizadas | `todas` | Evaluador de postura | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-7: Continuous Monitoring; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-8: System Component Inventory | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Dato faltante tratado como desconocido | `desconocido` | Evaluador de postura | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-7: Continuous Monitoring | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Reevaluación obligatoria para cerrar | `requerida` | Evaluador de postura | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-5: Plan of Action and Milestones; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-5: Vulnerability Monitoring and Scanning | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Alcance de todas las cuentas autorizadas | `todas` | evaluar todas las cuentas y regiones autorizadas; la ausencia de datos se reporta | Cuentas sin evaluar pasan inadvertidas. | Evaluar todo genera ruido; se prioriza por riesgo. | V01 |
| Dato faltante tratado como desconocido | `desconocido` | cuando falta un dato o una cuenta no reporta, el estado es desconocido, no correcto | La falta de datos se lee como éxito. | Mucho «desconocido» sin dueño se ignora. | V02 |
| Reevaluación obligatoria para cerrar | `requerida` | un hallazgo solo se cierra tras una nueva consulta que confirme la corrección | Se cierra en papel lo que sigue abierto. | Retrasa los cierres hasta la siguiente evaluación. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Evaluador de postura | [Parámetros del componente](config.yaml) | [Alcance de todas las cuentas autorizadas](Validacion.md#v01)<br>[Dato faltante tratado como desconocido](Validacion.md#v02)<br>[Reevaluación obligatoria para cerrar](Validacion.md#v03) |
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

- Fuente de inventario caída: desconocido con alerta; no se da por correcto.
- Hallazgo sin dueño: se asigna al dueño de la cuenta.
- Recurso que regresa a la configuración insegura: reabrir con severidad mayor.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Definir la línea base.
2. Cubrir todas las cuentas.
3. Exigir reevaluación para cerrar.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CA-7: Continuous Monitoring. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-8: System Component Inventory. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CA-5: Plan of Action and Milestones. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): RA-5: Vulnerability Monitoring and Scanning. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
