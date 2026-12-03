# Función por evento con permisos acotados

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Una función se activa por eventos de orígenes verificados, valida lo que recibe, es idempotente y usa permisos mínimos sobre sus recursos.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Origen del evento, validación de esquema, idempotencia, límites de tiempo y concurrencia, y permisos mínimos |
| Fuera de alcance | Seguridad del código de la función y de la plataforma |

## Aplicabilidad

**Úsalo cuando:** las funciones se activan por eventos de varios orígenes y usan un rol con permisos amplios.

**No lo uses (o adáptalo) cuando:** no se usa cómputo por evento.

## El recorrido de una petición

<!-- atlas:diagrama -->
**El problema.** Una función que procesa pedidos recibe un evento duplicado y cobra dos veces. Otra acepta eventos de cualquier fuente que pueda publicar en el bus, y un atacante con acceso a otra aplicación le envía órdenes falsas. Su rol, además, puede leer toda la base de datos.

**La idea.** El disparador comprueba el origen del evento; la función valida el esquema, deduplica por identificador y comprueba el permiso de la operación. Sus límites de tiempo y concurrencia acotan el daño, y su rol solo permite la acción sobre el recurso necesario.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Verificar el origen"]
  direction TB
  sp1[" "]:::sep
  c1_1["Origen del evento verificado"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · No repetir"]
  direction TB
  sp2[" "]:::sep
  c2_1["Idempotencia por identificador de evento"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Acotar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Límites de tiempo y concurrencia"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Permisos"]
  direction TB
  sp4[" "]:::sep
  c4_1["Rol mínimo de la función"]:::ctl
  c4_2["Datos excluidos del registro"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v05" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Eventos de un origen no autorizado"]:::amen
  g1_2["Eventos duplicados que repiten una operación"]:::amen
  g1_3["La función con permisos amplios accede a todo"]:::amen
  g1_4["Una ráfaga agota los recursos o genera costos"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SI-10"]:::fund
  g2_2["OWASP API Security Top 10 2023 · API4"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SC-5"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · IA-3"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · SC-8"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Verificar el origen** — _¿Quién emitió el evento?_<br>Si falla: eventos falsos.
- **2 · No repetir** — _¿Es un duplicado?_<br>Si falla: operaciones duplicadas.
- **3 · Acotar** — _¿Cuánto puede consumir?_<br>Si falla: agotamiento y costo.
- **4 · Permisos** — _¿Qué puede tocar?_<br>Si falla: poder excesivo.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Verificar el origen | Origen del evento verificado | [Validacion.md#v04](Validacion.md#v04) |
| 2 · No repetir | Idempotencia por identificador de evento | [Validacion.md#v01](Validacion.md#v01) |
| 3 · Acotar | Límites de tiempo y concurrencia | [Validacion.md#v02](Validacion.md#v02) |
| 4 · Permisos | Rol mínimo de la función | [Validacion.md#v03](Validacion.md#v03) |
|  | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Eventos de un origen no autorizado](Validacion.md#v01) · [Eventos duplicados que repiten una operación](Validacion.md#v01) · [La función con permisos amplios accede a todo](Validacion.md#v03) · [Una ráfaga agota los recursos o genera costos](Validacion.md#v02)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SI-10](README.md#estándares-y-fundamentos-técnicos) · [OWASP API Security Top 10 2023 · API4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-8](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Arquitectura

El mismo recorrido por zonas. Lo que llega del origen no es confiable hasta que el punto de decisión lo valida.

<!-- atlas:arquitectura -->
**1. El recorrido**

El productor emite el evento (F01) y la función actúa sobre el destino con permisos mínimos (F02).

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph ORI["Productor<br/>&nbsp;"]
  A["👤 Productor de eventos<br/>emite eventos"]
 end
 subgraph DEC["Función<br/>&nbsp;"]
  B["🛡️ Disparador y función<br/>origen, esquema, idempotencia"]
 end
 subgraph DST["Destino<br/>&nbsp;"]
  C[("⚙️ Servicio de destino<br/>autoriza el rol de la función")]
 end
 A -->|"F01 · evento"| B
 B -->|"F02 · llamada al destino 🔒"| C
 B -->|"F03 · resultado"| A
 style ORI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style DEC fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style DST fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Productor de eventos → Disparador y función | Evento JSON por un bus autenticado | event_id, source, type, resource_id | 🔒 interno | El disparador comprueba el origen; la función valida esquema, duplicados y permiso de la operación. |
| F02 | Disparador y función → Servicio de destino | API autenticada con la identidad de la función | event_id, resource_id, action | 🔒 confidencial | El destino autoriza el rol de la función solo para el recurso permitido y registra el resultado. |
| F03 | Disparador y función → Productor de eventos | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Qué queda registrado**

Cada decisión deja un evento correlacionado (F04), sin credenciales ni datos sensibles.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph DEC["Función<br/>&nbsp;"]
  B["🛡️ Disparador y función<br/>origen, esquema, idempotencia"]
 end
 subgraph OPS["Evidencia<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -.->|"F04 · decisión y correlación"| L
 style DEC fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F04 | Disparador y función → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

```mermaid
sequenceDiagram
 participant A as Productor de eventos
 participant B as Disparador y función
 participant C as Servicio de destino
 participant L as Registro protegido
 A->>B: F01 evento por un bus autenticado
 B->>B: Comprobar origen, validar esquema, duplicado y permiso
 alt Autorizado
 B->>C: F02 llamada con la identidad de la función
 C-->>B: Confirmación verificable
 B-->>A: F03 resultado
 else Rechazado
 B-->>A: F03 rechazo genérico
 end
 B->>L: F04 decisión y correlación
```

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | S · Suplantación | Eventos de un origen no autorizado | Validar el origen del evento | Idempotencia por identificador de evento | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | T · Manipulación | Eventos duplicados que repiten una operación | Idempotencia por identificador | Idempotencia por identificador de evento | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | La función con permisos amplios accede a todo | Rol mínimo por función | Rol mínimo de la función | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | Una ráfaga agota los recursos o genera costos | Tiempo y concurrencia limitados | Límites de tiempo y concurrencia | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Productor de eventos → Disparador y función | Evento JSON por un bus autenticado | event_id, source, type, resource_id | 🔒 interno | El disparador comprueba el origen; la función valida esquema, duplicados y permiso de la operación. |
| F02 | Disparador y función → Servicio de destino | API autenticada con la identidad de la función | event_id, resource_id, action | 🔒 confidencial | El destino autoriza el rol de la función solo para el recurso permitido y registra el resultado. |
| F03 | Disparador y función → Productor de eventos | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Disparador y función → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"event_id": "EV-01", "source": "pedidos", "type": "pedido-creado", "resource_id": "res-01", "action": "write"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Idempotencia por identificador de evento | `obligatoria` | Disparador y función | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-10: Information Input Validation | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Límites de tiempo y concurrencia | `5 s y 10 (laboratorio)` | Disparador y función | [OWASP API Security Top 10 2023](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/) · API4:2023 Unrestricted Resource Consumption; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-5: Denial-of-service Protection | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Rol mínimo de la función | `por función` | Servicio de destino | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: Least Privilege | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Origen del evento verificado | `lista de orígenes` | Disparador y función | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-3: Device Identification and Authentication; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-8: Transmission Confidentiality and Integrity | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Idempotencia por identificador de evento | `obligatoria` | cada evento tiene identificador y un duplicado no repite el efecto | Operaciones duplicadas (dobles cobros). | Guardar identificadores requiere almacenamiento y retención. | V01 |
| Límites de tiempo y concurrencia | `5 s y 10 (laboratorio)` | tiempo y concurrencia máximos definidos desde la carga esperada | Una ráfaga agota recursos o genera costos. | Límites bajos descartan trabajo legítimo. | V02 |
| Rol mínimo de la función | `por función` | cada función tiene su rol con permisos solo sobre sus recursos | Una función comprometida controla toda la cuenta. | Un rol por función añade mantenimiento. | V03 |
| Origen del evento verificado | `lista de orígenes` | solo se aceptan eventos de orígenes explícitos y autenticados | Un tercero activa la función con eventos falsos. | Una lista rígida retrasa la integración de nuevos orígenes. | V04 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Disparador y función | [Parámetros del componente](config.yaml) | [Idempotencia por identificador de evento](Validacion.md#v01)<br>[Límites de tiempo y concurrencia](Validacion.md#v02)<br>[Origen del evento verificado](Validacion.md#v04) |
| Servicio de destino | [Parámetros del componente](config.yaml) | [Rol mínimo de la función](Validacion.md#v03) |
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

- Evento con esquema inválido: cola de descarte y alerta; no se procesa a medias.
- Falla del destino: reintento con límite y sin duplicar el efecto.
- Rol comprometido: rotar y revisar los recursos afectados.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API4:2023 se citó para el consumo de recursos.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Definir orígenes permitidos.
2. Hacer las funciones idempotentes.
3. Reducir los roles por función.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-10: Information Input Validation. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [OWASP API Security Top 10 2023](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/): API4:2023 Unrestricted Resource Consumption. Contrastado con su texto.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-5: Denial-of-service Protection. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-6: Least Privilege. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IA-3: Device Identification and Authentication. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-8: Transmission Confidentiality and Integrity. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
