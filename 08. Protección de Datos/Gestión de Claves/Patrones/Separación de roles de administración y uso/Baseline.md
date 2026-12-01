# Security baseline — Separación de roles de administración y uso

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `key_admin_role` | separate | KMS/HSM, o componente específico responsable según arquitectura. |
| `key_usage` | least-privilege | KMS/HSM, o componente específico responsable según arquitectura. |
| `rotation` | key-type-risk-based | KMS/HSM, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** KMS evalúa política de key ID, rol, contexto y estado; admin no obtiene uso por defecto
- **Destino:** Consumidor protege resultado; auditoría no registra material
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Denegar y auditar
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "key_admin_role": "separate",
  "key_usage": "least-privilege",
  "rotation": "key-type-risk-based"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
