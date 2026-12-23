# Admisión de pod con perfil restringido

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. El clúster solo admite pods que cumplen un perfil restringido (sin privilegios, sin root), con excepciones explícitas.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-23, citas de Kubernetes (Pod Security Standards, Pod Security Admission, configuración del controlador y buenas prácticas de RBAC) leídas en kubernetes.io, de NIST SP 800-53 (catálogo OSCAL 5.2.0) y de NIST SP 800-190 (PDF enlazado desde csrc.nist.gov, alojado en nvlpubs.nist.gov, host no registrado en `sources.json`) contrastadas por un agente (ola 4, tanda 2); sin revisión humana ni revisión independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Perfil restringido, versión de la política, excepciones explícitas y evidencia de rechazos |
| Cobertura de la ola 4 | Además del alcance: el modo enforce y el nivel por defecto del controlador, los controles que componen el perfil restringido (root, escalada de privilegios, seccomp, capacidades, volúmenes y espacios del host), las exenciones y las cuentas de controladores, quién cambia las etiquetas de namespace, la respuesta al origen, el evento de decisión, los avisos de los recursos de carga y las métricas de admisión |
| Fuera de alcance | Seguridad de la imagen (firma, procedencia, SBOM y escaneo; dominio 07), identidad de los pods y de las cuentas de servicio (04), seguridad del runtime, del nodo y del kubelet más allá de la admisión, y los motores de políticas de terceros |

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
 A -->|"F01 · manifiesto de pod 🔒"| B
 B -->|"F03 · resultado"| A
 style PIP fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style API fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Pipeline de despliegue → Pod Security Admission | API de Kubernetes con manifiesto de pod | namespace, identidad del solicitante, securityContext (runAsNonRoot, runAsUser, allowPrivilegeEscalation, seccompProfile, capabilities), volúmenes, hostNetwork, hostPID, hostIPC, privileged | 🔒 confidencial | El controlador de admisión evalúa el manifiesto contra el nivel y la versión de la etiqueta del namespace; el kubelet aplica después el contexto de seguridad. |
| F03 | Pod Security Admission → Pipeline de despliegue | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada; el detalle de los campos incumplidos queda en el registro, no en la respuesta. |

**2. La admisión comprueba el perfil**

El controlador de admisión verifica que el pod cumpla el perfil restringido que fija la etiqueta del namespace. Solo la administración de plataforma cambia la etiqueta y las exenciones.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph API["Plano de control Kubernetes<br/>&nbsp;"]
  B["🛡️ Pod Security Admission<br/>perfil y versión"]
  PSA{{"🛡️ Pod Security Admission<br/>perfil restricted"}}
  NSL[/"🏷️ Etiqueta de namespace"/]
  EXC[/"📝 Exenciones del controlador<br/>usuarios, namespaces, runtime classes"/]
 end
 subgraph PLT["Administración de plataforma<br/>&nbsp;"]
  ADM(["🧑💻 Administrador de plataforma"])
 end
 B -->|"F05 · evaluar el perfil del pod"| PSA
 PSA -->|"F06 · leer el perfil del namespace"| NSL
 ADM -->|"F08 · cambiar la etiqueta del namespace 🔒"| NSL
 ADM -->|"F09 · declarar o retirar exenciones 🔒"| EXC
 style API fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style PLT fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Pod Security Admission → Pod Security Admission | Admisión | securityContext, capacidades | 🔒 interno | Se rechaza privilegiado o hostPath |
| F06 | Pod Security Admission → Etiqueta de namespace | Lectura de etiqueta | namespace, perfil | 🔒 interno | La etiqueta la controla la plataforma |
| F08 | Administrador de plataforma → Etiqueta de namespace | Petición administrativa a la API de Kubernetes | identidad, namespace, etiquetas pod-security.kubernetes.io/* | 🔒 identidad | Solo la administración de plataforma escribe las etiquetas de seguridad de pod; ningún rol de un equipo recibe patch sobre Namespace. |
| F09 | Administrador de plataforma → Exenciones del controlador | Configuración del controlador de admisión (AdmissionConfiguration) | usernames, runtimeClasses, namespaces, responsable, vencimiento | 🔒 identidad | Cada exención se enumera con responsable y vencimiento; el archivo de configuración lo cambia la plataforma con revisión. |

**3. Solo lo conforme llega al runtime**

Un pod no conforme se rechaza; las exenciones están enumeradas y la decisión deja su registro.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph API["Plano de control Kubernetes<br/>&nbsp;"]
  B["🛡️ Pod Security Admission<br/>perfil y versión"]
  EXC[/"📝 Exenciones del controlador<br/>usuarios, namespaces, runtime classes"/]
 end
 subgraph RUN["Runtime Kubernetes<br/>&nbsp;"]
  C[("⚙️ Runtime Kubernetes<br/>aplica límites configurados")]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · pod admitido"| C
 B -->|"F07 · ¿solicitud exenta? 🔒"| EXC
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
| F02 | Pod Security Admission → Runtime Kubernetes | Pod admitido y evento | pod, namespace, policy, decision | 🔒 interno | Solo el pod que cumple el nivel de enforce llega al runtime; el kubelet verifica el contexto de seguridad y se observan los eventos de incumplimiento. |
| F07 | Pod Security Admission → Exenciones del controlador | Consulta de exención en el controlador | usuario autenticado, runtime class, namespace | 🔒 identidad | Las exenciones se enumeran de forma explícita; el controlador ignora por completo (enforce, audit y warn) las solicitudes que cumplen un criterio de exención. |
| F04 | Pod Security Admission → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, namespace, subject_ref, decisión, reason_code, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación · 🟦 Identidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F09 se detallan en «Detalle de interfaces y datos»._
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
 participant n_EXC as 📝 Exenciones del controlador<br/>usuarios, namespaces, runtime classes
 participant n_C as ⚙️ Runtime Kubernetes<br/>aplica límites configurados
 participant n_L as 🗄️ Registro protegido
 actor n_ADM as 🧑💻 Administrador de plataforma
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. El pipeline envía el pod al servidor de API
 n_A->>n_B: F01 · manifiesto de pod 🔒
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_ADM: 2. La admisión comprueba el perfil
 n_B->>n_PSA: F05 · evaluar el perfil del pod
 n_PSA->>n_NSL: F06 · leer el perfil del namespace
 n_ADM->>n_NSL: F08 · cambiar la etiqueta del namespace 🔒
 n_ADM->>n_EXC: F09 · declarar o retirar exenciones 🔒
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Solo lo conforme llega al runtime
 n_B->>n_C: F02 · pod admitido
 n_B->>n_EXC: F07 · ¿solicitud exenta? 🔒
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una petición

Un pipeline propone un pod con `runAsNonRoot` en falso a un namespace de carga (F01). El controlador lo evalúa contra el nivel de la etiqueta del namespace (F05, F06), nota que viola restricted y, como el namespace tiene el modo enforce, lo rechaza. El rechazo vuelve al pipeline solo con el identificador de correlación, la decisión y un código de motivo (F03); el detalle de los controles incumplidos y las credenciales de prueba que viajaban en el manifiesto quedan fuera de la respuesta y del registro, y el evento lleva los siete campos mínimos (F04). Si en lugar de un pod el pipeline crea un Deployment, la creación pasa con un aviso y una anotación de auditoría, porque enforce actúa sobre los pods y no sobre los recursos de carga; el pod que crea el controlador sí se rechaza. Un equipo que intenta poner su namespace en `privileged` recibe un 403: las etiquetas las cambia la plataforma (F08). Un namespace creado sin etiquetas recibe el nivel por defecto del controlador, que es restricted (F08). Las exenciones están enumeradas con responsable y vencimiento (F09), no incluyen cuentas de controladores (F07), y las métricas de exenciones y de errores de evaluación disparan una alerta (F04).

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
  c1_2["Modo enforce activo"]:::ctl
  c1_3["Nivel por defecto del controlador"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3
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
  c3_2["Cuentas de controladores sin exención"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Quién cambia la política"]
  direction TB
  sp4[" "]:::sep
  c4_1["Etiquetas de namespace solo por la plataforma"]:::ctl
  sp4 ~~~ c4_1
 end
 subgraph S5["5 · Responder y registrar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Respuesta de rechazo mínima"]:::ctl
  c5_2["Campos del evento de decisión"]:::ctl
  c5_3["Datos excluidos del registro"]:::ctl
  c5_4["Avisos y auditoría al mismo nivel"]:::ctl
  c5_5["Métricas de admisión vigiladas"]:::ctl
  sp5 ~~~ c5_1 ~~~ c5_2 ~~~ c5_3 ~~~ c5_4 ~~~ c5_5
 end
 S1 --> S2 --> S3 --> S4 --> S5
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S5 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v16" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c5_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c5_5 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v17" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un pod privilegiado o con los espacios del host se admite"]:::amen
  g1_2["La política cambia con la actualización del clúster"]:::amen
  g1_3["Un contenedor corre como root"]:::amen
  g1_4["Escalada de privilegios por set-user-ID"]:::amen
  g1_5["Contenedor sin perfil seccomp"]:::amen
  g1_6["Capacidades de Linux de más"]:::amen
  g1_7["Volumen hostPath u otro no permitido"]:::amen
  g1_8["Namespace con solo aviso"]:::amen
  g1_9["Cuenta de controlador exenta"]:::amen
  g1_10["Un equipo baja el nivel de su namespace"]:::amen
  g1_11["Namespace sin etiqueta"]:::amen
  g1_12["Exenciones que se vuelven la norma"]:::amen
  g1_13["Respuesta con datos internos"]:::amen
  g1_14["Decisión sin evidencia"]:::amen
  g1_15["Credenciales en el registro"]:::amen
  g1_16["Plantilla no conforme sin aviso"]:::amen
  g1_17["Exenciones y errores sin alerta"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14 ~~~ g1_15 ~~~ g1_16 ~~~ g1_17
 end
 subgraph G2["Fundamentos (Kubernetes y NIST contrastados con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-6(1)"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CM-7"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CM-2"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · CM-5"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · CM-6"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_11["NIST SP 800-190"]:::fund
  g2_12["Kubernetes · Pod Security Standards"]:::fund
  g2_13["Kubernetes · Pod Security Admission"]:::fund
  g2_14["Kubernetes · configurar el controlador de admisión"]:::fund
  g2_15["Kubernetes · buenas prácticas de RBAC"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14 ~~~ g2_15
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v16" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_15 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_16 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v15" "Abrir en el repositorio" _blank
 click g1_17 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/Validacion.md#v17" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_15 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Definir el perfil** — _¿Qué se permite?_<br>Si falla: pods con privilegios.
- **2 · Fijar la versión** — _¿Qué reglas aplican?_<br>Si falla: cambios inesperados.
- **3 · Excepciones** — _¿Quién y hasta cuándo?_<br>Si falla: excepciones permanentes.
- **4 · Quién cambia la política** — _¿Quién escribe las etiquetas?_<br>Si falla: un equipo baja su propio nivel.
- **5 · Responder y registrar** — _¿Qué se rechazó y qué se ve?_<br>Si falla: sin evidencia o con secretos en el registro.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Definir el perfil | Perfil restringido obligatorio | [Validacion.md#v01](Validacion.md#v01) |
|  | Modo enforce activo | [Validacion.md#v05](Validacion.md#v05) |
|  | Nivel por defecto del controlador | [Validacion.md#v16](Validacion.md#v16) |
| 2 · Fijar la versión | Versión de política fijada | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Excepciones | Excepciones explícitas | [Validacion.md#v03](Validacion.md#v03) |
|  | Cuentas de controladores sin exención | [Validacion.md#v11](Validacion.md#v11) |
| 4 · Quién cambia la política | Etiquetas de namespace solo por la plataforma | [Validacion.md#v12](Validacion.md#v12) |
| 5 · Responder y registrar | Respuesta de rechazo mínima | [Validacion.md#v13](Validacion.md#v13) |
|  | Campos del evento de decisión | [Validacion.md#v14](Validacion.md#v14) |
|  | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
|  | Avisos y auditoría al mismo nivel | [Validacion.md#v15](Validacion.md#v15) |
|  | Métricas de admisión vigiladas | [Validacion.md#v17](Validacion.md#v17) |

**Riesgos cubiertos:** [Un pod privilegiado o con los espacios del host se admite](Validacion.md#v01) · [La política cambia con la actualización del clúster](Validacion.md#v02) · [Un contenedor corre como root](Validacion.md#v06) · [Escalada de privilegios por set-user-ID](Validacion.md#v07) · [Contenedor sin perfil seccomp](Validacion.md#v08) · [Capacidades de Linux de más](Validacion.md#v09) · [Volumen hostPath u otro no permitido](Validacion.md#v10) · [Namespace con solo aviso](Validacion.md#v05) · [Cuenta de controlador exenta](Validacion.md#v11) · [Un equipo baja el nivel de su namespace](Validacion.md#v12) · [Namespace sin etiqueta](Validacion.md#v16) · [Exenciones que se vuelven la norma](Validacion.md#v03) · [Respuesta con datos internos](Validacion.md#v13) · [Decisión sin evidencia](Validacion.md#v14) · [Credenciales en el registro](Validacion.md#v04) · [Plantilla no conforme sin aviso](Validacion.md#v15) · [Exenciones y errores sin alerta](Validacion.md#v17)

**Fundamentos (Kubernetes y NIST contrastados con su texto):** [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-190](README.md#estándares-y-fundamentos-técnicos) · [Kubernetes · Pod Security Standards](README.md#estándares-y-fundamentos-técnicos) · [Kubernetes · Pod Security Admission](README.md#estándares-y-fundamentos-técnicos) · [Kubernetes · configurar el controlador de admisión](README.md#estándares-y-fundamentos-técnicos) · [Kubernetes · buenas prácticas de RBAC](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Un pod privilegiado o con los espacios de nombres del host (red, PID, IPC) se admite y escapa al nodo | Perfil restringido en admisión; rechaza privileged y los espacios del host | Perfil restringido obligatorio | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | La política cambia con la actualización del clúster | Fijar la versión de la política en la etiqueta del namespace | Versión de política fijada | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Un contenedor corre como root (UID 0) dentro del pod admitido | Exigir runAsNonRoot y no fijar runAsUser en 0 | Perfil restringido obligatorio | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Un proceso gana privilegios por un binario set-user-ID o set-group-ID | allowPrivilegeEscalation en false | Perfil restringido obligatorio | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Un contenedor sin perfil seccomp, o con el perfil Unconfined, amplía las llamadas al sistema disponibles | seccompProfile RuntimeDefault o Localhost | Perfil restringido obligatorio | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Un contenedor conserva o agrega capacidades de Linux más allá de lo necesario | Descartar ALL y agregar solo NET_BIND_SERVICE | Perfil restringido obligatorio | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Un volumen hostPath u otro tipo no permitido da acceso al sistema de archivos del nodo | Solo los tipos de volumen que permite el perfil restringido | Perfil restringido obligatorio | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Un pod no conforme llega al runtime porque el namespace solo tiene los modos de aviso o de auditoría, que permiten la creación | Modo enforce en cada namespace de carga | Modo enforce activo | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | Una cuenta de servicio de un controlador (como el de ReplicaSet) figura entre las exenciones y exime a cualquier usuario que pueda crear la carga correspondiente | No exentar cuentas de controladores | Cuentas de controladores sin exención | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta al origen no confiable revela datos internos o el detalle del manifiesto más allá de lo necesario para corregir | Respuesta con correlation_id, decisión y reason_code; el detalle, solo en el registro | Respuesta de rechazo mínima | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó, sobre qué namespace, para quién y por qué | Evento correlacionado por decisión, con los campos mínimos de un registro | Campos del evento de decisión | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens que viajaban en el manifiesto | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | R · Repudio | Una carga con plantilla no conforme se crea sin advertencia ni anotación de auditoría y el defecto aparece solo cuando falla el pod | Modos warn y audit al mismo nivel que enforce | Avisos y auditoría al mismo nivel | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F04 | R · Repudio | Las solicitudes exentas y los errores de evaluación no dejan una señal que alguien observe | Vigilar las métricas de errores y de exenciones con alerta | Métricas de admisión vigiladas | [V17](Validacion.md#v17) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | Quien puede hacer patch de un namespace baja el nivel o el modo de su etiqueta y configura una política más permisiva que la prevista | Solo la administración de plataforma modifica las etiquetas; sin patch de namespaces para roles de equipo | Etiquetas de namespace solo por la plataforma | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F08 | E · Elevación de privilegios | Un namespace sin etiquetas de seguridad de pod recibe el nivel por defecto del controlador, que es privileged mientras no se configure otro | Nivel por defecto del controlador en restricted | Nivel por defecto del controlador | [V16](Validacion.md#v16) | escrito en parte, no ejecutado |
| F09 | E · Elevación de privilegios | Una exención sin responsable ni vencimiento se vuelve permanente y la norma pasa a ser la excepción | Exenciones explícitas, con responsable y vencimiento | Excepciones explícitas | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) por flujo.** Siete flujos llevan análisis STRIDE y dos se declaran «sin análisis». F01 cruza del pipeline, no confiable, al plano de control y lleva el manifiesto, que puede contener credenciales (por eso es confidencial); F02 decide qué llega al runtime; F03 devuelve la respuesta al origen no confiable; F04 lleva el evento de decisión; F07 es la consulta de exenciones, que toca identidad; F08 y F09 son cambios administrativos (etiquetas de namespace y exenciones).

**Clasificación de F07 y criterio para F05 y F06.** F07 es «identidad» y confidencial, como F08 y F09: la consulta de exención lleva el usuario autenticado, y la lista de quién queda exento es el mapa de lo que el controlador no evalúa. Antes llevaba `confidencial: false` sin explicación; se alineó en la revisión global v1. F05 y F06 van «sin análisis» con este criterio: un flujo interno que solo lee configuración dentro de la zona del controlador, sin identidades ni datos sensibles, no lleva STRIDE cuando el riesgo de alterar esa configuración se analiza en el flujo administrativo que la escribe (aquí F08, para la etiqueta de namespace). Policy as Code F05 y F06 sí llevan STRIDE porque el motor carga la política y las excepciones que deciden cada admisión y ese patrón comprueba la integridad de lo cargado en el propio flujo de lectura (firma del paquete, parámetro ausente, excepción vencida); la diferencia es deliberada y es una lectura del criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md), no una regla de la fuente.

**Filas que comparten parámetro y filas reasignadas.** Las filas de F01 con V06 a V10 comparten el parámetro «Perfil restringido obligatorio» con V01: son los controles que componen el nivel restricted y cada una tiene su amenaza y su caso, pero el nivel se fija con un solo valor (`containers.enforce`). La fila «Excepciones que se vuelven la norma» (V03) pasó de F02 a F09, la declaración administrativa de las exenciones; «Rechazos sin evidencia», que citaba «Excepciones explícitas» en F02, pasó a F04 con «Campos del evento de decisión» (V14), que es el parámetro que lo sostiene. La fila de F03 (V04) pasó a F04 («El registro guarda credenciales»), donde ya estaba; F03 lleva ahora «Respuesta de rechazo mínima» (V13). V04 sigue respaldando solo el contenido del registro. V05, V11, V12, V13, V14, V15, V16 y V17 son casos nuevos de amenazas que las páginas de Kubernetes describen, salvo V13, que es criterio del patrón (hipótesis declarada).

**Correcciones al modelo.** F07 iba de «Runtime Kubernetes» a «Namespace exento» y la zona del runtime contenía el nodo de exenciones; según la página de Pod Security Admission, la exención la evalúa el controlador de admisión y se declara en su configuración, así que F07 sale ahora del controlador y el nodo de exenciones pasó a la zona del plano de control. Los IDs de flujos, nodos y vistas se conservaron.

### Flujos sin análisis STRIDE

| Flujo | Razón | Riesgo residual |
|---|---|---|
| F05 · Pod Security Admission → Pod Security Admission | Ambos extremos son el mismo controlador de admisión, dentro del plano de control, y el flujo solo lleva los campos del manifiesto que se comparan con el nivel, sin identidades, secretos ni datos sensibles. En este paso no hay una decisión de privilegio distinta de la de F01. | Lo que se admite se analiza en F01 (V01, V02 y V06 a V10) y lo que se salta, en F07 (V11) y F09 (V03). Un defecto del propio controlador o un control que Pod Security Standards no cubre (por ejemplo SELinux, AppArmor o sysctls, que este patrón no parametriza) no se modela. |
| F06 · Pod Security Admission → Etiqueta de namespace | El controlador lee la etiqueta del namespace (nivel, modo y versión) dentro del plano de control, sin cruzar un límite de confianza ni llevar datos sensibles. | El riesgo está en quién escribe la etiqueta (F08, V12) y en qué pasa cuando falta (F08, V16). Una etiqueta de versión inválida cuenta como error de evaluación y se evalúa con el último restricted (V17). |

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Pipeline de despliegue → Pod Security Admission | API de Kubernetes con manifiesto de pod | namespace, identidad del solicitante, securityContext (runAsNonRoot, runAsUser, allowPrivilegeEscalation, seccompProfile, capabilities), volúmenes, hostNetwork, hostPID, hostIPC, privileged | 🔒 confidencial | El controlador de admisión evalúa el manifiesto contra el nivel y la versión de la etiqueta del namespace; el kubelet aplica después el contexto de seguridad. |
| F05 | Pod Security Admission → Pod Security Admission | Admisión | securityContext, capacidades | 🔒 interno | Se rechaza privilegiado o hostPath |
| F06 | Pod Security Admission → Etiqueta de namespace | Lectura de etiqueta | namespace, perfil | 🔒 interno | La etiqueta la controla la plataforma |
| F02 | Pod Security Admission → Runtime Kubernetes | Pod admitido y evento | pod, namespace, policy, decision | 🔒 interno | Solo el pod que cumple el nivel de enforce llega al runtime; el kubelet verifica el contexto de seguridad y se observan los eventos de incumplimiento. |
| F07 | Pod Security Admission → Exenciones del controlador | Consulta de exención en el controlador | usuario autenticado, runtime class, namespace | 🔒 identidad | Las exenciones se enumeran de forma explícita; el controlador ignora por completo (enforce, audit y warn) las solicitudes que cumplen un criterio de exención. |
| F03 | Pod Security Admission → Pipeline de despliegue | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada; el detalle de los campos incumplidos queda en el registro, no en la respuesta. |
| F04 | Pod Security Admission → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, namespace, subject_ref, decisión, reason_code, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F08 | Administrador de plataforma → Etiqueta de namespace | Petición administrativa a la API de Kubernetes | identidad, namespace, etiquetas pod-security.kubernetes.io/* | 🔒 identidad | Solo la administración de plataforma escribe las etiquetas de seguridad de pod; ningún rol de un equipo recibe patch sobre Namespace. |
| F09 | Administrador de plataforma → Exenciones del controlador | Configuración del controlador de admisión (AdmissionConfiguration) | usernames, runtimeClasses, namespaces, responsable, vencimiento | 🔒 identidad | Cada exención se enumera con responsable y vencimiento; el archivo de configuración lo cambia la plataforma con revisión. |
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
| Perfil restringido obligatorio | `restricted` | Pod Security Admission | [Kubernetes · Pod Security Standards](https://kubernetes.io/docs/concepts/security/pod-security-standards/) · La política Restricted aplica las prácticas actuales de endurecimiento de pods a costa de cierta compatibilidad e incluye todo lo de Baseline; Baseline no admite contenedores privilegiados, espacios de nombres del host ni volúmenes hostPath; Restricted agrega, entre otros, no ejecutar como root, descartar todas las capacidades, perfil seccomp definido y un conjunto limitado de tipos de volumen. La introducción de cada nivel dice que los controles «should be enforced/disallowed» (deberían imponerse o prohibirse), pero varias filas de controles de Restricted usan «must» (por ejemplo, compartir los espacios de nombres del host debe prohibirse, los contenedores deben descartar todas las capacidades y el perfil seccomp debe fijarse de forma explícita) y la de escalada de privilegios usa «should not». (contrastada con la fuente, leída en kubernetes.io el 2026-12-23); [Kubernetes · Pod Security Admission](https://kubernetes.io/docs/concepts/security/pod-security-admission/) · Pod Security admission aplica las restricciones por namespace cuando se crean los pods, según el nivel (privileged, baseline o restricted) que fija una etiqueta del namespace, y el modo enforce rechaza el pod que viola la política. (contrastada con la fuente, leída en kubernetes.io el 2026-12-23); [Kubernetes · buenas prácticas de RBAC](https://kubernetes.io/docs/concepts/security/rbac-good-practices/) · Donde no se confía del todo en quien puede crear pods, hay que imponer el estándar Baseline o Restricted, con Pod Security admission u otro mecanismo; quien puede ejecutar pods privilegiados puede usar ese acceso para llegar al nodo y escalar privilegios. (contrastada con la fuente, leída en kubernetes.io el 2026-12-23); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el mínimo privilegio, de modo que los usuarios y los procesos que actúan en su nombre tengan solo los accesos necesarios. Cobertura parcial: no habla de contenedores; que el nivel sea restricted es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-7: configurar el sistema para ofrecer solo las capacidades que la organización defina como esenciales y prohibir o restringir las funciones, puertos, protocolos, software y servicios que defina. Cobertura parcial: no nombra privilegios de contenedor (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-190](https://csrc.nist.gov/pubs/sp/800/190/final) · Un contenedor en modo privilegiado accede a todos los dispositivos del host y puede actuar como parte del SO del host (sección 3.4.3). Las organizaciones deberían automatizar el cumplimiento de la configuración del runtime, aplicarlo de forma continua y usar al menos los perfiles seccomp por defecto del runtime (sección 4.4.3). Cobertura parcial: no nombra el nivel restricted de Kubernetes (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov, alojado en nvlpubs.nist.gov, host no registrado en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Versión de política fijada | `una versión soportada` | Pod Security Admission | [Kubernetes · Pod Security Admission](https://kubernetes.io/docs/concepts/security/pod-security-admission/) · La etiqueta de versión de cada modo fija la política a la que acompañó una menor concreta de Kubernetes (por ejemplo v1.38) o la deja en latest. (contrastada con la fuente, leída en kubernetes.io el 2026-12-23); [Kubernetes · configurar el controlador de admisión](https://kubernetes.io/docs/tasks/configure-pod-container/enforce-standards-admission-controller/) · Cuando no se pone la etiqueta de versión, el valor por defecto del controlador es latest. (contrastada con la fuente, leída en kubernetes.io el 2026-12-23); [Kubernetes · Pod Security Standards](https://kubernetes.io/docs/concepts/security/pod-security-standards/) · En Kubernetes v1.25 la política Restricted pasó a usar el campo pod.spec.os.name y relaja controles propios de Linux (escalada de privilegios, seccomp y capacidades) para los pods de Windows; si hay nodos con kubelets anteriores a v1.24, que no aplican el campo, Restricted debería fijarse a una versión anterior a v1.25. (contrastada con la fuente, leída en kubernetes.io el 2026-12-23); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-2: mantener bajo control de configuración una línea base actual y revisarla y actualizarla cuando se instalan o actualizan componentes. Cobertura parcial: no habla de versiones de una política de admisión; fijar la versión y revisarla al actualizar es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Excepciones explícitas | `con responsable y vencimiento (90 días en el laboratorio)` | Pod Security Admission | [Kubernetes · Pod Security Admission](https://kubernetes.io/docs/concepts/security/pod-security-admission/) · Las exenciones deben enumerarse de forma explícita; las solicitudes que cumplen un criterio de exención (usuario, runtime class o namespace) se ignoran por completo, sin enforce, audit ni warn. (contrastada con la fuente, leída en kubernetes.io el 2026-12-23); [Kubernetes · configurar el controlador de admisión](https://kubernetes.io/docs/tasks/configure-pod-container/enforce-standards-admission-controller/) · Las exenciones se declaran en la configuración del controlador de admisión (usernames, runtimeClasses y namespaces), que se pasa al kube-apiserver. (contrastada con la fuente, leída en kubernetes.io el 2026-12-23); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-6: identificar, documentar y aprobar las desviaciones de la configuración establecida y vigilar y controlar los cambios. Cobertura parcial: no dice que cada desviación lleve responsable ni vencimiento (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: revisar y aprobar o rechazar los cambios sujetos a control de configuración, conservar el registro de las decisiones y vigilar esas actividades. Cobertura parcial: no habla de exenciones de admisión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: asegurar que los registros de auditoría establezcan qué ocurrió, cuándo, dónde, la fuente, el resultado y la identidad. Cobertura parcial: dice qué debe contener un registro, no qué excluir; la guía advierte que registrar entradas puede revelar datos que luego hay que proteger (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Modo enforce activo | `enforce` | Pod Security Admission | [Kubernetes · Pod Security Admission](https://kubernetes.io/docs/concepts/security/pod-security-admission/) · El modo enforce rechaza el pod que viola la política; los modos audit y warn solo agregan una anotación de auditoría o un aviso al usuario y permiten la creación; un namespace puede configurar cualquiera de los modos o todos. (contrastada con la fuente, leída en kubernetes.io el 2026-12-23); [NIST SP 800-190](https://csrc.nist.gov/pubs/sp/800/190/final) · Las organizaciones deberían usar herramientas o procesos que evalúen de forma continua la configuración y la apliquen de manera activa (sección 4.4.3). Cobertura parcial: no distingue modos de un controlador de admisión (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov, alojado en nvlpubs.nist.gov, host no registrado en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Cuentas de controladores sin exención | `ninguna cuenta de controlador exenta` | Pod Security Admission | [Kubernetes · Pod Security Admission](https://kubernetes.io/docs/concepts/security/pod-security-admission/) · Casi todos los pods los crea un controlador a partir de un recurso de carga; exentar a un usuario final solo lo exime al crear pods directamente, y las cuentas de servicio de los controladores (como la del controlador de ReplicaSet) no deberían exentarse, porque eso exime implícitamente a cualquier usuario que pueda crear el recurso de carga. (contrastada con la fuente, leída en kubernetes.io el 2026-12-23); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el mínimo privilegio a usuarios y procesos. Cobertura parcial: no habla de exenciones de admisión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
| Etiquetas de namespace solo por la plataforma | `solo administración de plataforma` | Pod Security Admission | [Kubernetes · buenas prácticas de RBAC](https://kubernetes.io/docs/concepts/security/rbac-good-practices/) · Quien puede hacer patch de objetos Namespace (con un RoleBinding de namespace a un Role con ese permiso) puede modificar las etiquetas de ese namespace; en clústeres con Pod Security Admission eso puede permitir configurarlo con una política más permisiva que la prevista por los administradores. (contrastada con la fuente, leída en kubernetes.io el 2026-12-23); [Kubernetes · Pod Security Admission](https://kubernetes.io/docs/concepts/security/pod-security-admission/) · El nivel y el modo de cada namespace los definen etiquetas del propio namespace. (contrastada con la fuente, leída en kubernetes.io el 2026-12-23); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-5: definir, documentar, aprobar y aplicar restricciones de acceso lógico a los cambios del sistema, de modo que solo personas calificadas y autorizadas inicien cambios. Cobertura parcial: no habla de etiquetas de namespace (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6(1): autorizar el acceso a las funciones de seguridad solo a las funciones definidas; la guía incluye configurar autorizaciones y eventos a auditar. Cobertura parcial: no nombra Kubernetes (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
| Nivel por defecto del controlador | `restricted` | Pod Security Admission | [Kubernetes · configurar el controlador de admisión](https://kubernetes.io/docs/tasks/configure-pod-container/enforce-standards-admission-controller/) · El controlador permite fijar valores por defecto para los modos cuya etiqueta no está puesta; el nivel por defecto es privileged y la versión por defecto es latest. (contrastada con la fuente, leída en kubernetes.io el 2026-12-23); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-6: establecer la configuración de los componentes en el modo más restrictivo compatible con los requisitos operativos. Cobertura parcial: no habla de admisión de pods (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V16 |
| Respuesta de rechazo mínima | `correlation_id, decisión y reason_code` | Pod Security Admission | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error que den la información necesaria para corregir sin revelar información explotable. Cobertura parcial: no habla de admisión; la respuesta del patrón por un canal aparte es criterio del patrón y la API de Kubernetes devuelve por sí misma el motivo del rechazo (no se leyó cuánto detalle) (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
| Campos del evento de decisión | `siete campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros de auditoría deben establecer qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría para los tipos de evento definidos, con el contenido de AU-3. Cobertura parcial: no dice qué tipos de evento auditar en admisión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V14 |
| Avisos y auditoría al mismo nivel | `warn y audit en restricted` | Pod Security Admission | [Kubernetes · Pod Security Admission](https://kubernetes.io/docs/concepts/security/pod-security-admission/) · Los modos audit y warn se aplican también a los recursos de carga (Deployment, Job) para detectar violaciones pronto, mientras que enforce solo se aplica a los pods resultantes; audit agrega una anotación al evento del registro de auditoría y warn muestra un aviso al usuario. (contrastada con la fuente, leída en kubernetes.io el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V15 |
| Métricas de admisión vigiladas | `pod_security_errors_total y pod_security_exemptions_total con alerta` | Registro protegido | [Kubernetes · Pod Security Admission](https://kubernetes.io/docs/concepts/security/pod-security-admission/) · El kube-apiserver expone pod_security_errors_total (errores que impiden la evaluación normal; los no fatales pueden hacer que se aplique el último perfil restricted), pod_security_evaluations_total y pod_security_exemptions_total (solicitudes exentas). Cobertura parcial: la página lista las métricas; alertar sobre ellas es criterio del patrón (contrastada con la fuente, leída en kubernetes.io el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V17 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Las páginas de Pod Security Standards, Pod Security Admission y la de configuración del controlador se leyeron completas en kubernetes.io el 2026-12-23; la de buenas prácticas de RBAC, con búsqueda selectiva por «Namespace», que devolvió el texto de las secciones de mínimo privilegio, endurecimiento, revisión periódica y privilegios de escalada. Los controles NIST SP 800-53 se contrastaron con el catálogo OSCAL 5.2.0. NIST SP 800-190: la página de csrc.nist.gov solo trae el resumen; el texto completo se leyó en el PDF que esa página enlaza (alojado en nvlpubs.nist.gov, host no registrado en `sources.json`), secciones 3.4.3, 3.4.5, 3.5.5, 4.1.2, 4.3.1, 4.4.3 y 4.4.5. Donde la fuente dice «should» o «no deberían», la cláusula lo conserva.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Perfil restringido obligatorio | Pod Security Standards describe Restricted y Baseline; la introducción de cada nivel usa «should be enforced/disallowed», pero varias filas de controles de Restricted usan «must»; Pod Security Admission describe el modo enforce y las buenas prácticas de RBAC piden Baseline o Restricted donde no se confía del todo. AC-6 y CM-7 solo en parte (no hablan de contenedores); SP 800-190 (PDF en nvlpubs.nist.gov, host no registrado) sobre el modo privilegiado y los perfiles seccomp por defecto. Qué nivel exige cada carga es criterio del dueño |
| Versión de política fijada | Pod Security Admission describe la etiqueta de versión; la página de configuración dice que el valor por defecto es latest; Pod Security Standards documenta el cambio de Restricted en v1.25. CM-2 solo en parte. Qué menor fijar es criterio del dueño |
| Excepciones explícitas | **Parcial.** La fuente dice que las exenciones se enumeran de forma explícita y que lo exento se ignora por completo; el responsable y el vencimiento (90 días en el laboratorio) son criterio del patrón y el parámetro queda como hipótesis; CM-6 (desviaciones documentadas y aprobadas) y CM-3 solo en parte; CA-5 se quitó de este parámetro porque trata del plan de acción para corregir debilidades, no de exenciones de admisión |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe contener un registro, no qué excluir. «Nunca registrar credenciales ni tokens» es criterio del patrón; el registro del patrón es un diseño propio, no el registro de auditoría de Kubernetes |
| Modo enforce activo | La página dice que audit y warn permiten la creación y solo enforce rechaza. SP 800-190 (PDF en nvlpubs.nist.gov, host no registrado en `sources.json`) pide aplicar de forma activa y continua; cobertura parcial |
| Cuentas de controladores sin exención | La página de Pod Security Admission advierte que no deberían exentarse las cuentas de servicio de los controladores. AC-6 solo en parte |
| Etiquetas de namespace solo por la plataforma | Las buenas prácticas de RBAC dicen que patch sobre Namespace permite cambiar las etiquetas y, con Pod Security Admission, una política más permisiva. CM-5 y AC-6(1) solo en parte; ninguna nombra las etiquetas |
| Nivel por defecto del controlador | La página de configuración dice que el nivel por defecto es privileged y que se puede cambiar; CM-6 pide el modo más restrictivo compatible con la operación (cobertura parcial) |
| Respuesta de rechazo mínima | **Hipótesis.** SI-11 pide mensajes sin información explotable, pero no habla de admisión, y no se leyó cuánto detalle devuelve por sí misma la API de Kubernetes ante un rechazo; el canal de respuesta del patrón es una decisión de diseño |
| Campos del evento de decisión | AU-3 y AU-12 dicen qué debe contener un registro y que se genere. Qué eventos de admisión auditar es criterio del patrón |
| Avisos y auditoría al mismo nivel | La página dice que audit y warn se aplican a los recursos de carga y enforce solo a los pods. Qué nivel poner en warn y audit es criterio del patrón |
| Métricas de admisión vigiladas | **Parcial.** La página lista las tres métricas y dice que un error no fatal puede aplicar el último restricted; alertar sobre ellas es criterio del patrón |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Perfil restringido obligatorio | `restricted` | aplicar el nivel restricted en modo enforce por defecto en los namespaces de carga; los menos restrictivos son excepciones con responsable | Un pod con privilegios, con root o con hostPath escapa al nodo y alcanza a los demás pods. | Aplicaciones antiguas que corren como root o piden capacidades fallan y requieren adaptación; la página de Pod Security Standards reconoce el costo de compatibilidad. | V01 |
| Versión de política fijada | `una versión soportada` | fijar la versión de cada modo a una menor soportada y revisarla al actualizar el clúster | Una actualización cambia la política sin aviso: la propia página documenta que Restricted cambió en v1.25 para los pods de Windows. | Una versión antigua pierde protecciones nuevas y exige revisar la etiqueta en cada actualización. | V02 |
| Excepciones explícitas | `con responsable y vencimiento (90 días en el laboratorio)` | cada exención se declara por namespace o usuario, con responsable y fecha límite; sin ellas no se aplica; el máximo de 90 días es hipótesis de laboratorio | Se acumulan exenciones permanentes y el control se salta sin que nadie lo vea. | Exigir formalidad retrasa casos urgentes; se compensa con un máximo corto renovable. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible del manifiesto | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Modo enforce activo | `enforce` | todo namespace de carga lleva el modo enforce; warn y audit complementan, no sustituyen | Un namespace con solo aviso o auditoría deja pasar pods que violan el nivel. | Los despliegues no conformes fallan en lugar de avisar; se mitiga con warn y audit antes de activar enforce. | V05 |
| Cuentas de controladores sin exención | `ninguna cuenta de controlador exenta` | no exentar cuentas de servicio de controladores; si una exención es inevitable, acotarla por namespace y vencimiento | Cualquiera que pueda crear un Deployment crea pods sin pasar por el perfil. | Algunos controladores del sistema necesitan crear pods privilegiados; se resuelve con un namespace exento y documentado, no con la cuenta del controlador. | V11 |
| Etiquetas de namespace solo por la plataforma | `solo administración de plataforma` | ningún rol de equipo recibe patch ni update sobre Namespace; la plataforma cambia las etiquetas con revisión | Un equipo baja el nivel de su propio namespace a privileged y se salta el control. | Todo cambio de etiqueta pasa por la plataforma, lo que retrasa a los equipos. | V12 |
| Nivel por defecto del controlador | `restricted` | configurar el nivel por defecto del controlador en restricted y exentar de forma explícita los namespaces de infraestructura que lo necesiten | Un namespace nuevo sin etiqueta queda sin límites hasta que alguien recuerde etiquetarlo. | Todo lo que se cree sin etiqueta debe cumplir restricted y los namespaces de infraestructura necesitan una exención documentada. | V16 |
| Respuesta de rechazo mínima | `correlation_id, decisión y reason_code` | la respuesta al origen lleva correlation_id, decisión y reason_code; el detalle de los campos incumplidos va solo al registro | El origen no confiable recibe el manifiesto o datos internos que no necesita para corregir. | El equipo necesita un paso más para ver el detalle (el registro con el correlation_id). | V13 |
| Campos del evento de decisión | `siete campos` | cada decisión, permitida o denegada, deja timestamp, correlation_id, namespace, subject_ref, decisión, reason_code y policy_version | Una decisión no se puede reconstruir: no se sabe sobre qué namespace, para quién ni con qué versión de la política. | Más volumen de registro; se acota registrando identificadores y no el contenido. | V14 |
| Avisos y auditoría al mismo nivel | `warn y audit en restricted` | poner warn y audit en el mismo nivel y versión que enforce, de modo que la plantilla no conforme se vea al crear la carga | El defecto de una plantilla aparece cuando el pod falla al crearse, lejos de quien lo escribió, y sin anotación de auditoría. | Más avisos en los despliegues; se mitiga corrigiendo las plantillas. | V15 |
| Métricas de admisión vigiladas | `pod_security_errors_total y pod_security_exemptions_total con alerta` | alertar cuando aumenten las exenciones o los errores de evaluación y revisar su causa | Una exención nueva o un error de evaluación pasa sin que nadie lo vea, porque la solicitud exenta no deja otro rastro. | Alertas ruidosas si hay muchas exenciones legítimas; se acota con un umbral por namespace. | V17 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Pod Security Admission | [Parámetros del componente](config.yaml) | [Perfil restringido obligatorio](Validacion.md#v01)<br>[Versión de política fijada](Validacion.md#v02)<br>[Excepciones explícitas](Validacion.md#v03)<br>[Modo enforce activo](Validacion.md#v05)<br>[Cuentas de controladores sin exención](Validacion.md#v11)<br>[Etiquetas de namespace solo por la plataforma](Validacion.md#v12)<br>[Nivel por defecto del controlador](Validacion.md#v16)<br>[Respuesta de rechazo mínima](Validacion.md#v13)<br>[Avisos y auditoría al mismo nivel](Validacion.md#v15)<br>[Contenedor como root](Validacion.md#v06)<br>[Escalada de privilegios](Validacion.md#v07)<br>[Perfil seccomp](Validacion.md#v08)<br>[Capacidades de Linux](Validacion.md#v09)<br>[Volúmenes del host](Validacion.md#v10) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del evento de decisión](Validacion.md#v14)<br>[Métricas de admisión vigiladas](Validacion.md#v17) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado. El script define las verificaciones de las reglas, de parámetro a caso y de coherencia; se prevé que cada copia con un valor relajado, una por regla, haga fallar una regla. |
| [`pruebas/test_admision_simulada.py`](pruebas/test_admision_simulada.py) | Escrito a mano, no generado. Levanta un kube-apiserver simulado en 127.0.0.1 que lee `config.yaml`: implementa en pocas líneas los niveles de Pod Security Standards, los modos enforce, audit y warn, el nivel por defecto, las exenciones, las métricas y el cambio de Restricted en v1.25. Namespaces, pods, usuarios, exenciones, credenciales y tokens son inventados y el reloj es un número de días que la prueba mueve. Comprueba por HTTP el criterio de V01 a V17; cada prueba exige que las variantes defectuosas (nivel relajado, versión latest, exenciones sin responsable o con vencimiento largo, exclusiones del registro quitadas, solo avisos, cuenta de controlador exenta, parche de etiquetas por un equipo, respuesta con detalle, campos de menos, avisos apagados, nivel por defecto privileged, métricas sin vigilar) incumplan el criterio del caso. | Propuesto, sintético, no ejecutado. Es un modelo de comportamiento, no un kube-apiserver ni un kubelet. |

Casos que siguen en parte manuales contra un entorno real (modo «Parcial»): el kube-apiserver real con su configuración de admisión (V01 a V03, V05 a V11, V15 a V17), el RBAC real de los equipos (V12), el canal real de respuesta del pipeline (V13) y el registro de auditoría real (V04 y V14). No se ejecutó nada contra un clúster.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_admision_simulada.py -v   # offline, simulador en 127.0.0.1
```

## Operación y escenarios de fallo

- Aplicación que no cumple: adaptación o excepción acotada, con responsable y vencimiento; no se baja el nivel del namespace.
- Actualización del clúster: la versión de la política está fijada; subirla es un cambio revisado que se prueba antes con warn y audit.
- Pod ya en ejecución con privilegios: la admisión actúa al crear; revisar y migrar los pods existentes. Las actualizaciones de ciertos campos (metadatos salvo seccomp y AppArmor, `activeDeadlineSeconds` y `tolerations`) quedan exentas de la comprobación según la página de Pod Security Admission.
- Despliegue que falla: enforce rechaza el pod, no el Deployment; el aviso de warn y la anotación de audit aparecen al crear la carga.
- Error de evaluación: un error no fatal puede aplicar el último restricted (la página lo dice); alertar sobre `pod_security_errors_total`.
- Namespace nuevo sin etiqueta: recibe el nivel por defecto del controlador; la plantilla de la plataforma lo etiqueta al crearlo.
- Pérdida del registro: sin él no se reconstruye qué se rechazó; la exención es una solicitud ignorada y solo se ve en la métrica.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0, las páginas de Kubernetes con su texto (ver «Qué respalda cada cita y qué falta») y NIST SP 800-190 con el PDF enlazado desde csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en `sources.json`; decisión abierta del usuario, ver las notas); OWASP API Security no aplica, porque el patrón no es una API.
- **Valores:** los 90 días de vencimiento máximo de las exenciones y todos los valores de `config.yaml` son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un clúster; el simulador es un modelo.
- **Dependencia del dominio 07:** la firma y la procedencia de las imágenes, el SBOM y el escaneo son un control separado; Pod Security Admission no mira la imagen. Una imagen comprometida que corra sin privilegios pasa la admisión.
- **Dependencia del dominio 04:** la identidad de los pods y de las cuentas de servicio, y la autenticación del pipeline y de la plataforma ante la API, no se modelan aquí; el patrón solo decide qué se exime y quién cambia las etiquetas.
- **Pod Security Standards no es todo el endurecimiento:** el patrón no parametriza SELinux, AppArmor, sysctls, `hostPort` ni el montaje de `/proc`, controles que la página lista en Baseline; tampoco el aislamiento de runtime (sandbox) ni la comparación con motores de políticas de terceros (Kyverno, OPA Gatekeeper), que la página menciona como alternativas.
- **Eludir la admisión:** las buenas prácticas de RBAC advierten que el subrecurso `nodes/proxy` evita el registro de auditoría y el control de admisión, y que crear PersistentVolumes permite hostPath; quién tiene esos permisos queda fuera del patrón (Kubernetes, RBAC).
- **Exenciones por RuntimeClass:** la página las permite como tercera dimensión de exención; el simulador solo modela usuarios y namespaces.
- **Respuesta al origen:** «Respuesta de rechazo mínima» es una hipótesis: la API de Kubernetes devuelve por sí misma el motivo del rechazo y no se leyó cuánto detalle trae.
- **Parámetros compartidos con otros patrones:** el registro del evento y la exclusión de credenciales se parecen a «Auditoría de la API» y «Datos excluidos de la auditoría» de Kubernetes (NetworkPolicy default-deny y RBAC por namespace); quién cambia las etiquetas de namespace es la misma amenaza que «Etiquetas de namespace en las reglas» y «Quién modifica NetworkPolicy y RBAC» de ese patrón, con otra consecuencia aquí (el nivel de admisión, no una regla de red); y las excepciones y el registro de decisiones pueden coincidir con el patrón de Policy as Code, que no se leyó en esta ola (los motores de políticas de terceros son su tema). Aquí cada parámetro tiene su amenaza, su flujo y su caso; no se repite el texto.
- **OSA:** SP-041 (Secure Application Baseline for Developers; la tarjeta está deprecada y reemplazada por SP-028, y se cita solo como contraste de la amenaza de escape de contenedores), SP-011 (Cloud Computing Pattern) y SP-028 (Secure DevOps Pipeline) se leyeron; las correspondencias son parciales.
- **`Baseline.md` y `contrato.json`:** son el material original; `contrato.json` numera sus flujos y pruebas con otro criterio que `arquitectura.json` y `casos.json`. No se alinearon para no romper sus enlaces e IDs.
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Etiquetar un namespace piloto con warn y audit en restricted y corregir lo que avisa.
2. Activar enforce en ese namespace y fijar la versión de la política.
3. Configurar el nivel por defecto del controlador en restricted y enumerar las exenciones con responsable y vencimiento; no exentar cuentas de controladores.
4. Crear cada namespace nuevo con la plantilla de etiquetas y reservar a la plataforma los cambios de etiquetas y de exenciones.
5. Definir la respuesta al pipeline y los siete campos del evento, sin credenciales ni tokens.
6. Alertar sobre las métricas de errores y de exenciones.
7. Extender namespace por namespace.
8. Ejecutar los casos de `Validacion.md` en un clúster de laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [Kubernetes · Pod Security Standards](https://kubernetes.io/docs/concepts/security/pod-security-standards/): los niveles privileged, baseline y restricted y sus controles, el cambio de Restricted en v1.25 y las alternativas. Leída completa el 2026-12-23.
- [Kubernetes · Pod Security Admission](https://kubernetes.io/docs/concepts/security/pod-security-admission/): etiquetas de namespace, modos enforce, audit y warn, recursos de carga, exenciones y métricas. Leída completa el 2026-12-23.
- [Kubernetes · configurar el controlador de admisión](https://kubernetes.io/docs/tasks/configure-pod-container/enforce-standards-admission-controller/): valores por defecto y exenciones. Leída completa el 2026-12-23.
- [Kubernetes · buenas prácticas de RBAC](https://kubernetes.io/docs/concepts/security/rbac-good-practices/): patch de Namespace, Baseline o Restricted para quien crea pods, `nodes/proxy` y PersistentVolumes. Leída con búsqueda selectiva el 2026-12-23.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-6, AC-6(1), CM-2, CM-3, CM-5, CM-6, CM-7, AU-3, AU-12 y SI-11. Texto y guía contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-190](https://csrc.nist.gov/pubs/sp/800/190/final): Application Container Security Guide. La página de csrc.nist.gov se leyó (resumen); el texto se leyó en el PDF que enlaza, alojado en nvlpubs.nist.gov (secciones 3.4.3, 3.4.5, 3.5.5, 4.1.2, 4.3.1, 4.4.3 y 4.4.5). Los demás capítulos no se leyeron.
- [OSA SP-041 Secure Application Baseline for Developers](../../../../osa/patterns/sp-041.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-041/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)), [OSA SP-011 Cloud Computing Pattern](../../../../osa/patterns/sp-011.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-011/)) y [OSA SP-028 Secure DevOps Pipeline](../../../../osa/patterns/sp-028.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-028/)): las tarjetas listan amenazas con sus controles NIST, sin cláusulas. Correspondencia: T-41-007 (escape de contenedores y movimiento lateral por privilegios excesivos; CM-07, SC-07, SI-07) con «Perfil restringido obligatorio» (V01 y V06 a V10); T-41-002 (deriva de configuración; CM-02, CM-06, CM-03) con «Versión de política fijada» (V02) y «Excepciones explícitas» (V03); T-41-009 (registro insuficiente; AU-02, AU-03, AU-06, AU-12) con «Campos del evento de decisión» (V14) y «Datos excluidos del registro» (V04); T-CC-001 (configuración errónea de recursos en la nube; CM-02, CM-04, CA-07, CM-03) con «Nivel por defecto del controlador» (V16) y «Modo enforce activo» (V05). Sin correspondencia con V11, V12, V13, V15 y V17. T-CC-005 y T-DSO-008 (cadena de suministro de imágenes) no se modelan: son del dominio 07.
- Los demás valores (los 90 días de vencimiento y el contenido de la respuesta al origen) son criterio de ingeniería sin cláusula citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a las páginas de Kubernetes y a los controles de NIST citados en este apartado se leyeron el 2026-12-23. Current/Target/GAP corporativos no establecidos.
