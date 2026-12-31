# Pull request protegido y revisión independiente

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Los cambios llegan a las ramas protegidas solo por pull request con revisión independiente y pruebas ligadas al commit exacto.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-22, citas leídas contra la fuente por un agente (tanda 4 de la ola 1); revisión independiente aprobada (v2, 2026-12-22; [revisión](../../../../.atlas/decisiones/evidencia/ola-07/revisiones/2026-12-22-030553-review-parte-A-aprobada.md)), sin revisión humana |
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
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · fusión autorizada"| C
 B -.->|"F04 · decisión y correlación"| L
 style GIT fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style RAM fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Servicio Git → Rama protegida | Fusión autorizada | target_branch, commit, review_ref, checks | 🔒 interno | El repositorio verifica una revisión válida y que no haya evasión no autorizada. |
| F04 | Servicio Git → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟪 Datos · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F06 se detallan en «Detalle de interfaces y datos»._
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
  c1_2["Evasión de emergencia auditada"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Revisar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Revisión independiente"]:::ctl
  c2_2["Revisión obsoleta descartada"]:::ctl
  c2_3["Revisión del dueño de la ruta"]:::ctl
  c2_4["Cambios a CODEOWNERS revisados por su dueño"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3 ~~~ c2_4
 end
 subgraph S3["3 · Verificar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Verificaciones definidas por política"]:::ctl
  c3_2["Verificaciones ligadas al commit fusionado"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c2_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/Validacion.md#v06" "Abrir en el repositorio" _blank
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
  g1_5["Una verificación de otro commit habilita la fusión"]:::amen
  g1_6["Una persona sin autoridad sobre la ruta aprueba"]:::amen
  g1_7["El cambio se quita la revisión del dueño"]:::amen
  g1_8["Una evasión de emergencia sin rastro"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SA-11"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CM-5"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · SA-15"]:::fund
  g2_6["OWASP Cheat Sheet Series · Logging"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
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
|  | Evasión de emergencia auditada | [Validacion.md#v09](Validacion.md#v09) |
| 2 · Revisar | Revisión independiente | [Validacion.md#v02](Validacion.md#v02) |
|  | Revisión obsoleta descartada | [Validacion.md#v03](Validacion.md#v03) |
|  | Revisión del dueño de la ruta | [Validacion.md#v07](Validacion.md#v07) |
|  | Cambios a CODEOWNERS revisados por su dueño | [Validacion.md#v08](Validacion.md#v08) |
| 3 · Verificar | Verificaciones definidas por política | [Validacion.md#v04](Validacion.md#v04) |
|  | Verificaciones ligadas al commit fusionado | [Validacion.md#v06](Validacion.md#v06) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Subida directa a la rama protegida](Validacion.md#v01) · [Autoaprobación del propio cambio](Validacion.md#v02) · [Se cambia el código después de la revisión](Validacion.md#v03) · [No se puede demostrar quién aprobó qué](Validacion.md#v04) · [Una verificación de otro commit habilita la fusión](Validacion.md#v06) · [Una persona sin autoridad sobre la ruta aprueba](Validacion.md#v07) · [El cambio se quita la revisión del dueño](Validacion.md#v08) · [Una evasión de emergencia sin rastro](Validacion.md#v09)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-15](README.md#estándares-y-fundamentos-técnicos) · [OWASP Cheat Sheet Series · Logging](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Subida directa a la rama protegida | Push directo restringido | Push directo restringido | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | S · Suplantación | Autoaprobación del propio cambio | Revisión de una persona distinta del autor | Revisión independiente | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F05 | T · Manipulación | El resultado de la verificación corresponde a otro commit o lo publica quien no es el verificador requerido y se fusiona con datos falsos | Resultados ligados al commit que se fusiona y publicados por el verificador requerido | Verificaciones ligadas al commit fusionado | [V06](Validacion.md#v06) | guía manual, no ejecutado |
| F06 | E · Elevación de privilegios | Una persona sin autoridad sobre la ruta aprueba el cambio | Exigir la aprobación de un dueño de la ruta modificada | Revisión del dueño de la ruta | [V07](Validacion.md#v07) | guía manual, no ejecutado |
| F06 | T · Manipulación | El propio cambio modifica el archivo de dueños y se quita la revisión del dueño | Los cambios al archivo de dueños requieren la aprobación de un dueño actual | Cambios a CODEOWNERS revisados por su dueño | [V08](Validacion.md#v08) | guía manual, no ejecutado |
| F02 | T · Manipulación | Se cambia el código después de la revisión | Descartar la revisión ante cambios relevantes | Revisión obsoleta descartada | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | R · Repudio | No se puede demostrar quién aprobó qué | Revisión y verificaciones vinculadas al commit | Verificaciones definidas por política | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | R · Repudio | Una evasión de emergencia de la regla de la rama no deja registro ni aviso | Registro de toda evasión con aviso inmediato y revisión posterior | Evasión de emergencia auditada | [V09](Validacion.md#v09) | guía manual, no ejecutado |
<!-- /atlas:stride -->

Todos los flujos tienen al menos una fila STRIDE. La fila de F03 («la respuesta revela por qué falló la validación») es el texto de la plantilla común que comparten 79 patrones de la biblioteca; no se modificó y su relación con el pull request es débil.

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) de las filas nuevas.**

| Flujo | Criterio | Razón |
|---|---|---|
| F04 · decisión y correlación (fila R de la evasión) | Cruza un límite de confianza y es administrativo | Va del servicio Git (zona «Servicio Git») al registro (zona «Rama protegida»). Una evasión de emergencia es una acción administrativa; sin registro y aviso no se puede reconstruir quién la usó. |
| F05 · verificaciones requeridas | Excepción declarada del patrón: no cumple ninguno de los tres criterios de ADR-003 (ambos extremos están en la zona «Servicio Git», la clasificación es «interno» y el flujo lleva `checks, resultado`, sin identidad) | Se analiza porque la decisión de fusionar depende de quién publicó el estado de una verificación y de sobre qué commit; ese dato (el publicador y el commit) no viaja en el flujo tal como está modelado, y por eso la fila queda como excepción y no como «toca identidad». |
| F06 · solicitar revisión del dueño | Toca identidad | Ambos extremos están en la zona «Servicio Git». Se analiza porque quién cuenta como dueño de la ruta, y quién puede cambiar esa lista, decide quién puede aprobar. |

Ningún flujo de este patrón se declara «sin análisis STRIDE». Las filas nuevas no cubren lo que ninguna fuente leída ni el modelo respaldan: no hay amenazas inventadas para F03.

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
| Push directo restringido | `restringido` | Servicio Git | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-5 Access Restrictions for Change: pide «Define, document, approve, and enforce physical and logical access restrictions associated with changes to the system», y la guía dice que se permite iniciar cambios solo a «qualified and authorized individuals»; CM-3 Configuration Change Control: pide revisar los cambios propuestos y aprobarlos o rechazarlos «with explicit consideration for security and privacy impact analyses». Ninguno habla de ramas, de pull requests ni de administradores: cerrar el push directo, también a administradores, es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Revisión independiente | `persona distinta del autor` | Servicio Git | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5 Separation of Duties: pide «Define system access authorizations to support separation of duties»; la guía incluye «dividing mission or business functions and support functions among different individuals or roles». El control no dice que el revisor de un cambio deba ser distinto de su autor; esa regla concreta es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Revisión obsoleta descartada | `ante cambio relevante` | Servicio Git | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3 Configuration Change Control: pide revisar los cambios propuestos y aprobarlos o rechazarlos, y la guía incluye entre los cambios controlados los «unscheduled or unauthorized changes». El control no dice que una aprobación se invalide cuando el cambio aprobado cambia, ni qué es un cambio relevante: ambos son criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Verificaciones definidas por política | `según el riesgo` | Servicio Git | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-11 Developer Testing and Evaluation: pide al desarrollador «Produce evidence of the execution of the assessment plan and the results of the testing and evaluation»; la guía dice que el plan incluye «the types of analyses, testing, evaluation, and reviews» y «the frequency of the ongoing testing and evaluation». El control no dice que las verificaciones sean requisito para fusionar ni que dependan del riesgo del repositorio (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [OWASP Cheat Sheet Series, Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · «Data to exclude»: «The following should usually not be recorded directly in the logs, but instead should be removed, masked, sanitized, hashed, or encrypted», con access tokens, authentication passwords, database connection strings y encryption keys and other primary secrets entre los datos listados; la hoja dice «usually» y el patrón lo exige siempre; contrastada con el texto fuente de OWASP; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3 Content of Audit Records: define qué debe contener un registro de auditoría; no trata la exclusión de credenciales (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Verificaciones ligadas al commit fusionado | `commit exacto` | Verificaciones requeridas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-11 Developer Testing and Evaluation: pide producir «evidence of the execution of the assessment plan and the results of the testing and evaluation»; CM-3(2) Testing, Validation, and Documentation of Changes: pide «Test, validate, and document changes to the system before finalizing the implementation of the changes». Ninguno nombra commits ni dice que el resultado deba corresponder a la versión exacta que se fusiona; esa ligadura es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Revisión del dueño de la ruta | `dueño de la ruta` | CODEOWNERS | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3 Configuration Change Control, guía: los procesos de gestión de cambios incluyen «Configuration Control Boards or Change Advisory Boards that review and approve proposed changes»; CM-5 Access Restrictions for Change: la guía dice que se permite iniciar cambios solo a «qualified and authorized individuals». Ninguno habla de dueños de código ni de rutas: exigir la aprobación del dueño de cada ruta modificada es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Cambios a CODEOWNERS revisados por su dueño | `requerida` | CODEOWNERS | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-15 Development Process, Standards, and Tools: pide documentar y asegurar «the integrity of changes to the process and/or tools used in development», y la guía dice que esa integridad requiere «configuration control throughout the system development life cycle to track authorized changes and prevent unauthorized changes»; CM-5 Access Restrictions for Change: pide definir, aprobar y hacer cumplir las restricciones de acceso asociadas a los cambios. Ninguno nombra el archivo de dueños; tratarlo como configuración del control revisada por sus dueños es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Evasión de emergencia auditada | `auditada` | Servicio Git | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-5(1) Automated Access Enforcement and Audit Records: pide «Automatically generate audit records of the enforcement actions», y la guía dice que se registran los accesos asociados a aplicar cambios «to support after-the-fact actions should organizations discover any unauthorized changes». El control no habla de evasiones de emergencia, del aviso inmediato ni de la revisión posterior: esos plazos son criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
<!-- /atlas:parametros -->

### Parámetros sin fundamento normativo

| Parámetro | Valor | Qué se buscó y qué falta |
|---|---|---|
| Push directo restringido | `restringido` | CM-5 pide definir y hacer cumplir restricciones de acceso a los cambios y CM-3 pide revisar y aprobar los cambios. Ninguno habla de ramas ni de administradores; cerrar el push directo también a administradores es criterio del patrón |
| Revisión independiente | `persona distinta del autor` | AC-5 pide definir autorizaciones que apoyen la separación de funciones. No dice que el revisor de un cambio deba ser distinto de su autor |
| Revisión obsoleta descartada | `ante cambio relevante` | CM-3 pide revisar y aprobar los cambios. Ninguna fuente leída dice que una aprobación se invalide cuando el cambio aprobado cambia, ni define qué es un cambio relevante; el patrón descarta ante cualquier cambio del código aprobado (ver «Riesgo residual y límites») |
| Verificaciones definidas por política | `según el riesgo` | SA-11 pide producir la evidencia de las pruebas; la guía habla de tipos y frecuencia. No dice que sean requisito para fusionar ni que dependan del riesgo del repositorio |
| Verificaciones ligadas al commit fusionado | `commit exacto` | SA-11 pide la evidencia de las pruebas y CM-3(2) pide probar y validar los cambios antes de finalizar su implementación. Ninguna nombra commits ni la ligadura entre el resultado y la versión fusionada |
| Revisión del dueño de la ruta | `dueño de la ruta` | La guía de CM-3 menciona consejos que revisan y aprueban cambios y la de CM-5 limita quién inicia cambios. Ninguna habla de dueños por ruta |
| Cambios a CODEOWNERS revisados por su dueño | `requerida` | SA-15 pide asegurar la integridad de los cambios al proceso y a las herramientas de desarrollo y CM-5 pide hacer cumplir las restricciones de acceso. Ninguna nombra el archivo de dueños |
| Evasión de emergencia auditada | `auditada` | CM-5(1) pide generar registros de auditoría de las acciones de cumplimiento. No habla de evasiones de emergencia, del aviso inmediato ni de la revisión posterior |
| Datos excluidos del registro | `credenciales y tokens` | La hoja de Logging dice «usually» y el patrón lo exige siempre; AU-3 no trata la exclusión de credenciales |

Ningún parámetro queda como hipótesis pura: cada uno tiene una cláusula leída que respalda la práctica con cobertura parcial dicha en la cita. El valor concreto es siempre criterio del patrón.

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
| Verificaciones ligadas al commit fusionado | `commit exacto` | el resultado de cada verificación requerida corresponde al commit que se fusiona y lo publica el verificador requerido; un commit nuevo invalida los resultados anteriores | Se fusiona una versión con los resultados de otra, o con un estado publicado por quien no es el verificador. | Re-ejecutar las verificaciones tras cada commit alarga la integración; se compensa con verificaciones incrementales. | V06 |
| Revisión del dueño de la ruta | `dueño de la ruta` | un cambio que toca una ruta con dueño requiere la aprobación de uno de sus dueños, distinto del autor; la aprobación de otra persona con permiso de escritura no la sustituye | Una persona sin autoridad sobre la ruta aprueba un cambio sobre ella. | Rutas sin dueño disponible bloquean la integración; se define un dueño suplente por ruta. | V07 |
| Cambios a CODEOWNERS revisados por su dueño | `requerida` | todo cambio al archivo de dueños o a las reglas de la rama requiere la aprobación de un dueño actual de la ruta afectada, distinto del autor | Un cambio se quita a sí mismo la revisión del dueño y se aprueba sin ella. | Cambiar dueños exige coordinar con los dueños actuales; se prevé una vía de relevo cuando un dueño ya no está. | V08 |
| Evasión de emergencia auditada | `auditada` | toda evasión de la regla de la rama deja un registro con quién, qué commit y motivo, genera un aviso inmediato y se revisa después; no existe evasión sin registro | Una evasión «de emergencia» no deja rastro y se vuelve la vía habitual. | Exigir aviso y revisión posterior desanima la evasión legítima en una emergencia real; se acepta ese costo. | V09 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Servicio Git | [Parámetros del componente](config.yaml) | [Push directo restringido](Validacion.md#v01)<br>[Revisión independiente](Validacion.md#v02)<br>[Revisión obsoleta descartada](Validacion.md#v03)<br>[Verificaciones definidas por política](Validacion.md#v04)<br>[Evasión de emergencia auditada](Validacion.md#v09) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v05) |
| Verificaciones requeridas | [Parámetros del componente](config.yaml) | [Verificaciones ligadas al commit fusionado](Validacion.md#v06) |
| CODEOWNERS | [Parámetros del componente](config.yaml) | [Revisión del dueño de la ruta](Validacion.md#v07)<br>[Cambios a CODEOWNERS revisados por su dueño](Validacion.md#v08) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado sin conexión el 2026-12-22: 23 verificaciones pasan. En copias con un valor relajado cada vez (`repo.direct_push`, `independent_review`, `stale_review`, `required_checks`, `checks_bound_to_commit`, `code_owner_review`, `codeowners_change_review`, `emergency_bypass`, `audit.exclude` y `audit.fields` con `credentials`), una regla falla por cada valor, diez en total. |

Los nueve casos de [Validacion.md](Validacion.md) son guías manuales en un laboratorio autorizado. Ninguno se escribió como prueba automática: necesitan un servicio Git con reglas de rama, un verificador y un registro reales, y el patrón no define cuáles. No se ejecutó nada contra un entorno real.


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Emergencia: vía de evasión auditada, con aviso inmediato y revisión posterior.
- Revisor ausente: sustituto definido; sin sustituto, no se fusiona.
- Cuenta de administrador comprometida: la política exige revisión también a administradores.

## Riesgo residual y límites

- **Qué es un cambio relevante:** el parámetro «Revisión obsoleta descartada» dice «ante cambio relevante», pero ninguna fuente leída lo define. El caso V03 prueba el descarte ante un commit nuevo que cambia el código aprobado; qué cambios menores (mensaje, rebase sin diferencias) no descartan la revisión queda sin fijar.
- **Equipos pequeños y dueños suplentes:** el patrón pide suplentes (V07, «Operación»), pero no define cuántos dueños mínimos por ruta ni qué pasa cuando el autor es el único dueño más allá de bloquear la fusión.
- **Quién puede evadir en una emergencia:** «Evasión de emergencia auditada» exige registro, aviso y revisión posterior, pero no define quién la autoriza ni el plazo de la revisión posterior; ninguna fuente leída lo fija.
- **Qué configura el servicio Git:** el patrón no define la tecnología del servicio Git. Cómo expresa cada plataforma las reglas de rama, las verificaciones obligatorias y los dueños de ruta no se revisó, y la documentación propietaria de las plataformas no se usó como fuente.
- **Uso del OWASP Cheat Sheet Series como fuente:** decisión abierta del programa ([ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md)). Solo lo usa «Datos excluidos del registro»; sin su aprobación queda apoyado solo en AU-3, que no cubre la exclusión.
- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y la hoja de Logging de OWASP con su texto, el 2026-12-22. OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real.

## Adopción

1. Activar la protección de ramas.
2. Definir las verificaciones por riesgo.
3. Auditar las evasiones.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-3, CM-3(2), CM-5, CM-5(1), AC-5, SA-11, SA-15 y AU-3. Texto y guía contrastados con el catálogo OSCAL 5.2.0. CM-3 y CM-5 no hablan de ramas ni de administradores; AC-5 no nombra al autor de un cambio; SA-11 no dice que las verificaciones condicionen la fusión; ninguno nombra el archivo de dueños; CM-5(1) no trata las evasiones de emergencia; AU-3 no cubre la exclusión de credenciales. Cobertura parcial dicha en cada cita.
- [OWASP Cheat Sheet Series, Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): datos que no deben registrarse.
- [OSA SP-028 Secure DevOps Pipeline](../../../../osa/patterns/sp-028.md): amenazas T-DSO-006 (inyección de código no autorizada mediante una solicitud de fusión; AC-03, AC-05, CM-03, SA-11) y T-DSO-009 (amenaza interna mediante el acceso al pipeline; AC-05, AC-06, AU-02, AU-06). Correspondencia: T-DSO-006 con «Push directo restringido» (V01), «Revisión independiente» (V02), «Revisión obsoleta descartada» (V03), «Verificaciones definidas por política» (V04), «Verificaciones ligadas al commit fusionado» (V06) y «Revisión del dueño de la ruta» (V07); T-DSO-009 con «Evasión de emergencia auditada» (V09, por AU-02) y con la inclusión de administradores en V01. OSA no trata los cambios al archivo de dueños ni la ligadura de resultados al commit: «Cambios a CODEOWNERS revisados por su dueño» (V08) no tiene respaldo en OSA. Los controles AC-03, AC-06 y AU-06 de OSA no se usan como parámetros. Correspondencias orientativas.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
