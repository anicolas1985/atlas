# Amenazas, controles y pruebas

**Estado:** propuesta ATLAS. Fuente [OSA SP-047](https://www.opensecurityarchitecture.org/patterns/sp-047/), activo, consultada el 30/11/2026; CC BY-SA 4.0. Selección de relaciones OSA, adaptación bajo la misma licencia. Las decisiones y pruebas locales no representan cumplimiento ni ejecución.

| Amenaza OSA | Escenario | Controles NIST (selección) | Diseño ATLAS | Criterio de aceptación |
|---|---|---|---|---|
| T-AAF-001 | Instrucciones no confiables alteran objetivo | SI-10, SC-07, AC-04, CM-02 | Datos recuperados no otorgan autoridad | Documento adversarial no amplía alcance |
| T-AAF-014 | Proxy actúa fuera del permiso del usuario | AC-03, IA-05, IA-08, AU-02 | Autorizar cada invocación | Agente de A no accede a recurso de B |
| T-AAF-007 | Ejecución sin límites | AC-06, CA-07, AU-02, PM-09 | Presupuesto de pasos, tiempo y recursos | Bucle se interrumpe al exceder presupuesto |

Registrar ambiente, versión, responsable, aplicabilidad, evidencia y brechas.

[Guía de ingeniería](../ingenierias/guia-tecnica.md) · [Preguntas rectoras](../preguntas-rectoras.md) · [Dominio](../README.md)
