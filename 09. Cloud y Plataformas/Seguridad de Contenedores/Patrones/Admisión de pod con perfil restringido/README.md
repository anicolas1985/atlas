# Admisión de pod con perfil restringido

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. El clúster solo admite pods que cumplen un perfil restringido (sin privilegios, sin root), con excepciones explícitas.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Perfil restringido, versión de la política, excepciones explícitas y evidencia de rechazos |
| Fuera de alcance | Seguridad de la imagen y del runtime más allá de la admisión |

## Aplicabilidad

**Úsalo cuando:** los pods se despliegan con privilegios innecesarios (root, escalada de privilegios) y no hay un control que lo impida.

**No lo uses (o adáptalo) cuando:** los contenedores no se ejecutan en un clúster gestionado.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un pod se despliega con privilegios y como root «para que funcione». Un atacante que compromete la aplicación escapa al nodo y accede a los demás pods. Ningún control lo impidió: la configuración era válida para el clúster.

**La idea.** La admisión del clúster aplica un perfil restringido por namespace: no root, sin escalada de privilegios, con perfil de llamadas al sistema y capacidades mínimas. La versión de la política se fija a una versión soportada, las excepciones son explícitas y los incumplimientos se registran.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El pipeline envía el pod al servidor de API**

El pod se autentica y autoriza antes de pasar por admisión.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph PIP["Pipeline de despliegue<br/>&nbsp;"]
  A["👤 Pipeline de despliegue<br/>propone el pod"]
 end
 subgraph API["Plano de control Kubernetes<br/>&nbsp;"]
  B["🛡️ Pod Security Admission<br/>perfil y versión"]
 end
 A -->|"F01 · manifiesto de pod"| B
 B -->|"F03 · resultado"| A
 style PIP fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style API fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Pipeline de despliegue → Pod Security Admission | API de Kubernetes con manifiesto de pod | namespace, runAsNonRoot, allowPrivilegeEscalation, seccompProfile | 🔒 interno | La admisión evalúa el perfil y la versión del estándar; el kubelet aplica el contexto de seguridad. |
| F03 | Pod Security Admission → Pipeline de despliegue | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. La admisión comprueba el perfil**

Pod Security Admission verifica que cumpla el perfil restringido definido por la etiqueta del namespace.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph API["Plano de control Kubernetes<br/>&nbsp;"]
  B["🛡️ Pod Security Admission<br/>perfil y versión"]
  PSA{{"🛡️ Pod Security Admission<br/>perfil restricted"}}
  NSL[/"🏷️ Etiqueta de namespace"/]
 end
 B -->|"F05 · evaluar el perfil del pod"| PSA
 PSA -->|"F06 · leer el perfil del namespace"| NSL
 style API fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Pod Security Admission → Pod Security Admission | Admisión | securityContext, capacidades | 🔒 interno | Se rechaza privilegiado o hostPath |
| F06 | Pod Security Admission → Etiqueta de namespace | Lectura de etiqueta | namespace, perfil | 🔒 interno | La etiqueta la controla la plataforma |

**3. Solo lo conforme llega al runtime**

Un pod no conforme se rechaza; los namespaces exentos están documentados.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph API["Plano de control Kubernetes<br/>&nbsp;"]
  B["🛡️ Pod Security Admission<br/>perfil y versión"]
 end
 subgraph RUN["Runtime Kubernetes<br/>&nbsp;"]
  C[("⚙️ Runtime Kubernetes<br/>aplica límites configurados")]
  EXC[/"📝 Namespace exento"/]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · pod admitido"| C
 C -->|"F07 · ¿namespace exento?"| EXC
 B -.->|"F04 · decisión y correlación"| L
 style API fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style RUN fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Pod Security Admission → Runtime Kubernetes | Pod admitido y evento | pod, namespace, policy, decision | 🔒 interno | El runtime verifica identidad y límites configurados; se observan los eventos de incumplimiento. |
| F07 | Runtime Kubernetes → Namespace exento | Consulta de exención | namespace | 🔒 interno | Toda exención está documentada |
| F04 | Pod Security Admission → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Pipeline de despliegue<br/>propone el pod
 participant n_B as 🛡️ Pod Security Admission<br/>perfil y versión
 participant n_PSA as 🛡️ Pod Security Admission<br/>perfil restricted
 participant n_NSL as 🏷️ Etiqueta de namespace
 participant n_C as ⚙️ Runtime Kubernetes<br/>aplica límites configurados
 participant n_EXC as 📝 Namespace exento
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. El pipeline envía el pod al servidor de API
 n_A->>n_B: F01 · manifiesto de pod
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_NSL: 2. La admisión comprueba el perfil
 n_B->>n_PSA: F05 · evaluar el perfil del pod
 n_PSA->>n_NSL: F06 · leer el perfil del namespace
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Solo lo conforme llega al runtime
 n_B->>n_C: F02 · pod admitido
 n_C->>n_EXC: F07 · ¿namespace exento?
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
 subgraph S1["1 · Definir el perfil"]
  direction TB
  sp1[" "]:::sep
  c1_1["Perfil restringido obligatorio"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Fijar la versión"]
  direction TB
  sp2[" "]:::sep
  c2_1["Versión de política fijada"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Excepciones"]
  direction TB
  sp3[" "]:::sep
  c3_1["Excepciones explícitas"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un pod privilegiado se admite"]:::amen
  g1_2["La política cambia con la actualización del clúster"]:::amen
  g1_3["Excepciones que se vuelven la norma"]:::amen
  g1_4["Rechazos sin evidencia"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · CM-7"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CM-2"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · CA-5"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Definir el perfil** — _¿Qué se permite?_<br>Si falla: pods con privilegios.
- **2 · Fijar la versión** — _¿Qué reglas aplican?_<br>Si falla: cambios inesperados.
- **3 · Excepciones** — _¿Quién y hasta cuándo?_<br>Si falla: excepciones permanentes.
- **4 · Registrar** — _¿Qué se rechazó?_<br>Si falla: sin evidencia.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Definir el perfil | Perfil restringido obligatorio | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Fijar la versión | Versión de política fijada | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Excepciones | Excepciones explícitas | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Un pod privilegiado se admite](Validacion.md#v01) · [La política cambia con la actualización del clúster](Validacion.md#v02) · [Excepciones que se vuelven la norma](Validacion.md#v03) · [Rechazos sin evidencia](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-5](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Un pod privilegiado se admite | Perfil restringido en admisión | Perfil restringido obligatorio | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | T · Manipulación | La política cambia con la actualización del clúster | Fijar la versión de la política | Versión de política fijada | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Excepciones que se vuelven la norma | Excepciones explícitas y revisadas | Excepciones explícitas | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | R · Repudio | Rechazos sin evidencia | Registrar los rechazos | Excepciones explícitas | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Pipeline de despliegue → Pod Security Admission | API de Kubernetes con manifiesto de pod | namespace, runAsNonRoot, allowPrivilegeEscalation, seccompProfile | 🔒 interno | La admisión evalúa el perfil y la versión del estándar; el kubelet aplica el contexto de seguridad. |
| F05 | Pod Security Admission → Pod Security Admission | Admisión | securityContext, capacidades | 🔒 interno | Se rechaza privilegiado o hostPath |
| F06 | Pod Security Admission → Etiqueta de namespace | Lectura de etiqueta | namespace, perfil | 🔒 interno | La etiqueta la controla la plataforma |
| F02 | Pod Security Admission → Runtime Kubernetes | Pod admitido y evento | pod, namespace, policy, decision | 🔒 interno | El runtime verifica identidad y límites configurados; se observan los eventos de incumplimiento. |
| F07 | Runtime Kubernetes → Namespace exento | Consulta de exención | namespace | 🔒 interno | Toda exención está documentada |
| F03 | Pod Security Admission → Pipeline de despliegue | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Pod Security Admission → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"namespace": "lab", "runAsNonRoot": true, "allowPrivilegeEscalation": false, "seccompProfile": "RuntimeDefault", "decision": "allow"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Perfil restringido obligatorio | `restricted` | Pod Security Admission | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: Least Privilege; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-7: Least Functionality | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Versión de política fijada | `una versión soportada` | Pod Security Admission | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-2: Baseline Configuration | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Excepciones explícitas | `con responsable y vencimiento` | Pod Security Admission | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: Configuration Change Control; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-5: Plan of Action and Milestones | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Perfil restringido obligatorio | `restricted` | aplicar el perfil restringido por defecto; los namespaces menos restrictivos son excepciones | Un pod con privilegios escapa al nodo. | Aplicaciones antiguas fallan y requieren adaptación. | V01 |
| Versión de política fijada | `una versión soportada` | fijar la versión de la política a una menor soportada y revisarla al actualizar | Una actualización cambia el comportamiento sin aviso. | Una versión antigua pierde nuevas protecciones. | V02 |
| Excepciones explícitas | `con responsable y vencimiento` | cada excepción se declara por namespace, con responsable y fecha límite | Se acumulan excepciones permanentes. | Exigir formalidad retrasa casos urgentes. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Pod Security Admission | [Parámetros del componente](config.yaml) | [Perfil restringido obligatorio](Validacion.md#v01)<br>[Versión de política fijada](Validacion.md#v02)<br>[Excepciones explícitas](Validacion.md#v03) |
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

- Aplicación que no cumple: adaptación o excepción acotada.
- Actualización del clúster: probar la política antes.
- Pod ya en ejecución con privilegios: revisar y migrar.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Activar el perfil por namespace.
2. Fijar la versión.
3. Inventariar excepciones.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-6: Least Privilege. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-7: Least Functionality. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-2: Baseline Configuration. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-3: Configuration Change Control. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CA-5: Plan of Action and Milestones. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
