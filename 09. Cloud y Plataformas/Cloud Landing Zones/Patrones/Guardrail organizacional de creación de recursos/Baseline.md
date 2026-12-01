# Security baseline — Guardrail organizacional de creación de recursos

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `scp_scope` | member-ou | AWS Organizations y control de cuenta, o componente específico responsable según arquitectura. |
| `explicit_deny` | contextual | AWS Organizations y control de cuenta, o componente específico responsable según arquitectura. |
| `management_account` | not-covered | AWS Organizations y control de cuenta, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** SCP limita permisos máximos en cuentas miembro; IAM sigue requiriendo allow; verificar excepciones y servicios no cubiertos
- **Destino:** CloudTrail registra evento según configuración; plataforma verifica rechazo real
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** AccessDenied; no se crea recurso
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "scp_scope": "member-ou",
  "explicit_deny": "contextual",
  "management_account": "not-covered"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
