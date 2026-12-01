# Security baseline — Detección y aislamiento autorizado

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `sensor_health` | monitored | Consola y SOC, o componente específico responsable según arquitectura. |
| `isolation_approval` | required-by-impact | Consola y SOC, o componente específico responsable según arquitectura. |
| `management_channel` | preserved | Consola y SOC, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Consola verifica identidad, frescura y salud del sensor; SOC confirma alcance
- **Destino:** Agente aplica aislamiento permitido y confirma canal de gestión; SOC verifica alcance
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Generar incidente de cobertura, no asumir endpoint sano
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "sensor_health": "monitored",
  "isolation_approval": "required-by-impact",
  "management_channel": "preserved"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
