# Amenazas, controles y pruebas

**Estado:** propuesta ATLAS. Fuente [OSA SP-030](https://www.opensecurityarchitecture.org/patterns/sp-030/), activo, consultada el 30/11/2026; CC BY-SA 4.0. Selección de relaciones OSA, adaptación bajo la misma licencia. Las decisiones y pruebas locales no representan cumplimiento ni ejecución.

| Amenaza OSA | Escenario | Controles NIST (selección) | Diseño ATLAS | Criterio de aceptación |
|---|---|---|---|---|
| T-API-002 | BOLA/IDOR | AC-03, AC-04, AC-06 | Autorizar objeto y acción en servicio | Usuario A no consulta ni modifica objeto de B |
| T-API-003 | Inyección por parámetros | AC-04, SC-07, SI-10 | Validar esquema y parametrizar | Entrada fuera de contrato rechazada |
| T-API-012 | Agotamiento de recursos | SC-05, SC-06, SI-10, CA-07 | Cuotas y límites | Carga excedente no consume recursos ilimitados |

Registrar ambiente, versión, responsable, aplicabilidad, evidencia y brechas.

[Guía de ingeniería](../ingenierias/guia-tecnica.md) · [Preguntas rectoras](../preguntas-rectoras.md) · [Dominio](../README.md)
