# Security baseline — Runner aislado e identidad efímera de despliegue

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `untrusted_pr_secrets` | none | Runner y proveedor OIDC, o componente específico responsable según arquitectura. |
| `token_ttl` | short | Runner y proveedor OIDC, o componente específico responsable según arquitectura. |
| `permissions` | job-minimum | Runner y proveedor OIDC, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Runner separa PR no confiable; emisor y receptor restringen claims de repo, ref y audiencia
- **Destino:** Destino verifica emisor, audiencia, expiración y trust policy; concede rol acotado
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** No emitir rol de producción ni exponer secreto
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "untrusted_pr_secrets": "none",
  "token_ttl": "short",
  "permissions": "job-minimum"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
