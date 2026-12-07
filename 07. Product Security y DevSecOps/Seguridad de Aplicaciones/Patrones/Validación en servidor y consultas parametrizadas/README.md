# Validación en servidor y consultas parametrizadas

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. El servidor valida todo lo que recibe contra un esquema, consulta con parámetros y codifica lo que devuelve según el contexto, sin confiar en lo que valida el cliente.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Validación de entrada, consultas parametrizadas, rol mínimo de base de datos y codificación de salida |
| Fuera de alcance | Autenticación, gestión de sesión y validación de archivos |

## Aplicabilidad

**Úsalo cuando:** una aplicación construye consultas o respuestas con datos del usuario y se apoya en validaciones del navegador.

**No lo uses (o adáptalo) cuando:** hay una capa que ya impone esquema, parámetros y codificación con evidencia equivalente.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un formulario de búsqueda arma la consulta SQL concatenando el texto escrito. Un atacante escribe `' OR '1'='1` y obtiene todos los registros. Las validaciones de formato estaban en el navegador, que él evitó llamando directamente a la API.

**La idea.** El backend valida cada petición contra un esquema de lo permitido (tipos, longitudes, formatos), usa sentencias preparadas con parámetros y ejecuta con un rol de base de datos mínimo. La salida se codifica según dónde se inserta, de modo que un dato nunca se interprete como código.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. La entrada llega al servidor**

El cliente envía datos que se tratan como no confiables.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CLI["Cliente web<br/>&nbsp;"]
  A["👤 Cliente web<br/>no confiable"]
 end
 subgraph APP["Backend de aplicación<br/>&nbsp;"]
  B["🛡️ Backend de aplicación<br/>esquema, autorización, codificación"]
 end
 A -->|"F01 · petición con datos del usuario"| B
 B -->|"F03 · resultado"| A
 style CLI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style APP fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Cliente web → Backend de aplicación | HTTPS con JSON | request_id, resource_id, display_name | 🔒 interno | El backend valida esquema, longitud, autenticación, autorización de objeto y codificación de salida. |
| F03 | Backend de aplicación → Cliente web | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. El servidor valida y parametriza**

Valida contra un esquema y arma la consulta con parámetros, nunca por concatenación.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph APP["Backend de aplicación<br/>&nbsp;"]
  B["🛡️ Backend de aplicación<br/>esquema, autorización, codificación"]
  ESQ[/"📐 Esquema de entrada"/]
  ORM{{"🔧 Consulta parametrizada"}}
 end
 B -->|"F05 · validar contra el esquema"| ESQ
 B -->|"F06 · construir consulta parametrizada"| ORM
 style APP fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Backend de aplicación → Esquema de entrada | Validación | campos, tipos, longitudes | 🔒 interno | Se rechaza lo que no cumple el esquema |
| F06 | Backend de aplicación → Consulta parametrizada | Construcción de consulta | plantilla, parámetros | 🔒 interno | Los valores nunca se concatenan |

**3. La base ejecuta con mínimo privilegio**

La consulta corre con un rol limitado; el error no revela la estructura.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph APP["Backend de aplicación<br/>&nbsp;"]
  B["🛡️ Backend de aplicación<br/>esquema, autorización, codificación"]
 end
 subgraph DAT["Base de datos<br/>&nbsp;"]
  C[("⚙️ Base de datos<br/>sentencia preparada y rol mínimo")]
  ROL["🛡️ Rol con mínimo privilegio"]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · consulta a la base de datos 🔒"| C
 C -->|"F07 · ejecutar con el rol limitado"| ROL
 B -.->|"F04 · decisión y correlación"| L
 style APP fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style DAT fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Backend de aplicación → Base de datos | Controlador SQL con parámetros | statement, param_resource_id, tenant_id | 🔒 confidencial | La base ejecuta una sentencia preparada con rol mínimo; no concatena entrada. |
| F07 | Base de datos → Rol con mínimo privilegio | Autorización de base | rol, operación | 🔒 interno | El rol no puede alterar el esquema |
| F04 | Backend de aplicación → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟩 Aplicación · 🟪 Datos · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Cliente web<br/>no confiable
 participant n_B as 🛡️ Backend de aplicación<br/>esquema, autorización, codificación
 participant n_ESQ as 📐 Esquema de entrada
 participant n_ORM as 🔧 Consulta parametrizada
 participant n_C as ⚙️ Base de datos<br/>sentencia preparada y rol mínimo
 participant n_ROL as 🛡️ Rol con mínimo privilegio
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. La entrada llega al servidor
 n_A->>n_B: F01 · petición con datos del usuario
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_ORM: 2. El servidor valida y parametriza
 n_B->>n_ESQ: F05 · validar contra el esquema
 n_B->>n_ORM: F06 · construir consulta parametrizada
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. La base ejecuta con mínimo privilegio
 n_B->>n_C: F02 · consulta a la base de datos 🔒
 n_C->>n_ROL: F07 · ejecutar con el rol limitado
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
 subgraph S1["1 · Validar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Esquema por lista permitida"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Consultar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Consultas parametrizadas"]:::ctl
  c2_2["Rol de base de datos mínimo"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Responder"]
  direction TB
  sp3[" "]:::sep
  c3_1["Codificación según contexto"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/Validacion.md#v05" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Entrada con caracteres especiales que altera la consulta o la página"]:::amen
  g1_2["Respuesta que interpreta datos como código"]:::amen
  g1_3["Inyección SQL por concatenación"]:::amen
  g1_4["Rol de aplicación con más permisos de los necesarios"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SI-10"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Validar** — _¿Solo entra lo esperado?_<br>Si falla: entradas que alteran la lógica.
- **2 · Consultar** — _¿Se concatena?_<br>Si falla: inyección SQL.
- **3 · Responder** — _¿Cómo se codifica la salida?_<br>Si falla: datos interpretados como código.
- **4 · Registrar** — _¿Qué queda registrado?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Validar | Esquema por lista permitida | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Consultar | Consultas parametrizadas | [Validacion.md#v02](Validacion.md#v02) |
|  | Rol de base de datos mínimo | [Validacion.md#v03](Validacion.md#v03) |
| 3 · Responder | Codificación según contexto | [Validacion.md#v04](Validacion.md#v04) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Entrada con caracteres especiales que altera la consulta o la página](Validacion.md#v01) · [Respuesta que interpreta datos como código](Validacion.md#v04) · [Inyección SQL por concatenación](Validacion.md#v02) · [Rol de aplicación con más permisos de los necesarios](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SI-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Entrada con caracteres especiales que altera la consulta o la página | Validación por lista permitida y salida codificada | Esquema por lista permitida | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | T · Manipulación | Respuesta que interpreta datos como código | Codificación según el contexto de salida | Codificación según contexto | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F02 | T · Manipulación | Inyección SQL por concatenación | Consultas parametrizadas | Consultas parametrizadas | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Rol de aplicación con más permisos de los necesarios | Rol de base de datos mínimo | Rol de base de datos mínimo | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Cliente web → Backend de aplicación | HTTPS con JSON | request_id, resource_id, display_name | 🔒 interno | El backend valida esquema, longitud, autenticación, autorización de objeto y codificación de salida. |
| F05 | Backend de aplicación → Esquema de entrada | Validación | campos, tipos, longitudes | 🔒 interno | Se rechaza lo que no cumple el esquema |
| F06 | Backend de aplicación → Consulta parametrizada | Construcción de consulta | plantilla, parámetros | 🔒 interno | Los valores nunca se concatenan |
| F02 | Backend de aplicación → Base de datos | Controlador SQL con parámetros | statement, param_resource_id, tenant_id | 🔒 confidencial | La base ejecuta una sentencia preparada con rol mínimo; no concatena entrada. |
| F07 | Base de datos → Rol con mínimo privilegio | Autorización de base | rol, operación | 🔒 interno | El rol no puede alterar el esquema |
| F03 | Backend de aplicación → Cliente web | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Backend de aplicación → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"request_id": "R-01", "resource_id": "obj-01", "display_name": "ejemplo", "tenant_id": "T-A"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Esquema por lista permitida | `lista permitida` | Backend de aplicación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-10: Information Input Validation | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Consultas parametrizadas | `siempre` | Backend de aplicación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-10: Information Input Validation | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Rol de base de datos mínimo | `solo lo necesario` | Base de datos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: Least Privilege | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Codificación según contexto | `contextual` | Backend de aplicación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-10: Information Input Validation | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Esquema por lista permitida | `lista permitida` | aceptar solo campos, tipos, longitudes y formatos esperados; rechazar lo demás | Entradas inesperadas llegan a la lógica y a la base. | Esquemas muy estrictos rechazan datos legítimos poco comunes; se revisan con los equipos. | V01 |
| Consultas parametrizadas | `siempre` | toda consulta usa parámetros; nada se concatena | Una inyección permite leer o alterar datos. | Consultas dinámicas complejas (ordenamiento, columnas) requieren listas permitidas. | V02 |
| Rol de base de datos mínimo | `solo lo necesario` | la aplicación usa un rol sin permisos de administración ni acceso a otras tablas | Una inyección con un rol amplio compromete toda la base. | Roles muy estrechos obligan a mantener permisos por funcionalidad. | V03 |
| Codificación según contexto | `contextual` | codificar la salida según donde se inserta (HTML, atributo, JavaScript, URL) | Datos del usuario se ejecutan como código en el navegador de otros. | Doble codificación rompe la visualización; se codifica una vez, en el punto de salida. | V04 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Backend de aplicación | [Parámetros del componente](config.yaml) | [Esquema por lista permitida](Validacion.md#v01)<br>[Consultas parametrizadas](Validacion.md#v02)<br>[Codificación según contexto](Validacion.md#v04) |
| Base de datos | [Parámetros del componente](config.yaml) | [Rol de base de datos mínimo](Validacion.md#v03) |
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

- Entrada rechazada: respuesta de error genérica; el detalle solo en el registro.
- Esquema desactualizado: rechazo hasta actualizarlo; no se relaja la validación.
- Consulta dinámica necesaria: usar listas permitidas para los identificadores.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Definir esquemas por ruta.
2. Reemplazar consultas concatenadas.
3. Reducir el rol de base de datos.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-10: Information Input Validation. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-6: Least Privilege. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
