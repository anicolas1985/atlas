# Responsabilidad compartida en almacenamiento gestionado

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Deja explícito qué protege el proveedor de un almacenamiento gestionado y qué configura y verifica el cliente; no prescribe un proveedor.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Configuración de acceso, cifrado, versionado, registro y retención de un almacenamiento de objetos gestionado, y el reparto de responsabilidades con el proveedor |
| Fuera de alcance | Seguridad del proveedor (centros de datos, hipervisor), bases de datos gestionadas y clasificación del dato |

## Aplicabilidad

**Úsalo cuando:** se guardan datos de la organización en un servicio de almacenamiento gestionado y hay que dejar claro quién responde de qué.

**No lo uses (o adáptalo) cuando:** el almacenamiento es local y propio (el reparto de responsabilidades es otro), o los datos son públicos por diseño y sin valor.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un equipo crea un bucket de almacenamiento para reportes. Por comodidad queda con acceso público «temporal» que nadie retira. El proveedor garantiza que el servicio está bien operado, pero la configuración era del equipo: un buscador indexa los reportes y aparecen datos de clientes en Internet.

**La idea.** El proveedor protege la infraestructura; el cliente responde de la configuración y del acceso. El patrón convierte esa frontera en una lista: qué se bloquea por defecto, quién accede con qué mínimo, cómo se cifra, cómo se recupera y qué se registra, y cada punto tiene una prueba.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El cliente controla el acceso**

Permisos mínimos y bloqueo del acceso público son del cliente.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph PRN["Principales<br/>&nbsp;"]
  P(["👤 Usuario o servicio"])
 end
 subgraph CLI["Responsabilidad del cliente<br/>&nbsp;"]
  IAM["🔑 Control de acceso<br/>permisos y bloqueo público"]
 end
 subgraph PRV["Responsabilidad del proveedor<br/>&nbsp;"]
  S["🗄️ Almacenamiento gestionado<br/>infraestructura del proveedor"]
 end
 P -->|"F01 · solicitud de lectura o escritura 🔒"| IAM
 IAM -->|"F02 · operación sobre el objeto 🔒"| S
 style PRN fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style CLI fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style PRV fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Usuario o servicio → Control de acceso | Solicitud autenticada | principal, objeto, acción | 🔒 identidad | Mínimo privilegio |
| F02 | Control de acceso → Almacenamiento gestionado | Operación sobre objeto | objeto, versión | 🔒 dato del cliente | Acceso público bloqueado |

**2. El proveedor protege la infraestructura**

El proveedor opera el servicio; el cliente decide cifrado, claves y versiones.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CLI["Responsabilidad del cliente<br/>&nbsp;"]
  K[("🗝️ Gestión de claves del cliente")]
 end
 subgraph PRV["Responsabilidad del proveedor<br/>&nbsp;"]
  S["🗄️ Almacenamiento gestionado<br/>infraestructura del proveedor"]
 end
 S -.->|"F03 · cifrado y descifrado"| K
 style CLI fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style PRV fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F03 | Almacenamiento gestionado → Gestión de claves del cliente | Operación de clave | clave_id | 🔒 clave | La clave es del cliente |

**3. Se registra y se puede recuperar**

El acceso queda registrado; las versiones permiten recuperar borrados.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CLI["Responsabilidad del cliente<br/>&nbsp;"]
  IAM["🔑 Control de acceso<br/>permisos y bloqueo público"]
  POL[/"📜 Política de retención y versiones"/]
 end
 subgraph PRV["Responsabilidad del proveedor<br/>&nbsp;"]
  S["🗄️ Almacenamiento gestionado<br/>infraestructura del proveedor"]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("📈 Registro de acceso a datos")]
 end
 S -.->|"F04 · evento de acceso a datos"| L
 IAM -->|"F05 · borrado y versiones"| S
 IAM -->|"F06 · aplicar retención"| POL
 style CLI fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style PRV fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#d97706,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F04 | Almacenamiento gestionado → Registro de acceso a datos | Evento | principal, objeto, resultado | evento sin secretos | Se registra la lectura y la escritura |
| F05 | Control de acceso → Almacenamiento gestionado | Gestión de versiones | objeto, versión | 🔒 dato del cliente | El borrado exige control adicional |
| F06 | Control de acceso → Política de retención y versiones | Política | retención, versiones | 🔒 interno | La retención es obligatoria |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 actor n_P as 👤 Usuario o servicio
 participant n_IAM as 🔑 Control de acceso<br/>permisos y bloqueo público
 participant n_K as 🗝️ Gestión de claves del cliente
 participant n_POL as 📜 Política de retención y versiones
 participant n_S as 🗄️ Almacenamiento gestionado<br/>infraestructura del proveedor
 participant n_L as 📈 Registro de acceso a datos
 rect rgb(224,242,254)
 Note over n_P,n_S: 1. El cliente controla el acceso
 n_P->>n_IAM: F01 · solicitud de lectura o escritura 🔒
 n_IAM->>n_S: F02 · operación sobre el objeto 🔒
 end
 rect rgb(236,253,245)
 Note over n_K,n_S: 2. El proveedor protege la infraestructura
 n_S-->>n_K: F03 · cifrado y descifrado
 end
 rect rgb(255,244,229)
 Note over n_IAM,n_L: 3. Se registra y se puede recuperar
 n_S-->>n_L: F04 · evento de acceso a datos
 n_IAM->>n_S: F05 · borrado y versiones
 n_IAM->>n_POL: F06 · aplicar retención
 end
```
<!-- /atlas:secuencia -->

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Cerrar lo público"]
  direction TB
  sp1[" "]:::sep
  c1_1["Bloqueo de acceso público"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Permisos mínimos"]
  direction TB
  sp2[" "]:::sep
  c2_1["Permisos mínimos"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Proteger el dato"]
  direction TB
  sp3[" "]:::sep
  c3_1["TLS obligatorio"]:::ctl
  c3_2["Cifrado en reposo"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Poder recuperar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Versionado y retención"]:::ctl
  c4_2["Purga con aprobación"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 subgraph S5["5 · Registrar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Registro de acceso a datos"]:::ctl
  sp5 ~~~ c5_1
 end
 S1 --> S2 --> S3 --> S4 --> S5
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S5 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v07" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Amenazas cubiertas"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Exposición pública"]:::amen
  g1_2["Permisos excesivos"]:::amen
  g1_3["Lectura en tránsito o en reposo"]:::amen
  g1_4["Borrado sin recuperación"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (por tema, sin contrastar)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["Responsabilidad compartida (CSA y proveedor)"]:::fund
  g2_2["NIST SP 800-53 · SC-28"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Cerrar lo público** — _¿Puede alguien sin identidad leer este almacenamiento?_<br>Si falla: los datos aparecen en Internet.
- **2 · Permisos mínimos** — _¿Cada identidad tiene solo lo que necesita?_<br>Si falla: una identidad comprometida lee todo.
- **3 · Proteger el dato** — _¿Está cifrado en tránsito y en reposo?_<br>Si falla: se lee el dato en la red o en el medio.
- **4 · Poder recuperar** — _¿Se puede volver atrás tras un borrado?_<br>Si falla: una pérdida es definitiva.
- **5 · Registrar** — _¿Cada acceso a datos deja rastro sin el contenido?_<br>Si falla: no se puede investigar un incidente.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Cerrar lo público | Bloqueo de acceso público | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Permisos mínimos | Permisos mínimos | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Proteger el dato | TLS obligatorio | [Validacion.md#v03](Validacion.md#v03) |
|  | Cifrado en reposo | [Validacion.md#v04](Validacion.md#v04) |
| 4 · Poder recuperar | Versionado y retención | [Validacion.md#v05](Validacion.md#v05) |
|  | Purga con aprobación | [Validacion.md#v06](Validacion.md#v06) |
| 5 · Registrar | Registro de acceso a datos | [Validacion.md#v07](Validacion.md#v07) |

**Amenazas cubiertas:** [Exposición pública](Validacion.md#v01) · [Permisos excesivos](Validacion.md#v02) · [Lectura en tránsito o en reposo](Validacion.md#v04) · [Borrado sin recuperación](Validacion.md#v05)

**Fundamentos (por tema, sin contrastar):** [Responsabilidad compartida (CSA y proveedor)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 · SC-28](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | I · Divulgación de información | Exposición pública del contenido por una configuración permisiva | Bloqueo de acceso público a nivel de cuenta | Bloqueo de acceso público | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | E · Elevación de privilegios | Identidades con permisos de sobra o principales con comodín | Permisos mínimos y sin comodines | Permisos mínimos | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | I · Divulgación de información | Lectura del tráfico en tránsito | TLS obligatorio | TLS obligatorio | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | Datos legibles si se accede al medio físico o a una copia | Cifrado en reposo con clave gestionada y rotación | Cifrado en reposo; Rotación de la clave | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | Accesos a datos sin rastro | Registro de eventos de datos activado | Registro de acceso a datos | [V07](Validacion.md#v07) | guía manual, no ejecutado |
| F05 | T · Manipulación | Borrado o sobrescritura accidental o maliciosa | Versionado, retención y aprobación para purgar | Versionado y retención; Purga con aprobación | [V05](Validacion.md#v05) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Usuario o servicio → Control de acceso | Solicitud autenticada | principal, objeto, acción | 🔒 identidad | Mínimo privilegio |
| F02 | Control de acceso → Almacenamiento gestionado | Operación sobre objeto | objeto, versión | 🔒 dato del cliente | Acceso público bloqueado |
| F03 | Almacenamiento gestionado → Gestión de claves del cliente | Operación de clave | clave_id | 🔒 clave | La clave es del cliente |
| F04 | Almacenamiento gestionado → Registro de acceso a datos | Evento | principal, objeto, resultado | evento sin secretos | Se registra la lectura y la escritura |
| F05 | Control de acceso → Almacenamiento gestionado | Gestión de versiones | objeto, versión | 🔒 dato del cliente | El borrado exige control adicional |
| F06 | Control de acceso → Política de retención y versiones | Política | retención, versiones | 🔒 interno | La retención es obligatoria |
<!-- /atlas:interfaces -->

Ejemplo sintético de política que bloquea el acceso público (los valores son ficticios):

```json
{"bucket": "reportes-example", "public_access": "blocked", "encryption": "enabled", "versioning": "enabled", "log_data_events": true}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Bloqueo de acceso público | `activo a nivel de cuenta` | Control de acceso del cliente | [Cloud Security Alliance](https://cloudsecurityalliance.org/research/guidance) · responsabilidad del cliente sobre la configuración (versión sin contrastar) | sugerido | identificada, sin contrastar con la cláusula | V01 |
| Permisos mínimos | `por identidad, sin comodines` | Control de acceso del cliente | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6 Least Privilege (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| TLS obligatorio | `requerido` | Control de acceso del cliente | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-8 Transmission Confidentiality and Integrity (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Cifrado en reposo | `activo` | Almacenamiento y claves | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-28 Protection of Information at Rest (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Rotación de la clave | `365 días` | Almacenamiento y claves | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V04 |
| Versionado y retención | `90 días` | Almacenamiento y claves | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Purga con aprobación | `requerida` | Almacenamiento y claves | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Registro de acceso a datos | `activo` | Registro de acceso | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Datos excluidos del registro | `contenido y claves de acceso` | Registro de acceso | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Bloqueo de acceso público | `activo a nivel de cuenta` | bloquear el acceso público a nivel de cuenta; las excepciones, por aprobación y con caducidad | Datos expuestos en Internet por una configuración local. | Casos legítimos de publicación necesitan un camino de excepción. | V01 |
| Permisos mínimos | `por identidad, sin comodines` | permisos por identidad y por operación; sin principales con «*» | Una identidad comprometida accede a todo. | Más políticas que mantener. | V02 |
| TLS obligatorio | `requerido` | rechazar las conexiones sin TLS; la versión mínima la fija la política de la organización | El tráfico se lee o altera en la red. | Clientes antiguos dejan de conectar. | V03 |
| Cifrado en reposo | `activo` | cifrar en reposo con una clave gestionada; quién controla la clave lo decide el riesgo | Los datos son legibles desde una copia o el medio. | Dependencia de la gestión de claves. | V04 |
| Rotación de la clave | `365 días` | rotación periódica; el plazo es criterio de ingeniería (hipótesis) | Una clave comprometida sirve durante años. | Rotar con frecuencia aumenta la carga operativa. | V04 |
| Versionado y retención | `90 días` | versionado activo y retención definida; el plazo lo fija el requisito aplicable (criterio a resolver) | Un borrado o sobrescritura no se puede recuperar. | Retener de más aumenta el costo y la exposición de datos. | V05 |
| Purga con aprobación | `requerida` | purgar versiones o desactivar el versionado exige aprobación | Una cuenta comprometida destruye los datos y las copias. | Demora operativa en limpiezas legítimas. | V06 |
| Registro de acceso a datos | `activo` | registrar lecturas y escrituras de objetos con el principal y la operación | No se puede investigar quién accedió. | Volumen y costo del registro. | V07 |
| Datos excluidos del registro | `contenido y claves de acceso` | nunca registrar el contenido del objeto ni claves de acceso | El registro se vuelve otra copia de datos sensibles. | Menos contexto forense: se compensa con la referencia del objeto. | V07 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Control de acceso del cliente | [Bloqueo público y permisos](config.yaml) | [Acceso público](Validacion.md#v01)<br>[Permisos excesivos](Validacion.md#v02)<br>[Conexión sin TLS](Validacion.md#v03) |
| Almacenamiento y claves | [Cifrado, versionado y retención](config.yaml) | [Cifrado y rotación](Validacion.md#v04)<br>[Borrado y recuperación](Validacion.md#v05)<br>[Purga con aprobación](Validacion.md#v06) |
| Registro de acceso | [Campos y exclusiones](config.yaml) | [Registro sin contenido](Validacion.md#v07) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado: pasa; se comprobó que falla si se relaja un valor. |


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Clave no disponible: no se puede leer el objeto; la gestión de claves debe tener su propia disponibilidad y recuperación.
- Borrado accidental o malicioso: el versionado y la retención permiten recuperar; definir quién puede purgar.
- Cambio de configuración: pasa por revisión; una desviación (por ejemplo, acceso público) se detecta y se corrige.
- Registro desactivado: se pierde la trazabilidad; alertar si se apaga.

## Riesgo residual y límites

- **Frontera de responsabilidad:** depende del proveedor y del servicio; este patrón no la define por proveedor, hay que contrastarla con su modelo documentado.
- **Alcance:** no clasifica los datos ni cubre la seguridad interna del proveedor.
- **Configuración del proveedor:** los nombres y valores varían; los parámetros son semánticos, no sintaxis de un proveedor.
- **Valores:** retención y plazos son hipótesis de laboratorio; referencias sin contrastar; ninguna prueba se ejecutó contra un servicio real.
- **Supuestos:** hay un dueño del dato, una clave gestionada y un registro protegido.

## Adopción

1. Inventariar los almacenamientos y sus dueños.
2. Bloquear el acceso público a nivel de cuenta y revisar excepciones.
3. Aplicar permisos mínimos por identidad y exigir TLS.
4. Activar cifrado, versionado y registro de acceso a datos.
5. Definir retención y quién puede purgar.
6. Ejecutar los casos de `Validacion.md` en una cuenta de laboratorio autorizada y guardar la evidencia.

## Estándares y fundamentos técnicos

- [Cloud Security Alliance · guía de seguridad](https://cloudsecurityalliance.org/research/guidance): modelo de responsabilidad compartida. Versión sin contrastar.
- Modelo de responsabilidad compartida del proveedor elegido: es la fuente de la frontera real. Hay que contrastar el servicio concreto.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-3, AC-6, SC-8, SC-13, SC-28 y AU-2. Controles contrastados con el catálogo OSCAL de NIST (Rev. 5.2.0).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
