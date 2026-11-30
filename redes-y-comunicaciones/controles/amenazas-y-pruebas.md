# Amenazas, controles y pruebas

**Estado:** propuesta ATLAS. Fuente [OSA SP-029](https://www.opensecurityarchitecture.org/patterns/sp-029/), activo, consultada el 30/11/2026; CC BY-SA 4.0. Selección de relaciones OSA, adaptación bajo la misma licencia. Las decisiones y pruebas locales no representan cumplimiento ni ejecución.

| Amenaza OSA | Escenario | Controles NIST (selección) | Diseño ATLAS | Criterio de aceptación |
|---|---|---|---|---|
| T-ZTA-001 | Propagación lateral | SC-07, SC-32, AC-03, AC-04 | Segmentación por flujo y recurso | Origen fuera de matriz no alcanza destino |
| T-ZTA-005 | Intercepción interna | SC-08, SC-13, SC-23, IA-08 | Autenticación de pares y transporte protegido | Certificado no confiable rechazado |
| T-ZTA-010 | Camino que evita el control | CA-02, SA-08, SC-07, SI-04 | Verificar rutas alternativas | Ruta directa no evita política |

Registrar ambiente, versión, responsable, aplicabilidad, evidencia y brechas.

[Guía de ingeniería](../ingenierias/guia-tecnica.md) · [Preguntas rectoras](../preguntas-rectoras.md) · [Dominio](../README.md)
