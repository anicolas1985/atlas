# Amenazas, controles y pruebas

**Estado:** propuesta ATLAS. Fuente [OSA SP-028](https://www.opensecurityarchitecture.org/patterns/sp-028/), activo, consultada el 30/11/2026; CC BY-SA 4.0. Selección de relaciones OSA, adaptación bajo la misma licencia. Las decisiones y pruebas locales no representan cumplimiento ni ejecución.

| Amenaza OSA | Escenario | Controles NIST (selección) | Diseño ATLAS | Criterio de aceptación |
|---|---|---|---|---|
| T-DSO-002 | Secreto expuesto en build | IA-05, SC-12, SC-28, AU-03 | Referencias a gestor y redacción de logs | Canario sintético ausente en logs y artefactos |
| T-DSO-005 | Identidad CI/CD sobredimensionada | AC-06, AC-02, IA-05, AU-02 | Identidades temporales por ambiente | Pipeline test no lee secreto productivo |
| T-DSO-003 | Alteración de pipeline | CM-03, AC-03, AC-05, AU-02 | Proteger definiciones que solicitan secretos | Cambio sin revisión no alcanza pipeline protegido |

Registrar ambiente, versión, responsable, aplicabilidad, evidencia y brechas.

[Guía de ingeniería](../ingenierias/guia-tecnica.md) · [Preguntas rectoras](../preguntas-rectoras.md) · [Dominio](../README.md)
