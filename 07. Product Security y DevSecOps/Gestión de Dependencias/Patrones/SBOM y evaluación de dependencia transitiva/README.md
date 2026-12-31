# SBOM y evaluación de dependencia transitiva

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Cada build genera un inventario de componentes (SBOM) que incluye las dependencias transitivas, y el gate decide con ese inventario y el contexto de uso.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-22, citas leídas contra la fuente por un agente y revisión independiente de las citas aprobada; sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Revisión independiente de citas: aprobada el 2026-12-22 (tanda 1 de la ola 1, [informe](../../../../.atlas/decisiones/evidencia/ola-07/revisiones/2026-12-22-014226-review.md)); revisión humana pendiente |
| Alcance | Fijación de dependencias con hash, fuentes permitidas, generación y firma del inventario, base de vulnerabilidades vigente y decisión del gate con excepciones que vencen |
| Fuera de alcance | Corrección de las vulnerabilidades y seguridad del pipeline |

## Aplicabilidad

**Úsalo cuando:** las aplicaciones dependen de decenas de paquetes indirectos que nadie inventaría y una vulnerabilidad nueva obliga a buscar a mano dónde se usa.

**No lo uses (o adáptalo) cuando:** hay pocas dependencias y un inventario mantenido y verificado de otra forma.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Se publica una vulnerabilidad grave en una librería de registro. El equipo asegura que no la usa porque no está en su lista de dependencias. Estaba incluida de forma indirecta, tres niveles más abajo, y nadie lo supo hasta que fue explotada.

**La idea.** El build fija las versiones en un archivo de bloqueo, solo toma paquetes de fuentes permitidas y genera un inventario (SBOM) del árbol completo, transitivo incluido. El análisis cruza ese inventario con los avisos y con el contexto (si el código vulnerable se alcanza); «desconocido» no se trata como «no explotable».
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se resuelven y listan las dependencias**

El lockfile fija versiones exactas, incluidas las transitivas, y el generador produce el SBOM.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph COD["Código y dependencias<br/>&nbsp;"]
  A["👤 Repositorio y lockfile<br/>declara dependencias"]
  REG["📦 Registro de paquetes"]
 end
 subgraph CI["Pipeline de CI<br/>&nbsp;"]
  B["🛡️ Generador SBOM y SCA<br/>árbol transitivo, avisos"]
  SBM[/"📋 SBOM firmado<br/>CycloneDX · SPDX"/]
 end
 REG -->|"F05 · paquetes con versión exacta"| A
 A -->|"F01 · manifiesto y archivo de bloqueo"| B
 B -->|"F06 · emitir SBOM firmado"| SBM
 style COD fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style CI fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Registro de paquetes → Repositorio y lockfile | Resolución de dependencias | nombre, versión, hash | 🔒 interno | Se verifica el hash contra el lockfile |
| F01 | Repositorio y lockfile → Generador SBOM y SCA | Manifiesto y archivo de bloqueo del build | component, dependency_scope, lock_digest | 🔒 interno | El generador relaciona la versión resuelta con el árbol transitivo; el análisis correlaciona avisos y contexto. |
| F06 | Generador SBOM y SCA → SBOM firmado | Publicación de SBOM | componentes, versiones, firma | 🔒 interno | El SBOM se firma y se asocia al artefacto |

**2. Se evalúan contra vulnerabilidades**

El SCA cruza cada componente con la base de vulnerabilidades y las marcadas como explotadas.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CI["Pipeline de CI<br/>&nbsp;"]
  B["🛡️ Generador SBOM y SCA<br/>árbol transitivo, avisos"]
  VUL[("🗃️ Base de vulnerabilidades<br/>y explotación conocida")]
 end
 B -.->|"F07 · consultar vulnerabilidades"| VUL
 style CI fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Generador SBOM y SCA → Base de vulnerabilidades | Consulta de base | cve, explotación conocida | 🔒 interno | Se usa la versión vigente de la base |

**3. El gate decide**

El gate bloquea lo crítico explotable; una excepción tiene dueño y vencimiento.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph COD["Código y dependencias<br/>&nbsp;"]
  A["👤 Repositorio y lockfile<br/>declara dependencias"]
 end
 subgraph CI["Pipeline de CI<br/>&nbsp;"]
  B["🛡️ Generador SBOM y SCA<br/>árbol transitivo, avisos"]
 end
 subgraph GAT["Control de entrega<br/>&nbsp;"]
  C[("⚙️ Backlog y gate<br/>decisión contextual")]
  EXC[/"📝 Excepción con vencimiento"/]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · SBOM y hallazgos"| C
 C -->|"F08 · ¿hay excepción vigente?"| EXC
 B -->|"F03 · resultado"| A
 B -.->|"F04 · decisión y correlación"| L
 style COD fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style CI fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style GAT fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Generador SBOM y SCA → Backlog y gate | SBOM CycloneDX y hallazgo | bom_ref, purl, finding_ref, reachability | 🔒 interno | El gate evalúa política contextual y excepción; «desconocido» no equivale a «no explotable». |
| F08 | Backlog y gate → Excepción con vencimiento | Consulta de excepción | cve, componente, vencimiento | 🔒 interno | Una excepción vencida bloquea |
| F03 | Generador SBOM y SCA → Repositorio y lockfile | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Generador SBOM y SCA → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟨 Gobierno y decisión · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F08 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Repositorio y lockfile<br/>declara dependencias
 participant n_REG as 📦 Registro de paquetes
 participant n_B as 🛡️ Generador SBOM y SCA<br/>árbol transitivo, avisos
 participant n_SBM as 📋 SBOM firmado<br/>CycloneDX · SPDX
 participant n_VUL as 🗃️ Base de vulnerabilidades<br/>y explotación conocida
 participant n_C as ⚙️ Backlog y gate<br/>decisión contextual
 participant n_EXC as 📝 Excepción con vencimiento
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_SBM: 1. Se resuelven y listan las dependencias
 n_REG->>n_A: F05 · paquetes con versión exacta
 n_A->>n_B: F01 · manifiesto y archivo de bloqueo
 n_B->>n_SBM: F06 · emitir SBOM firmado
 end
 rect rgb(236,253,245)
 Note over n_B,n_VUL: 2. Se evalúan contra vulnerabilidades
 n_B-->>n_VUL: F07 · consultar vulnerabilidades
 end
 rect rgb(255,244,229)
 Note over n_A,n_L: 3. El gate decide
 n_B->>n_C: F02 · SBOM y hallazgos
 n_C->>n_EXC: F08 · ¿hay excepción vigente?
 n_B->>n_A: F03 · resultado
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
 subgraph S1["1 · Fijar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Archivo de bloqueo obligatorio"]:::ctl
  c1_2["Huella verificada en la instalación"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Limitar la fuente"]
  direction TB
  sp2[" "]:::sep
  c2_1["Fuentes permitidas explícitas"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Inventariar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Alcance del inventario"]:::ctl
  c3_2["SBOM firmado y asociado al artefacto"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Evaluar y decidir"]
  direction TB
  sp4[" "]:::sep
  c4_1["Vigencia de la base de vulnerabilidades"]:::ctl
  c4_2["Tratamiento de lo desconocido"]:::ctl
  c4_3["Vencimiento de la excepción"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3
 end
 subgraph S5["5 · Registrar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Datos excluidos del registro"]:::ctl
  sp5 ~~~ c5_1
 end
 S1 --> S2 --> S3 --> S4 --> S5
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S5 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Una versión distinta a la revisada se instala en el build"]:::amen
  g1_2["Un paquete de una fuente no permitida (confusión de dependencias)"]:::amen
  g1_3["Una dependencia resuelta no aparece en el inventario"]:::amen
  g1_4["Un hallazgo sin contexto se descarta"]:::amen
  g1_5["Un paquete del registro se altera o se publica de nuevo con la misma versión"]:::amen
  g1_6["El SBOM se altera o no corresponde al artefacto que describe"]:::amen
  g1_7["Una base de vulnerabilidades desactualizada hace que un componente vulnerable salga sin hallazgos"]:::amen
  g1_8["Una excepción vencida o sin dueño sigue permitiendo el paso de una vulnerabilidad"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CM-2"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SR-3"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CM-8"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · SI-7, SR-4, RA-5 y AU-3"]:::fund
  g2_5["CycloneDX · Specification Overview"]:::fund
  g2_6["OWASP Cheat Sheet Series · Logging"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Fijar** — _¿Qué versión exacta?_<br>Si falla: versiones cambiantes.
- **2 · Limitar la fuente** — _¿De dónde viene?_<br>Si falla: confusión de dependencias.
- **3 · Inventariar** — _¿Qué hay realmente?_<br>Si falla: dependencias invisibles.
- **4 · Evaluar y decidir** — _¿Con qué datos y con qué regla se decide?_<br>Si falla: un componente vulnerable pasa el gate.
- **5 · Registrar** — _¿Qué se decidió?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Fijar | Archivo de bloqueo obligatorio | [Validacion.md#v01](Validacion.md#v01) |
|  | Huella verificada en la instalación | [Validacion.md#v05](Validacion.md#v05) |
| 2 · Limitar la fuente | Fuentes permitidas explícitas | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Inventariar | Alcance del inventario | [Validacion.md#v03](Validacion.md#v03) |
|  | SBOM firmado y asociado al artefacto | [Validacion.md#v06](Validacion.md#v06) |
| 4 · Evaluar y decidir | Vigencia de la base de vulnerabilidades | [Validacion.md#v07](Validacion.md#v07) |
|  | Tratamiento de lo desconocido | [Validacion.md#v08](Validacion.md#v08) |
|  | Vencimiento de la excepción | [Validacion.md#v09](Validacion.md#v09) |
| 5 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Una versión distinta a la revisada se instala en el build](Validacion.md#v01) · [Un paquete de una fuente no permitida (confusión de dependencias)](Validacion.md#v02) · [Una dependencia resuelta no aparece en el inventario](Validacion.md#v03) · [Un hallazgo sin contexto se descarta](Validacion.md#v08) · [Un paquete del registro se altera o se publica de nuevo con la misma versión](Validacion.md#v05) · [El SBOM se altera o no corresponde al artefacto que describe](Validacion.md#v06) · [Una base de vulnerabilidades desactualizada hace que un componente vulnerable salga sin hallazgos](Validacion.md#v07) · [Una excepción vencida o sin dueño sigue permitiendo el paso de una vulnerabilidad](Validacion.md#v09)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · CM-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SR-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-7, SR-4, RA-5 y AU-3](README.md#estándares-y-fundamentos-técnicos) · [CycloneDX · Specification Overview](README.md#estándares-y-fundamentos-técnicos) · [OWASP Cheat Sheet Series · Logging](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | T · Manipulación | Un paquete del registro se altera o se publica de nuevo con la misma versión | Hash del archivo de bloqueo verificado antes de instalar | Huella verificada en la instalación | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F05 | T · Manipulación | Las versiones cambian entre builds sin que nadie lo vea. | Archivo de bloqueo obligatorio | Archivo de bloqueo obligatorio | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | T · Manipulación | Una versión distinta a la revisada se instala en el build | Archivo de bloqueo obligatorio | Archivo de bloqueo obligatorio | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | S · Suplantación | Un paquete de una fuente no permitida (confusión de dependencias) | Fuentes permitidas explícitas | Fuentes permitidas explícitas | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F06 | T · Manipulación | El SBOM se altera o no corresponde al artefacto que describe | SBOM firmado y vinculado al artefacto | SBOM firmado y asociado al artefacto | [V06](Validacion.md#v06) | guía manual, no ejecutado |
| F07 | T · Manipulación | Una base de vulnerabilidades desactualizada hace que un componente vulnerable salga sin hallazgos | Base actualizada antes de evaluar; resultado no concluyente si es antigua | Vigencia de la base de vulnerabilidades | [V07](Validacion.md#v07) | guía manual, no ejecutado |
| F02 | R · Repudio | Una dependencia resuelta no aparece en el inventario | Inventario del árbol completo | Alcance del inventario | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Un hallazgo sin contexto se descarta | Decidir con alcanzabilidad; desconocido se trata con cautela | Tratamiento de lo desconocido | [V08](Validacion.md#v08) | guía manual, no ejecutado |
| F08 | E · Elevación de privilegios | Una excepción vencida o sin dueño sigue permitiendo el paso de una vulnerabilidad | Excepción con dueño y vencimiento; el gate bloquea al vencer | Vencimiento de la excepción | [V09](Validacion.md#v09) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

Todos los flujos tienen al menos una fila STRIDE. La fila de F03 («la respuesta revela por qué falló la validación») es el texto de la plantilla común que comparten 79 patrones de la biblioteca; no se modificó y su relación con el resultado de un build es débil. La fila de F02 («un hallazgo sin contexto se descarta») se reasignó al parámetro «Tratamiento de lo desconocido» y al caso V08, porque V03 no la probaba, y su categoría pasó de D a E (elevación de privilegios): no deniega un servicio, deja pasar un componente vulnerable sin la autorización del gate, igual que F08.

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) de las filas en flujos dibujados dentro de una zona.** F06 y F07 tienen ambos extremos en «Pipeline de CI», así que no cruzan un límite de confianza en el diagrama. F06 tiene fila porque firmar el SBOM ejerce una clave de firma, es decir, toca un secreto. F07 tiene fila por lectura del patrón: la base de vulnerabilidades se alimenta desde fuera del pipeline y el diagrama la dibuja como réplica local, de modo que el contenido que consulta el generador cruza un límite que el diagrama no muestra. Esa lectura es del patrón; la autenticidad de la fuente de la base queda como riesgo residual (ver «Riesgo residual y límites»).

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Registro de paquetes → Repositorio y lockfile | Resolución de dependencias | nombre, versión, hash | 🔒 interno | Se verifica el hash contra el lockfile |
| F01 | Repositorio y lockfile → Generador SBOM y SCA | Manifiesto y archivo de bloqueo del build | component, dependency_scope, lock_digest | 🔒 interno | El generador relaciona la versión resuelta con el árbol transitivo; el análisis correlaciona avisos y contexto. |
| F06 | Generador SBOM y SCA → SBOM firmado | Publicación de SBOM | componentes, versiones, firma | 🔒 interno | El SBOM se firma y se asocia al artefacto |
| F07 | Generador SBOM y SCA → Base de vulnerabilidades | Consulta de base | cve, explotación conocida | 🔒 interno | Se usa la versión vigente de la base |
| F02 | Generador SBOM y SCA → Backlog y gate | SBOM CycloneDX y hallazgo | bom_ref, purl, finding_ref, reachability | 🔒 interno | El gate evalúa política contextual y excepción; «desconocido» no equivale a «no explotable». |
| F08 | Backlog y gate → Excepción con vencimiento | Consulta de excepción | cve, componente, vencimiento | 🔒 interno | Una excepción vencida bloquea |
| F03 | Generador SBOM y SCA → Repositorio y lockfile | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Generador SBOM y SCA → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"component": "libreria-x", "dependency_scope": "transitive", "lock_digest": "sha256:<redacted>", "bom_ref": "pkg:lab/libreria-x@1.0", "reachability": "unknown"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Archivo de bloqueo obligatorio | `requerido` | Generador SBOM y SCA | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-2 Baseline Configuration: la guía dice que las líneas base «serve as a basis for future builds, releases, or changes to systems»; el control no menciona archivos de bloqueo ni dependencias, de modo que la cobertura es parcial (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Fuentes permitidas explícitas | `explícitas` | Generador SBOM y SCA | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-3 Supply Chain Controls and Processes: establecer procesos para identificar y atender debilidades de la cadena de suministro y aplicar controles contra sus riesgos; no trata listas de fuentes de paquetes, de modo que la cobertura es parcial (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [Open Security Architecture SP-028](https://www.opensecurityarchitecture.org/patterns/sp-028/) · T-DSO-011 Dependency Confusion and Typosquatting Attacks, que OSA asocia a los controles SR-03, SR-04, CM-07 y SI-07; es un mapeo de amenaza a controles y no una cláusula; contrastada con la copia local de la tarjeta | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Alcance del inventario | `dependencias declaradas y transitivas` | Generador SBOM y SCA | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-8 System Component Inventory: el inventario «Includes all components within the system» y «Accurately reflects the system»; la guía menciona los números de versión del software; el control no menciona dependencias transitivas. SR-4(4) Supply Chain Integrity, Pedigree: para software incluye la composición del código abierto y propietario, con la versión del componente en un momento dado (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [CycloneDX](https://cyclonedx.org/specification/overview/) · Specification Overview, «Dependencies»: «The dependency graph is capable of representing both direct and transitive relationships.»; el formato puede representar el árbol transitivo, pero no obliga a hacerlo; contrastada con el texto de la especificación | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · Logging Cheat Sheet, «Data to exclude»: «The following should usually not be recorded directly in the logs, but instead should be removed, masked, sanitized, hashed, or encrypted», con access tokens, authentication passwords, database connection strings y encryption keys and other primary secrets entre los datos listados; la hoja dice «usually» y el patrón lo exige siempre; contrastada con el texto fuente de OWASP; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3 Content of Audit Records (el registro establece tipo de evento, cuándo, dónde, fuente, resultado e identidad); respalda los campos que sí se registran, no la exclusión de credenciales (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Huella verificada en la instalación | `hash del bloqueo verificado antes de instalar` | Generador SBOM y SCA | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7 Software, Firmware, and Information Integrity: «Employ integrity verification tools to detect unauthorized changes to the following software, firmware, and information»; la guía incluye los hashes criptográficos entre los mecanismos. SR-4(3) Validate as Genuine and Not Altered: validar que el componente recibido es genuino y no fue alterado; la guía menciona «cryptographic hash verifications or digital signatures». Un hash registrado en el bloqueo detecta una alteración, no prueba quién publicó el paquete (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| SBOM firmado y asociado al artefacto | `firmado y vinculado al artefacto` | Generador SBOM y SCA | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7 Software, Firmware, and Information Integrity: detectar cambios no autorizados en software, firmware e información; que un SBOM sea información en ese sentido es lectura del patrón, SI-7 no menciona inventarios. SR-4 Provenance: documentar y mantener la procedencia de los componentes y de los datos asociados. Ninguno exige firmar un SBOM; CM-14 Signed Components pide la firma de los componentes que se instalan, no la del inventario. La firma y el vínculo con el artefacto son criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Vigencia de la base de vulnerabilidades | `actualizada antes de cada evaluación` | Generador SBOM y SCA | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-5 Vulnerability Monitoring and Scanning: «Employ vulnerability monitoring tools that include the capability to readily update the vulnerabilities to be scanned»; RA-5(2) Update Vulnerabilities to Be Scanned: actualizarlas con la frecuencia que defina la organización. El control no fija la frecuencia ni la edad máxima aceptable; las define el dueño (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Tratamiento de lo desconocido | `no se asume no explotable` | Backlog y gate | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Vencimiento de la excepción | `con dueño y fecha de vencimiento` | Backlog y gate | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
<!-- /atlas:parametros -->

### Parámetros sin fundamento normativo

Dos valores siguen como hipótesis de laboratorio porque ninguna de las fuentes leídas fija un criterio para ellos. Lo decide el dueño del patrón.

| Parámetro | Valor | Qué se buscó sin éxito |
|---|---|---|
| Tratamiento de lo desconocido | `no se asume no explotable` | NIST RA-5 pide analizar los resultados y remediar según una evaluación de riesgo; CycloneDX describe la explotabilidad y el estado «unknown» de la completitud de una composición. Ninguno dice cómo decide un gate ante una alcanzabilidad desconocida |
| Vencimiento de la excepción | `con dueño y fecha de vencimiento` | NIST CA-5 (plan de acción y de hitos) documenta acciones de remediación y no trata excepciones con fecha; RA-5 no las menciona |

El resto de los parámetros tiene una cláusula contrastada. Cuando la cláusula solo cubre el objetivo y no la técnica (archivo de bloqueo, fuentes permitidas, firma del SBOM), la propia cita lo dice y el valor sigue siendo criterio del patrón.

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Archivo de bloqueo obligatorio | `requerido` | el build falla si falta el archivo de bloqueo con versiones y huellas | Las versiones cambian entre builds sin que nadie lo vea. | Actualizar versiones exige un proceso explícito (automatizado). | V01 |
| Fuentes permitidas explícitas | `explícitas` | solo se resuelven paquetes de repositorios permitidos; los nombres internos no se resuelven en repositorios públicos | Un paquete malicioso con un nombre interno se instala. | Una lista rígida retrasa probar librerías nuevas. | V02 |
| Alcance del inventario | `dependencias declaradas y transitivas` | el inventario cubre el árbol completo, con versión resuelta y huella | Dependencias indirectas invisibles. | Inventarios muy detallados generan ruido; se priorizan por alcanzabilidad. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Huella verificada en la instalación | `hash del bloqueo verificado antes de instalar` | cada paquete se instala solo si su hash coincide con el del archivo de bloqueo; una diferencia detiene el build | Un paquete alterado o republicado con la misma versión se instala sin que nadie lo note. | Un registro que republica un artefacto con otro hash rompe el build; se revisa el cambio antes de actualizar el bloqueo. | V05 |
| SBOM firmado y asociado al artefacto | `firmado y vinculado al artefacto` | el SBOM se firma al generarlo y se vincula al artefacto por su resumen; el gate verifica la firma y el vínculo antes de usarlo | Un SBOM alterado o de otro artefacto oculta un componente vulnerable. | Gestionar claves y verificar firmas añade pasos al pipeline; una clave perdida bloquea las publicaciones. | V06 |
| Vigencia de la base de vulnerabilidades | `actualizada antes de cada evaluación` | el análisis usa una base actualizada antes de evaluar; si la base supera la edad máxima que fija el dueño, el resultado se marca no concluyente | Un componente con un aviso reciente sale como «sin hallazgos». | Si la fuente de la base cae, los builds quedan bloqueados o con resultado no concluyente. | V07 |
| Tratamiento de lo desconocido | `no se asume no explotable` | un hallazgo con alcanzabilidad o explotabilidad desconocida no se descarta: el gate lo bloquea o lo escala a revisión | Un hallazgo sin contexto se descarta y una librería explotada llega a producción. | Más hallazgos para revisar; sin priorización, el equipo ignora el gate. | V08 |
| Vencimiento de la excepción | `con dueño y fecha de vencimiento` | toda excepción registra dueño y fecha de vencimiento; al vencer, el gate vuelve a bloquear | Una excepción sin vencimiento deja pasar una vulnerabilidad de forma indefinida. | Renovar excepciones consume tiempo de revisión; el plazo lo fija el dueño según el riesgo. | V09 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Generador SBOM y SCA | [Parámetros del componente](config.yaml) | [Archivo de bloqueo obligatorio](Validacion.md#v01)<br>[Fuentes permitidas explícitas](Validacion.md#v02)<br>[Alcance del inventario](Validacion.md#v03)<br>[Huella verificada en la instalación](Validacion.md#v05)<br>[SBOM firmado y asociado al artefacto](Validacion.md#v06)<br>[Vigencia de la base de vulnerabilidades](Validacion.md#v07) |
| Backlog y gate | [Parámetros del componente](config.yaml) | [Tratamiento de lo desconocido](Validacion.md#v08)<br>[Vencimiento de la excepción](Validacion.md#v09) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado sin conexión el 2026-12-22: 24 verificaciones pasan. En una copia con siete valores relajados (`lockfile`, `hash_verification`, `source_allowlist`, `sbom_signed`, `db_update`, `unknown_reachability` y `require_expiry`), siete fallan. |

Los nueve casos de [Validacion.md](Validacion.md) son guías manuales en un laboratorio autorizado. Ninguno se escribió como prueba automática: necesitan un gestor de paquetes, un registro, un firmador y un gate reales, y el patrón no define cuáles. No se ejecutó nada contra un entorno real.


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Aviso nuevo sobre un componente: buscar en los inventarios; no esperar al próximo build.
- Hallazgo sin contexto: se trata con cautela; no se descarta por falta de información.
- Fuente externa caída: usar un espejo interno aprobado; no abrir otras fuentes.

## Riesgo residual y límites

- **Autenticidad de la fuente:** el hash del bloqueo detecta que un paquete cambió; no prueba quién lo publicó ni que la primera versión revisada fuera legítima. SI-7(15) y CM-14 (firma de componentes) quedan fuera del patrón.
- **Fuente de la base de vulnerabilidades:** el patrón exige una base vigente (F07), pero no autentica su origen. Una base suplantada produciría el mismo resultado limpio falso.
- **Clave de firma del SBOM:** el patrón exige firmar y vincular el SBOM, y no trata la gestión de la clave ni la confianza en el certificado.
- **Alcanzabilidad:** el patrón decide con ella, pero no define cómo se calcula; depende de la herramienta de análisis.
- **Corrección de las vulnerabilidades y seguridad del pipeline:** fuera de alcance, según la ficha.
- **Excepciones:** el plazo máximo lo fija el dueño; el patrón no lo fija.
- **Uso del OWASP Cheat Sheet Series como fuente:** decisión abierta del programa ([ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md)). Solo lo usa «Datos excluidos del registro»; sin su aprobación, ese parámetro queda apoyado solo en AU-3, que no cubre la exclusión.
- **Marcos:** NIST SP 800-53 se contrastó con el catálogo OSCAL 5.2.0, CycloneDX con su página de especificación y la hoja de OWASP con su texto, el 2026-12-22. OWASP API Security no aplica a este patrón. Una revisión independiente de las citas fue aprobada el 2026-12-22 ([informe](../../../../.atlas/decisiones/evidencia/ola-07/revisiones/2026-12-22-014226-review.md)).
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real.

## Adopción

1. Exigir archivo de bloqueo.
2. Generar el SBOM en cada build.
3. Decidir con alcanzabilidad.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-2, CM-8, SR-3, SR-4 (con SR-4(3) y SR-4(4)), SI-7, RA-5 (con RA-5(2)) y AU-3. Texto y guía contrastados con el catálogo OSCAL 5.2.0. CM-2, SR-3 y la firma del SBOM tienen cobertura parcial, dicho en cada cita.
- [CycloneDX, Specification Overview](https://cyclonedx.org/specification/overview/): el grafo de dependencias puede representar relaciones directas y transitivas.
- [OWASP Cheat Sheet Series, Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): datos que no deben registrarse.
- [OSA SP-028 Secure DevOps Pipeline](../../../../osa/patterns/sp-028.md): amenazas T-DSO-001 (dependencia comprometida), T-DSO-004 (alteración de artefactos) y T-DSO-011 (confusión de dependencias y typosquatting); controles críticos CM-14, RA-05, SI-07, SR-03 y SR-04. Correspondencia: T-DSO-011 con «Fuentes permitidas explícitas» (V02), T-DSO-001 y T-DSO-004 con «Huella verificada en la instalación» (V05) y «SBOM firmado y asociado al artefacto» (V06). [OSA SP-038](../../../../osa/patterns/sp-038.md): T-VM-005 (componente de terceros vulnerable) con CM-08, RA-05 y SR-03. OSA no trata las excepciones con vencimiento ni el tratamiento de lo desconocido de este patrón. Los controles CM-14 y SR-04 de OSA no se usan como parámetros.

Mapeos orientativos; no equivalencia normativa. Current/Target/GAP corporativos no establecidos.
