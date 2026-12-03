# Security baseline — Recuperación limpia con credenciales independientes

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `recovery_identity` | independent | Administrador de recuperación aislada, o componente específico responsable según arquitectura. |
| `network` | isolated-until-approved | Administrador de recuperación aislada, o componente específico responsable según arquitectura. |
| `restore` | verified | Administrador de recuperación aislada, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Equipo verifica independencia administrativa, integridad y ausencia de señales de compromiso antes de reconectar
- **Destino:** Dueño confirma funcionalidad y seguridad; preservar evidencia y monitorear recurrencia
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Recuperación mantiene acceso independiente; no reconectar sin aprobación
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "recovery_identity": "independent",
  "network": "isolated-until-approved",
  "restore": "verified"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
