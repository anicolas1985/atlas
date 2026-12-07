# Política este-oeste por identidad de workload

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. La comunicación entre cargas de trabajo se permite por la identidad de cada una, con una política de denegación por defecto y un despliegue gradual.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Política por identidad, denegación por defecto, enforcement distribuido y despliegue de observar a imponer |
| Fuera de alcance | Segmentación de red perimetral y seguridad de la identidad de workload |

## Aplicabilidad

**Úsalo cuando:** las cargas de trabajo en una misma red se comunican libremente y una intrusión puede moverse lateralmente.

**No lo uses (o adáptalo) cuando:** no hay comunicación entre cargas de trabajo o es trivial.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un servidor web comprometido explora la red interna y descubre una base de datos que acepta conexiones de cualquier servidor de la misma red. En pocos minutos descarga datos que el servidor web jamás necesitó leer.

**La idea.** Cada carga de trabajo tiene una identidad confiable; la política permite solo la comunicación necesaria (por ejemplo, frontend a backend en un puerto) y deniega el resto. Se despliega primero en modo observar para ver qué se rompería y luego se impone.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Cada workload recibe una identidad**

Un certificado de vida corta ligado al workload, no a la dirección IP.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph FRO["Workload frontend<br/>&nbsp;"]
  A["👤 Workload frontend<br/>identidad por carga"]
  SVD["🪪 Identidad del workload<br/>certificado corto"]
 end
 SVD -->|"F05 · certificado corto del workload 🔒"| A
 style FRO fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Identidad del workload → Workload frontend | Emisión de identidad | workload_id, certificado, vigencia | 🔒 confidencial | La identidad se renueva antes de vencer |

**2. El enforcement decide por identidad**

El punto de aplicación valida la identidad del origen y consulta la política origen → destino.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph FRO["Workload frontend<br/>&nbsp;"]
  A["👤 Workload frontend<br/>identidad por carga"]
 end
 subgraph ENF["Enforcement distribuido<br/>&nbsp;"]
  B["🛡️ Enforcement distribuido<br/>política por identidad"]
  POL{{"⚖️ Política por identidad<br/>origen → destino"}}
 end
 A -->|"F01 · conexión entre cargas"| B
 B -->|"F06 · ¿origen puede hablar con destino?"| POL
 B -->|"F03 · resultado"| A
 style FRO fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style ENF fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Workload frontend → Enforcement distribuido | TLS desde una carga con identidad | src_identity, dst_identity, port, environment | 🔒 interno | El agente o la red obtiene una identidad confiable y la política efectiva; no acepta etiquetas del cliente. |
| F06 | Enforcement distribuido → Política por identidad | Consulta de política | origen, destino, puerto | 🔒 interno | Denegar por defecto |
| F03 | Enforcement distribuido → Workload frontend | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Solo pasa lo permitido**

El tráfico permitido llega al backend; lo demás se descarta y se registra.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ENF["Enforcement distribuido<br/>&nbsp;"]
  B["🛡️ Enforcement distribuido<br/>política por identidad"]
 end
 subgraph BAC["Workload backend<br/>&nbsp;"]
  C[("⚙️ Workload backend<br/>autentica al servicio")]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · conexión permitida"| C
 B -.->|"F04 · decisión y correlación"| L
 style ENF fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style BAC fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Enforcement distribuido → Workload backend | Conexión permitida con telemetría | policy_id, src, dst, port, decision | 🔒 interno | El backend autentica al servicio y autoriza la operación. |
| F04 | Enforcement distribuido → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Workload frontend<br/>identidad por carga
 participant n_SVD as 🪪 Identidad del workload<br/>certificado corto
 participant n_B as 🛡️ Enforcement distribuido<br/>política por identidad
 participant n_POL as ⚖️ Política por identidad<br/>origen → destino
 participant n_C as ⚙️ Workload backend<br/>autentica al servicio
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_SVD: 1. Cada workload recibe una identidad
 n_SVD->>n_A: F05 · certificado corto del workload 🔒
 end
 rect rgb(236,253,245)
 Note over n_A,n_POL: 2. El enforcement decide por identidad
 n_A->>n_B: F01 · conexión entre cargas
 n_B->>n_POL: F06 · ¿origen puede hablar con destino?
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Solo pasa lo permitido
 n_B->>n_C: F02 · conexión permitida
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
 subgraph S1["1 · Identificar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Política por identidad"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Denegar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Denegación por defecto"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Desplegar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Despliegue de observar a imponer"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Una carga se hace pasar por otra cambiando una etiqueta"]:::amen
  g1_2["Movimiento lateral hacia sistemas no relacionados"]:::amen
  g1_3["Imponer la política de golpe rompe servicios"]:::amen
  g1_4["Permitir red no concede acceso a datos pero se asume que sí"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SC-7"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-4"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SC-7(5)"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Identificar** — _¿Quién es cada carga?_<br>Si falla: identidades falsas.
- **2 · Denegar** — _¿Qué no está permitido?_<br>Si falla: movimiento lateral.
- **3 · Desplegar** — _¿Cómo se impone?_<br>Si falla: caídas por política brusca.
- **4 · Registrar** — _¿Qué se permitió?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Identificar | Política por identidad | [Validacion.md#v02](Validacion.md#v02) |
| 2 · Denegar | Denegación por defecto | [Validacion.md#v01](Validacion.md#v01) |
| 3 · Desplegar | Despliegue de observar a imponer | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Una carga se hace pasar por otra cambiando una etiqueta](Validacion.md#v02) · [Movimiento lateral hacia sistemas no relacionados](Validacion.md#v01) · [Imponer la política de golpe rompe servicios](Validacion.md#v03) · [Permitir red no concede acceso a datos pero se asume que sí](Validacion.md#v02)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SC-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-7(5)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | S · Suplantación | Una carga se hace pasar por otra cambiando una etiqueta | Identidad confiable, no etiqueta declarada | Política por identidad | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F01 | E · Elevación de privilegios | Movimiento lateral hacia sistemas no relacionados | Denegación por defecto | Denegación por defecto | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | Imponer la política de golpe rompe servicios | Observar antes de imponer | Despliegue de observar a imponer | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Permitir red no concede acceso a datos pero se asume que sí | El backend autoriza por su cuenta | Política por identidad | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Identidad del workload → Workload frontend | Emisión de identidad | workload_id, certificado, vigencia | 🔒 confidencial | La identidad se renueva antes de vencer |
| F01 | Workload frontend → Enforcement distribuido | TLS desde una carga con identidad | src_identity, dst_identity, port, environment | 🔒 interno | El agente o la red obtiene una identidad confiable y la política efectiva; no acepta etiquetas del cliente. |
| F06 | Enforcement distribuido → Política por identidad | Consulta de política | origen, destino, puerto | 🔒 interno | Denegar por defecto |
| F02 | Enforcement distribuido → Workload backend | Conexión permitida con telemetría | policy_id, src, dst, port, decision | 🔒 interno | El backend autentica al servicio y autoriza la operación. |
| F03 | Enforcement distribuido → Workload frontend | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Enforcement distribuido → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"src_identity": "frontend", "dst_identity": "backend", "port": 8443, "decision": "allow", "policy_id": "P-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Denegación por defecto | `deny` | Enforcement distribuido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7: Boundary Protection; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-4: Information Flow Enforcement | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Política por identidad | `identidad de workload` | Enforcement distribuido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7(5): Deny by Default — Allow by Exception | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Despliegue de observar a imponer | `por fases` | Enforcement distribuido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: Configuration Change Control | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Denegación por defecto | `deny` | se bloquea toda comunicación este-oeste salvo la explícitamente permitida | Movimiento lateral sin restricciones. | Una denegación total sin inventario de flujos rompe servicios. | V01 |
| Política por identidad | `identidad de workload` | las reglas se expresan por identidad de carga de trabajo, no por dirección ni etiqueta declarada | Un atacante usa una dirección o etiqueta permitidas. | Gestionar identidades requiere una infraestructura de identidad de workload. | V02 |
| Despliegue de observar a imponer | `por fases` | primero se observa el tráfico sin bloquear; se corrige la política y luego se impone por grupos | Imponer sin observar causa caídas que obligan a desactivar el control. | Observar demasiado tiempo retrasa la protección real. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Enforcement distribuido | [Parámetros del componente](config.yaml) | [Denegación por defecto](Validacion.md#v01)<br>[Política por identidad](Validacion.md#v02)<br>[Despliegue de observar a imponer](Validacion.md#v03) |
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

- Agente caído: comportamiento definido (fallar cerrado o abierto según criticidad), documentado.
- Flujo nuevo: se agrega a la política mediante cambio revisado.
- Identidad comprometida: revocarla y revisar sus conexiones.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Mapear los flujos este-oeste.
2. Dar identidad a las cargas.
3. Pasar de observar a imponer por grupos.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-7: Boundary Protection. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-4: Information Flow Enforcement. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-7(5): Deny by Default — Allow by Exception. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-3: Configuration Change Control. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
