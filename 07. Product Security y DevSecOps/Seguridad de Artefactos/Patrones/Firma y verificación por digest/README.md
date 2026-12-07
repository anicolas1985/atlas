# Firma y verificación por digest

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Solo se despliegan artefactos firmados por una identidad permitida y referidos por digest, de modo que nadie pueda sustituir lo que se construyó.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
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
  L[("🗄️ Registro protegido")]
 end
 C -->|"F07 · ¿firmante aceptado?"| POL
 B -->|"F02 · solicitud de despliegue 🔒"| C
 B -.->|"F04 · decisión y correlación"| L
 style REG fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style ADM fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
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

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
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
  sp1 ~~~ c1_1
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/Validacion.md#v03" "Abrir en el repositorio" _blank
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
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CM-14"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SI-7"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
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
| 2 · Referir por digest | Etiquetas mutables denegadas | [Validacion.md#v01](Validacion.md#v01) |
| 3 · Verificar | Verificación en la admisión | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Un firmante no autorizado publica un artefacto](Validacion.md#v02) · [Sustitución del contenido tras la firma](Validacion.md#v01) · [Se admite un artefacto sin verificar la firma](Validacion.md#v03) · [Se despliega por etiqueta mutable](Validacion.md#v01)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · CM-14](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-7](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | S · Suplantación | Un firmante no autorizado publica un artefacto | Lista explícita de firmantes | Lista explícita de firmantes | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F01 | T · Manipulación | Sustitución del contenido tras la firma | Verificar el digest | Etiquetas mutables denegadas | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Se admite un artefacto sin verificar la firma | Verificación obligatoria en la admisión | Verificación en la admisión | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | T · Manipulación | Se despliega por etiqueta mutable | Rechazar etiquetas | Etiquetas mutables denegadas | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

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
| Etiquetas mutables denegadas | `denegar` | Admisión de despliegue | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-14: Signed Components | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Lista explícita de firmantes | `explícita` | Registro y verificador de firma | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7: Software, Firmware, and Information Integrity | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Verificación en la admisión | `obligatoria` | Admisión de despliegue | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7: Software, Firmware, and Information Integrity | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Etiquetas mutables denegadas | `denegar` | solo se admite referencia por digest; las etiquetas se rechazan | Se despliega algo distinto de lo firmado. | Los digests son poco legibles; se mitiga con metadatos. | V01 |
| Lista explícita de firmantes | `explícita` | solo se aceptan firmas de identidades de una lista administrada | Cualquier firma válida se acepta. | Una lista rígida retrasa incorporar equipos nuevos. | V02 |
| Verificación en la admisión | `obligatoria` | cada despliegue verifica firma y digest en el momento de admitir | Un artefacto no verificado llega a producción. | Verificar añade latencia y una dependencia; se cachea con vencimiento corto. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Admisión de despliegue | [Parámetros del componente](config.yaml) | [Etiquetas mutables denegadas](Validacion.md#v01)<br>[Verificación en la admisión](Validacion.md#v03) |
| Registro y verificador de firma | [Parámetros del componente](config.yaml) | [Lista explícita de firmantes](Validacion.md#v02) |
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

- Verificador no disponible: no se admite el despliegue; no se omite la verificación.
- Clave de firma comprometida: retirar la identidad de la lista y revalidar lo desplegado.
- Firma caducada: nueva firma por un proceso autorizado.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Firmar en el build.
2. Restringir las escrituras del registro.
3. Activar la verificación en la admisión.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-14: Signed Components. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-7: Software, Firmware, and Information Integrity. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
