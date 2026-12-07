# Verificación de provenance de build

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Antes de desplegar se comprueba que el artefacto lo construyó un constructor permitido a partir del código esperado, y se usa su digest.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Attestation firmada, identidad del constructor, coincidencia de digest y decisión de promoción |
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
| F01 | Constructor aislado → Registro y verificador de provenance | Declaración firmada y digest | subject_digest, builder_id, source_commit, build_type | 🔒 interno | El verificador comprueba firma, identidad del constructor, sujeto y procedencia esperada. |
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
| F05 | Constructor aislado → Firma de provenance | Firma de provenance | digest, commit, builder | 🔒 confidencial | La firma es del builder |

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
  L[("🗄️ Registro protegido")]
 end
 B -->|"F06 · contrastar con lo esperado"| POL
 B -->|"F02 · decisión de promoción"| C
 B -.->|"F04 · decisión y correlación"| L
 style VER fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style CTR fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Registro y verificador de provenance → Política esperada | Comprobación de política | repositorio, builder, parámetros | 🔒 interno | Cualquier diferencia bloquea |
| F02 | Registro y verificador de provenance → Control de despliegue | Decisión de promoción por digest | artifact_digest, provenance_ref, decision | 🔒 interno | El desplegador solo usa un digest comprobado y no confía en etiquetas mutables. |
| F04 | Registro y verificador de provenance → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🧪 Aislado / recuperación · 🟧 Borde · 🟩 Aplicación. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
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
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Declarar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Procedencia obligatoria"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Comparar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Coincidencia de digest"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/Validacion.md#v04" "Abrir en el repositorio" _blank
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
  g1_3["Se promueve un artefacto sin declaración"]:::amen
  g1_4["No se puede reconstruir el origen"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SA-10"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SI-7"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Construir con identidad** — _¿Quién construye?_<br>Si falla: artefactos de origen desconocido.
- **2 · Declarar** — _¿Hay procedencia?_<br>Si falla: sin origen.
- **3 · Comparar** — _¿La declaración es de este artefacto?_<br>Si falla: declaración reutilizada.
- **4 · Registrar** — _¿Qué se promovió?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Construir con identidad | Lista explícita de constructores | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Declarar | Procedencia obligatoria | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Comparar | Coincidencia de digest | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Un constructor no autorizado produce el artefacto](Validacion.md#v01) · [La declaración pertenece a otro artefacto](Validacion.md#v03) · [Se promueve un artefacto sin declaración](Validacion.md#v02) · [No se puede reconstruir el origen](Validacion.md#v02)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SA-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-7](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | S · Suplantación | Un constructor no autorizado produce el artefacto | Lista explícita de constructores | Lista explícita de constructores | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | T · Manipulación | La declaración pertenece a otro artefacto | Coincidencia del digest | Coincidencia de digest | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Se promueve un artefacto sin declaración | Procedencia obligatoria | Procedencia obligatoria | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | R · Repudio | No se puede reconstruir el origen | Declaración conservada con la decisión | Procedencia obligatoria | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Constructor aislado → Firma de provenance | Firma de provenance | digest, commit, builder | 🔒 confidencial | La firma es del builder |
| F01 | Constructor aislado → Registro y verificador de provenance | Declaración firmada y digest | subject_digest, builder_id, source_commit, build_type | 🔒 interno | El verificador comprueba firma, identidad del constructor, sujeto y procedencia esperada. |
| F06 | Registro y verificador de provenance → Política esperada | Comprobación de política | repositorio, builder, parámetros | 🔒 interno | Cualquier diferencia bloquea |
| F02 | Registro y verificador de provenance → Control de despliegue | Decisión de promoción por digest | artifact_digest, provenance_ref, decision | 🔒 interno | El desplegador solo usa un digest comprobado y no confía en etiquetas mutables. |
| F03 | Registro y verificador de provenance → Constructor aislado | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Registro y verificador de provenance → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"subject_digest": "sha256:<redacted>", "builder_id": "builder-lab", "source_commit": "abc123", "build_type": "ci"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Lista explícita de constructores | `explícita` | Registro y verificador de provenance | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-10: Developer Configuration Management | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Procedencia obligatoria | `requerida` | Control de despliegue | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-10: Developer Configuration Management | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Coincidencia de digest | `requerida` | Registro y verificador de provenance | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7: Software, Firmware, and Information Integrity | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Lista explícita de constructores | `explícita` | solo constructores de una lista administrada, en entornos aislados | Cualquier máquina puede producir artefactos aceptados. | Una lista rígida retrasa incorporar nuevos constructores. | V01 |
| Procedencia obligatoria | `requerida` | no se despliega un artefacto sin una declaración de procedencia verificada | Se despliegan artefactos de origen desconocido. | Exigirla a todo software heredado puede ser inviable; se declara una excepción con vencimiento. | V02 |
| Coincidencia de digest | `requerida` | el sujeto de la declaración debe coincidir exactamente con el digest del artefacto | Una declaración legítima se reutiliza para otro artefacto. | Ninguno relevante; solo exige guardar el digest. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Registro y verificador de provenance | [Parámetros del componente](config.yaml) | [Lista explícita de constructores](Validacion.md#v01)<br>[Coincidencia de digest](Validacion.md#v03) |
| Control de despliegue | [Parámetros del componente](config.yaml) | [Procedencia obligatoria](Validacion.md#v02) |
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

- Verificador no disponible: no se promueve.
- Constructor comprometido: se retira de la lista y se revalida lo producido.
- Artefacto heredado sin procedencia: excepción con vencimiento y plan de reconstrucción.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Aislar los constructores.
2. Generar y firmar declaraciones.
3. Verificarlas antes de promover.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SA-10: Developer Configuration Management. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-7: Software, Firmware, and Information Integrity. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
