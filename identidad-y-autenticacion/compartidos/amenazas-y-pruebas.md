# Amenazas, controles y pruebas

**Estado:** propuesta ATLAS. Fuente [OSA SP-032](https://www.opensecurityarchitecture.org/patterns/sp-032/), activo, consultada el 30/11/2026; CC BY-SA 4.0. Selección de relaciones OSA, adaptación bajo la misma licencia. Las decisiones y pruebas locales no representan cumplimiento ni ejecución.

| Amenaza OSA | Escenario | Controles NIST (selección) | Diseño ATLAS | Criterio de aceptación |
|---|---|---|---|---|
| T-MA-005 | Validación JWT incorrecta | SC-13, SC-12, SA-08 | Validar algoritmo, claves y claims | Token con algoritmo no admitido o audiencia ajena rechazado |
| T-MA-010 | Abuso de recuperación | IA-05, IA-12, AU-02 | Garantías de recuperación y aviso al titular | Recuperación no autorizada no modifica autenticador |
| T-MA-012 | Persistencia vía refresh token | AC-12, SC-23, AU-06 | Revocación y rotación si se usan refresh tokens | Token revocado no permite renovar sesión |

Registrar ambiente, versión, responsable, aplicabilidad, evidencia y brechas.

[Guía de ingeniería](../01-autenticacion-de-personas-y-sesion/ingenieria/guia-tecnica.md) · [Preguntas rectoras](../00-fundamentos/preguntas-rectoras.md) · [Dominio](../README.md)
