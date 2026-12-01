# Operación · OSA en español

Operación: CA-11 y CA-12 con 7 patrones. CA-13 no tiene patrones enlazados en el repositorio.

Fuente: Open Security Architecture (https://www.opensecurityarchitecture.org/), licencia CC BY-SA 4.0. Ver [ATRIBUCION.md](ATRIBUCION.md).

Volver al [esqueleto](README.md) · [Fundamentos](fundamentos.md).

## CA-11 · Detección y operaciones de seguridad

| Patrón | Nombre | Controles | Actualizado | Original |
|---|---|---|---|---|
| SP-025 | [Monitoreo y detección avanzada](../../osa/patrones/SP-025/README.md) | 33 | 2026-02-06 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-025/) |
| SP-031 | [Monitoreo y respuesta de seguridad](../../osa/patrones/SP-031/README.md) | 36 | 2026-02-07 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-031/) |
| SP-035 | [Pruebas ofensivas de seguridad](../../osa/patrones/SP-035/README.md) | 29 | 2026-02-07 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-035/) |
| SP-038 | [Gestión de vulnerabilidades y parcheo](../../osa/patrones/SP-038/README.md) | 25 | 2026-02-07 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-038/) |
| SP-046 | [Gestión de superficie de ataque externa](../../osa/patrones/SP-046/README.md) | 28 | 2026-02-13 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-046/) |

### SP-025 · Monitoreo y detección avanzada

Parte de que el adversario ya está dentro: el objetivo es detectarlo rápido, entender el alcance del compromiso y responder.

| Área de control (ES) | Original (EN) |
|---|---|
| Monitoreo de eventos de seguridad y SIEM | Security Event Monitoring and SIEM |
| Línea base de configuración y detección de desvíos | Configuration Baseline and Drift Detection |
| Inteligencia de vulnerabilidades y de riesgo | Vulnerability and Risk Intelligence |
| Monitoreo de accesos e identidades | Access and Identity Monitoring |
| Integración con respuesta a incidentes | Incident Response Integration |
| Integridad de software e información | Software and Information Integrity |
| Arquitectura del sistema y prácticas de desarrollo seguro | System Architecture and Secure Development Practices |

### SP-031 · Monitoreo y respuesta de seguridad

Pipeline completo de detección y respuesta: desde la telemetría en el borde, pasando por la correlación central, hasta la contención y recuperación orquestadas.

| Área de control (ES) | Original (EN) |
|---|---|
| Recolección de telemetría y gestión de logs | Telemetry Collection and Log Management |
| Correlación, analítica e ingeniería de detección | Correlation, Analytics, and Detection Engineering |
| Triage, enriquecimiento y orquestación de alertas | Alert Triage, Enrichment, and Orchestration |
| Respuesta automatizada y manual | Automated and Manual Response |
| Forense, preservación de evidencia y recuperación | Forensics, Evidence Preservation, and Recovery |
| Operaciones del SOC y dotación | SOC Operations and Workforce |
| Integración de inteligencia de amenazas | Threat Intelligence Integration |

### SP-035 · Pruebas ofensivas de seguridad

Ataques controlados contra los propios sistemas para verificar si los controles detienen y detectan técnicas reales: pentest, red team y pruebas guiadas por inteligencia (CBEST, TIBER-EU).

| Área de control (ES) | Original (EN) |
|---|---|
| Pruebas de penetración y evaluación de vulnerabilidades | Penetration Testing and Vulnerability Assessment |
| Operaciones de red team y simulación de adversarios | Red Team Operations and Adversary Simulation |
| Colaboración purple team y validación de detección | Purple Team Collaboration and Detection Validation |
| Gestión de remediación y mejora continua | Remediation Management and Continuous Improvement |
| Simulación automatizada de brechas y ataques | Automated Breach and Attack Simulation |
| Marco legal, ético y de gobierno | Legal, Ethical, and Governance Framework |

### SP-038 · Gestión de vulnerabilidades y parcheo

Proceso continuo de identificar, evaluar, priorizar, remediar y verificar vulnerabilidades en toda la infraestructura tecnológica.

| Área de control (ES) | Original (EN) |
|---|---|
| Escaneo y detección de vulnerabilidades | Vulnerability Scanning and Detection |
| Priorización basada en riesgo | Risk-Based Prioritisation |
| Ciclo de vida de parches | Patch Management Lifecycle |
| Gestión de excepciones y aceptación de riesgo | Exception Management and Risk Acceptance |
| Métricas, reportes y gobierno | Metrics, Reporting, and Governance |
| Automatización e integración de herramientas | Automation and Tooling Integration |

### SP-046 · Gestión de superficie de ataque externa

Activos, servicios e información expuestos a internet que un adversario puede descubrir, incluidos entornos olvidados y subdominios abandonados.

| Área de control (ES) | Original (EN) |
|---|---|
| Descubrimiento de activos e inventario continuo | Asset Discovery and Continuous Inventory |
| Higiene de DNS y dominios | DNS and Domain Hygiene |
| Evaluación continua de vulnerabilidades y exposición | Continuous Vulnerability and Exposure Assessment |
| Gestión de superficie cloud y API | Cloud and API Surface Management |
| Ciclo de vida de certificados y TLS | Certificate and TLS Lifecycle Management |
| Superficie de terceros y cadena de suministro | Third-Party and Supply Chain Surface |
| Priorización de remediación y respuesta | Remediation Prioritisation and Response |
| Gobierno y métricas del programa EASM | EASM Programme Governance and Metrics |

## CA-12 · Respuesta a incidentes y continuidad

| Patrón | Nombre | Controles | Actualizado | Original |
|---|---|---|---|---|
| SP-034 | [Ciberresiliencia](../../osa/patrones/SP-034/README.md) | 37 | 2026-02-07 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-034/) |
| SP-036 | [Respuesta a incidentes](../../osa/patrones/SP-036/README.md) | 33 | 2026-02-07 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-036/) |

### SP-034 · Ciberresiliencia

Capacidad de anticipar, resistir, recuperarse y adaptarse a eventos cibernéticos adversos. Va más allá de prevenir ataques o restaurar desde respaldos.

| Área de control (ES) | Original (EN) |
|---|---|
| Identificación de servicios críticos y tolerancia al impacto | Critical Service Identification and Impact Tolerance |
| Arquitectura resiliente y degradación controlada | Resilient Architecture and Graceful Degradation |
| Respaldo inmutable y protección de datos | Immutable Backup and Data Protection |
| Entorno de recuperación aislado | Isolated Recovery Environment |
| Resiliencia de identidad y acceso | Identity and Access Resilience |
| Pruebas, ejercicios y mejora continua | Testing, Exercising, and Continuous Improvement |
| Alineación regulatoria y gobierno | Regulatory Alignment and Governance |

### SP-036 · Respuesta a incidentes

Enfoque organizado para manejar las consecuencias de un incidente: limitar el daño, reducir el tiempo de recuperación y aprender de cada evento.

| Área de control (ES) | Original (EN) |
|---|---|
| Programa y preparación de respuesta a incidentes | Incident Response Programme and Preparation |
| Detección, clasificación y triage | Detection, Classification, and Triage |
| Estrategias de contención | Containment Strategies |
| Manejo de evidencia e investigación forense | Evidence Handling and Forensic Investigation |
| Comunicación y gestión de partes interesadas | Communication and Stakeholder Management |
| Erradicación y recuperación | Eradication and Recovery |
| Revisión posterior al incidente y mejora continua | Post-Incident Review and Continuous Improvement |
| Estructura y preparación del equipo de respuesta | Incident Response Team Structure and Readiness |

