# Security baseline — Autorización por objeto y tenant

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `default` | deny | Backend con PDP, o componente específico responsable según arquitectura. |
| `tenant_source` | verified | Backend con PDP, o componente específico responsable según arquitectura. |
| `cache_invalidation` | on-revocation | Backend con PDP, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Backend extrae tenant de contexto confiable, consulta pertenencia real y evalúa acción
- **Destino:** Repositorio limita rol y filtro; respuesta excluye datos no autorizados
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Denegar sin revelar objeto; registrar decisión
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "default": "deny",
  "tenant_source": "verified",
  "cache_invalidation": "on-revocation"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
