# Aislamiento reversible y verificación

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. El aislamiento de un activo afectado se hace con autorización, alcance acotado y reversión definida, y se verifica que el daño cesó.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Orden autorizada, alcance por caso, reversión predefinida y verificación de que la propagación cesa y la gestión sigue disponible |
| Fuera de alcance | Detección y análisis forense |

## Aplicabilidad

**Úsalo cuando:** hay que detener la propagación de un incidente sin causar una interrupción mayor que el propio incidente.

**No lo uses (o adáptalo) cuando:** no hay incidentes activos ni activos aislables.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un equipo aísla de la red el servidor de bases de datos de producción creyendo que es el origen del incidente. El servicio de facturación cae. Como el aislamiento cortó también el canal de gestión, nadie puede revertirlo sin ir al centro de datos.

**La idea.** El coordinador autoriza una acción por caso y con alcance definido. El operador verifica la identidad del activo, el impacto y la autorización; ejecuta el aislamiento preservando el canal de gestión y con una reversión predefinida. Después se verifica que la propagación cesó antes de pasar a erradicar.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El coordinador autoriza la acción**

La orden indica activo, alcance y plan de reversión.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORI["Coordinación del incidente<br/>&nbsp;"]
  A["👤 Coordinador de incidente<br/>autoriza la acción"]
 end
 subgraph OPE["Operador de contención<br/>&nbsp;"]
  B["🛡️ Operador de contención"]
  IMP{{"📏 Evaluación de impacto y alcance"}}
 end
 A -->|"F01 · orden de contención"| B
 B -->|"F05 · evaluar impacto y alcance"| IMP
 style ORI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style OPE fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Coordinador de incidente → Operador de contención | Orden autorizada | incident_id, asset_id, action, approval_ref, rollback_ref | 🔒 interno | El operador verifica la identidad del activo, el impacto, el alcance y la autorización. |
| F05 | Operador de contención → Evaluación de impacto y alcance | Evaluación | activo, dependencias | 🔒 interno | Se documenta qué se interrumpe |

**2. Se aísla y se verifica**

El operador aísla la red, preserva la gestión y confirma que el aislamiento es efectivo.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph OPE["Operador de contención<br/>&nbsp;"]
  B["🛡️ Operador de contención"]
 end
 subgraph ACT["Activo afectado<br/>&nbsp;"]
  C[("💻 Activo aislado<br/>con gestión preservada")]
 end
 subgraph OPS["Evidencia protegida<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · aislamiento y verificación"| C
 B -.->|"F04 · decisión y correlación"| L
 style OPE fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style ACT fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Operador de contención → Activo aislado | API de control y verificación | asset_id, isolation_state, action_id | 🔒 interno | El equipo verifica que la propagación cesó y que el canal de gestión funciona. |
| F04 | Operador de contención → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

**3. Se revierte con control**

El aislamiento se retira solo con orden expresa y verificación posterior.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORI["Coordinación del incidente<br/>&nbsp;"]
  A["👤 Coordinador de incidente<br/>autoriza la acción"]
 end
 subgraph OPE["Operador de contención<br/>&nbsp;"]
  B["🛡️ Operador de contención"]
  REV[/"↩️ Plan de reversión"/]
 end
 B -->|"F06 · registrar plan de reversión"| REV
 B -->|"F03 · resultado"| A
 style ORI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style OPE fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Operador de contención → Plan de reversión | Plan | pasos, responsable | 🔒 interno | Toda contención se puede revertir |
| F03 | Operador de contención → Coordinador de incidente | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Coordinador de incidente<br/>autoriza la acción
 participant n_B as 🛡️ Operador de contención
 participant n_IMP as 📏 Evaluación de impacto y alcance
 participant n_REV as ↩️ Plan de reversión
 participant n_C as 💻 Activo aislado<br/>con gestión preservada
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_IMP: 1. El coordinador autoriza la acción
 n_A->>n_B: F01 · orden de contención
 n_B->>n_IMP: F05 · evaluar impacto y alcance
 end
 rect rgb(236,253,245)
 Note over n_B,n_L: 2. Se aísla y se verifica
 n_B->>n_C: F02 · aislamiento y verificación
 n_B-->>n_L: F04 · decisión y correlación
 end
 rect rgb(255,244,229)
 Note over n_A,n_REV: 3. Se revierte con control
 n_B->>n_REV: F06 · registrar plan de reversión
 n_B->>n_A: F03 · resultado
 end
```
<!-- /atlas:secuencia -->

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Autorizar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Alcance autorizado por caso"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Poder volver"]
  direction TB
  sp2[" "]:::sep
  c2_1["Reversión predefinida"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Comprobar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Salida verificada"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Se aísla un activo fuera del alcance autorizado"]:::amen
  g1_2["Se interrumpe un servicio crítico sin acuerdo"]:::amen
  g1_3["El aislamiento corta la gestión y no se puede revertir"]:::amen
  g1_4["Se declara contenido sin comprobarlo"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · IR-4"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · IR-5"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Autorizar** — _¿Qué activo y por qué?_<br>Si falla: aislar lo que no corresponde.
- **2 · Poder volver** — _¿Hay reversión?_<br>Si falla: interrupciones irreversibles.
- **3 · Comprobar** — _¿Cesó la propagación?_<br>Si falla: declarar éxito sin verificar.
- **4 · Registrar** — _¿Quién hizo qué?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Autorizar | Alcance autorizado por caso | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Poder volver | Reversión predefinida | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Comprobar | Salida verificada | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Se aísla un activo fuera del alcance autorizado](Validacion.md#v01) · [Se interrumpe un servicio crítico sin acuerdo](Validacion.md#v02) · [El aislamiento corta la gestión y no se puede revertir](Validacion.md#v02) · [Se declara contenido sin comprobarlo](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · IR-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-5](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Se aísla un activo fuera del alcance autorizado | Alcance autorizado por caso | Alcance autorizado por caso | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | D · Denegación de servicio | Se interrumpe un servicio crítico sin acuerdo | Impacto acordado antes | Reversión predefinida | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | El aislamiento corta la gestión y no se puede revertir | Reversión predefinida | Reversión predefinida | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | R · Repudio | Se declara contenido sin comprobarlo | Salida solo tras verificación | Salida verificada | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Coordinador de incidente → Operador de contención | Orden autorizada | incident_id, asset_id, action, approval_ref, rollback_ref | 🔒 interno | El operador verifica la identidad del activo, el impacto, el alcance y la autorización. |
| F05 | Operador de contención → Evaluación de impacto y alcance | Evaluación | activo, dependencias | 🔒 interno | Se documenta qué se interrumpe |
| F02 | Operador de contención → Activo aislado | API de control y verificación | asset_id, isolation_state, action_id | 🔒 interno | El equipo verifica que la propagación cesó y que el canal de gestión funciona. |
| F06 | Operador de contención → Plan de reversión | Plan | pasos, responsable | 🔒 interno | Toda contención se puede revertir |
| F03 | Operador de contención → Coordinador de incidente | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Operador de contención → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"incident_id": "INC-01", "asset_id": "A-01", "action": "isolate", "approval_ref": "AP-01", "rollback_ref": "RB-01", "isolation_state": "isolated"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Alcance autorizado por caso | `por caso` | Operador de contención | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: Incident Handling; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: Access Enforcement | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Reversión predefinida | `definida` | Operador de contención | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: Incident Handling | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Salida verificada | `verificada` | Activo afectado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: Incident Handling; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-5: Incident Monitoring | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Alcance autorizado por caso | `por caso` | cada acción se limita al caso y a los activos autorizados | Se aíslan sistemas ajenos al incidente. | Un alcance estrecho puede dejar fuera activos afectados. | V01 |
| Reversión predefinida | `definida` | toda acción de contención tiene su reversión definida y probada | Un aislamiento errado no se puede deshacer. | Preparar reversiones antes de un incidente requiere esfuerzo. | V02 |
| Salida verificada | `verificada` | la salida del estado de contención exige comprobar que no hay propagación y que el servicio vuelve sano | Se reabre un sistema todavía comprometido. | Verificar retrasa la recuperación. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Operador de contención | [Parámetros del componente](config.yaml) | [Alcance autorizado por caso](Validacion.md#v01)<br>[Reversión predefinida](Validacion.md#v02) |
| Activo afectado | [Parámetros del componente](config.yaml) | [Salida verificada](Validacion.md#v03) |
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

- Servicio crítico afectado: escalar a la decisión de negocio.
- Activo no responde: contención por red alternativa.
- Reinfección: reabrir el caso.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Definir las acciones de contención.
2. Preparar reversiones.
3. Probar con un ejercicio.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IR-4: Incident Handling. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-3: Access Enforcement. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IR-5: Incident Monitoring. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
