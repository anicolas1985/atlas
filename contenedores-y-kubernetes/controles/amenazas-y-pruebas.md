# Amenazas, controles y pruebas

**Estado:** propuesta ATLAS. Fuente [OSA SP-028](https://www.opensecurityarchitecture.org/patterns/sp-028/), activo, consultada el 30/11/2026; CC BY-SA 4.0. Selección de relaciones OSA, adaptación bajo la misma licencia. Las decisiones y pruebas locales no representan cumplimiento ni ejecución.

| Amenaza OSA | Escenario | Controles NIST (selección) | Diseño ATLAS | Criterio de aceptación |
|---|---|---|---|---|
| T-DSO-008 | Imagen comprometida | SR-03, SI-07, CM-14, RA-05 | Registro permitido, firma y digest | Imagen sin procedencia exigida rechazada |
| T-DSO-005 | Identidad sobredimensionada | AC-06, AC-02, IA-05 | Separar cuentas de despliegue y runtime | Service account no accede a namespace ajeno |
| T-DSO-007 | Drift | CM-02, CM-06, CA-07, SA-10 | Política declarativa y estado efectivo | Desviación genera alerta o rechazo |

Registrar ambiente, versión, responsable, aplicabilidad, evidencia y brechas.

[Guía de ingeniería](../ingenierias/guia-tecnica.md) · [Preguntas rectoras](../preguntas-rectoras.md) · [Dominio](../README.md)
