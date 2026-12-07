# Resolver administrado y validación DNSSEC

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Los clientes usan solo resolvers autorizados que validan DNSSEC, y un intento de saltarlos o una respuesta inválida se detiene.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Resolver administrado, validación DNSSEC, política de consulta y control de salida DNS |
| Fuera de alcance | Protección del servidor autoritativo y filtrado de contenido |

## Aplicabilidad

**Úsalo cuando:** los equipos pueden usar cualquier resolver y el DNS se manipula o se usa para filtrar datos sin que nadie lo vea.

**No lo uses (o adáptalo) cuando:** no hay DNS propio ni requisitos de integridad de respuestas.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un equipo infectado usa un resolver externo para consultar dominios del atacante con datos codificados en los nombres. La organización no ve nada porque su resolver nunca interviene, y las respuestas falsas tampoco se detectan.

**La idea.** Los clientes solo consultan resolvers autorizados; el firewall bloquea el DNS hacia otros destinos. El resolver valida la cadena DNSSEC cuando la zona está firmada y devuelve error ante respuestas inválidas, en lugar de pasarlas.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El cliente solo usa el resolver administrado**

Cualquier consulta DNS directa a otro servidor se bloquea.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CLI["Cliente corporativo<br/>&nbsp;"]
  A["👤 Cliente corporativo<br/>consulta DNS"]
  BLQ{{"🧱 Bloqueo de DNS directo<br/>solo resolvers autorizados"}}
 end
 A -->|"F05 · ¿consulta a un resolver autorizado?"| BLQ
 style CLI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Cliente corporativo → Bloqueo de DNS directo | Regla de red | destino, puerto 53 | 🔒 interno | Se bloquea el DNS directo |

**2. El resolver consulta y valida**

Consulta al autoritativo y valida la firma con la cadena DNSSEC.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CLI["Cliente corporativo<br/>&nbsp;"]
  A["👤 Cliente corporativo<br/>consulta DNS"]
 end
 subgraph RES["Resolver recursivo<br/>&nbsp;"]
  B["🛡️ Resolver recursivo<br/>política y DNSSEC"]
 end
 subgraph AUT["DNS autoritativo<br/>&nbsp;"]
  C[("⚙️ DNS autoritativo<br/>zona firmada o no")]
  DNK[/"🔑 Cadena DNSSEC<br/>DS · DNSKEY"/]
 end
 A -->|"F01 · consulta DNS"| B
 B -->|"F02 · respuesta autoritativa"| C
 C -.->|"F06 · cadena de confianza"| DNK
 style CLI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style RES fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style AUT fill:#f5f5f4,stroke:#78716c,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Cliente corporativo → Resolver recursivo | DNS por canal autorizado | qname, qtype, client_ref, query_id | 🔒 interno | El resolver valida la política de consulta y la cadena DNSSEC en zonas firmadas. |
| F02 | Resolver recursivo → DNS autoritativo | Respuesta DNS y registro | qname, rcode, dnssec_status, policy | 🔒 interno | El cliente consume solo el resolver autorizado y la política de salida restringe el acceso directo. |
| F06 | DNS autoritativo → Cadena DNSSEC | Validación DNSSEC | DS, DNSKEY, RRSIG | 🔒 interno | Firma inválida: la respuesta se descarta |

**3. Se responde con lo validado**

Una respuesta que no valida se descarta; solo lo validado entra en caché.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CLI["Cliente corporativo<br/>&nbsp;"]
  A["👤 Cliente corporativo<br/>consulta DNS"]
 end
 subgraph RES["Resolver recursivo<br/>&nbsp;"]
  B["🛡️ Resolver recursivo<br/>política y DNSSEC"]
  CAC[("⚡ Caché validada")]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F07 · guardar lo validado"| CAC
 B -->|"F03 · resultado"| A
 B -.->|"F04 · decisión y correlación"| L
 style CLI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style RES fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Resolver recursivo → Caché validada | Escritura de caché | nombre, TTL | 🔒 interno | Solo se cachea lo validado |
| F03 | Resolver recursivo → Cliente corporativo | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Resolver recursivo → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟫 Terceros · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Cliente corporativo<br/>consulta DNS
 participant n_BLQ as 🧱 Bloqueo de DNS directo<br/>solo resolvers autorizados
 participant n_B as 🛡️ Resolver recursivo<br/>política y DNSSEC
 participant n_CAC as ⚡ Caché validada
 participant n_C as ⚙️ DNS autoritativo<br/>zona firmada o no
 participant n_DNK as 🔑 Cadena DNSSEC<br/>DS · DNSKEY
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_BLQ: 1. El cliente solo usa el resolver administrado
 n_A->>n_BLQ: F05 · ¿consulta a un resolver autorizado?
 end
 rect rgb(236,253,245)
 Note over n_A,n_DNK: 2. El resolver consulta y valida
 n_A->>n_B: F01 · consulta DNS
 n_B->>n_C: F02 · respuesta autoritativa
 n_C-->>n_DNK: F06 · cadena de confianza
 end
 rect rgb(255,244,229)
 Note over n_A,n_L: 3. Se responde con lo validado
 n_B->>n_CAC: F07 · guardar lo validado
 n_B->>n_A: F03 · resultado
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
 subgraph S1["1 · Obligar al resolver"]
  direction TB
  sp1[" "]:::sep
  c1_1["Resolvers autorizados"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Validar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Validación DNSSEC"]:::ctl
  c2_2["Respuesta inválida como error"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Observar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Registro de consultas"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v05" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un cliente usa un resolver no autorizado para evadir controles"]:::amen
  g1_2["Exfiltración de datos en nombres de dominio"]:::amen
  g1_3["Respuesta falsa por envenenamiento de caché"]:::amen
  g1_4["Una respuesta inválida se entrega como si fuera buena"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SC-20"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SC-21"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Obligar al resolver** — _¿Quién resuelve?_<br>Si falla: evasión de controles.
- **2 · Validar** — _¿La respuesta es auténtica?_<br>Si falla: envenenamiento.
- **3 · Observar** — _¿Qué se consulta?_<br>Si falla: exfiltración invisible.
- **4 · Registrar** — _¿Qué decisión se tomó?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Obligar al resolver | Resolvers autorizados | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Validar | Validación DNSSEC | [Validacion.md#v02](Validacion.md#v02) |
|  | Respuesta inválida como error | [Validacion.md#v03](Validacion.md#v03) |
| 3 · Observar | Registro de consultas | [Validacion.md#v04](Validacion.md#v04) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Un cliente usa un resolver no autorizado para evadir controles](Validacion.md#v01) · [Exfiltración de datos en nombres de dominio](Validacion.md#v04) · [Respuesta falsa por envenenamiento de caché](Validacion.md#v02) · [Una respuesta inválida se entrega como si fuera buena](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SC-20](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-21](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Un cliente usa un resolver no autorizado para evadir controles | Resolvers autorizados y bloqueo de salida | Resolvers autorizados | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | I · Divulgación de información | Exfiltración de datos en nombres de dominio | Registro y alertas sobre consultas anómalas | Registro de consultas | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F02 | T · Manipulación | Respuesta falsa por envenenamiento de caché | Validación DNSSEC | Validación DNSSEC | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | Una respuesta inválida se entrega como si fuera buena | Devolver error ante una respuesta inválida | Respuesta inválida como error | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Cliente corporativo → Bloqueo de DNS directo | Regla de red | destino, puerto 53 | 🔒 interno | Se bloquea el DNS directo |
| F01 | Cliente corporativo → Resolver recursivo | DNS por canal autorizado | qname, qtype, client_ref, query_id | 🔒 interno | El resolver valida la política de consulta y la cadena DNSSEC en zonas firmadas. |
| F02 | Resolver recursivo → DNS autoritativo | Respuesta DNS y registro | qname, rcode, dnssec_status, policy | 🔒 interno | El cliente consume solo el resolver autorizado y la política de salida restringe el acceso directo. |
| F06 | DNS autoritativo → Cadena DNSSEC | Validación DNSSEC | DS, DNSKEY, RRSIG | 🔒 interno | Firma inválida: la respuesta se descarta |
| F07 | Resolver recursivo → Caché validada | Escritura de caché | nombre, TTL | 🔒 interno | Solo se cachea lo validado |
| F03 | Resolver recursivo → Cliente corporativo | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Resolver recursivo → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"qname": "app.lab.example", "qtype": "A", "dnssec_status": "bogus", "rcode": "SERVFAIL"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Resolvers autorizados | `lista explícita` | Resolver recursivo | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-20: Secure Name/Address Resolution Service (Authoritative Source); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-21: Secure Name/Address Resolution Service (Recursive or Caching Resolver) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Validación DNSSEC | `habilitada` | Resolver recursivo | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-20: Secure Name/Address Resolution Service (Authoritative Source) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Respuesta inválida como error | `SERVFAIL` | Resolver recursivo | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-21: Secure Name/Address Resolution Service (Recursive or Caching Resolver) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Registro de consultas | `retención definida` | Resolver recursivo | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: Audit Record Generation | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Resolvers autorizados | `lista explícita` | los clientes consultan solo resolvers de una lista; el firewall bloquea el DNS hacia el resto | Se evaden los controles y la visibilidad. | Casos legítimos de resolver externo (servicios cloud) requieren excepción. | V01 |
| Validación DNSSEC | `habilitada` | validar la cadena DNSSEC de las zonas firmadas | Respuestas manipuladas se aceptan. | Zonas mal firmadas del exterior fallan; se vigila y se informa. | V02 |
| Respuesta inválida como error | `SERVFAIL` | una respuesta inválida se devuelve como error, no se entrega al cliente | El cliente recibe una respuesta manipulada. | Un fallo de firma legítimo causa indisponibilidad; se coordina con el dueño de la zona. | V03 |
| Registro de consultas | `retención definida` | registrar las consultas con retención y acceso acotados, para detectar anomalías | Exfiltración y comunicación de malware pasan inadvertidas. | El registro de consultas es un dato personal sensible; se limita el acceso. | V04 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Resolver recursivo | [Parámetros del componente](config.yaml) | [Resolvers autorizados](Validacion.md#v01)<br>[Validación DNSSEC](Validacion.md#v02)<br>[Respuesta inválida como error](Validacion.md#v03)<br>[Registro de consultas](Validacion.md#v04) |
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

- Resolver caído: redundancia; no se abren resolvers externos.
- Zona externa mal firmada: registrar y coordinar con su dueño; no desactivar la validación.
- Alerta de exfiltración: aislar el equipo y revisar.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Definir los resolvers autorizados.
2. Activar DNSSEC.
3. Bloquear el DNS directo.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-20: Secure Name/Address Resolution Service (Authoritative Source). Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-21: Secure Name/Address Resolution Service (Recursive or Caching Resolver). Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AU-12: Audit Record Generation. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
