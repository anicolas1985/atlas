# Amenazas, controles y pruebas

**Estado:** propuesta ATLAS. Fuente [OSA SP-013](https://www.opensecurityarchitecture.org/patterns/sp-013/), publicado, consultada el 30/11/2026; CC BY-SA 4.0. Selección de relaciones OSA, adaptación bajo la misma licencia. Las decisiones y pruebas locales no representan cumplimiento ni ejecución.

| Amenaza OSA | Escenario | Controles NIST (selección) | Diseño ATLAS | Criterio de aceptación |
|---|---|---|---|---|
| T-DS-001 | Exfiltración | AC-03, AC-04, SC-07, SC-13 | Autorización, minimización y egreso controlado | Exportación fuera de alcance bloqueada |
| T-DS-004 | Residuos tras eliminación | MP-06, MP-04, SC-04 | Sanitización y gestión de copias | Datos eliminados no quedan accesibles por rutas evaluadas |
| T-DS-005 | Clasificación insuficiente | RA-02, AC-16 | Clasificar sensibilidad y finalidad | Dataset sensible recibe controles acordes |

Registrar ambiente, versión, responsable, aplicabilidad, evidencia y brechas.

[Guía de ingeniería](../ingenierias/guia-tecnica.md) · [Preguntas rectoras](../preguntas-rectoras.md) · [Dominio](../README.md)
