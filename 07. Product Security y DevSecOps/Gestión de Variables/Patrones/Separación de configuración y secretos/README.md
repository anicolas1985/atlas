# Separación de configuración y secretos

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. La configuración no sensible vive versionada y los secretos viajan por un canal aparte, de modo que un secreto nunca llega a un repositorio de configuración.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Clasificación de variables, validación de esquema, inyección en tiempo de ejecución y recuperación del secreto por referencia |
| Fuera de alcance | Gestión del ciclo de vida de los secretos (rotación) y cifrado de datos |

## Aplicabilidad

**Úsalo cuando:** los equipos guardan contraseñas o claves junto a la configuración en repositorios, archivos de entorno o variables de CI.

**No lo uses (o adáptalo) cuando:** la aplicación no tiene configuración ni secretos separables, o ya hay una bóveda con separación y evidencia equivalentes.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un desarrollador sube un archivo `.env` con la clave de la base de datos de producción a un repositorio «interno». Meses después el repositorio se clona en un portátil personal y la clave aparece en un volcado público. Nadie sabe desde cuándo estaba expuesta.

**La idea.** La configuración no sensible se versiona y valida por esquema. Los secretos nunca se escriben ahí: la configuración solo lleva una referencia y la aplicación recupera el valor por un canal independiente al arrancar. Un chequeo en el pipeline bloquea material que parezca secreto.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El repositorio solo tiene lo no sensible**

Variables no sensibles y referencias a secretos; el escáner bloquea valores secretos.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph REP["Repositorio<br/>&nbsp;"]
  A["👤 Repositorio de variables no sensibles<br/>versionado, no confiable para secretos"]
 end
 subgraph PIP["Pipeline de configuración<br/>&nbsp;"]
  B["🛡️ Pipeline de configuración<br/>esquema, clasificación, scope"]
  ESC{{"🔎 Escáner de secretos"}}
 end
 A -->|"F01 · variable de configuración"| B
 A -->|"F05 · escaneo antes de integrar"| ESC
 B -->|"F03 · resultado"| A
 style REP fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style PIP fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Repositorio de variables no sensibles → Pipeline de configuración | YAML versionado y validación de esquema | environment, key, value, classification | 🔒 interno | El pipeline verifica clasificación, esquema y ámbito, y bloquea material que parezca secreto. |
| F05 | Repositorio de variables no sensibles → Escáner de secretos | Verificación de commit | diff, reglas | 🔒 interno | Un valor secreto bloquea el cambio |
| F03 | Pipeline de configuración → Repositorio de variables no sensibles | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. El pipeline resuelve referencias**

El pipeline arma la configuración con referencias; no ve los valores.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph PIP["Pipeline de configuración<br/>&nbsp;"]
  B["🛡️ Pipeline de configuración<br/>esquema, clasificación, scope"]
  SEC[("🗝️ Gestor de secretos<br/>referencias, no valores")]
 end
 B -->|"F06 · resolver referencia"| SEC
 style PIP fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Pipeline de configuración → Gestor de secretos | Consulta de referencia | secret_ref | 🔒 interno | El pipeline no recibe el valor |

**3. El workload obtiene el valor en ejecución**

El workload se autentica y trae el secreto desde el gestor en el momento de usarlo.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph PIP["Pipeline de configuración<br/>&nbsp;"]
  B["🛡️ Pipeline de configuración<br/>esquema, clasificación, scope"]
  SEC[("🗝️ Gestor de secretos<br/>referencias, no valores")]
 end
 subgraph WRK["Entorno de ejecución<br/>&nbsp;"]
  C[("⚙️ Workload<br/>recupera el secreto aparte")]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · inyección en tiempo de ejecución 🔒"| C
 C -->|"F07 · leer el secreto al usar 🔒"| SEC
 B -.->|"F04 · decisión y correlación"| L
 style PIP fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style WRK fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Pipeline de configuración → Workload | Configuración de runtime | config_version, FEATURE_FLAG, secret_ref | 🔒 confidencial | La aplicación valida tipo y presencia y recupera el secreto por un canal independiente. |
| F07 | Workload → Gestor de secretos | Lectura de secreto | secret_ref, identidad | 🔒 confidencial | Solo con identidad del workload |
| F04 | Pipeline de configuración → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Repositorio de variables no sensibles<br/>versionado, no confiable para secretos
 participant n_B as 🛡️ Pipeline de configuración<br/>esquema, clasificación, scope
 participant n_ESC as 🔎 Escáner de secretos
 participant n_SEC as 🗝️ Gestor de secretos<br/>referencias, no valores
 participant n_C as ⚙️ Workload<br/>recupera el secreto aparte
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_ESC: 1. El repositorio solo tiene lo no sensible
 n_A->>n_B: F01 · variable de configuración
 n_A->>n_ESC: F05 · escaneo antes de integrar
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_SEC: 2. El pipeline resuelve referencias
 n_B->>n_SEC: F06 · resolver referencia
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. El workload obtiene el valor en ejecución
 n_B->>n_C: F02 · inyección en tiempo de ejecución 🔒
 n_C->>n_SEC: F07 · leer el secreto al usar 🔒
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
  c1_1["Secretos en configuración denegados"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Acotar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Ámbito de entorno explícito"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Inyectar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Recuperación del secreto por canal aparte"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · No filtrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Valores en registros por lista permitida"]:::ctl
  c4_2["Datos excluidos del registro"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/Validacion.md#v05" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un secreto se escribe en el repositorio de configuración"]:::amen
  g1_2["Una variable de un entorno llega a otro"]:::amen
  g1_3["Los valores se escriben en los registros de la aplicación"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SC-28"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · CM-6"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · IA-5"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Clasificar** — _¿La variable es sensible?_<br>Si falla: secretos tratados como configuración.
- **2 · Acotar** — _¿A qué entorno pertenece?_<br>Si falla: cruce entre entornos.
- **3 · Inyectar** — _¿Cómo llega el secreto?_<br>Si falla: secretos junto a la configuración.
- **4 · No filtrar** — _¿Qué queda en los registros?_<br>Si falla: valores en los logs.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Clasificar | Secretos en configuración denegados | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Acotar | Ámbito de entorno explícito | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Inyectar | Recuperación del secreto por canal aparte | [Validacion.md#v04](Validacion.md#v04) |
| 4 · No filtrar | Valores en registros por lista permitida | [Validacion.md#v03](Validacion.md#v03) |
|  | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Un secreto se escribe en el repositorio de configuración](Validacion.md#v01) · [Una variable de un entorno llega a otro](Validacion.md#v02) · [Los valores se escriben en los registros de la aplicación](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SC-28](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-5](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | I · Divulgación de información | Un secreto se escribe en el repositorio de configuración | Bloquear material secreto antes del merge | Secretos en configuración denegados | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | E · Elevación de privilegios | Una variable de un entorno llega a otro | Ámbito de entorno explícito | Ámbito de entorno explícito | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | I · Divulgación de información | Los valores se escriben en los registros de la aplicación | Registrar solo claves permitidas | Valores en registros por lista permitida | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Repositorio de variables no sensibles → Pipeline de configuración | YAML versionado y validación de esquema | environment, key, value, classification | 🔒 interno | El pipeline verifica clasificación, esquema y ámbito, y bloquea material que parezca secreto. |
| F05 | Repositorio de variables no sensibles → Escáner de secretos | Verificación de commit | diff, reglas | 🔒 interno | Un valor secreto bloquea el cambio |
| F06 | Pipeline de configuración → Gestor de secretos | Consulta de referencia | secret_ref | 🔒 interno | El pipeline no recibe el valor |
| F02 | Pipeline de configuración → Workload | Configuración de runtime | config_version, FEATURE_FLAG, secret_ref | 🔒 confidencial | La aplicación valida tipo y presencia y recupera el secreto por un canal independiente. |
| F07 | Workload → Gestor de secretos | Lectura de secreto | secret_ref, identidad | 🔒 confidencial | Solo con identidad del workload |
| F03 | Pipeline de configuración → Repositorio de variables no sensibles | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Pipeline de configuración → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"environment": "lab", "key": "FEATURE_FLAG", "value": "on", "classification": "non-sensitive", "secret_ref": "ref://lab/db"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Secretos en configuración denegados | `bloquear` | Pipeline de configuración | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-28: Protection of Information at Rest | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Ámbito de entorno explícito | `por entorno` | Pipeline de configuración | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-6: Configuration Settings | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Valores en registros por lista permitida | `lista permitida` | Workload | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: Content of Audit Records | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Recuperación del secreto por canal aparte | `referencia, no valor` | Workload | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5: Authenticator Management | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Secretos en configuración denegados | `bloquear` | detectar patrones de secreto (claves, tokens, contraseñas) y fallar el pipeline; la configuración solo lleva referencias | Un secreto llega al repositorio y queda en el historial. | Falsos positivos frenan cambios legítimos; se resuelven con una lista de excepciones revisada. | V01 |
| Ámbito de entorno explícito | `por entorno` | cada variable declara su entorno; no hay valores por defecto compartidos entre entornos | Una configuración de producción se aplica en pruebas o al revés. | Duplicar valores por entorno añade mantenimiento. | V02 |
| Valores en registros por lista permitida | `lista permitida` | registrar solo claves de una lista permitida; nunca valores de variables | Los valores de configuración, incluso secretos, quedan en los registros. | Menos detalle para diagnosticar; se compensa con la versión de la configuración. | V03 |
| Recuperación del secreto por canal aparte | `referencia, no valor` | la configuración lleva solo una referencia y el secreto se obtiene por un canal autenticado independiente | El secreto viaja en la misma ruta que la configuración y comparte su exposición. | Una dependencia adicional en el arranque; se cubre con reintentos acotados. | V04 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Pipeline de configuración | [Parámetros del componente](config.yaml) | [Secretos en configuración denegados](Validacion.md#v01)<br>[Ámbito de entorno explícito](Validacion.md#v02) |
| Workload | [Parámetros del componente](config.yaml) | [Valores en registros por lista permitida](Validacion.md#v03)<br>[Recuperación del secreto por canal aparte](Validacion.md#v04) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v05) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado: pasa; se comprobó que falla si se relaja un valor. |


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Servicio de secretos no disponible: la aplicación no arranca con valores por defecto inseguros.
- Secreto detectado en el historial: tratarlo como comprometido y rotarlo; limpiar el historial no basta.
- Variable con clasificación dudosa: se trata como sensible hasta clasificarla.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Inventariar variables y clasificarlas.
2. Activar el escaneo de secretos en el pipeline.
3. Migrar los secretos a referencias.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-28: Protection of Information at Rest. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-6: Configuration Settings. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AU-3: Content of Audit Records. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IA-5: Authenticator Management. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
