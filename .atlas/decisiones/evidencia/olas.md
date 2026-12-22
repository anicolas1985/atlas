# Olas de rigor (una por dominio)

Formato: `## Ola N · Dominio` seguido de una línea por patrón: `- ruta del patrón | puntaje | dependencias`. Orden de patrones: puntaje descendente. Generado desde [brechas.json](brechas.json); detalle y decisiones en [ranking.md](ranking.md). Estado: propuesta pendiente de aprobación.

## Ola 1 · 07. Product Security y DevSecOps

- patrones: 15
- 07. Product Security y DevSecOps/Seguridad de Aplicaciones/Patrones/Validación en servidor y consultas parametrizadas | 23 | —
- 07. Product Security y DevSecOps/Gestión de Dependencias/Patrones/SBOM y evaluación de dependencia transitiva | 22 | —
- 07. Product Security y DevSecOps/Seguridad de APIs/Patrones/API servicio a servicio | 21.5 | 04
- 07. Product Security y DevSecOps/Seguridad de Pipelines/Patrones/Runner aislado e identidad efímera de despliegue | 21.5 | —
- 07. Product Security y DevSecOps/Gestión de Variables/Patrones/Separación de configuración y secretos | 21.5 | —
- 07. Product Security y DevSecOps/Threat Modeling/Patrones/DFD y amenazas por límite de confianza | 19 | —
- 07. Product Security y DevSecOps/Seguridad de Artefactos/Patrones/Firma y verificación por digest | 19 | —
- 07. Product Security y DevSecOps/Secure SDLC/Patrones/Promoción de release por evidencia | 19 | —
- 07. Product Security y DevSecOps/Secure by Design/Patrones/Revisión de nuevo flujo de datos sensibles | 19 | —
- 07. Product Security y DevSecOps/Seguridad de Repositorios Git/Patrones/Pull request protegido y revisión independiente | 18.5 | —
- 07. Product Security y DevSecOps/Security Testing/Patrones/Prueba reproducible de autorización de objeto | 17.5 | —
- 07. Product Security y DevSecOps/Security Gates/Patrones/Evaluación de política con excepciones acotadas | 16 | —
- 07. Product Security y DevSecOps/Software Supply Chain/Patrones/Verificación de provenance de build | 16 | —
- 07. Product Security y DevSecOps/Seguridad de APIs/Patrones/Consumo seguro de APIs externas | 12 | 03
- 07. Product Security y DevSecOps/Seguridad de APIs/Patrones/Autorización por función | 7.5 | —

## Ola 2 · 04. Identidades y Accesos

- patrones: 9
- 04. Identidades y Accesos/Zero Trust/Patrones/Acceso contextual por recurso | 36.5 | 05,10
- 04. Identidades y Accesos/Federación de Identidades/Patrones/Federación OIDC por emisor y cliente | 30 | —
- 04. Identidades y Accesos/Accesos Privilegiados/Patrones/Sesión administrativa intermediada por PAM | 26 | —
- 04. Identidades y Accesos/Identidades No Humanas/Patrones/Identidad de workload con SVID | 25.5 | 07
- 04. Identidades y Accesos/Accesos Just-in-Time/Patrones/Concesión de rol con revocación efectiva | 24.5 | —
- 04. Identidades y Accesos/Gestión de Secretos/Patrones/Dynamic Secrets | 24.5 | —
- 04. Identidades y Accesos/Autenticación/Patrones/Passkeys WebAuthn resistentes a phishing | 23 | —
- 04. Identidades y Accesos/Gestión de Identidades/Patrones/Aprovisionamiento y baja SCIM | 21.5 | —
- 04. Identidades y Accesos/Autorización/Patrones/Autorización por objeto y tenant | 20.5 | 07,08

## Ola 3 · 10. Inteligencia Artificial

- patrones: 7
- 10. Inteligencia Artificial/Seguridad de MCP/Patrones/Servidor MCP con herramientas de lectura acotadas | 29.5 | 04
- 10. Inteligencia Artificial/Gobierno de IA/Patrones/Gobernanza de IA y IA responsable | 24.5 | —
- 10. Inteligencia Artificial/Seguridad de LLM/Patrones/RAG con separación de instrucciones y datos | 24.5 | —
- 10. Inteligencia Artificial/Seguridad de Agentes/Patrones/Broker de herramientas con autorización por acción | 19 | —
- 10. Inteligencia Artificial/Protección de Modelos y Datos/Patrones/Dataset versionado con control de integridad | 19 | —
- 10. Inteligencia Artificial/AI Supply Chain/Patrones/Verificación de modelo antes de carga | 19 | —
- 10. Inteligencia Artificial/Gobierno de IA/Patrones/Evaluación y autorización de caso de uso | 18.5 | 01

## Ola 4 · 05. Dispositivos y Endpoints

- patrones: 5
- 05. Dispositivos y Endpoints/Gestión de Parches/Patrones/Despliegue controlado y retest | 26 | —
- 05. Dispositivos y Endpoints/Dispositivos Móviles/Patrones/Acceso móvil condicionado por postura e integridad | 23 | 04
- 05. Dispositivos y Endpoints/Hardening/Patrones/Baseline de sistema operativo con verificación de drift | 22 | —
- 05. Dispositivos y Endpoints/BYOD/Patrones/Acceso a aplicación mediante contenedor administrado | 21.5 | —
- 05. Dispositivos y Endpoints/Protección de Endpoints/Patrones/Detección y aislamiento autorizado | 16 | —

## Ola 5 · 06. Redes e Infraestructura

- patrones: 7
- 06. Redes e Infraestructura/Acceso Remoto/Patrones/ZTNA hacia aplicación privada | 24.5 | —
- 06. Redes e Infraestructura/Protección DDoS/Patrones/Cuotas de costo en borde y aplicación | 22 | —
- 06. Redes e Infraestructura/Seguridad DNS/Patrones/Resolver administrado y validación DNSSEC | 21.5 | —
- 06. Redes e Infraestructura/Seguridad Perimetral/Patrones/Publicación de servicio mediante proxy de borde | 19 | —
- 06. Redes e Infraestructura/Comunicaciones Seguras/Patrones/TLS 1.3 con validación de nombre | 19 | 07
- 06. Redes e Infraestructura/Segmentación/Patrones/Firewall entre zona de aplicación y datos | 18.5 | —
- 06. Redes e Infraestructura/Microsegmentación/Patrones/Política este-oeste por identidad de workload | 16 | 09

## Ola 6 · 02. Personas y Concientización

- patrones: 4
- 02. Personas y Concientización/Formación Técnica/Patrones/Laboratorio de hardening con rúbrica | 22 | —
- 02. Personas y Concientización/Security Champions/Patrones/Escalamiento de hallazgo de producto | 19 | 11
- 02. Personas y Concientización/Riesgo Humano/Patrones/Intervención proporcional con revisión humana | 19 | —
- 02. Personas y Concientización/Concientización/Patrones/Simulación autorizada y reporte seguro | 19 | —

## Ola 7 · 03. Seguridad de Terceros

- patrones: 4
- 03. Seguridad de Terceros/Evaluación de Proveedores/Patrones/Due diligence de SaaS crítico | 19 | 07
- 03. Seguridad de Terceros/Servicios Externalizados/Patrones/Gestión de incidente de proveedor | 19 | 12
- 03. Seguridad de Terceros/Riesgo de Terceros/Patrones/Mapa de dependencia y concentración | 19 | 13
- 03. Seguridad de Terceros/Seguridad Contractual/Patrones/Requisitos de seguridad en contratación | 19 | —

## Ola 8 · 09. Cloud y Plataformas

- patrones: 9
- 09. Cloud y Plataformas/Infrastructure as Code/Patrones/Plan revisado y aplicación por identidad separada | 24.5 | —
- 09. Cloud y Plataformas/Kubernetes/Patrones/NetworkPolicy default-deny y RBAC por namespace | 23.5 | 06
- 09. Cloud y Plataformas/Serverless/Patrones/Función por evento con permisos acotados | 20 | —
- 09. Cloud y Plataformas/Seguridad de Contenedores/Patrones/Admisión de pod con perfil restringido | 19 | —
- 09. Cloud y Plataformas/Cloud Security Posture/Patrones/Detección de drift y verificación de cierre | 19 | —
- 09. Cloud y Plataformas/Virtualización/Patrones/Plano de administración segregado | 18.5 | 13
- 09. Cloud y Plataformas/Cloud Landing Zones/Patrones/Guardrail organizacional de creación de recursos | 16 | —
- 09. Cloud y Plataformas/Policy as Code/Patrones/Política declarativa de admisión | 16 | —
- 09. Cloud y Plataformas/Servicios Gestionados/Patrones/Responsabilidad compartida en almacenamiento | 14.5 | —

## Ola 9 · 01. Gobierno y Riesgo

- patrones: 6
- 01. Gobierno y Riesgo/Gestión de Riesgos/Patrones/Tratamiento y aceptación de riesgo residual | 22 | —
- 01. Gobierno y Riesgo/Madurez de Capacidades/Patrones/Evaluación basada en resultados observables | 20.5 | —
- 01. Gobierno y Riesgo/Métricas y Mediciones/Patrones/Cobertura de telemetría con denominador verificable | 19 | —
- 01. Gobierno y Riesgo/Gobierno de Seguridad/Patrones/Decisión delegada y registro de autoridad | 19 | —
- 01. Gobierno y Riesgo/Arquitectura de Seguridad/Patrones/Revisión de diseño mediante ADR | 19 | —
- 01. Gobierno y Riesgo/Cumplimiento Regulatorio/Patrones/Registro de aplicabilidad y evidencia | 12.5 | 10

## Ola 10 · 08. Protección de Datos

- patrones: 8
- 08. Protección de Datos/Cifrado/Patrones/Envelope encryption con clave administrada | 21.5 | —
- 08. Protección de Datos/Prevención de Fuga de Datos/Patrones/DLP por clasificación en canal de salida | 19 | —
- 08. Protección de Datos/Privacidad/Patrones/Eliminación por propósito y retención | 19 | —
- 08. Protección de Datos/Certificados Digitales/Patrones/Emisión y renovación ACME | 19 | —
- 08. Protección de Datos/Clasificación de Información/Patrones/Etiquetado y control de transferencia | 19 | —
- 08. Protección de Datos/Gestión de Claves/Patrones/Separación de roles de administración y uso | 19 | —
- 08. Protección de Datos/Tokenización/Patrones/Bóveda reversible con permiso de destokenización | 16 | —
- 08. Protección de Datos/Seguridad de Bases de Datos/Patrones/Roles separados y consultas parametrizadas | 16 | 04,07

## Ola 11 · 11. Operaciones de Seguridad

- patrones: 9
- 11. Operaciones de Seguridad/Threat Hunting/Patrones/Búsqueda reproducible de actividad anómala | 22 | —
- 11. Operaciones de Seguridad/Gestión de Vulnerabilidades/Patrones/Priorización por exposición y explotación | 22 | —
- 11. Operaciones de Seguridad/SOAR/Patrones/Contención con aprobación e idempotencia | 20.5 | —
- 11. Operaciones de Seguridad/Attack Surface Management/Patrones/Descubrimiento pasivo y asignación de propietario | 19 | —
- 11. Operaciones de Seguridad/Detection Engineering/Patrones/Detección de fallos repetidos con contexto | 19 | —
- 11. Operaciones de Seguridad/Threat Intelligence/Patrones/IOC con procedencia y expiración | 19 | —
- 11. Operaciones de Seguridad/SIEM/Patrones/Ingesta normalizada y detección de pérdida de fuente | 19 | —
- 11. Operaciones de Seguridad/Offensive Security/Patrones/Ejercicio defensivo con reglas de alcance | 14 | —
- 11. Operaciones de Seguridad/SOC/Patrones/Triage y escalamiento de alerta | 12 | 02,12

## Ola 12 · 13. Resiliencia y Recuperación

- patrones: 5
- 13. Resiliencia y Recuperación/Disaster Recovery/Patrones/Restauración ordenada por dependencias | 23 | —
- 13. Resiliencia y Recuperación/Pruebas de Resiliencia/Patrones/Ejercicio de falla de dependencia con criterios medibles | 17.5 | 03
- 13. Resiliencia y Recuperación/Backup y Restauración/Patrones/Copia segregada y prueba de restauración | 16 | —
- 13. Resiliencia y Recuperación/Continuidad del Negocio/Patrones/Operación degradada derivada de BIA | 16 | —
- 13. Resiliencia y Recuperación/Resiliencia ante Ransomware/Patrones/Recuperación limpia con credenciales independientes | 16 | 09,12

## Ola 13 · 12. Respuesta a Incidentes

- patrones: 5
- 12. Respuesta a Incidentes/Gestión de Evidencias/Patrones/Cadena de custodia con hash y acceso registrado | 18.5 | —
- 12. Respuesta a Incidentes/Contención y Erradicación/Patrones/Aislamiento reversible y verificación | 17.5 | 13
- 12. Respuesta a Incidentes/Análisis Forense/Patrones/Adquisición y análisis de copia verificada | 16 | —
- 12. Respuesta a Incidentes/Gestión de Crisis/Patrones/Comité de crisis y comunicaciones alternativas | 16 | —
- 12. Respuesta a Incidentes/Gestión de Incidentes/Patrones/Declaración y coordinación de incidente | 16 | 03,11
