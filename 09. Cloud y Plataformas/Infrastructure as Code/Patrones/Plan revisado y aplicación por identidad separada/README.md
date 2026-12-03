# Plan revisado y aplicación por identidad separada

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. El cambio de infraestructura se revisa como un plan, y se aplica ese mismo plan con una identidad separada y acotada.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Revisión del plan, estado protegido, aplicación del mismo plan por digest e identidad restringida |
| Fuera de alcance | Seguridad del repositorio y del pipeline |

## Aplicabilidad

**Úsalo cuando:** la infraestructura se cambia desde código pero nadie revisa qué cambia realmente ni quién lo aplica.

**No lo uses (o adáptalo) cuando:** la infraestructura no se gestiona como código.

## El recorrido de una petición

<!-- atlas:diagrama -->
**El problema.** Un cambio de código parece inocuo, pero el plan resultante expone un almacenamiento al público. Nadie leyó el plan: se aprobó la revisión del texto. Además, la identidad que aplica el cambio tiene permisos de administrador completo, y el archivo de estado, con secretos, está en un lugar sin cifrar.

**La idea.** Un pipeline genera el plan, lo evalúa con políticas y lo presenta para revisión. Solo se aplica el plan aprobado, comprobado por digest, con una identidad distinta de la de quien lo propuso y con permisos acotados. El estado se guarda cifrado y con bloqueo, y tras aplicar se verifica el resultado y el drift.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Revisar el plan"]
  direction TB
  sp1[" "]:::sep
  c1_1["Plan con política de exposición"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Proteger el estado"]
  direction TB
  sp2[" "]:::sep
  c2_1["Estado cifrado y bloqueado"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Aplicar lo aprobado"]
  direction TB
  sp3[" "]:::sep
  c3_1["Aplicación del mismo plan"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Separar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Identidad de aplicación restringida"]:::ctl
  c4_2["Datos excluidos del registro"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v05" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Se aprueba el código pero el plan hace algo distinto"]:::amen
  g1_2["El archivo de estado expone secretos"]:::amen
  g1_3["La identidad de aplicación tiene permisos de administrador"]:::amen
  g1_4["Se aplica un plan distinto al aprobado"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SC-28"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CM-5"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · CM-6"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · SA-11"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Revisar el plan** — _¿Qué cambia de verdad?_<br>Si falla: aprobar texto sin ver el efecto.
- **2 · Proteger el estado** — _¿Dónde vive?_<br>Si falla: secretos expuestos.
- **3 · Aplicar lo aprobado** — _¿Es el mismo plan?_<br>Si falla: cambios no revisados.
- **4 · Separar** — _¿Con qué identidad?_<br>Si falla: poder excesivo.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Revisar el plan | Plan con política de exposición | [Validacion.md#v04](Validacion.md#v04) |
| 2 · Proteger el estado | Estado cifrado y bloqueado | [Validacion.md#v01](Validacion.md#v01) |
| 3 · Aplicar lo aprobado | Aplicación del mismo plan | [Validacion.md#v02](Validacion.md#v02) |
| 4 · Separar | Identidad de aplicación restringida | [Validacion.md#v03](Validacion.md#v03) |
|  | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Se aprueba el código pero el plan hace algo distinto](Validacion.md#v02) · [El archivo de estado expone secretos](Validacion.md#v01) · [La identidad de aplicación tiene permisos de administrador](Validacion.md#v03) · [Se aplica un plan distinto al aprobado](Validacion.md#v02)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SC-28](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-11](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Arquitectura

El mismo recorrido por zonas. Lo que llega del origen no es confiable hasta que el punto de decisión lo valida.

<!-- atlas:arquitectura -->
**1. El recorrido**

El plan se evalúa y revisa (F01) y se aplica el mismo plan aprobado (F02).

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph ORI["Repositorio<br/>&nbsp;"]
  A["👤 Repositorio IaC<br/>propone cambios"]
 end
 subgraph DEC["Runner y gate<br/>&nbsp;"]
  B["🛡️ Runner de plan y gate<br/>plan, política, identidad"]
 end
 subgraph DST["Proveedor cloud<br/>&nbsp;"]
  C[("⚙️ Proveedor cloud<br/>recibe solo lo aprobado")]
 end
 A -->|"F01 · plan y solicitud de cambio"| B
 B -->|"F02 · aplicación del plan 🔒"| C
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
| F01 | Repositorio IaC → Runner de plan y gate | Pull request y plan JSON | commit, plan_digest, resource, public_access | 🔒 interno | El gate evalúa el plan y la política; el revisor comprueba versión y alcance; el estado está protegido. |
| F02 | Runner de plan y gate → Proveedor cloud | API de aplicación con identidad acotada | plan_digest, change_ref, environment | 🔒 confidencial | El runner aplica el plan aprobado, verifica los cambios y el drift posterior. |
| F03 | Runner de plan y gate → Repositorio IaC | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Qué queda registrado**

Cada decisión deja un evento correlacionado (F04), sin credenciales ni datos sensibles.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph DEC["Runner y gate<br/>&nbsp;"]
  B["🛡️ Runner de plan y gate<br/>plan, política, identidad"]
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
| F04 | Runner de plan y gate → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

```mermaid
sequenceDiagram
 participant A as Repositorio IaC
 participant B as Runner de plan y gate
 participant C as Proveedor cloud
 participant L as Registro protegido
 A->>B: F01 pull request y plan JSON
 B->>B: Evaluar plan y política; revisar versión y alcance; proteger el estado
 alt Autorizado
 B->>C: F02 aplicación del plan aprobado con identidad acotada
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
| F01 | T · Manipulación | Se aprueba el código pero el plan hace algo distinto | Revisar el plan, no solo el código | Aplicación del mismo plan | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F01 | I · Divulgación de información | El archivo de estado expone secretos | Estado cifrado y con bloqueo | Estado cifrado y bloqueado | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | La identidad de aplicación tiene permisos de administrador | Identidad restringida al alcance del cambio | Identidad de aplicación restringida | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | T · Manipulación | Se aplica un plan distinto al aprobado | Coincidencia del digest del plan | Aplicación del mismo plan | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Repositorio IaC → Runner de plan y gate | Pull request y plan JSON | commit, plan_digest, resource, public_access | 🔒 interno | El gate evalúa el plan y la política; el revisor comprueba versión y alcance; el estado está protegido. |
| F02 | Runner de plan y gate → Proveedor cloud | API de aplicación con identidad acotada | plan_digest, change_ref, environment | 🔒 confidencial | El runner aplica el plan aprobado, verifica los cambios y el drift posterior. |
| F03 | Runner de plan y gate → Repositorio IaC | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Runner de plan y gate → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"commit": "abc123", "plan_digest": "sha256:<redacted>", "resource": "bucket-lab", "public_access": false, "change_ref": "CH-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Estado cifrado y bloqueado | `cifrado y con bloqueo` | Runner de plan y gate | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-28: Protection of Information at Rest; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: Access Enforcement | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Aplicación del mismo plan | `mismo digest` | Runner de plan y gate | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: Configuration Change Control; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-5: Access Restrictions for Change | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Identidad de aplicación restringida | `separada y acotada` | Proveedor cloud | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: Least Privilege; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: Separation of Duties | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Plan con política de exposición | `evaluación obligatoria` | Runner de plan y gate | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-6: Configuration Settings; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-11: Developer Testing and Evaluation | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Estado cifrado y bloqueado | `cifrado y con bloqueo` | el estado se guarda cifrado, con acceso mínimo y bloqueo contra aplicaciones concurrentes | El estado filtra secretos o se corrompe por cambios simultáneos. | El bloqueo puede dejar un cambio atascado; se prevé liberación auditada. | V01 |
| Aplicación del mismo plan | `mismo digest` | solo se aplica el plan cuyo digest fue aprobado | Se aplica algo distinto de lo revisado. | Cambios menores obligan a repetir la revisión. | V02 |
| Identidad de aplicación restringida | `separada y acotada` | la identidad que aplica es distinta de la de quien propone y solo tiene lo necesario para ese cambio | Un cambio comprometido controla toda la cuenta. | Permisos muy ajustados requieren mantenimiento por proyecto. | V03 |
| Plan con política de exposición | `evaluación obligatoria` | el plan se evalúa con políticas que bloquean exposición pública no autorizada | Un cambio inocuo expone recursos. | Políticas muy generales producen falsos positivos. | V04 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Runner de plan y gate | [Parámetros del componente](config.yaml) | [Estado cifrado y bloqueado](Validacion.md#v01)<br>[Aplicación del mismo plan](Validacion.md#v02)<br>[Plan con política de exposición](Validacion.md#v04) |
| Proveedor cloud | [Parámetros del componente](config.yaml) | [Identidad de aplicación restringida](Validacion.md#v03) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v05) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado: pasa; se comprobó que falla si se relaja un valor. |


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Estado bloqueado: liberación auditada.
- Drift detectado: revisión del cambio manual y reconciliación.
- Plan rechazado: corregir el código, no omitir el gate.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Activar el plan en el pipeline.
2. Proteger el estado.
3. Separar la identidad de aplicación.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-28: Protection of Information at Rest. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-3: Access Enforcement. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-3: Configuration Change Control. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-5: Access Restrictions for Change. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-6: Least Privilege. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-5: Separation of Duties. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-6: Configuration Settings. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SA-11: Developer Testing and Evaluation. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
