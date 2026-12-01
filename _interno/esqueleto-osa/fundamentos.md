# Fundamentos · OSA en español

Capa de fundamentos completa: 3 áreas y 7 patrones. Los resúmenes son paráfrasis en español; el contenido original está en inglés en cada enlace.

Fuente: Open Security Architecture, CC BY-SA 4.0. Títulos, resúmenes y nombres de áreas: ATLAS. Ver [ATRIBUCION.md](ATRIBUCION.md).

Volver al [esqueleto](README.md) · [Protección](proteccion.md) · [Operación](operacion.md).

## CA-01 · Gobierno, riesgo y cumplimiento

Fundamentos · Alinear políticas, decisiones de riesgo y medición con los objetivos de negocio.

| Patrón | Nombre | Controles | Actualizado | Original |
|---|---|---|---|---|
| SP-018 | [Sistema de gestión de seguridad de información](../../osa/patrones/SP-018/README.md) | 36 | 2026-05-14 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-018/) |
| SP-022 | [Seguridad del directorio](../../osa/patrones/SP-022/README.md) | 17 | 2026-02-06 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-022/) |
| SP-026 | [Entorno PCI completo](../../osa/patrones/SP-026/README.md) | 32 | 2026-02-06 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-026/) |
| SP-043 | [Métricas de seguridad](../../osa/patrones/SP-043/README.md) | 19 | 2026-02-10 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-043/) |

### SP-018 · Sistema de gestión de seguridad de información

**Estado OSA:** Publicado · 26.06.2

Capacidad de gestión que convierte controles aislados en un programa gobernado, medible y de mejora continua. Es el paraguas del catálogo: los controles operativos viven en patrones hermanos.

**Áreas de control clave**

| Área | Controles NIST |
|---|---|
| Contexto, alcance y partes interesadas | PM-11 RA-03 RA-09 PL-10 |
| Liderazgo y responsabilidad del órgano de dirección | PM-01 PM-02 PM-03 PM-13 PM-29 PS-09 |
| Marco de políticas | PL-01 PL-04 PL-09 AT-01 PS-01 |
| Gestión y tratamiento de riesgos | RA-01 RA-02 RA-03 RA-07 RA-09 PM-09 PL-10 CA-05 |
| Recursos, competencia e información documentada | PM-03 PM-13 AT-01 AT-02 AT-03 PL-02 PL-04 AU-01 SA-02 IR-01 |
| Gobierno de proveedores y terceros | SR-01 SR-02 SR-03 CA-03 |
| Evaluación de desempeño, auditoría y mejora continua | CA-01 CA-02 CA-04 CA-05 CA-07 AU-01 PM-06 PM-31 PL-09 |

### SP-022 · Seguridad del directorio

**Estado OSA:** Publicado · 26.02

Protege las comunicaciones del directorio (paquetes de sesión, planes estratégicos, operaciones societarias, asuntos legales) frente a filtraciones. Los miembros suelen ser no técnicos y usan dispositivos personales.

**Áreas de control clave**

| Área | Controles NIST |
|---|---|
| Control de acceso y gestión de cuentas | AC-01 AC-02 AC-03 |
| Autenticación fuerte e identidad criptográfica | IA-02 IA-04 IA-05 IA-07 |
| Protección de la transmisión | SC-08 SC-09 SC-12 SC-17 |
| Auditoría integral y no repudio | AU-03 AU-08 AU-09 AU-10 AU-11 |
| Controles de sistemas externos y endpoints | AC-20 |

### SP-026 · Entorno PCI completo

**Estado OSA:** Publicado · 26.02

Arquitectura para organizaciones que almacenan, procesan o transmiten datos de tarjetas y deben cumplir PCI DSS, sin reducir alcance mediante tokenización ni tercerización del pago.

**Áreas de control clave**

| Área | Controles NIST |
|---|---|
| Segmentación de red y protección de bordes | SC-07 CA-07 |
| Cifrado de datos de titulares y gestión de claves | SC-12 SC-13 SC-09 |
| Control de acceso y privilegio mínimo | AC-02 AC-06 AC-18 AC-19 |
| Registro de auditoría y gestión de logs | AU-02 AU-06 AU-08 AU-09 |
| Gestión de vulnerabilidades e integridad del sistema | RA-05 SI-02 SI-03 SI-04 SI-05 SI-06 SI-07 |
| Acceso físico y protección de medios | PE-03 PE-07 MP-03 MP-06 |
| Evaluación de riesgos, control de cambios e inventario | RA-03 CM-02 CM-03 CM-08 IR-01 PS-03 |

### SP-043 · Métricas de seguridad

**Estado OSA:** Publicado · 26.02

Cuantifica la eficacia del programa de seguridad y comunica la postura de riesgo, convirtiendo afirmaciones cualitativas en resultados medibles.

**Áreas de control clave**

| Área | Controles NIST |
|---|---|
| Gobierno y programa de métricas | PM-06 PM-09 PM-14 |
| Métricas de vulnerabilidades | RA-05 SI-02 CA-07 |
| Métricas de detección y respuesta | IR-04 IR-05 AU-06 SI-04 |
| Métricas de pruebas ofensivas | CA-08 CA-02 RA-03 |
| Métricas de concientización y riesgo humano | AT-02 AT-03 PM-13 |
| Métricas de cumplimiento y eficacia de controles | CA-02 CA-05 PL-02 |
| Reporte ejecutivo y diseño de tableros | PM-06 AU-02 PM-09 |
| Comparación con la industria | PM-06 RA-03 PM-14 |

## CA-02 · Seguridad humana y organizacional

Fundamentos · Reducir exposición humana y promover hábitos compartidos de seguridad.

| Patrón | Nombre | Controles | Actualizado | Original |
|---|---|---|---|---|
| SP-014 | [Concientización y formación](../../osa/patrones/SP-014/README.md) | 17 | 2026-02-06 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-014/) |
| SP-021 | [Colaboración en tiempo real](../../osa/patrones/SP-021/README.md) | 19 | 2026-02-06 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-021/) |

### SP-014 · Concientización y formación

**Estado OSA:** Publicado · 26.02

Aborda la vulnerabilidad humana como factor persistente de cualquier arquitectura de seguridad: concientización, formación por rol y ciclo de vida del personal.

**Áreas de control clave**

| Área | Controles NIST |
|---|---|
| Programa de concientización de seguridad | AT-01 AT-02 |
| Formación de seguridad por rol | AT-03 PS-02 AT-04 |
| Ciclo de vida de seguridad del personal | PS-03 PS-04 PS-05 PS-06 |
| Personal de terceros | PS-07 PS-08 |
| Cultura de reporte de incidentes | IR-02 PL-04 |
| Concientización en continuidad | CP-03 |
| Diseño del programa basado en riesgo | RA-03 |

### SP-021 · Colaboración en tiempo real

**Estado OSA:** Publicado · 26.02

Las herramientas de colaboración (videoconferencia, mensajería, edición simultánea) crean canales persistentes de alto ancho de banda entre sistemas internos y participantes externos, que suelen transportar documentos sensibles.

**Áreas de control clave**

| Área | Controles NIST |
|---|---|
| Gestión de cuentas y gobierno de acceso | AC-02 IA-04 |
| Acceso remoto y controles de sistemas externos | AC-17 AC-20 CA-03 |
| Autenticación y verificación de identidad | IA-02 IA-04 |
| Trazas de auditoría y monitoreo | AU-02 AU-06 AU-09 |
| Configuración y gestión de cambios | CM-03 CP-09 |
| Vulnerabilidades y gestión de riesgo | RA-03 RA-05 CA-02 |
| Gestión de incidentes y concientización | IR-04 IR-07 AT-02 AT-03 SI-11 |

## CA-03 · Cadena de suministro y terceros

Fundamentos · Gestionar riesgos de proveedores, dependencias y acceso de terceros.

| Patrón | Nombre | Controles | Actualizado | Original |
|---|---|---|---|---|
| SP-042 | [Gestión de riesgos de terceros](../../osa/patrones/SP-042/README.md) | 23 | 2026-02-09 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-042/) |

### SP-042 · Gestión de riesgos de terceros

**Estado OSA:** Publicado · 26.02

Identifica, evalúa, monitorea y mitiga riesgos de proveedores, plataformas cloud, proveedores de software y otros terceros con acceso a datos o sistemas.

**Áreas de control clave**

| Área | Controles NIST |
|---|---|
| Clasificación de terceros y nivel de riesgo | RA-03 PM-09 SR-02 |
| Debida diligencia y evaluación de seguridad | SA-04 SA-09 SR-05 SR-06 |
| Requisitos de seguridad contractuales | SA-04 SA-09 PS-07 |
| Monitoreo continuo y reevaluación | CA-07 RA-05 SR-06 |
| Riesgo de cuarta parte y subprocesadores | SR-03 SR-05 SA-09 |
| Respuesta a incidentes y notificación | IR-06 IR-08 SA-09 |
| Gestión de accesos y controles de datos | AC-03 AC-06 SC-08 SC-28 |
| Verificación de seguros cibernéticos | PM-09 SA-04 |
| Planificación de salida y devolución de datos | CP-02 SA-04 SA-09 |
| Gobierno del programa TPRM | PM-09 PM-14 PL-02 |

