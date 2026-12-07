# Prueba reproducible de autorización de objeto

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Una prueba automática demuestra, en un laboratorio y con datos sintéticos, que un usuario no puede leer objetos de otro; es repetible y deja evidencia.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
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
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · resultado de la prueba"| C
 B -.->|"F04 · decisión y correlación"| L
 style LAB fill:#f0fdfa,stroke:#0d9488,stroke-width:1.5px,color:#1f2937
 style RES fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Aplicación de laboratorio → Registro de resultados | Resultado versionado | test_id, expected, actual, build_digest, evidence_ref | 🔒 interno | El revisor valida ambiente, datos, versión y ausencia de efecto no autorizado. |
| F04 | Aplicación de laboratorio → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🧪 Aislado / recuperación · 🟪 Datos. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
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
  sp1 ~~~ c1_1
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/Validacion.md#v04" "Abrir en el repositorio" _blank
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
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CA-8"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SA-3"]:::fund
  g2_3["OWASP API Security Top 10 2023 · API1"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CA-2"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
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
| 2 · Datos sintéticos | Datos sintéticos | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Aserción real | Aserción de no acceso entre tenants | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [La prueba se ejecuta contra producción](Validacion.md#v01) · [La prueba usa datos reales](Validacion.md#v02) · [No se sabe qué versión se probó](Validacion.md#v03) · [Una prueba que pasa por no comprobar nada](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · CA-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-3](README.md#estándares-y-fundamentos-técnicos) · [OWASP API Security Top 10 2023 · API1](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-2](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | La prueba se ejecuta contra producción | Prueba solo en laboratorio | Ambiente solo de laboratorio | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | I · Divulgación de información | La prueba usa datos reales | Datos exclusivamente sintéticos | Datos sintéticos | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | R · Repudio | No se sabe qué versión se probó | Resultado vinculado al digest del build | Aserción de no acceso entre tenants | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | T · Manipulación | Una prueba que pasa por no comprobar nada | Aserción explícita de no acceso | Aserción de no acceso entre tenants | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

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
| Ambiente solo de laboratorio | `laboratorio` | Ejecutor autorizado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-8: Penetration Testing | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Datos sintéticos | `sintéticos` | Aplicación de laboratorio | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-3: System Development Life Cycle | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Aserción de no acceso entre tenants | `respuesta 403 o 404 y sin datos` | Registro de resultados | [OWASP API Security Top 10 2023](https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/) · API1:2023 Broken Object Level Authorization; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-2: Control Assessments | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Ambiente solo de laboratorio | `laboratorio` | la prueba se rechaza si el destino no es el laboratorio autorizado | La prueba corre contra producción y causa daño o fuga. | Restringir al laboratorio exige mantenerlo parecido a producción. | V01 |
| Datos sintéticos | `sintéticos` | el conjunto de datos es sintético, sin datos personales ni reales | Se exponen datos reales durante las pruebas. | Los datos sintéticos pueden no reproducir casos reales; se enriquecen con patrones. | V02 |
| Aserción de no acceso entre tenants | `respuesta 403 o 404 y sin datos` | la prueba espera rechazo y que el cuerpo no contenga datos del objeto ajeno | La prueba pasa por comprobar solo el código de respuesta. | Aserciones demasiado estrictas fallan por cambios inocuos de formato. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Ejecutor autorizado | [Parámetros del componente](config.yaml) | [Ambiente solo de laboratorio](Validacion.md#v01) |
| Aplicación de laboratorio | [Parámetros del componente](config.yaml) | [Datos sintéticos](Validacion.md#v02) |
| Registro de resultados | [Parámetros del componente](config.yaml) | [Aserción de no acceso entre tenants](Validacion.md#v03) |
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

- Prueba que falla: bloquea la promoción hasta entender la causa; no se desactiva.
- Ambiente no disponible: la prueba no corre y se registra la ausencia; no se declara aprobado.
- Datos sintéticos insuficientes: ampliar el conjunto, no usar datos reales.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API1:2023 se citó para la aserción de acceso entre tenants.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Montar el laboratorio y los datos sintéticos.
2. Escribir las aserciones de no acceso.
3. Ejecutarlas en cada versión y guardar el resultado.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CA-8: Penetration Testing. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SA-3: System Development Life Cycle. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [OWASP API Security Top 10 2023](https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/): API1:2023 Broken Object Level Authorization. Contrastado con su texto.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CA-2: Control Assessments. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
