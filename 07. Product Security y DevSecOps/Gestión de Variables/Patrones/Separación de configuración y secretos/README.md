# Separación de configuración y secretos

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. La configuración no sensible vive versionada y los secretos viajan por un canal aparte, de modo que un secreto nunca llega a un repositorio de configuración.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-22, citas leídas contra la fuente por un agente y revisión independiente de las citas aprobada; sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Revisión independiente de citas por agente: aprobada el 2026-12-22 (tanda 2 de la ola 1, [informe](../../../../.atlas/decisiones/evidencia/ola-07/revisiones/2026-12-22-015935-review.md)); revisión humana pendiente |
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
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · inyección en tiempo de ejecución 🔒"| C
 C -->|"F07 · leer el secreto al usar 🔒"| SEC
 B -.->|"F04 · decisión y correlación"| L
 style PIP fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style WRK fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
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

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F07 se detallan en «Detalle de interfaces y datos»._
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
  c1_2["Escaneo antes de integrar"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Acotar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Ámbito de entorno explícito"]:::ctl
  c2_2["Pipeline sin lectura del valor"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Inyectar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Recuperación del secreto por canal aparte"]:::ctl
  c3_2["Lectura del secreto con identidad del workload"]:::ctl
  c3_3["Arranque sin valor por defecto"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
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
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/Validacion.md#v09" "Abrir en el repositorio" _blank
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
  g1_4["Un secreto con un formato que las reglas no cubren, o un cambio que omite el escaneo, llega al repositorio"]:::amen
  g1_5["El pipeline recibe el valor del secreto y lo deja en su registro, caché o artefactos"]:::amen
  g1_6["El valor de un secreto viaja con la configuración inyectada y queda expuesto en el entorno de ejecución"]:::amen
  g1_7["Un llamador sin identidad, o con la identidad de otro workload, lee el secreto"]:::amen
  g1_8["Una indisponibilidad del gestor hace que la aplicación use un valor por defecto en lugar del secreto"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SC-28"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · CM-6"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · IA-5"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_6["OWASP Secrets Management Cheat Sheet"]:::fund
  g2_7["OWASP Logging Cheat Sheet"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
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
|  | Escaneo antes de integrar | [Validacion.md#v06](Validacion.md#v06) |
| 2 · Acotar | Ámbito de entorno explícito | [Validacion.md#v02](Validacion.md#v02) |
|  | Pipeline sin lectura del valor | [Validacion.md#v07](Validacion.md#v07) |
| 3 · Inyectar | Recuperación del secreto por canal aparte | [Validacion.md#v04](Validacion.md#v04) |
|  | Lectura del secreto con identidad del workload | [Validacion.md#v08](Validacion.md#v08) |
|  | Arranque sin valor por defecto | [Validacion.md#v09](Validacion.md#v09) |
| 4 · No filtrar | Valores en registros por lista permitida | [Validacion.md#v03](Validacion.md#v03) |
|  | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Un secreto se escribe en el repositorio de configuración](Validacion.md#v01) · [Una variable de un entorno llega a otro](Validacion.md#v02) · [Los valores se escriben en los registros de la aplicación](Validacion.md#v03) · [Un secreto con un formato que las reglas no cubren, o un cambio que omite el escaneo, llega al repositorio](Validacion.md#v06) · [El pipeline recibe el valor del secreto y lo deja en su registro, caché o artefactos](Validacion.md#v07) · [El valor de un secreto viaja con la configuración inyectada y queda expuesto en el entorno de ejecución](Validacion.md#v04) · [Un llamador sin identidad, o con la identidad de otro workload, lee el secreto](Validacion.md#v08) · [Una indisponibilidad del gestor hace que la aplicación use un valor por defecto en lugar del secreto](Validacion.md#v09)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SC-28](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [OWASP Secrets Management Cheat Sheet](README.md#estándares-y-fundamentos-técnicos) · [OWASP Logging Cheat Sheet](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | I · Divulgación de información | Un secreto se escribe en el repositorio de configuración | Bloquear material secreto antes del merge | Secretos en configuración denegados | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | E · Elevación de privilegios | Una variable de un entorno llega a otro | Ámbito de entorno explícito | Ámbito de entorno explícito | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F05 | I · Divulgación de información | Un secreto con un formato que las reglas no cubren, o un cambio que omite el escaneo, llega al repositorio | Escaneo obligatorio antes de integrar, con reglas por tipo de secreto | Escaneo antes de integrar | [V06](Validacion.md#v06) | guía manual, no ejecutado |
| F06 | I · Divulgación de información | El pipeline recibe el valor del secreto y lo deja en su registro, caché o artefactos | La identidad del pipeline resuelve referencias sin permiso de lectura del valor | Pipeline sin lectura del valor | [V07](Validacion.md#v07) | guía manual, no ejecutado |
| F02 | I · Divulgación de información | Los valores se escriben en los registros de la aplicación | Registrar solo claves permitidas | Valores en registros por lista permitida | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | I · Divulgación de información | El valor de un secreto viaja con la configuración inyectada y queda expuesto en el entorno de ejecución | La configuración inyectada lleva solo referencias | Recuperación del secreto por canal aparte | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F07 | S · Suplantación | Un llamador sin identidad, o con la identidad de otro workload, lee el secreto | El gestor entrega cada secreto solo a la identidad de su workload | Lectura del secreto con identidad del workload | [V08](Validacion.md#v08) | guía manual, no ejecutado |
| F07 | T · Manipulación | Una indisponibilidad del gestor hace que la aplicación use un valor por defecto en lugar del secreto | Fallar cerrado: no arrancar sin el secreto | Arranque sin valor por defecto | [V09](Validacion.md#v09) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
<!-- /atlas:stride -->

Todos los flujos tienen al menos una fila STRIDE. La fila de F03 («la respuesta revela por qué falló la validación») es el texto de la plantilla común que comparten 79 patrones de la biblioteca; no se modificó y su relación con la configuración es débil.

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) de las filas nuevas.**

| Flujo | Criterio | Razón |
|---|---|---|
| F05 · escaneo antes de integrar | Cruza un límite de confianza y toca secretos | Va del repositorio (zona no confiable) al escáner del pipeline y es el control que impide que un secreto entre al historial. |
| F06 · resolver referencia | Toca secretos | Ambos extremos están en la zona «Pipeline de configuración», así que el diagrama no muestra un límite. Se analiza porque define si el pipeline puede ver el valor de un secreto: es la razón de ser del patrón. |
| F02 · inyección en tiempo de ejecución | Cruza un límite de confianza y es confidencial | Va del pipeline al workload. La fila nueva usa el parámetro y el caso de la recuperación por canal aparte (V04), que antes no tenía ninguna fila. |
| F07 · leer el secreto al usar | Cruza un límite de confianza y toca identidad y secretos | Va del workload al gestor de secretos. |

La fila de F07 sobre el gestor no disponible es una hipótesis: ninguna de las fuentes leídas dice cómo debe arrancar una aplicación sin su secreto (ver «Parámetros sin fundamento normativo»). La categoría T (manipulación) refleja que un valor por defecto reemplaza al secreto previsto.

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
| Secretos en configuración denegados | `bloquear` | Pipeline de configuración | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-28 Protection of Information at Rest, guía: la información de sistema que requiere protección incluye la información de autenticación, y los mecanismos incluyen «file share scanning». El control no trata repositorios de configuración ni bloquear un cambio, de modo que la cobertura es parcial (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Cheat Sheet Series, Secrets Management](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · §2.2: «Centralizing secrets storage reduces secret sprawl and enables uniform enforcement of lifecycle, access, and auditing policies.»; respalda guardar los secretos en un gestor y no junto a la configuración; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Ámbito de entorno explícito | `por entorno` | Pipeline de configuración | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-6 Configuration Settings: «Establish and document configuration settings for components employed within the system that reflect the most restrictive mode consistent with operational requirements»; no menciona entornos, de modo que la cobertura es parcial y el ámbito por entorno es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Cheat Sheet Series, Secrets Management](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · §6.3: «Consider separating the production and development secrets by having separate secret management solutions.»; es una recomendación («Consider») sobre secretos, no sobre toda la configuración; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Valores en registros por lista permitida | `lista permitida` | Workload | [OWASP Cheat Sheet Series, Secrets Management](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · §8.3: la lista de la hoja empieza con «They should» y dice «Never be logged (must implement either an encryption or masking approach in place to avoid logging plaintext secrets)»; el patrón lo exige siempre; la lista permitida de claves es criterio del patrón; contrastada con el texto fuente de OWASP; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3 Content of Audit Records: define qué debe contener un registro de auditoría (tipo, momento, lugar, origen, resultado e identidad); no trata la exclusión de valores (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Recuperación del secreto por canal aparte | `referencia, no valor` | Workload | [OWASP Cheat Sheet Series, Secrets Management](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · §2 «Distribution»: «Deliver secrets directly to authorized workloads over cryptographically secure channels providing server authentication, integrity, and confidentiality (such as TLS), or through platform injection mechanisms (such as access-restricted in-memory volume mounts).» y «Avoid passing secrets through environment variables where feasible»; contrastada con el texto fuente de OWASP; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5 Authenticator Management: «Protecting authenticator content from unauthorized disclosure and modification»; el control no habla de referencias ni de canal independiente (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [OWASP Cheat Sheet Series, Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · «Data to exclude»: «The following should usually not be recorded directly in the logs, but instead should be removed, masked, sanitized, hashed, or encrypted», con access tokens, authentication passwords, database connection strings y encryption keys and other primary secrets entre los datos listados; la hoja dice «usually» y el patrón lo exige siempre; contrastada con el texto fuente de OWASP; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3 Content of Audit Records: define qué debe contener un registro de auditoría; no trata la exclusión de credenciales (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Escaneo antes de integrar | `obligatorio, por tipo de secreto` | Pipeline de configuración | [OWASP Cheat Sheet Series, Secrets Management](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · §8.2: «Many types of secrets exist, and you should consider signatures for each to ensure accurate detection for all.»; la lista incluye private keys, API keys, passwords y connection strings; contrastada con el texto fuente de OWASP; [OWASP Cheat Sheet Series, Secrets Management](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · §8.1: «Consider enabling secrets detection at the developer level to avoid checking secrets into code before commit/PR either in the IDE, as part of test-driven development, or via pre-commit hook.»; es una recomendación («Consider») y el patrón la vuelve obligatoria en el pipeline; contrastada con el texto fuente de OWASP; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-28, guía: los mecanismos de protección incluyen «file share scanning»; cobertura parcial (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Pipeline sin lectura del valor | `solo resuelve referencias` | Pipeline de configuración | [OWASP Cheat Sheet Series, Secrets Management](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · §3: «where possible, keep application runtime secrets out of the pipeline and let the deployed service fetch its own»; la hoja lo pide «where possible» y el patrón lo exige siempre (el pipeline nunca lee el valor); contrastada con el texto fuente de OWASP; [OWASP Cheat Sheet Series, Secrets Management](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · §2.3: «Limit human and machine access using fine-grained, path-based access control policies scoped strictly to the specific secrets and operations required for each workload or operational role.»; contrastada con el texto fuente de OWASP; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6 Least Privilege: «Employ the principle of least privilege, allowing only authorized accesses for users (or processes acting on behalf of users) that are necessary to accomplish assigned organizational tasks.» (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Lectura del secreto con identidad del workload | `solo con la identidad del workload` | Workload | [OWASP Cheat Sheet Series, Secrets Management](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · §2.3: «Limit human and machine access using fine-grained, path-based access control policies scoped strictly to the specific secrets and operations required for each workload or operational role.»; contrastada con el texto fuente de OWASP; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5 Authenticator Management: «Verifying, as part of the initial authenticator distribution, the identity of the individual, group, role, service, or device receiving the authenticator» (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Arranque sin valor por defecto | `fallar cerrado` | Workload | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
<!-- /atlas:parametros -->

### Parámetros sin fundamento normativo

| Parámetro | Valor | Qué se buscó y qué falta |
|---|---|---|
| Arranque sin valor por defecto | `fallar cerrado` | Se buscó en NIST (CM-6, SC-28, IA-5) y en la hoja de Secrets Management de OWASP (§2.9 sobre caídas y recuperación, §2.1 sobre disponibilidad). Ninguna dice qué debe hacer una aplicación cuando el gestor no responde. Hipótesis de laboratorio; el escenario ya figuraba en «Operación y escenarios de fallo» |
| Ámbito de entorno explícito | `por entorno` | CM-6 pide el modo de configuración más restrictivo y la hoja de Secrets Management recomienda separar los secretos de producción y de desarrollo («Consider»). Ninguna pide que cada variable declare su entorno; es criterio del patrón |
| Valores en registros por lista permitida | `lista permitida` | La hoja de Secrets Management dice que los secretos no se registran. Ninguna fuente pide una lista permitida de claves; es criterio del patrón |
| Escaneo antes de integrar | `obligatorio, por tipo de secreto` | La hoja de Secrets Management recomienda detectar secretos antes de integrar («Consider») y por tipo. La obligatoriedad y la lista de cinco tipos de `config.yaml` son criterio del patrón |
| Pipeline sin lectura del valor | `solo resuelve referencias` | La hoja de Secrets Management pide mantener los secretos de ejecución fuera del pipeline «where possible» (§3). El patrón lo vuelve absoluto: la identidad del pipeline nunca tiene permiso de lectura del valor y V07 rechaza el valor. La excepción que admite la hoja no se contempla; es criterio del patrón |

Para el resto, la cláusula contrastada respalda el parámetro como práctica; el valor concreto sigue siendo criterio del patrón.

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
| Escaneo antes de integrar | `obligatorio, por tipo de secreto` | todo cambio al repositorio de configuración pasa por el escaneo antes de integrarse, con reglas para claves privadas, claves de API, contraseñas, cadenas de conexión y tokens; sin el escaneo no se puede integrar | Un secreto con un formato que las reglas no cubren, o un cambio que omite el escaneo, llega al repositorio y queda en el historial. | Más falsos positivos y un paso más antes de integrar; se resuelve con excepciones revisadas y secretos de prueba estándar. | V06 |
| Pipeline sin lectura del valor | `solo resuelve referencias` | la identidad del pipeline puede resolver y validar la referencia, pero no tiene permiso para leer el valor del secreto | El pipeline recibe el valor y lo deja en su registro, caché o artefactos, donde lo ve quien tenga acceso al pipeline. | El pipeline no puede validar el contenido del secreto; se valida su existencia y su forma por referencia. | V07 |
| Lectura del secreto con identidad del workload | `solo con la identidad del workload` | el gestor entrega cada secreto solo a la identidad del workload que lo usa, con una política por secreto; un llamador sin identidad o con otra identidad se rechaza | Otro workload o un llamador sin identidad lee el secreto de un servicio ajeno. | Una política por secreto exige mantenerla al agregar o mover servicios. | V08 |
| Arranque sin valor por defecto | `fallar cerrado` | si el gestor de secretos no responde, la aplicación no arranca ni usa un valor por defecto o vacío; reintenta con límite y falla con un error que no incluye valores | Una caída del gestor hace que la aplicación arranque con un valor por defecto o vacío y quede expuesta. | Una caída del gestor impide arrancar y escalar la aplicación; se cubre con alta disponibilidad del gestor. | V09 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Pipeline de configuración | [Parámetros del componente](config.yaml) | [Secretos en configuración denegados](Validacion.md#v01)<br>[Ámbito de entorno explícito](Validacion.md#v02)<br>[Escaneo antes de integrar](Validacion.md#v06)<br>[Pipeline sin lectura del valor](Validacion.md#v07) |
| Workload | [Parámetros del componente](config.yaml) | [Valores en registros por lista permitida](Validacion.md#v03)<br>[Recuperación del secreto por canal aparte](Validacion.md#v04)<br>[Lectura del secreto con identidad del workload](Validacion.md#v08)<br>[Arranque sin valor por defecto](Validacion.md#v09) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v05) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado sin conexión el 2026-12-22: 24 verificaciones pasan. En una copia con siete valores relajados (`secrets_in_config`, `environment_scope`, `scan_before_merge`, `logging.values`, `secrets.delivery`, `pipeline_read_value` y `on_unavailable`), siete fallan. `workload_identity_required` y `scan_secret_types` tienen regla propia y no se relajaron en esa copia. |


Los nueve casos de [Validacion.md](Validacion.md) son guías manuales en un laboratorio autorizado. Ninguno se escribió como prueba automática: necesitan un repositorio, un pipeline, un gestor de secretos y un workload reales, y el patrón no define cuáles. No se ejecutó nada contra un entorno real.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Servicio de secretos no disponible: la aplicación no arranca con valores por defecto inseguros.
- Secreto detectado en el historial: tratarlo como comprometido y rotarlo; limpiar el historial no basta.
- Variable con clasificación dudosa: se trata como sensible hasta clasificarla.

## Riesgo residual y límites

- **Un secreto ya expuesto:** el escaneo detecta lo que sus reglas reconocen. Un secreto que llegó al historial se trata como comprometido y se rota (ver «Operación y escenarios de fallo»); la rotación está fuera de alcance.
- **Variables de entorno:** la hoja de Secrets Management recomienda evitar pasar secretos por variables de entorno cuando sea posible, porque se exponen en listados de procesos, procesos hijos, volcados y registros de diagnóstico. El patrón no fija el mecanismo de entrega al workload (V04 lo revisa); la elección queda al dueño.
- **Alta disponibilidad del gestor:** «Arranque sin valor por defecto» falla cerrado y traslada el riesgo a la disponibilidad del gestor, que el patrón no trata.
- **Calidad del escaneo:** el patrón exige escaneo por tipo de secreto, y no mide su tasa de falsos positivos ni de omisiones.
- **Uso del OWASP Cheat Sheet Series como fuente:** decisión abierta del programa ([ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md)). Lo usan ocho de los nueve parámetros (el noveno es hipótesis). Sin su aprobación, esos ocho quedan apoyados solo en el control NIST que citan (SC-28, CM-6, AU-3, AC-6 o IA-5), que cubre el objetivo de forma parcial; AU-3 no cubre la exclusión de valores, así que «Valores en registros por lista permitida» y «Datos excluidos del registro» quedarían sin respaldo para esa parte.
- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y las hojas de OWASP con su texto el 2026-12-22. OWASP API Security no aplica a este patrón, que no es una API. Una revisión independiente de las citas fue aprobada el 2026-12-22 ([informe](../../../../.atlas/decisiones/evidencia/ola-07/revisiones/2026-12-22-015935-review.md)); la revisión humana sigue pendiente.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real.

## Adopción

1. Inventariar variables y clasificarlas.
2. Activar el escaneo de secretos en el pipeline.
3. Migrar los secretos a referencias.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-28, CM-6, AU-3, IA-5 y AC-6. Texto y guía contrastados con el catálogo OSCAL 5.2.0. SC-28, CM-6, AU-3 e IA-5 tienen cobertura parcial, dicho en cada cita.
- [OWASP Cheat Sheet Series, Secrets Management](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html): centralización, control de acceso, distribución, detección y registro de secretos. Leída el 2026-12-22.
- [OWASP Cheat Sheet Series, Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): datos que no deben registrarse.
- [OSA SP-028 Secure DevOps Pipeline](../../../../osa/patterns/sp-028.md): amenaza T-DSO-002 (exposición de secretos en registros o artefactos) con IA-05, SC-12, SC-28 y AU-03; T-DSO-005 (escalada de privilegios por cuentas de servicio de CI/CD) con AC-06. Correspondencia: T-DSO-002 con «Valores en registros por lista permitida» (V03) y «Datos excluidos del registro» (V05); T-DSO-005 con «Pipeline sin lectura del valor» (V07). [OSA SP-012 Secure Software Development Lifecycle](../../../../osa/patterns/sp-012.md), amenaza T-SDLC-003 («Hardcoded credentials or secrets committed to source repositories»), con «Secretos en configuración denegados» (V01) y «Escaneo antes de integrar» (V06). OSA no trata la separación entre configuración y secretos por entorno, la entrega por referencia ni el arranque sin valor por defecto; esos parámetros no tienen respaldo en OSA. Los controles SC-12 y AU-03 de OSA no se usan como parámetros.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
