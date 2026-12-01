# Security baseline — Detección de fallos repetidos con contexto

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `lab_threshold` | 5 | Regla de correlación SIEM, o componente específico responsable según arquitectura. |
| `lab_window_seconds` | 300 | Regla de correlación SIEM, o componente específico responsable según arquitectura. |
| `baseline_tuning` | required | Regla de correlación SIEM, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Regla verifica campo y fuente; agrupa por cuenta y ventana sin asumir compromiso
- **Destino:** SOC correlaciona señales, exclusiones justificadas y prueba positiva/negativa
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Solo caso que cumple regla dispara alerta; ausencia de fuente invalida conclusión
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "lab_threshold": "5",
  "lab_window_seconds": "300",
  "baseline_tuning": "required"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
