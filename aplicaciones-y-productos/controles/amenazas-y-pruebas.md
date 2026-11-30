# Amenazas, controles y pruebas

**Estado:** propuesta ATLAS. Fuente [OSA SP-012](https://www.opensecurityarchitecture.org/patterns/sp-012/), activo, consultada el 30/11/2026; CC BY-SA 4.0. Selección de relaciones OSA, adaptación bajo la misma licencia. Las decisiones y pruebas locales no representan cumplimiento ni ejecución.

| Amenaza OSA | Escenario | Controles NIST (selección) | Diseño ATLAS | Criterio de aceptación |
|---|---|---|---|---|
| T-SDLC-001 | Inyección | SA-11, SI-10, SA-08 | Validación y consultas parametrizadas | Entrada inválida no altera consulta |
| T-SDLC-006 | Falla de lógica de negocio | SA-11, CA-08, SA-08, RA-03 | Modelar intención, estado y concurrencia | Repetición concurrente no duplica operación |
| T-SDLC-009 | Explotación sin trazabilidad | AU-02, AU-12, SA-08, SI-04 | Eventos por operación | Prueba negativa genera evento sin datos sensibles |

Registrar ambiente, versión, responsable, aplicabilidad, evidencia y brechas.

[Guía de ingeniería](../ingenierias/guia-tecnica.md) · [Preguntas rectoras](../preguntas-rectoras.md) · [Dominio](../README.md)
