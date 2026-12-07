# Publicación de servicio mediante proxy de borde

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Un servicio se publica solo a través de un proxy de borde que valida lo que entra, y el backend no es alcanzable directamente.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Puertos públicos mínimos, validación de host y ruta en el borde, backend accesible solo desde el proxy y administración separada |
| Fuera de alcance | Seguridad de la aplicación y protección DDoS |

## Aplicabilidad

**Úsalo cuando:** los servicios se exponen directamente a Internet o el backend acepta tráfico desde cualquier origen.

**No lo uses (o adáptalo) cuando:** el servicio no se publica.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un servicio interno se publica abriendo su puerto al mundo. Los escáneres lo encuentran en minutos, explotan una versión vieja y entran. Además, por el mismo puerto se alcanzaba la consola de administración.

**La idea.** Un proxy inverso es lo único visible: expone el puerto 443, valida host, ruta y TLS, y elimina encabezados de identidad que el cliente podría falsificar. El backend solo acepta tráfico del proxy y la administración usa una red distinta.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El cliente llega al proxy de borde**

El proxy termina TLS y presenta el servicio; el origen no se expone.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph EXT["Cliente externo<br/>&nbsp;"]
  A["👤 Cliente externo<br/>no confiable"]
 end
 subgraph BOR["Borde (DMZ)<br/>&nbsp;"]
  B["🛡️ Proxy inverso y firewall<br/>host, ruta, TLS, reglas"]
  TLS["🔒 Terminación TLS"]
 end
 A -->|"F01 · solicitud pública"| TLS
 B -->|"F03 · resultado"| A
 style EXT fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style BOR fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Cliente externo → Terminación TLS | HTTPS público | host, method, path, source_ref | 🔒 interno | El borde valida host, ruta, TLS y reglas de exposición, y elimina encabezados de identidad del cliente. |
| F03 | Proxy inverso y firewall → Cliente externo | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. El borde filtra**

Reglas de firewall y WAF antes de reenviar al servicio.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph BOR["Borde (DMZ)<br/>&nbsp;"]
  B["🛡️ Proxy inverso y firewall<br/>host, ruta, TLS, reglas"]
  WAF{{"🛡️ Reglas WAF"}}
  TLS["🔒 Terminación TLS"]
 end
 TLS -->|"F05 · tráfico descifrado"| B
 B -->|"F06 · inspección de reglas"| WAF
 style BOR fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Terminación TLS → Proxy inverso y firewall | Tráfico interno | petición | 🔒 interno | Se descifra solo en el borde |
| F06 | Proxy inverso y firewall → Reglas WAF | Inspección | petición, reglas | 🔒 interno | Se bloquea lo que viola la política |

**3. El servicio responde solo al proxy**

El servicio acepta tráfico únicamente del proxy y reporta su estado.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph BOR["Borde (DMZ)<br/>&nbsp;"]
  B["🛡️ Proxy inverso y firewall<br/>host, ruta, TLS, reglas"]
 end
 subgraph APP["Servicio de aplicación<br/>&nbsp;"]
  C[("⚙️ Servicio de aplicación<br/>solo acepta al proxy")]
  SAL{{"🩺 Verificación de salud"}}
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · solicitud al backend 🔒"| C
 C -->|"F07 · estado del servicio"| SAL
 B -.->|"F04 · decisión y correlación"| L
 style BOR fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style APP fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Proxy inverso y firewall → Servicio de aplicación | HTTPS restringido hacia el backend | route, request_id, upstream | 🔒 confidencial | El backend valida la identidad del proxy y el acceso del usuario si aplica. |
| F07 | Servicio de aplicación → Verificación de salud | Chequeo de salud | estado | 🔒 interno | El borde saca del balanceo un servicio no sano |
| F04 | Proxy inverso y firewall → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Cliente externo<br/>no confiable
 participant n_B as 🛡️ Proxy inverso y firewall<br/>host, ruta, TLS, reglas
 participant n_WAF as 🛡️ Reglas WAF
 participant n_TLS as 🔒 Terminación TLS
 participant n_C as ⚙️ Servicio de aplicación<br/>solo acepta al proxy
 participant n_SAL as 🩺 Verificación de salud
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_TLS: 1. El cliente llega al proxy de borde
 n_A->>n_TLS: F01 · solicitud pública
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_TLS: 2. El borde filtra
 n_TLS->>n_B: F05 · tráfico descifrado
 n_B->>n_WAF: F06 · inspección de reglas
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. El servicio responde solo al proxy
 n_B->>n_C: F02 · solicitud al backend 🔒
 n_C->>n_SAL: F07 · estado del servicio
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
 subgraph S1["1 · Exponer lo mínimo"]
  direction TB
  sp1[" "]:::sep
  c1_1["Puertos públicos mínimos"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Validar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Red de administración separada"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Proteger el backend"]
  direction TB
  sp3[" "]:::sep
  c3_1["Backend accesible solo desde el proxy"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["El cliente envía encabezados de identidad falsos"]:::amen
  g1_2["Se publican rutas internas o de administración"]:::amen
  g1_3["Acceso directo al backend que se salta el borde"]:::amen
  g1_4["Un tercero se hace pasar por el proxy"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SC-7"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · CM-7"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AC-17"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Exponer lo mínimo** — _¿Qué es visible?_<br>Si falla: superficie innecesaria.
- **2 · Validar** — _¿Host y ruta correctos?_<br>Si falla: rutas internas expuestas.
- **3 · Proteger el backend** — _¿Se puede saltar el borde?_<br>Si falla: acceso directo.
- **4 · Registrar** — _¿Qué pasó por el borde?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Exponer lo mínimo | Puertos públicos mínimos | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Validar | Red de administración separada | [Validacion.md#v03](Validacion.md#v03) |
| 3 · Proteger el backend | Backend accesible solo desde el proxy | [Validacion.md#v02](Validacion.md#v02) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [El cliente envía encabezados de identidad falsos](Validacion.md#v01) · [Se publican rutas internas o de administración](Validacion.md#v03) · [Acceso directo al backend que se salta el borde](Validacion.md#v02) · [Un tercero se hace pasar por el proxy](Validacion.md#v02)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SC-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-17](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | S · Suplantación | El cliente envía encabezados de identidad falsos | Eliminar encabezados de identidad en el borde | Puertos públicos mínimos | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | E · Elevación de privilegios | Se publican rutas internas o de administración | Lista explícita de rutas publicadas | Red de administración separada | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Acceso directo al backend que se salta el borde | Backend solo desde el proxy | Backend accesible solo desde el proxy | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | S · Suplantación | Un tercero se hace pasar por el proxy | Identidad del proxy verificada por el backend | Backend accesible solo desde el proxy | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Cliente externo → Terminación TLS | HTTPS público | host, method, path, source_ref | 🔒 interno | El borde valida host, ruta, TLS y reglas de exposición, y elimina encabezados de identidad del cliente. |
| F05 | Terminación TLS → Proxy inverso y firewall | Tráfico interno | petición | 🔒 interno | Se descifra solo en el borde |
| F06 | Proxy inverso y firewall → Reglas WAF | Inspección | petición, reglas | 🔒 interno | Se bloquea lo que viola la política |
| F02 | Proxy inverso y firewall → Servicio de aplicación | HTTPS restringido hacia el backend | route, request_id, upstream | 🔒 confidencial | El backend valida la identidad del proxy y el acceso del usuario si aplica. |
| F07 | Servicio de aplicación → Verificación de salud | Chequeo de salud | estado | 🔒 interno | El borde saca del balanceo un servicio no sano |
| F03 | Proxy inverso y firewall → Cliente externo | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Proxy inverso y firewall → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"host": "servicio.lab.example", "method": "GET", "path": "/api/v1", "request_id": "R-01", "upstream": "backend-lab"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Puertos públicos mínimos | `443` | Proxy inverso y firewall | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7: Boundary Protection; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-7: Least Functionality | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Backend accesible solo desde el proxy | `solo proxy` | Servicio de aplicación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7: Boundary Protection | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Red de administración separada | `separada` | Proxy inverso y firewall | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-17: Remote Access | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Puertos públicos mínimos | `443` | solo se expone el puerto de HTTPS; todo lo demás está cerrado | Servicios innecesarios expuestos. | Servicios con otros puertos requieren un diseño aparte. | V01 |
| Backend accesible solo desde el proxy | `solo proxy` | el backend solo acepta conexiones del proxy | Se llega al backend saltándose el borde. | Si el proxy cae, no hay otra vía de acceso; se prevé redundancia. | V02 |
| Red de administración separada | `separada` | la administración usa otra red y credenciales, nunca el camino público | La consola administrativa queda expuesta. | Dos redes aumentan la operación. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Proxy inverso y firewall | [Parámetros del componente](config.yaml) | [Puertos públicos mínimos](Validacion.md#v01)<br>[Red de administración separada](Validacion.md#v03) |
| Servicio de aplicación | [Parámetros del componente](config.yaml) | [Backend accesible solo desde el proxy](Validacion.md#v02) |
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

- Proxy caído: redundancia; el backend no se abre como contingencia.
- Ruta nueva: se publica con revisión; no por defecto.
- Ataque a la aplicación: reglas del borde como mitigación temporal.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Cerrar puertos innecesarios.
2. Aislar el backend.
3. Separar la red de administración.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-7: Boundary Protection. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-7: Least Functionality. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-17: Remote Access. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
