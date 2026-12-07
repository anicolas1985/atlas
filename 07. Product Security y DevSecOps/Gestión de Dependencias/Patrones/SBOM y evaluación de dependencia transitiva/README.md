# SBOM y evaluación de dependencia transitiva

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Cada build genera un inventario de componentes (SBOM) que incluye las dependencias transitivas, y el gate decide con ese inventario y el contexto de uso.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Fijación de dependencias, fuentes permitidas, generación del inventario y evaluación de vulnerabilidades en el árbol transitivo |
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
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · SBOM y hallazgos"| C
 C -->|"F08 · ¿hay excepción vigente?"| EXC
 B -->|"F03 · resultado"| A
 B -.->|"F04 · decisión y correlación"| L
 style COD fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style CI fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style GAT fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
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

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟨 Gobierno y decisión. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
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
  sp1 ~~~ c1_1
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/Validacion.md#v04" "Abrir en el repositorio" _blank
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
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CM-2"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SR-3"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CM-8"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Fijar** — _¿Qué versión exacta?_<br>Si falla: versiones cambiantes.
- **2 · Limitar la fuente** — _¿De dónde viene?_<br>Si falla: confusión de dependencias.
- **3 · Inventariar** — _¿Qué hay realmente?_<br>Si falla: dependencias invisibles.
- **4 · Registrar** — _¿Qué se decidió?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Fijar | Archivo de bloqueo obligatorio | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Limitar la fuente | Fuentes permitidas explícitas | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Inventariar | Alcance del inventario | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Una versión distinta a la revisada se instala en el build](Validacion.md#v01) · [Un paquete de una fuente no permitida (confusión de dependencias)](Validacion.md#v02) · [Una dependencia resuelta no aparece en el inventario](Validacion.md#v03) · [Un hallazgo sin contexto se descarta](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · CM-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SR-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-8](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Una versión distinta a la revisada se instala en el build | Archivo de bloqueo obligatorio | Archivo de bloqueo obligatorio | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | S · Suplantación | Un paquete de una fuente no permitida (confusión de dependencias) | Fuentes permitidas explícitas | Fuentes permitidas explícitas | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | R · Repudio | Una dependencia resuelta no aparece en el inventario | Inventario del árbol completo | Alcance del inventario | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | Un hallazgo sin contexto se descarta | Decidir con alcanzabilidad; desconocido se trata con cautela | Alcance del inventario | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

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
| Archivo de bloqueo obligatorio | `requerido` | Generador SBOM y SCA | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-2: Baseline Configuration | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Fuentes permitidas explícitas | `explícitas` | Generador SBOM y SCA | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-3: Supply Chain Controls and Processes | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Alcance del inventario | `dependencias declaradas y transitivas` | Generador SBOM y SCA | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-8: System Component Inventory | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Archivo de bloqueo obligatorio | `requerido` | el build falla si falta el archivo de bloqueo con versiones y huellas | Las versiones cambian entre builds sin que nadie lo vea. | Actualizar versiones exige un proceso explícito (automatizado). | V01 |
| Fuentes permitidas explícitas | `explícitas` | solo se resuelven paquetes de repositorios permitidos; los nombres internos no se resuelven en repositorios públicos | Un paquete malicioso con un nombre interno se instala. | Una lista rígida retrasa probar librerías nuevas. | V02 |
| Alcance del inventario | `dependencias declaradas y transitivas` | el inventario cubre el árbol completo, con versión resuelta y huella | Dependencias indirectas invisibles. | Inventarios muy detallados generan ruido; se priorizan por alcanzabilidad. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Generador SBOM y SCA | [Parámetros del componente](config.yaml) | [Archivo de bloqueo obligatorio](Validacion.md#v01)<br>[Fuentes permitidas explícitas](Validacion.md#v02)<br>[Alcance del inventario](Validacion.md#v03) |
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

- Aviso nuevo sobre un componente: buscar en los inventarios; no esperar al próximo build.
- Hallazgo sin contexto: se trata con cautela; no se descarta por falta de información.
- Fuente externa caída: usar un espejo interno aprobado; no abrir otras fuentes.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Exigir archivo de bloqueo.
2. Generar el SBOM en cada build.
3. Decidir con alcanzabilidad.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-2: Baseline Configuration. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SR-3: Supply Chain Controls and Processes. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-8: System Component Inventory. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
