# Plano de administración segregado

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. La administración de la virtualización ocurre en una red separada, con permisos mínimos, y los invitados no acceden al plano de gestión.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Red de gestión separada, firewall de zona, control de acceso por rol, doble aprobación en cambios sensibles y aislamiento de los invitados |
| Fuera de alcance | Seguridad de las máquinas virtuales invitadas |

## Aplicabilidad

**Úsalo cuando:** la consola del hipervisor es accesible desde redes generales o desde las propias máquinas virtuales.

**No lo uses (o adáptalo) cuando:** no hay infraestructura de virtualización propia.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un servidor web comprometido, ubicado en una máquina virtual, puede alcanzar la consola de administración porque está en la misma red. Con una credencial débil, el atacante toma el hipervisor y todas las máquinas del clúster.

**La idea.** La administración usa una red de gestión separada, protegida por un firewall de zona. La consola autentica y evalúa permisos por rol; los cambios sensibles exigen una segunda aprobación. Las máquinas invitadas no tienen ruta al plano de gestión, y el hipervisor registra cada acción.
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
 A -->|"F05 · conexión de administración"| BAS
 BAS -.->|"F06 · autenticar con MFA"| MFA
 style ADM fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style GES fill:#f0fdfa,stroke:#0d9488,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Administrador de virtualización → Host de salto | Acceso administrativo | identidad, destino | 🔒 interno | Solo desde la red de gestión |
| F06 | Host de salto → MFA y roles | Autenticación fuerte | identidad, MFA | 🔒 interno | Sesión con MFA reciente |

**2. La consola decide por rol**

El firewall de gestión admite solo la consola y los puertos de gestión.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ADM["Administrador de virtualización<br/>&nbsp;"]
  BAS["🏰 Host de salto"]
 end
 subgraph GES["Plano de gestión (red separada)<br/>&nbsp;"]
  B["🛡️ Consola y firewall de gestión<br/>zona, RBAC, doble aprobación"]
 end
 BAS -->|"F01 · sesión de consola"| B
 B -->|"F03 · resultado"| BAS
 style ADM fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style GES fill:#f0fdfa,stroke:#0d9488,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Host de salto → Consola y firewall de gestión | Consola HTTPS desde la red de gestión | subject, operation, cluster, source_zone | 🔒 interno | El firewall valida la zona; la consola autentica y evalúa permisos por rol; los cambios sensibles exigen aprobación. |
| F03 | Consola y firewall de gestión → Host de salto | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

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
| F02 | Consola y firewall de gestión → Hipervisor y VM | API del hipervisor | vm_id, operation, session_ref | 🔒 confidencial | El hipervisor verifica privilegios y registra la acción; los invitados no acceden a la gestión. |
| F04 | Consola y firewall de gestión → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🧪 Aislado / recuperación · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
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
 participant n_B as 🛡️ Consola y firewall de gestión<br/>zona, RBAC, doble aprobación
 participant n_MFA as 🔑 MFA y roles
 participant n_C as ⚙️ Hipervisor y VM<br/>acción verificada y registrada
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_MFA: 1. El administrador entra por el host de salto
 n_A->>n_BAS: F05 · conexión de administración
 n_BAS-->>n_MFA: F06 · autenticar con MFA
 end
 rect rgb(236,253,245)
 Note over n_BAS,n_B: 2. La consola decide por rol
 n_BAS->>n_B: F01 · sesión de consola
 n_B->>n_BAS: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se opera el hipervisor
 n_B->>n_C: F02 · operación en el hipervisor 🔒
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
 subgraph S1["1 · Separar la red"]
  direction TB
  sp1[" "]:::sep
  c1_1["Red de gestión separada"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Limitar al administrador"]
  direction TB
  sp2[" "]:::sep
  c2_1["Permisos mínimos por rol"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Aislar los invitados"]
  direction TB
  sp3[" "]:::sep
  c3_1["Gestión directa desde invitados denegada"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Revisar lo sensible"]
  direction TB
  sp4[" "]:::sep
  c4_1["Doble aprobación en cambios sensibles"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v05" "Abrir en el repositorio" _blank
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
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SC-7"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-17"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AC-2"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · SC-39"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Separar la red** — _¿Desde dónde se administra?_<br>Si falla: consola expuesta.
- **2 · Limitar al administrador** — _¿Qué puede hacer?_<br>Si falla: poder excesivo.
- **3 · Aislar los invitados** — _¿Pueden llegar a la gestión?_<br>Si falla: escape a la gestión.
- **4 · Revisar lo sensible** — _¿Lo aprobó otra persona?_<br>Si falla: cambios unilaterales.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Separar la red | Red de gestión separada | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Limitar al administrador | Permisos mínimos por rol | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Aislar los invitados | Gestión directa desde invitados denegada | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Revisar lo sensible | Doble aprobación en cambios sensibles | [Validacion.md#v04](Validacion.md#v04) |
|  | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Acceso a la consola desde una red general o desde una VM](Validacion.md#v01) · [Un administrador con permisos de más](Validacion.md#v02) · [Una VM invitada llega al plano de gestión](Validacion.md#v03) · [No se sabe quién hizo un cambio sensible](Validacion.md#v04)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SC-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-17](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-39](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Acceso a la consola desde una red general o desde una VM | Red de gestión separada | Red de gestión separada | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | E · Elevación de privilegios | Un administrador con permisos de más | Permisos mínimos por rol | Permisos mínimos por rol | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Una VM invitada llega al plano de gestión | Sin gestión directa desde los invitados | Gestión directa desde invitados denegada | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | R · Repudio | No se sabe quién hizo un cambio sensible | Registro de cada acción y doble aprobación | Doble aprobación en cambios sensibles | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Administrador de virtualización → Host de salto | Acceso administrativo | identidad, destino | 🔒 interno | Solo desde la red de gestión |
| F06 | Host de salto → MFA y roles | Autenticación fuerte | identidad, MFA | 🔒 interno | Sesión con MFA reciente |
| F01 | Host de salto → Consola y firewall de gestión | Consola HTTPS desde la red de gestión | subject, operation, cluster, source_zone | 🔒 interno | El firewall valida la zona; la consola autentica y evalúa permisos por rol; los cambios sensibles exigen aprobación. |
| F02 | Consola y firewall de gestión → Hipervisor y VM | API del hipervisor | vm_id, operation, session_ref | 🔒 confidencial | El hipervisor verifica privilegios y registra la acción; los invitados no acceden a la gestión. |
| F03 | Consola y firewall de gestión → Host de salto | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Consola y firewall de gestión → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"subject": "<rol-redacted>", "operation": "snapshot", "cluster": "cl-01", "source_zone": "gestion", "vm_id": "vm-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Red de gestión separada | `separada` | Consola y firewall de gestión | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7: Boundary Protection; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-17: Remote Access | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Permisos mínimos por rol | `mínimo privilegio` | Consola y firewall de gestión | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: Least Privilege; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-2: Account Management | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Gestión directa desde invitados denegada | `denegar` | Hipervisor y VM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7: Boundary Protection; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-39: Process Isolation | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Doble aprobación en cambios sensibles | `requerida` | Consola y firewall de gestión | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: Separation of Duties | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Red de gestión separada | `separada` | la gestión usa una red propia, accesible solo desde estaciones autorizadas | La consola queda al alcance de equipos comprometidos. | Una red separada requiere puestos y rutas específicos. | V01 |
| Permisos mínimos por rol | `mínimo privilegio` | cada administrador tiene solo los permisos de su función | Una cuenta comprometida controla todo. | Demasiados roles complican la operación. | V02 |
| Gestión directa desde invitados denegada | `denegar` | las máquinas invitadas no tienen ruta ni credenciales hacia el plano de gestión | Un invitado comprometido toma el hipervisor. | Algunas integraciones de herramientas del invitado necesitan canales acotados. | V03 |
| Doble aprobación en cambios sensibles | `requerida` | operaciones destructivas o de configuración global exigen una segunda aprobación | Un cambio erróneo o malicioso de una persona afecta a todo. | Retrasa cambios urgentes; se prevé una vía auditada. | V04 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Consola y firewall de gestión | [Parámetros del componente](config.yaml) | [Red de gestión separada](Validacion.md#v01)<br>[Permisos mínimos por rol](Validacion.md#v02)<br>[Doble aprobación en cambios sensibles](Validacion.md#v04) |
| Hipervisor y VM | [Parámetros del componente](config.yaml) | [Gestión directa desde invitados denegada](Validacion.md#v03) |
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

- Red de gestión caída: no se abre la consola a otras redes.
- Cuenta de administrador comprometida: revocar y revisar acciones.
- Integración que requiere acceso: canal acotado y documentado.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Separar la red de gestión.
2. Definir roles mínimos.
3. Bloquear la gestión desde invitados.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-7: Boundary Protection. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-17: Remote Access. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-6: Least Privilege. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-2: Account Management. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-39: Process Isolation. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-5: Separation of Duties. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
