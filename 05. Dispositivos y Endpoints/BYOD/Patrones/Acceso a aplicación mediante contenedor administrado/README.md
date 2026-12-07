# Acceso a aplicación mediante contenedor administrado

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Los dispositivos personales acceden a datos laborales solo mediante una aplicación administrada, sin que la empresa gestione ni vea el resto del dispositivo.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Aplicación autorizada, postura mínima, clasificación y exportación, y borrado selectivo de datos laborales |
| Fuera de alcance | Gestión de dispositivos corporativos y protección de datos personales del dispositivo |

## Aplicabilidad

**Úsalo cuando:** las personas usan sus propios dispositivos y la empresa necesita proteger sus datos sin administrar el dispositivo completo.

**No lo uses (o adáptalo) cuando:** todos los dispositivos son corporativos y están gestionados.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un empleado accede al correo desde su teléfono personal con una aplicación sin control. Guarda adjuntos en la nube personal y, al dejar la empresa, los datos siguen en su dispositivo: la empresa no puede borrarlos sin borrar también sus fotos.

**La idea.** El acceso se hace mediante una aplicación administrada que separa los datos laborales de los personales. El broker comprueba que la aplicación esté autorizada y que el dispositivo cumpla una postura mínima, sin recolectar datos personales. Al revocar el acceso se borran solo los datos laborales.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se autentica el usuario en la app administrada**

La aplicación del contenedor obtiene un token del proveedor de identidad con MFA.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph DIS["Dispositivo personal (no administrado)<br/>&nbsp;"]
  A["👤 Dispositivo personal<br/>no gestionado"]
 end
 subgraph BRO["Broker y gestión de aplicaciones<br/>&nbsp;"]
  IDP["🔑 Proveedor de identidad<br/>MFA"]
 end
 A -.->|"F05 · inicio de sesión con MFA"| IDP
 style DIS fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style BRO fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#0891b2,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Dispositivo personal → Proveedor de identidad | Autenticación fuerte | identidad, MFA | 🔒 interno | La app administrada exige MFA |

**2. El broker aplica la política del contenedor**

El broker entrega la política que limita copiar, guardar y compartir; los datos viven cifrados dentro del contenedor.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph DIS["Dispositivo personal (no administrado)<br/>&nbsp;"]
  A["👤 Dispositivo personal<br/>no gestionado"]
 end
 subgraph BRO["Broker y gestión de aplicaciones<br/>&nbsp;"]
  B["🛡️ Broker y gestión de app<br/>app autorizada, postura mínima"]
  POL[/"📜 Política de contenedor<br/>copiar · guardar · cifrado"/]
 end
 A -->|"F01 · acceso desde el dispositivo personal"| B
 B -->|"F06 · entregar política de contenedor"| POL
 B -->|"F03 · resultado"| A
 style DIS fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style BRO fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Dispositivo personal → Broker y gestión de app | HTTPS autenticado | subject, app_id, device_ref, data_class | 🔒 interno | El broker verifica la aplicación autorizada y la postura mínima; no recolecta datos personales innecesarios. |
| F06 | Broker y gestión de app → Política de contenedor | Política de aplicación | restricciones, cifrado | 🔒 interno | La política se aplica antes de abrir datos |
| F03 | Broker y gestión de app → Dispositivo personal | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Se accede y se borra selectivamente**

El acceso a la aplicación usa el token del contenedor; ante baja o pérdida se borra solo el contenedor.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph BRO["Broker y gestión de aplicaciones<br/>&nbsp;"]
  B["🛡️ Broker y gestión de app<br/>app autorizada, postura mínima"]
 end
 subgraph APP["Aplicación corporativa<br/>&nbsp;"]
  C[("⚙️ Aplicación corporativa<br/>clasifica y limita exportación")]
  WIP{{"🧹 Borrado selectivo"}}
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · acceso al recurso 🔒"| C
 B -->|"F07 · ordenar borrado selectivo"| WIP
 B -.->|"F04 · decisión y correlación"| L
 style BRO fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style APP fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Broker y gestión de app → Aplicación corporativa | HTTPS por recurso | session_ref, resource, export_policy | 🔒 confidencial | La aplicación aplica la clasificación y restringe la exportación según la política. |
| F07 | Broker y gestión de app → Borrado selectivo | Comando de gestión | device_id, contenedor | 🔒 interno | Solo se borra el contenedor corporativo |
| F04 | Broker y gestión de app → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea punteada azul = consulta de identidad · línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Dispositivo personal<br/>no gestionado
 participant n_B as 🛡️ Broker y gestión de app<br/>app autorizada, postura mínima
 participant n_IDP as 🔑 Proveedor de identidad<br/>MFA
 participant n_POL as 📜 Política de contenedor<br/>copiar · guardar · cifrado
 participant n_C as ⚙️ Aplicación corporativa<br/>clasifica y limita exportación
 participant n_WIP as 🧹 Borrado selectivo
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_IDP: 1. Se autentica el usuario en la app administrada
 n_A-->>n_IDP: F05 · inicio de sesión con MFA
 end
 rect rgb(236,253,245)
 Note over n_A,n_POL: 2. El broker aplica la política del contenedor
 n_A->>n_B: F01 · acceso desde el dispositivo personal
 n_B->>n_POL: F06 · entregar política de contenedor
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se accede y se borra selectivamente
 n_B->>n_C: F02 · acceso al recurso 🔒
 n_B->>n_WIP: F07 · ordenar borrado selectivo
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
 subgraph S1["1 · Acotar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Alcance solo de la aplicación"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Verificar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Recolección de datos personales mínima"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Proteger el dato"]
  direction TB
  sp3[" "]:::sep
  c3_1["Restricción de exportación"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Revocar y registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Borrado selectivo de datos laborales"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v05" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["El broker recolecta datos personales del dispositivo"]:::amen
  g1_2["Se accede desde una aplicación no autorizada"]:::amen
  g1_3["Los datos laborales salen a almacenamiento personal"]:::amen
  g1_4["Datos laborales quedan en el dispositivo tras la baja"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · AC-19"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-20"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · PT-2"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · MP-6"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AC-4"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Acotar** — _¿Qué se administra?_<br>Si falla: control excesivo del dispositivo.
- **2 · Verificar** — _¿Qué se recolecta?_<br>Si falla: invasión de privacidad.
- **3 · Proteger el dato** — _¿Puede salir?_<br>Si falla: fuga a espacios personales.
- **4 · Revocar y registrar** — _¿Qué pasa al terminar?_<br>Si falla: datos laborales residuales.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Acotar | Alcance solo de la aplicación | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Verificar | Recolección de datos personales mínima | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Proteger el dato | Restricción de exportación | [Validacion.md#v04](Validacion.md#v04) |
| 4 · Revocar y registrar | Borrado selectivo de datos laborales | [Validacion.md#v03](Validacion.md#v03) |
|  | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [El broker recolecta datos personales del dispositivo](Validacion.md#v02) · [Se accede desde una aplicación no autorizada](Validacion.md#v01) · [Los datos laborales salen a almacenamiento personal](Validacion.md#v01) · [Datos laborales quedan en el dispositivo tras la baja](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · AC-19](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-20](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PT-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · MP-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-4](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | I · Divulgación de información | El broker recolecta datos personales del dispositivo | Minimizar la recolección | Recolección de datos personales mínima | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F01 | E · Elevación de privilegios | Se accede desde una aplicación no autorizada | Solo aplicaciones autorizadas | Alcance solo de la aplicación | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | I · Divulgación de información | Los datos laborales salen a almacenamiento personal | Restringir exportación y copia | Alcance solo de la aplicación | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | R · Repudio | Datos laborales quedan en el dispositivo tras la baja | Borrado selectivo de datos laborales | Borrado selectivo de datos laborales | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Dispositivo personal → Proveedor de identidad | Autenticación fuerte | identidad, MFA | 🔒 interno | La app administrada exige MFA |
| F01 | Dispositivo personal → Broker y gestión de app | HTTPS autenticado | subject, app_id, device_ref, data_class | 🔒 interno | El broker verifica la aplicación autorizada y la postura mínima; no recolecta datos personales innecesarios. |
| F06 | Broker y gestión de app → Política de contenedor | Política de aplicación | restricciones, cifrado | 🔒 interno | La política se aplica antes de abrir datos |
| F02 | Broker y gestión de app → Aplicación corporativa | HTTPS por recurso | session_ref, resource, export_policy | 🔒 confidencial | La aplicación aplica la clasificación y restringe la exportación según la política. |
| F07 | Broker y gestión de app → Borrado selectivo | Comando de gestión | device_id, contenedor | 🔒 interno | Solo se borra el contenedor corporativo |
| F03 | Broker y gestión de app → Dispositivo personal | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Broker y gestión de app → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"subject": "<rol-redacted>", "app_id": "app-lab", "device_ref": "dev-01", "data_class": "interno", "export_policy": "restricted"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Alcance solo de la aplicación | `solo la aplicación` | Broker y gestión de app | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-19: Access Control for Mobile Devices; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-20: Use of External Systems | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Recolección de datos personales mínima | `mínima` | Broker y gestión de app | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PT-2: Authority to Process Personally Identifiable Information | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Borrado selectivo de datos laborales | `solo datos administrados` | Broker y gestión de app | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · MP-6: Media Sanitization | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Restricción de exportación | `según clasificación` | Aplicación corporativa | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-4: Information Flow Enforcement | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Alcance solo de la aplicación | `solo la aplicación` | la empresa administra la aplicación y sus datos, no el dispositivo completo | Se pide control total del dispositivo y las personas lo rechazan o lo evaden. | Un alcance muy acotado limita lo que se puede exigir de postura. | V01 |
| Recolección de datos personales mínima | `mínima` | recolectar solo lo necesario para evaluar la postura, sin contenidos ni ubicación personal | Se invade la privacidad y se pierde confianza. | Recolectar poco limita señales de riesgo. | V02 |
| Borrado selectivo de datos laborales | `solo datos administrados` | al revocar el acceso se borran los datos laborales y no los personales | Datos laborales quedan en dispositivos de ex empleados. | Un borrado total destruye datos personales y genera conflictos. | V03 |
| Restricción de exportación | `según clasificación` | la exportación y copia se limitan según la clasificación del dato | Los datos salen a nubes y aplicaciones personales. | Restringir de más impide el trabajo y empuja a canales no administrados. | V04 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Broker y gestión de app | [Parámetros del componente](config.yaml) | [Alcance solo de la aplicación](Validacion.md#v01)<br>[Recolección de datos personales mínima](Validacion.md#v02)<br>[Borrado selectivo de datos laborales](Validacion.md#v03) |
| Aplicación corporativa | [Parámetros del componente](config.yaml) | [Restricción de exportación](Validacion.md#v04) |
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

- Dispositivo perdido: revocar y borrar selectivamente.
- Persona que rechaza la aplicación: no hay acceso a datos laborales desde ese dispositivo.
- Aplicación comprometida: revocar y rotar.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Definir las aplicaciones y la postura mínima.
2. Informar a las personas qué se recolecta.
3. Probar el borrado selectivo.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-19: Access Control for Mobile Devices. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-20: Use of External Systems. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): PT-2: Authority to Process Personally Identifiable Information. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): MP-6: Media Sanitization. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-4: Information Flow Enforcement. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
