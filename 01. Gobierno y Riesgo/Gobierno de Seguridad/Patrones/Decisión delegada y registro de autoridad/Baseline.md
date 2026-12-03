# Security baseline — Decisión delegada y registro de autoridad

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `delegation_registry` | required | Comité con mandato, o componente específico responsable según arquitectura. |
| `approval_role` | mandate-defined | Comité con mandato, o componente específico responsable según arquitectura. |
| `review_date` | required | Comité con mandato, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Secretaría coteja mandato, delegación, vigencia y quórum; comité declara conflictos
- **Destino:** Custodio comprueba aprobadores autorizados y preserva versión
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Dejar decisión pendiente y escalar; no registrar aprobación
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "delegation_registry": "required",
  "approval_role": "mandate-defined",
  "review_date": "required"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
