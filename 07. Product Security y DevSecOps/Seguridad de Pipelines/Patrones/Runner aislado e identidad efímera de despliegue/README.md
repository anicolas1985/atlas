# Runner aislado e identidad efímera de despliegue

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. El pipeline separa el código no confiable de las credenciales de despliegue, y entrega identidades de vida corta y con permisos mínimos por trabajo.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-22, citas leídas contra la fuente por un agente y revisión independiente de las citas aprobada; sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Revisión independiente de citas por agente: aprobada el 2026-12-22 (tanda 2 de la ola 1, [informe](../../../../.atlas/decisiones/evidencia/ola-07/revisiones/2026-12-22-015935-review.md)); revisión humana pendiente |
| Alcance | Aislamiento del runner, identidad federada efímera, permisos mínimos por trabajo y restricción de claims |
| Fuera de alcance | Seguridad del repositorio y del artefacto |

## Aplicabilidad

**Úsalo cuando:** los pipelines usan credenciales de larga vida guardadas como secretos y cualquier cambio puede usarlas.

**No lo uses (o adáptalo) cuando:** el pipeline ya usa identidades efímeras con claims restringidos y aislamiento comprobado.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un contribuyente externo abre un pull request que modifica el pipeline para imprimir las variables de entorno. El runner ejecuta el cambio con las credenciales de despliegue guardadas como secretos y el atacante obtiene una clave de producción de larga vida.

**La idea.** El código no confiable (por ejemplo de un fork) corre en un runner sin acceso a secretos. El despliegue no usa claves guardadas: el runner obtiene un token de vida corta del proveedor de identidad, y el destino acepta solo ciertos emisor, repositorio y rama, con permisos mínimos.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se dispara el job desde código confiable**

Solo ramas protegidas pueden desplegar; un fork no recibe identidad.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph COD["Pull request o commit confiable<br/>&nbsp;"]
  A["👤 Pull request o commit confiable<br/>puede no ser confiable"]
 end
 subgraph RUN["Runner y proveedor OIDC<br/>&nbsp;"]
  B["🛡️ Runner y proveedor OIDC<br/>aislamiento, claims"]
  EFI["⏱️ Runner efímero aislado"]
 end
 A -->|"F01 · evento Git y token del trabajo"| B
 B -->|"F05 · lanzar runner efímero"| EFI
 B -->|"F03 · resultado"| A
 style COD fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style RUN fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Pull request o commit confiable → Runner y proveedor OIDC | Evento Git autenticado | repo, ref, workflow, run_id | 🔒 interno | El runner separa los pull requests no confiables; el emisor y el receptor restringen los claims de repositorio, rama y flujo. |
| F05 | Runner y proveedor OIDC → Runner efímero aislado | Aprovisionamiento | imagen, aislamiento | 🔒 interno | El runner se destruye al terminar |
| F03 | Runner y proveedor OIDC → Pull request o commit confiable | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. El job obtiene una identidad efímera**

El runner pide un token OIDC firmado con el sujeto del repositorio y de la rama.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph RUN["Runner y proveedor OIDC<br/>&nbsp;"]
  B["🛡️ Runner y proveedor OIDC<br/>aislamiento, claims"]
  OID["🔑 Token OIDC del job<br/>subject, rama, workflow"]
 end
 B -->|"F06 · solicitar token del job 🔒"| OID
 style RUN fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Runner y proveedor OIDC → Token OIDC del job | Token OIDC | sub, ref, workflow, aud | 🔒 confidencial | La audiencia es la del servicio de destino |

**3. El servicio autoriza por condiciones**

El servicio cambia el token por credenciales cortas solo si repositorio y rama coinciden.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph RUN["Runner y proveedor OIDC<br/>&nbsp;"]
  B["🛡️ Runner y proveedor OIDC<br/>aislamiento, claims"]
  OID["🔑 Token OIDC del job<br/>subject, rama, workflow"]
 end
 subgraph DES["Servicio de despliegue<br/>&nbsp;"]
  C[("⚙️ Servicio de despliegue<br/>rol mínimo")]
  ROL["🛡️ Rol de despliegue<br/>condiciones sobre el token"]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 OID -->|"F07 · intercambiar por credenciales cortas 🔒"| ROL
 B -->|"F02 · intercambio de identidad y despliegue 🔒"| C
 B -.->|"F04 · decisión y correlación"| L
 style RUN fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style DES fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Token OIDC del job → Rol de despliegue | Federación | token, rol solicitado | 🔒 confidencial | Se validan sub, rama y workflow |
| F02 | Runner y proveedor OIDC → Servicio de despliegue | Intercambio de identidad federada | sub, aud, artifact_digest | 🔒 confidencial | El destino verifica emisor, audiencia, expiración y política de confianza, y concede un rol acotado. |
| F04 | Runner y proveedor OIDC → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F07 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Pull request o commit confiable<br/>puede no ser confiable
 participant n_B as 🛡️ Runner y proveedor OIDC<br/>aislamiento, claims
 participant n_OID as 🔑 Token OIDC del job<br/>subject, rama, workflow
 participant n_EFI as ⏱️ Runner efímero aislado
 participant n_C as ⚙️ Servicio de despliegue<br/>rol mínimo
 participant n_ROL as 🛡️ Rol de despliegue<br/>condiciones sobre el token
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_EFI: 1. Se dispara el job desde código confiable
 n_A->>n_B: F01 · evento Git y token del trabajo
 n_B->>n_EFI: F05 · lanzar runner efímero
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_OID: 2. El job obtiene una identidad efímera
 n_B->>n_OID: F06 · solicitar token del job 🔒
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. El servicio autoriza por condiciones
 n_OID->>n_ROL: F07 · intercambiar por credenciales cortas 🔒
 n_B->>n_C: F02 · intercambio de identidad y despliegue 🔒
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
 subgraph S1["1 · Aislar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Sin secretos para código no confiable"]:::ctl
  c1_2["Runner efímero por trabajo"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Identidad efímera"]
  direction TB
  sp2[" "]:::sep
  c2_1["Vida del token corta"]:::ctl
  c2_2["Audiencia del token"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Acotar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Permisos mínimos por trabajo"]:::ctl
  c3_2["Restricción de claims"]:::ctl
  c3_3["Verificación de emisor y firma"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/Validacion.md#v05" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un pull request de un fork obtiene credenciales de producción"]:::amen
  g1_2["Un trabajo se hace pasar por otro repositorio o rama"]:::amen
  g1_3["Una credencial de larga vida se filtra"]:::amen
  g1_4["El trabajo tiene permisos de más"]:::amen
  g1_5["Un runner reutilizado conserva archivos, variables o credenciales de un trabajo anterior y otro trabajo los lee"]:::amen
  g1_6["Un token pedido para un servicio es aceptado por otro"]:::amen
  g1_7["El destino acepta un token de un emisor falso o con la firma alterada"]:::amen
  g1_8["Una política de confianza con comodines entrega el rol a repositorios o ramas no previstos"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CM-5"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · IA-5"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · IA-13"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · SC-39"]:::fund
  g2_6["OWASP CI/CD Security Cheat Sheet"]:::fund
  g2_7["OWASP Workload Identity Federation Cheat Sheet"]:::fund
  g2_8["OWASP Logging Cheat Sheet"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Aislar** — _¿Qué código corre y con qué acceso?_<br>Si falla: código no confiable con secretos.
- **2 · Identidad efímera** — _¿Cuánto vive la credencial?_<br>Si falla: credenciales de larga vida.
- **3 · Acotar** — _¿Qué puede hacer?_<br>Si falla: permisos de más.
- **4 · Registrar** — _¿Qué trabajo obtuvo qué?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Aislar | Sin secretos para código no confiable | [Validacion.md#v01](Validacion.md#v01) |
|  | Runner efímero por trabajo | [Validacion.md#v06](Validacion.md#v06) |
| 2 · Identidad efímera | Vida del token corta | [Validacion.md#v02](Validacion.md#v02) |
|  | Audiencia del token | [Validacion.md#v07](Validacion.md#v07) |
| 3 · Acotar | Permisos mínimos por trabajo | [Validacion.md#v03](Validacion.md#v03) |
|  | Restricción de claims | [Validacion.md#v04](Validacion.md#v04) |
|  | Verificación de emisor y firma | [Validacion.md#v08](Validacion.md#v08) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Un pull request de un fork obtiene credenciales de producción](Validacion.md#v01) · [Un trabajo se hace pasar por otro repositorio o rama](Validacion.md#v04) · [Una credencial de larga vida se filtra](Validacion.md#v02) · [El trabajo tiene permisos de más](Validacion.md#v03) · [Un runner reutilizado conserva archivos, variables o credenciales de un trabajo anterior y otro trabajo los lee](Validacion.md#v06) · [Un token pedido para un servicio es aceptado por otro](Validacion.md#v07) · [El destino acepta un token de un emisor falso o con la firma alterada](Validacion.md#v08) · [Una política de confianza con comodines entrega el rol a repositorios o ramas no previstos](Validacion.md#v04)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · CM-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-13](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-39](README.md#estándares-y-fundamentos-técnicos) · [OWASP CI/CD Security Cheat Sheet](README.md#estándares-y-fundamentos-técnicos) · [OWASP Workload Identity Federation Cheat Sheet](README.md#estándares-y-fundamentos-técnicos) · [OWASP Logging Cheat Sheet](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Un pull request de un fork obtiene credenciales de producción | Sin secretos para código no confiable | Sin secretos para código no confiable | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | S · Suplantación | Un trabajo se hace pasar por otro repositorio o rama | Restringir claims de repositorio y rama | Restricción de claims | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F05 | I · Divulgación de información | Un runner reutilizado conserva archivos, variables o credenciales de un trabajo anterior y otro trabajo los lee | Un runner nuevo por trabajo, destruido al terminar | Runner efímero por trabajo | [V06](Validacion.md#v06) | guía manual, no ejecutado |
| F06 | S · Suplantación | Un token pedido para un servicio es aceptado por otro | Audiencia del servicio de destino, sin comodines | Audiencia del token | [V07](Validacion.md#v07) | guía manual, no ejecutado |
| F07 | S · Suplantación | El destino acepta un token de un emisor falso o con la firma alterada | Emisor fijado y firma verificada antes de conceder el rol | Verificación de emisor y firma | [V08](Validacion.md#v08) | guía manual, no ejecutado |
| F07 | E · Elevación de privilegios | Una política de confianza con comodines entrega el rol a repositorios o ramas no previstos | Política con repositorio, rama y flujo exactos | Restricción de claims | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F02 | I · Divulgación de información | Una credencial de larga vida se filtra | Token de vida corta | Vida del token corta | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | El trabajo tiene permisos de más | Permisos mínimos por trabajo | Permisos mínimos por trabajo | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
<!-- /atlas:stride -->

Todos los flujos tienen al menos una fila STRIDE. La fila de F03 («la respuesta revela por qué falló la validación») es el texto de la plantilla común que comparten 79 patrones de la biblioteca; no se modificó y su relación con el resultado de un trabajo es débil.

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) de las filas nuevas.**

| Flujo | Criterio | Razón |
|---|---|---|
| F05 · lanzar runner efímero | Toca secretos (lectura del patrón) | Ambos extremos están en la zona «Runner y proveedor OIDC», así que el diagrama no muestra un límite. El runner efímero es donde corre el código del trabajo y donde llegan el token y las credenciales; un runner que no se destruye las deja al alcance del trabajo siguiente. |
| F06 · solicitar token del job | Toca identidad y secretos | Ambos extremos están en la misma zona, pero el flujo emite el token OIDC, que es una credencial. |
| F07 · intercambiar por credenciales cortas | Cruza un límite de confianza | Va de la zona «Runner y proveedor OIDC» a «Servicio de despliegue», y es donde el destino decide si concede el rol. |

La fila de F07 sobre comodines usa el parámetro «Restricción de claims» y el caso V04, igual que la fila de F01. Son amenazas distintas: la de F01 trata un trabajo que se hace pasar por otro repositorio o rama al emitir el evento, y la de F07 trata una política de confianza del destino demasiado amplia. Comparten caso porque V04 tiene un paso para cada una (rama no permitida, repositorio no permitido y revisión de la política).

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Pull request o commit confiable → Runner y proveedor OIDC | Evento Git autenticado | repo, ref, workflow, run_id | 🔒 interno | El runner separa los pull requests no confiables; el emisor y el receptor restringen los claims de repositorio, rama y flujo. |
| F05 | Runner y proveedor OIDC → Runner efímero aislado | Aprovisionamiento | imagen, aislamiento | 🔒 interno | El runner se destruye al terminar |
| F06 | Runner y proveedor OIDC → Token OIDC del job | Token OIDC | sub, ref, workflow, aud | 🔒 confidencial | La audiencia es la del servicio de destino |
| F07 | Token OIDC del job → Rol de despliegue | Federación | token, rol solicitado | 🔒 confidencial | Se validan sub, rama y workflow |
| F02 | Runner y proveedor OIDC → Servicio de despliegue | Intercambio de identidad federada | sub, aud, artifact_digest | 🔒 confidencial | El destino verifica emisor, audiencia, expiración y política de confianza, y concede un rol acotado. |
| F03 | Runner y proveedor OIDC → Pull request o commit confiable | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Runner y proveedor OIDC → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"repo": "org/app", "ref": "refs/heads/main", "workflow": "deploy", "sub": "repo:org/app:ref:refs/heads/main", "aud": "deploy-lab"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Sin secretos para código no confiable | `ninguno` | Runner y proveedor OIDC | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-5 Access Restrictions for Change: «Define, document, approve, and enforce physical and logical access restrictions associated with changes to the system.» No menciona forks, pull requests ni secretos: la cobertura es parcial y el valor es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Cheat Sheet Series, Workload Identity Federation](https://cheatsheetseries.owasp.org/cheatsheets/Workload_Identity_Federation_Cheat_Sheet.html) · «Keep untrusted pull request code out of jobs that can obtain production access» (sección sobre qué no resuelve la federación: un trabajo comprometido sigue usando su identidad); contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Vida del token corta | `minutos` | Runner y proveedor OIDC | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-13(3) Token Management: los tokens de acceso se generan, emiten, renuevan, revocan, y quedan «time-restricted» y «audience-restricted»; la guía agrega que restringir la vigencia del token es una práctica importante. No fija una duración (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5 Authenticator Management, guía: «Authenticator management includes issuing and revoking authenticators for temporary access when no longer needed.» (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Cheat Sheet Series, CI/CD Security](https://cheatsheetseries.owasp.org/cheatsheets/CI_CD_Security_Cheat_Sheet.html) · Sección sobre secretos y gestores: «Issue ephemeral, dynamic credentials with short time-to-live (TTL) leases instead of long-lived deployment credentials»; agrega que detener un runner o terminar un build no revoca por sí mismo las credenciales emitidas, que vencen por su TTL; contrastada con el texto fuente de OWASP; [OWASP Cheat Sheet Series, Workload Identity Federation](https://cheatsheetseries.owasp.org/cheatsheets/Workload_Identity_Federation_Cheat_Sheet.html) · «Request the shortest credential lifetime the provider supports that meets the job's needs.» y «Do not assume credentials expire when the job ends or when its OIDC token expires»; contrastada con el texto fuente de OWASP. Ninguna fuente fija los 15 minutos del laboratorio: ese número es hipótesis | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Permisos mínimos por trabajo | `solo lo necesario` | Servicio de despliegue | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6 Least Privilege: «Employ the principle of least privilege, allowing only authorized accesses for users (or processes acting on behalf of users) that are necessary to accomplish assigned organizational tasks.» (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Cheat Sheet Series, CI/CD Security](https://cheatsheetseries.owasp.org/cheatsheets/CI_CD_Security_Cheat_Sheet.html) · Sección Least Privilege: «Any identities used within the pipeline must be assigned only the minimum permissions necessary to do its job.»; contrastada con el texto fuente de OWASP; [OWASP Cheat Sheet Series, Workload Identity Federation](https://cheatsheetseries.owasp.org/cheatsheets/Workload_Identity_Federation_Cheat_Sheet.html) · «A tightly scoped trust policy does not compensate for an administrative deployment role.»: la política de confianza y la de permisos del rol son controles distintos; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Restricción de claims | `repositorio, rama y flujo` | Servicio de despliegue | [OWASP Cheat Sheet Series, Workload Identity Federation](https://cheatsheetseries.owasp.org/cheatsheets/Workload_Identity_Federation_Cheat_Sheet.html) · Sección «Restrict Which Jobs Are Trusted»: «Configure the exact trusted issuer (iss), expected audience (aud), and allowed subject (sub) or equivalent workload attributes.» y «Allow only the required branches, environments, or workflows. Avoid wildcards that admit every repository or every job context.»; contrastada con el texto fuente de OWASP; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-13 Identity Providers and Authorization Servers: pide emplear proveedores de identidad y servidores de autorización para decisiones de autenticación y autorización; no menciona claims de repositorio, rama ni flujo, de modo que la cobertura es parcial (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [OWASP Cheat Sheet Series, Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · «Data to exclude»: «The following should usually not be recorded directly in the logs, but instead should be removed, masked, sanitized, hashed, or encrypted», con access tokens, authentication passwords y encryption keys and other primary secrets entre los datos listados; la hoja dice «usually» y el patrón lo exige siempre; contrastada con el texto fuente de OWASP; [OWASP Cheat Sheet Series, Workload Identity Federation](https://cheatsheetseries.owasp.org/cheatsheets/Workload_Identity_Federation_Cheat_Sheet.html) · «Treat both the OIDC token and issued credentials as secrets: do not print them, place them in artifacts or caches, or pass them to unrelated jobs.»; contrastada con el texto fuente de OWASP; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3 Content of Audit Records: define qué debe contener un registro de auditoría (tipo, momento, lugar, origen, resultado e identidad); no trata la exclusión de credenciales (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Runner efímero por trabajo | `uno por trabajo, destruido al terminar` | Runner y proveedor OIDC | [OWASP Cheat Sheet Series, CI/CD Security](https://cheatsheetseries.owasp.org/cheatsheets/CI_CD_Security_Cheat_Sheet.html) · Sección sobre el entorno de ejecución: «Perform builds in appropriately isolated nodes»; no dice un runner por trabajo ni destruirlo al terminar, así que ese valor es criterio del patrón; contrastada con el texto fuente de OWASP; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-39 Process Isolation, guía: «Process isolation helps limit the access of potentially untrusted software to other system resources.»; el control trata procesos del sistema, no runners de CI, de modo que la cobertura es parcial (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Audiencia del token | `la del servicio de destino` | Runner y proveedor OIDC | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-13(3) Token Management: los tokens son «audience-restricted»; la guía dice que restringir la validez del token a una audiencia, por ejemplo una aplicación o un dominio de seguridad, es una práctica importante (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Cheat Sheet Series, Workload Identity Federation](https://cheatsheetseries.owasp.org/cheatsheets/Workload_Identity_Federation_Cheat_Sheet.html) · «Configure the exact trusted issuer (iss), expected audience (aud), and allowed subject (sub) or equivalent workload attributes.»; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Verificación de emisor y firma | `emisor fijado y firma verificada` | Servicio de despliegue | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-13(2) Verification of Identity Assertions and Access Tokens: «The source and integrity of identity assertions and access tokens are verified before granting access to system and information resources.» (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Cheat Sheet Series, Workload Identity Federation](https://cheatsheetseries.owasp.org/cheatsheets/Workload_Identity_Federation_Cheat_Sheet.html) · «The provider must validate the signature and token validity period as well as these restrictions.»; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
<!-- /atlas:parametros -->

### Parámetros sin fundamento normativo

Ninguna de las fuentes leídas respalda por completo estos valores; los fija el dueño del patrón. Las citas respaldan el objetivo, no el número ni la técnica.

| Parámetro | Valor | Qué se buscó y qué falta |
|---|---|---|
| Vida del token corta | `15` minutos en `config.yaml`; rango `1` a `60` en `politica.json` | IA-13(3), la hoja de CI/CD y la de federación piden una vigencia corta y limitada en el tiempo, y la de federación pide la más corta que cubra el trabajo. Ninguna fija un número: los 15 y los 60 minutos son hipótesis de laboratorio |
| Sin secretos para código no confiable | `ninguno` | CM-5 trata las restricciones de acceso a los cambios y la hoja de federación pide mantener el código de pull requests no confiables fuera de los trabajos con acceso a producción. Ninguna dice «un fork no recibe secretos» como regla; la forma del control es criterio del patrón |
| Runner efímero por trabajo | `uno por trabajo, destruido al terminar` | La hoja de CI/CD pide builds en nodos aislados y SC-39 trata el aislamiento de procesos; ninguna dice un runner por trabajo ni destruirlo al terminar |
| Restricción de claims | `repositorio, rama y flujo` | La hoja de federación pide emisor, audiencia y sujeto exactos, y evitar comodines; no fija qué claims usar. Qué claims admite la política depende del proveedor |

Para el resto, la cláusula contrastada respalda el parámetro como práctica; el valor concreto sigue siendo criterio del patrón.

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Sin secretos para código no confiable | `ninguno` | los trabajos de forks o ramas no confiables corren sin secretos ni identidad de despliegue | Un cambio malicioso roba credenciales. | Los contribuyentes externos no pueden probar despliegues; se ofrece un entorno aislado sin secretos. | V01 |
| Vida del token corta | `minutos` | identidad con vida de minutos, vinculada al trabajo | Un token robado sirve durante horas o días. | Vidas muy cortas fallan en trabajos largos; se renueva dentro del trabajo. | V02 |
| Permisos mínimos por trabajo | `solo lo necesario` | cada trabajo declara solo los permisos que usa; el rol del destino se limita a su servicio | Un trabajo comprometido controla todo el entorno. | Permisos muy ajustados exigen mantenerlos por trabajo. | V03 |
| Restricción de claims | `repositorio, rama y flujo` | la política de confianza fija emisor, audiencia, repositorio, rama y flujo permitidos | Cualquier trabajo del proveedor obtiene el rol. | Fijar ramas exige actualizar la política al cambiar el flujo. | V04 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
| Runner efímero por trabajo | `uno por trabajo, destruido al terminar` | cada trabajo corre en un runner nuevo que se destruye al terminar; ningún runner atiende a dos trabajos ni conserva archivos, variables o credenciales del anterior | Un runner reutilizado conserva archivos, variables o credenciales de un trabajo anterior y un trabajo de menor confianza los lee. | Crear un runner por trabajo agrega latencia y costo; las cachés deben ser explícitas y sin secretos. | V06 |
| Audiencia del token | `la del servicio de destino` | el token del job se pide con la audiencia del servicio de destino, sin comodines, y el destino rechaza un token cuya audiencia no es la suya | Un token con una audiencia amplia o compartida sirve ante otros servicios si se filtra. | Cada destino exige su propia audiencia y su propia solicitud de token; hay más configuración que mantener. | V07 |
| Verificación de emisor y firma | `emisor fijado y firma verificada` | la política de confianza fija un único emisor y el destino verifica la firma y la vigencia del token antes de conceder el rol | Un token de un emisor falso o con la firma alterada obtiene el rol. | Rotar las claves del emisor exige que el destino las actualice a tiempo; si no, los despliegues fallan. | V08 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Runner y proveedor OIDC | [Parámetros del componente](config.yaml) | [Sin secretos para código no confiable](Validacion.md#v01)<br>[Vida del token corta](Validacion.md#v02)<br>[Runner efímero por trabajo](Validacion.md#v06)<br>[Audiencia del token](Validacion.md#v07) |
| Servicio de despliegue | [Parámetros del componente](config.yaml) | [Permisos mínimos por trabajo](Validacion.md#v03)<br>[Restricción de claims](Validacion.md#v04)<br>[Verificación de emisor y firma](Validacion.md#v08) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v05) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado sin conexión el 2026-12-22: 25 verificaciones pasan. En una copia con siete valores relajados (`untrusted_pr_secrets`, `token_ttl_minutes`, `permissions`, `claim_wildcards`, `ephemeral_per_job`, `issuer_pinned` y `verify_signature`), siete fallan. `claims` y `token_audience` no se relajaron en esa copia; de `token_audience` solo se verifica que exista y que no tenga comodines. |


Los ocho casos de [Validacion.md](Validacion.md) son guías manuales en un laboratorio autorizado. Ninguno se escribió como prueba automática: necesitan un runner, un proveedor de identidad y un servicio de destino reales, y el patrón no define cuáles. No se ejecutó nada contra un entorno real.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Proveedor de identidad caído: el despliegue no continúa con claves guardadas.
- Trabajo que necesita más tiempo: renovación dentro del trabajo, no un token largo.
- Runner compartido sospechoso: se aísla y se reconstruye desde una imagen limpia.

## Riesgo residual y límites

- **Federación no vuelve confiable a un trabajo comprometido:** la hoja de federación lo dice y el patrón lo comparte. Si el código malicioso corre dentro de un trabajo autorizado, usa su identidad; por eso V01 mantiene el código no confiable fuera de los trabajos con acceso a producción.
- **Destruir el runner no revoca credenciales:** la hoja de CI/CD y la de federación lo dicen. El patrón acota la ventana con la vida del token y de las credenciales emitidas (V02), pero no define cómo se revocan antes de que venzan.
- **Cómo se destruye el runner:** el patrón exige un runner por trabajo y no define la tecnología (máquina virtual, contenedor, otro); la garantía de aislamiento depende de ella.
- **Qué claims admite el proveedor:** los parámetros no dependen de un proveedor concreto. La hoja de federación advierte que un claim presente en el token puede no ser una condición de política disponible; hay que verificarlo en el proveedor elegido.
- **Uso del OWASP Cheat Sheet Series como fuente:** decisión abierta del programa ([ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md)). Lo usan «Sin secretos para código no confiable», «Vida del token corta», «Permisos mínimos por trabajo», «Restricción de claims», «Datos excluidos del registro», «Runner efímero por trabajo», «Audiencia del token» y «Verificación de emisor y firma». Sin su aprobación, «Audiencia del token» y «Verificación de emisor y firma» siguen apoyadas en IA-13; los demás quedan apoyados solo en el control NIST de cobertura parcial citado.
- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y las hojas de OWASP con su texto el 2026-12-22. OWASP API Security no aplica a este patrón, que no es una API. Una revisión independiente de las citas fue aprobada el 2026-12-22 ([informe](../../../../.atlas/decisiones/evidencia/ola-07/revisiones/2026-12-22-015935-review.md)); la revisión humana sigue pendiente.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real.

## Adopción

1. Mover los despliegues a identidad federada.
2. Separar el código no confiable.
3. Definir los claims y los permisos por trabajo.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-5, IA-5, AC-6, IA-13 (con IA-13(2) e IA-13(3)), SC-39 y AU-3. Texto y guía contrastados con el catálogo OSCAL 5.2.0. CM-5, SC-39, IA-13 y AU-3 tienen cobertura parcial, dicho en cada cita.
- [OWASP Cheat Sheet Series, Workload Identity Federation](https://cheatsheetseries.owasp.org/cheatsheets/Workload_Identity_Federation_Cheat_Sheet.html): restricción de emisor, audiencia y sujeto, comodines, vigencia de credenciales y límites de la federación. Leída el 2026-12-22.
- [OWASP Cheat Sheet Series, CI/CD Security](https://cheatsheetseries.owasp.org/cheatsheets/CI_CD_Security_Cheat_Sheet.html): nodos aislados, credenciales efímeras con TTL, menor privilegio y atribución. Leída el 2026-12-22.
- [OWASP Cheat Sheet Series, Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): datos que no deben registrarse.
- [OSA SP-028 Secure DevOps Pipeline](../../../../osa/patterns/sp-028.md): amenazas T-DSO-002 (secretos expuestos en registros o artefactos), T-DSO-003 (envenenamiento del pipeline), T-DSO-005 (escalada de privilegios por cuentas de servicio de CI/CD) y T-DSO-006 (inyección de código por una solicitud de cambio); controles críticos AC-06, IA-05, AU-03 y CM-03. Correspondencia: T-DSO-006 y T-DSO-003 con «Sin secretos para código no confiable» (V01), T-DSO-005 con «Permisos mínimos por trabajo» (V03) y «Vida del token corta» (V02), T-DSO-002 con «Datos excluidos del registro» (V05). OSA no trata el runner efímero por trabajo, la audiencia del token ni la verificación de emisor y firma de la federación OIDC, de modo que esos tres parámetros no tienen respaldo en OSA. Los controles CM-03 y AC-02 de OSA no se usan como parámetros.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
