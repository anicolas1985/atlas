# Verificación de provenance de build

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución contra entornos reales. Antes de desplegar se comprueba que el artefacto lo construyó un constructor permitido a partir del código esperado, y se usa su digest.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-22, citas leídas contra la fuente por un agente (tanda 5 de la ola 1); revisión independiente aprobada (v3, 2026-12-22; [revisión](../../../../.atlas/decisiones/evidencia/ola-07/revisiones/2026-12-22-031103-review.md)); sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Attestation firmada, identidad del constructor, firma de la procedencia, repositorio y parámetros esperados, coincidencia de digest y decisión de promoción |
| Fuera de alcance | Firma de artefactos (otro patrón) y gestión de dependencias |

## Aplicabilidad

**Úsalo cuando:** no se puede demostrar quién construyó un artefacto ni a partir de qué código.

**No lo uses (o adáptalo) cuando:** la procedencia ya se verifica automáticamente en cada despliegue.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un desarrollador construye en su portátil una imagen con una corrección urgente y la sube al registro con el nombre de producción. Funciona, pero incluye una dependencia sin revisar y nadie puede reconstruir de dónde salió.

**La idea.** El constructor aislado genera una declaración firmada de procedencia con el digest, el código fuente y su identidad. Un verificador la valida contra una lista de constructores permitidos y comprueba que el digest coincide con el artefacto; el desplegador usa ese digest, no una etiqueta.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El constructor aislado produce el artefacto**

Construye desde un commit conocido y emite un registro de procedencia (SLSA).

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph BLD["Constructor aislado<br/>&nbsp;"]
  A["👤 Constructor aislado<br/>produce la declaración"]
 end
 subgraph VER["Registro y verificador de provenance<br/>&nbsp;"]
  B["🛡️ Registro y verificador de provenance<br/>firma, constructor, sujeto"]
 end
 A -->|"F01 · declaración de procedencia"| B
 B -->|"F03 · resultado"| A
 style BLD fill:#f0fdfa,stroke:#0d9488,stroke-width:1.5px,color:#1f2937
 style VER fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Constructor aislado → Registro y verificador de provenance | Declaración firmada y digest | subject_digest, builder_id, source_repo, source_commit, build_type, external_parameters | 🔒 interno | El verificador comprueba firma, identidad del constructor, sujeto, repositorio, tipo de build y parámetros externos contra lo esperado. |
| F03 | Registro y verificador de provenance → Constructor aislado | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se firma la procedencia**

El registro lo firma la identidad del builder, no el desarrollador.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph BLD["Constructor aislado<br/>&nbsp;"]
  A["👤 Constructor aislado<br/>produce la declaración"]
  FIR[("✍️ Firma de provenance<br/>identidad del builder")]
 end
 A -->|"F05 · firmar la procedencia 🔒"| FIR
 style BLD fill:#f0fdfa,stroke:#0d9488,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Constructor aislado → Firma de provenance | Firma de provenance | digest, commit, builder | 🔒 confidencial | La firma la produce la cuenta de servicio del constructor; los pasos definidos por el usuario no acceden a la clave. |

**3. El control verifica antes de desplegar**

Compara el registro con la política esperada y bloquea cualquier diferencia.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph VER["Registro y verificador de provenance<br/>&nbsp;"]
  B["🛡️ Registro y verificador de provenance<br/>firma, constructor, sujeto"]
  POL[/"📜 Política esperada<br/>repositorio · builder · parámetros"/]
 end
 subgraph CTR["Control de despliegue<br/>&nbsp;"]
  C[("⚙️ Control de despliegue<br/>solo digest comprobado")]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F06 · contrastar con lo esperado"| POL
 B -->|"F02 · decisión de promoción"| C
 B -.->|"F04 · decisión y correlación"| L
 style VER fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style CTR fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Registro y verificador de provenance → Política esperada | Comprobación de política | repositorio, builder, parámetros | 🔒 interno | Cualquier diferencia con el repositorio, el tipo de build o los parámetros esperados bloquea; lo no reconocido se rechaza. |
| F02 | Registro y verificador de provenance → Control de despliegue | Decisión de promoción por digest | artifact_digest, provenance_ref, decision | 🔒 interno | El desplegador solo usa un digest comprobado y no confía en etiquetas mutables. |
| F04 | Registro y verificador de provenance → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🧪 Aislado / recuperación · 🟧 Borde · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F06 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Constructor aislado<br/>produce la declaración
 participant n_FIR as ✍️ Firma de provenance<br/>identidad del builder
 participant n_B as 🛡️ Registro y verificador de provenance<br/>firma, constructor, sujeto
 participant n_POL as 📜 Política esperada<br/>repositorio · builder · parámetros
 participant n_C as ⚙️ Control de despliegue<br/>solo digest comprobado
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. El constructor aislado produce el artefacto
 n_A->>n_B: F01 · declaración de procedencia
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_A,n_FIR: 2. Se firma la procedencia
 n_A->>n_FIR: F05 · firmar la procedencia 🔒
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. El control verifica antes de desplegar
 n_B->>n_POL: F06 · contrastar con lo esperado
 n_B->>n_C: F02 · decisión de promoción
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
 subgraph S1["1 · Construir con identidad"]
  direction TB
  sp1[" "]:::sep
  c1_1["Lista explícita de constructores"]:::ctl
  c1_2["Clave de firma fuera del alcance del build"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Declarar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Procedencia obligatoria"]:::ctl
  c2_2["Firma de la procedencia verificada"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Comparar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Coincidencia de digest"]:::ctl
  c3_2["Repositorio fuente esperado"]:::ctl
  c3_3["Parámetros externos no reconocidos"]:::ctl
  c3_4["Expectativas con control de dos partes"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3 ~~~ c3_4
 end
 subgraph S4["4 · Registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Declaración conservada con la decisión"]:::ctl
  c4_2["Detalle de error al origen"]:::ctl
  c4_3["Campos mínimos del registro"]:::ctl
  c4_4["Datos excluidos del registro"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3 ~~~ c4_4
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c3_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un constructor no autorizado produce el artefacto"]:::amen
  g1_2["La declaración pertenece a otro artefacto"]:::amen
  g1_3["La declaración se altera tras la construcción"]:::amen
  g1_4["Un paso de build firma procedencia falsa"]:::amen
  g1_5["Se construye desde un fork o con parámetros inyectados"]:::amen
  g1_6["Una sola cuenta cambia lo esperado"]:::amen
  g1_7["Se promueve un artefacto sin declaración"]:::amen
  g1_8["No se puede reconstruir el origen"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8
 end
 subgraph G2["Fundamentos (NIST con OSCAL 5.2.0; SLSA y OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["SLSA v1.2 · Verificar artefactos"]:::fund
  g2_2["SLSA v1.2 · Requisitos de construcción"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SR-4"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · SI-7"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_7["OWASP Logging · Data to exclude"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Construir con identidad** — _¿Quién construye?_<br>Si falla: artefactos de origen desconocido o procedencia falsificable.
- **2 · Declarar** — _¿Hay procedencia?_<br>Si falla: sin origen o con una firma que nadie comprobó.
- **3 · Comparar** — _¿La declaración es de este artefacto?_<br>Si falla: declaración reutilizada, de un fork o con parámetros inyectados.
- **4 · Registrar** — _¿Qué se promovió?_<br>Si falla: sin trazabilidad o con detalle filtrado.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Construir con identidad | Lista explícita de constructores | [Validacion.md#v01](Validacion.md#v01) |
|  | Clave de firma fuera del alcance del build | [Validacion.md#v06](Validacion.md#v06) |
| 2 · Declarar | Procedencia obligatoria | [Validacion.md#v02](Validacion.md#v02) |
|  | Firma de la procedencia verificada | [Validacion.md#v05](Validacion.md#v05) |
| 3 · Comparar | Coincidencia de digest | [Validacion.md#v03](Validacion.md#v03) |
|  | Repositorio fuente esperado | [Validacion.md#v07](Validacion.md#v07) |
|  | Parámetros externos no reconocidos | [Validacion.md#v08](Validacion.md#v08) |
|  | Expectativas con control de dos partes | [Validacion.md#v09](Validacion.md#v09) |
| 4 · Registrar | Declaración conservada con la decisión | [Validacion.md#v10](Validacion.md#v10) |
|  | Detalle de error al origen | [Validacion.md#v11](Validacion.md#v11) |
|  | Campos mínimos del registro | [Validacion.md#v12](Validacion.md#v12) |
|  | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Un constructor no autorizado produce el artefacto](Validacion.md#v01) · [La declaración pertenece a otro artefacto](Validacion.md#v03) · [La declaración se altera tras la construcción](Validacion.md#v05) · [Un paso de build firma procedencia falsa](Validacion.md#v06) · [Se construye desde un fork o con parámetros inyectados](Validacion.md#v07) · [Una sola cuenta cambia lo esperado](Validacion.md#v09) · [Se promueve un artefacto sin declaración](Validacion.md#v02) · [No se puede reconstruir el origen](Validacion.md#v10)

**Fundamentos (NIST con OSCAL 5.2.0; SLSA y OWASP con su texto):** [SLSA v1.2 · Verificar artefactos](README.md#estándares-y-fundamentos-técnicos) · [SLSA v1.2 · Requisitos de construcción](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SR-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [OWASP Logging · Data to exclude](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | S · Suplantación | Un paso de build comprometido firma procedencia falsa con la identidad del constructor | Clave de firma inaccesible a los pasos del usuario | Clave de firma fuera del alcance del build | [V06](Validacion.md#v06) | guía manual, no ejecutado |
| F01 | S · Suplantación | Un constructor no autorizado produce el artefacto | Lista explícita de constructores | Lista explícita de constructores | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | T · Manipulación | La declaración pertenece a otro artefacto | Coincidencia del digest | Coincidencia de digest | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F01 | T · Manipulación | La declaración se altera tras la construcción o la firma otra identidad | Verificación de la firma contra raíces de confianza | Firma de la procedencia verificada | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F06 | T · Manipulación | Se acepta un artefacto construido desde un fork u otra fuente no oficial | Comparar con el repositorio fuente canónico | Repositorio fuente esperado | [V07](Validacion.md#v07) | guía manual, no ejecutado |
| F06 | T · Manipulación | Un parámetro externo inyectado o un tipo de build distinto cambia la construcción | Rechazar lo no reconocido | Parámetros externos no reconocidos | [V08](Validacion.md#v08) | guía manual, no ejecutado |
| F06 | T · Manipulación | Una sola cuenta cambia lo esperado y legitima un artefacto malicioso | Control de dos partes sobre los cambios de la política esperada | Expectativas con control de dos partes | [V09](Validacion.md#v09) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Se promueve un artefacto sin declaración | Procedencia obligatoria | Procedencia obligatoria | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | R · Repudio | No se puede reconstruir el origen | Declaración conservada con la decisión | Declaración conservada con la decisión | [V10](Validacion.md#v10) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Código de motivo genérico al origen; detalle solo en el registro | Detalle de error al origen | [V11](Validacion.md#v11) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión con campos mínimos | Campos mínimos del registro | [V12](Validacion.md#v12) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) por flujo.** F01 (constructor a verificador), F02 (verificador a control de despliegue), F03 (respuesta al constructor) y F04 (verificador a registro) cruzan límites de zona. F05 y F06 tienen ambos extremos en la misma zona y se analizan por un criterio distinto del cruce: F05 (constructor a firma de provenance) lleva `digest, commit, builder`, que no es un secreto: se analiza como excepción declarada del patrón porque es el flujo que pide la firma de la procedencia, y la clave de firma no viaja por él sino que la usa el servicio de firma; F06 es administrativo (la política esperada define en qué se confía; quien la cambia decide qué se acepta). Ningún flujo queda sin análisis STRIDE y la única excepción declarada es F05.

**Qué cubre cada fila nueva y por qué no se solapan.** F01 tiene tres filas con parámetros y casos distintos: la lista de constructores (V01, quién construyó), el digest (V03, para qué artefacto es la declaración) y la firma (V05, si la declaración se alteró o la firmó otra identidad). F06 tiene tres filas: el repositorio (V07), los parámetros y el tipo de build (V08) y quién puede cambiar lo esperado (V09).

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Constructor aislado → Firma de provenance | Firma de provenance | digest, commit, builder | 🔒 confidencial | La firma la produce la cuenta de servicio del constructor; los pasos definidos por el usuario no acceden a la clave. |
| F01 | Constructor aislado → Registro y verificador de provenance | Declaración firmada y digest | subject_digest, builder_id, source_repo, source_commit, build_type, external_parameters | 🔒 interno | El verificador comprueba firma, identidad del constructor, sujeto, repositorio, tipo de build y parámetros externos contra lo esperado. |
| F06 | Registro y verificador de provenance → Política esperada | Comprobación de política | repositorio, builder, parámetros | 🔒 interno | Cualquier diferencia con el repositorio, el tipo de build o los parámetros esperados bloquea; lo no reconocido se rechaza. |
| F02 | Registro y verificador de provenance → Control de despliegue | Decisión de promoción por digest | artifact_digest, provenance_ref, decision | 🔒 interno | El desplegador solo usa un digest comprobado y no confía en etiquetas mutables. |
| F03 | Registro y verificador de provenance → Constructor aislado | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Registro y verificador de provenance → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"subject_digest": "sha256:<redacted>", "builder_id": "builder-lab", "source_repo": "https://git.example.invalid/lab/app", "source_commit": "abc123", "build_type": "ci", "external_parameters": {"workflow": "build.yml"}}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Lista explícita de constructores | `explícita` | Registro y verificador de provenance | [SLSA v1.2](https://slsa.dev/spec/v1.2/verifying-artifacts) · Verificar artefactos, «How to verify»: la verificación «SHOULD include» comprobar que la identidad del constructor es una de las del mapa de constructores confiables hacia nivel SLSA; en el paso 1 se configuran las raíces de confianza, es decir, las identidades de constructor reconocidas y el nivel máximo hasta el que se confía en cada una. SLSA no dice quién administra la lista ni que el constructor deba estar aislado: eso es criterio del patrón (contrastada con el texto de SLSA v1.2) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Procedencia obligatoria | `requerida` | Control de despliegue | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-4 Provenance pide «Document, monitor, and maintain valid provenance» de los sistemas y componentes definidos por la organización. No dice que un despliegue deba rechazar un artefacto sin declaración: esa regla es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [SLSA v1.2](https://slsa.dev/spec/v1.2/build-requirements) · Requisitos de construcción, «Provenance Exists»: el proceso de construcción MUST generar procedencia que identifique el paquete de salida por su digest criptográfico; la sección de responsabilidades del productor, «Distribute provenance», dice que el productor MUST distribuirla a los consumidores. Ninguno de los tres textos obliga al consumidor a rechazar lo que no la trae (contrastada con el texto de SLSA v1.2) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Coincidencia de digest | `requerida` | Registro y verificador de provenance | [SLSA v1.2](https://slsa.dev/spec/v1.2/verifying-artifacts) · Verificar artefactos, paso 1: hay que verificar que el «subject» de la declaración coincide con el digest del artefacto en cuestión; la página lo presenta como mitigación de las amenazas E, F, G y H según el nivel y el lugar de la verificación (contrastada con el texto de SLSA v1.2); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7 Software, Firmware, and Information Integrity pide emplear herramientas de verificación de integridad para detectar cambios no autorizados; la guía nombra los hashes criptográficos. No habla de declaraciones de procedencia (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [OWASP Cheat Sheet Series, Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · «Data to exclude»: «The following should usually not be recorded directly in the logs, but instead should be removed, masked, sanitized, hashed, or encrypted», con access tokens, authentication passwords, database connection strings y encryption keys and other primary secrets entre los datos listados; la hoja dice «usually» y el patrón lo exige siempre; contrastada con el texto fuente de OWASP; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3 Content of Audit Records: define qué debe contener un registro de auditoría; no trata la exclusión de credenciales (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Firma de la procedencia verificada | `verificada contra raíces de confianza` | Registro y verificador de provenance | [SLSA v1.2](https://slsa.dev/spec/v1.2/verifying-artifacts) · Verificar artefactos, paso 1: hay que verificar la firma del sobre de la declaración con las raíces de confianza y obtener la lista de claves públicas reconocidas; es el control de la amenaza F (alteración tras la construcción). Requisitos de construcción, «Provenance is Authentic» (L2): los consumidores MUST poder validar la autenticidad para comprobar la firma y que la declaración no se alteró tras la construcción (contrastada con el texto de SLSA v1.2) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Clave de firma fuera del alcance del build | `inaccesible a los pasos del usuario` | Firma de provenance | [SLSA v1.2](https://slsa.dev/spec/v1.2/build-requirements) · Requisitos de construcción, «Provenance is Unforgeable» (L3): el material secreto con que se autentica la procedencia, por ejemplo la clave de firma, MUST guardarse en un sistema de gestión adecuado y ser accesible solo para la cuenta de servicio del constructor, y MUST NOT ser accesible al entorno que ejecuta los pasos definidos por el usuario. La exigencia es de L3; elegir L3 es decisión del patrón (contrastada con el texto de SLSA v1.2) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Repositorio fuente esperado | `canónico` | Registro y verificador de provenance | [SLSA v1.2](https://slsa.dev/spec/v1.2/verifying-artifacts) · Verificar artefactos, paso 2: se SHOULD comparar la procedencia con valores esperados al menos para la identidad del constructor, el repositorio fuente canónico, el buildType y los externalParameters; el repositorio canónico sirve «to prevent an adversary from building from an unofficial fork (or other disallowed source)» (contrastada con el texto de SLSA v1.2) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Parámetros externos no reconocidos | `rechazar` | Registro y verificador de provenance | [SLSA v1.2](https://slsa.dev/spec/v1.2/verifying-artifacts) · Verificar artefactos, pasos 1 y 2: «Any unrecognized externalParameters SHOULD cause verification to fail», y las herramientas SHOULD rechazar campos no reconocidos en externalParameters; es aceptable permitir un rango de valores si todo el rango es seguro, y el buildType debe coincidir con lo esperado (contrastada con el texto de SLSA v1.2) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Expectativas con control de dos partes | `dos partes` | Registro y verificador de provenance | [SLSA v1.2](https://slsa.dev/spec/v1.2/verifying-artifacts) · Verificar artefactos, «Forming Expectations», modelo «Defined by producer»: «there SHOULD be some protection against an adversary unilaterally modifying them»; el ejemplo es que los cambios requieran control de dos partes o que los consumidores acepten cada cambio. SLSA lo dice para ese modelo; el patrón no elige modelo y el valor «dos partes» es una de las opciones del ejemplo (contrastada con el texto de SLSA v1.2) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Declaración conservada con la decisión | `digest y referencia de la declaración` | Control de despliegue | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-4 Provenance: la guía define la procedencia como la cronología del origen, desarrollo, propiedad, ubicación y cambios de un componente, y pide métodos para documentar, monitorear y mantener líneas base de procedencia válidas. No dice qué campos debe guardar un registro de despliegue (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Detalle de error al origen | `genérico` | Registro y verificador de provenance | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11 Error Handling pide generar mensajes de error que den la información necesaria para acciones correctivas sin revelar información explotable, y revelarlos solo a los destinatarios definidos; la guía dice que los mensajes pueden ser un canal encubierto. No dice qué tan genérico debe ser el código del rechazo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
| Campos mínimos del registro | `marca de tiempo, correlación, sujeto, decisión, motivo y versión de política` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3 Content of Audit Records: el registro debe establecer qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de las personas, sujetos u objetos asociados. Los seis campos del patrón cubren cuándo (marca de tiempo), resultado (decisión y motivo) e identidad del sujeto; la correlación y la versión de política son criterio del patrón y AU-3 no los nombra (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
<!-- /atlas:parametros -->

### Parámetros sin fundamento normativo

| Parámetro | Valor | Qué se buscó y qué falta |
|---|---|---|
| Lista explícita de constructores | `explícita` | SLSA pide comparar la identidad del constructor con las raíces de confianza configuradas. No dice que la lista la administre una persona concreta ni que el constructor deba estar aislado: «en entornos aislados» es criterio del patrón |
| Procedencia obligatoria | `requerida` | SR-4 pide documentar, monitorear y mantener procedencia válida; SLSA pide que el constructor la genere y el productor la distribuya. Ninguno dice que el despliegue deba rechazar un artefacto sin ella |
| Coincidencia de digest | `requerida` | SLSA lo pide expresamente (el sujeto de la declaración debe coincidir con el digest del artefacto). SI-7 cubre la verificación de integridad en general |
| Firma de la procedencia verificada | `verificada contra raíces de confianza` | SLSA pide verificar la firma del sobre con las raíces de confianza. El valor concreto (rechazar antes de leer el contenido) es criterio del patrón |
| Clave de firma fuera del alcance del build | `inaccesible a los pasos del usuario` | SLSA lo exige en el nivel L3 de construcción. Elegir L3 como meta es decisión del patrón; SLSA no cubre una amenaza interna en la propia plataforma de construcción (lo dice su página de verificación) |
| Repositorio fuente esperado | `canónico` | SLSA lo pide como campo a comparar (SHOULD). Cómo se forma la expectativa (primer uso, definida por el productor o definida en la fuente) no la elige el patrón |
| Parámetros externos no reconocidos | `rechazar` | SLSA dice que lo no reconocido SHOULD provocar el rechazo. La lista de valores aceptables por parámetro la define el dueño del paquete |
| Expectativas con control de dos partes | `dos partes` | SLSA lo menciona como ejemplo de protección contra la modificación unilateral, en el modelo «definido por el productor». Fuera de ese modelo no hay cláusula, y el patrón no lo elige |
| Declaración conservada con la decisión | `digest y referencia de la declaración` | SR-4 pide mantener procedencia válida. No dice qué campos guarda un registro de despliegue ni por cuánto tiempo |
| Detalle de error al origen | `genérico` | SI-11 pide no revelar información explotable y dar la necesaria para corregir. Qué tan genérico es el código de motivo es criterio del patrón y queda en tensión con «la información necesaria para acciones correctivas» |
| Datos excluidos del registro | `credenciales y tokens` | La hoja de Logging dice «usually» y el patrón lo exige siempre; AU-3 no trata la exclusión de credenciales |
| Campos mínimos del registro | seis campos | AU-3 pide tipo de evento, cuándo, dónde, fuente, resultado e identidad. El patrón no registra «dónde» ni «fuente» como campos propios; la correlación y la versión de política no están en AU-3 |

Ningún parámetro queda como hipótesis pura: cada uno tiene una cláusula leída que respalda la práctica, con la cobertura parcial dicha en la cita. El valor concreto es siempre criterio del patrón.

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Lista explícita de constructores | `explícita` | solo constructores de una lista de confianza administrada; el aislamiento del constructor es criterio del patrón | Cualquier máquina puede producir artefactos aceptados. | Una lista rígida retrasa incorporar nuevos constructores. | V01 |
| Procedencia obligatoria | `requerida` | no se despliega un artefacto sin una declaración de procedencia verificada | Se despliegan artefactos de origen desconocido. | Exigirla a todo software heredado puede ser inviable; se declara una excepción con vencimiento. | V02 |
| Coincidencia de digest | `requerida` | el sujeto de la declaración debe coincidir exactamente con el digest del artefacto | Una declaración legítima se reutiliza para otro artefacto. | Ninguno relevante; solo exige guardar el digest. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens, claves ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Firma de la procedencia verificada | `verificada contra raíces de confianza` | la firma de la declaración valida contra una identidad reconocida del constructor antes de leer su contenido | Una declaración alterada después de la construcción, o firmada por otro, se acepta. | Rotar la clave de un constructor rompe la verificación hasta actualizar las raíces de confianza. | V05 |
| Clave de firma fuera del alcance del build | `inaccesible a los pasos del usuario` | solo la cuenta de servicio del constructor accede a la clave; los pasos del usuario no la leen ni fijan campos de la declaración, salvo el sujeto | Un paso de build comprometido firma procedencia falsa con la identidad del constructor. | Exige una cuenta de servicio y un almacén de claves propios del constructor. | V06 |
| Repositorio fuente esperado | `canónico` | la declaración debe nombrar el repositorio fuente canónico del paquete; otro repositorio o fork se rechaza | Un constructor permitido construye código de un fork y la declaración se acepta. | Mover el repositorio exige actualizar la expectativa antes de la publicación. | V07 |
| Parámetros externos no reconocidos | `rechazar` | solo se aceptan el buildType y los externalParameters esperados; un campo no reconocido provoca el rechazo | Un parámetro inyectado cambia el comportamiento de la construcción y la declaración se acepta. | Cada parámetro legítimo nuevo exige actualizar las expectativas; con parámetros que cambian en cada build la verificación es impracticable (SLSA lo toma como señal de un buildType demasiado bajo). | V08 |
| Expectativas con control de dos partes | `dos partes` | cambiar constructores, repositorio o parámetros esperados requiere la aprobación de una segunda persona y queda registrado | Una sola cuenta comprometida cambia lo esperado y legitima un artefacto malicioso. | Más lento incorporar constructores; se compensa con un plazo de atención acordado. | V09 |
| Declaración conservada con la decisión | `digest y referencia de la declaración` | el registro de la decisión guarda el digest y una referencia a la declaración, que sigue recuperable con constructor, repositorio y commit | Tras un incidente no se puede reconstruir de dónde vino lo desplegado. | Conservar declaraciones tiene un costo de almacenamiento y de retención. | V10 |
| Detalle de error al origen | `genérico` | el origen recibe correlación, decisión y un código de motivo del mismo valor para cualquier rechazo; el detalle solo va al registro | El origen aprende qué constructores, digests o repositorios espera el verificador. | Quien construye tiene menos pistas para corregir; se compensa con la correlación y el acceso al registro. | V11 |
| Campos mínimos del registro | `marca de tiempo, correlación, sujeto, decisión, motivo y versión de política` | cada decisión deja un evento con marca de tiempo, correlación, sujeto, decisión, motivo y versión de política | No se puede demostrar qué se decidió ni con qué política. | Más volumen de registro; se acota con retención. | V12 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Registro y verificador de provenance | [Parámetros del componente](config.yaml) | [Lista explícita de constructores](Validacion.md#v01)<br>[Coincidencia de digest](Validacion.md#v03)<br>[Firma de la procedencia verificada](Validacion.md#v05)<br>[Repositorio fuente esperado](Validacion.md#v07)<br>[Parámetros externos no reconocidos](Validacion.md#v08)<br>[Expectativas con control de dos partes](Validacion.md#v09)<br>[Detalle de error al origen](Validacion.md#v11) |
| Control de despliegue | [Parámetros del componente](config.yaml) | [Procedencia obligatoria](Validacion.md#v02)<br>[Declaración conservada con la decisión](Validacion.md#v10) |
| Firma de provenance | [Parámetros del componente](config.yaml) | [Clave de firma fuera del alcance del build](Validacion.md#v06) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos mínimos del registro](Validacion.md#v12) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado sin conexión el 2026-12-22: 29 verificaciones pasan. En copias con un valor relajado cada vez (`provenance.builder_allowlist`, `required`, `digest_match`, `signature`, `signing_key_access`, `source_repo`, `unrecognized_parameters`, `expectations_change`, `deploy.decision_record`, `responses.detail_to_origin`, `audit.exclude` y `audit.fields` con `credentials` o sin los campos mínimos), una regla falla por cada valor, trece en total. |
| [`pruebas/test_verificador_referencia.py`](pruebas/test_verificador_referencia.py) | Escrito a mano, no generado. Implementa un verificador de referencia (firma simulada con HMAC de la biblioteca estándar) y comprueba el criterio de aceptación de V01, V02, V03, V04, V05, V07, V08, V11 y V12: el verificador conforme lo cumple y una variante defectuosa que omite esa comprobación lo incumple. No prueba ningún verificador real ni usa red. | Ejecutado sin conexión el 2026-12-22: 9 pruebas pasan; cada una falla contra su variante defectuosa. |

Los doce casos de [Validacion.md](Validacion.md) son guías para un laboratorio autorizado. V06 (clave de firma), V09 (cambio con dos partes) y V10 (origen reconstruible desde el registro de despliegue) no tienen prueba escrita: necesitan un constructor, un proceso de aprobación y un registro de despliegue reales, y el patrón no define cuáles. Los demás tienen la lógica de aceptación escrita contra un verificador simulado, que no sustituye ejecutarlos contra el verificador real. No se ejecutó nada contra un entorno real.


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_verificador_referencia.py -v   # offline, verificador simulado
```

## Operación y escenarios de fallo

- Verificador no disponible: no se promueve.
- Constructor comprometido: se retira de la lista y se revalida lo producido.
- Artefacto heredado sin procedencia: excepción con vencimiento y plan de reconstrucción.
- Clave de firma sospechosa de exposición: se retira la identidad del constructor de las raíces de confianza, se revalida lo producido con ella y se rota la clave.
- Cambio legítimo de repositorio o de parámetros: se actualiza lo esperado con control de dos partes antes de publicar.

## Riesgo residual y límites

- **Modelo para formar las expectativas:** SLSA describe tres (primer uso, definido por el productor, definido en la fuente). El patrón no elige y la cláusula de dos partes de SLSA se escribe para el segundo; decisión abierta del dueño.
- **Nivel SLSA objetivo:** «Clave de firma fuera del alcance del build» es un requisito de L3. El patrón no fija el nivel objetivo ni cómo se configura el constructor; la elección de L3 queda como hipótesis de laboratorio.
- **Plataforma de construcción comprometida:** SLSA L3 no cubre una amenaza interna en la propia plataforma; el patrón solo reduce el riesgo eligiendo con cuidado las raíces de confianza, sin dictar cómo evaluar una plataforma.
- **Dependencias de la construcción:** SLSA trata la verificación recursiva de `resolvedDependencies` como opcional. El patrón no la verifica; la composición de dependencias es de otro patrón (SBOM).
- **Respuesta genérica y corrección:** el código de motivo único al constructor reduce la filtración y también la información para corregir (SI-11 pide ambas); cuánto detalle se devuelve queda a decisión del dueño.
- **Firma de artefactos:** la firma del artefacto en sí es de otro patrón («Firma y verificación por digest»). Este patrón firma y verifica la declaración de procedencia.
- **Caso V06, V09 y V10:** sin prueba escrita (ver «Scripts de pruebas»).
- **`contrato.json` y `Baseline.md`:** heredados, no se tocaron. Sus V01 a V03 tienen otro significado que los casos de `casos.json`; no se pueden alinear sin romper IDs y enlaces.
- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; SLSA v1.2 («Verifying artifacts» y «Build requirements») y la hoja de Logging de OWASP con su texto, el 2026-12-22. OWASP API Security no aplica a este patrón, que no es una API.
- **Uso del OWASP Cheat Sheet Series como fuente:** decisión abierta del programa ([ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md)). Solo lo usa «Datos excluidos del registro».
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real.

## Adopción

1. Aislar los constructores.
2. Generar y firmar declaraciones.
3. Verificarlas antes de promover.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [SLSA v1.2, Build: Verifying artifacts](https://slsa.dev/spec/v1.2/verifying-artifacts): pasos de verificación (identidad del constructor, firma del sobre, sujeto igual al digest, repositorio canónico, buildType y externalParameters) y «Forming Expectations». Leída el 2026-12-22.
- [SLSA v1.2, Build requirements](https://slsa.dev/spec/v1.2/build-requirements): «Provenance Exists», «Provenance is Authentic» y «Provenance is Unforgeable». Leída el 2026-12-22.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SR-4, SI-7, SI-11 y AU-3. Texto y guía contrastados con el catálogo OSCAL 5.2.0. SR-4 no dice qué hace un despliegue sin procedencia; SI-7 no nombra declaraciones; SI-11 no fija cuán genérico es el código; AU-3 no cubre la exclusión de credenciales. Cobertura parcial dicha en cada cita.
- [OWASP Cheat Sheet Series, Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): datos que no deben registrarse.
- [OSA SP-028 Secure DevOps Pipeline](../../../../osa/patterns/sp-028.md): la tarjeta lista amenazas con sus controles NIST, sin cláusulas. Correspondencia: T-DSO-004 (manipulación del artefacto entre la construcción y el despliegue; SI-07, CM-14, SR-04, SC-08) con «Coincidencia de digest» (V03) y «Firma de la procedencia verificada» (V05); T-DSO-001 y T-DSO-011 (SR-03, SR-04) con «Procedencia obligatoria» (V02), solo en parte (no cubre la confusión de dependencias); T-DSO-002 (exposición de secretos; IA-05, SC-12, SC-28, AU-03) con «Datos excluidos del registro» (V04) y, en parte, con «Clave de firma fuera del alcance del build» (V06); T-DSO-012 (manipulación de evidencia de cumplimiento; AU-02, AU-03, AU-12, SI-07) con «Campos mínimos del registro» (V12). CM-14 (componentes firmados) no se parametriza aquí: es de «Firma y verificación por digest». OSA no trata el repositorio canónico, los parámetros externos ni el control de dos partes: esos tres respaldos son solo de SLSA. Correspondencias orientativas.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
