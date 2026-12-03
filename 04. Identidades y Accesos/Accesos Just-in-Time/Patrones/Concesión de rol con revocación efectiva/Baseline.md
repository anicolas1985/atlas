# Security baseline — Concesión de rol con revocación efectiva

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `lab_max_duration_seconds` | 900 | Motor JIT, o componente específico responsable según arquitectura. |
| `default` | deny | Motor JIT, o componente específico responsable según arquitectura. |
| `revocation_confirmation` | required | Motor JIT, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Motor verifica tarea, rol, aprobación, límite temporal y conflicto de permisos
- **Destino:** Destino confirma creación y retiro; verificar sesiones activas por separado
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Retirar privilegio y aplicar política de sesión; escalar si destino no confirma
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "lab_max_duration_seconds": "900",
  "default": "deny",
  "revocation_confirmation": "required"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
