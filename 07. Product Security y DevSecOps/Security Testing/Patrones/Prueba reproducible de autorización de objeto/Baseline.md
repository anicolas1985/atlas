# Security baseline — Prueba reproducible de autorización de objeto

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `target` | lab-only | Aplicación de laboratorio, o componente específico responsable según arquitectura. |
| `dataset` | synthetic | Aplicación de laboratorio, o componente específico responsable según arquitectura. |
| `assertion` | no-cross-tenant-data | Aplicación de laboratorio, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Aplicación verifica autorización real de objeto; ejecutor compara respuesta esperada
- **Destino:** Revisor valida ambiente, datos, versión y ausencia de efecto no autorizado
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Registrar fallo bloqueante según política y retest tras corrección
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "target": "lab-only",
  "dataset": "synthetic",
  "assertion": "no-cross-tenant-data"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
