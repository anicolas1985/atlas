# Amenazas, controles y pruebas

**Estado:** propuesta ATLAS. Fuente [OSA SP-031](https://www.opensecurityarchitecture.org/patterns/sp-031/), activo, consultada el 30/11/2026; CC BY-SA 4.0. Selección de relaciones OSA, adaptación bajo la misma licencia. Las decisiones y pruebas locales no representan cumplimiento ni ejecución.

| Amenaza OSA | Escenario | Controles NIST (selección) | Diseño ATLAS | Criterio de aceptación |
|---|---|---|---|---|
| T-SMR-007 | Alteración de evidencia | AU-09, AU-05, SI-07, AU-04 | Restringir modificación y detectar pérdida | Operador no elimina registro protegido |
| T-SMR-010 | Ataque cloud invisible | AU-02, AU-12, SI-04, CA-07 | Ingesta de eventos del plano cloud | Evento representativo llega y activa regla esperada |
| T-SMR-008 | Alerta crítica perdida por saturación | AU-07, IR-05, PM-14, AT-03 | Priorización y métricas de tratamiento | Ejercicio conserva tratamiento de alerta crítica |

Registrar ambiente, versión, responsable, aplicabilidad, evidencia y brechas.

[Guía de ingeniería](../ingenierias/guia-tecnica.md) · [Preguntas rectoras](../preguntas-rectoras.md) · [Dominio](../README.md)
