# Eliminación por propósito y retención

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Los datos personales se eliminan cuando termina su propósito o a petición válida, respetando bloqueos legales, y la eliminación se confirma por sistema.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Solicitud de eliminación, verificación de base legal y bloqueos, tareas por repositorio y confirmación |
| Fuera de alcance | Consentimiento y evaluación de impacto de privacidad |

## Aplicabilidad

**Úsalo cuando:** los datos personales se acumulan sin plazo y las solicitudes de eliminación no se pueden atender de forma completa.

**No lo uses (o adáptalo) cuando:** no se tratan datos personales.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Una persona solicita eliminar sus datos. El área responde que «se eliminó», pero los datos siguen en tres sistemas y en los respaldos, y uno de los registros estaba bajo un bloqueo legal que debía respetarse. Nadie puede demostrar qué se borró y qué no.

**La idea.** Una solicitud autorizada pasa por un orquestador que verifica identidad cuando aplica, la base legal, la retención y los bloqueos legales. Genera tareas por repositorio; cada sistema confirma alcance y resultado, y los respaldos siguen su política de expiración documentada. Lo que está bajo bloqueo no se elimina, y se explica por qué.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se define cuánto y por qué se conserva**

El responsable asocia cada dato a un propósito, un plazo y una base legal.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph RES["Responsable de datos<br/>&nbsp;"]
  A["👤 Responsable de datos<br/>autoriza la solicitud"]
  POL[/"📜 Política de retención<br/>por propósito y ley"/]
 end
 A -->|"F05 · asignar propósito y plazo"| POL
 style RES fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Responsable de datos → Política de retención | Registro de política | dataset, propósito, plazo | 🔒 interno | Sin propósito no se conserva |

**2. El orquestador ejecuta la eliminación**

Al vencer, consulta si hay bloqueo legal y ordena el borrado en cada sistema.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph RES["Responsable de datos<br/>&nbsp;"]
  A["👤 Responsable de datos<br/>autoriza la solicitud"]
 end
 subgraph ORQ["Orquestador de retención<br/>&nbsp;"]
  B["🛡️ Orquestador de retención<br/>base legal, retención, bloqueos"]
  BLO{{"⚖️ Bloqueo legal"}}
 end
 subgraph SIS["Sistemas y registro de evidencia<br/>&nbsp;"]
  C[("⚙️ Sistemas y registro de evidencia<br/>eliminan y confirman")]
 end
 A -->|"F01 · solicitud de eliminación 🔒"| B
 B -->|"F06 · ¿hay bloqueo legal?"| BLO
 B -->|"F02 · tarea por repositorio 🔒"| C
 B -->|"F03 · resultado"| A
 style RES fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style ORQ fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style SIS fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Responsable de datos → Orquestador de retención | Solicitud autorizada | request_id, subject_ref, purpose, legal_hold | 🔒 confidencial | El responsable verifica identidad cuando aplica, base legal, retención y bloqueos legales. |
| F06 | Orquestador de retención → Bloqueo legal | Consulta de bloqueo | dataset, caso | 🔒 interno | Con bloqueo no se elimina |
| F02 | Orquestador de retención → Sistemas y registro de evidencia | Tarea de eliminación por repositorio | dataset_id, subject_ref, action, request_id | 🔒 confidencial | Cada sistema confirma alcance y resultado; los respaldos siguen su política de expiración. |
| F03 | Orquestador de retención → Responsable de datos | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Se deja evidencia, también de las copias**

Cada sistema confirma, incluidos los respaldos, y se guarda evidencia de la eliminación.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORQ["Orquestador de retención<br/>&nbsp;"]
  B["🛡️ Orquestador de retención<br/>base legal, retención, bloqueos"]
 end
 subgraph SIS["Sistemas y registro de evidencia<br/>&nbsp;"]
  C[("⚙️ Sistemas y registro de evidencia<br/>eliminan y confirman")]
  BCK[("💾 Copias y respaldos")]
  L[("🗄️ Registro protegido")]
 end
 C -->|"F07 · eliminar en copias"| BCK
 B -.->|"F04 · decisión y correlación"| L
 style ORQ fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style SIS fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Sistemas y registro de evidencia → Copias y respaldos | Orden de borrado | dataset, respaldo | 🔒 interno | Las copias también cumplen la retención |
| F04 | Orquestador de retención → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟨 Gobierno y decisión · 🟧 Borde · 🟪 Datos. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Responsable de datos<br/>autoriza la solicitud
 participant n_POL as 📜 Política de retención<br/>por propósito y ley
 participant n_B as 🛡️ Orquestador de retención<br/>base legal, retención, bloqueos
 participant n_BLO as ⚖️ Bloqueo legal
 participant n_C as ⚙️ Sistemas y registro de evidencia<br/>eliminan y confirman
 participant n_BCK as 💾 Copias y respaldos
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_POL: 1. Se define cuánto y por qué se conserva
 n_A->>n_POL: F05 · asignar propósito y plazo
 end
 rect rgb(236,253,245)
 Note over n_A,n_C: 2. El orquestador ejecuta la eliminación
 n_A->>n_B: F01 · solicitud de eliminación 🔒
 n_B->>n_BLO: F06 · ¿hay bloqueo legal?
 n_B->>n_C: F02 · tarea por repositorio 🔒
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se deja evidencia, también de las copias
 n_C->>n_BCK: F07 · eliminar en copias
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
 subgraph S1["1 · Autorizar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Retención aprobada por propósito"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Proteger"]
  direction TB
  sp2[" "]:::sep
  c2_1["Bloqueo legal respetado"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Ejecutar y confirmar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Confirmación de eliminación"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Se elimina un dato bajo bloqueo legal"]:::amen
  g1_2["Solicitud de eliminación de otra persona"]:::amen
  g1_3["Se declara eliminado lo que sigue en un sistema"]:::amen
  g1_4["Los datos persisten más allá del propósito"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SI-12"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · MP-6"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · PT-2"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Autorizar** — _¿Quién pide y con qué base?_<br>Si falla: solicitudes falsas.
- **2 · Proteger** — _¿Hay bloqueos?_<br>Si falla: destruir lo exigido.
- **3 · Ejecutar y confirmar** — _¿Cada sistema borró?_<br>Si falla: eliminación declarada, no real.
- **4 · Registrar** — _¿Qué se eliminó?_<br>Si falla: sin evidencia.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Autorizar | Retención aprobada por propósito | [Validacion.md#v02](Validacion.md#v02) |
| 2 · Proteger | Bloqueo legal respetado | [Validacion.md#v01](Validacion.md#v01) |
| 3 · Ejecutar y confirmar | Confirmación de eliminación | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Se elimina un dato bajo bloqueo legal](Validacion.md#v01) · [Solicitud de eliminación de otra persona](Validacion.md#v02) · [Se declara eliminado lo que sigue en un sistema](Validacion.md#v03) · [Los datos persisten más allá del propósito](Validacion.md#v02)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SI-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · MP-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PT-2](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Se elimina un dato bajo bloqueo legal | Respetar el bloqueo legal | Bloqueo legal respetado | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | S · Suplantación | Solicitud de eliminación de otra persona | Verificar identidad cuando aplique | Retención aprobada por propósito | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | R · Repudio | Se declara eliminado lo que sigue en un sistema | Confirmación de eliminación por sistema | Confirmación de eliminación | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | I · Divulgación de información | Los datos persisten más allá del propósito | Retención por propósito aprobada | Retención aprobada por propósito | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Responsable de datos → Política de retención | Registro de política | dataset, propósito, plazo | 🔒 interno | Sin propósito no se conserva |
| F01 | Responsable de datos → Orquestador de retención | Solicitud autorizada | request_id, subject_ref, purpose, legal_hold | 🔒 confidencial | El responsable verifica identidad cuando aplica, base legal, retención y bloqueos legales. |
| F06 | Orquestador de retención → Bloqueo legal | Consulta de bloqueo | dataset, caso | 🔒 interno | Con bloqueo no se elimina |
| F02 | Orquestador de retención → Sistemas y registro de evidencia | Tarea de eliminación por repositorio | dataset_id, subject_ref, action, request_id | 🔒 confidencial | Cada sistema confirma alcance y resultado; los respaldos siguen su política de expiración. |
| F07 | Sistemas y registro de evidencia → Copias y respaldos | Orden de borrado | dataset, respaldo | 🔒 interno | Las copias también cumplen la retención |
| F03 | Orquestador de retención → Responsable de datos | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Orquestador de retención → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"request_id": "RQ-01", "subject_ref": "<ref-redacted>", "purpose": "fin-del-servicio", "legal_hold": false, "action": "delete"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Bloqueo legal respetado | `respetar` | Orquestador de retención | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12: Information Management and Retention; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · MP-6: Media Sanitization | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Retención aprobada por propósito | `por propósito` | Orquestador de retención | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12: Information Management and Retention; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PT-2: Authority to Process Personally Identifiable Information | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Confirmación de eliminación | `requerida por sistema` | Sistemas y registro de evidencia | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · MP-6: Media Sanitization | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Bloqueo legal respetado | `respetar` | un dato bajo bloqueo legal no se elimina y se informa el motivo | Se destruye evidencia exigida legalmente. | Mantener datos bloqueados por demasiado tiempo contradice la minimización. | V01 |
| Retención aprobada por propósito | `por propósito` | cada propósito tiene un plazo de retención aprobado y verificable | Datos conservados sin motivo. | Plazos demasiado cortos eliminan datos aún necesarios. | V02 |
| Confirmación de eliminación | `requerida por sistema` | cada sistema confirma el resultado; los respaldos siguen su política de expiración documentada | Se declara eliminado lo que no lo está. | Confirmar por sistema aumenta la coordinación. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Orquestador de retención | [Parámetros del componente](config.yaml) | [Bloqueo legal respetado](Validacion.md#v01)<br>[Retención aprobada por propósito](Validacion.md#v02) |
| Sistemas y registro de evidencia | [Parámetros del componente](config.yaml) | [Confirmación de eliminación](Validacion.md#v03) |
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

- Sistema sin confirmación: pendiente y escalamiento.
- Respaldos: expiración documentada; se informa el plazo.
- Solicitud dudosa: verificación adicional de identidad.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Mapear dónde viven los datos personales.
2. Aprobar plazos de retención por propósito.
3. Automatizar las tareas de eliminación.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-12: Information Management and Retention. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): MP-6: Media Sanitization. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): PT-2: Authority to Process Personally Identifiable Information. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
