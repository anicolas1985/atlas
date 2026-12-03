# Consumo seguro de APIs externas y defensa contra SSRF

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Cuando el servidor llama a una URL o a una API de terceros, controla a dónde va, qué recibe y con qué credenciales; no prescribe proveedor ni proxy.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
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
  c2_1["Rangos privados bloqueados"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/Validacion.md#v09" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Amenazas cubiertas (OWASP API Security 2023)"]
  direction TB
  gsp1[" "]:::sep
  g1_1["SSRF (API7)"]:::amen
  g1_2["Consumo inseguro de APIs (API10)"]:::amen
  g1_3["Pérdida de trazabilidad"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3
 end
 subgraph G2["Fundamentos"]
  direction TB
  gsp2[" "]:::sep
  g2_1["OWASP API Security 2023"]:::fund
  g2_2["RFC 1918 · rangos privados"]:::fund
  g2_3["NIST SP 800-53 · SC-7, SI-10"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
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
| 2 · Dirección segura | Rangos privados bloqueados | [Validacion.md#v03](Validacion.md#v03) |
|  | IP fijada | [Validacion.md#v05](Validacion.md#v05) |
| 3 · Salida controlada | Salida por proxy | [Validacion.md#v10](Validacion.md#v10) |
|  | Sin redirecciones | [Validacion.md#v04](Validacion.md#v04) |
|  | Credencial en almacén | [Validacion.md#v08](Validacion.md#v08) |
| 4 · Respuesta acotada | Timeout y tamaño máximo | [Validacion.md#v06](Validacion.md#v06) |
|  | Esquema esperado | [Validacion.md#v07](Validacion.md#v07) |
| 5 · Registro | Evento sin secretos | [Validacion.md#v09](Validacion.md#v09) |

**Amenazas cubiertas (OWASP API Security 2023):** [SSRF (API7)](Validacion.md#v03) · [Consumo inseguro de APIs (API10)](Validacion.md#v07) · [Pérdida de trazabilidad](Validacion.md#v09)

**Fundamentos:** [OWASP API Security 2023](README.md#estándares-y-fundamentos-técnicos) · [RFC 1918 · rangos privados](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 · SC-7, SI-10](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Arquitectura

El mismo recorrido por zonas de confianza. El destino indicado por el usuario y el tercero son no confiables; el control ocurre antes y después de salir.

<!-- atlas:arquitectura -->
**1. Antes de salir: validar el destino**

El usuario indica un destino (F01). El validador comprueba esquema, host y dirección resuelta y fija la IP (F02) antes de que el servidor salga.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph USR["Usuarios<br/>&nbsp;"]
  U(["👤 Usuario<br/>indica el destino"])
 end
 subgraph APP["Zona de aplicación<br/>&nbsp;"]
  A["⚙️ Servicio de aplicación"]
  V{{"🧭 Validador de destinos<br/>esquema, host, IP"}}
 end
 U -->|"F01 · URL de destino 🔒"| A
 A -->|"F02 · validar destino"| V
 style USR fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style APP fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Usuario → Servicio de aplicación | HTTPS · REST | url indicada por el usuario | 🔒 dato no confiable | Tratar la URL como entrada hostil; nunca llamarla sin validar. |
| F02 | Servicio de aplicación → Validador de destinos | Llamada interna | url, host, direcciones resueltas | ✅ integridad crítica | Esquema permitido, host en lista y dirección fuera de rangos privados; fijar la IP. |

**2. Al volver: acotar y validar la respuesta**

La petición sale por el proxy con la credencial del almacén (F03, F04). La respuesta vuelve acotada en tamaño y tiempo (F05) y se valida contra el esquema esperado.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph APP["Zona de aplicación<br/>&nbsp;"]
  A["⚙️ Servicio de aplicación"]
 end
 subgraph EGR["Salida controlada<br/>&nbsp;"]
  E["🚧 Proxy de salida<br/>bloquea rangos privados"]
 end
 subgraph EXT["Terceros<br/>&nbsp;"]
  T["🌐 API externa"]
 end
 A -->|"F03 · petición saliente"| E
 E -->|"F04 · petición con credencial 🔒"| T
 T -->|"F05 · respuesta del tercero"| A
 style APP fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style EGR fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style EXT fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F03 | Servicio de aplicación → Proxy de salida | HTTPS hacia la IP fijada | método, ruta, cabeceras, IP fijada | 🔒 interno | Toda salida pasa por el proxy; no hay otra ruta a Internet. |
| F04 | Proxy de salida → API externa | HTTPS · API del tercero | petición y credencial del tercero | 🔒 credencial del tercero | Credencial desde el almacén de secretos; sin redirecciones. |
| F05 | API externa → Servicio de aplicación | HTTPS · JSON | respuesta del tercero | 🔒 dato no confiable | Acotar tiempo y tamaño y validar contra el esquema esperado. |

**3. Qué queda registrado**

Cada salida deja un evento con destino y decisión, sin credenciales ni cuerpo (F06).

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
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

_Zonas: 🟥 Zona no confiable · 🟩 Aplicación · 🟧 Borde · 🟦 Identidad · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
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
| F01 | T · Manipulación | URL manipulada hacia un destino interno | Validar la URL antes de usarla | Esquemas permitidos | [V02](Validacion.md#v02) | escrito, no ejecutado |
| F02 | E · Elevación de privilegios | SSRF hacia metadatos de la nube o la red interna | Lista de hosts y bloqueo de rangos privados | Hosts permitidos; Rangos bloqueados | [V03](Validacion.md#v03) | escrito, no ejecutado |
| F02 | S · Suplantación | DNS rebinding entre la validación y el uso | Fijar la IP resuelta | IP fijada | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F03 | E · Elevación de privilegios | Salida directa que evita el proxy | Salida solo vía proxy de salida | Salida por proxy | [V10](Validacion.md#v10) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | Credencial del tercero en el código o la telemetría | Almacén de secretos y exclusión en telemetría | Almacenamiento de credenciales | [V08](Validacion.md#v08) | guía manual, no ejecutado |
| F04 | E · Elevación de privilegios | Redirección hacia un destino interno | No seguir redirecciones | Redirecciones | [V04](Validacion.md#v04) | escrito, no ejecutado |
| F05 | D · Denegación de servicio | Respuesta enorme o lenta que agota recursos | Timeout y tamaño máximo | Timeout de salida; Tamaño máximo de respuesta | [V06](Validacion.md#v06) | escrito, no ejecutado |
| F05 | T · Manipulación | Datos manipulados aceptados sin validar | Validar contra el esquema esperado | Validación de la respuesta | [V07](Validacion.md#v07) | escrito, no ejecutado |
| F06 | R · Repudio | Salidas sin atribución | Evento con destino y decisión en cada salida | Datos excluidos de la telemetría | [V09](Validacion.md#v09) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Usuario → Servicio de aplicación | HTTPS · REST | url indicada por el usuario | 🔒 dato no confiable | Tratar la URL como entrada hostil; nunca llamarla sin validar. |
| F02 | Servicio de aplicación → Validador de destinos | Llamada interna | url, host, direcciones resueltas | ✅ integridad crítica | Esquema permitido, host en lista y dirección fuera de rangos privados; fijar la IP. |
| F03 | Servicio de aplicación → Proxy de salida | HTTPS hacia la IP fijada | método, ruta, cabeceras, IP fijada | 🔒 interno | Toda salida pasa por el proxy; no hay otra ruta a Internet. |
| F04 | Proxy de salida → API externa | HTTPS · API del tercero | petición y credencial del tercero | 🔒 credencial del tercero | Credencial desde el almacén de secretos; sin redirecciones. |
| F05 | API externa → Servicio de aplicación | HTTPS · JSON | respuesta del tercero | 🔒 dato no confiable | Acotar tiempo y tamaño y validar contra el esquema esperado. |
| F06 | Servicio de aplicación → Colector y SIEM | Canal de telemetría autenticado | timestamp (UTC), request_id, host de destino, estado, decisión, reason_code, policy_version | evento sin secretos | Nunca credenciales ni cuerpo de la respuesta; verificar cobertura. |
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
| Esquemas permitidos | `https` | Validador de destinos | [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xa7-server-side-request-forgery/) · API7:2023 Server Side Request Forgery; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Hosts permitidos | `lista explícita` | Validador de destinos | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V03 |
| Rangos bloqueados | `privados, loopback y metadatos` | Validador de destinos | [IETF RFC 1918](https://www.rfc-editor.org/rfc/rfc1918.html) · rangos de direcciones privadas (sin contrastar la sección) | sugerido | identificada, sin contrastar con la cláusula | V03 |
| IP fijada | `activa` | Validador de destinos | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Redirecciones | `no se siguen` | Proxy de salida | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V04 |
| Salida por proxy | `obligatoria` | Proxy de salida | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7 Boundary Protection (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Timeout de salida | `3000 ms` | Servicio de aplicación | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Tamaño máximo de respuesta | `1 MiB` | Servicio de aplicación | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Validación de la respuesta | `esquema estricto` | Servicio de aplicación | [OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0xaa-unsafe-consumption-of-apis/) · API10:2023 Unsafe Consumption of APIs; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Almacenamiento de credenciales | `almacén de secretos` | Almacén de secretos | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Datos excluidos de la telemetría | `credenciales y cuerpo de respuesta` | Telemetría y SIEM | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Esquemas permitidos | `https` | solo https; rechazar file, gopher, ftp y similares | Esquemas no web leen archivos locales o hablan con servicios internos. | Un tercero que solo ofrece http no se puede usar. | V02 |
| Hosts permitidos | `lista explícita` | lista de hosts con dueño y revisión; preferible a una lista de bloqueo | Una lista amplia o un dominio controlado por el atacante reabre el SSRF. | Cada tercero nuevo requiere una revisión. | V03 |
| Rangos bloqueados | `privados, loopback y metadatos` | bloquear los rangos privados, loopback y 169.254.0.0/16 (metadatos de la nube) | Se alcanzan servicios internos y credenciales de la nube. | Un servicio interno legítimo requiere una excepción explícita. | V03 |
| IP fijada | `activa` | usar la IP validada para la petición, no volver a resolver | DNS rebinding cambia el destino entre la validación y el uso. | Interfiere con CDN y destinos con muchas IP; se comprueba por petición. | V05 |
| Redirecciones | `no se siguen` | no seguir redirecciones, o revalidar cada destino | Una redirección lleva a un destino interno ya validado como externo. | Rompe integraciones que dependen de redirecciones. | V04 |
| Salida por proxy | `obligatoria` | toda salida pasa por un proxy; la red no permite salida directa | Una petición evita los controles y llega a cualquier destino. | El proxy es un punto único que hay que dimensionar. | V10 |
| Timeout de salida | `3000 ms` | corto; fijado por el tiempo esperado del tercero (criterio de ingeniería) | Un tercero lento retiene conexiones y agota la capacidad. | Un timeout muy corto corta respuestas legítimas. | V06 |
| Tamaño máximo de respuesta | `1 MiB` | límite acorde con el tamaño esperado (criterio de ingeniería) | Una respuesta enorme agota memoria o disco. | Un límite bajo rechaza respuestas legítimas grandes. | V06 |
| Validación de la respuesta | `esquema estricto` | validar contra el esquema esperado y rechazar campos desconocidos | Datos manipulados del tercero llegan a la lógica y a la base. | Un cambio del tercero rompe la integración hasta actualizar el esquema. | V07 |
| Almacenamiento de credenciales | `almacén de secretos` | credenciales de terceros en un almacén, con rotación; nunca en el código | Una credencial filtrada permite operar contra el tercero. | Dependencia del almacén para cada salida. | V08 |
| Datos excluidos de la telemetría | `credenciales y cuerpo de respuesta` | nunca registrar credenciales ni el cuerpo de la respuesta del tercero | El SIEM guarda credenciales y datos del tercero. | Menos contexto forense: se compensa con request_id y destino. | V09 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Validador de destinos | [Esquemas, hosts y rangos](config.yaml) | [Esquema no permitido](Validacion.md#v02)<br>[Metadatos y rangos privados](Validacion.md#v03)<br>[DNS rebinding](Validacion.md#v05) |
| Proxy de salida | [Salida solo vía proxy](config.yaml) | [Salida directa](Validacion.md#v10)<br>[Redirecciones](Validacion.md#v04) |
| Servicio de aplicación | [Timeout, tamaño y esquema de respuesta](config.yaml) | [Destino permitido](Validacion.md#v01)<br>[Respuesta excesiva](Validacion.md#v06)<br>[Respuesta inválida](Validacion.md#v07) |
| Almacén de secretos | [Credenciales de terceros](config.yaml) | [Credencial fuera del almacén](Validacion.md#v08) |
| Telemetría y SIEM | [Campos y exclusiones](config.yaml) | [Telemetría sin secretos](Validacion.md#v09) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado: pasa; se comprobó que falla si se relaja un valor. |
| [`pruebas/lab/test_casos.py`](pruebas/lab/test_casos.py) | Ejecuta los casos con peticiones de [`casos.json`](casos.json) contra un endpoint de laboratorio autorizado (variables `LAB_*`). | Escrito, **no ejecutado** contra ningún entorno. |
| [`pruebas/postman/`](pruebas/postman/coleccion.postman_collection.json) | Colección de Postman generada desde `casos.json`, con entorno de ejemplo de variables **vacías**. | Escrita, **no ejecutada** contra ningún entorno real. |

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
LAB_BASE_URL=... python3 -m pytest pruebas/lab -v   # solo laboratorio autorizado
```

## Operación y escenarios de fallo

- Tercero no disponible: el timeout corta la espera; responder 502 o 504 y evitar reintentos en cascada.
- Cambio legítimo del tercero (nuevo dominio): requiere actualizar la lista de hosts permitidos con revisión.
- Resolución DNS que cambia entre validación y uso: la IP fijada evita la ventana (DNS rebinding).
- Credencial del tercero rotada: se actualiza en el almacén sin redesplegar.

## Riesgo residual y límites

- **Cobertura de OWASP API Security 2023:** cubre API7 (SSRF) y API10 (consumo inseguro de APIs). No cubre autenticación de usuarios ni autorización por función.
- **Lista de hosts:** si incluye un dominio que el atacante controla (subdominio abandonado, redirección abierta), la defensa se debilita; mantenerla y revisarla.
- **Límite de la validación de destino:** una buena lista no protege si el servidor puede salir a cualquier lugar; la red debe restringir la salida también.
- **Supuestos:** el proxy de salida es el único camino a Internet y los rangos privados están bien enumerados.
- **Valores:** hipótesis de laboratorio; cláusulas de OWASP API y NIST SP 800-53 contrastadas, las demás referencias sin contrastar; ninguna prueba se ejecutó contra un entorno real.

## Adopción

1. Inventariar los puntos donde el servidor llama a una URL o a un tercero.
2. Definir una lista de hosts permitidos con dueño y revisión periódica.
3. Enrutar toda salida por un proxy que bloquee rangos privados y de metadatos.
4. Fijar timeouts, tamaño máximo de respuesta y esquema esperado.
5. Mover las credenciales de terceros a un almacén de secretos.
6. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [OWASP API Security 2023, API7](https://owasp.org/API-Security/editions/2023/en/0xa7-server-side-request-forgery/) y [API10](https://owasp.org/API-Security/editions/2023/en/0xaa-unsafe-consumption-of-apis/).
- OWASP Server-Side Request Forgery Prevention Cheat Sheet. Cláusula identificada, sin contrastar.
- [IETF RFC 1918](https://www.rfc-editor.org/rfc/rfc1918.html): rangos de direcciones privadas. Sin contrastar la cláusula.
- [IETF RFC 3986](https://www.rfc-editor.org/rfc/rfc3986.html): sintaxis de URI. Sin contrastar la cláusula.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-7 (protección de límites), SI-10 (validación de entradas). Controles contrastados con el catálogo OSCAL de NIST (Rev. 5.2.0).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
