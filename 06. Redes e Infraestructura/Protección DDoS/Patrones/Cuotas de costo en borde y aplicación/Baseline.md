# Security baseline — Cuotas de costo en borde y aplicación

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `lab_quota_per_minute` | 60 | Servicio de mitigación y gateway, o componente específico responsable según arquitectura. |
| `lab_retry_after_seconds` | 30 | Servicio de mitigación y gateway, o componente específico responsable según arquitectura. |
| `threshold` | capacity-tested | Servicio de mitigación y gateway, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Borde evalúa volumen; gateway aplica cuota por sujeto y ruta; aplicación limita consulta cara
- **Destino:** Aplicación evita ejecutar solicitudes rechazadas; monitorea SLO
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** 429 y preservación del flujo prioritario dentro de objetivo acordado
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "lab_quota_per_minute": "60",
  "lab_retry_after_seconds": "30",
  "threshold": "capacity-tested"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
