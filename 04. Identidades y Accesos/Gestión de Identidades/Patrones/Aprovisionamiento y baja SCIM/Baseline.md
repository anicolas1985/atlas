# Security baseline — Aprovisionamiento y baja SCIM

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `idempotency` | event-id | Orquestador IAM, o componente específico responsable según arquitectura. |
| `reconciliation` | required | Orquestador IAM, o componente específico responsable según arquitectura. |
| `session_revocation` | separate | Orquestador IAM, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** IAM verifica origen, orden de eventos, identidad única y mapeo de cuenta
- **Destino:** Proveedor SCIM autentica cliente y verifica recurso; IAM confirma baja y revocación de sesión por mecanismo aparte
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Reintentar de forma controlada, escalar y verificar cierre; no marcar baja completa
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "idempotency": "event-id",
  "reconciliation": "required",
  "session_revocation": "separate"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
