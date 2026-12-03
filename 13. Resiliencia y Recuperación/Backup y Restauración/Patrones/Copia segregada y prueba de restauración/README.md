# Copia segregada y prueba de restauración

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Las copias de seguridad están segregadas del entorno de producción y solo cuentan como válidas cuando una restauración de prueba demuestra que funcionan.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Copia aislada, integridad, retención aprobada, inmutabilidad según el contexto y prueba de restauración funcional |
| Fuera de alcance | Estrategia de continuidad y recuperación ante desastres |

## Aplicabilidad

**Úsalo cuando:** las copias existen pero nadie ha probado restaurarlas, o viven en el mismo entorno que puede ser comprometido.

**No lo uses (o adáptalo) cuando:** los datos son efímeros y reproducibles sin copia.

## El recorrido de una petición

<!-- atlas:diagrama -->
**El problema.** Un ataque de cifrado destruye la base de datos de producción y también las copias, porque estaban en el mismo almacenamiento con las mismas credenciales de administración. Al fin se encuentra una copia fuera, pero al restaurar descubre que está corrupta: nadie había probado jamás restaurar.

**La idea.** El gestor de copias aislado recibe los datos por un canal autenticado, verifica integridad y retención, y se administra con credenciales separadas de producción. Periódicamente se restaura a un entorno aislado y no solo se verifica el checksum: se prueba el funcionamiento de la aplicación.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Segregar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Inmutabilidad según el contexto"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Retener"]
  direction TB
  sp2[" "]:::sep
  c2_1["Retención aprobada"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Probar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Prueba de restauración obligatoria"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Las copias se cifran o borran junto con producción"]:::amen
  g1_2["La copia se altera"]:::amen
  g1_3["La copia no se puede restaurar cuando se necesita"]:::amen
  g1_4["El checksum es correcto pero la aplicación no funciona"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CP-9"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · CP-9(8)"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CP-9(1)"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CP-4"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Segregar** — _¿Quién administra las copias?_<br>Si falla: copias comprometidas con producción.
- **2 · Retener** — _¿Cuánto tiempo?_<br>Si falla: sin punto al cual volver.
- **3 · Probar** — _¿Se restaura de verdad?_<br>Si falla: copias inservibles.
- **4 · Registrar** — _¿Qué se probó?_<br>Si falla: sin evidencia.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Segregar | Inmutabilidad según el contexto | [Validacion.md#v02](Validacion.md#v02) |
| 2 · Retener | Retención aprobada | [Validacion.md#v01](Validacion.md#v01) |
| 3 · Probar | Prueba de restauración obligatoria | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Las copias se cifran o borran junto con producción](Validacion.md#v01) · [La copia se altera](Validacion.md#v02) · [La copia no se puede restaurar cuando se necesita](Validacion.md#v03) · [El checksum es correcto pero la aplicación no funciona](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · CP-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-9(8)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-9(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-4](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Arquitectura

El mismo recorrido por zonas. Lo que llega del origen no es confiable hasta que el punto de decisión lo valida.

<!-- atlas:arquitectura -->
**1. El recorrido**

El servicio envía la copia (F01) y se restaura de prueba en un entorno aislado (F02).

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph ORI["Servicio de datos<br/>&nbsp;"]
  A["👤 Servicio de datos<br/>origen de la copia"]
 end
 subgraph DEC["Gestor aislado<br/>&nbsp;"]
  B["🛡️ Gestor de backup aislado<br/>integridad, retención, administración separada"]
 end
 subgraph DST["Entorno de restauración<br/>&nbsp;"]
  C[("⚙️ Entorno de restauración<br/>prueba funcional")]
 end
 A -->|"F01 · copia de datos 🔒"| B
 B -->|"F02 · restauración de prueba 🔒"| C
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
| F01 | Servicio de datos → Gestor de backup aislado | Canal autenticado de copia | dataset_id, backup_id, cutoff, checksum_ref | 🔒 confidencial | El gestor verifica alcance, permisos, integridad y retención; la administración está separada de producción. |
| F02 | Gestor de backup aislado → Entorno de restauración | Restauración autorizada a un entorno aislado | backup_id, restore_ref, checksum_verified, functional_test | 🔒 confidencial | El operador comprueba la consistencia de la aplicación, no solo el checksum. |
| F03 | Gestor de backup aislado → Servicio de datos | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Qué queda registrado**

Cada decisión deja un evento correlacionado (F04), sin credenciales ni datos sensibles.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph DEC["Gestor aislado<br/>&nbsp;"]
  B["🛡️ Gestor de backup aislado<br/>integridad, retención, administración separada"]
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
| F04 | Gestor de backup aislado → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

```mermaid
sequenceDiagram
 participant A as Servicio de datos
 participant B as Gestor de backup aislado
 participant C as Entorno de restauración
 participant L as Registro protegido
 A->>B: F01 copia por un canal autenticado
 B->>B: Verificar alcance, permisos, integridad y retención; administración separada
 alt Autorizado
 B->>C: F02 restauración autorizada a un entorno aislado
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
| F01 | T · Manipulación | Las copias se cifran o borran junto con producción | Copia segregada con administración separada | Retención aprobada | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | T · Manipulación | La copia se altera | Inmutabilidad según el contexto | Inmutabilidad según el contexto | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | La copia no se puede restaurar cuando se necesita | Prueba de restauración periódica | Prueba de restauración obligatoria | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | El checksum es correcto pero la aplicación no funciona | Prueba funcional, no solo de integridad | Prueba de restauración obligatoria | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Servicio de datos → Gestor de backup aislado | Canal autenticado de copia | dataset_id, backup_id, cutoff, checksum_ref | 🔒 confidencial | El gestor verifica alcance, permisos, integridad y retención; la administración está separada de producción. |
| F02 | Gestor de backup aislado → Entorno de restauración | Restauración autorizada a un entorno aislado | backup_id, restore_ref, checksum_verified, functional_test | 🔒 confidencial | El operador comprueba la consistencia de la aplicación, no solo el checksum. |
| F03 | Gestor de backup aislado → Servicio de datos | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Gestor de backup aislado → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"dataset_id": "ds-01", "backup_id": "bk-01", "cutoff": "2030-01-01T00:00:00Z", "checksum_verified": true, "functional_test": "pass"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Retención aprobada | `aprobada` | Gestor de backup aislado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-9: System Backup | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Inmutabilidad según el contexto | `según el riesgo` | Gestor de backup aislado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-9(8): Cryptographic Protection | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Prueba de restauración obligatoria | `requerida` | Entorno de restauración | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-9(1): Testing for Reliability and Integrity; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-4: Contingency Plan Testing | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Retención aprobada | `aprobada` | la retención se define por tipo de dato y requisito, con revisión periódica | Se conserva poco y no se puede volver a un punto necesario, o demasiado y se acumula riesgo. | Retener mucho cuesta y aumenta la exposición. | V01 |
| Inmutabilidad según el contexto | `según el riesgo` | las copias críticas son inmutables durante su retención; el resto según el riesgo | Un ataque o error borra las copias. | La inmutabilidad dificulta corregir errores y aumenta el costo. | V02 |
| Prueba de restauración obligatoria | `requerida` | la restauración se prueba de forma periódica, con verificación funcional | Copias inservibles descubiertas en el desastre. | Probar cuesta capacidad y tiempo. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Gestor de backup aislado | [Parámetros del componente](config.yaml) | [Retención aprobada](Validacion.md#v01)<br>[Inmutabilidad según el contexto](Validacion.md#v02) |
| Entorno de restauración | [Parámetros del componente](config.yaml) | [Prueba de restauración obligatoria](Validacion.md#v03) |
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

- Prueba fallida: tratar la copia como inválida y corregir.
- Restauración parcial: consistencia entre datos y aplicación.
- Copia comprometida: usar la anterior verificada.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Segregar la administración.
2. Definir retención.
3. Programar pruebas de restauración.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CP-9: System Backup. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CP-9(8): Cryptographic Protection. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CP-9(1): Testing for Reliability and Integrity. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CP-4: Contingency Plan Testing. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
