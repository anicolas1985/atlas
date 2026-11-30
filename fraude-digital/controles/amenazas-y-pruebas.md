# Amenazas, controles y pruebas

**Estado:** propuesta ATLAS. Fuente [OSA SP-050](https://www.opensecurityarchitecture.org/patterns/sp-050/), borrador, consultada el 30/11/2026; CC BY-SA 4.0. Selección de relaciones OSA, adaptación bajo la misma licencia. Las decisiones y pruebas locales no representan cumplimiento ni ejecución.

| Amenaza OSA | Escenario | Controles NIST (selección) | Diseño ATLAS | Criterio de aceptación |
|---|---|---|---|---|
| T-MS-004 | Autenticación biométrica burlada | IA-02, IA-07, SI-06, AC-07 | Validación independiente y decisión server-side | Verificación inválida no habilita operación |
| T-MS-007 | Garantías de dispositivo degradadas | SI-06, SI-07, CM-14, SC-12 | Evaluar integridad y señales | Dispositivo de alto riesgo sigue política definida |
| T-MS-008 | Datos sensibles expuestos localmente | SC-04, AC-04, SC-28, CM-07 | Minimizar almacenamiento y logs | Canario sintético ausente de almacenamiento evaluado |

Registrar ambiente, versión, responsable, aplicabilidad, evidencia y brechas.

[Guía de ingeniería](../ingenierias/guia-tecnica.md) · [Preguntas rectoras](../preguntas-rectoras.md) · [Dominio](../README.md)
