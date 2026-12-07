# Baseline de sistema operativo con verificación de drift

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Los hosts se configuran con una línea base versionada y se verifica periódicamente que la configuración efectiva no se haya desviado.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Línea base versionada, compatibilidad y excepciones, verificación de la configuración efectiva y reversión |
| Fuera de alcance | Gestión de parches y detección de intrusiones |

## Aplicabilidad

**Úsalo cuando:** los hosts se configuran a mano y con el tiempo se desvían de la línea base sin que nadie lo vea.

**No lo uses (o adáptalo) cuando:** hay un solo host o la configuración es efímera y siempre se reconstruye desde cero.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un administrador habilita el acceso directo de root por SSH «un momento» para resolver un incidente y lo olvida. Meses después, un atacante prueba contraseñas contra esa cuenta: el archivo de configuración fuente decía «no», pero la configuración efectiva del servicio no.

**La idea.** Una línea base versionada se aplica desde un repositorio por un gestor de configuración que comprueba compatibilidad, autorización y excepciones, y prepara la reversión. El verificador consulta la configuración efectiva del servicio, no solo el archivo fuente, y detecta cuando algo se desvía.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se define el baseline con revisión**

El baseline vive en el repositorio con versión y se cambia por revisión.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph REP["Repositorio de configuración<br/>&nbsp;"]
  A["👤 Repositorio de configuración<br/>línea base versionada"]
  REV["👥 Revisión de cambios"]
 end
 subgraph GES["Gestor de configuración<br/>&nbsp;"]
  B["🛡️ Gestor de configuración<br/>compatibilidad, excepciones, reversión"]
 end
 A -->|"F05 · cambio de baseline"| REV
 A -->|"F01 · línea base versionada"| B
 style REP fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style GES fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Repositorio de configuración → Revisión de cambios | Pull request | cambios, versión | 🔒 interno | Se exige revisión independiente |
| F01 | Repositorio de configuración → Gestor de configuración | Obtención de configuración firmada y versionada | baseline_id, host_id, setting, value | 🔒 interno | El gestor comprueba compatibilidad, autorización y excepción, y prepara la reversión. |

**2. Se aplica al host**

El gestor de configuración aplica el baseline y reporta su versión.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph REP["Repositorio de configuración<br/>&nbsp;"]
  A["👤 Repositorio de configuración<br/>línea base versionada"]
 end
 subgraph GES["Gestor de configuración<br/>&nbsp;"]
  B["🛡️ Gestor de configuración<br/>compatibilidad, excepciones, reversión"]
  BAS[/"📐 Baseline versionado"/]
 end
 subgraph HOS["Host<br/>&nbsp;"]
  C[("⚙️ Host y verificador<br/>configuración efectiva")]
 end
 B -->|"F06 · leer baseline de la versión"| BAS
 B -->|"F02 · aplicación y verificación"| C
 B -->|"F03 · resultado"| A
 style REP fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style GES fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style HOS fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Gestor de configuración → Baseline versionado | Lectura de baseline | baseline_version | 🔒 interno | Se aplica solo una versión aprobada |
| F02 | Gestor de configuración → Host y verificador | Configuración y comprobación local | host_id, setting, observed, result | 🔒 interno | El verificador usa la configuración efectiva y prueba el acceso legítimo para no bloquearlo. |
| F03 | Gestor de configuración → Repositorio de configuración | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Se verifica la desviación**

El verificador compara el host con el baseline y distingue excepciones aprobadas de drift.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph GES["Gestor de configuración<br/>&nbsp;"]
  B["🛡️ Gestor de configuración<br/>compatibilidad, excepciones, reversión"]
 end
 subgraph HOS["Host<br/>&nbsp;"]
  C[("⚙️ Host y verificador<br/>configuración efectiva")]
  DRI{{"🔎 Verificador de drift"}}
  EXC[/"📝 Excepción aprobada con vencimiento"/]
  L[("🗄️ Registro protegido")]
 end
 C -->|"F07 · medir contra el baseline"| DRI
 DRI -->|"F08 · ¿hay excepción vigente?"| EXC
 B -.->|"F04 · decisión y correlación"| L
 style GES fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style HOS fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Host y verificador → Verificador de drift | Verificación de configuración | host, controles | 🔒 interno | Cada diferencia se clasifica |
| F08 | Verificador de drift → Excepción aprobada con vencimiento | Consulta de excepción | control, vencimiento | 🔒 interno | Una excepción vencida cuenta como drift |
| F04 | Gestor de configuración → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Repositorio de configuración<br/>línea base versionada
 participant n_REV as 👥 Revisión de cambios
 participant n_B as 🛡️ Gestor de configuración<br/>compatibilidad, excepciones, reversión
 participant n_BAS as 📐 Baseline versionado
 participant n_C as ⚙️ Host y verificador<br/>configuración efectiva
 participant n_DRI as 🔎 Verificador de drift
 participant n_EXC as 📝 Excepción aprobada con vencimiento
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se define el baseline con revisión
 n_A->>n_REV: F05 · cambio de baseline
 n_A->>n_B: F01 · línea base versionada
 end
 rect rgb(236,253,245)
 Note over n_A,n_C: 2. Se aplica al host
 n_B->>n_BAS: F06 · leer baseline de la versión
 n_B->>n_C: F02 · aplicación y verificación
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se verifica la desviación
 n_C->>n_DRI: F07 · medir contra el baseline
 n_DRI->>n_EXC: F08 · ¿hay excepción vigente?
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
 subgraph S1["1 · Definir la línea base"]
  direction TB
  sp1[" "]:::sep
  c1_1["Acceso directo de root denegado"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Aplicar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Reversión obligatoria"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Verificar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Verificación de la configuración efectiva"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Una línea base alterada se aplica"]:::amen
  g1_2["Una excepción permanente debilita el host"]:::amen
  g1_3["Se reintroduce el acceso directo de root"]:::amen
  g1_4["Una configuración endurecida bloquea el acceso legítimo"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CM-6"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-6(2)"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Definir la línea base** — _¿Qué debe cumplirse?_<br>Si falla: configuración inconsistente.
- **2 · Aplicar** — _¿Se puede deshacer?_<br>Si falla: endurecimientos que rompen.
- **3 · Verificar** — _¿Qué dice la configuración efectiva?_<br>Si falla: desviaciones invisibles.
- **4 · Registrar** — _¿Qué desvío hubo?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Definir la línea base | Acceso directo de root denegado | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Aplicar | Reversión obligatoria | [Validacion.md#v03](Validacion.md#v03) |
| 3 · Verificar | Verificación de la configuración efectiva | [Validacion.md#v02](Validacion.md#v02) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Una línea base alterada se aplica](Validacion.md#v03) · [Una excepción permanente debilita el host](Validacion.md#v03) · [Se reintroduce el acceso directo de root](Validacion.md#v02) · [Una configuración endurecida bloquea el acceso legítimo](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · CM-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6(2)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Una línea base alterada se aplica | Configuración firmada y versionada | Reversión obligatoria | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F01 | E · Elevación de privilegios | Una excepción permanente debilita el host | Excepciones con vencimiento | Reversión obligatoria | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Se reintroduce el acceso directo de root | Verificar la configuración efectiva | Verificación de la configuración efectiva | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | Una configuración endurecida bloquea el acceso legítimo | Probar el acceso antes de cerrar | Reversión obligatoria | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Repositorio de configuración → Revisión de cambios | Pull request | cambios, versión | 🔒 interno | Se exige revisión independiente |
| F01 | Repositorio de configuración → Gestor de configuración | Obtención de configuración firmada y versionada | baseline_id, host_id, setting, value | 🔒 interno | El gestor comprueba compatibilidad, autorización y excepción, y prepara la reversión. |
| F06 | Gestor de configuración → Baseline versionado | Lectura de baseline | baseline_version | 🔒 interno | Se aplica solo una versión aprobada |
| F02 | Gestor de configuración → Host y verificador | Configuración y comprobación local | host_id, setting, observed, result | 🔒 interno | El verificador usa la configuración efectiva y prueba el acceso legítimo para no bloquearlo. |
| F07 | Host y verificador → Verificador de drift | Verificación de configuración | host, controles | 🔒 interno | Cada diferencia se clasifica |
| F08 | Verificador de drift → Excepción aprobada con vencimiento | Consulta de excepción | control, vencimiento | 🔒 interno | Una excepción vencida cuenta como drift |
| F03 | Gestor de configuración → Repositorio de configuración | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Gestor de configuración → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"baseline_id": "BL-01", "host_id": "H-01", "setting": "PermitRootLogin", "observed": "no", "result": "pass"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Acceso directo de root denegado | `no` | Host y verificador | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-6: Configuration Settings; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6(2): Non-privileged Access for Nonsecurity Functions | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Verificación de la configuración efectiva | `configuración efectiva` | Host y verificador | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-6: Configuration Settings | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Reversión obligatoria | `requerida` | Gestor de configuración | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: Configuration Change Control | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Acceso directo de root denegado | `no` | el acceso directo del superusuario por SSH está deshabilitado en la línea base | Un atacante prueba contraseñas contra la cuenta más poderosa. | Impedirlo obliga a usar cuentas nominales con elevación, lo que es el comportamiento deseado. | V01 |
| Verificación de la configuración efectiva | `configuración efectiva` | el verificador consulta la configuración efectiva del servicio, no solo el archivo | El archivo dice una cosa y el servicio hace otra. | Requiere herramientas que consulten el servicio. | V02 |
| Reversión obligatoria | `requerida` | cada cambio de línea base tiene reversión probada | Un endurecimiento que rompe un servicio no se puede deshacer. | Mantener reversión añade trabajo. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Host y verificador | [Parámetros del componente](config.yaml) | [Acceso directo de root denegado](Validacion.md#v01)<br>[Verificación de la configuración efectiva](Validacion.md#v02) |
| Gestor de configuración | [Parámetros del componente](config.yaml) | [Reversión obligatoria](Validacion.md#v03) |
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

- Desvío detectado: corregir o documentar la excepción con vencimiento.
- Línea base incompatible con una aplicación: excepción acotada.
- Host no accesible: sin verificación se considera no conforme.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Definir la línea base.
2. Aplicarla con reversión.
3. Verificar la configuración efectiva de forma periódica.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-6: Configuration Settings. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-6(2): Non-privileged Access for Nonsecurity Functions. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-3: Configuration Change Control. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
