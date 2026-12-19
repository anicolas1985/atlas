![ATLAS — Advanced Technical Library for Architecture and Security](.atlas/visual/hero.svg)

[Cómo usar ATLAS como servidor MCP en Codex](Explorar/MCP.md)

<div align="center">

**SECURITY ARCHITECTURE · SECURITY ENGINEERING · KNOWLEDGE AS CODE**

SAE · En Construcción · Biblioteca privada de referencia

</div>

| [Explorar conocimiento](Explorar/README.md) | [Catálogo de patrones](Patrones/README.md) | [Arquitectura e ingeniería](#architecture--engineering-hub) |
|:---:|:---:|:---:|

ATLAS reúne arquitectura, capacidades, patrones y artefactos de ingeniería de seguridad en una biblioteca navegable, versionada y trazable. Su contenido orienta el diseño; no constituye normativa autónoma.

[Explorar el grafo en 2D y 3D](Explorar/ATLAS.html) · [Vista previa de los 13 dominios en 3D](Explorar/ATLAS.png) · [Consultar ATLAS con un agente o una skill](.atlas/feature-02/retrieval/README.md)

## Estado de la biblioteca

- **94 patrones** en 13 dominios y 90 capacidades; todos con análisis propio (relato, STRIDE, parametría con riesgo laxo/estricto, casos de prueba con pasos y política como código). Ninguno queda en borrador estructural.
- Marcos: NIST SP 800-53 Rev. 5 (contrastado con el catálogo OSCAL 5.2.0) y OWASP API Security 2023 donde aplica. OWASP LLM Top 10 no está contrastado.
- Todo es **propuesto, con datos sintéticos y sin pruebas ejecutadas** en entornos reales; los valores recomendados son criterio de ingeniería, no medición.
- Los diagramas Mermaid se generan desde JSON (`.atlas/visual/`) y se verificaron con un renderizador local; el render en GitHub no se ha comprobado.
- Diagramas de arquitectura: cada uno de los 94 patrones tiene sus propias zonas, componentes, tres vistas y un diagrama de secuencia derivado, con el detalle de cada flujo (estilo arquitectura real). Ver `.atlas/visual/Estandar-de-diagramas.md`.

## Explorar por dominio

**Security Capability Map** · Seleccioná una tarjeta para ingresar al dominio.

| | |
|:---:|:---:|
| [![Gobierno y Riesgo](.atlas/visual/domain-01.svg)](01.%20Gobierno%20y%20Riesgo/README.md) | [![Personas y Concientización](.atlas/visual/domain-02.svg)](02.%20Personas%20y%20Concientizaci%C3%B3n/README.md) |
| [![Seguridad de Terceros](.atlas/visual/domain-03.svg)](03.%20Seguridad%20de%20Terceros/README.md) | [![Identidades y Accesos](.atlas/visual/domain-04.svg)](04.%20Identidades%20y%20Accesos/README.md) |
| [![Dispositivos y Endpoints](.atlas/visual/domain-05.svg)](05.%20Dispositivos%20y%20Endpoints/README.md) | [![Redes e Infraestructura](.atlas/visual/domain-06.svg)](06.%20Redes%20e%20Infraestructura/README.md) |
| [![Product Security y DevSecOps](.atlas/visual/domain-07.svg)](07.%20Product%20Security%20y%20DevSecOps/README.md) | [![Protección de Datos](.atlas/visual/domain-08.svg)](08.%20Protecci%C3%B3n%20de%20Datos/README.md) |
| [![Cloud y Plataformas](.atlas/visual/domain-09.svg)](09.%20Cloud%20y%20Plataformas/README.md) | [![Inteligencia Artificial](.atlas/visual/domain-10.svg)](10.%20Inteligencia%20Artificial/README.md) |
| [![Operaciones de Seguridad](.atlas/visual/domain-11.svg)](11.%20Operaciones%20de%20Seguridad/README.md) | [![Respuesta a Incidentes](.atlas/visual/domain-12.svg)](12.%20Respuesta%20a%20Incidentes/README.md) |
| [![Resiliencia y Recuperación](.atlas/visual/domain-13.svg)](13.%20Resiliencia%20y%20Recuperaci%C3%B3n/README.md) | **ATLAS** · Arquitectura, seguridad e ingeniería |

<details>
<summary>Ver dominios en formato textual y descripción</summary>

- [Gobierno y Riesgo](01.%20Gobierno%20y%20Riesgo/README.md) — Definir responsabilidades, apetito de riesgo, decisiones y mediciones sin confundir indicadores con cumplimiento.
- [Personas y Concientización](02.%20Personas%20y%20Concientizaci%C3%B3n/README.md) — Integrar formación por rol, canales de reporte y aprendizaje de incidentes; medir conductas y no solamente asistencia.
- [Seguridad de Terceros](03.%20Seguridad%20de%20Terceros/README.md) — Evaluar criticidad, acceso a datos, dependencias, continuidad y obligaciones contractuales antes de contratar y durante el servicio.
- [Identidades y Accesos](04.%20Identidades%20y%20Accesos/README.md) — Separar identidad, autenticación, autorización y ciclo de vida; minimizar privilegios persistentes.
- [Dispositivos y Endpoints](05.%20Dispositivos%20y%20Endpoints/README.md) — Controlar estado, configuración, vulnerabilidades y capacidad de aislamiento de dispositivos.
- [Redes e Infraestructura](06.%20Redes%20e%20Infraestructura/README.md) — Limitar rutas de comunicación, verificar identidad de extremos y observar flujos; evitar confianza implícita por ubicación.
- [Product Security y DevSecOps](07.%20Product%20Security%20y%20DevSecOps/README.md) — Integrar decisiones de seguridad desde diseño hasta despliegue; preservar trazabilidad de código, dependencias y artefactos.
- [Protección de Datos](08.%20Protecci%C3%B3n%20de%20Datos/README.md) — Clasificar datos, minimizar exposición y separar gestión de claves del consumo de información.
- [Cloud y Plataformas](09.%20Cloud%20y%20Plataformas/README.md) — Diseñar guardrails, identidades de workloads, aislamiento y responsabilidad compartida por plataforma.
- [Inteligencia Artificial](10.%20Inteligencia%20Artificial/README.md) — Delimitar confianza de instrucciones, datos, herramientas y modelos; restringir acciones por identidad y alcance.
- [Operaciones de Seguridad](11.%20Operaciones%20de%20Seguridad/README.md) — Relacionar telemetría, detección, triage y respuesta; medir cobertura y resultados con evidencia.
- [Respuesta a Incidentes](12.%20Respuesta%20a%20Incidentes/README.md) — Definir escalamiento, contención proporcional, preservación de evidencia y recuperación coordinada.
- [Resiliencia y Recuperación](13.%20Resiliencia%20y%20Recuperaci%C3%B3n/README.md) — Derivar recuperación de impacto al negocio, probar restauraciones y proteger copias de compromisos correlacionados.

</details>

## Architecture & Engineering Hub

[**Patrones de arquitectura e ingeniería por capacidad**](.atlas/feature-01/Patrones-por-Capacidad.md)

[**Explorar arquitectura e ingeniería de las 90 capacidades**](.atlas/feature-01/Engineering-Hub.md) · [Estándares y trazabilidad](.atlas/feature-01/Fuentes.md)

[Modelo transversal de arquitectura e ingeniería](.atlas/feature-01/README.md)

| Perspectiva | Acceso |
|---|---|
| **Security Patterns** | [Catálogo por nombre](Patrones/README.md) · [Dynamic Secrets](04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/README.md) |
| **Architecture Gallery** | [Arquitectura y secuencia Dynamic Secrets](04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/README.md#arquitectura-y-l%C3%ADmites-de-confianza) |
| **Engineering Hub** | [Implementación Vault](04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/Implementacion.md) |
| **Security Baselines** | [Parametría de referencia](04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/Baseline.md) |
| **Operational Readiness** | [Operación](04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/Operacion.md) · [Validación y métricas](04.%20Identidades%20y%20Accesos/Gesti%C3%B3n%20de%20Secretos/Patrones/Dynamic%20Secrets/Validacion.md) |
| **Governance Hub** | [Especificación maestra](.atlas/Master-Specification.md) |

## Estado del conocimiento

| Alcance | Estado verificable |
|---|---|
| Dominios | 13 dominios y 90 fichas de capacidades de referencia; no representan cobertura técnica completa. |
| Ingeniería | 90 escenarios con fundamentos técnicos identificados; revisión detallada y validación empírica pendientes. |
| Fuentes | Material OSA preservado; consolidación y revisión pendientes. |
| Mantenimiento | Feature 02 incorporado parcialmente; el CI de integridad pasa en `main` (auditoría F02, OSCAL y pruebas de política de los patrones). |
| Publicación | SAE En Construcción; sin promoción a otras audiencias. |

<details>
<summary>Administración técnica y mantenimiento SAE</summary>

[Administración](.atlas/README.md) · [Índice técnico](Explorar/Por-ID.md) · [Manual de mantenimiento](.atlas/feature-02/README.md) · [Registro de vacíos](.atlas/Vac%C3%ADos.md) · [Modelo semántico](.atlas/ontology.yaml)

</details>

---

<sub>ATLAS / SAE · Visual First · Progressive Disclosure · Private by Default</sub>
