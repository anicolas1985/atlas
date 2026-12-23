# Plano de administración segregado

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. La administración de la virtualización ocurre en una red separada, con una cuenta nominal, un segundo factor reciente y permisos mínimos por rol y por objeto, y los invitados no acceden al plano de gestión.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-23, controles NIST SP 800-53 contrastados con el catálogo OSCAL 5.2.0, NIST SP 800-125 y 800-125A Rev. 1 contrastadas con el PDF que enlazan las páginas de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en `sources.json`) y tarjetas OSA SP-002 y SP-011 leídas por un agente (ola 4, tanda 2); sin revisión humana ni revisión independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Red de gestión separada, firewall de zona, control de acceso por rol, doble aprobación en cambios sensibles y aislamiento de los invitados |
| Cobertura de la ola 4 | Además del alcance original: orígenes permitidos en el firewall, canal cifrado, cuentas individuales, MFA y su vigencia, fallo cerrado, permisos por objeto, administración solo por la consola central, servicios de intercambio entre invitado y anfitrión, aprobador distinto del solicitante, campos del evento de decisión y respuesta mínima |
| Fuera de alcance | Seguridad de las máquinas virtuales invitadas, parcheo y endurecimiento del hipervisor, gestión de imágenes y migración en vivo de VM, y la operación de la red de administración (dominio 06), de los administradores privilegiados (dominio 04) y del respaldo de la gestión (dominio 13) |

## Aplicabilidad

**Úsalo cuando:** la consola del hipervisor es accesible desde redes generales o desde las propias máquinas virtuales.

**No lo uses (o adáptalo) cuando:** no hay infraestructura de virtualización propia.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un servidor web comprometido, ubicado en una máquina virtual, puede alcanzar la consola de administración porque está en la misma red. Con una credencial débil, el atacante toma el hipervisor y todas las máquinas del clúster.

**La idea.** La administración usa una red de gestión separada, protegida por un firewall que admite solo el host de salto. El administrador entra con una cuenta nominal y un segundo factor reciente, y si el control falla, se deniega. La consola evalúa permisos por rol y por objeto; los cambios sensibles exigen la aprobación de otra persona. Las máquinas invitadas no tienen ruta ni canal de intercambio hacia la gestión, y cada decisión deja un evento sin credenciales.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El administrador entra por el host de salto**

Solo desde la red de administración y con MFA.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ADM["Administrador de virtualización<br/>&nbsp;"]
  A["👤 Administrador de virtualización<br/>opera la virtualización"]
  BAS["🏰 Host de salto"]
 end
 subgraph GES["Plano de gestión (red separada)<br/>&nbsp;"]
  MFA["🔑 MFA y roles"]
 end
 A -->|"F05 · conexión de administración 🔒"| BAS
 BAS -.->|"F06 · autenticar con MFA 🔒"| MFA
 style ADM fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style GES fill:#f0fdfa,stroke:#0d9488,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Administrador de virtualización → Host de salto | Acceso administrativo por canal cifrado | identity_ref, destination, source_id | 🔒 confidencial | Solo desde la red de gestión, por un canal cifrado y con una cuenta individual. |
| F06 | Host de salto → MFA y roles | Autenticación fuerte | identity_ref, factor_ref, authenticated_at | 🔒 identidad | Sesión con MFA reciente; si el MFA no responde, el acceso se deniega. |

**2. La consola decide por rol**

El firewall de gestión admite solo el origen autorizado; la consola decide por rol y un cambio sensible lo aprueba otra persona.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ADM["Administrador de virtualización<br/>&nbsp;"]
  BAS["🏰 Host de salto"]
  APR["👤 Segundo aprobador<br/>aprueba los cambios sensibles"]
 end
 subgraph GES["Plano de gestión (red separada)<br/>&nbsp;"]
  B["🛡️ Consola y firewall de gestión<br/>zona, RBAC, doble aprobación"]
 end
 BAS -->|"F01 · sesión de consola"| B
 B -->|"F03 · resultado"| BAS
 APR -.->|"F08 · aprobar un cambio sensible 🔒"| B
 style ADM fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style GES fill:#f0fdfa,stroke:#0d9488,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Host de salto → Consola y firewall de gestión | Consola HTTPS desde la red de gestión | subject_ref, operation, object_ref, source_zone, source_id | 🔒 interno | El firewall valida la zona; la consola autentica y evalúa permisos por rol; los cambios sensibles exigen aprobación. |
| F03 | Consola y firewall de gestión → Host de salto | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F08 | Segundo aprobador → Consola y firewall de gestión | Aprobación en la consola, con la misma ruta de acceso y de MFA que cualquier sesión | approval_id, approver_ref, change_ref | 🔒 identidad | La consola exige un aprobador distinto del solicitante, con su propia sesión, y registra a ambos. |

**3. Se opera el hipervisor**

La gestión del hipervisor no es alcanzable desde la red de las VM ni de usuarios.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph GES["Plano de gestión (red separada)<br/>&nbsp;"]
  B["🛡️ Consola y firewall de gestión<br/>zona, RBAC, doble aprobación"]
 end
 subgraph HIP["Hipervisor y VM<br/>&nbsp;"]
  C[("⚙️ Hipervisor y VM<br/>acción verificada y registrada")]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · operación en el hipervisor 🔒"| C
 B -.->|"F04 · decisión y correlación"| L
 style GES fill:#f0fdfa,stroke:#0d9488,stroke-width:1.5px,color:#1f2937
 style HIP fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Consola y firewall de gestión → Hipervisor y VM | API del hipervisor | vm_ref, operation, session_ref, approver_ref | 🔒 confidencial | El hipervisor verifica privilegios y registra la acción; los invitados no acceden a la gestión. |
| F04 | Consola y firewall de gestión → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, subject_ref, decision, reason_code, policy_version, operation, object_ref, approver_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🧪 Aislado / recuperación · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F08 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Administrador de virtualización<br/>opera la virtualización
 participant n_BAS as 🏰 Host de salto
 participant n_APR as 👤 Segundo aprobador<br/>aprueba los cambios sensibles
 participant n_B as 🛡️ Consola y firewall de gestión<br/>zona, RBAC, doble aprobación
 participant n_MFA as 🔑 MFA y roles
 participant n_C as ⚙️ Hipervisor y VM<br/>acción verificada y registrada
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_MFA: 1. El administrador entra por el host de salto
 n_A->>n_BAS: F05 · conexión de administración 🔒
 n_BAS-->>n_MFA: F06 · autenticar con MFA 🔒
 end
 rect rgb(236,253,245)
 Note over n_BAS,n_B: 2. La consola decide por rol
 n_BAS->>n_B: F01 · sesión de consola
 n_B->>n_BAS: F03 · resultado
 n_APR-->>n_B: F08 · aprobar un cambio sensible 🔒
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se opera el hipervisor
 n_B->>n_C: F02 · operación en el hipervisor 🔒
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una petición

Un administrador abre una sesión desde su puesto hacia el host de salto con una cuenta nominal y por un canal cifrado (F05). El host de salto lo autentica con un segundo factor no más viejo que el máximo; si el servicio de MFA no responde, el acceso se deniega (F06). Desde el host de salto, la sesión llega a la consola solo si el firewall de gestión la ve entrar por la red de gestión y desde un origen autorizado, y si el firewall puede cargar su política; la consola evalúa el rol y la denegación por objeto (F01). La consola es la única vía hacia el hipervisor: una cuenta local no la reemplaza y una VM invitada no tiene ruta ni servicio de intercambio hacia la gestión (F02). Un cambio global o destructivo no se ejecuta hasta que otra persona, con su propia sesión, lo aprueba (F08). El rechazo vuelve al origen solo con el identificador de correlación, la decisión y un código de motivo (F03); el registro guarda el detalle con nueve campos y sin credenciales ni tokens (F04).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Separar la red"]
  direction TB
  sp1[" "]:::sep
  c1_1["Red de gestión separada"]:::ctl
  c1_2["Orígenes permitidos hacia la gestión"]:::ctl
  c1_3["Canal de administración cifrado"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3
 end
 subgraph S2["2 · Autenticar al administrador"]
  direction TB
  sp2[" "]:::sep
  c2_1["Cuentas administrativas individuales"]:::ctl
  c2_2["Autenticación multifactor en el acceso administrativo"]:::ctl
  c2_3["Vigencia de la autenticación multifactor"]:::ctl
  c2_4["Fallo cerrado del control de gestión"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3 ~~~ c2_4
 end
 subgraph S3["3 · Limitar al administrador"]
  direction TB
  sp3[" "]:::sep
  c3_1["Permisos mínimos por rol"]:::ctl
  c3_2["Permisos por objeto con denegación explícita"]:::ctl
  c3_3["Administración solo por la consola central"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
 end
 subgraph S4["4 · Aislar los invitados"]
  direction TB
  sp4[" "]:::sep
  c4_1["Gestión directa desde invitados denegada"]:::ctl
  c4_2["Servicios de intercambio entre invitado y anfitrión deshabilitados"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 subgraph S5["5 · Revisar y registrar lo sensible"]
  direction TB
  sp5[" "]:::sep
  c5_1["Doble aprobación en cambios sensibles"]:::ctl
  c5_2["Aprobador distinto del solicitante"]:::ctl
  c5_3["Campos del evento de decisión"]:::ctl
  c5_4["Datos excluidos del registro"]:::ctl
  c5_5["Respuesta mínima al origen"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v16" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c2_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c5_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c5_5 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v17" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Acceso a la consola desde una red general o desde una VM"]:::amen
  g1_2["Un administrador con permisos de más"]:::amen
  g1_3["Una VM invitada llega al plano de gestión"]:::amen
  g1_4["No se sabe quién hizo un cambio sensible"]:::amen
  g1_5["Un cambio global o destructivo lo ejecuta una sola persona"]:::amen
  g1_6["Un equipo de la red de gestión distinto del host de salto llega a la consola"]:::amen
  g1_7["La sesión de administración viaja sin cifrar"]:::amen
  g1_8["Una credencial robada abre una sesión sin segundo factor"]:::amen
  g1_9["El MFA o el firewall fallan y el acceso se concede"]:::amen
  g1_10["Un administrador opera una VM sensible por heredar el permiso del grupo"]:::amen
  g1_11["Una cuenta local del hipervisor salta la consola"]:::amen
  g1_12["Un invitado usa el portapapeles o los archivos compartidos para llegar al anfitrión"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-125 y 800-125A con el texto del PDF)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SC-7"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SC-7(5)"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AC-17"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AC-17(2)"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AC-17(3)"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · AC-2"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · IA-2"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · IA-2(1)"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · AC-12"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · SC-24"]:::fund
  g2_14["NIST SP 800-53 Rev.5 · SC-39"]:::fund
  g2_15["NIST SP 800-53 Rev.5 · CM-7"]:::fund
  g2_16["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_17["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_18["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_19["NIST SP 800-125 · Guía de seguridad para tecnologías de virtualización completa"]:::fund
  g2_20["NIST SP 800-125A Rev. 1 · Recomendaciones para plataformas de hipervisor"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14 ~~~ g2_15 ~~~ g2_16 ~~~ g2_17 ~~~ g2_18 ~~~ g2_19 ~~~ g2_20
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v15" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_15 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_16 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_17 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_18 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_19 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_20 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Separar la red** — _¿Desde dónde y por qué canal se administra?_<br>Si falla: consola expuesta o sesión legible.
- **2 · Autenticar al administrador** — _¿Quién es y qué pasa si el control falla?_<br>Si falla: credencial robada, cuenta compartida o acceso abierto por una falla.
- **3 · Limitar al administrador** — _¿Qué puede hacer y por qué vía?_<br>Si falla: poder excesivo o vía que salta los controles.
- **4 · Aislar los invitados** — _¿Pueden llegar a la gestión?_<br>Si falla: escape a la gestión.
- **5 · Revisar y registrar lo sensible** — _¿Lo aprobó otra persona y quedó evidencia?_<br>Si falla: cambios unilaterales o sin rastro.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Separar la red | Red de gestión separada | [Validacion.md#v01](Validacion.md#v01) |
|  | Orígenes permitidos hacia la gestión | [Validacion.md#v06](Validacion.md#v06) |
|  | Canal de administración cifrado | [Validacion.md#v07](Validacion.md#v07) |
| 2 · Autenticar al administrador | Cuentas administrativas individuales | [Validacion.md#v16](Validacion.md#v16) |
|  | Autenticación multifactor en el acceso administrativo | [Validacion.md#v08](Validacion.md#v08) |
|  | Vigencia de la autenticación multifactor | [Validacion.md#v09](Validacion.md#v09) |
|  | Fallo cerrado del control de gestión | [Validacion.md#v10](Validacion.md#v10) |
| 3 · Limitar al administrador | Permisos mínimos por rol | [Validacion.md#v02](Validacion.md#v02) |
|  | Permisos por objeto con denegación explícita | [Validacion.md#v11](Validacion.md#v11) |
|  | Administración solo por la consola central | [Validacion.md#v13](Validacion.md#v13) |
| 4 · Aislar los invitados | Gestión directa desde invitados denegada | [Validacion.md#v03](Validacion.md#v03) |
|  | Servicios de intercambio entre invitado y anfitrión deshabilitados | [Validacion.md#v14](Validacion.md#v14) |
| 5 · Revisar y registrar lo sensible | Doble aprobación en cambios sensibles | [Validacion.md#v04](Validacion.md#v04) |
|  | Aprobador distinto del solicitante | [Validacion.md#v12](Validacion.md#v12) |
|  | Campos del evento de decisión | [Validacion.md#v15](Validacion.md#v15) |
|  | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |
|  | Respuesta mínima al origen | [Validacion.md#v17](Validacion.md#v17) |

**Riesgos cubiertos:** [Acceso a la consola desde una red general o desde una VM](Validacion.md#v01) · [Un administrador con permisos de más](Validacion.md#v02) · [Una VM invitada llega al plano de gestión](Validacion.md#v03) · [No se sabe quién hizo un cambio sensible](Validacion.md#v15) · [Un cambio global o destructivo lo ejecuta una sola persona](Validacion.md#v04) · [Un equipo de la red de gestión distinto del host de salto llega a la consola](Validacion.md#v06) · [La sesión de administración viaja sin cifrar](Validacion.md#v07) · [Una credencial robada abre una sesión sin segundo factor](Validacion.md#v08) · [El MFA o el firewall fallan y el acceso se concede](Validacion.md#v10) · [Un administrador opera una VM sensible por heredar el permiso del grupo](Validacion.md#v11) · [Una cuenta local del hipervisor salta la consola](Validacion.md#v13) · [Un invitado usa el portapapeles o los archivos compartidos para llegar al anfitrión](Validacion.md#v14)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-125 y 800-125A con el texto del PDF):** [NIST SP 800-53 Rev.5 · SC-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-7(5)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-17](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-17(2)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-17(3)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-2(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-24](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-39](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-125 · Guía de seguridad para tecnologías de virtualización completa](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-125A Rev. 1 · Recomendaciones para plataformas de hipervisor](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | I · Divulgación de información | La sesión de administración viaja sin cifrar y un tercero en la red lee credenciales o comandos | Canal de administración cifrado de extremo a extremo | Canal de administración cifrado | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F05 | R · Repudio | Varias personas comparten una cuenta administrativa y no se sabe quién hizo cada acción | Una cuenta nominal por administrador | Cuentas administrativas individuales | [V16](Validacion.md#v16) | escrito en parte, no ejecutado |
| F06 | S · Suplantación | Una credencial robada o adivinada abre una sesión administrativa sin segundo factor | MFA obligatorio en el acceso administrativo | Autenticación multifactor en el acceso administrativo | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F06 | S · Suplantación | Una autenticación antigua se reutiliza para abrir o mantener una sesión | El segundo factor vale un plazo corto | Vigencia de la autenticación multifactor | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F06 | E · Elevación de privilegios | El servicio de MFA no responde y el acceso se concede sin segundo factor | Fallo cerrado: sin MFA no hay acceso | Fallo cerrado del control de gestión | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Acceso a la consola desde una red general o desde una VM | Red de gestión separada | Red de gestión separada | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Un administrador con permisos de más | Permisos mínimos por rol | Permisos mínimos por rol | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Un equipo de la red de gestión distinto del host de salto llega a la consola | El firewall admite solo el origen autorizado y deniega el resto | Orígenes permitidos hacia la gestión | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Un administrador del hipervisor opera una VM sensible por heredar el permiso del grupo | Permisos por objeto con denegación explícita | Permisos por objeto con denegación explícita | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | El firewall de gestión no carga su política y deja pasar el tráfico | Fallo cerrado: sin política cargada se deniega | Fallo cerrado del control de gestión | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Una VM invitada llega al plano de gestión | Sin gestión directa desde los invitados | Gestión directa desde invitados denegada | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Una cuenta local del hipervisor opera sin pasar por la consola y salta el rol, la aprobación y el registro | Operación solo por la consola central | Administración solo por la consola central | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Un invitado comprometido usa el portapapeles o el intercambio de archivos para llegar al anfitrión | Servicios de intercambio entre invitado y anfitrión deshabilitados | Servicios de intercambio entre invitado y anfitrión deshabilitados | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F02 | R · Repudio | No se sabe quién hizo un cambio sensible | Evento por acción con sujeto, operación, objeto y aprobador | Campos del evento de decisión | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al origen | [V17](Validacion.md#v17) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Campos del evento de decisión | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F08 | E · Elevación de privilegios | Quien pide un cambio sensible lo aprueba con su propia sesión | El aprobador debe ser una persona distinta del solicitante | Aprobador distinto del solicitante | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F08 | E · Elevación de privilegios | Un cambio global o destructivo lo ejecuta una sola persona | Segunda aprobación antes de ejecutar | Doble aprobación en cambios sensibles | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) por flujo.** Los siete flujos llevan análisis STRIDE. F05 y F06 tocan la identidad del administrador y F05 cruza desde un puesto no confiable; F01 cruza del host de salto al plano de gestión y es administrativo; F02 es administrativo, cruza hacia el hipervisor y lleva la operación (confidencial); F03 devuelve la respuesta a un origen no confiable; F04 cruza hacia la observabilidad y puede arrastrar credenciales; F08 es un cambio administrativo que depende de la identidad del aprobador. Ningún flujo queda sin análisis.

**Clasificación de F05 y F06.** F05 lleva la sesión de administración, que puede incluir credenciales y comandos, y se clasifica «confidencial»; F06 lleva la referencia del factor de autenticación y se clasifica «identidad» y confidencial, igual que los flujos con credenciales o secretos de los demás patrones del dominio. Los campos del contrato son solo referencias (`identity_ref`, `factor_ref`); la clasificación sigue lo que el flujo puede transportar en la sesión real.

**Clasificación de F08.** F08 lleva la identidad del aprobador y la aprobación de un cambio sensible, igual que los flujos de aprobación de Cloud Landing Zones (F07), Policy as Code (F07), Servicios Gestionados (F08) e Infrastructure as Code (F10). Se clasifica «identidad» y confidencial en los cinco patrones; antes figuraba «interno» y sin marca, y se unificó en la revisión global v1.

**Filas que comparten parámetro y filas reasignadas.** F05 y F06 no tenían análisis ni razón declarada; ahora llevan filas (V07, V16 y V08 a V10). La fila de F04 «No se puede demostrar qué decisión se tomó y por qué» citaba «Datos excluidos del registro» (V05) y ahora la sostiene «Campos del evento de decisión» (V15); la de F03 citaba V05 y ahora la sostiene «Respuesta mínima al origen» (V17); la de F02 «No se sabe quién hizo un cambio sensible» citaba «Doble aprobación en cambios sensibles» (V04) y ahora la sostiene V15, porque registrar y aprobar son controles distintos. V04 pasó a F08 (junto con V12) y V05 respalda solo el contenido del registro. V10 aparece en F06 (servicio de MFA) y en F01 (política del firewall) porque es el mismo principio de fallo cerrado en dos componentes. Se agregó el flujo F08 y el nodo APR (segundo aprobador); V06 a V17 son casos nuevos. Los IDs de flujos F01 a F06, de nodos, de vistas y de V01 a V05 se conservaron.

### Flujos sin análisis STRIDE

Ninguno. F05 y F06 estaban sin análisis en la versión anterior y ahora lo tienen; el criterio por flujo está arriba.



## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Administrador de virtualización → Host de salto | Acceso administrativo por canal cifrado | identity_ref, destination, source_id | 🔒 confidencial | Solo desde la red de gestión, por un canal cifrado y con una cuenta individual. |
| F06 | Host de salto → MFA y roles | Autenticación fuerte | identity_ref, factor_ref, authenticated_at | 🔒 identidad | Sesión con MFA reciente; si el MFA no responde, el acceso se deniega. |
| F01 | Host de salto → Consola y firewall de gestión | Consola HTTPS desde la red de gestión | subject_ref, operation, object_ref, source_zone, source_id | 🔒 interno | El firewall valida la zona; la consola autentica y evalúa permisos por rol; los cambios sensibles exigen aprobación. |
| F02 | Consola y firewall de gestión → Hipervisor y VM | API del hipervisor | vm_ref, operation, session_ref, approver_ref | 🔒 confidencial | El hipervisor verifica privilegios y registra la acción; los invitados no acceden a la gestión. |
| F03 | Consola y firewall de gestión → Host de salto | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Consola y firewall de gestión → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, subject_ref, decision, reason_code, policy_version, operation, object_ref, approver_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F08 | Segundo aprobador → Consola y firewall de gestión | Aprobación en la consola, con la misma ruta de acceso y de MFA que cualquier sesión | approval_id, approver_ref, change_ref | 🔒 identidad | La consola exige un aprobador distinto del solicitante, con su propia sesión, y registra a ambos. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"subject_ref": "<rol-redacted>", "operation": "snapshot", "object_ref": "vm-01", "source_zone": "gestion", "source_id": "jump-host", "approver_ref": "<otro-rol-redacted>"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Red de gestión separada | `separada` | Consola y firewall de gestión | [NIST SP 800-125](https://csrc.nist.gov/pubs/sp/800/125/final) · Una opción es una red de gestión dedicada, separada de todas las demás redes y accesible solo para administradores autorizados; si la administración remota está habilitada, el acceso a todas las interfaces remotas debería restringirse con un firewall (sección 4.1). Cobertura parcial: lo presenta como una opción («one option»), no como obligación (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-125A Rev. 1](https://csrc.nist.gov/pubs/sp/800/125/a/r1/final) · La protección de las funciones de administración del hipervisor debería asegurarse con una NIC física dedicada o, si no es viable, con un segmento de red virtual dedicado y controles de tráfico con un firewall (HY-SR-20, sección 7.2). Cobertura parcial: el patrón ubica la consola, no solo la interfaz del hipervisor, en esa red (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7: monitorear y controlar las comunicaciones en las interfaces gestionadas del sistema y conectarse a redes externas solo por interfaces gestionadas con dispositivos de protección de frontera. Cobertura parcial: no menciona redes de gestión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-17: establecer restricciones de uso y requisitos de conexión para cada tipo de acceso remoto y autorizarlo antes de permitir la conexión. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Orígenes permitidos hacia la gestión | `solo el host de salto` | Consola y firewall de gestión | [NIST SP 800-125A Rev. 1](https://csrc.nist.gov/pubs/sp/800/125/a/r1/final) · El firewall debería aplicar controles de tráfico que designen las subredes desde las que se permite el tráfico entrante a la interfaz de gestión (HY-SR-20, sección 7.2). Cobertura parcial: habla de subredes, no de un host de salto único (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-125](https://csrc.nist.gov/pubs/sp/800/125/final) · Si la administración remota está habilitada, el acceso a todas las interfaces remotas debería restringirse con un firewall (sección 4.1). (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7(5): denegar el tráfico de red por defecto y permitirlo por excepción. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-17(3): enrutar los accesos remotos por puntos de control de acceso de red autorizados y gestionados. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Canal de administración cifrado | `cifrado obligatorio` | Host de salto | [NIST SP 800-125](https://csrc.nist.gov/pubs/sp/800/125/final) · Las comunicaciones de gestión que viajan por redes no confiables deben cifrarse con métodos aprobados por FIPS, con la propia solución o con una VPN; para la administración remota debería protegerse la confidencialidad de las comunicaciones (resumen ejecutivo y sección 4.1). Cobertura parcial: la fuente exige el cifrado en redes no confiables; aplicarlo también dentro de la red de gestión es criterio del patrón (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-125A Rev. 1](https://csrc.nist.gov/pubs/sp/800/125/a/r1/final) · Comunicarse con el hipervisor por un protocolo seguro como TLS o SSH es una práctica genérica de administración que el documento no desarrolla (sección 7). Cobertura parcial: no da requisitos de versión ni de cifrados (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-17(2): implementar mecanismos criptográficos que protejan la confidencialidad y la integridad de las sesiones de acceso remoto. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Cuentas administrativas individuales | `una cuenta por persona` | Host de salto | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-2: identificar y autenticar de forma única a los usuarios de la organización y asociar esa identidad con los procesos que actúan en su nombre. Cobertura parcial: no habla de cuentas administrativas de hipervisores (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-2: definir y documentar los tipos de cuentas permitidos y los expresamente prohibidos; y, si hay cuentas compartidas o de grupo, cambiar sus autenticadores cuando salen personas del grupo. Cobertura parcial: la norma admite cuentas compartidas si se gestionan; prohibirlas en este patrón es criterio (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V16 |
| Autenticación multifactor en el acceso administrativo | `requerida` | MFA y roles | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-2(1): implementar autenticación multifactor para el acceso a cuentas privilegiadas. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-125](https://csrc.nist.gov/pubs/sp/800/125/final) · La mayoría del software de hipervisor solo usa contraseñas, lo que puede ser débil para algunas políticas y puede requerir controles compensatorios, como un sistema de autenticación separado para el host donde está la gestión; algunos hipervisores ofrecen autenticación con token de hardware (sección 4.1). Cobertura parcial: describe el estado de 2011 y no usa el término multifactor (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Vigencia de la autenticación multifactor | `15 minutos` | MFA y roles | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-12: terminar automáticamente una sesión de usuario tras una condición o un plazo que define la organización. Cobertura parcial: no fija el plazo ni habla de la antigüedad del segundo factor; los 15 minutos son hipótesis de laboratorio (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-2(1): implementar autenticación multifactor para el acceso a cuentas privilegiadas. Cobertura parcial: no dice cuánto tiempo vale una autenticación (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Fallo cerrado del control de gestión | `denegar ante fallo` | Consola y firewall de gestión | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-24: ante los fallos que la organización indica en los componentes que indica, fallar a un estado conocido definido y conservar la información de estado. Cobertura parcial: no dice cuál estado conocido; denegar el acceso es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7(5): denegar el tráfico de red por defecto y permitirlo por excepción. Cobertura parcial: habla de reglas, no de la falla de la propia política (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Permisos mínimos por rol | `mínimo privilegio` | Consola y firewall de gestión | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el principio de mínimo privilegio, permitiendo solo los accesos autorizados necesarios para las tareas asignadas. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-2: especificar los usuarios autorizados, la pertenencia a grupos y roles y los privilegios de cada cuenta. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-125](https://csrc.nist.gov/pubs/sp/800/125/final) · El acceso al sistema de gestión de la virtualización debería restringirse a administradores autorizados; algunos sistemas permiten niveles distintos, como acceso de solo lectura, control de ciertos invitados o control total (sección 4.1). (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Permisos por objeto con denegación explícita | `granulares, con denegación` | Consola y firewall de gestión | [NIST SP 800-125A Rev. 1](https://csrc.nist.gov/pubs/sp/800/125/a/r1/final) · El control de acceso para la administración de VM debería ser granular, tanto en la asignación de permisos como en el objeto (una VM o una agrupación lógica), y debería permitir denegar el permiso sobre objetos concretos de un grupo, por ejemplo VM con cargas de cierta sensibilidad, aunque se tenga permiso sobre el grupo (HY-SR-18, sección 6.5). Cobertura parcial: describe la capacidad que debe tener la solución; que el patrón la active y la pruebe es criterio (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos del sistema. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
| Administración solo por la consola central | `solo consola central` | Consola y firewall de gestión | [NIST SP 800-125A Rev. 1](https://csrc.nist.gov/pubs/sp/800/125/a/r1/final) · La administración de todos los hipervisores de la empresa debería hacerse de forma central con un sistema de gestión de virtualización empresarial, y las configuraciones de referencia deben gestionarse y aplicarse a través de él (HY-SR-19, sección 7.1). Cobertura parcial: la fuente da la razón de la uniformidad de la configuración; no prohíbe las cuentas locales, que el patrón limita por criterio (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-125](https://csrc.nist.gov/pubs/sp/800/125/final) · Es importante proteger cada interfaz de gestión del hipervisor, local o remota (sección 4.1). Cobertura parcial: pide proteger cada interfaz, no cerrarlas (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-17(3): enrutar los accesos remotos por puntos de control de acceso de red autorizados y gestionados. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V13 |
| Gestión directa desde invitados denegada | `denegar` | Hipervisor y VM | [NIST SP 800-125](https://csrc.nist.gov/pubs/sp/800/125/final) · Si un atacante escapa de un SO invitado y llega al hipervisor, podría comprometerlo y controlar todos sus invitados; el hipervisor es un único punto de falla de seguridad para todos ellos (sección 3.1). Cobertura parcial: describe la amenaza; la regla «sin ruta al plano de gestión» es criterio del patrón (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7: monitorear y controlar las comunicaciones en las interfaces gestionadas del sistema. Cobertura parcial: no habla de invitados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-39: mantener un dominio de ejecución separado para cada proceso en ejecución. Cobertura parcial: habla de procesos, no de VM (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Servicios de intercambio entre invitado y anfitrión deshabilitados | `deshabilitados` | Hipervisor y VM | [NIST SP 800-125](https://csrc.nist.gov/pubs/sp/800/125/final) · Deberían deshabilitarse los servicios del hipervisor, como compartir portapapeles o archivos entre el SO invitado y el SO anfitrión, salvo que se necesiten; cada uno puede ser un vector de ataque (sección 4.1). Las herramientas de invitado pueden servir de vector y el hipervisor de tipo bare metal no las ofrece (sección 3.1). (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-7: configurar el sistema para que provea solo las capacidades esenciales y prohibir o restringir las funciones, puertos, protocolos y servicios que se indican. Cobertura parcial: no habla de hipervisores (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V14 |
| Doble aprobación en cambios sensibles | `requerida` | Consola y firewall de gestión | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: identificar y documentar las tareas que requieren separación de deberes y definir autorizaciones de acceso que la apoyen. Cobertura parcial: no exige una segunda aprobación; qué cambios son sensibles y cuántas aprobaciones se piden son criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Aprobador distinto del solicitante | `obligatorio` | Consola y firewall de gestión | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: identificar y documentar las tareas que requieren separación de deberes y definir autorizaciones de acceso que la apoyen. Cobertura parcial: no dice que quien pide no pueda aprobar; es la forma habitual de aplicarla (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
| Campos del evento de decisión | `9 campos, con operación, objeto y aprobador` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: que los registros establezcan qué tipo de evento ocurrió, cuándo, dónde, su origen, su resultado y la identidad de las personas, sujetos u objetos asociados. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría con el contenido definido en AU-3 para los eventos que se auditan. Cobertura parcial: qué decisiones auditar es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-125](https://csrc.nist.gov/pubs/sp/800/125/final) · Se debería vigilar el hipervisor ante señales de compromiso, entre otras formas analizando sus registros de forma continua (sección 4.1). Cobertura parcial: no dice qué campos llevan los registros (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V15 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: que los registros establezcan qué tipo de evento ocurrió, cuándo, dónde, su origen, su resultado y la identidad asociada. Cobertura parcial: dice qué debe contener un registro, no qué excluir (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Respuesta mínima al origen | `correlation_id, decisión y reason_code` | Consola y firewall de gestión | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error que den la información necesaria para corregir sin revelar información explotable, y revelarlos solo a quien se defina. Cobertura parcial: no habla de consolas de gestión ni dice cuánto detalle devuelven los productos de virtualización (no se leyó); el canal de respuesta mínimo es decisión de diseño (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V17 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; no se leyó la página de csrc.nist.gov de SP 800-53. NIST SP 800-125 (enero de 2011) y SP 800-125A Rev. 1 (junio de 2018): la página de csrc.nist.gov de cada una solo trae el resumen y la ficha; el texto completo se leyó en el PDF que esa página enlaza, alojado en nvlpubs.nist.gov. Ese host no figura en `sources.json` (registra el prefijo `https://csrc.nist.gov/`), así que cada cláusula de esas dos publicaciones dice dónde se leyó y los enlaces apuntan a csrc.nist.gov. De SP 800-125 se leyeron el resumen ejecutivo y las secciones 3.1 y 4.1; de SP 800-125A Rev. 1, las secciones 2.2.5, 6.5, 7.1 y 7.2 (HY-SR-18 a HY-SR-20). Donde la fuente dice «should» o «must», la cláusula lo conserva.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Red de gestión separada | SP 800-125 presenta la red de gestión dedicada como una opción y pide un firewall en las interfaces remotas; HY-SR-20 pide una NIC dedicada o un segmento virtual con firewall. SC-7 y AC-17 solo en parte (no hablan de redes de gestión) |
| Orígenes permitidos hacia la gestión | HY-SR-20 (subredes permitidas), SP 800-125 (firewall), SC-7(5) y AC-17(3). La fuente habla de subredes; limitar a un solo host de salto es criterio del patrón |
| Canal de administración cifrado | **Parcial.** SP 800-125 exige cifrar (FIPS) las comunicaciones de gestión que cruzan redes no confiables; cifrar también dentro de la red de gestión es criterio. SP 800-125A solo menciona TLS o SSH como práctica genérica. AC-17(2) pide mecanismos criptográficos. No se leyó SP 800-52, así que no hay versión mínima citada |
| Cuentas administrativas individuales | **Parcial.** IA-2 pide identificar de forma única a los usuarios; AC-2 admite cuentas compartidas si se gestionan. Prohibirlas es criterio del patrón |
| Autenticación multifactor en el acceso administrativo | IA-2(1) pide MFA para cuentas privilegiadas. SP 800-125 (2011) describe que los hipervisores usaban solo contraseña y que algunos ofrecían token de hardware; no usa el término multifactor |
| Vigencia de la autenticación multifactor | **Hipótesis.** AC-12 deja el plazo de la sesión a la organización e IA-2(1) no habla de antigüedad del factor. Los 15 minutos son hipótesis de laboratorio |
| Fallo cerrado del control de gestión | **Parcial.** SC-24 pide fallar a un estado conocido definido, sin decir cuál; denegar es criterio del patrón. SC-7(5) habla de reglas, no de la falla de la política |
| Permisos mínimos por rol | AC-6 y AC-2 contrastados; SP 800-125 menciona niveles de acceso distintos (solo lectura, control de ciertos invitados, control total) |
| Permisos por objeto con denegación explícita | HY-SR-18 describe la capacidad (granularidad por permiso y por objeto, y denegación sobre objetos concretos de un grupo) y AC-3 pide hacer cumplir las autorizaciones. Que el patrón la active y la pruebe es criterio |
| Administración solo por la consola central | **Parcial.** HY-SR-19 recomienda la administración central por la uniformidad de la configuración, pero no prohíbe las cuentas locales; SP 800-125 pide proteger cada interfaz de gestión, no cerrarlas. Limitar la vía directa es criterio del patrón |
| Gestión directa desde invitados denegada | SP 800-125 describe el escape del invitado y el hipervisor como punto único de falla; SC-7 y SC-39 solo en parte (no hablan de invitados ni de VM) |
| Servicios de intercambio entre invitado y anfitrión deshabilitados | SP 800-125 (sección 4.1) dice que deberían deshabilitarse salvo que se necesiten; CM-7 solo en parte (no habla de hipervisores) |
| Doble aprobación en cambios sensibles | **Parcial.** AC-5 pide documentar tareas con separación de deberes; no exige una segunda aprobación. Qué cambios son sensibles es criterio |
| Aprobador distinto del solicitante | **Parcial.** AC-5 no dice que quien pide no pueda aprobar; es la forma habitual de aplicarlo |
| Campos del evento de decisión | **Hipótesis (valor).** AU-3 y AU-12 dicen qué debe contener un registro y que se genere; SP 800-125 pide analizar los registros del hipervisor, sin campos. Qué decisiones auditar es criterio del patrón |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe contener un registro, no qué excluir |
| Respuesta mínima al origen | **Hipótesis.** SI-11 pide mensajes sin información explotable, pero no habla de consolas de gestión; el canal de respuesta es una decisión de diseño |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Red de gestión separada | `separada` | la gestión usa una red propia (NIC dedicada o segmento virtual exclusivo) y la consola no es alcanzable desde la red general ni desde las redes de las VM, aunque la dirección de origen figure en la lista de permitidos | La consola queda al alcance de equipos comprometidos, entre ellos una VM de un servidor web. | Una red separada requiere puestos y rutas específicos y un plan de operación cuando esa red falla (dominio 06). | V01 |
| Orígenes permitidos hacia la gestión | `solo el host de salto` | el firewall de gestión admite solo el host de salto (y los orígenes que el dueño apruebe por escrito); el resto se deniega por defecto | Cualquier equipo de la red de gestión llega a la consola, y un puesto comprometido salta el host de salto. | Cada origen nuevo exige un cambio de regla; una lista desactualizada bloquea a quien opera. | V06 |
| Canal de administración cifrado | `cifrado obligatorio` | toda sesión de administración usa TLS o SSH con módulos aprobados; la versión mínima y los cifrados los fija el dueño según el requisito aplicable (SP 800-52 no se leyó) | Un tercero en la red lee credenciales y comandos de administración, o los altera. | Los equipos o herramientas antiguos que no soportan el cifrado exigido quedan sin acceso. | V07 |
| Cuentas administrativas individuales | `una cuenta por persona` | cada administrador usa su cuenta nominal; no se permiten cuentas compartidas para operar la virtualización | Una acción sensible no se atribuye a una persona y una baja de personal no revoca el acceso. | Las cuentas de servicio y de emergencia necesitan un tratamiento aparte (dominio 04) que el patrón no resuelve. | V16 |
| Autenticación multifactor en el acceso administrativo | `requerida` | toda sesión de administración exige un segundo factor además de la contraseña, antes de llegar a la consola | Una contraseña robada o adivinada basta para tomar la gestión del hipervisor. | Un segundo factor perdido o un servicio de MFA caído impide operar; se necesita un procedimiento de recuperación y una vía de emergencia auditada. | V08 |
| Vigencia de la autenticación multifactor | `15 minutos` | una autenticación con MFA vale hasta 15 minutos en laboratorio; pasado ese plazo, una sesión nueva o una operación sensible exigen autenticar de nuevo | Una sesión robada o abandonada se reutiliza durante horas. | Autenticar de nuevo a cada paso cansa y empuja a los equipos a automatizar el segundo factor. | V09 |
| Fallo cerrado del control de gestión | `denegar ante fallo` | si el servicio de MFA no responde o el firewall de gestión no puede cargar su política, el acceso se deniega; no se omite el control | Una caída del MFA o de la política abre la consola justo cuando nadie la vigila. | Una falla del MFA bloquea a los administradores; se necesita una vía de emergencia auditada fuera de este patrón. | V10 |
| Permisos mínimos por rol | `mínimo privilegio` | cada administrador tiene solo los permisos de su función; hay roles de solo lectura para auditoría y planificación | Una cuenta comprometida controla todo el hipervisor. | Demasiados roles complican la operación y se acaban concediendo permisos amplios «por si acaso». | V02 |
| Permisos por objeto con denegación explícita | `granulares, con denegación` | el rol se asigna por objeto o grupo de VM y las VM de cargas sensibles tienen una denegación explícita que prevalece sobre el permiso heredado | Un administrador del hipervisor opera sobre una VM sensible solo por heredar el permiso del grupo. | Muchos objetos y denegaciones son difíciles de auditar y fáciles de configurar mal. | V11 |
| Administración solo por la consola central | `solo consola central` | las operaciones sobre el hipervisor pasan por la consola central (rol, aprobación y registro); el acceso directo con cuentas locales queda deshabilitado, salvo una vía de emergencia auditada | Una cuenta local salta el rol, la doble aprobación y el registro de la consola. | Si la consola central cae, no hay forma de operar los hipervisores; la vía de emergencia debe existir y estar auditada. | V13 |
| Gestión directa desde invitados denegada | `denegar` | las máquinas invitadas no tienen ruta ni credenciales hacia el plano de gestión | Un invitado comprometido toma el hipervisor y todas las VM del clúster. | Algunas integraciones de herramientas del invitado necesitan canales acotados. | V03 |
| Servicios de intercambio entre invitado y anfitrión deshabilitados | `deshabilitados` | el portapapeles, el intercambio de archivos y otras herramientas de invitado que cruzan al anfitrión están apagados; cada excepción se justifica y se acota | Un invitado comprometido usa el canal de intercambio para llegar al anfitrión. | Se pierde comodidad y algunas herramientas de gestión del invitado dejan de funcionar. | V14 |
| Doble aprobación en cambios sensibles | `requerida` | las operaciones destructivas o de configuración global (eliminar una VM, cambiar la configuración global) exigen una segunda aprobación antes de ejecutarse | Un cambio erróneo o malicioso de una persona afecta a todo el clúster. | Retrasa cambios urgentes; se prevé una vía de emergencia auditada que el patrón no modela. | V04 |
| Aprobador distinto del solicitante | `obligatorio` | la aprobación la da una persona distinta de quien solicita el cambio, con su propia cuenta y su propio segundo factor | Una sola persona pide y aprueba su propio cambio, y la doble aprobación no protege. | Con un equipo pequeño no siempre hay un segundo administrador disponible. | V12 |
| Campos del evento de decisión | `9 campos, con operación, objeto y aprobador` | cada decisión de la consola deja un evento con identificador de correlación, hora, sujeto, decisión, motivo, versión de política, operación, objeto y aprobador | No se puede reconstruir quién hizo qué sobre qué VM ni quién lo aprobó. | Más campos son más datos que proteger y retener. | V15 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido de las sesiones | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
| Respuesta mínima al origen | `correlation_id, decisión y reason_code` | el rechazo vuelve con correlation_id, decisión y reason_code; el motivo detallado (regla del firewall, rol evaluado) va solo al registro | El origen aprende qué regla o qué rol lo bloqueó y ajusta el ataque. | El administrador necesita un paso más (consultar el registro con el correlation_id) para entender el rechazo. | V17 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Host de salto | [Parámetros del componente](config.yaml) | [Canal de administración cifrado](Validacion.md#v07)<br>[Cuentas administrativas individuales](Validacion.md#v16) |
| MFA y roles | [Parámetros del componente](config.yaml) | [Autenticación multifactor en el acceso administrativo](Validacion.md#v08)<br>[Vigencia de la autenticación multifactor](Validacion.md#v09) |
| Consola y firewall de gestión | [Parámetros del componente](config.yaml) | [Red de gestión separada](Validacion.md#v01)<br>[Permisos mínimos por rol](Validacion.md#v02)<br>[Doble aprobación en cambios sensibles](Validacion.md#v04)<br>[Orígenes permitidos hacia la gestión](Validacion.md#v06)<br>[Fallo cerrado del control de gestión](Validacion.md#v10)<br>[Permisos por objeto con denegación explícita](Validacion.md#v11)<br>[Aprobador distinto del solicitante](Validacion.md#v12)<br>[Administración solo por la consola central](Validacion.md#v13)<br>[Respuesta mínima al origen](Validacion.md#v17) |
| Hipervisor y VM | [Parámetros del componente](config.yaml) | [Gestión directa desde invitados denegada](Validacion.md#v03)<br>[Servicios de intercambio entre invitado y anfitrión deshabilitados](Validacion.md#v14) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v05)<br>[Campos del evento de decisión](Validacion.md#v15) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado. El script define las verificaciones de las reglas, de parámetro a caso y de coherencia. |
| [`pruebas/test_administracion_simulada.py`](pruebas/test_administracion_simulada.py) | Escrito a mano, no generado. Levanta una consola de gestión simulada en 127.0.0.1 que lee `config.yaml`: implementa en pocas líneas la decisión por zona, origen y canal, el fallo cerrado, la autenticación con cuenta individual y segundo factor con edad máxima, la evaluación de rol y de denegación por objeto, la vía directa al hipervisor, la aprobación de cambios sensibles con aprobador distinto, las reglas de los invitados, el evento de decisión y la respuesta mínima. Usuarios, VM, roles, credenciales, tokens y reloj son inventados. Comprueba por HTTP el criterio de V01 a V17; cada prueba exige que las variantes defectuosas (red compartida, rol amplio, invitado con ruta, sin doble aprobación, exclusiones del registro quitadas, sin lista de orígenes, canal sin cifrar, MFA opcional o sin límite de edad, fallo abierto, permisos heredados, autoaprobación, vía directa, intercambio habilitado, campos de menos, cuentas compartidas y respuesta con detalle) incumplan el criterio del caso. | Propuesto, sintético, no ejecutado. Es un modelo de comportamiento, no un hipervisor ni un producto de gestión. |

Casos que siguen en parte manuales contra un entorno real (modo «Parcial»): la separación real de la red y el registro del firewall (V01, V06 y V10), la negociación real de TLS o SSH (V07), el servicio real de MFA y su reloj (V08, V09 y V10), los roles, los objetos y la aprobación reales de la consola (V02, V04, V11 y V12), las cuentas locales del hipervisor (V13), la topología real de las VM y las herramientas del invitado (V03 y V14), el directorio real (V16) y el registro y el canal de respuesta reales (V05, V15 y V17). No se ejecutó nada contra un entorno real.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_administracion_simulada.py -v   # offline, simulador en 127.0.0.1
```

## Operación y escenarios de fallo

- Red de gestión caída: no se abre la consola a otras redes; se opera por la vía de emergencia auditada, que este patrón no modela.
- Servicio de MFA caído: el acceso se deniega (fallo cerrado). Sin una vía de emergencia con aprobación, nadie administra; definirla es del dominio 04.
- Firewall sin política cargada: se deniega. Un cambio de reglas aprobado por una sola persona se trata como cambio sensible.
- Cuenta de administrador comprometida: revocar la cuenta, cerrar sus sesiones y revisar sus acciones por el evento de decisión; la segunda aprobación limita lo que una sola cuenta ejecuta.
- Consola central caída: no hay otra vía de operación; la cuenta local de emergencia debe existir, estar auditada y usarse solo en ese caso.
- Integración que requiere acceso desde un invitado: canal acotado, documentado y aprobado; el patrón no lo modela.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y NIST SP 800-125 y 800-125A Rev. 1 con el PDF que enlazan sus páginas de csrc.nist.gov, alojado en nvlpubs.nist.gov (host no registrado en `sources.json`; ver «Qué respalda cada cita y qué falta»). Los productos de virtualización (VMware, Hyper-V, KVM, Proxmox y otros) y las guías CIS no se leyeron; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** los 15 minutos de vigencia del segundo factor y todos los valores de `config.yaml` son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo.
- **Dependencia del dominio 06 (Redes e Infraestructura):** la implementación de la red de administración (NIC dedicada, segmento virtual, firewall, VPN) y la caída de esa red se modelan aquí solo como parámetros y casos; la operación real es de ese dominio.
- **Dependencia del dominio 04 (Identidades y Accesos):** los administradores privilegiados, la revisión periódica de sus permisos, las cuentas de servicio y de emergencia (break-glass) y el alta y la baja de roles no se modelan; el patrón solo exige cuenta nominal, MFA, rol y aprobación.
- **Dependencia del dominio 13 (Resiliencia y Recuperación):** el respaldo de la configuración de la gestión del hipervisor y de los planos, y su restauración, no se modelan; si la consola se corrompe o se pierde, la recuperación es de ese dominio.
- **Recomendaciones de SP 800-125 y 800-125A no modeladas:** parcheo del hipervisor, endurecimiento del anfitrión, introspección, seguridad física, partición de recursos y aislamiento de dispositivos (HY-BF1 y HY-BF2), imágenes de VM y migración en vivo (HY-BF4), e integridad de la plataforma. Solo se tomaron las de administración (4.1, 6.5, 7.1 y 7.2).
- **Escape de invitado:** el patrón niega la ruta y los servicios de intercambio, pero no impide una vulnerabilidad del propio hipervisor; la fuente la describe como punto único de falla.
- **Vía de emergencia:** varios parámetros prevén una vía auditada (doble aprobación, fallo cerrado, administración por consola). No se modeló ni se parametrizó; queda como decisión del dueño.
- **`Baseline.md` y `contrato.json`:** son el material original; `contrato.json` numera sus pruebas (V01 a V03) con otro criterio que `casos.json`. No se alinearon para no romper sus enlaces e IDs.
- **OSA:** SP-002 (Server Module) y SP-011 (Cloud Computing Pattern) se leyeron; ver «Estándares y fundamentos técnicos».
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Separar la red de gestión y limitar el firewall al host de salto.
2. Exigir el canal cifrado, la cuenta nominal y el segundo factor con vigencia corta, con fallo cerrado.
3. Definir roles mínimos, con denegación explícita sobre las VM sensibles.
4. Dejar la consola central como única vía de operación, sin cuentas locales salvo la de emergencia auditada.
5. Bloquear la gestión desde los invitados y apagar los servicios de intercambio con el anfitrión.
6. Exigir una segunda aprobación de otra persona en los cambios sensibles.
7. Definir la respuesta al origen y los nueve campos del evento, sin credenciales ni tokens.
8. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-7, SC-7(5), AC-17, AC-17(2), AC-17(3), AC-6, AC-3, AC-2, AC-5, IA-2, IA-2(1), AC-12, SC-24, SC-39, CM-7, AU-3, AU-12 y SI-11. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov no se leyó.
- [NIST SP 800-125](https://csrc.nist.gov/pubs/sp/800/125/final): Guide to Security for Full Virtualization Technologies (enero de 2011). La página de csrc.nist.gov se leyó (resumen); el texto se leyó en el PDF que enlaza, alojado en nvlpubs.nist.gov (resumen ejecutivo y secciones 3.1 y 4.1). Los demás capítulos no se leyeron.
- [NIST SP 800-125A Rev. 1](https://csrc.nist.gov/pubs/sp/800/125/a/r1/final): Security Recommendations for Server-based Hypervisor Platforms (junio de 2018). La página de csrc.nist.gov se leyó (resumen); el texto se leyó en el PDF que enlaza, alojado en nvlpubs.nist.gov (secciones 2.2.5, 6.5, 7.1 y 7.2; HY-SR-18 a HY-SR-20). Los demás capítulos y apéndices no se leyeron.
- [OSA SP-002 Server Module](../../../../osa/patterns/sp-002.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-002/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)) y [OSA SP-011 Cloud Computing Pattern](../../../../osa/patterns/sp-011.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-011/)): no hay una tarjeta de OSA sobre virtualización o hipervisores; estas dos listan amenazas con sus controles NIST, sin cláusulas. Correspondencia: SP-002 T-SM-003 (acceso administrativo no autorizado; AC-07, IA-02, AC-10, AU-06) con «Autenticación multifactor en el acceso administrativo» (V08), «Vigencia de la autenticación multifactor» (V09) y «Cuentas administrativas individuales» (V16); SP-002 T-SM-002 (escalada de privilegios y movimiento lateral; AC-06, AC-05, AC-03, SC-02) con V02, V04, V11 y V12; SP-011 T-CC-002 (compromiso de credenciales y acceso no autorizado al plano de gestión; IA-02, IA-05, AC-02, AC-03) con V08, V09, V16 y V02; SP-011 T-CC-006 (falla de aislamiento entre inquilinos; SC-02, SC-03, SC-04, SA-09) con V03 y V14, solo en parte. Sin correspondencia con V05, V06, V07, V10, V13, V15 y V17. T-SM-010 (evasión del registro) y el resto de las amenazas de ambas tarjetas no se modelan.
- Los demás valores (15 minutos de vigencia del factor) son criterio de ingeniería sin cláusula citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las páginas de csrc.nist.gov de SP 800-125 y 800-125A (resumen) y el catálogo OSCAL local. Current/Target/GAP corporativos no establecidos.
