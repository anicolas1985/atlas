# Revisión de diseño mediante ADR

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Todo cambio que altera límites de confianza se revisa en un registro de decisión de arquitectura (ADR) versionado, con aprobación por rol y riesgo residual explícito.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Disparadores de revisión, ADR con estados, aprobación por rol, alternativas evaluadas y preservación de decisiones reemplazadas |
| Fuera de alcance | Diseño detallado de controles y revisión de código |

## Aplicabilidad

**Úsalo cuando:** los cambios de arquitectura se deciden en reuniones o chats sin dejar rastro de alternativas, riesgos ni aprobador.

**No lo uses (o adáptalo) cuando:** el cambio no altera datos, límites ni dependencias.

## El recorrido de una petición

<!-- atlas:diagrama -->
**El problema.** Un equipo agrega una integración externa que envía datos de clientes a un proveedor. Se decidió en una llamada. Un año después nadie sabe por qué se eligió ese proveedor, qué alternativas había ni quién aceptó el riesgo; la auditoría pide la decisión y no existe.

**La idea.** El equipo propone el cambio con diagrama, límites y alternativas. Seguridad revisa datos, dependencias y controles. La decisión se registra como ADR (propuesto, aprobado, reemplazado) con riesgo residual y aprobador; las decisiones antiguas se conservan.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Detectar el cambio"]
  direction TB
  sp1[" "]:::sep
  c1_1["Disparador de revisión"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Evaluar alternativas"]
  direction TB
  sp2[" "]:::sep
  c2_1["Estados del ADR"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Aprobar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Aprobación obligatoria"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Se agrega un flujo externo sin revisión"]:::amen
  g1_2["No queda rastro de las alternativas consideradas"]:::amen
  g1_3["Se reescribe una decisión aprobada"]:::amen
  g1_4["Aprueba quien no tiene autoridad"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · PL-8"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SA-8"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CM-4"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Detectar el cambio** — _¿Altera un límite?_<br>Si falla: cambios sin revisar.
- **2 · Evaluar alternativas** — _¿Qué otras opciones hubo?_<br>Si falla: decisiones sin respaldo.
- **3 · Aprobar** — _¿Quién decide?_<br>Si falla: aprobaciones sin autoridad.
- **4 · Registrar** — _¿Queda rastro?_<br>Si falla: decisiones perdidas.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Detectar el cambio | Disparador de revisión | [Validacion.md#v02](Validacion.md#v02) |
| 2 · Evaluar alternativas | Estados del ADR | [Validacion.md#v01](Validacion.md#v01) |
| 3 · Aprobar | Aprobación obligatoria | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Se agrega un flujo externo sin revisión](Validacion.md#v02) · [No queda rastro de las alternativas consideradas](Validacion.md#v01) · [Se reescribe una decisión aprobada](Validacion.md#v01) · [Aprueba quien no tiene autoridad](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · PL-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Arquitectura

El mismo recorrido por zonas. Lo que llega del origen no es confiable hasta que el punto de decisión lo valida.

<!-- atlas:arquitectura -->
**1. El recorrido**

El equipo propone (F01) y la revisión aprueba y registra el ADR (F02).

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph ORI["Equipo<br/>&nbsp;"]
  A["👤 Equipo de arquitectura<br/>propone el cambio"]
 end
 subgraph DEC["Revisión<br/>&nbsp;"]
  B["🛡️ Revisión de seguridad<br/>límites, datos, controles, alternativas"]
 end
 subgraph DST["Registro ADR<br/>&nbsp;"]
  C[("⚙️ Registro ADR<br/>decisión versionada")]
 end
 A -->|"F01 · propuesta de cambio"| B
 B -->|"F02 · registro de decisión"| C
 B -->|"F03 · resultado"| A
 style ORI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style DEC fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style DST fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Equipo de arquitectura → Revisión de seguridad | Pull request de documentos y diagrama | system_id, diagram_ref, boundary, alternative | 🔒 interno | El revisor verifica límites, datos, dependencias, controles y alternativas. |
| F02 | Revisión de seguridad → Registro ADR | Merge de ADR versionado | adr_id, status, decision, residual_risk | 🔒 interno | El repositorio exige aprobación por rol y preserva las decisiones reemplazadas. |
| F03 | Revisión de seguridad → Equipo de arquitectura | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Qué queda registrado**

Cada decisión deja un evento correlacionado (F04), sin credenciales ni datos sensibles.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph DEC["Revisión<br/>&nbsp;"]
  B["🛡️ Revisión de seguridad<br/>límites, datos, controles, alternativas"]
 end
 subgraph OPS["Evidencia<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -.->|"F04 · decisión y correlación"| L
 style DEC fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F04 | Revisión de seguridad → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

```mermaid
sequenceDiagram
 participant A as Equipo de arquitectura
 participant B as Revisión de seguridad
 participant C as Registro ADR
 participant L as Registro protegido
 A->>B: F01 pull request con documentos y diagrama de flujo
 B->>B: Verificar límites, datos, dependencias, controles y alternativas
 alt Autorizado
 B->>C: F02 merge de ADR versionado
 C-->>B: Confirmación verificable
 B-->>A: F03 resultado
 else Rechazado
 B-->>A: F03 rechazo genérico
 end
 B->>L: F04 decisión y correlación
```

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Se agrega un flujo externo sin revisión | Revisión obligatoria ante cambio de límite de confianza | Disparador de revisión | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F01 | R · Repudio | No queda rastro de las alternativas consideradas | ADR con alternativas | Estados del ADR | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | T · Manipulación | Se reescribe una decisión aprobada | Historial versionado; reemplazar, no borrar | Estados del ADR | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Aprueba quien no tiene autoridad | Aprobación por rol | Aprobación obligatoria | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Equipo de arquitectura → Revisión de seguridad | Pull request de documentos y diagrama | system_id, diagram_ref, boundary, alternative | 🔒 interno | El revisor verifica límites, datos, dependencias, controles y alternativas. |
| F02 | Revisión de seguridad → Registro ADR | Merge de ADR versionado | adr_id, status, decision, residual_risk | 🔒 interno | El repositorio exige aprobación por rol y preserva las decisiones reemplazadas. |
| F03 | Revisión de seguridad → Equipo de arquitectura | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Revisión de seguridad → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"system_id": "S-01", "diagram_ref": "dfd-01", "boundary": "externo", "alternative": "ALT-02", "adr_id": "ADR-0001", "status": "approved", "residual_risk": "medio"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Estados del ADR | `propuesto, aprobado, reemplazado` | Registro ADR | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PL-8: Security and Privacy Architectures; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-8: Security and Privacy Engineering Principles | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Disparador de revisión | `cambio de límite de confianza` | Revisión de seguridad | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-8: Security and Privacy Engineering Principles; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-4: Impact Analyses | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Aprobación obligatoria | `requerida por rol` | Registro ADR | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PL-8: Security and Privacy Architectures; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: Configuration Change Control | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Estados del ADR | `propuesto, aprobado, reemplazado` | cada ADR tiene un estado y las decisiones reemplazadas se conservan | Se pierde por qué se decidió algo. | Un proceso rígido de estados se puede percibir como burocracia. | V01 |
| Disparador de revisión | `cambio de límite de confianza` | todo cambio de límite de confianza, de datos o de dependencia crítica obliga a revisión | Cambios que alteran la superficie de ataque sin ser vistos. | Disparadores muy amplios saturan a seguridad; muy estrechos dejan cambios sin revisar. | V02 |
| Aprobación obligatoria | `requerida por rol` | la aprobación la da un rol con autoridad, no cualquier autor | Aprueba quien no tiene mandato. | Exigir un rol específico puede retrasar decisiones. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Registro ADR | [Parámetros del componente](config.yaml) | [Estados del ADR](Validacion.md#v01)<br>[Aprobación obligatoria](Validacion.md#v03) |
| Revisión de seguridad | [Parámetros del componente](config.yaml) | [Disparador de revisión](Validacion.md#v02) |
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

- Cambio urgente: ADR retroactivo con plazo.
- Discrepancia entre revisores: escala al comité.
- ADR obsoleto: marcar como reemplazado.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Definir los disparadores.
2. Elegir la plantilla de ADR.
3. Asignar los roles aprobadores.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): PL-8: Security and Privacy Architectures. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SA-8: Security and Privacy Engineering Principles. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-4: Impact Analyses. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-3: Configuration Change Control. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
