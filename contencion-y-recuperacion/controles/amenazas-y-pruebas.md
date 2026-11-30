# Amenazas, controles y pruebas

**Estado:** propuesta ATLAS. Fuente [OSA SP-034](https://www.opensecurityarchitecture.org/patterns/sp-034/), activo, consultada el 30/11/2026; CC BY-SA 4.0. Selección de relaciones OSA, adaptación bajo la misma licencia. Las decisiones y pruebas locales no representan cumplimiento ni ejecución.

| Amenaza OSA | Escenario | Controles NIST (selección) | Diseño ATLAS | Criterio de aceptación |
|---|---|---|---|---|
| T-CR-003 | Backups comprometidos | SC-07, AC-02, CP-06, SC-32 | Aislar custodia, identidades y rutas | Administrador productivo no borra copia protegida |
| T-CR-010 | Procedimiento sin prueba | CP-04, IR-03, PM-14, CA-02 | Ejercicio representativo | Servicio restaurado y reconciliado dentro de objetivo |
| T-CR-011 | Dependencia circular | CP-02, CP-07, SA-08, PL-02 | Mapa de dependencias y secuencia | Recuperación no requiere servicio aún indisponible |

Registrar ambiente, versión, responsable, aplicabilidad, evidencia y brechas.

[Guía de ingeniería](../ingenierias/guia-tecnica.md) · [Preguntas rectoras](../preguntas-rectoras.md) · [Dominio](../README.md)
