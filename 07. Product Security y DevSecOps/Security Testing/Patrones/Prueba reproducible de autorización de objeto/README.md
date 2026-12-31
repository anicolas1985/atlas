# Prueba reproducible de autorización de objeto

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución contra entornos reales. Una prueba automática demuestra, en un laboratorio y con datos sintéticos, que un usuario no puede leer objetos de otro; es repetible y deja evidencia.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-22, citas leídas contra la fuente por un agente (tanda 4 de la ola 1); revisión independiente aprobada (v2, 2026-12-22; [revisión](../../../../.atlas/decisiones/evidencia/ola-07/revisiones/2026-12-22-030553-review-parte-A-aprobada.md)), sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Prueba de autorización por objeto, ambiente de laboratorio, datos sintéticos y evidencia versionada |
| Fuera de alcance | Pruebas contra producción, de carga o de explotación avanzada |

## Aplicabilidad

**Úsalo cuando:** se afirma que la autorización por objeto funciona pero nadie lo comprueba de forma repetible en cada versión.

**No lo uses (o adáptalo) cuando:** no existe un ambiente de laboratorio autorizado con datos sintéticos.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** El equipo asegura que cada usuario solo ve sus pedidos. Tras un refactor, una ruta nueva devuelve el pedido de cualquiera con solo cambiar el número. Ninguna prueba lo detecta porque las existentes comprueban que el usuario *sí* ve lo suyo, no que *no* ve lo ajeno.

**La idea.** Una prueba autenticada con una identidad sintética de un tenant pide objetos de otro tenant y espera rechazo. Se ejecuta solo en el laboratorio, sobre datos sintéticos, y registra qué versión se probó y qué se obtuvo, de modo que cualquiera pueda repetirla.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se prepara el laboratorio**

Dos tenants con datos sintéticos y tokens de prueba por usuario.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph EJE["Ejecutor autorizado<br/>&nbsp;"]
  A["👤 Ejecutor autorizado<br/>identidad sintética"]
  DAT[("🧪 Datos sintéticos<br/>dos tenants")]
 end
 subgraph LAB["Aplicación de laboratorio<br/>&nbsp;"]
  IDP["🔑 Emisor de tokens de prueba"]
 end
 A -->|"F05 · cargar datos sintéticos"| DAT
 IDP -->|"F06 · tokens de prueba por usuario 🔒"| A
 style EJE fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style LAB fill:#f0fdfa,stroke:#0d9488,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Ejecutor autorizado → Datos sintéticos | Carga de datos | tenants, objetos | 🔒 interno | Solo datos generados |
| F06 | Emisor de tokens de prueba → Ejecutor autorizado | Emisión de token | sub, tenant | 🔒 confidencial | Tokens válidos solo en el laboratorio |

**2. Se ejecuta la prueba de objeto**

Con el token del usuario A se solicita un objeto del usuario B y del propio tenant.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph EJE["Ejecutor autorizado<br/>&nbsp;"]
  A["👤 Ejecutor autorizado<br/>identidad sintética"]
 end
 subgraph LAB["Aplicación de laboratorio<br/>&nbsp;"]
  B["🛡️ Aplicación de laboratorio<br/>autorización real de objeto"]
 end
 A -->|"F01 · prueba de acceso a un objeto ajeno"| B
 B -->|"F03 · resultado"| A
 style EJE fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style LAB fill:#f0fdfa,stroke:#0d9488,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Ejecutor autorizado → Aplicación de laboratorio | Solicitud con identidad sintética | test_id, subject, resource_id, method | 🔒 interno | La aplicación verifica la autorización real del objeto; el ejecutor compara con la respuesta esperada. |
| F03 | Aplicación de laboratorio → Ejecutor autorizado | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Se registra el resultado reproducible**

El resultado incluye versión, entrada y evidencia; se puede repetir.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph LAB["Aplicación de laboratorio<br/>&nbsp;"]
  B["🛡️ Aplicación de laboratorio<br/>autorización real de objeto"]
 end
 subgraph RES["Resultados<br/>&nbsp;"]
  C[("⚙️ Registro de resultados<br/>evidencia versionada")]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · resultado de la prueba"| C
 B -.->|"F04 · decisión y correlación"| L
 style LAB fill:#f0fdfa,stroke:#0d9488,stroke-width:1.5px,color:#1f2937
 style RES fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Aplicación de laboratorio → Registro de resultados | Resultado versionado | test_id, expected, actual, build_digest, evidence_ref | 🔒 interno | El revisor valida ambiente, datos, versión y ausencia de efecto no autorizado. |
| F04 | Aplicación de laboratorio → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🧪 Aislado / recuperación · 🟪 Datos · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F06 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Ejecutor autorizado<br/>identidad sintética
 participant n_DAT as 🧪 Datos sintéticos<br/>dos tenants
 participant n_B as 🛡️ Aplicación de laboratorio<br/>autorización real de objeto
 participant n_IDP as 🔑 Emisor de tokens de prueba
 participant n_C as ⚙️ Registro de resultados<br/>evidencia versionada
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_IDP: 1. Se prepara el laboratorio
 n_A->>n_DAT: F05 · cargar datos sintéticos
 n_IDP->>n_A: F06 · tokens de prueba por usuario 🔒
 end
 rect rgb(236,253,245)
 Note over n_A,n_B: 2. Se ejecuta la prueba de objeto
 n_A->>n_B: F01 · prueba de acceso a un objeto ajeno
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se registra el resultado reproducible
 n_B->>n_C: F02 · resultado de la prueba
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
 subgraph S1["1 · Acotar el ambiente"]
  direction TB
  sp1[" "]:::sep
  c1_1["Ambiente solo de laboratorio"]:::ctl
  c1_2["Tokens de prueba acotados al laboratorio"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Datos sintéticos"]
  direction TB
  sp2[" "]:::sep
  c2_1["Datos sintéticos"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Aserción real"]
  direction TB
  sp3[" "]:::sep
  c3_1["Aserción de no acceso entre tenants"]:::ctl
  c3_2["Control positivo del propio tenant"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Datos excluidos del registro"]:::ctl
  c4_2["Resultado ligado al digest del build"]:::ctl
  c4_3["Despliegue bloqueado ante prueba fallida"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/Validacion.md#v08" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["La prueba se ejecuta contra producción"]:::amen
  g1_2["La prueba usa datos reales"]:::amen
  g1_3["No se sabe qué versión se probó"]:::amen
  g1_4["Una prueba que pasa por no comprobar nada"]:::amen
  g1_5["Un token de prueba sirve fuera del laboratorio"]:::amen
  g1_6["La prueba pasa sin haber comprobado nada porque falló el objeto propio"]:::amen
  g1_7["Una prueba fallida no detiene el despliegue"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; RFC y OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CA-8"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SA-3(2)"]:::fund
  g2_3["OWASP API Security Top 10 2023 · API1"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CA-2"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · SA-11"]:::fund
  g2_6["IETF RFC 8725 · §3.9"]:::fund
  g2_7["OWASP Cheat Sheet Series · Authorization Testing Automation"]:::fund
  g2_8["OWASP Cheat Sheet Series · Logging"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Acotar el ambiente** — _¿Solo laboratorio?_<br>Si falla: pruebas contra producción.
- **2 · Datos sintéticos** — _¿Hay datos reales?_<br>Si falla: fuga durante la prueba.
- **3 · Aserción real** — _¿Qué se afirma?_<br>Si falla: pruebas que no prueban nada.
- **4 · Registrar** — _¿Qué versión se probó?_<br>Si falla: resultados sin contexto.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Acotar el ambiente | Ambiente solo de laboratorio | [Validacion.md#v01](Validacion.md#v01) |
|  | Tokens de prueba acotados al laboratorio | [Validacion.md#v05](Validacion.md#v05) |
| 2 · Datos sintéticos | Datos sintéticos | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Aserción real | Aserción de no acceso entre tenants | [Validacion.md#v03](Validacion.md#v03) |
|  | Control positivo del propio tenant | [Validacion.md#v06](Validacion.md#v06) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
|  | Resultado ligado al digest del build | [Validacion.md#v07](Validacion.md#v07) |
|  | Despliegue bloqueado ante prueba fallida | [Validacion.md#v08](Validacion.md#v08) |

**Riesgos cubiertos:** [La prueba se ejecuta contra producción](Validacion.md#v01) · [La prueba usa datos reales](Validacion.md#v02) · [No se sabe qué versión se probó](Validacion.md#v07) · [Una prueba que pasa por no comprobar nada](Validacion.md#v03) · [Un token de prueba sirve fuera del laboratorio](Validacion.md#v05) · [La prueba pasa sin haber comprobado nada porque falló el objeto propio](Validacion.md#v06) · [Una prueba fallida no detiene el despliegue](Validacion.md#v08)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; RFC y OWASP con su texto):** [NIST SP 800-53 Rev.5 · CA-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-3(2)](README.md#estándares-y-fundamentos-técnicos) · [OWASP API Security Top 10 2023 · API1](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-11](README.md#estándares-y-fundamentos-técnicos) · [IETF RFC 8725 · §3.9](README.md#estándares-y-fundamentos-técnicos) · [OWASP Cheat Sheet Series · Authorization Testing Automation](README.md#estándares-y-fundamentos-técnicos) · [OWASP Cheat Sheet Series · Logging](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | I · Divulgación de información | El cargador copia datos reales o personales al laboratorio | El cargador acepta solo datos generados | Datos sintéticos | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F06 | S · Suplantación | Un token de prueba válido se usa contra otro entorno o un token de otro emisor se acepta en el laboratorio | Tokens emitidos solo por el emisor del laboratorio, con su audiencia | Tokens de prueba acotados al laboratorio | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F06 | I · Divulgación de información | El token de prueba queda en la salida o en los artefactos de la ejecución del ejecutor | Excluir tokens del registro y de la evidencia | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F01 | E · Elevación de privilegios | La prueba se ejecuta contra producción | Prueba solo en laboratorio | Ambiente solo de laboratorio | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | I · Divulgación de información | La prueba usa datos reales | Datos exclusivamente sintéticos | Datos sintéticos | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F01 | T · Manipulación | La prueba de no acceso pasa porque la aplicación no responde o el objeto propio tampoco se obtiene | Control positivo con un objeto propio en la misma ejecución; sin él, el resultado es inconcluso | Control positivo del propio tenant | [V06](Validacion.md#v06) | guía manual, no ejecutado |
| F02 | R · Repudio | No se sabe qué versión se probó | Resultado vinculado al digest del build | Resultado ligado al digest del build | [V07](Validacion.md#v07) | guía manual, no ejecutado |
| F02 | T · Manipulación | Una prueba que pasa por no comprobar nada | Aserción explícita de no acceso | Aserción de no acceso entre tenants | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Una prueba fallida o inconclusa no detiene el despliegue y la versión con acceso cruzado llega a producción | El resultado fallido o inconcluso bloquea el despliegue de esa versión | Despliegue bloqueado ante prueba fallida | [V08](Validacion.md#v08) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

Todos los flujos tienen al menos una fila STRIDE. La fila de F03 («la respuesta revela por qué falló la validación») es el texto de la plantilla común que comparten 79 patrones de la biblioteca; no se modificó y su relación con la prueba de autorización es débil. La fila de F02 «No se sabe qué versión se probó» pasaba por «Aserción de no acceso entre tenants» (V03), que no prueba la versión; ahora pasa por «Resultado ligado al digest del build» (V07).

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) de las filas nuevas.**

| Flujo | Criterio | Razón |
|---|---|---|
| F05 · cargar datos sintéticos | Excepción declarada del patrón: no cumple ninguno de los tres criterios de ADR-003 (ambos extremos están en la zona «Ejecutor autorizado», los datos son sintéticos y la clasificación es «interno») | Se analiza porque es la única entrada de datos al laboratorio: si el cargador aceptara datos reales, la fuga ocurriría aquí. |
| F06 · tokens de prueba por usuario | Cruza un límite de confianza y toca identidad y secretos | Va del emisor (zona «Aplicación de laboratorio») al ejecutor (zona «Ejecutor autorizado») y transporta tokens, que el modelo ya marca como confidencial. |
| F01 · fila T del control positivo | Cruza un límite de confianza | Va del ejecutor a la aplicación de laboratorio. La amenaza es que la prueba concluya sin haber ejercido el acceso. |
| F02 · fila E del bloqueo | Cruza un límite de confianza | Va de la aplicación (zona «Aplicación de laboratorio») al registro (zona «Resultados»). El resultado solo protege si detiene el despliegue. |

Ningún flujo se declara «sin análisis STRIDE».

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Ejecutor autorizado → Datos sintéticos | Carga de datos | tenants, objetos | 🔒 interno | Solo datos generados |
| F06 | Emisor de tokens de prueba → Ejecutor autorizado | Emisión de token | sub, tenant | 🔒 confidencial | Tokens válidos solo en el laboratorio |
| F01 | Ejecutor autorizado → Aplicación de laboratorio | Solicitud con identidad sintética | test_id, subject, resource_id, method | 🔒 interno | La aplicación verifica la autorización real del objeto; el ejecutor compara con la respuesta esperada. |
| F02 | Aplicación de laboratorio → Registro de resultados | Resultado versionado | test_id, expected, actual, build_digest, evidence_ref | 🔒 interno | El revisor valida ambiente, datos, versión y ausencia de efecto no autorizado. |
| F03 | Aplicación de laboratorio → Ejecutor autorizado | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Aplicación de laboratorio → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"test_id": "T-01", "expected": 403, "actual": 403, "build_digest": "sha256:<redacted>", "evidence_ref": "ev-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Ambiente solo de laboratorio | `laboratorio` | Ejecutor autorizado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-8 Penetration Testing, guía: «All parties agree to the rules of engagement before commencing penetration testing scenarios» y la prueba «may result in the exposure of information that is protected by laws or regulations, to individuals conducting the testing». El control trata las pruebas de penetración y no habla de restringir una prueba automática de autorización a un destino de laboratorio: esa restricción es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Datos sintéticos | `sintéticos` | Aplicación de laboratorio | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-3(2) Use of Live or Operational Data: pide «Approve, document, and control the use of live data in preproduction environments», y la guía dice que se pueden minimizar los riesgos «by using test or dummy data during the design, development, and testing of systems». El control permite usar datos reales con aprobación y control; exigir que sean siempre sintéticos es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Aserción de no acceso entre tenants | `respuesta 403 o 404 y sin datos` | Registro de resultados | [OWASP API Security Top 10 2023](https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/) · API1:2023 Broken Object Level Authorization, «Is the API Vulnerable?»: cada endpoint que recibe el ID de un objeto y actúa sobre él «should implement object-level authorization checks», que validan que el usuario autenticado tiene permiso sobre «the requested object»; «How To Prevent»: «Write tests to evaluate the vulnerability of the authorization mechanism». La página no dice qué código debe devolver el rechazo ni que el cuerpo no contenga datos del objeto ajeno: «403 o 404 y sin datos» es criterio del patrón; contrastada con el texto fuente de OWASP; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-2 Control Assessments: pide evaluar los controles «to determine the extent to which the controls are implemented correctly, operating as intended, and producing the desired outcome» y producir un informe con los resultados; no habla de objetos ni de tenants (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [OWASP Cheat Sheet Series, Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · «Data to exclude»: «The following should usually not be recorded directly in the logs, but instead should be removed, masked, sanitized, hashed, or encrypted», con access tokens, authentication passwords, database connection strings y encryption keys and other primary secrets entre los datos listados; la hoja dice «usually» y el patrón lo exige siempre; contrastada con el texto fuente de OWASP; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3 Content of Audit Records: define qué debe contener un registro de auditoría; no trata la exclusión de credenciales (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Tokens de prueba acotados al laboratorio | `emisor y audiencia de laboratorio` | Emisor de tokens de prueba | [IETF RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.html) · §3.9 Use and Validate Audience: si el mismo emisor puede emitir JWT para más de una aplicación, el JWT «MUST contain an "aud" (audience) claim» y la aplicación «MUST validate the audience value» y rechazar el JWT si la audiencia no está presente o no corresponde al destinatario; la condición es que el token sea un JWT y que el emisor sirva a más de una aplicación, y el patrón no dice el formato de sus tokens de prueba: acotar el token al laboratorio es criterio del patrón; contrastada con el texto del RFC | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Control positivo del propio tenant | `200 con datos propios` | Aplicación de laboratorio | [OWASP Cheat Sheet Series, Authorization Testing Automation](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Testing_Automation_Cheat_Sheet.html) · «Defining legitimate access and the correct implementation» e «Identifying illegitimate access» son los dos resultados que la matriz de autorización del ejemplo permite distinguir; la hoja describe pruebas por rol y servicio y no trata el control positivo por tenant ni el resultado inconcluso, que son criterio del patrón; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Resultado ligado al digest del build | `digest del build` | Registro de resultados | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-11 Developer Testing and Evaluation: pide producir «evidence of the execution of the assessment plan and the results of the testing and evaluation»; CA-2 Control Assessments: pide «Produce a control assessment report that document the results of the assessment». Ninguno nombra el digest ni la versión probada: ligar cada resultado al digest del build es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Cheat Sheet Series, Authorization Testing Automation](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Testing_Automation_Cheat_Sheet.html) · recomienda que los desarrolladores automaticen la evaluación de las autorizaciones y que la prueba corra «when a new release is created», para saber si los cambios de la aplicación entran en conflicto con la definición de una autorización; no habla de digests; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Despliegue bloqueado ante prueba fallida | `bloquea` | Registro de resultados | [OWASP API Security Top 10 2023](https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/) · API1:2023 Broken Object Level Authorization, «How To Prevent»: «Do not deploy changes that make the tests fail.»; la página habla de las pruebas de autorización del mecanismo y no de una compuerta de despliegue concreta ni del resultado inconcluso, que es criterio del patrón; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
<!-- /atlas:parametros -->

### Parámetros sin fundamento normativo

| Parámetro | Valor | Qué se buscó y qué falta |
|---|---|---|
| Ambiente solo de laboratorio | `laboratorio` | CA-8 trata las pruebas de penetración y sus reglas de compromiso. No habla de limitar una prueba automática de autorización a un destino de laboratorio; la lista de destinos es criterio del patrón |
| Datos sintéticos | `sintéticos` | SA-3(2) pide aprobar, documentar y controlar el uso de datos reales en preproducción y la guía sugiere datos de prueba. Permite datos reales con control; exigir siempre datos sintéticos es criterio del patrón |
| Aserción de no acceso entre tenants | `respuesta 403 o 404 y sin datos` | API1:2023 pide comprobaciones de autorización por objeto y escribir pruebas del mecanismo; CA-2 pide evaluar que los controles producen el resultado esperado. Ninguna fija el código del rechazo ni que el cuerpo no contenga datos del objeto ajeno |
| Tokens de prueba acotados al laboratorio | `emisor y audiencia de laboratorio` | RFC 8725 §3.9 exige validar la audiencia cuando el emisor sirve a más de una aplicación y el token es un JWT. El patrón no dice el formato del token de prueba |
| Control positivo del propio tenant | `200 con datos propios` | La hoja Authorization Testing Automation distingue el acceso legítimo del ilegítimo en sus pruebas por rol y servicio. No trata el control positivo por tenant ni el resultado «inconcluso» |
| Resultado ligado al digest del build | `digest del build` | SA-11 y CA-2 piden producir la evidencia y el informe de resultados, y la hoja pide probar al crear una versión. Ninguna nombra el digest |
| Despliegue bloqueado ante prueba fallida | `bloquea` | API1:2023 dice «Do not deploy changes that make the tests fail». No define la compuerta ni qué hacer con un resultado inconcluso |
| Datos excluidos del registro | `credenciales y tokens` | La hoja de Logging dice «usually» y el patrón lo exige siempre; AU-3 no trata la exclusión de credenciales |

Ningún parámetro queda como hipótesis pura: cada uno tiene una cláusula leída que respalda la práctica con cobertura parcial dicha en la cita. El valor concreto es siempre criterio del patrón.

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Ambiente solo de laboratorio | `laboratorio` | la prueba se rechaza si el destino no es el laboratorio autorizado | La prueba corre contra producción y causa daño o fuga. | Restringir al laboratorio exige mantenerlo parecido a producción. | V01 |
| Datos sintéticos | `sintéticos` | el conjunto de datos es sintético, sin datos personales ni reales | Se exponen datos reales durante las pruebas. | Los datos sintéticos pueden no reproducir casos reales; se enriquecen con patrones. | V02 |
| Aserción de no acceso entre tenants | `respuesta 403 o 404 y sin datos` | la prueba espera rechazo y que el cuerpo no contenga datos del objeto ajeno | La prueba pasa por comprobar solo el código de respuesta. | Aserciones demasiado estrictas fallan por cambios inocuos de formato. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Tokens de prueba acotados al laboratorio | `emisor y audiencia de laboratorio` | los tokens de prueba los emite solo el emisor del laboratorio, con la audiencia del laboratorio y vencimiento corto; cualquier otro servicio los rechaza y el laboratorio rechaza los de otro emisor | Un token de prueba sirve contra otro entorno y la prueba toca producción con una identidad válida. | Emitir tokens por prueba depende del emisor del laboratorio; si no está disponible, la prueba no corre. | V05 |
| Control positivo del propio tenant | `200 con datos propios` | en la misma ejecución, cada identidad pide un objeto propio y obtiene sus datos; si no los obtiene, el resultado es inconcluso y no se declara que la prueba pasa | La prueba «pasa» porque la aplicación no responde o el objeto no existe, y nadie lo nota. | Un control positivo frágil convierte cualquier cambio en los datos sintéticos en un resultado inconcluso. | V06 |
| Resultado ligado al digest del build | `digest del build` | cada resultado guarda test_id, esperado, obtenido, digest del build probado y referencia a la evidencia; un resultado sin digest no cuenta como evidencia | No se sabe qué versión se probó y un resultado viejo se toma como vigente. | Ligar el resultado a un digest obliga a repetir la prueba en cada build, aunque el cambio parezca ajeno. | V07 |
| Despliegue bloqueado ante prueba fallida | `bloquea` | una prueba fallida o inconclusa detiene el despliegue de esa versión hasta corregirla o repetirla; la prueba no se desactiva | Una versión con acceso cruzado llega a producción con la prueba en rojo. | Las pruebas inestables bloquean entregas; se corrigen o se aíslan con decisión registrada, no se desactivan. | V08 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Ejecutor autorizado | [Parámetros del componente](config.yaml) | [Ambiente solo de laboratorio](Validacion.md#v01) |
| Aplicación de laboratorio | [Parámetros del componente](config.yaml) | [Datos sintéticos](Validacion.md#v02)<br>[Control positivo del propio tenant](Validacion.md#v06) |
| Registro de resultados | [Parámetros del componente](config.yaml) | [Aserción de no acceso entre tenants](Validacion.md#v03)<br>[Resultado ligado al digest del build](Validacion.md#v07)<br>[Despliegue bloqueado ante prueba fallida](Validacion.md#v08) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04) |
| Emisor de tokens de prueba | [Parámetros del componente](config.yaml) | [Tokens de prueba acotados al laboratorio](Validacion.md#v05) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado sin conexión el 2026-12-22: 21 verificaciones pasan. En copias con un valor relajado cada vez (`test.target`, `dataset`, `assertion`, `token_audience`, `positive_control`, `result_bound_to_build`, `block_on_failure`, `audit.exclude` y `audit.fields` con `credentials`), una regla falla por cada valor, nueve en total. |
| [`pruebas/test_aislamiento_objeto.py`](pruebas/test_aislamiento_objeto.py) | Escrito a mano, no generado. Implementa la lógica de la prueba (destino permitido, control positivo, aserción de rechazo sin datos ajenos, resultado «pasa», «falla» o «inconcluso» y registro con digest y sin token) y la ejecuta contra servidores simulados en 127.0.0.1 que viven en el mismo archivo. No sigue redirecciones (una respuesta 3xx es el resultado, no se reenvía el token). Contra un laboratorio autorizado se activa con las variables `LAB_*` (`LAB_BASE_URL`, `LAB_TOKEN_A`, `LAB_OBJETO_A`, `LAB_OBJETO_B`, `LAB_MARCAS_A`, `LAB_MARCAS_B`, `LAB_HOSTS`); si falta alguna, esa prueba se omite. | Ejecutado sin conexión el 2026-12-22 contra los servidores simulados: 10 pruebas pasan y 1 (laboratorio) se omite. El servidor conforme (rechazo 403 y rechazo 404) pasa; los cuatro defectuosos (objeto ajeno entregado, 200 sin datos, rechazo con datos ajenos y objeto propio no entregado) hacen que la prueba dé «falla» o «inconcluso»; un destino permitido que redirige a otro host no recibe el token. En copias con una comprobación retirada (cuerpo ajeno, control positivo, lista de destinos y código de rechazo), cada retiro hace fallar una prueba. **No se ejecutó contra ninguna aplicación real.** |

Los ocho casos de [Validacion.md](Validacion.md) siguen marcados como manuales: la prueba escrita comprueba la lógica de la aserción sobre servidores simulados, no una aplicación de laboratorio real, y no cubre V02, V05 ni V08 (necesitan el cargador, el emisor de tokens y la compuerta de despliegue reales). Cubre en parte V01 (destino fuera de la lista y redirección a otro host, que no se sigue), V03 (ambos sentidos), V06 (control positivo) y V07 (registro con digest) y V04 solo para el registro que arma la propia prueba.


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_aislamiento_objeto.py -v   # offline, servidores simulados en 127.0.0.1

```

## Operación y escenarios de fallo

- Prueba que falla: bloquea la promoción hasta entender la causa; no se desactiva.
- Ambiente no disponible: la prueba no corre y se registra la ausencia; no se declara aprobado.
- Datos sintéticos insuficientes: ampliar el conjunto, no usar datos reales.

## Riesgo residual y límites

- **API1:2023 fuera de Seguridad de APIs:** `medir_profundidad.py` marca como sospechosa toda cita de OWASP API Security fuera de «Seguridad de APIs». Se leyó el texto: API1 respalda que cada endpoint con ID de objeto compruebe la autorización por objeto («Is the API Vulnerable?»), que se escriban pruebas de ese mecanismo y que no se desplieguen cambios que las hagan fallar («How To Prevent»), y eso es lo que el patrón usa. No respalda el código 403 o 404 ni la ausencia de datos en el cuerpo, que el parámetro declara como criterio. Se mantiene la cita en los dos parámetros que la usan («Aserción de no acceso entre tenants» y «Despliegue bloqueado ante prueba fallida»); la marca de la herramienta sigue contando (2).
- **Qué aplicación se prueba:** el patrón supone una API con identificadores de objeto y dos tenants; no define el formato del token de prueba ni cómo la aplicación expone el tenant. La prueba escrita no prueba otras clases de acceso (por función, por propiedad), que son otros patrones.
- **Resultado inconcluso y compuerta:** el patrón bloquea el despliegue ante «fallida o inconclusa»; API1 solo dice que no se desplieguen cambios que hagan fallar las pruebas. Tratar el inconcluso como bloqueo es criterio del patrón.
- **Uso del OWASP Cheat Sheet Series como fuente:** decisión abierta del programa ([ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md)). Lo usan «Control positivo del propio tenant» y «Resultado ligado al digest del build» (Authorization Testing Automation) y «Datos excluidos del registro» (Logging); sin su aprobación, el primero queda sin respaldo normativo y los otros dos conservan solo la cobertura parcial de SA-11, CA-2 y AU-3.
- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0, y RFC 8725, las hojas de OWASP y API1:2023 con su texto, el 2026-12-22. Dos citas de OWASP API Security (parámetros «Aserción de no acceso entre tenants» y «Despliegue bloqueado ante prueba fallida») se mantienen marcadas (ver arriba).
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; la prueba escrita se ejecutó solo contra servidores simulados.

## Adopción

1. Montar el laboratorio y los datos sintéticos.
2. Escribir las aserciones de no acceso.
3. Ejecutarlas en cada versión y guardar el resultado.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CA-8, SA-3(2), CA-2, SA-11 y AU-3. Texto y guía contrastados con el catálogo OSCAL 5.2.0. CA-8 trata las pruebas de penetración y no limita una prueba automática a un destino; SA-3(2) permite datos reales con control; CA-2 y SA-11 no nombran objetos, tenants ni digests; AU-3 no cubre la exclusión de credenciales. Cobertura parcial dicha en cada cita.
- [OWASP API Security Top 10 2023, API1:2023](https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/): autorización por objeto, pruebas del mecanismo y no desplegar cambios que hagan fallar las pruebas. Leída el 2026-12-22; no fija el código del rechazo ni el contenido del cuerpo.
- [IETF RFC 8725 §3.9](https://www.rfc-editor.org/rfc/rfc8725.html): validar la audiencia de un JWT. Leída el 2026-12-22; aplica si los tokens de prueba son JWT.
- [OWASP Cheat Sheet Series, Authorization Testing Automation](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Testing_Automation_Cheat_Sheet.html): automatizar la evaluación de autorizaciones al crear una versión y distinguir el acceso legítimo del ilegítimo.
- [OWASP Cheat Sheet Series, Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): datos que no deben registrarse.
- [OSA SP-030 API Security](../../../../osa/patterns/sp-030.md): amenaza T-API-002 (BOLA o IDOR; AC-03, AC-04, AC-06, AU-06, SI-04) y T-API-011 (robo y repetición de tokens; AC-12, IA-05, SC-23, SI-04). [OSA SP-028 Secure DevOps Pipeline](../../../../osa/patterns/sp-028.md): amenaza T-DSO-010 (despliegue sin verificación de la compuerta de seguridad; CM-04, AC-05, CA-02, AU-02). Correspondencia: T-API-002 con «Aserción de no acceso entre tenants» (V03) y «Control positivo del propio tenant» (V06); T-API-011 con «Tokens de prueba acotados al laboratorio» (V05), de forma orientativa porque OSA trata tokens de producción y no de prueba; T-DSO-010 con «Despliegue bloqueado ante prueba fallida» (V08), por CA-02. OSA no trata el ambiente de laboratorio, los datos sintéticos ni el digest del build: esos parámetros no tienen respaldo en OSA. Los controles AC-04, AC-06, AU-06, AC-12 y SC-23 de OSA no se usan como parámetros. Correspondencias orientativas.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
