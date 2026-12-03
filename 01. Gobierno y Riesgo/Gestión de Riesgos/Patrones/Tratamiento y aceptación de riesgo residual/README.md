# Tratamiento y aceptación de riesgo residual

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Un riesgo se evalúa con una escala aprobada, se trata y, si se acepta, lo acepta una autoridad delegada con fecha de expiración.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Escala aprobada, evaluación estructurada, tratamiento, autoridad de aceptación y expiración obligatoria |
| Fuera de alcance | Cálculo cuantitativo avanzado de riesgo |

## Aplicabilidad

**Úsalo cuando:** los riesgos se aceptan de hecho por inacción, sin dueño, sin límite de tiempo y con escalas no comparables.

**No lo uses (o adáptalo) cuando:** no hay un proceso de riesgo ni autoridades definidas.

## El recorrido de una petición

<!-- atlas:diagrama -->
**El problema.** Un servicio crítico tiene una vulnerabilidad sin corregir. Nadie la acepta formalmente: simplemente queda en la lista. Dos años después, una auditoría pregunta quién aceptó ese riesgo y hasta cuándo; nadie lo sabe, y la escala usada por cada equipo es distinta.

**La idea.** El dueño del servicio describe el escenario con una escala aprobada. El evaluador comprueba activo, fuentes, impacto y controles existentes. Si se decide aceptar el riesgo, la autoridad delegada lo acepta con una fecha de expiración tras la cual debe revisarse.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Describir"]
  direction TB
  sp1[" "]:::sep
  c1_1["Escala de riesgo aprobada"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Decidir tratamiento"]
  direction TB
  sp2[" "]:::sep
  c2_1["Autoridad de aceptación delegada"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Aceptar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Expiración de la aceptación"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Escalas distintas que no se pueden comparar"]:::amen
  g1_2["El riesgo no tiene dueño"]:::amen
  g1_3["Un riesgo crítico lo acepta quien no tiene autoridad"]:::amen
  g1_4["Un riesgo aceptado nunca se revisa"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · RA-3"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · PM-9"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · RA-7"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CA-5"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Describir** — _¿Qué escenario?_<br>Si falla: riesgos mal formulados.
- **2 · Decidir tratamiento** — _¿Mitigar, transferir, aceptar?_<br>Si falla: inacción disfrazada.
- **3 · Aceptar** — _¿Quién y hasta cuándo?_<br>Si falla: aceptaciones eternas.
- **4 · Registrar** — _¿Queda rastro?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Describir | Escala de riesgo aprobada | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Decidir tratamiento | Autoridad de aceptación delegada | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Aceptar | Expiración de la aceptación | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Escalas distintas que no se pueden comparar](Validacion.md#v01) · [El riesgo no tiene dueño](Validacion.md#v01) · [Un riesgo crítico lo acepta quien no tiene autoridad](Validacion.md#v02) · [Un riesgo aceptado nunca se revisa](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · RA-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PM-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · RA-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-5](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Arquitectura

El mismo recorrido por zonas. Lo que llega del origen no es confiable hasta que el punto de decisión lo valida.

<!-- atlas:arquitectura -->
**1. El recorrido**

El dueño describe el riesgo (F01) y se trata o se acepta con expiración (F02).

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph ORI["Dueño<br/>&nbsp;"]
  A["👤 Dueño de servicio<br/>describe el escenario"]
 end
 subgraph DEC["Evaluación<br/>&nbsp;"]
  B["🛡️ Evaluación de riesgo<br/>escala, activo, controles"]
 end
 subgraph DST["Registro<br/>&nbsp;"]
  C[("⚙️ Registro y tratamiento<br/>tratamiento y aceptación")]
 end
 A -->|"F01 · evaluación"| B
 B -->|"F02 · tratamiento y aceptación"| C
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
| F01 | Dueño de servicio → Evaluación de riesgo | Formulario estructurado | asset_id, scenario, impact, exposure | 🔒 interno | El evaluador comprueba activo, fuentes, impacto y control existente; no suma escalas distintas. |
| F02 | Evaluación de riesgo → Registro y tratamiento | Flujo de tratamiento | risk_id, residual_rating, treatment, acceptance_expiry | 🔒 interno | El dueño y la autoridad verifican el riesgo residual y la fecha de expiración. |
| F03 | Evaluación de riesgo → Dueño de servicio | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Qué queda registrado**

Cada decisión deja un evento correlacionado (F04), sin credenciales ni datos sensibles.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph DEC["Evaluación<br/>&nbsp;"]
  B["🛡️ Evaluación de riesgo<br/>escala, activo, controles"]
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
| F04 | Evaluación de riesgo → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

```mermaid
sequenceDiagram
 participant A as Dueño de servicio
 participant B as Evaluación de riesgo
 participant C as Registro y tratamiento
 participant L as Registro protegido
 A->>B: F01 formulario estructurado
 B->>B: Comprobar activo, fuentes, impacto y control existente, no sumar escalas
 alt Autorizado
 B->>C: F02 flujo de tratamiento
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
| F01 | T · Manipulación | Escalas distintas que no se pueden comparar | Escala aprobada única | Escala de riesgo aprobada | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | R · Repudio | El riesgo no tiene dueño | Dueño obligatorio del servicio | Escala de riesgo aprobada | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Un riesgo crítico lo acepta quien no tiene autoridad | Autoridad de aceptación delegada | Autoridad de aceptación delegada | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | R · Repudio | Un riesgo aceptado nunca se revisa | Expiración obligatoria | Expiración de la aceptación | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Dueño de servicio → Evaluación de riesgo | Formulario estructurado | asset_id, scenario, impact, exposure | 🔒 interno | El evaluador comprueba activo, fuentes, impacto y control existente; no suma escalas distintas. |
| F02 | Evaluación de riesgo → Registro y tratamiento | Flujo de tratamiento | risk_id, residual_rating, treatment, acceptance_expiry | 🔒 interno | El dueño y la autoridad verifican el riesgo residual y la fecha de expiración. |
| F03 | Evaluación de riesgo → Dueño de servicio | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Evaluación de riesgo → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"risk_id": "R-01", "asset_id": "A-01", "scenario": "<redacted>", "residual_rating": "alto", "treatment": "aceptar", "acceptance_expiry": "2030-01-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Escala de riesgo aprobada | `aprobada` | Evaluación de riesgo | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-3: Risk Assessment; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-9: Risk Management Strategy | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Autoridad de aceptación delegada | `según severidad` | Registro y tratamiento | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-7: Risk Response; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-9: Risk Management Strategy | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Expiración de la aceptación | `obligatoria` | Registro y tratamiento | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-7: Risk Response; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-5: Plan of Action and Milestones | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Escala de riesgo aprobada | `aprobada` | una única escala aprobada de impacto y probabilidad para toda la organización | Riesgos incomparables. | Una escala demasiado granular se aplica con inconsistencia. | V01 |
| Autoridad de aceptación delegada | `según severidad` | la aceptación de un riesgo requiere la autoridad delegada que corresponde a su severidad | Riesgos críticos aceptados por quien no puede. | Exigir niveles altos para todo satura a la dirección. | V02 |
| Expiración de la aceptación | `obligatoria` | todo riesgo aceptado tiene una fecha de expiración tras la cual se revisa | Aceptaciones eternas sin revisión. | Plazos cortos generan revisiones repetitivas; largos dejan riesgos envejecer. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Evaluación de riesgo | [Parámetros del componente](config.yaml) | [Escala de riesgo aprobada](Validacion.md#v01) |
| Registro y tratamiento | [Parámetros del componente](config.yaml) | [Autoridad de aceptación delegada](Validacion.md#v02)<br>[Expiración de la aceptación](Validacion.md#v03) |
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

- Riesgo que cambia: reevaluar antes de la expiración.
- Autoridad ausente: suplente delegado.
- Riesgo sin dueño: escalar al comité.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Aprobar la escala.
2. Definir autoridades por severidad.
3. Fijar plazos de expiración.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): RA-3: Risk Assessment. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): PM-9: Risk Management Strategy. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): RA-7: Risk Response. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CA-5: Plan of Action and Milestones. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
