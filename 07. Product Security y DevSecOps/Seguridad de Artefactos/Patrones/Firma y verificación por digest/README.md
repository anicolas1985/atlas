# Firma y verificación por digest

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Solo se despliegan artefactos firmados por una identidad permitida y referidos por digest, de modo que nadie pueda sustituir lo que se construyó.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-22, citas leídas contra la fuente por un agente y revisión independiente de las citas aprobada; sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Revisión independiente de citas por agente: aprobada el 2026-12-22 (tanda 3 de la ola 1, [informe](../../../../.atlas/decisiones/evidencia/ola-07/revisiones/2026-12-22-021601-review.md)); revisión humana pendiente |
| Alcance | Firma en el build, restricción del registro, verificación en admisión y despliegue por digest |
| Fuera de alcance | Construcción del artefacto y gestión de vulnerabilidades |

## Aplicabilidad

**Úsalo cuando:** las imágenes o paquetes se despliegan por etiqueta y cualquiera con acceso al registro podría reemplazarlas.

**No lo uses (o adáptalo) cuando:** ya se verifica firma y digest en la admisión con evidencia.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un atacante con acceso de escritura al registro sube una imagen manipulada con la misma etiqueta `app:stable`. El siguiente despliegue la descarga sin ninguna verificación: la etiqueta es solo un nombre, no una garantía.

**La idea.** El build firma el artefacto con una identidad autorizada y publica por digest. El registro restringe quién puede escribir y, antes de admitir un despliegue, un verificador comprueba firma y digest contra una lista de firmantes permitidos. Las etiquetas mutables no bastan.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El build firma el artefacto**

Firma el digest del artefacto con una clave controlada; el registro guarda artefacto y firma.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph BLD["Build autorizado<br/>&nbsp;"]
  A["👤 Build autorizado<br/>produce y firma"]
  KMS[("🗝️ Clave de firma<br/>KMS o firma sin clave")]
 end
 subgraph REG["Registro y verificador de firma<br/>&nbsp;"]
  B["🛡️ Registro y verificador de firma<br/>firmantes permitidos, digest"]
 end
 A -->|"F05 · firmar digest 🔒"| KMS
 A -->|"F01 · artefacto firmado"| B
 B -->|"F03 · resultado"| A
 style BLD fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style REG fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Build autorizado → Clave de firma | Operación de firma | digest, identidad del build | 🔒 confidencial | Solo el build autorizado puede firmar |
| F01 | Build autorizado → Registro y verificador de firma | Publicación OCI con firma | image, digest, signer | 🔒 interno | El registro restringe quién publica; el verificador valida firma y digest contra la identidad permitida. |
| F03 | Registro y verificador de firma → Build autorizado | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. El verificador comprueba**

Verifica firma, firmante y digest contra la política de firmantes aceptados.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph REG["Registro y verificador de firma<br/>&nbsp;"]
  B["🛡️ Registro y verificador de firma<br/>firmantes permitidos, digest"]
  TRA[/"📜 Transparencia de firmas"/]
 end
 B -.->|"F06 · registrar la firma"| TRA
 style REG fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Registro y verificador de firma → Transparencia de firmas | Registro de transparencia | digest, firma | 🔒 interno | La firma queda en un registro público o inmutable |

**3. La admisión decide**

El despliegue solo admite artefactos con firma válida de un firmante permitido, por digest y no por etiqueta.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph REG["Registro y verificador de firma<br/>&nbsp;"]
  B["🛡️ Registro y verificador de firma<br/>firmantes permitidos, digest"]
 end
 subgraph ADM["Admisión de despliegue<br/>&nbsp;"]
  C[("⚙️ Admisión de despliegue<br/>solo lo verificado")]
  POL{{"⚖️ Política de firmantes aceptados"}}
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 C -->|"F07 · ¿firmante aceptado?"| POL
 B -->|"F02 · solicitud de despliegue 🔒"| C
 B -.->|"F04 · decisión y correlación"| L
 style REG fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style ADM fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Admisión de despliegue → Política de firmantes aceptados | Consulta de política | firmante, repositorio | 🔒 interno | Denegar por defecto |
| F02 | Registro y verificador de firma → Admisión de despliegue | Solicitud de despliegue por digest | image_ref, signature_ref | 🔒 confidencial | La admisión verifica digest y política de firma antes de admitir. |
| F04 | Registro y verificador de firma → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F07 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Build autorizado<br/>produce y firma
 participant n_KMS as 🗝️ Clave de firma<br/>KMS o firma sin clave
 participant n_B as 🛡️ Registro y verificador de firma<br/>firmantes permitidos, digest
 participant n_TRA as 📜 Transparencia de firmas
 participant n_C as ⚙️ Admisión de despliegue<br/>solo lo verificado
 participant n_POL as ⚖️ Política de firmantes aceptados
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. El build firma el artefacto
 n_A->>n_KMS: F05 · firmar digest 🔒
 n_A->>n_B: F01 · artefacto firmado
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_TRA: 2. El verificador comprueba
 n_B-->>n_TRA: F06 · registrar la firma
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. La admisión decide
 n_C->>n_POL: F07 · ¿firmante aceptado?
 n_B->>n_C: F02 · solicitud de despliegue 🔒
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
 subgraph S1["1 · Firmar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Lista explícita de firmantes"]:::ctl
  c1_2["Firma solo desde el build autorizado"]:::ctl
  c1_3["Clave de firma sin exportación"]:::ctl
  c1_4["Cambio de la lista con segunda aprobación"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3 ~~~ c1_4
 end
 subgraph S2["2 · Referir por digest"]
  direction TB
  sp2[" "]:::sep
  c2_1["Etiquetas mutables denegadas"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Verificar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Verificación en la admisión"]:::ctl
  c3_2["Denegar por defecto"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c1_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un firmante no autorizado publica un artefacto"]:::amen
  g1_2["Sustitución del contenido tras la firma"]:::amen
  g1_3["Se admite un artefacto sin verificar la firma"]:::amen
  g1_4["Se despliega por etiqueta mutable"]:::amen
  g1_5["Un trabajo no autorizado obtiene una firma"]:::amen
  g1_6["La clave de firma sale del KMS"]:::amen
  g1_7["Una identidad comprometida modifica la lista de firmantes"]:::amen
  g1_8["La admisión admite cuando la política no responde"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; SLSA y OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CM-14"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SI-7(15)"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SI-7(6)"]:::fund
  g2_4["SLSA v1.2 · Verifying artifacts"]:::fund
  g2_5["OWASP Cheat Sheet Series · Logging"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Firmar** — _¿Quién firma?_<br>Si falla: artefactos sin origen verificable.
- **2 · Referir por digest** — _¿Se usa un nombre o un contenido?_<br>Si falla: sustitución del contenido.
- **3 · Verificar** — _¿Se comprueba al admitir?_<br>Si falla: lo no verificado entra.
- **4 · Registrar** — _¿Qué se admitió?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Firmar | Lista explícita de firmantes | [Validacion.md#v02](Validacion.md#v02) |
|  | Firma solo desde el build autorizado | [Validacion.md#v05](Validacion.md#v05) |
|  | Clave de firma sin exportación | [Validacion.md#v06](Validacion.md#v06) |
|  | Cambio de la lista con segunda aprobación | [Validacion.md#v07](Validacion.md#v07) |
| 2 · Referir por digest | Etiquetas mutables denegadas | [Validacion.md#v01](Validacion.md#v01) |
| 3 · Verificar | Verificación en la admisión | [Validacion.md#v03](Validacion.md#v03) |
|  | Denegar por defecto | [Validacion.md#v08](Validacion.md#v08) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Un firmante no autorizado publica un artefacto](Validacion.md#v02) · [Sustitución del contenido tras la firma](Validacion.md#v01) · [Se admite un artefacto sin verificar la firma](Validacion.md#v03) · [Se despliega por etiqueta mutable](Validacion.md#v01) · [Un trabajo no autorizado obtiene una firma](Validacion.md#v05) · [La clave de firma sale del KMS](Validacion.md#v06) · [Una identidad comprometida modifica la lista de firmantes](Validacion.md#v07) · [La admisión admite cuando la política no responde](Validacion.md#v08)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; SLSA y OWASP con su texto):** [NIST SP 800-53 Rev.5 · CM-14](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-7(15)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-7(6)](README.md#estándares-y-fundamentos-técnicos) · [SLSA v1.2 · Verifying artifacts](README.md#estándares-y-fundamentos-técnicos) · [OWASP Cheat Sheet Series · Logging](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | S · Suplantación | Un trabajo que no es el build autorizado pide al KMS la firma de un digest que no produjo el build | La operación de firma solo acepta la identidad del build autorizado | Firma solo desde el build autorizado | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F05 | I · Divulgación de información | La clave de firma sale del KMS y se usa fuera de él | El KMS solo ofrece la operación de firma; la clave no se exporta | Clave de firma sin exportación | [V06](Validacion.md#v06) | guía manual, no ejecutado |
| F01 | S · Suplantación | Un firmante no autorizado publica un artefacto | Lista explícita de firmantes | Lista explícita de firmantes | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F01 | T · Manipulación | Sustitución del contenido tras la firma | Verificar el digest | Etiquetas mutables denegadas | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F07 | T · Manipulación | Una identidad comprometida modifica por sí sola la lista de firmantes aceptados | Un cambio de la lista requiere la aprobación de una segunda parte | Cambio de la lista con segunda aprobación | [V07](Validacion.md#v07) | guía manual, no ejecutado |
| F07 | E · Elevación de privilegios | La política no responde o no tiene regla para el firmante y la admisión admite el artefacto | Denegar por defecto y registrar el motivo | Denegar por defecto | [V08](Validacion.md#v08) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Se admite un artefacto sin verificar la firma | Verificación obligatoria en la admisión | Verificación en la admisión | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | T · Manipulación | Se despliega por etiqueta mutable | Rechazar etiquetas | Etiquetas mutables denegadas | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

### Flujos sin análisis STRIDE

Un flujo no tiene fila STRIDE a propósito (decisión [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md)). Queda como riesgo residual visible y `medir_profundidad.py` lo sigue contando como brecha.

| Flujo | Razón |
|---|---|
| F06 · registrar la firma | Ocurre dentro de la zona del registro: el digest y la firma son públicos por diseño, el flujo no transporta secretos y no es administrativo, y no cruza un límite de confianza. Que el verificador acepte un artefacto no depende de este registro: la decisión se toma en F02 (V03). |

La misma razón consta en el campo `sin_stride` del flujo en [`arquitectura.json`](arquitectura.json). El riesgo residual es que el registro de transparencia no se compruebe como inmutable ni se consulte al verificar; ningún caso de este patrón lo prueba, y la columna «Cómo se valida» de F06 («la firma queda en un registro público o inmutable») no tiene parámetro.

La fila de F03 («la respuesta revela por qué falló la validación») es el texto de la plantilla común que comparten 79 patrones de la biblioteca; no se modificó y su relación con la firma es débil.

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) de las filas nuevas.**

| Flujo | Criterio | Razón |
|---|---|---|
| F05 · firmar digest | Toca secretos e identidad | Ambos extremos están en la zona «Build autorizado», así que el diagrama no muestra un límite. Se analiza porque el KMS guarda la clave de firma y porque quién puede pedir una firma define qué se considera auténtico. |
| F07 · ¿firmante aceptado? | Toca identidad | Ambos extremos están en la zona «Admisión de despliegue». El flujo es una consulta: decide qué identidad de firmante se acepta, y la política que responde puede no responder (V08). La amenaza de V07 (cambio de la lista por una sola identidad) ocurre en una ruta de edición de la política que el diagrama no dibuja como flujo; se analiza aquí porque la consulta depende de esa lista, y dibujar la ruta de edición queda como brecha abierta. |

La fila de F07 con «Denegar por defecto» (V08) es una hipótesis: ninguna fuente leída dice qué debe hacer la admisión cuando la política no responde (ver «Parámetros sin fundamento normativo»).

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Build autorizado → Clave de firma | Operación de firma | digest, identidad del build | 🔒 confidencial | Solo el build autorizado puede firmar |
| F01 | Build autorizado → Registro y verificador de firma | Publicación OCI con firma | image, digest, signer | 🔒 interno | El registro restringe quién publica; el verificador valida firma y digest contra la identidad permitida. |
| F06 | Registro y verificador de firma → Transparencia de firmas | Registro de transparencia | digest, firma | 🔒 interno | La firma queda en un registro público o inmutable |
| F07 | Admisión de despliegue → Política de firmantes aceptados | Consulta de política | firmante, repositorio | 🔒 interno | Denegar por defecto |
| F02 | Registro y verificador de firma → Admisión de despliegue | Solicitud de despliegue por digest | image_ref, signature_ref | 🔒 confidencial | La admisión verifica digest y política de firma antes de admitir. |
| F03 | Registro y verificador de firma → Build autorizado | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Registro y verificador de firma → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"image": "registry.lab/app", "digest": "sha256:<redacted>", "signer": "build-lab", "signature_ref": "sig-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Etiquetas mutables denegadas | `denegar` | Admisión de despliegue | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-14 Signed Components: pide impedir la instalación de componentes «without verification that the component has been digitally signed using a certificate that is recognized and approved by the organization». El control no menciona etiquetas ni digests: exigir la referencia por digest es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [SLSA v1.2, Build: Verifying artifacts](https://slsa.dev/spec/v1.2/verifying-artifacts) · «Verify that statement’s subject matches the digest of the artifact in question.»; la página compara el digest del artefacto con el de la declaración y no habla de etiquetas de imagen; contrastada con el texto de la especificación | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Lista explícita de firmantes | `explícita` | Registro y verificador de firma | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-14 Signed Components: la firma debe hacerse con un certificado «recognized and approved by the organization»; el control no pide una lista de firmantes ni dice cómo se administra (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [SLSA v1.2, Build: Verifying artifacts](https://slsa.dev/spec/v1.2/verifying-artifacts) · «Ensuring that the builder identity is one of those in the map of trusted builder id’s to SLSA level.» (la verificación «SHOULD include» este paso); la página habla de la identidad del constructor, no de cada firmante de una imagen; contrastada con el texto de la especificación | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Verificación en la admisión | `obligatoria` | Admisión de despliegue | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7(15) Code Authentication: «Implement cryptographic mechanisms to authenticate the following software or firmware components prior to installation»; el control no nombra la admisión de despliegue ni el digest (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [SLSA v1.2, Build: Verifying artifacts](https://slsa.dev/spec/v1.2/verifying-artifacts) · «Verification by the consumer or otherwise outside of the package registry covers compromise of the registry itself.» (amenaza «G»); sobre dónde verificar dice que las opciones son el ecosistema al subir, el consumidor al descargar o un monitor continuo, que son válidas y que «at least one SHOULD be used»; contrastada con el texto de la especificación | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [OWASP Cheat Sheet Series, Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · «Data to exclude»: «The following should usually not be recorded directly in the logs, but instead should be removed, masked, sanitized, hashed, or encrypted», con access tokens, authentication passwords, database connection strings y encryption keys and other primary secrets entre los datos listados; la hoja dice «usually» y el patrón lo exige siempre; contrastada con el texto fuente de OWASP; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3 Content of Audit Records: define qué debe contener un registro de auditoría; no trata la exclusión de credenciales (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Firma solo desde el build autorizado | `identidad del build` | Clave de firma | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-14 Signed Components: la firma debe hacerse con un certificado «recognized and approved by the organization»; el control no dice qué identidad puede pedir la firma ni cómo se restringe (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Clave de firma sin exportación | `no exportable` | Clave de firma | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7(6) Cryptographic Protection, guía: los mecanismos criptográficos de integridad incluyen firmas digitales y hashes firmados con criptografía asimétrica, «protecting the confidentiality of the key used to generate the hash»; el control no exige que la clave sea no exportable (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [SLSA v1.2, Build: Verifying artifacts](https://slsa.dev/spec/v1.2/verifying-artifacts) · sobre la amenaza «E»: SLSA Build L3 «requires protection against compromise of the build process and provenance generation by an external adversary, such as persistence between builds or theft of the provenance signing key»; trata la clave de firma de la procedencia, no la de la imagen; contrastada con el texto de la especificación | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Cambio de la lista con segunda aprobación | `dos partes` | Política de firmantes aceptados | [SLSA v1.2, Build: Verifying artifacts](https://slsa.dev/spec/v1.2/verifying-artifacts) · sobre las expectativas definidas por el productor: «there SHOULD be some protection against an adversary unilaterally modifying them. For example, modifications might require two-party control, or consumers might have to accept each policy change»; es un ejemplo, no una exigencia, y el valor «dos partes» es criterio del patrón; contrastada con el texto de la especificación | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Denegar por defecto | `denegar` | Política de firmantes aceptados | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
<!-- /atlas:parametros -->

### Parámetros sin fundamento normativo

| Parámetro | Valor | Qué se buscó y qué falta |
|---|---|---|
| Denegar por defecto | `denegar` | Se buscó en NIST (CM-14, SI-7, SI-7(15)) y en SLSA «Verifying artifacts». Ninguna dice qué debe hacer la admisión si la política no responde. SLSA dice que cualquier `externalParameters` no reconocido «SHOULD cause verification to fail», pero eso trata otro caso (parámetros de la procedencia). Hipótesis de laboratorio; el escenario ya figuraba en «Operación y escenarios de fallo» |
| Etiquetas mutables denegadas | `denegar` | CM-14 pide verificar la firma antes de instalar y SLSA compara el digest de la declaración con el del artefacto. Ninguna menciona etiquetas de imagen; rechazarlas y exigir el digest es criterio del patrón |
| Lista explícita de firmantes | `explícita` | CM-14 pide un certificado reconocido y aprobado por la organización y SLSA pide que la identidad del constructor figure en una lista de confianza. Ninguna fija una lista de firmantes de imágenes ni cómo se administra |
| Firma solo desde el build autorizado | `identidad del build` | CM-14 habla del certificado aprobado, no de quién puede pedir la firma. Restringir el llamador del KMS es criterio del patrón |
| Clave de firma sin exportación | `no exportable` | la guía de SI-7(6) incluye, entre lo que abarcan los mecanismos criptográficos de integridad, proteger la confidencialidad de la clave, y SLSA nombra el robo de la clave de firma de la procedencia. Ninguna exige que la clave sea no exportable |
| Cambio de la lista con segunda aprobación | `dos partes` | SLSA dice que debería haber protección contra la modificación unilateral de las expectativas y da como ejemplo el control de dos partes. Es un ejemplo, no una exigencia; el valor es criterio del patrón |

Para el resto, la cláusula contrastada respalda el parámetro como práctica; el valor concreto sigue siendo criterio del patrón.

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Etiquetas mutables denegadas | `denegar` | solo se admite referencia por digest; las etiquetas se rechazan | Se despliega algo distinto de lo firmado. | Los digests son poco legibles; se mitiga con metadatos. | V01 |
| Lista explícita de firmantes | `explícita` | solo se aceptan firmas de identidades de una lista administrada | Cualquier firma válida se acepta. | Una lista rígida retrasa incorporar equipos nuevos. | V02 |
| Verificación en la admisión | `obligatoria` | cada despliegue verifica firma y digest en el momento de admitir | Un artefacto no verificado llega a producción. | Verificar añade latencia y una dependencia; se cachea con vencimiento corto. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Firma solo desde el build autorizado | `identidad del build` | la operación de firma solo acepta la identidad del build autorizado; cualquier otro llamador se rechaza y queda registrado | Un trabajo no autorizado obtiene una firma válida para un digest que no produjo el build. | Un build nuevo o una reconstrucción de emergencia no puede firmar hasta que se registre su identidad. | V05 |
| Clave de firma sin exportación | `no exportable` | el KMS solo ofrece la operación de firma; la clave no se exporta ni se usa fuera de él | Quien obtiene la clave firma cualquier artefacto desde cualquier lugar y la verificación lo acepta. | Sin exportación, migrar de proveedor de KMS obliga a una clave nueva y a volver a firmar. | V06 |
| Cambio de la lista con segunda aprobación | `dos partes` | un cambio en la lista de firmantes aceptados no entra en vigor hasta que lo apruebe una persona distinta de quien lo propuso | Una sola identidad comprometida agrega su propio firmante y todo lo que firme se admite. | Incorporar un equipo nuevo o retirar un firmante comprometido se demora hasta la segunda aprobación. | V07 |
| Denegar por defecto | `denegar` | si el firmante no figura en la lista o la política no responde, la admisión rechaza y registra el motivo; nunca admite por omisión | Una caída o un vacío de la política hace que la admisión admita artefactos sin verificar. | Una caída de la política detiene todos los despliegues; se cubre con alta disponibilidad de la política. | V08 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Admisión de despliegue | [Parámetros del componente](config.yaml) | [Etiquetas mutables denegadas](Validacion.md#v01)<br>[Verificación en la admisión](Validacion.md#v03) |
| Clave de firma | [Parámetros del componente](config.yaml) | [Firma solo desde el build autorizado](Validacion.md#v05)<br>[Clave de firma sin exportación](Validacion.md#v06) |
| Registro y verificador de firma | [Parámetros del componente](config.yaml) | [Lista explícita de firmantes](Validacion.md#v02) |
| Política de firmantes aceptados | [Parámetros del componente](config.yaml) | [Cambio de la lista con segunda aprobación](Validacion.md#v07)<br>[Denegar por defecto](Validacion.md#v08) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado sin conexión el 2026-12-22: 21 verificaciones pasan. En una copia con ocho valores relajados (`mutable_tag_only`, `signer_allowlist`, `verification`, `signing.allowed_callers`, `signing.key_export`, `policy.signer_list_change_approval`, `policy.default_decision` y `audit.exclude`), una regla falla por cada valor, ocho en total. |


Los ocho casos de [Validacion.md](Validacion.md) son guías manuales en un laboratorio autorizado. Ninguno se escribió como prueba automática: necesitan un registro, un verificador, un KMS y una admisión reales, y el patrón no define cuáles. No se ejecutó nada contra un entorno real.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Verificador no disponible: no se admite el despliegue; no se omite la verificación.
- Clave de firma comprometida: retirar la identidad de la lista y revalidar lo desplegado.
- Firma caducada: nueva firma por un proceso autorizado.

## Riesgo residual y límites

- **Flujo F06 sin STRIDE:** declarado arriba con su razón. El patrón no comprueba que el registro de transparencia sea inmutable ni que el verificador lo consulte.
- **Compromiso del constructor:** SLSA aclara que el nivel Build L3 no cubre el compromiso de la propia plataforma de build, por ejemplo por un interno malicioso; el patrón confía en el build autorizado y no lo verifica. Tampoco cubre que alguien engañe al consumidor para usar un paquete distinto del previsto (typosquatting), que SLSA dice no cubrir todavía.
- **Revocación y vencimiento:** «Operación» dice retirar la identidad comprometida de la lista y revalidar lo desplegado, y renovar una firma caducada. El patrón no tiene parámetro ni caso para eso.
- **Uso del OWASP Cheat Sheet Series como fuente:** decisión abierta del programa ([ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md)). Solo lo usa «Datos excluidos del registro»; sin su aprobación queda apoyado solo en AU-3, que no cubre la exclusión.
- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0, SLSA con el texto de «Verifying artifacts» (v1.2) y la hoja de Logging de OWASP con su texto, el 2026-12-22. OWASP API Security no aplica a este patrón, que no es una API. Una revisión independiente de las citas fue aprobada el 2026-12-22 ([informe](../../../../.atlas/decisiones/evidencia/ola-07/revisiones/2026-12-22-021601-review.md)); la revisión humana sigue pendiente.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real.

## Adopción

1. Firmar en el build.
2. Restringir las escrituras del registro.
3. Activar la verificación en la admisión.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-14, SI-7(15), SI-7(6) y AU-3. Texto y guía contrastados con el catálogo OSCAL 5.2.0. CM-14 y SI-7(15) no nombran etiquetas, digests ni listas de firmantes; AU-3 no cubre la exclusión de credenciales. Cobertura parcial dicha en cada cita.
- [SLSA v1.2, Build: Verifying artifacts](https://slsa.dev/spec/v1.2/verifying-artifacts): verificación de la procedencia contra expectativas, raíces de confianza, dónde verificar y cómo proteger las expectativas. Leída el 2026-12-22. La referencia del [contrato](contrato.json) dice que sus cláusulas no se habían revisado; esta es la primera lectura de esa página.
- [OWASP Cheat Sheet Series, Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): datos que no deben registrarse.
- [OSA SP-028 Secure DevOps Pipeline](../../../../osa/patterns/sp-028.md): amenazas T-DSO-004 (manipulación del artefacto entre el build y el despliegue; SI-07, CM-14, SR-04, SC-08) y T-DSO-008 (compromiso de la cadena de suministro de imágenes; SR-03, SI-07, CM-14, RA-05). Correspondencia: T-DSO-004 con «Etiquetas mutables denegadas» (V01) y «Verificación en la admisión» (V03); T-DSO-008 con «Lista explícita de firmantes» (V02) y «Verificación en la admisión» (V03). OSA no trata la restricción de quién pide la firma, la clave no exportable, la segunda aprobación de la lista ni la denegación por defecto; esos cuatro parámetros no tienen respaldo en OSA. Los controles SR-04 y SC-08 de OSA no se usan como parámetros.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
