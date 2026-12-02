# Patrones de ingeniería por capacidad

[Inicio](../../README.md) · [Engineering Hub](Engineering-Hub.md) · [Fuentes](Fuentes.md)

Al menos una referencia de escenario por cada capacidad (90; Seguridad de APIs tiene cuatro), no un catálogo exhaustivo de todos los escenarios posibles. Se conservan Dynamic Secrets y API REST. Los restantes 88 patrones contienen arquitectura, secuencia, flujos, datos sintéticos, puntos de validación, baseline semántico y casos no ejecutados. No son configuraciones productivas ni requisitos corporativos.

## 01. Gobierno y Riesgo

- **Arquitectura de Seguridad** · [Revisión de diseño mediante ADR](../../01.%20Gobierno%20y%20Riesgo/Arquitectura%20de%20Seguridad/Patrones/Revisi%C3%B3n%20de%20dise%C3%B1o%20mediante%20ADR/README.md)
- **Cumplimiento Regulatorio** · [Registro de aplicabilidad y evidencia](../../01.%20Gobierno%20y%20Riesgo/Cumplimiento%20Regulatorio/Patrones/Registro%20de%20aplicabilidad%20y%20evidencia/README.md)
- **Gestión de Riesgos** · [Tratamiento y aceptación de riesgo residual](../../01.%20Gobierno%20y%20Riesgo/Gesti%C3%B3n%20de%20Riesgos/Patrones/Tratamiento%20y%20aceptaci%C3%B3n%20de%20riesgo%20residual/README.md)
- **Gobierno de Seguridad** · [Decisión delegada y registro de autoridad](../../01.%20Gobierno%20y%20Riesgo/Gobierno%20de%20Seguridad/Patrones/Decisi%C3%B3n%20delegada%20y%20registro%20de%20autoridad/README.md)
- **Madurez de Capacidades** · [Evaluación basada en resultados observables](../../01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/README.md)
- **Métricas y Mediciones** · [Cobertura de telemetría con denominador verificable](../../01.%20Gobierno%20y%20Riesgo/M%C3%A9tricas%20y%20Mediciones/Patrones/Cobertura%20de%20telemetr%C3%ADa%20con%20denominador%20verificable/README.md)

## 02. Personas y Concientización

- **Concientización** · [Simulación autorizada y reporte seguro](../../02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/README.md)
- **Formación Técnica** · [Laboratorio de hardening con rúbrica](../../02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/README.md)
- **Riesgo Humano** · [Intervención proporcional con revisión humana](../../02.%20Personas%20y%20Concientizaci%C3%B3n/Riesgo%20Humano/Patrones/Intervenci%C3%B3n%20proporcional%20con%20revisi%C3%B3n%20humana/README.md)
- **Security Champions** · [Escalamiento de hallazgo de producto](../../02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/README.md)

## 03. Seguridad de Terceros

- **Evaluación de Proveedores** · [Due diligence de SaaS crítico](../../03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/README.md)
- **Riesgo de Terceros** · [Mapa de dependencia y concentración](../../03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/README.md)
- **Seguridad Contractual** · [Requisitos de seguridad en contratación](../../03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/README.md)
- **Servicios Externalizados** · [Gestión de incidente de proveedor](../../03.%20Seguridad%20de%20Terceros/Servicios%20Externalizados/Patrones/Gesti%C3%B3n%20de%20incidente%20de%20proveedor/README.md)

## 04. Identidades y Accesos

- **Accesos Just-in-Time** · [Concesión de rol con revocación efectiva](../../04.%20Identidades%20y%20Accesos/Accesos%20Just-in-Time/Patrones/Concesi%C3%B3n%20de%20rol%20con%20revocaci%C3%B3n%20efectiva/README.md)
- **Accesos Privilegiados** · [Sesión administrativa intermediada por PAM](../../04.%20Identidades%20y%20Accesos/Accesos%20Privilegiados/Patrones/Sesi%C3%B3n%20administrativa%20intermediada%20por%20PAM/README.md)
- **Autenticación** · [Passkeys WebAuthn resistentes a phishing](../../04.%20Identidades%20y%20Accesos/Autenticaci%C3%B3n/Patrones/Passkeys%20WebAuthn%20resistentes%20a%20phishing/README.md)
- **Autorización** · [Autorización por objeto y tenant](../../04.%20Identidades%20y%20Accesos/Autorizaci%C3%B3n/Patrones/Autorizaci%C3%B3n%20por%20objeto%20y%20tenant/README.md)
- **Federación de Identidades** · [Federación OIDC por emisor y cliente](../../04.%20Identidades%20y%20Accesos/Federaci%C3%B3n%20de%20Identidades/Patrones/Federaci%C3%B3n%20OIDC%20por%20emisor%20y%20cliente/README.md)
- **Gestión de Identidades** · [Aprovisionamiento y baja SCIM](../../04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Identidades/Patrones/Aprovisionamiento%20y%20baja%20SCIM/README.md)
- **Gestión de Secretos** · [Dynamic Secrets](../../04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/README.md)
- **Identidades No Humanas** · [Identidad de workload con SVID](../../04.%20Identidades%20y%20Accesos/Identidades%20No%20Humanas/Patrones/Identidad%20de%20workload%20con%20SVID/README.md)
- **Zero Trust** · [Acceso contextual por recurso](../../04.%20Identidades%20y%20Accesos/Zero%20Trust/Patrones/Acceso%20contextual%20por%20recurso/README.md)

## 05. Dispositivos y Endpoints

- **BYOD** · [Acceso a aplicación mediante contenedor administrado](../../05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/README.md)
- **Dispositivos Móviles** · [Acceso móvil condicionado por postura e integridad](../../05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/README.md)
- **Gestión de Parches** · [Despliegue controlado y retest](../../05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/README.md)
- **Hardening** · [Baseline de sistema operativo con verificación de drift](../../05.%20Dispositivos%20y%20Endpoints/Hardening/Patrones/Baseline%20de%20sistema%20operativo%20con%20verificaci%C3%B3n%20de%20drift/README.md)
- **Protección de Endpoints** · [Detección y aislamiento autorizado](../../05.%20Dispositivos%20y%20Endpoints/Protecci%C3%B3n%20de%20Endpoints/Patrones/Detecci%C3%B3n%20y%20aislamiento%20autorizado/README.md)

## 06. Redes e Infraestructura

- **Acceso Remoto** · [ZTNA hacia aplicación privada](../../06.%20Redes%20e%20Infraestructura/Acceso%20Remoto/Patrones/ZTNA%20hacia%20aplicaci%C3%B3n%20privada/README.md)
- **Comunicaciones Seguras** · [TLS 1.3 con validación de nombre](../../06.%20Redes%20e%20Infraestructura/Comunicaciones%20Seguras/Patrones/TLS%201.3%20con%20validaci%C3%B3n%20de%20nombre/README.md)
- **Microsegmentación** · [Política este-oeste por identidad de workload](../../06.%20Redes%20e%20Infraestructura/Microsegmentaci%C3%B3n/Patrones/Pol%C3%ADtica%20este-oeste%20por%20identidad%20de%20workload/README.md)
- **Protección DDoS** · [Cuotas de costo en borde y aplicación](../../06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/README.md)
- **Segmentación** · [Firewall entre zona de aplicación y datos](../../06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/README.md)
- **Seguridad DNS** · [Resolver administrado y validación DNSSEC](../../06.%20Redes%20e%20Infraestructura/Seguridad%20DNS/Patrones/Resolver%20administrado%20y%20validaci%C3%B3n%20DNSSEC/README.md)
- **Seguridad Perimetral** · [Publicación de servicio mediante proxy de borde](../../06.%20Redes%20e%20Infraestructura/Seguridad%20Perimetral/Patrones/Publicaci%C3%B3n%20de%20servicio%20mediante%20proxy%20de%20borde/README.md)

## 07. Product Security y DevSecOps

- **Gestión de Dependencias** · [SBOM y evaluación de dependencia transitiva](../../07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/README.md)
- **Gestión de Variables** · [Separación de configuración y secretos](../../07.%20Product%20Security%20y%20DevSecOps/Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/README.md)
- **Secure SDLC** · [Promoción de release por evidencia](../../07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/README.md)
- **Secure by Design** · [Revisión de nuevo flujo de datos sensibles](../../07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/README.md)
- **Security Gates** · [Evaluación de política con excepciones acotadas](../../07.%20Product%20Security%20y%20DevSecOps/Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/README.md)
- **Security Testing** · [Prueba reproducible de autorización de objeto](../../07.%20Product%20Security%20y%20DevSecOps/Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/README.md)
- **Seguridad de APIs** · [API REST](../../07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/README.md) · [API servicio a servicio](../../07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/README.md) · [Autorización por función](../../07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/README.md) · [Consumo seguro de APIs externas](../../07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/README.md)
- **Seguridad de Aplicaciones** · [Validación en servidor y consultas parametrizadas](../../07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/README.md)
- **Seguridad de Artefactos** · [Firma y verificación por digest](../../07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/README.md)
- **Seguridad de Pipelines** · [Runner aislado e identidad efímera de despliegue](../../07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/README.md)
- **Seguridad de Repositorios Git** · [Pull request protegido y revisión independiente](../../07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/README.md)
- **Software Supply Chain** · [Verificación de provenance de build](../../07.%20Product%20Security%20y%20DevSecOps/Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/README.md)
- **Threat Modeling** · [DFD y amenazas por límite de confianza](../../07.%20Product%20Security%20y%20DevSecOps/Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/README.md)

## 08. Protección de Datos

- **Certificados Digitales** · [Emisión y renovación ACME](../../08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/README.md)
- **Cifrado** · [Envelope encryption con clave administrada](../../08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/README.md)
- **Clasificación de Información** · [Etiquetado y control de transferencia](../../08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/README.md)
- **Gestión de Claves** · [Separación de roles de administración y uso](../../08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/README.md)
- **Prevención de Fuga de Datos** · [DLP por clasificación en canal de salida](../../08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/README.md)
- **Privacidad** · [Eliminación por propósito y retención](../../08.%20Protecci%C3%B3n%20de%20Datos/Privacidad/Patrones/Eliminaci%C3%B3n%20por%20prop%C3%B3sito%20y%20retenci%C3%B3n/README.md)
- **Seguridad de Bases de Datos** · [Roles separados y consultas parametrizadas](../../08.%20Protecci%C3%B3n%20de%20Datos/Seguridad%20de%20Bases%20de%20Datos/Patrones/Roles%20separados%20y%20consultas%20parametrizadas/README.md)
- **Tokenización** · [Bóveda reversible con permiso de destokenización](../../08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/README.md)

## 09. Cloud y Plataformas

- **Cloud Landing Zones** · [Guardrail organizacional de creación de recursos](../../09.%20Cloud%20y%20Plataformas/Cloud%20Landing%20Zones/Patrones/Guardrail%20organizacional%20de%20creaci%C3%B3n%20de%20recursos/README.md)
- **Cloud Security Posture** · [Detección de drift y verificación de cierre](../../09.%20Cloud%20y%20Plataformas/Cloud%20Security%20Posture/Patrones/Detecci%C3%B3n%20de%20drift%20y%20verificaci%C3%B3n%20de%20cierre/README.md)
- **Infrastructure as Code** · [Plan revisado y aplicación por identidad separada](../../09.%20Cloud%20y%20Plataformas/Infrastructure%20as%20Code/Patrones/Plan%20revisado%20y%20aplicaci%C3%B3n%20por%20identidad%20separada/README.md)
- **Kubernetes** · [NetworkPolicy default-deny y RBAC por namespace](../../09.%20Cloud%20y%20Plataformas/Kubernetes/Patrones/NetworkPolicy%20default-deny%20y%20RBAC%20por%20namespace/README.md)
- **Policy as Code** · [Política declarativa de admisión](../../09.%20Cloud%20y%20Plataformas/Policy%20as%20Code/Patrones/Pol%C3%ADtica%20declarativa%20de%20admisi%C3%B3n/README.md)
- **Seguridad de Contenedores** · [Admisión de pod con perfil restringido](../../09.%20Cloud%20y%20Plataformas/Seguridad%20de%20Contenedores/Patrones/Admisi%C3%B3n%20de%20pod%20con%20perfil%20restringido/README.md)
- **Serverless** · [Función por evento con permisos acotados](../../09.%20Cloud%20y%20Plataformas/Serverless/Patrones/Funci%C3%B3n%20por%20evento%20con%20permisos%20acotados/README.md)
- **Servicios Gestionados** · [Responsabilidad compartida en almacenamiento](../../09.%20Cloud%20y%20Plataformas/Servicios%20Gestionados/Patrones/Responsabilidad%20compartida%20en%20almacenamiento/README.md)
- **Virtualización** · [Plano de administración segregado](../../09.%20Cloud%20y%20Plataformas/Virtualizaci%C3%B3n/Patrones/Plano%20de%20administraci%C3%B3n%20segregado/README.md)

## 10. Inteligencia Artificial

- **AI Supply Chain** · [Verificación de modelo antes de carga](../../10.%20Inteligencia%20Artificial/AI%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20modelo%20antes%20de%20carga/README.md)
- **Gobierno de IA** · [Evaluación y autorización de caso de uso](../../10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Evaluaci%C3%B3n%20y%20autorizaci%C3%B3n%20de%20caso%20de%20uso/README.md)
- **Protección de Modelos y Datos** · [Dataset versionado con control de integridad](../../10.%20Inteligencia%20Artificial/Protecci%C3%B3n%20de%20Modelos%20y%20Datos/Patrones/Dataset%20versionado%20con%20control%20de%20integridad/README.md)
- **Seguridad de Agentes** · [Broker de herramientas con autorización por acción](../../10.%20Inteligencia%20Artificial/Seguridad%20de%20Agentes/Patrones/Broker%20de%20herramientas%20con%20autorizaci%C3%B3n%20por%20acci%C3%B3n/README.md)
- **Seguridad de LLM** · [RAG con separación de instrucciones y datos](../../10.%20Inteligencia%20Artificial/Seguridad%20de%20LLM/Patrones/RAG%20con%20separaci%C3%B3n%20de%20instrucciones%20y%20datos/README.md)
- **Seguridad de MCP** · [Servidor MCP con herramientas de lectura acotadas](../../10.%20Inteligencia%20Artificial/Seguridad%20de%20MCP/Patrones/Servidor%20MCP%20con%20herramientas%20de%20lectura%20acotadas/README.md)

## 11. Operaciones de Seguridad

- **Attack Surface Management** · [Descubrimiento pasivo y asignación de propietario](../../11.%20Operaciones%20de%20Seguridad/Attack%20Surface%20Management/Patrones/Descubrimiento%20pasivo%20y%20asignaci%C3%B3n%20de%20propietario/README.md)
- **Detection Engineering** · [Detección de fallos repetidos con contexto](../../11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/README.md)
- **Gestión de Vulnerabilidades** · [Priorización por exposición y explotación](../../11.%20Operaciones%20de%20Seguridad/Gesti%C3%B3n%20de%20Vulnerabilidades/Patrones/Priorizaci%C3%B3n%20por%20exposici%C3%B3n%20y%20explotaci%C3%B3n/README.md)
- **Offensive Security** · [Ejercicio defensivo con reglas de alcance](../../11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/README.md)
- **SIEM** · [Ingesta normalizada y detección de pérdida de fuente](../../11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/README.md)
- **SOAR** · [Contención con aprobación e idempotencia](../../11.%20Operaciones%20de%20Seguridad/SOAR/Patrones/Contenci%C3%B3n%20con%20aprobaci%C3%B3n%20e%20idempotencia/README.md)
- **SOC** · [Triage y escalamiento de alerta](../../11.%20Operaciones%20de%20Seguridad/SOC/Patrones/Triage%20y%20escalamiento%20de%20alerta/README.md)
- **Threat Hunting** · [Búsqueda reproducible de actividad anómala](../../11.%20Operaciones%20de%20Seguridad/Threat%20Hunting/Patrones/B%C3%BAsqueda%20reproducible%20de%20actividad%20an%C3%B3mala/README.md)
- **Threat Intelligence** · [IOC con procedencia y expiración](../../11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/README.md)

## 12. Respuesta a Incidentes

- **Análisis Forense** · [Adquisición y análisis de copia verificada](../../12.%20Respuesta%20a%20Incidentes/An%C3%A1lisis%20Forense/Patrones/Adquisici%C3%B3n%20y%20an%C3%A1lisis%20de%20copia%20verificada/README.md)
- **Contención y Erradicación** · [Aislamiento reversible y verificación](../../12.%20Respuesta%20a%20Incidentes/Contenci%C3%B3n%20y%20Erradicaci%C3%B3n/Patrones/Aislamiento%20reversible%20y%20verificaci%C3%B3n/README.md)
- **Gestión de Crisis** · [Comité de crisis y comunicaciones alternativas](../../12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Crisis/Patrones/Comit%C3%A9%20de%20crisis%20y%20comunicaciones%20alternativas/README.md)
- **Gestión de Evidencias** · [Cadena de custodia con hash y acceso registrado](../../12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/README.md)
- **Gestión de Incidentes** · [Declaración y coordinación de incidente](../../12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Incidentes/Patrones/Declaraci%C3%B3n%20y%20coordinaci%C3%B3n%20de%20incidente/README.md)

## 13. Resiliencia y Recuperación

- **Backup y Restauración** · [Copia segregada y prueba de restauración](../../13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Backup%20y%20Restauraci%C3%B3n/Patrones/Copia%20segregada%20y%20prueba%20de%20restauraci%C3%B3n/README.md)
- **Continuidad del Negocio** · [Operación degradada derivada de BIA](../../13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/README.md)
- **Disaster Recovery** · [Restauración ordenada por dependencias](../../13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/README.md)
- **Pruebas de Resiliencia** · [Ejercicio de falla de dependencia con criterios medibles](../../13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Pruebas%20de%20Resiliencia/Patrones/Ejercicio%20de%20falla%20de%20dependencia%20con%20criterios%20medibles/README.md)
- **Resiliencia ante Ransomware** · [Recuperación limpia con credenciales independientes](../../13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/README.md)
