# Descubrimiento pasivo y asignación de propietario

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. La superficie expuesta se descubre con fuentes pasivas autorizadas y cada activo se asigna a un propietario antes de actuar sobre él.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Descubrimiento pasivo, verificación de propiedad y alcance, asignación de dueño y remediación por proceso autorizado |
| Fuera de alcance | Escaneos activos y pruebas de penetración |

## Aplicabilidad

**Úsalo cuando:** se desconoce qué activos de la organización están expuestos a Internet y quién responde por cada uno.

**No lo uses (o adáptalo) cuando:** el inventario ya es completo y se mantiene con evidencia.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un equipo despliega un portal de pruebas en la nube con un dominio propio y lo olvida. Meses después aparece en una lista pública con una versión vulnerable. Nadie sabía que existía, y cuando se encuentra, nadie sabe a quién pertenece.

**La idea.** El correlador reúne datos de fuentes pasivas autorizadas (registros de DNS, certificados) y propone activos expuestos. Un analista verifica que el activo es de la organización y está en el alcance; solo entonces se asigna a un dueño, que confirma y remedia por el proceso autorizado. No se hacen pruebas activas sobre terceros.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se descubren activos de forma pasiva**

Registros DNS, certificados y otras fuentes sin escanear de manera intrusiva.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph FUE["Inventario DNS y certificados<br/>&nbsp;"]
  A["👤 Inventario DNS y certificados<br/>datos externos"]
 end
 subgraph COR["Correlador de exposición<br/>&nbsp;"]
  B["🛡️ Correlador de exposición<br/>propiedad y alcance"]
 end
 A -->|"F01 · observaciones de fuentes pasivas"| B
 B -->|"F03 · resultado"| A
 style FUE fill:#f5f5f4,stroke:#78716c,stroke-width:1.5px,color:#1f2937
 style COR fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Inventario DNS y certificados → Correlador de exposición | Fuentes pasivas autorizadas | hostname, cert_ref, asset_ref, observed_at | 🔒 interno | El analista verifica propiedad y alcance; no ejecuta pruebas activas sobre terceros. |
| F03 | Correlador de exposición → Inventario DNS y certificados | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se correlaciona con la CMDB**

El correlador resuelve el activo y su propietario.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph COR["Correlador de exposición<br/>&nbsp;"]
  B["🛡️ Correlador de exposición<br/>propiedad y alcance"]
  CMD[("🗂️ CMDB y propiedad")]
  RES{{"🔗 Resolución de activo"}}
 end
 B -->|"F05 · resolver activo"| RES
 RES -->|"F06 · buscar propietario"| CMD
 style COR fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Correlador de exposición → Resolución de activo | Resolución | dominio, certificado | 🔒 interno | Un activo sin identificar se marca |
| F06 | Resolución de activo → CMDB y propiedad | Consulta de CMDB | asset_id, dueño | 🔒 interno | Sin dueño: escala |

**3. El dueño confirma o rechaza**

Sin respuesta en el plazo, el caso escala; el activo sin dueño queda marcado.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph COR["Correlador de exposición<br/>&nbsp;"]
  B["🛡️ Correlador de exposición<br/>propiedad y alcance"]
 end
 subgraph DUE["Dueño del activo<br/>&nbsp;"]
  C[("⚙️ Dueño de activo<br/>confirma y remedia")]
  SLA{{"⏱️ Plazo de confirmación"}}
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · hallazgo de activo"| C
 C -->|"F07 · plazo de confirmación"| SLA
 B -.->|"F04 · decisión y correlación"| L
 style COR fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style DUE fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Correlador de exposición → Dueño de activo | Hallazgo de activo | exposure_id, hostname, owner_status, verification | 🔒 interno | El dueño confirma el activo y la remediación por un proceso autorizado. |
| F07 | Dueño de activo → Plazo de confirmación | Evento programado | caso, vencimiento | 🔒 interno | El silencio escala |
| F04 | Correlador de exposición → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟫 Terceros · 🟧 Borde · 🟨 Gobierno y decisión. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Inventario DNS y certificados<br/>datos externos
 participant n_B as 🛡️ Correlador de exposición<br/>propiedad y alcance
 participant n_CMD as 🗂️ CMDB y propiedad
 participant n_RES as 🔗 Resolución de activo
 participant n_C as ⚙️ Dueño de activo<br/>confirma y remedia
 participant n_SLA as ⏱️ Plazo de confirmación
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se descubren activos de forma pasiva
 n_A->>n_B: F01 · observaciones de fuentes pasivas
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_RES: 2. Se correlaciona con la CMDB
 n_B->>n_RES: F05 · resolver activo
 n_RES->>n_CMD: F06 · buscar propietario
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. El dueño confirma o rechaza
 n_B->>n_C: F02 · hallazgo de activo
 n_C->>n_SLA: F07 · plazo de confirmación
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
 subgraph S1["1 · Descubrir sin tocar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Pruebas activas con autorización explícita"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Verificar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Verificación de propiedad obligatoria"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Acotar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Alcance aprobado"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Se actúa sobre un dominio que no pertenece a la organización"]:::amen
  g1_2["Un escaneo activo sin autorización"]:::amen
  g1_3["Activos expuestos sin dueño"]:::amen
  g1_4["No se sabe quién respondió"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · RA-5"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · CA-8"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CM-8"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CA-2"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Descubrir sin tocar** — _¿Con qué fuentes?_<br>Si falla: pruebas sobre terceros.
- **2 · Verificar** — _¿Es nuestro?_<br>Si falla: actuar sobre activos ajenos.
- **3 · Acotar** — _¿Está en el alcance?_<br>Si falla: actividad fuera del alcance.
- **4 · Registrar** — _¿Quién es el dueño?_<br>Si falla: activos sin responsable.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Descubrir sin tocar | Pruebas activas con autorización explícita | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Verificar | Verificación de propiedad obligatoria | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Acotar | Alcance aprobado | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Se actúa sobre un dominio que no pertenece a la organización](Validacion.md#v02) · [Un escaneo activo sin autorización](Validacion.md#v01) · [Activos expuestos sin dueño](Validacion.md#v03) · [No se sabe quién respondió](Validacion.md#v02)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · RA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-2](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Se actúa sobre un dominio que no pertenece a la organización | Verificar propiedad antes de actuar | Verificación de propiedad obligatoria | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F01 | E · Elevación de privilegios | Un escaneo activo sin autorización | Pruebas activas solo con autorización explícita | Pruebas activas con autorización explícita | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | Activos expuestos sin dueño | Asignar propietario a cada activo | Alcance aprobado | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | R · Repudio | No se sabe quién respondió | Registro de propiedad y decisión | Verificación de propiedad obligatoria | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Inventario DNS y certificados → Correlador de exposición | Fuentes pasivas autorizadas | hostname, cert_ref, asset_ref, observed_at | 🔒 interno | El analista verifica propiedad y alcance; no ejecuta pruebas activas sobre terceros. |
| F05 | Correlador de exposición → Resolución de activo | Resolución | dominio, certificado | 🔒 interno | Un activo sin identificar se marca |
| F06 | Resolución de activo → CMDB y propiedad | Consulta de CMDB | asset_id, dueño | 🔒 interno | Sin dueño: escala |
| F02 | Correlador de exposición → Dueño de activo | Hallazgo de activo | exposure_id, hostname, owner_status, verification | 🔒 interno | El dueño confirma el activo y la remediación por un proceso autorizado. |
| F07 | Dueño de activo → Plazo de confirmación | Evento programado | caso, vencimiento | 🔒 interno | El silencio escala |
| F03 | Correlador de exposición → Inventario DNS y certificados | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Correlador de exposición → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"exposure_id": "EX-01", "hostname": "portal.lab.example", "owner_status": "assigned", "verification": "confirmed"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Pruebas activas con autorización explícita | `solo con autorización` | Correlador de exposición | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-5: Vulnerability Monitoring and Scanning; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-8: Penetration Testing | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Verificación de propiedad obligatoria | `requerida` | Correlador de exposición | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-8: System Component Inventory | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Alcance aprobado | `aprobado` | Correlador de exposición | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-2: Control Assessments | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Pruebas activas con autorización explícita | `solo con autorización` | el descubrimiento es pasivo; cualquier prueba activa requiere autorización del dueño y alcance | Pruebas contra activos de terceros. | Solo pasivo puede dejar activos sin verificar. | V01 |
| Verificación de propiedad obligatoria | `requerida` | antes de asignar o actuar, se comprueba que el activo pertenece a la organización | Se actúa sobre activos ajenos. | Verificar retrasa la asignación. | V02 |
| Alcance aprobado | `aprobado` | el descubrimiento se limita a dominios y rangos aprobados | Actividad fuera del alcance legal o contractual. | Un alcance estrecho deja activos sin descubrir. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Correlador de exposición | [Parámetros del componente](config.yaml) | [Pruebas activas con autorización explícita](Validacion.md#v01)<br>[Verificación de propiedad obligatoria](Validacion.md#v02)<br>[Alcance aprobado](Validacion.md#v03) |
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

- Activo sin dueño: asignar al responsable del dominio o de la cuenta.
- Falso positivo: cerrar con motivo.
- Activo expuesto crítico: escalar al dueño con plazo.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Reunir las fuentes pasivas.
2. Definir el alcance.
3. Asignar dueños por dominio.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): RA-5: Vulnerability Monitoring and Scanning. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CA-8: Penetration Testing. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-8: System Component Inventory. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CA-2: Control Assessments. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
