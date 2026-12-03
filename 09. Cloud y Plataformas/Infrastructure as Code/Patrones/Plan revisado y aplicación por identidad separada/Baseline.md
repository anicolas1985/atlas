# Security baseline — Plan revisado y aplicación por identidad separada

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `state_backend` | encrypted-and-locked | Runner de plan y gate, o componente específico responsable según arquitectura. |
| `plan_apply_digest` | match | Runner de plan y gate, o componente específico responsable según arquitectura. |
| `apply_identity` | restricted | Runner de plan y gate, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Gate evalúa plan y política; revisor comprueba versión y alcance; estado protegido
- **Destino:** Runner aplica plan aprobado, verifica cambios y drift posterior
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Gate rechaza según regla; no aplicar
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "state_backend": "encrypted-and-locked",
  "plan_apply_digest": "match",
  "apply_identity": "restricted"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
