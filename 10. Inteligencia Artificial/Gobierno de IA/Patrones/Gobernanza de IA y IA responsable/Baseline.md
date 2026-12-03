# Security baseline — Gobernanza de IA y IA responsable

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Los valores son criterios a resolver por el dueño del sistema; no son configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `risk_tier` | asignado antes del despliegue | Evaluación de riesgo y aprobación |
| `approval_gate` | obligatorio para despliegue | Puerta de aprobación |
| `training_data_provenance` | documentada y revisada | Gestión de datos de entrenamiento |
| `bias_testing` | previo al despliegue y periódico | Desarrollo y validación |
| `drift_monitoring` | continuo, con umbral definido por el dueño | Monitoreo y revisión |
| `human_override` | disponible en decisiones de alto impacto | Supervisión humana |

## Integración y responsabilidades

- **Origen:** solicitud de sistema de IA con caso de uso, datos y responsable identificados.
- **Destino:** puesta en producción solo tras evaluación de impacto y aprobación registrada.
- **Operación:** revisión periódica de equidad, exactitud y deriva; registro de auditoría.
- **Fallo de control:** suspender el despliegue o la decisión automatizada y escalar a revisión humana.
- **Rollback:** conservar la versión aprobada anterior y repetir la evaluación de impacto antes de reintroducir cambios.
- **Autoridad:** el dueño técnico propone parámetros; un responsable competente aprueba según riesgo y requisitos formalmente aplicables.

Los parámetros son un modelo semántico, no un archivo desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
