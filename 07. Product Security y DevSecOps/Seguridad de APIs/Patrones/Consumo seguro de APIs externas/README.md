# Consumo seguro de APIs externas y defensa contra SSRF

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución contra entornos reales. Cuando el servidor llama a una URL o a una API de terceros, controla a dónde va, qué recibe y con qué credenciales; no prescribe proveedor ni proxy.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-31, el resolver y la credencial del almacén quedan como flujos propios; sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Peticiones salientes iniciadas por el servidor hacia destinos indicados por el usuario o por terceros, y consumo de sus respuestas |
| Fuera de alcance | Autenticación de los usuarios, autorización por función y llamadas servicio a servicio dentro de la organización |

## Aplicabilidad

**Úsalo cuando:** la API recibe una URL o un identificador de destino y hace la petición en nombre del usuario (importar desde URL, webhooks, vistas previas), o consume datos de terceros.

**No lo uses (o adáptalo) cuando:** el servidor solo llama a destinos fijos, internos y bajo control propio sin influencia del usuario (aun así conviene limitar la salida de red).

## El recorrido de una petición

<!-- atlas:diagrama -->
**El problema.** Una API permite «importar desde una URL». Un atacante entrega `http://169.254.169.254/latest/meta-data/` y el servidor, desde dentro de la red, devuelve las credenciales de la nube. O bien un tercero comprometido responde con datos manipulados que la API acepta sin validar. El servidor se convierte en un intermediario con acceso a lo que el atacante no alcanza.

**La idea.** El destino se valida antes de salir: esquema, host en lista permitida y dirección resuelta fuera de rangos privados, fijada para evitar cambios de DNS. La respuesta se acota en tiempo, tamaño y forma, y las credenciales del tercero viven en un almacén de secretos.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Esquema y host"]
  direction TB
  sp1[" "]:::sep
  c1_1["Solo https"]:::ctl
  c1_2["Host en lista permitida"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Dirección segura"]
  direction TB
  sp2[" "]:::sep
  c2_1["Rangos bloqueados tras resolver"]:::ctl
  c2_2["IP fijada"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Salida controlada"]
  direction TB
  sp3[" "]:::sep
  c3_1["Salida por proxy"]:::ctl
  c3_2["Sin redirecciones"]:::ctl
  c3_3["Credencial en almacén"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
 end
 subgraph S4["4 · Respuesta acotada"]
  direction TB
  sp4[" "]:::sep
  c4_1["Timeout y tamaño máximo"]:::ctl
  c4_2["Esquema esperado"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 subgraph S5["5 · Registro"]
  direction TB
  sp5[" "]:::sep
  c5_1["Evento sin secretos"]:::ctl
  c5_2["Campos del evento"]:::ctl
  sp5 ~~~ c5_1 ~~~ c5_2
 end
 S1 --> S2 --> S3 --> S4 --> S5
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S5 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/Validacion.md#v12" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Amenazas cubiertas (OWASP API Security 2023)"]
  direction TB
  gsp1[" "]:::sep
  g1_1["SSRF (API7)"]:::amen
  g1_2["Host permitido que resuelve a una dirección interna"]:::amen
  g1_3["Consumo inseguro de APIs (API10)"]:::amen
  g1_4["Pérdida de trazabilidad"]:::amen
  g1_5["Fuga por la telemetría"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5
 end
 subgraph G2["Fundamentos (OWASP y NIST contrastados con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["OWASP API Security 2023 · API7 y API10"]:::fund
  g2_2["OWASP · hoja de SSRF"]:::fund
  g2_3["RFC 1918 · rangos privados"]:::fund
  g2_4["NIST SP 800-53 · SC-7, SC-7(5), IA-5(7), AU-3"]:::fund
  g2_5["OWASP · hojas de secretos y de Logging"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Esquema y host** — _¿El destino usa un esquema y un host permitidos?_<br>Si falla: responde 400 y no sale ninguna petición.
- **2 · Dirección segura** — _¿La dirección resuelta es pública y queda fijada?_<br>Si falla: responde 400; cambios de DNS no la alteran.
- **3 · Salida controlada** — _¿La petición sale por el proxy, sin redirecciones y con credencial del almacén?_<br>Si falla: la salida falla cerrada.
- **4 · Respuesta acotada** — _¿La respuesta llega a tiempo, con tamaño y forma esperados?_<br>Si falla: responde 502 y no se procesa.
- **5 · Registro** — _¿La salida queda registrada sin secretos?_<br>Si falla: se pierde trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Esquema y host | Solo https | [Validacion.md#v02](Validacion.md#v02) |
|  | Host en lista permitida | [Validacion.md#v03](Validacion.md#v03) |
| 2 · Dirección segura | Rangos bloqueados tras resolver | [Validacion.md#v11](Validacion.md#v11) |
|  | IP fijada | [Validacion.md#v05](Validacion.md#v05) |
| 3 · Salida controlada | Salida por proxy | [Validacion.md#v10](Validacion.md#v10) |
|  | Sin redirecciones | [Validacion.md#v04](Validacion.md#v04) |
|  | Credencial en almacén | [Validacion.md#v08](Validacion.md#v08) |
| 4 · Respuesta acotada | Timeout y tamaño máximo | [Validacion.md#v06](Validacion.md#v06) |
|  | Esquema esperado | [Validacion.md#v07](Validacion.md#v07) |
| 5 · Registro | Evento sin secretos | [Validacion.md#v09](Validacion.md#v09) |
|  | Campos del evento | [Validacion.md#v12](Validacion.md#v12) |

**Amenazas cubiertas (OWASP API Security 2023):** [SSRF (API7)](Validacion.md#v03) · [Host permitido que resuelve a una dirección interna](Validacion.md#v11) · [Consumo inseguro de APIs (API10)](Validacion.md#v07) · [Pérdida de trazabilidad](Validacion.md#v12) · [Fuga por la telemetría](Validacion.md#v09)

**Fundamentos (OWASP y NIST contrastados con su texto):** [OWASP API Security 2023 · API7 y API10](README.md#estándares-y-fundamentos-técnicos) · [OWASP · hoja de SSRF](README.md#estándares-y-fundamentos-técnicos) · [RFC 1918 · rangos privados](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 · SC-7, SC-7(5), IA-5(7), AU-3](README.md#estándares-y-fundamentos-técnicos) · [OWASP · hojas de secretos y de Logging](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Arquitectura

El mismo recorrido por zonas de confianza. El destino indicado por el usuario y el tercero son no confiables; el control ocurre antes y después de salir.

<!-- atlas:arquitectura -->
**1. Antes de salir: validar el destino**

El usuario indica un destino (F01). El validador comprueba esquema y host (F02), el resolver obtiene la dirección y descarta rangos internos (F08) y el proxy recibe esa IP fijada (F09) antes de conectar.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph USR["Usuarios<br/>&nbsp;"]
  U(["👤 Usuario<br/>indica el destino"])
 end
 subgraph APP["Zona de aplicación<br/>&nbsp;"]
  A["⚙️ Servicio de aplicación"]
  V{{"🧭 Validador de destinos<br/>esquema, host, IP"}}
  DNS["🔎 Resolver DNS<br/>antes de conectar"]
 end
 subgraph EGR["Salida controlada<br/>&nbsp;"]
  E["🚧 Proxy de salida<br/>bloquea rangos privados"]
 end
 U -->|"F01 · URL de destino 🔒"| A
 A -->|"F02 · validar destino"| V
 V -->|"F08 · resolver el nombre"| DNS
 DNS -->|"F09 · dirección fijada"| E
 style USR fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style APP fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style EGR fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Usuario → Servicio de aplicación | HTTPS · REST | url indicada por el usuario | 🔒 dato no confiable | Tratar la URL como entrada hostil; nunca llamarla sin validar. |
| F02 | Servicio de aplicación → Validador de destinos | Llamada interna | url y host, sin conectar todavía | ✅ integridad crítica | Esquema permitido y host en la lista, con comparación exacta. La dirección se resuelve después. |
| F08 | Validador de destinos → Resolver DNS | Consulta DNS interna | nombre de host y direcciones resueltas | ✅ integridad crítica | Si alguna dirección cae en un rango bloqueado, no se conecta. |
| F09 | Resolver DNS → Proxy de salida | Dirección ya validada, para una sola conexión | IP validada y nombre original para Host, SNI y certificado | ✅ integridad crítica | El proxy conecta a esa IP y no vuelve a resolver. |

**2. Al volver: acotar y validar la respuesta**

El proxy lee la credencial en el almacén (F07) y sale hacia la API externa sin seguir redirecciones (F03, F04). La respuesta vuelve acotada en tamaño y tiempo, y se valida antes de aceptarla (F05).

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph APP["Zona de aplicación<br/>&nbsp;"]
  A["⚙️ Servicio de aplicación"]
 end
 subgraph EGR["Salida controlada<br/>&nbsp;"]
  E["🚧 Proxy de salida<br/>bloquea rangos privados"]
 end
 subgraph SEC["Gestión de secretos<br/>&nbsp;"]
  SM[("🗝️ Almacén de secretos")]
 end
 subgraph EXT["Terceros<br/>&nbsp;"]
  T["🌐 API externa"]
 end
 A -->|"F03 · petición saliente"| E
 E -->|"F04 · petición con credencial 🔒"| T
 T -->|"F05 · respuesta del tercero"| A
 SM -->|"F07 · credencial del tercero 🔒"| E
 style APP fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style EGR fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style SEC fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style EXT fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F03 | Servicio de aplicación → Proxy de salida | HTTPS hacia la IP fijada | método, ruta, cabeceras, IP fijada | 🔒 interno | Toda salida pasa por el proxy; no hay otra ruta a Internet. |
| F04 | Proxy de salida → API externa | HTTPS · API del tercero | petición y credencial del tercero | 🔒 credencial del tercero | Sin redirecciones. La credencial llega del almacén por F07 y la dirección, fijada, por F09. |
| F05 | API externa → Servicio de aplicación | HTTPS · JSON | respuesta del tercero | 🔒 dato no confiable | Acotar tiempo y tamaño y validar contra el esquema esperado. |
| F07 | Almacén de secretos → Proxy de salida | Lectura de secreto por el proxy, con identidad de la carga | credencial del tercero, nunca el cuerpo de la respuesta | 🔒 credencial del tercero | Solo el proxy de salida lee la credencial. No vive en el código ni en la configuración. |

**3. Qué queda registrado**

Cada salida deja un evento con destino y decisión, sin credenciales ni cuerpo (F06).

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph APP["Zona de aplicación<br/>&nbsp;"]
  A["⚙️ Servicio de aplicación"]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("📈 Colector y SIEM")]
 end
 A -.->|"F06 · evento sin payload"| L
 style APP fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Servicio de aplicación → Colector y SIEM | Canal de telemetría autenticado | timestamp (UTC), request_id, host de destino, estado, decisión, reason_code, policy_version | evento sin secretos | Nunca credenciales ni cuerpo de la respuesta; verificar cobertura. |

_Zonas: 🟥 Zona no confiable · 🟩 Aplicación · 🟧 Borde · 🟦 Identidad · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F09 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

```mermaid
sequenceDiagram
 participant U as Usuario
 participant A as Servicio de aplicación
 participant V as Validador de destinos
 participant E as Proxy de salida
 participant T as API externa
 participant L as SIEM
 U->>A: F01 petición con URL de destino
 A->>V: F02 validar esquema, host y dirección
 alt Destino no permitido
 V-->>A: rechazado
 A-->>U: 400
 else Permitido
 V-->>A: IP fijada
 A->>E: F03 petición saliente a la IP fijada
 E->>T: F04 petición con credencial del almacén
 T-->>E: respuesta
 E->>A: F05 respuesta acotada
 A->>A: Validar contra el esquema esperado
 alt Respuesta inválida o excesiva
 A-->>U: 502
 else Válida
 A-->>U: 200
 end
 end
 A->>L: F06 destino, decisión, motivo
```

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | URL manipulada hacia un destino interno | Validar el esquema de la URL antes de usarla | Esquemas permitidos | [V02](Validacion.md#v02) | escrito, no ejecutado |
| F02 | E · Elevación de privilegios | SSRF hacia un host no previsto, incluido el de metadatos de la nube | Lista de hosts con comparación exacta | Hosts permitidos | [V03](Validacion.md#v03) | escrito, no ejecutado |
| F03 | E · Elevación de privilegios | Salida directa que evita el proxy | Salida solo vía proxy de salida | Salida por proxy | [V10](Validacion.md#v10) | guía manual, no ejecutado |
| F04 | E · Elevación de privilegios | Redirección hacia un destino interno | No seguir redirecciones | Redirecciones | [V04](Validacion.md#v04) | escrito, no ejecutado |
| F05 | D · Denegación de servicio | Respuesta enorme o lenta que agota recursos | Timeout y tamaño máximo | Timeout de salida; Tamaño máximo de respuesta | [V06](Validacion.md#v06) | escrito, no ejecutado |
| F05 | T · Manipulación | Datos manipulados aceptados sin validar | Validar contra el esquema esperado | Validación de la respuesta | [V07](Validacion.md#v07) | escrito, no ejecutado |
| F06 | R · Repudio | Salidas sin atribución | Evento con destino, decisión y motivo en cada salida | Campos del evento de salida | [V12](Validacion.md#v12) | guía manual, no ejecutado |
| F06 | I · Divulgación de información | El evento guarda credenciales o el cuerpo de la respuesta del tercero | Excluir credenciales y cuerpo de la telemetría | Datos excluidos de la telemetría | [V09](Validacion.md#v09) | guía manual, no ejecutado |
| F07 | I · Divulgación de información | Credencial del tercero en el código o la configuración (T-API-008) | Almacén de secretos, leído por el proxy | Almacenamiento de credenciales | [V08](Validacion.md#v08) | guía manual, no ejecutado |
| F08 | E · Elevación de privilegios | Un host permitido resuelve a una dirección interna o de metadatos (T-API-007) | Bloquear rangos privados, loopback, enlace local y sus equivalentes IPv6 | Rangos bloqueados | [V11](Validacion.md#v11) | guía manual, no ejecutado |
| F09 | S · Suplantación | Una segunda resolución, entre la validación y el uso, apunta a una dirección interna (T-API-007) | Conectar solo a la IP ya validada | IP fijada | [V05](Validacion.md#v05) | guía manual, no ejecutado |
<!-- /atlas:stride -->

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) por flujo.** F01 (usuario a servicio), F03 (servicio a proxy de salida), F04 (proxy a tercero), F05 (tercero a servicio) y F06 (servicio a telemetría) cruzan límites de zona. F02 (servicio a validador de destinos) tiene ambos extremos en la zona «Zona de aplicación» y no cruza límite; se analiza como excepción declarada del patrón: es el punto de control que decide si F03 y F04 cruzan hacia un destino no confiable, y lleva una URL no confiable y las direcciones resueltas. Ningún flujo queda sin análisis STRIDE.

**Por qué F02 y F06 tienen dos o tres filas.** Las filas de F02 usan parámetros y casos distintos: la lista de hosts (V03, un host que no está en la lista, aunque resuelva a una dirección pública), los rangos bloqueados (V11, un host de la lista cuyo DNS apunta a una dirección interna) y la IP fijada (V05, una segunda resolución distinta). Las dos de F06 separan atribución (V12, campos del evento) de fuga (V09, qué no se registra).

**Flujo no modelado.** El nodo «Almacén de secretos» no tiene ningún flujo en `arquitectura.json`: cómo obtiene el servicio la credencial del tercero no se analiza con STRIDE. Riesgo residual declarado (ver «Riesgo residual y límites»); el parámetro «Almacenamiento de credenciales» y V08 cubren dónde vive la credencial, no cómo se entrega.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Usuario → Servicio de aplicación | HTTPS · REST | url indicada por el usuario | 🔒 dato no confiable | Tratar la URL como entrada hostil; nunca llamarla sin validar. |
| F02 | Servicio de aplicación → Validador de destinos | Llamada interna | url y host, sin conectar todavía | ✅ integridad crítica | Esquema permitido y host en la lista, con comparación exacta. La dirección se resuelve después. |
| F03 | Servicio de aplicación → Proxy de salida | HTTPS hacia la IP fijada | método, ruta, cabeceras, IP fijada | 🔒 interno | Toda salida pasa por el proxy; no hay otra ruta a Internet. |
| F04 | Proxy de salida → API externa | HTTPS · API del tercero | petición y credencial del tercero | 🔒 credencial del tercero | Sin redirecciones. La credencial llega del almacén por F07 y la dirección, fijada, por F09. |
| F05 | API externa → Servicio de aplicación | HTTPS · JSON | respuesta del tercero | 🔒 dato no confiable | Acotar tiempo y tamaño y validar contra el esquema esperado. |
| F06 | Servicio de aplicación → Colector y SIEM | Canal de telemetría autenticado | timestamp (UTC), request_id, host de destino, estado, decisión, reason_code, policy_version | evento sin secretos | Nunca credenciales ni cuerpo de la respuesta; verificar cobertura. |
| F07 | Almacén de secretos → Proxy de salida | Lectura de secreto por el proxy, con identidad de la carga | credencial del tercero, nunca el cuerpo de la respuesta | 🔒 credencial del tercero | Solo el proxy de salida lee la credencial. No vive en el código ni en la configuración. |
| F08 | Validador de destinos → Resolver DNS | Consulta DNS interna | nombre de host y direcciones resueltas | ✅ integridad crítica | Si alguna dirección cae en un rango bloqueado, no se conecta. |
| F09 | Resolver DNS → Proxy de salida | Dirección ya validada, para una sola conexión | IP validada y nombre original para Host, SNI y certificado | ✅ integridad crítica | El proxy conecta a esa IP y no vuelve a resolver. |
<!-- /atlas:interfaces -->

Ejemplo sintético de petición que intenta SSRF (los valores son ficticios):

```http
POST /v1/importar HTTP/1.1
Host: api.example.invalid
Content-Type: application/json
Authorization: Bearer <token-redacted>

{"url": "http://169.254.169.254/latest/meta-data/"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Esquemas permitidos | `https` | Validador de destinos | [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa7-server-side-request-forgery/) · API7:2023 Server Side Request Forgery, «How To Prevent»: «Whenever possible, use allow lists of: … URL schemes and ports». La lista de esquemas es de esta cláusula; que solo se admita https sale de API10, «Ensure all API interactions happen over a secure communication channel (TLS)» (contrastada con el texto fuente de OWASP, leído el 2026-12-22); [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xaa-unsafe-consumption-of-apis/) · API10:2023 Unsafe Consumption of APIs: «Ensure all API interactions happen over a secure communication channel (TLS)» y la API es vulnerable si «Interacts with other APIs over an unencrypted channel» (contrastada con el texto fuente de OWASP, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Hosts permitidos | `lista explícita` | Validador de destinos | [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa7-server-side-request-forgery/) · API7:2023 Server Side Request Forgery, «How To Prevent»: «Whenever possible, use allow lists of: Remote origins users are expected to download resources from»; la cláusula pide lista de orígenes, no dice quién la mantiene ni cada cuánto se revisa (contrastada con el texto fuente de OWASP, leído el 2026-12-22); [OWASP Cheat Sheet Series, SSRF Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html) · Caso 1 (la aplicación solo envía a aplicaciones identificadas y de confianza): construir una lista con los dominios de cada aplicación, normalizar a minúsculas ASCII y comparar por igualdad exacta, sin coincidencia por subcadena ni sufijo; «Domain allowlisting alone does not prevent DNS rebinding» (contrastada con el texto fuente de OWASP, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Rangos bloqueados | `privados, loopback, enlace local y metadatos` | Validador de destinos | [OWASP Cheat Sheet Series, SSRF Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html) · «Deny-list (Last Resort)»: «Deny-lists are bypass-prone. Prefer allow-lists. When unavoidable, block these minimum ranges», con 127.0.0.0/8, 0.0.0.0/8, ::1/128, 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16, 169.254.0.0/16, fc00::/7, fe80::/10, 224.0.0.0/4, ff00::/8, ::ffff:0:0/96 y 64:ff9b::/96 entre otros; hay que normalizar las direcciones IPv4 mapeadas antes de comparar (contrastada con el texto fuente de OWASP, leído el 2026-12-22); [IETF RFC 1918](https://www.rfc-editor.org/rfc/rfc1918.html) · Sección 3: IANA reservó los bloques 10.0.0.0/8, 172.16.0.0/12 y 192.168.0.0/16 como espacio de direcciones privado. Solo respalda esos tres rangos (contrastada con el texto del RFC, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
| IP fijada | `activa` | Validador de destinos | [OWASP Cheat Sheet Series, SSRF Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html) · Caso 1: «Validate the resolved destination IP addresses against the application's permitted networks, then ensure the HTTP client connects only to validated addresses. A second, unchecked DNS lookup between validation and connection can bypass these checks»; y propone un cliente que conecta a la IP validada conservando el nombre original en Host, SNI y verificación del certificado (contrastada con el texto fuente de OWASP, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Redirecciones | `no se siguen` | Proxy de salida | [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa7-server-side-request-forgery/) · API7:2023 Server Side Request Forgery, «How To Prevent»: «Disable HTTP redirections» (contrastada con el texto fuente de OWASP, leído el 2026-12-22); [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xaa-unsafe-consumption-of-apis/) · API10:2023 Unsafe Consumption of APIs: «Maintain an allowlist of well-known locations integrated APIs may redirect yours to: do not blindly follow redirects»; la API es vulnerable si «Blindly follows redirections». API10 admite redirecciones a ubicaciones de una lista; el valor del patrón (no seguir ninguna) es el de API7 y más estricto (contrastada con el texto fuente de OWASP, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Salida por proxy | `obligatoria` | Proxy de salida | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7 Boundary Protection: pide supervisar y controlar las comunicaciones en las interfaces externas gestionadas del sistema y conectarse a redes externas solo a través de interfaces gestionadas. SC-7(5) pide denegar por defecto y permitir por excepción el tráfico, entrante y saliente. Ninguno habla de proxies de salida: es una forma de interfaz gestionada elegida por el patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa7-server-side-request-forgery/) · API7:2023 Server Side Request Forgery, «How To Prevent»: «Isolate the resource fetching mechanism in your network: usually these features are aimed to retrieve remote resources and not internal ones» (contrastada con el texto fuente de OWASP, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Timeout de salida | `3000 ms` | Servicio de aplicación | [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xaa-unsafe-consumption-of-apis/) · API10:2023 Unsafe Consumption of APIs: la API es vulnerable si «Does not implement timeouts for interactions with third-party services». OWASP no da ningún valor (contrastada con el texto fuente de OWASP, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Tamaño máximo de respuesta | `1 MiB` | Servicio de aplicación | [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xaa-unsafe-consumption-of-apis/) · API10:2023 Unsafe Consumption of APIs: la API es vulnerable si «Does not limit the number of resources available to process third-party services responses». La cláusula habla de recursos para procesar respuestas, no de bytes; OWASP no da ningún valor (contrastada con el texto fuente de OWASP, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Validación de la respuesta | `esquema estricto` | Servicio de aplicación | [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xaa-unsafe-consumption-of-apis/) · API10:2023 Unsafe Consumption of APIs: «Always validate and properly sanitize data received from integrated APIs before using it», y la API es vulnerable si «Does not properly validate and sanitize data gathered from other APIs prior to processing it or passing it to downstream components» (contrastada con el texto fuente de OWASP, leído el 2026-12-22); [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa7-server-side-request-forgery/) · API7:2023 Server Side Request Forgery, «How To Prevent»: «Do not send raw responses to clients» y «Validate and sanitize all client-supplied input data»; la segunda se refiere a lo que envía el cliente (contrastada con el texto fuente de OWASP, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Almacenamiento de credenciales | `almacén de secretos` | Almacén de secretos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5(7) No Embedded Unencrypted Static Authenticators: pide asegurar que los autenticadores estáticos sin cifrar no estén embebidos en aplicaciones ni en otras formas de almacenamiento estático (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Cheat Sheet Series, Secrets Management](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · Introducción y 2.2 «Centralize and Standardize»: la introducción describe que muchas organizaciones tienen los secretos incrustados en el código fuente y en archivos de configuración, y que crece la necesidad de centralizar el almacenamiento, el suministro, la auditoría, la rotación y la gestión de secretos; 2.2 dice que centralizar el almacenamiento reduce la dispersión de secretos y permite aplicar de forma uniforme las políticas de ciclo de vida, acceso y auditoría. La parte de no incrustarlos la cubre IA-5(7), no esta hoja. 2.4 pide automatizar el suministro y la rotación. La hoja no fija ningún plazo de rotación (contrastada con el texto fuente de OWASP, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Datos excluidos de la telemetría | `credenciales y cuerpo de respuesta` | Telemetría y SIEM | [OWASP Cheat Sheet Series, Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · «Data to exclude»: «The following should usually not be recorded directly in the logs, but instead should be removed, masked, sanitized, hashed, or encrypted», con access tokens, authentication passwords y encryption keys and other primary secrets entre los datos listados. La hoja no nombra el cuerpo de la respuesta de un tercero, dice «usually» y el patrón lo exige siempre (contrastada con el texto fuente de OWASP, leído el 2026-12-22) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Campos del evento de salida | `marca de tiempo, request_id, host de destino, estado, decisión, motivo y versión de política` | Telemetría y SIEM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3 Content of Audit Records: el registro debe establecer qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de sujetos u objetos asociados. Los campos del patrón cubren cuándo, destino, resultado y motivo; request_id y versión de política son criterio del patrón y AU-3 no los nombra (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
<!-- /atlas:parametros -->

### Parámetros sin fundamento normativo

La mayoría de los valores concretos son criterio del patrón; esto es lo que respaldan las fuentes leídas y lo que falta.

| Parámetro | Valor | Qué se buscó y qué falta |
|---|---|---|
| Esquemas permitidos | `https` | API7 pide listas de esquemas y puertos permitidos; API10 pide TLS. Ninguna habla de puertos concretos: los puertos permitidos no están en `config.yaml` y quedan sin fijar |
| Hosts permitidos | `lista explícita` | API7 y la hoja de SSRF piden la lista y la comparación exacta. No dicen quién es dueño de la lista ni cada cuánto se revisa; el patrón no lo fija |
| Rangos bloqueados | privados, loopback, enlace local y metadatos | La hoja de SSRF da la lista mínima (también IPv6) y dice que las listas de bloqueo son un último recurso; RFC 1918 solo respalda tres rangos. El resto de la lista, en `config.yaml`, es el de la hoja |
| IP fijada | `activa` | La hoja de SSRF lo pide. No define cómo reintentos y conexiones de respaldo aplican la política (la hoja dice que sí) |
| Redirecciones | `no se siguen` | API7 dice desactivarlas; API10 admite una lista de ubicaciones. El valor del patrón es el más estricto y la excepción por lista no está parametrizada |
| Salida por proxy | `obligatoria` | SC-7 y SC-7(5) piden interfaces gestionadas y denegar por defecto; no mencionan proxies. «Proxy» es criterio del patrón |
| Timeout de salida | `3000 ms` | API10 dice que no tener timeouts hace vulnerable a la API. Ninguna fuente da un valor: 3000 ms es hipótesis de laboratorio |
| Tamaño máximo de respuesta | `1 MiB` | API10 habla de limitar los recursos para procesar respuestas. Ninguna fuente da un valor: 1 MiB es hipótesis de laboratorio |
| Validación de la respuesta | `esquema estricto` | API10 pide validar y sanear los datos recibidos. «Esquema estricto» y rechazar campos desconocidos es criterio del patrón; la validación de SI-10 no se citó |
| Almacenamiento de credenciales | `almacén de secretos` | IA-5(7) y la hoja de gestión de secretos respaldan no embeber credenciales y centralizarlas. `rotation_days: 90` en `config.yaml` no tiene parámetro, caso ni cita: la hoja pide rotación automática sin plazo. Hipótesis de laboratorio, sin prueba |
| Datos excluidos de la telemetría | `credenciales y cuerpo de respuesta` | La hoja de Logging dice «usually»; no nombra el cuerpo de la respuesta de un tercero |
| Campos del evento de salida | siete campos | AU-3 pide tipo, cuándo, dónde, fuente, resultado e identidad; `request_id` y la versión de política no están en AU-3 |

Ningún parámetro queda como hipótesis pura: cada uno tiene una cláusula leída que respalda la práctica, con la cobertura parcial dicha en la cita. Los valores numéricos (3000 ms, 1 MiB, 90 días) son siempre hipótesis de laboratorio.

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Esquemas permitidos | `https` | solo https; rechazar file, gopher, ftp y similares | El servidor lee archivos locales o habla otros protocolos con el destino, o envía datos sin cifrar. | Un tercero que solo ofrece http no se puede integrar; se resuelve con el proveedor, no relajando el valor. | V02 |
| Hosts permitidos | `lista explícita` | lista de hosts con dueño y revisión, comparación exacta; preferible a una lista de bloqueo | Un host fuera de lo previsto, incluido uno público, recibe peticiones del servidor. | Cada integración nueva exige un cambio revisado de la lista. | V03 |
| Rangos bloqueados | `privados, loopback, enlace local y metadatos` | bloquear la lista mínima de la hoja de SSRF, tanto en IPv4 como en IPv6, sobre las direcciones a las que resuelve el host | Un host permitido cuyo DNS apunta a una dirección interna da acceso a la red interna o a los metadatos de la nube. | Una integración legítima con un servicio en una dirección privada queda bloqueada y exige una excepción explícita y revisada. | V11 |
| IP fijada | `activa` | conectar solo a la IP validada, conservando el nombre original para Host, SNI y certificado | Una segunda resolución devuelve una dirección interna y el servidor conecta a ella. | Conservar el nombre original en TLS exige un cliente que lo permita. | V05 |
| Redirecciones | `no se siguen` | no seguir redirecciones; si una integración las necesita, solo hacia una lista de ubicaciones y revalidando el destino completo | Un tercero comprometido redirige la petición, con sus datos, a un destino interno o del atacante. | Un tercero que redirige legítimamente (cambio de dominio) falla hasta actualizar la integración. | V04 |
| Salida por proxy | `obligatoria` | toda salida pasa por un proxy; la red deniega por defecto la salida directa | Un fallo del validador deja salir al servidor directamente a la red interna o a Internet. | Un proxy único es punto de falla y cuello de botella; se compensa con disponibilidad propia. | V10 |
| Timeout de salida | `3000 ms` | corto; fijado por el tiempo esperado del tercero (criterio de ingeniería) | Un tercero lento retiene conexiones y agota los recursos del servidor. | Un tiempo demasiado corto rechaza respuestas legítimas de un tercero lento. | V06 |
| Tamaño máximo de respuesta | `1 MiB` | límite acorde con el tamaño esperado (criterio de ingeniería) | Una respuesta enorme agota la memoria o el disco del servidor. | Un límite bajo rechaza respuestas legítimas grandes. | V06 |
| Validación de la respuesta | `esquema estricto` | validar contra el esquema esperado y rechazar campos desconocidos | Datos manipulados por el tercero llegan a una base de datos o al usuario. | Un tercero que agrega campos legítimos rompe la integración hasta actualizar el esquema. | V07 |
| Almacenamiento de credenciales | `almacén de secretos` | credenciales de terceros en un almacén, con rotación; nunca en el código | Una credencial del tercero queda en el repositorio o en la configuración y se filtra. | El almacén pasa a ser dependencia crítica de cada llamada; se compensa con alta disponibilidad (la hoja también lo advierte). | V08 |
| Datos excluidos de la telemetría | `credenciales y cuerpo de respuesta` | nunca registrar credenciales ni el cuerpo de la respuesta del tercero | La telemetría guarda secretos o contenido del tercero y se convierte en otra fuente de fuga. | Menos detalle para investigar; se compensa con identificadores y referencias. | V09 |
| Campos del evento de salida | `marca de tiempo, request_id, host de destino, estado, decisión, motivo y versión de política` | cada salida, permitida o denegada, deja un evento con los siete campos | No se puede atribuir ni reconstruir una salida a un destino. | Más volumen de telemetría; se acota con retención. | V12 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Validador de destinos | [Esquemas, hosts y rangos](config.yaml) | [Esquema no permitido](Validacion.md#v02)<br>[Host fuera de la lista](Validacion.md#v03)<br>[DNS rebinding](Validacion.md#v05)<br>[Dirección resuelta en rango bloqueado](Validacion.md#v11) |
| Proxy de salida | [Salida solo vía proxy](config.yaml) | [Redirección hacia destino interno](Validacion.md#v04)<br>[Salida directa](Validacion.md#v10) |
| Servicio de aplicación | [Timeout, tamaño y esquema de respuesta](config.yaml) | [Destino permitido](Validacion.md#v01)<br>[Respuesta excesiva o lenta](Validacion.md#v06)<br>[Respuesta inválida](Validacion.md#v07) |
| Almacén de secretos | [Credenciales de terceros](config.yaml) | [Credencial fuera del almacén](Validacion.md#v08) |
| Telemetría y SIEM | [Campos y exclusiones](config.yaml) | [Telemetría sin secretos](Validacion.md#v09)<br>[Evento de salida completo](Validacion.md#v12) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado sin conexión el 2026-12-22: 31 verificaciones pasan. En copias con un valor relajado cada vez (`allowed_schemes`, `allowed_hosts`, `blocked_ranges`, `pin_resolved_ip`, `follow_redirects`, `egress_via_proxy`, `timeout_ms`, `max_response_bytes`, `validate_schema`, `reject_unknown_fields`, `credentials.storage`, `credentials.rotation_days`, `telemetry.exclude` y `telemetry.fields` con `response_body` agregado o sin los campos mínimos), una regla falla por cada modificación, quince en total. |
| [`pruebas/test_importador_simulado.py`](pruebas/test_importador_simulado.py) | Escrito a mano, no generado. Levanta un importador simulado en 127.0.0.1 que lee `config.yaml`, con DNS y terceros simulados en memoria (no hace ninguna petición saliente real), y comprueba por HTTP el criterio de V01 a V07, V09, V11 y V12; cada prueba, salvo V01 y la de 401, exige que una variante defectuosa del importador (sin esquema, sin lista de hosts, que sigue redirecciones, sin IP fijada, sin tope de tamaño, sin timeout, sin validar la respuesta, con secretos en la telemetría, sin bloqueo de rangos o con eventos incompletos) incumpla el criterio. | Ejecutado sin conexión el 2026-12-22: 12 pruebas pasan (conforme cumple y cada defectuoso incumple). No prueba ninguna aplicación real. |
| [`pruebas/lab/test_casos.py`](pruebas/lab/test_casos.py) | Ejecuta los casos con peticiones de [`casos.json`](casos.json) (V01 a V04, V06 y V07) contra un endpoint de laboratorio autorizado (variables `LAB_*`). Sin variables, se omiten. | Escrito, **no ejecutado** contra ningún entorno real. |
| [`pruebas/postman/`](pruebas/postman/coleccion.postman_collection.json) | Colección de Postman generada desde `casos.json`, con entorno de ejemplo de variables **vacías**. | Escrita, **no ejecutada** contra ningún entorno real. |

Casos sin prueba escrita: V08 (escanear repositorio y configuración), V10 (la red bloquea la salida directa) y, contra un entorno real, V05, V09, V11 y V12, que necesitan un DNS controlado y acceso a la telemetría. No se ejecutó nada contra un entorno real.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_importador_simulado.py -v   # offline, importador simulado en 127.0.0.1
LAB_BASE_URL=... python3 -m pytest pruebas/lab -v   # solo laboratorio autorizado
```

## Operación y escenarios de fallo

- Tercero no disponible: el timeout corta la espera; responder 502 o 504 y evitar reintentos en cascada.
- Cambio legítimo del tercero (nuevo dominio): requiere actualizar la lista de hosts permitidos con revisión.
- Resolución DNS que cambia entre validación y uso: la IP fijada evita la ventana (DNS rebinding).
- Credencial del tercero rotada: se actualiza en el almacén sin redesplegar.
- Host de la lista que empieza a resolver a una dirección bloqueada: la validación rechaza y el evento queda registrado; se revisa con el dueño del host.

## Riesgo residual y límites

- **Cobertura de OWASP API Security 2023:** cubre API7 (SSRF) y API10 (consumo inseguro de APIs). No cubre autenticación de usuarios ni autorización por función.
- **Lista de hosts:** si incluye un dominio que el atacante controla (subdominio abandonado, redirección abierta), la defensa se debilita; mantenerla y revisarla. La hoja de SSRF pide además comparar por igualdad exacta y vigilar que los dominios de la lista no resuelvan a direcciones especiales; el patrón no lo vigila de forma continua.
- **Límite de la validación de destino:** una buena lista no protege si el servidor puede salir a cualquier lugar; la red debe restringir la salida también (SC-7(5)).
- **Puertos y analizador de URL:** API7 pide listas de esquemas y puertos y un analizador de URL probado; el patrón no parametriza puertos ni elige analizador.
- **Redirecciones legítimas:** API10 admite una lista de ubicaciones a las que un tercero puede redirigir; el patrón no las sigue nunca. No hay forma parametrizada de admitir una excepción.
- **Rotación:** `credentials.rotation_days: 90` es hipótesis de laboratorio sin fuente ni caso.
- **Entrega de la credencial:** el proxy la lee del almacén (F07). No hay un segundo camino modelado desde el servicio de aplicación.
- **Respuesta al usuario:** API7 pide no devolver respuestas crudas al cliente; el patrón no modela el flujo de vuelta al usuario.
- **Dependencia de dominio:** la evaluación del tercero (postura de seguridad del proveedor, contrato) es del dominio 03 «Seguridad de Terceros»; este patrón no la cubre y no se editó ese dominio.
- **Supuestos:** el proxy de salida es el único camino a Internet y los rangos privados están bien enumerados.
- **`contrato.json`:** este patrón no tiene `Baseline.md` ni `contrato.json`.
- **Valores:** hipótesis de laboratorio; las cláusulas de OWASP (API7, API10 y las hojas de SSRF, secretos y Logging), NIST SP 800-53 (OSCAL 5.2.0) y RFC 1918 se contrastaron con su texto el 2026-12-22. La fuente OWASP Cheat Sheet Series está sujeta a la decisión abierta [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md). Ninguna prueba se ejecutó contra un entorno real.

## Adopción

1. Inventariar los puntos donde el servidor llama a una URL o a un tercero.
2. Definir una lista de hosts permitidos con dueño y revisión periódica.
3. Enrutar toda salida por un proxy que bloquee rangos privados y de metadatos.
4. Fijar timeouts, tamaño máximo de respuesta y esquema esperado.
5. Mover las credenciales de terceros a un almacén de secretos.
6. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [OWASP API Security 2023, API7](https://owasp.org/API-Security/editions/2023/en/0xa7-server-side-request-forgery/) y [API10](https://owasp.org/API-Security/editions/2023/en/0xaa-unsafe-consumption-of-apis/): «How To Prevent» y «Is the API Vulnerable?», leídos el 2026-12-22.
- [OWASP Server-Side Request Forgery Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html): caso 1 (lista de permitidos, IP validada) y «Deny-list (Last Resort)». Leída el 2026-12-22. Uso sujeto a [ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md).
- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) y [Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): leídas el 2026-12-22. Mismo condicionante.
- [IETF RFC 1918](https://www.rfc-editor.org/rfc/rfc1918.html): sección 3, los tres bloques privados. Leída el 2026-12-22.
- [IETF RFC 3986](https://www.rfc-editor.org/rfc/rfc3986.html): sintaxis de URI. No leída y no respalda ningún parámetro.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-7, SC-7(5), IA-5(7) y AU-3. Texto y guía contrastados con el catálogo OSCAL 5.2.0. SC-7 no habla de proxies; AU-3 no nombra `request_id` ni la versión de política. SI-10 se leyó y no se usa como fundamento.
- [OSA SP-030 API Security](../../../../osa/patterns/sp-030.md): la tarjeta lista amenazas con sus controles NIST, sin cláusulas. Correspondencia: T-API-007 (SSRF mediante la entrada de la API; AC-04, SC-07, SI-03, SI-10) con «Esquemas permitidos» (V02), «Hosts permitidos» (V03), «Rangos bloqueados» (V11), «IP fijada» (V05) y «Salida por proxy» (V10, por SC-07); T-API-008 (compromiso de una API de terceros en la cadena de suministro; AC-20, CM-08, IA-09, SA-11, SI-04, SR-02, SR-03) con «Validación de la respuesta» (V07), en parte, y con la dependencia al dominio 03; T-API-009 (intermediario en el tráfico; IA-09, SC-08, SC-13, SC-23) con «Esquemas permitidos» (V02, https); T-API-012 (agotamiento de recursos; SC-05, SC-07, SI-10) con «Timeout de salida» y «Tamaño máximo de respuesta» (V06), en parte. OSA no trata las redirecciones, el almacén de secretos ni los campos del evento: «Redirecciones» (V04), «Almacenamiento de credenciales» (V08) y «Campos del evento de salida» (V12) no tienen respaldo en OSA. Correspondencias orientativas.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
