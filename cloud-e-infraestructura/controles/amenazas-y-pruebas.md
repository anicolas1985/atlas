# Amenazas, controles y pruebas

**Estado:** propuesta ATLAS. Fuente [OSA SP-011](https://www.opensecurityarchitecture.org/patterns/sp-011/), publicado, consultada el 30/11/2026; CC BY-SA 4.0. Selección de relaciones OSA, adaptación bajo la misma licencia. Las decisiones y pruebas locales no representan cumplimiento ni ejecución.

| Amenaza OSA | Escenario | Controles NIST (selección) | Diseño ATLAS | Criterio de aceptación |
|---|---|---|---|---|
| T-CC-001 | Exposición pública por error | CM-02, CM-04, CA-07, CM-03 | Guardrails y detección de drift | Recurso público no autorizado denegado o detectado |
| T-CC-002 | Acceso ilegítimo al plano de gestión | IA-02, IA-05, AC-02, AC-03 | Federación y roles mínimos | Identidad dev no administra producción |
| T-CC-006 | Falla de aislamiento entre tenants | SC-02, SC-03, SC-04, SA-09 | Fronteras y permisos segregados | Acceso cruzado fuera de política rechazado |

Registrar ambiente, versión, responsable, aplicabilidad, evidencia y brechas.

[Guía de ingeniería](../ingenierias/guia-tecnica.md) · [Preguntas rectoras](../preguntas-rectoras.md) · [Dominio](../README.md)
