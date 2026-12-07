# Pull request protegido y revisión independiente

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Los cambios llegan a las ramas protegidas solo por pull request con revisión independiente y pruebas ligadas al commit exacto.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Protección de ramas, revisión independiente, pruebas vinculadas al commit y descarte de revisiones obsoletas |
| Fuera de alcance | Seguridad del pipeline y del artefacto |

## Aplicabilidad

**Úsalo cuando:** cualquier persona con acceso puede subir directamente a la rama principal y revisar su propio cambio.

**No lo uses (o adáptalo) cuando:** la protección de ramas ya impone revisión independiente con evidencia.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Una persona con acceso de escritura sube directamente a `main` un cambio que desactiva una validación «mientras prueba». Nadie lo ve hasta que el defecto llega a producción. Aunque el proceso decía «revisión obligatoria», la persona era administradora y lo omitió.

**La idea.** La rama principal acepta cambios solo mediante pull request, con una revisión de alguien distinto del autor y con las pruebas hechas sobre el commit que se fusiona. Si el cambio cambia de forma relevante después de la revisión, esta se descarta; los administradores no tienen una vía de evasión silenciosa.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El desarrollador abre un pull request**

El cambio llega por pull request; no se escribe directo en la rama protegida.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph DEV["Desarrollador<br/>&nbsp;"]
  A["👤 Desarrollador<br/>propone cambios"]
 end
 subgraph GIT["Servicio Git<br/>&nbsp;"]
  B["🛡️ Servicio Git<br/>reglas de la rama"]
 end
 A -->|"F01 · push o pull request"| B
 B -->|"F03 · resultado"| A
 style DEV fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style GIT fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Desarrollador → Servicio Git | HTTPS o SSH autenticado | actor, branch, commit, pr_id | 🔒 interno | El servicio verifica permisos y reglas; las pruebas se vinculan al commit exacto. |
| F03 | Servicio Git → Desarrollador | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Verificaciones y revisión independiente**

Las verificaciones deben pasar y la revisión la hace alguien distinto al autor.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph GIT["Servicio Git<br/>&nbsp;"]
  B["🛡️ Servicio Git<br/>reglas de la rama"]
  CHK{{"🤖 Verificaciones requeridas"}}
  OWN["👥 CODEOWNERS<br/>revisión independiente"]
 end
 B -->|"F05 · verificaciones requeridas"| CHK
 B -->|"F06 · solicitar revisión del dueño"| OWN
 style GIT fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Servicio Git → Verificaciones requeridas | Estado de verificación | checks, resultado | 🔒 interno | Todas deben pasar |
| F06 | Servicio Git → CODEOWNERS | Solicitud de revisión | rutas, revisores | 🔒 interno | El autor no puede aprobar su cambio |

**3. Se integra con trazabilidad**

Solo se integra si todo está en verde; el historial no se reescribe.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph GIT["Servicio Git<br/>&nbsp;"]
  B["🛡️ Servicio Git<br/>reglas de la rama"]
 end
 subgraph RAM["Rama protegida<br/>&nbsp;"]
  C[("⚙️ Rama protegida<br/>solo cambios revisados")]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · fusión autorizada"| C
 B -.->|"F04 · decisión y correlación"| L
 style GIT fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style RAM fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Servicio Git → Rama protegida | Fusión autorizada | target_branch, commit, review_ref, checks | 🔒 interno | El repositorio verifica una revisión válida y que no haya evasión no autorizada. |
| F04 | Servicio Git → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟪 Datos. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Desarrollador<br/>propone cambios
 participant n_B as 🛡️ Servicio Git<br/>reglas de la rama
 participant n_CHK as 🤖 Verificaciones requeridas
 participant n_OWN as 👥 CODEOWNERS<br/>revisión independiente
 participant n_C as ⚙️ Rama protegida<br/>solo cambios revisados
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. El desarrollador abre un pull request
 n_A->>n_B: F01 · push o pull request
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_OWN: 2. Verificaciones y revisión independiente
 n_B->>n_CHK: F05 · verificaciones requeridas
 n_B->>n_OWN: F06 · solicitar revisión del dueño
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se integra con trazabilidad
 n_B->>n_C: F02 · fusión autorizada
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
 subgraph S1["1 · Cerrar la rama"]
  direction TB
  sp1[" "]:::sep
  c1_1["Push directo restringido"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Revisar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Revisión independiente"]:::ctl
  c2_2["Revisión obsoleta descartada"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Verificar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Verificaciones definidas por política"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/Validacion.md#v05" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Subida directa a la rama protegida"]:::amen
  g1_2["Autoaprobación del propio cambio"]:::amen
  g1_3["Se cambia el código después de la revisión"]:::amen
  g1_4["No se puede demostrar quién aprobó qué"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SA-11"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Cerrar la rama** — _¿Quién puede escribir?_<br>Si falla: subidas directas.
- **2 · Revisar** — _¿Quién aprueba?_<br>Si falla: autoaprobación.
- **3 · Verificar** — _¿Qué se probó y sobre qué commit?_<br>Si falla: pruebas de otra versión.
- **4 · Registrar** — _¿Quién aprobó qué?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Cerrar la rama | Push directo restringido | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Revisar | Revisión independiente | [Validacion.md#v02](Validacion.md#v02) |
|  | Revisión obsoleta descartada | [Validacion.md#v03](Validacion.md#v03) |
| 3 · Verificar | Verificaciones definidas por política | [Validacion.md#v04](Validacion.md#v04) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Subida directa a la rama protegida](Validacion.md#v01) · [Autoaprobación del propio cambio](Validacion.md#v02) · [Se cambia el código después de la revisión](Validacion.md#v03) · [No se puede demostrar quién aprobó qué](Validacion.md#v04)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-11](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Subida directa a la rama protegida | Push directo restringido | Push directo restringido | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | S · Suplantación | Autoaprobación del propio cambio | Revisión de una persona distinta del autor | Revisión independiente | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | T · Manipulación | Se cambia el código después de la revisión | Descartar la revisión ante cambios relevantes | Revisión obsoleta descartada | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | R · Repudio | No se puede demostrar quién aprobó qué | Revisión y verificaciones vinculadas al commit | Verificaciones definidas por política | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Desarrollador → Servicio Git | HTTPS o SSH autenticado | actor, branch, commit, pr_id | 🔒 interno | El servicio verifica permisos y reglas; las pruebas se vinculan al commit exacto. |
| F05 | Servicio Git → Verificaciones requeridas | Estado de verificación | checks, resultado | 🔒 interno | Todas deben pasar |
| F06 | Servicio Git → CODEOWNERS | Solicitud de revisión | rutas, revisores | 🔒 interno | El autor no puede aprobar su cambio |
| F02 | Servicio Git → Rama protegida | Fusión autorizada | target_branch, commit, review_ref, checks | 🔒 interno | El repositorio verifica una revisión válida y que no haya evasión no autorizada. |
| F03 | Servicio Git → Desarrollador | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Servicio Git → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"actor": "<rol-redacted>", "branch": "main", "commit": "abc123", "pr_id": "PR-01", "review_ref": "rv-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Push directo restringido | `restringido` | Servicio Git | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: Configuration Change Control | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Revisión independiente | `persona distinta del autor` | Servicio Git | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: Separation of Duties | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Revisión obsoleta descartada | `ante cambio relevante` | Servicio Git | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: Configuration Change Control | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Verificaciones definidas por política | `según el riesgo` | Servicio Git | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-11: Developer Testing and Evaluation | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Push directo restringido | `restringido` | la rama protegida no acepta subidas directas, tampoco de administradores | Cambios sin revisión llegan a producción. | Impedirlo también a administradores retrasa emergencias; se prevé una vía auditada. | V01 |
| Revisión independiente | `persona distinta del autor` | al menos una aprobación de una persona distinta del autor y con permiso sobre el código | El autor aprueba su propio cambio. | Equipos muy pequeños no tienen revisor disponible; se define un sustituto. | V02 |
| Revisión obsoleta descartada | `ante cambio relevante` | una revisión se descarta si cambia el código aprobado | Se aprueba una versión y se fusiona otra. | Descartar por cualquier cambio obliga a revisar de nuevo cambios mínimos. | V03 |
| Verificaciones definidas por política | `según el riesgo` | las verificaciones obligatorias dependen del riesgo del repositorio y se ejecutan sobre el commit que se fusiona | Se fusiona sin pruebas o con resultados de otro commit. | Exigir todo a todos frena y empuja a evadir. | V04 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Servicio Git | [Parámetros del componente](config.yaml) | [Push directo restringido](Validacion.md#v01)<br>[Revisión independiente](Validacion.md#v02)<br>[Revisión obsoleta descartada](Validacion.md#v03)<br>[Verificaciones definidas por política](Validacion.md#v04) |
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

- Emergencia: vía de evasión auditada, con aviso inmediato y revisión posterior.
- Revisor ausente: sustituto definido; sin sustituto, no se fusiona.
- Cuenta de administrador comprometida: la política exige revisión también a administradores.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Activar la protección de ramas.
2. Definir las verificaciones por riesgo.
3. Auditar las evasiones.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-3: Configuration Change Control. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-5: Separation of Duties. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SA-11: Developer Testing and Evaluation. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
