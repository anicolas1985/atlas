# Amenazas, controles y pruebas

**Estado:** propuesta ATLAS. Fuente [OSA SP-037](https://www.opensecurityarchitecture.org/patterns/sp-037/), activo, consultada el 30/11/2026; CC BY-SA 4.0. Selección de relaciones OSA, adaptación bajo la misma licencia. Las decisiones y pruebas locales no representan cumplimiento ni ejecución.

| Amenaza OSA | Escenario | Controles NIST (selección) | Diseño ATLAS | Criterio de aceptación |
|---|---|---|---|---|
| T-PUM-003 | Escalamiento por permisos excesivos | AC-06, CA-02, CM-02, AC-02 | Roles delimitados y revisión | Identidad sin privilegios no obtiene acceso admin |
| T-PUM-007 | Cuenta compartida sin atribución | IA-02, IA-05, AU-02, AU-03, AC-02 | Acceso mediado y atribución individual | Sesión ligada al operador |
| T-PUM-011 | Cuenta privilegiada huérfana | AC-02, PS-04, PS-05, IA-04 | Bajas y revocación | Baja elimina permisos dentro del SLA acordado |

Registrar ambiente, versión, responsable, aplicabilidad, evidencia y brechas.

[Guía de ingeniería](../ingenierias/guia-tecnica.md) · [Preguntas rectoras](../preguntas-rectoras.md) · [Dominio](../README.md)
