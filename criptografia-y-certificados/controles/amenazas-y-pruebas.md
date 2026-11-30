# Amenazas, controles y pruebas

**Estado:** propuesta ATLAS. Fuente [OSA SP-040](https://www.opensecurityarchitecture.org/patterns/sp-040/), activo, consultada el 30/11/2026; CC BY-SA 4.0. Selección de relaciones OSA, adaptación bajo la misma licencia. Las decisiones y pruebas locales no representan cumplimiento ni ejecución.

| Amenaza OSA | Escenario | Controles NIST (selección) | Diseño ATLAS | Criterio de aceptación |
|---|---|---|---|---|
| T-40-003 | Inventario incompleto | CM-08, PM-05, SA-04 | CBOM y vínculo a servicio | Inventario identifica responsable y dependencias |
| T-40-004 | Algoritmos incrustados | SA-08, SA-17, SC-13 | Separar suite de lógica | Cambio aprobado pasa compatibilidad |
| T-40-007 | Ruptura de PKI en migración | SC-17, IA-05, SC-12 | Ensayar coexistencia y renovación | Clientes validan cadena y revocación |

Registrar ambiente, versión, responsable, aplicabilidad, evidencia y brechas.

[Guía de ingeniería](../ingenierias/guia-tecnica.md) · [Preguntas rectoras](../preguntas-rectoras.md) · [Dominio](../README.md)
