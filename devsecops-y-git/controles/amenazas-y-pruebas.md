# Amenazas, controles y pruebas

**Estado:** propuesta ATLAS. Fuente [OSA SP-028](https://www.opensecurityarchitecture.org/patterns/sp-028/), activo, consultada el 30/11/2026; CC BY-SA 4.0. Selección de relaciones OSA, adaptación bajo la misma licencia. Las decisiones y pruebas locales no representan cumplimiento ni ejecución.

| Amenaza OSA | Escenario | Controles NIST (selección) | Diseño ATLAS | Criterio de aceptación |
|---|---|---|---|---|
| T-DSO-001 | Dependencia comprometida | SR-03, SR-04, SI-07, SA-11 | SBOM, SCA y origen controlado | Dependencia fuera de política impide promoción |
| T-DSO-004 | Artefacto cambiado después del build | SI-07, CM-14, SR-04, SC-08 | Digest inmutable y procedencia | Digest diferente del evaluado rechazado |
| T-DSO-006 | Cambio sin autorización | AC-03, AC-05, CM-03, SA-11 | Protección de ramas y gates | Cambio sin gate no alcanza producción |

Registrar ambiente, versión, responsable, aplicabilidad, evidencia y brechas.

[Guía de ingeniería](../ingenierias/guia-tecnica.md) · [Preguntas rectoras](../preguntas-rectoras.md) · [Dominio](../README.md)
