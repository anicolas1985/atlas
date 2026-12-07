# Despliegue controlado y retest

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Los parches se despliegan por anillos, con prueba antes de producción, plan de reversión y verificación de que la versión efectiva quedó instalada.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Verificación del origen del parche, anillos de despliegue, reversión y verificación posterior |
| Fuera de alcance | Evaluación de vulnerabilidades y priorización de riesgos |

## Aplicabilidad

**Úsalo cuando:** los parches se aplican a mano y nadie comprueba que quedaron aplicados, o se aplican a todos a la vez con riesgo de caída.

**No lo uses (o adáptalo) cuando:** hay pocos sistemas y un proceso manual con verificación y evidencia.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Se aplica un parche crítico a todos los servidores a la vez. Rompe la verificación de salud de un servicio clave y todo cae en cadena. Al mismo tiempo, doscientos hosts nunca recibieron la actualización porque la tarea «se envió» pero no se comprobó que se instaló.

**La idea.** El orquestador comprueba el origen y la aplicabilidad del parche y lo despliega por anillos: primero un grupo de prueba, luego los demás. Tras instalar, un verificador comprueba la versión efectiva y la salud; solo entonces se cierra. Existe una reversión definida, y los plazos dependen del riesgo.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se prioriza con inventario y boletín**

El inventario dice qué hosts están afectados y el boletín cuál es el parche.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph INV["Inventario y boletines<br/>&nbsp;"]
  A["👤 Inventario y boletines<br/>fuente de parches"]
  BOL[/"📰 Boletín de vulnerabilidad"/]
 end
 subgraph ORQ["Orquestador de parcheo<br/>&nbsp;"]
  B["🛡️ Orquestador de parcheo<br/>origen, aplicabilidad, autorización"]
 end
 BOL -->|"F05 · boletín y parche"| A
 A -->|"F01 · actualización y orden de cambio"| B
 B -->|"F03 · resultado"| A
 style INV fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style ORQ fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Boletín de vulnerabilidad → Inventario y boletines | Aviso de vulnerabilidad | cve, parche, severidad | 🔒 interno | Se verifica la fuente del boletín |
| F01 | Inventario y boletines → Orquestador de parcheo | Registro de actualización firmado por el proveedor | asset_id, package, installed_version, target_version, change_id | 🔒 interno | El orquestador verifica el origen, la aplicabilidad, las dependencias y la autorización. |
| F03 | Orquestador de parcheo → Inventario y boletines | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se despliega por oleadas**

Primero un grupo canario; si no hay fallos se continúa en la ventana aprobada.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORQ["Orquestador de parcheo<br/>&nbsp;"]
  B["🛡️ Orquestador de parcheo<br/>origen, aplicabilidad, autorización"]
  CAN["🐤 Grupo canario<br/>primera oleada"]
  VEN["🕐 Ventana y aprobación"]
 end
 subgraph HOS["Hosts<br/>&nbsp;"]
  C[("⚙️ Grupo de hosts<br/>versión efectiva verificada")]
 end
 B -->|"F06 · solicitar ventana y aprobación"| VEN
 B -->|"F07 · primera oleada"| CAN
 B -->|"F02 · instalación y verificación"| C
 style ORQ fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style HOS fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Orquestador de parcheo → Ventana y aprobación | Solicitud de ventana | grupo, riesgo | 🔒 interno | Un grupo crítico requiere aprobación |
| F07 | Orquestador de parcheo → Grupo canario | Orden de despliegue | parche, host_group | 🔒 interno | Un fallo en el canario detiene el despliegue |
| F02 | Orquestador de parcheo → Grupo de hosts | Gestión de paquetes y verificación | asset_id, observed_version, healthcheck, reboot_required | 🔒 interno | El validador confirma la versión efectiva y la salud; no se cierra solo por haber enviado la tarea. |

**3. Se verifica el cierre**

Un retest comprueba que la vulnerabilidad ya no existe; solo entonces se cierra.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORQ["Orquestador de parcheo<br/>&nbsp;"]
  B["🛡️ Orquestador de parcheo<br/>origen, aplicabilidad, autorización"]
 end
 subgraph HOS["Hosts<br/>&nbsp;"]
  C[("⚙️ Grupo de hosts<br/>versión efectiva verificada")]
  RET{{"🔁 Retest de la vulnerabilidad"}}
  L[("🗄️ Registro protegido")]
 end
 C -->|"F08 · reevaluar el host"| RET
 B -.->|"F04 · decisión y correlación"| L
 style ORQ fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style HOS fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Grupo de hosts → Retest de la vulnerabilidad | Escaneo de verificación | host, cve | 🔒 interno | El cierre exige que el retest pase |
| F04 | Orquestador de parcheo → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Inventario y boletines<br/>fuente de parches
 participant n_BOL as 📰 Boletín de vulnerabilidad
 participant n_B as 🛡️ Orquestador de parcheo<br/>origen, aplicabilidad, autorización
 participant n_CAN as 🐤 Grupo canario<br/>primera oleada
 participant n_VEN as 🕐 Ventana y aprobación
 participant n_C as ⚙️ Grupo de hosts<br/>versión efectiva verificada
 participant n_RET as 🔁 Retest de la vulnerabilidad
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se prioriza con inventario y boletín
 n_BOL->>n_A: F05 · boletín y parche
 n_A->>n_B: F01 · actualización y orden de cambio
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_C: 2. Se despliega por oleadas
 n_B->>n_VEN: F06 · solicitar ventana y aprobación
 n_B->>n_CAN: F07 · primera oleada
 n_B->>n_C: F02 · instalación y verificación
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se verifica el cierre
 n_C->>n_RET: F08 · reevaluar el host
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
 subgraph S1["1 · Verificar el parche"]
  direction TB
  sp1[" "]:::sep
  c1_1["Despliegue por anillos"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Desplegar con red de seguridad"]
  direction TB
  sp2[" "]:::sep
  c2_1["Reversión definida"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Comprobar el resultado"]
  direction TB
  sp3[" "]:::sep
  c3_1["Verificación de la versión efectiva"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Cumplir plazos"]
  direction TB
  sp4[" "]:::sep
  c4_1["Plazo según riesgo"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v05" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un parche falso o alterado se instala"]:::amen
  g1_2["Un parche rompe un servicio crítico"]:::amen
  g1_3["Se declara aplicado un parche que no se instaló"]:::amen
  g1_4["Vulnerabilidades sin parchear por demasiado tiempo"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SI-2"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Verificar el parche** — _¿Es auténtico y aplicable?_<br>Si falla: parches falsos.
- **2 · Desplegar con red de seguridad** — _¿Hay reversión?_<br>Si falla: caídas masivas.
- **3 · Comprobar el resultado** — _¿Quedó instalado?_<br>Si falla: falsa sensación de seguridad.
- **4 · Cumplir plazos** — _¿A tiempo?_<br>Si falla: ventana de exposición.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Verificar el parche | Despliegue por anillos | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Desplegar con red de seguridad | Reversión definida | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Comprobar el resultado | Verificación de la versión efectiva | [Validacion.md#v04](Validacion.md#v04) |
| 4 · Cumplir plazos | Plazo según riesgo | [Validacion.md#v03](Validacion.md#v03) |
|  | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Un parche falso o alterado se instala](Validacion.md#v01) · [Un parche rompe un servicio crítico](Validacion.md#v02) · [Se declara aplicado un parche que no se instaló](Validacion.md#v03) · [Vulnerabilidades sin parchear por demasiado tiempo](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SI-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Un parche falso o alterado se instala | Verificar firma y origen | Despliegue por anillos | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | D · Denegación de servicio | Un parche rompe un servicio crítico | Anillo de prueba y reversión definida | Reversión definida | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | R · Repudio | Se declara aplicado un parche que no se instaló | Verificar la versión efectiva | Plazo según riesgo | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | Vulnerabilidades sin parchear por demasiado tiempo | Plazo según riesgo | Plazo según riesgo | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Boletín de vulnerabilidad → Inventario y boletines | Aviso de vulnerabilidad | cve, parche, severidad | 🔒 interno | Se verifica la fuente del boletín |
| F01 | Inventario y boletines → Orquestador de parcheo | Registro de actualización firmado por el proveedor | asset_id, package, installed_version, target_version, change_id | 🔒 interno | El orquestador verifica el origen, la aplicabilidad, las dependencias y la autorización. |
| F06 | Orquestador de parcheo → Ventana y aprobación | Solicitud de ventana | grupo, riesgo | 🔒 interno | Un grupo crítico requiere aprobación |
| F07 | Orquestador de parcheo → Grupo canario | Orden de despliegue | parche, host_group | 🔒 interno | Un fallo en el canario detiene el despliegue |
| F02 | Orquestador de parcheo → Grupo de hosts | Gestión de paquetes y verificación | asset_id, observed_version, healthcheck, reboot_required | 🔒 interno | El validador confirma la versión efectiva y la salud; no se cierra solo por haber enviado la tarea. |
| F08 | Grupo de hosts → Retest de la vulnerabilidad | Escaneo de verificación | host, cve | 🔒 interno | El cierre exige que el retest pase |
| F03 | Orquestador de parcheo → Inventario y boletines | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Orquestador de parcheo → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"asset_id": "A-01", "package": "paquete-lab", "installed_version": "1.0", "target_version": "1.1", "change_id": "CH-01", "healthcheck": "pass"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Despliegue por anillos | `prueba primero` | Orquestador de parcheo | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-2: Flaw Remediation; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: Configuration Change Control | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Reversión definida | `definida` | Orquestador de parcheo | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: Configuration Change Control | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Plazo según riesgo | `por severidad` | Orquestador de parcheo | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-2: Flaw Remediation | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Verificación de la versión efectiva | `obligatoria` | Grupo de hosts | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-2: Flaw Remediation | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Despliegue por anillos | `prueba primero` | desplegar primero a un grupo de prueba y luego por oleadas, con criterios para avanzar | Un parche defectuoso afecta a todo a la vez. | Los anillos alargan el plazo de los parches críticos; se acortan según riesgo. | V01 |
| Reversión definida | `definida` | cada cambio tiene un plan de reversión probado | Un parche malo no se puede deshacer rápido. | Mantener reversión añade trabajo y almacenamiento. | V02 |
| Plazo según riesgo | `por severidad` | plazos de aplicación según la severidad y la exposición; críticos y expuestos, más cortos | Vulnerabilidades críticas permanecen abiertas. | Plazos agresivos sin capacidad se incumplen y se ignoran. | V03 |
| Verificación de la versión efectiva | `obligatoria` | el cierre exige comprobar la versión instalada y la salud, no solo el envío | Se declara aplicado un parche inexistente. | Verificar requiere acceso y agentes en los hosts. | V04 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Orquestador de parcheo | [Parámetros del componente](config.yaml) | [Despliegue por anillos](Validacion.md#v01)<br>[Reversión definida](Validacion.md#v02)<br>[Plazo según riesgo](Validacion.md#v03) |
| Grupo de hosts | [Parámetros del componente](config.yaml) | [Verificación de la versión efectiva](Validacion.md#v04) |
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

- Host fuera de línea: pendiente con seguimiento; no se da por cerrado.
- Parche que falla: reversión y análisis antes de reintentar.
- Parche de emergencia: anillo acelerado con aprobación.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Inventariar los sistemas por anillo.
2. Definir plazos por riesgo.
3. Verificar siempre la versión efectiva.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-2: Flaw Remediation. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-3: Configuration Change Control. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
