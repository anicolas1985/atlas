# Protección · OSA en español

Protección: 7 áreas y 32 patrones.

Fuente: Open Security Architecture (https://www.opensecurityarchitecture.org/), licencia CC BY-SA 4.0. Ver [ATRIBUCION.md](ATRIBUCION.md).

Volver al [esqueleto](README.md) · [Fundamentos](fundamentos.md).

## CA-04 · Identidad y accesos

| Patrón | Nombre | Controles | Actualizado | Original |
|---|---|---|---|---|
| SP-010 | [Gestión de identidades](../../osa/patrones/SP-010/README.md) | 0 | 2026-02-06 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-010/) |
| SP-032 | [Autenticación moderna](../../osa/patrones/SP-032/README.md) | 33 | 2026-02-07 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-032/) |
| SP-033 | [Autenticación con passkeys](../../osa/patrones/SP-033/README.md) | 28 | 2026-02-07 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-033/) |
| SP-037 | [Gestión de usuarios privilegiados](../../osa/patrones/SP-037/README.md) | 33 | 2026-02-13 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-037/) |
| SP-044 | [Ciclo de vida de identidades SaaS](../../osa/patrones/SP-044/README.md) | 32 | 2026-02-13 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-044/) |

### SP-010 · Gestión de identidades

Arquitectura de los sistemas de gestión de identidades: desde el alta de una identidad hasta su baja, y cómo se establece la confianza en ella.

*Áreas clave no extraídas automáticamente. Ver la fuente original.*

### SP-032 · Autenticación moderna

Separa identidad, autenticación, autorización y gestión de sesión en componentes interoperables, con un proveedor de identidad como fuente única (OIDC, OAuth 2.0, JWT).

| Área de control (ES) | Original (EN) |
|---|---|
| Proveedor de identidad y servicios de directorio | Identity Provider and Directory Services |
| Arquitectura de tokens y seguridad criptográfica | Token Architecture and Cryptographic Security |
| Flujos OAuth 2.0 y autorización | OAuth 2.0 Flows and Authorisation |
| Gestión de sesiones y ciclo de vida de tokens | Session Management and Token Lifecycle |
| Federación y confianza entre dominios | Federation and Multi-Domain Trust |
| Auditoría, cumplimiento y monitoreo | Audit, Compliance, and Monitoring |
| Migración desde autenticación heredada | Migration from Legacy Authentication |

### SP-033 · Autenticación con passkeys

Usa FIDO2 (WebAuthn y CTAP2): la clave privada nunca sale del autenticador, así que no hay secretos compartidos y se resiste al phishing.

| Área de control (ES) | Original (EN) |
|---|---|
| Gestión de credenciales del autenticador | Authenticator Credential Management |
| Seguridad criptográfica y protección de claves | Cryptographic Assurance and Key Protection |
| Seguridad del registro y de la ceremonia | Registration and Ceremony Security |
| Ceremonia de autenticación y resistencia al phishing | Authentication Ceremony and Phishing Resistance |
| Políticas empresariales y acceso por niveles | Enterprise Policy and Tiered Access |
| Mecanismos de recuperación y respaldo | Recovery and Fallback Mechanisms |
| Auditoría y cumplimiento | Audit and Compliance |

### SP-037 · Gestión de usuarios privilegiados

Controla, monitorea y protege las cuentas con acceso elevado: administradores, root, DBA, roles cloud, cuentas de servicio y accesos de emergencia.

| Área de control (ES) | Original (EN) |
|---|---|
| Bóveda y ciclo de vida de credenciales | Credential Vaulting and Lifecycle Management |
| Acceso just-in-time y cero privilegios permanentes | Just-In-Time Access and Zero Standing Privileges |
| Intermediación, aislamiento y grabación de sesiones | Session Brokering, Isolation, and Recording |
| Gestión de cuentas de servicio y de aplicaciones | Service Account and Application Credential Management |
| Acceso de emergencia (break-glass) | Break-Glass and Emergency Access |
| Gobierno de accesos privilegiados y revisiones | Privileged Access Governance and Reviews |
| Acceso privilegiado en cloud e híbrido | Cloud and Hybrid Privileged Access |

### SP-044 · Ciclo de vida de identidades SaaS

Con decenas de aplicaciones SaaS, cada una con su propio almacén de identidades, centraliza altas, cambios de rol y bajas, con revisión periódica de accesos.

| Área de control (ES) | Original (EN) |
|---|---|
| Aprovisionamiento y alta automatizados | Automated Provisioning and Onboarding |
| Mapeo de permisos por rol | Role-Based Entitlement Mapping |
| Gobierno de accesos de contratistas y temporales | Contractor and Temporary Access Governance |
| Revisiones y recertificación de accesos | Access Reviews and Recertification |
| Desprovisionamiento y baja | Deprovisioning and Offboarding |
| Inventario y gobierno de aplicaciones SaaS | SaaS Application Inventory and Governance |
| Pista de auditoría y cumplimiento | Audit Trail and Compliance |

## CA-05 · Dispositivos y endpoints

| Patrón | Nombre | Controles | Actualizado | Original |
|---|---|---|---|---|
| SP-001 | [Módulo cliente](../../osa/patrones/SP-001/README.md) | 80 | 2026-02-06 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-001/) |
| SP-003 | [Privacidad en dispositivos móviles](../../osa/patrones/SP-003/README.md) | 0 | 2026-02-06 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-003/) |
| SP-006 | [Red inalámbrica privada](../../osa/patrones/SP-006/README.md) | 19 | 2026-02-06 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-006/) |
| SP-007 | [Hotspot inalámbrico público](../../osa/patrones/SP-007/README.md) | 17 | 2026-02-06 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-007/) |
| SP-024 | [Patrón iPhone](../../osa/patrones/SP-024/README.md) | 8 | 2026-02-06 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-024/) |

### SP-001 · Módulo cliente

Bloque base que encapsula los controles de seguridad de cualquier endpoint de usuario (escritorios, notebooks). Otros patrones lo referencian cuando aparece un cliente.

| Área de control (ES) | Original (EN) |
|---|---|
| Control de acceso y gestión de sesión | Access Control and Session Management |
| Gestión de configuración y hardening | Configuration Management and Hardening |
| Protección contra malware e integridad del software | Malware Protection and Software Integrity |
| Registro de auditoría y responsabilidad | Audit Logging and Accountability |
| Gestión de vulnerabilidades y parches | Vulnerability and Patch Management |
| Servicios criptográficos | Cryptographic Services |
| Preparación para respuesta a incidentes | Incident Response Readiness |

### SP-003 · Privacidad en dispositivos móviles

Riesgos de privacidad de los datos personales en dispositivos móviles, que salen del perímetro físico y se pierden o roban con facilidad.

*Áreas clave no extraídas automáticamente. Ver la fuente original.*

### SP-006 · Red inalámbrica privada

Red inalámbrica gestionada dentro de la organización, tratada como extensión de la LAN confiable. La radiofrecuencia introduce superficies de ataque que el cableado no tiene.

| Área de control (ES) | Original (EN) |
|---|---|
| Acceso inalámbrico y control de dispositivos | Wireless Access and Device Control |
| Autenticación e identidad de dispositivo | Authentication and Device Identity |
| Protección criptográfica | Cryptographic Protection |
| Monitoreo continuo y gestión de vulnerabilidades | Continuous Monitoring and Vulnerability Management |
| Respuesta a incidentes inalámbricos | Incident Response for Wireless Events |
| Concientización y formación en seguridad inalámbrica | Awareness and Training for Wireless Security |

### SP-007 · Hotspot inalámbrico público

Acceso corporativo desde redes inalámbricas que la organización no controla (hoteles, aeropuertos, cafés), tratadas como no confiables.

| Área de control (ES) | Original (EN) |
|---|---|
| Protección criptográfica de las comunicaciones | Cryptographic Protection of Communications |
| Monitoreo continuo y gestión de vulnerabilidades | Continuous Monitoring and Vulnerability Management |
| Respuesta a incidentes de acceso remoto | Incident Response for Remote Access Events |
| Formación para trabajadores remotos y móviles | Training for Remote and Mobile Workers |

### SP-024 · Patrón iPhone

Protege los datos corporativos en iOS (correo, documentos, credenciales VPN, tokens), sobre los controles independientes del dispositivo.

| Área de control (ES) | Original (EN) |
|---|---|
| Concientización para usuarios móviles | Security Awareness for Mobile Users |
| Criptografía y cifrado del dispositivo | Cryptography and Device Encryption |
| Control de aplicaciones y software | Application and Software Control |

## CA-06 · Redes e infraestructura

| Patrón | Nombre | Controles | Actualizado | Original |
|---|---|---|---|---|
| SP-016 | [Módulo DMZ](../../osa/patrones/SP-016/README.md) | 31 | 2026-02-06 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-016/) |
| SP-023 | [Sistemas de control industrial](../../osa/patrones/SP-023/README.md) | 37 | 2026-02-06 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-023/) |
| SP-015 | [Trabajo remoto seguro](../../osa/patrones/SP-015/README.md) | 25 | 2026-02-07 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-015/) |
| SP-017 | [Zona de red segura](../../osa/patrones/SP-017/README.md) | 23 | 2026-02-07 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-017/) |
| SP-029 | [Arquitectura Zero Trust](../../osa/patrones/SP-029/README.md) | 51 | 2026-02-06 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-029/) |

### SP-016 · Módulo DMZ

Zona buffer controlada entre la red interna y la internet. Toda conexión entrante termina en la DMZ, donde se inspecciona antes de llegar a sistemas internos.

| Área de control (ES) | Original (EN) |
|---|---|
| Control de flujo de información y de acceso | Information Flow and Access Control |
| Auditoría y registro integral | Comprehensive Audit and Logging |
| Hardening del sistema y gestión de vulnerabilidades | System Hardening and Vulnerability Management |
| Detección de contenido malicioso e intrusiones | Malicious Content and Intrusion Detection |
| Seguridad DNS | DNS Security |
| Resiliencia de red y seguridad de sesiones | Network Resilience and Session Security |
| Evaluación y remediación de seguridad | Security Assessment and Remediation |

### SP-023 · Sistemas de control industrial

Los sistemas de control industrial (SCADA, DCS, PLC, RTU, HMI) controlan procesos físicos. Un compromiso no solo pone en riesgo datos: puede tener consecuencias físicas.

| Área de control (ES) | Original (EN) |
|---|---|
| Segmentación de red y protección de límites | Network Segmentation and Boundary Protection |
| Control de acceso y privilegio mínimo | Access Control and Least Privilege |
| Gestión de configuración y de cambios | Configuration and Change Management |
| Seguridad física de la infraestructura de control | Physical Security of Control Infrastructure |
| Gestión de vulnerabilidades y parches | Vulnerability and Patch Management |
| Respuesta a incidentes ciberfísicos | Incident Response for Cyber-Physical Systems |
| Integridad del sistema y protección contra código malicioso | System Integrity and Malicious Code Protection |
| Monitoreo continuo y auditoría | Continuous Monitoring and Audit |
| Respaldo, recuperación y resiliencia | Backup, Recovery, and Resilience |

### SP-015 · Trabajo remoto seguro

Seguridad de la fuerza de trabajo que opera fuera del perímetro corporativo (home office, espacios compartidos, sitios de clientes, tránsito).

| Área de control (ES) | Original (EN) |
|---|---|
| Endurecimiento de endpoints y gestión de dispositivos | Endpoint Hardening and Device Management |
| BYOD y cumplimiento de dispositivos | BYOD and Device Compliance |
| Seguridad de red y túnel dividido | Network Security and Split Tunnelling |
| Seguridad de plataformas de colaboración | Collaboration Platform Security |
| Prevención de fuga de datos para trabajo remoto | Data Loss Prevention for Remote Workers |
| Identidad y acceso condicional | Identity and Conditional Access |

### SP-017 · Zona de red segura

Diseño de zonas de confianza con propiedades y controles definidos. La segmentación limita el movimiento lateral de un atacante tras el acceso inicial.

| Área de control (ES) | Original (EN) |
|---|---|
| Arquitectura de zonas y diseño de límites de confianza | Zone Architecture and Trust Boundary Design |
| Gestión de reglas de firewall y cumplimiento de políticas | Firewall Rule Management and Policy Enforcement |
| Microsegmentación y seguridad definida por software | Micro-Segmentation and Software-Defined Security |
| Control de acceso a la red y confianza en dispositivos | Network Access Control and Device Trust |
| Monitoreo de zonas y detección de anomalías | Zone Monitoring and Anomaly Detection |
| Clasificación de zonas y mapeo de flujos de datos | Zone Classification and Data Flow Mapping |
| Arquitectura de zonas cloud e híbrida | Cloud and Hybrid Zone Architecture |

### SP-029 · Arquitectura Zero Trust

Un punto de decisión evalúa cada solicitud por identidad, postura del dispositivo, contexto y riesgo; los puntos de aplicación ejecutan esa decisión. Sigue NIST SP 800-207.

| Área de control (ES) | Original (EN) |
|---|---|
| Verificación de identidad y autenticación continua | Identity Verification and Continuous Authentication |
| Aplicación de control de acceso y privilegio mínimo | Access Control and Least Privilege Enforcement |
| Segmentación de red y microsegmentación | Network Segmentation and Microsegmentation |
| Monitoreo continuo, análisis y puntaje de confianza | Continuous Monitoring, Analytics, and Trust Scoring |
| Confianza del dispositivo y postura del endpoint | Device Trust and Endpoint Posture |
| Protección y clasificación de datos | Data Protection and Classification |
| Arquitectura de decisión y aplicación de políticas | Policy Decision and Enforcement Architecture |
| Respuesta a incidentes y contención automatizada | Incident Response and Automated Containment |

## CA-07 · Aplicaciones y APIs

| Patrón | Nombre | Controles | Actualizado | Original |
|---|---|---|---|---|
| SP-004 | [Publicación y localización SOA](../../osa/patrones/SP-004/README.md) | 10 | 2026-02-06 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-004/) |
| SP-005 | [Consumo interno de servicios SOA](../../osa/patrones/SP-005/README.md) | 14 | 2026-02-06 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-005/) |
| SP-008 | [Servidor web público](../../osa/patrones/SP-008/README.md) | 38 | 2026-02-06 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-008/) |
| SP-012 | [Ciclo de desarrollo seguro](../../osa/patrones/SP-012/README.md) | 26 | 2026-02-07 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-012/) |
| SP-028 | [Pipeline DevOps seguro](../../osa/patrones/SP-028/README.md) | 49 | 2026-02-06 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-028/) |
| SP-030 | [Seguridad de APIs](../../osa/patrones/SP-030/README.md) | 47 | 2026-10-08 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-030/) |

### SP-004 · Publicación y localización SOA

Los registros de servicios publican endpoints y contratos. Si un atacante modifica una entrada, puede redirigir el tráfico hacia un servicio malicioso.

| Área de control (ES) | Original (EN) |
|---|---|
| Control de acceso al registro | Registry Access Control |
| Evaluación de seguridad y certificación | Security Assessment and Certification |
| Gestión de configuración y cambios | Configuration and Change Management |
| Principios de ciclo de vida e ingeniería | Lifecycle and Engineering Principles |

### SP-005 · Consumo interno de servicios SOA

La comunicación interna entre servicios suele asumir una confianza implícita peligrosa. Requiere autorización y autenticación en cada llamada.

| Área de control (ES) | Original (EN) |
|---|---|
| Control de acceso y autorización | Access Control and Authorisation |
| Autenticación y protección contra fuerza bruta | Authentication and Brute-Force Protection |
| Seguridad de transporte | Transport Security |
| Auditoría y validación de entradas | Audit and Input Validation |

### SP-008 · Servidor web público

El componente más expuesto de la infraestructura: recibe tráfico no confiable y, a menudo, consulta bases de datos e identidades internas.

| Área de control (ES) | Original (EN) |
|---|---|
| Control de acceso y gestión de sesión | Access Control and Session Management |
| Gestión de configuración y hardening | Configuration Management and Hardening |
| Auditoría y monitoreo | Audit and Monitoring |
| Continuidad y recuperación ante desastres | Continuity and Disaster Recovery |
| Desarrollo seguro e ingeniería | Secure Development and Engineering |
| Gestión de vulnerabilidades y riesgo | Vulnerability and Risk Management |
| Seguridad de comunicaciones y criptografía | Communications Security and Cryptography |

### SP-012 · Ciclo de desarrollo seguro

Integra actividades de seguridad en cada fase del desarrollo, desde los requisitos hasta el mantenimiento, para corregir debilidades cuando es más barato.

| Área de control (ES) | Original (EN) |
|---|---|
| Modelado de amenazas y diseño seguro | Threat Modelling and Secure Design |
| Estándares de codificación segura y formación | Secure Coding Standards and Developer Training |
| Análisis estático y revisión de código | Static Analysis and Code Review |
| Análisis de composición de software y cadena de suministro | Software Composition Analysis and Supply Chain |
| Análisis dinámico y pruebas de seguridad | Dynamic Analysis and Security Testing |
| Compuertas de seguridad y gestión de liberaciones | Security Gates and Release Management |
| Gestión de vulnerabilidades y mantenimiento | Vulnerability Management and Maintenance |

### SP-028 · Pipeline DevOps seguro

Controles de seguridad en cada etapa de CI/CD, desde el commit hasta el despliegue, con trazabilidad del origen de cada versión. Alineado con NIST SSDF y SLSA.

| Área de control (ES) | Original (EN) |
|---|---|
| Seguridad de la infraestructura del pipeline | Pipeline Infrastructure Security |
| Gobierno de código fuente y repositorio | Source Code & Repository Governance |
| Gestión de secretos y credenciales | Secrets & Credential Management |
| Integridad de la cadena de suministro de software | Software Supply Chain Integrity |
| Pruebas de seguridad automatizadas | Automated Security Testing |
| Integridad y procedencia de artefactos | Artifact Integrity & Provenance |
| Seguridad del despliegue y promoción entre ambientes | Deployment Security & Environment Promotion |
| Gobierno de infraestructura como código | Infrastructure as Code Governance |
| Auditoría, evidencia y automatización de cumplimiento | Audit, Evidence & Compliance Automation |
| Línea base de autenticación y autorización de aplicaciones | Application Authentication and Authorisation Baseline |
| Validación de entradas y codificación de salidas | Input Validation and Output Encoding |
| Registro estructurado de aplicaciones | Structured Application Logging |
| Endurecimiento de la seguridad de APIs | API Security Hardening |

### SP-030 · Seguridad de APIs

Cuatro capas alrededor de cada llamada a una API: gateway que autentica, control de autorización por objeto, validación de entradas y monitoreo de abuso. Trazado a OWASP API Security Top 10.

*Áreas clave no extraídas automáticamente. Ver la fuente original.*

## CA-08 · Datos e información

| Patrón | Nombre | Controles | Actualizado | Original |
|---|---|---|---|---|
| SP-013 | [Seguridad de datos](../../osa/patrones/SP-013/README.md) | 33 | 2026-02-06 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-013/) |
| SP-019 | [Intercambio seguro de archivos](../../osa/patrones/SP-019/README.md) | 25 | 2026-02-06 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-019/) |
| SP-020 | [TLS para transporte de correo](../../osa/patrones/SP-020/README.md) | 8 | 2026-02-06 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-020/) |
| SP-039 | [Cifrado del lado cliente y privacidad](../../osa/patrones/SP-039/README.md) | 28 | 2026-02-07 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-039/) |
| SP-040 | [Criptografía poscuántica](../../osa/patrones/SP-040/README.md) | 26 | 2026-02-09 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-040/) |

### SP-013 · Seguridad de datos

Marco para clasificar los datos según su sensibilidad y aplicar protección proporcional en cada etapa de su ciclo de vida.

| Área de control (ES) | Original (EN) |
|---|---|
| Aplicación del acceso y privilegio mínimo | Access Enforcement and Least Privilege |
| Clasificación y etiquetado de datos | Data Classification and Labelling |
| Control de flujo de información y de límites | Information Flow and Boundary Protection |
| Protección criptográfica | Cryptographic Protection |
| Gestión del ciclo de vida de medios | Media Lifecycle Management |
| Integridad y calidad de datos | Data Integrity and Quality |
| Evaluación de riesgo y privacidad | Risk Assessment and Privacy |

### SP-019 · Intercambio seguro de archivos

Compartir archivos confidenciales con socios, clientes o reguladores sin un sistema documental integrado, con cifrado y control de acceso.

| Área de control (ES) | Original (EN) |
|---|---|
| Gestión de cuentas y accesos | Account and Access Management |
| Protección criptográfica y seguridad de límites | Cryptographic Protection and Boundary Security |
| Pista de auditoría y monitoreo | Audit Trail and Monitoring |
| Evaluación de seguridad y gestión de cambios | Security Assessment and Change Management |
| Concientización y formación de usuarios | User Awareness and Training |
| Evaluación de riesgos y gestión de vulnerabilidades | Risk Assessment and Vulnerability Management |
| Respuesta a incidentes y continuidad | Incident Response and Continuity |

### SP-020 · TLS para transporte de correo

El correo viaja en claro por defecto y pasa por varios agentes de transferencia. Este patrón asegura el transporte entre pasarelas de correo.

| Área de control (ES) | Original (EN) |
|---|---|
| Cifrado en tránsito y estándares criptográficos | Transport Encryption and Cryptographic Standards |
| Autenticación de MTA y protección de límites | MTA Authentication and Boundary Protection |
| Control de flujo de información y de acceso | Information Flow and Access Control |

### SP-039 · Cifrado del lado cliente y privacidad

Invierte el modelo de confianza: el cliente cifra antes de enviar y el servidor guarda texto cifrado que no puede leer. La clave queda solo en manos del usuario.

| Área de control (ES) | Original (EN) |
|---|---|
| Separación de flujos de datos y aplicación de acceso | Data Flow Separation and Access Enforcement |
| Ingeniería de privacidad y minimización de datos | Privacy Engineering and Data Minimisation |
| Migración heredada y gestión de versiones | Legacy Migration and Version Management |
| Auditoría, cumplimiento y respuesta a incidentes | Audit, Compliance, and Incident Response |
| Seguridad del navegador e integridad del cliente | Browser Security and Client Integrity |

### SP-040 · Criptografía poscuántica

Reemplazo de algoritmos asimétricos vulnerables a computadoras cuánticas (RSA, ECDSA, ECDH) por ML-KEM, ML-DSA y SLH-DSA (FIPS 203, 204 y 205).

| Área de control (ES) | Original (EN) |
|---|---|
| Inventario y descubrimiento criptográfico | Cryptographic Inventory and Discovery |
| Arquitectura de agilidad criptográfica | Crypto Agility Architecture |
| Intercambio de claves post-cuántico | Post-Quantum Key Exchange |
| Firmas digitales post-cuánticas y PKI | Post-Quantum Digital Signatures and PKI |
| Migración de HSM y gestión de claves | HSM and Key Management Migration |
| Firma de código y firmware | Code and Firmware Signing |
| Garantía criptográfica de la cadena de suministro | Supply Chain Cryptographic Assurance |
| Planificación y gobierno de la migración | Migration Planning and Governance |
| Monitoreo, cumplimiento y diversidad de algoritmos | Monitoring, Compliance, and Algorithm Diversity |

## CA-09 · Cloud y plataformas

| Patrón | Nombre | Controles | Actualizado | Original |
|---|---|---|---|---|
| SP-002 | [Módulo servidor](../../osa/patrones/SP-002/README.md) | 90 | 2026-02-06 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-002/) |
| SP-011 | [Computación cloud](../../osa/patrones/SP-011/README.md) | 54 | 2026-02-06 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-011/) |

### SP-002 · Módulo servidor

Complemento del módulo cliente para cualquier servidor, sea físico, virtual o alojado en cloud. Otros patrones lo referencian cuando aparece un servidor.

| Área de control (ES) | Original (EN) |
|---|---|
| Control de acceso y gestión de privilegios | Access Control and Privilege Management |
| Auditoría, monitoreo y análisis | Audit Logging, Monitoring, and Analysis |
| Gestión de configuración y hardening de servidores | Configuration Management and Server Hardening |
| Protección física y ambiental | Physical and Environmental Protection |
| Gestión de vulnerabilidades y ciclo de parches | Vulnerability Management and Patch Lifecycle |
| Servicios criptográficos y comunicaciones seguras | Cryptographic Services and Secure Communications |
| Respuesta a incidentes y recuperación | Incident Response and Recovery |

### SP-011 · Computación cloud

Modelo de responsabilidad compartida: la seguridad se redistribuye entre el proveedor cloud y el cliente, sin desaparecer.

| Área de control (ES) | Original (EN) |
|---|---|
| Control de acceso y federación de identidad | Access Control and Identity Federation |
| Concientización en seguridad cloud | Security Awareness for Cloud |
| Monitoreo y evaluación continuos | Continuous Monitoring and Assessment |
| Gestión de configuración e infraestructura como código | Configuration Management and Infrastructure as Code |
| Identidad y autenticación | Identity and Authentication |
| Gestión de proveedores y servicios externos | Vendor Management and External Services |
| Protección de comunicaciones y datos | Communications Protection and Data Security |

## CA-10 · IA y agentes

| Patrón | Nombre | Controles | Actualizado | Original |
|---|---|---|---|---|
| SP-027 | [Uso seguro de LLM](../../osa/patrones/SP-027/README.md) | 26 | 2026-02-22 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-027/) |
| SP-045 | [Gobierno de IA e IA responsable](../../osa/patrones/SP-045/README.md) | 34 | 2026-02-13 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-045/) |
| SP-047 | [Frameworks seguros para agentes de IA](../../osa/patrones/SP-047/README.md) | 35 | 2026-03-09 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-047/) |
| SP-048 | [IA ofensiva y defensa ante deepfakes](../../osa/patrones/SP-048/README.md) | 21 | 2026-02-22 | [sitio](https://www.opensecurityarchitecture.org/patterns/sp-048/) |

### SP-027 · Uso seguro de LLM

Los LLM reciben lenguaje natural que no se puede validar formalmente y producen salidas probabilísticas. Introducen riesgos que el software tradicional no tiene.

| Área de control (ES) | Original (EN) |
|---|---|
| Clasificación de datos en contextos de LLM | Data Classification for LLM Contexts |
| Seguridad de prompts | Prompt Security |
| Jailbreaking y evasión de funciones de seguridad | Jailbreaking and Safety Feature Bypass |
| Validación de salidas y riesgo de alucinación | Output Validation and Hallucination Risk |
| Seguridad del proveedor y residencia de datos | Provider Security and Data Residency |
| Ataques de inferencia de privacidad en modelos ajustados | Privacy Inference Attacks on Fine-Tuned Models |
| Extracción de modelos y protección del prompt de sistema | Model Extraction and System Prompt Protection |
| Auditoría de interacciones con LLM | Audit of LLM Interactions |

### SP-045 · Gobierno de IA e IA responsable

Requisitos de gobierno de los sistemas de IA (datos de entrenamiento, explicabilidad, supervisión humana) que van más allá de la seguridad técnica.

| Área de control (ES) | Original (EN) |
|---|---|
| Establecimiento del sistema de gestión de IA | AI Management System Establishment |
| Gobierno de datos de entrenamiento | Training Data Governance |
| Gestión del ciclo de vida del modelo | Model Lifecycle Management |
| Transparencia y explicabilidad | Transparency and Explainability |
| Evaluación de riesgo e impacto de IA | AI Risk and Impact Assessment |
| Supervisión humana y anulación | Human Oversight and Override |
| Monitoreo de IA responsable | Responsible AI Monitoring |

### SP-047 · Frameworks seguros para agentes de IA

Controles que mantienen a los agentes autónomos dentro de sus límites cuando llaman herramientas y actúan por sí mismos. Cubre OWASP Top 10 para aplicaciones agénticas.

| Área de control (ES) | Original (EN) |
|---|---|
| Aislamiento de ejecución de agentes y endurecimiento del entorno | Agent Execution Isolation and Environment Hardening |
| Gobierno de registro de herramientas y plugins | Tool Registry and Plugin Governance |
| Arquitectura de guardrails | Guardrails Architecture |
| Seguridad del pipeline RAG y almacenes de datos | RAG Pipeline and Data Store Security |
| Comunicación y confianza multiagente | Multi-Agent Communication and Trust |
| Gobierno de costos, recursos y autonomía | Cost, Resource, and Autonomy Governance |
| Gestión del ciclo de vida y despliegue de agentes | Agent Lifecycle and Deployment Management |
| Respuesta a incidentes y contención de fallos de agentes | Agent Incident Response and Failure Containment |

### SP-048 · IA ofensiva y defensa ante deepfakes · **DRAFT** (borrador en el sitio)

Nuevo vector donde el atacante usa IA generativa (voz clonada, deepfakes, phishing automatizado) contra las personas de la organización. Patrón en borrador.

| Área de control (ES) | Original (EN) |
|---|---|
| Detección de deepfakes y verificación de autenticidad | Deepfake Detection and Content Authenticity Verification |
| Suplantación de ejecutivos y verificación de instrucciones de alto valor | Executive Impersonation and High-Value Instruction Verification |
| Detección de phishing generado por IA | AI-Generated Phishing Detection and Defence |
| Controles contra identidades sintéticas | Synthetic Identity Fraud Controls |
| Defensa contra clonación de voz y vishing | Voice Cloning and Vishing Defence |
| Inteligencia de amenazas adversarial con IA | Adversarial AI Threat Intelligence |
| Investigación de vulnerabilidades acelerada por IA | AI-Accelerated Vulnerability Research and Exploit Development |
| Controles de procedencia y divulgación de contenido de IA | Content Provenance and AI Disclosure Controls |

