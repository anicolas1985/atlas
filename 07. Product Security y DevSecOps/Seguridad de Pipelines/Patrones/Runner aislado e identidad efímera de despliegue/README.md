# Runner aislado e identidad efímera de despliegue

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. El pipeline separa el código no confiable de las credenciales de despliegue, y entrega identidades de vida corta y con permisos mínimos por trabajo.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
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
  L[("🗄️ Registro protegido")]
 end
 OID -->|"F07 · intercambiar por credenciales cortas 🔒"| ROL
 B -->|"F02 · intercambio de identidad y despliegue 🔒"| C
 B -.->|"F04 · decisión y correlación"| L
 style RUN fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style DES fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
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

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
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
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Identidad efímera"]
  direction TB
  sp2[" "]:::sep
  c2_1["Vida del token corta"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Acotar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Permisos mínimos por trabajo"]:::ctl
  c3_2["Restricción de claims"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/Validacion.md#v04" "Abrir en el repositorio" _blank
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
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CM-5"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · IA-5"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · IA-13"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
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
| 2 · Identidad efímera | Vida del token corta | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Acotar | Permisos mínimos por trabajo | [Validacion.md#v03](Validacion.md#v03) |
|  | Restricción de claims | [Validacion.md#v04](Validacion.md#v04) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Un pull request de un fork obtiene credenciales de producción](Validacion.md#v01) · [Un trabajo se hace pasar por otro repositorio o rama](Validacion.md#v04) · [Una credencial de larga vida se filtra](Validacion.md#v02) · [El trabajo tiene permisos de más](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · CM-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-13](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Un pull request de un fork obtiene credenciales de producción | Sin secretos para código no confiable | Sin secretos para código no confiable | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | S · Suplantación | Un trabajo se hace pasar por otro repositorio o rama | Restringir claims de repositorio y rama | Restricción de claims | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F02 | I · Divulgación de información | Una credencial de larga vida se filtra | Token de vida corta | Vida del token corta | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | El trabajo tiene permisos de más | Permisos mínimos por trabajo | Permisos mínimos por trabajo | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
<!-- /atlas:stride -->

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
| Sin secretos para código no confiable | `ninguno` | Runner y proveedor OIDC | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-5: Access Restrictions for Change | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Vida del token corta | `minutos` | Runner y proveedor OIDC | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5: Authenticator Management | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Permisos mínimos por trabajo | `solo lo necesario` | Servicio de despliegue | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: Least Privilege | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Restricción de claims | `repositorio, rama y flujo` | Servicio de despliegue | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-13: Identity Providers and Authorization Servers | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
<!-- /atlas:parametros -->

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
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Runner y proveedor OIDC | [Parámetros del componente](config.yaml) | [Sin secretos para código no confiable](Validacion.md#v01)<br>[Vida del token corta](Validacion.md#v02) |
| Servicio de despliegue | [Parámetros del componente](config.yaml) | [Permisos mínimos por trabajo](Validacion.md#v03)<br>[Restricción de claims](Validacion.md#v04) |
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

- Proveedor de identidad caído: el despliegue no continúa con claves guardadas.
- Trabajo que necesita más tiempo: renovación dentro del trabajo, no un token largo.
- Runner compartido sospechoso: se aísla y se reconstruye desde una imagen limpia.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Mover los despliegues a identidad federada.
2. Separar el código no confiable.
3. Definir los claims y los permisos por trabajo.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-5: Access Restrictions for Change. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IA-5: Authenticator Management. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-6: Least Privilege. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IA-13: Identity Providers and Authorization Servers. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
