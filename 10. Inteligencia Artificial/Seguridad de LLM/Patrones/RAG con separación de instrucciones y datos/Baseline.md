# Security baseline — RAG con separación de instrucciones y datos

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `tool_access` | none-in-example | Orquestador y validador, o componente específico responsable según arquitectura. |
| `retrieval_acl` | required | Orquestador y validador, o componente específico responsable según arquitectura. |
| `output_schema` | allowlist | Orquestador y validador, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Orquestador aplica permisos de recuperación y delimita instrucciones; nunca trata texto recuperado como autorización
- **Destino:** Validador verifica esquema, minimización y autorización de efectos fuera del modelo
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** No ampliar permisos ni divulgar datos fuera del alcance
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "tool_access": "none-in-example",
  "retrieval_acl": "required",
  "output_schema": "allowlist"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
