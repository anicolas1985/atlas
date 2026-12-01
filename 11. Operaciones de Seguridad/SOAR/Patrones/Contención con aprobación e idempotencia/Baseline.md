# Security baseline — Contención con aprobación e idempotencia

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `idempotency_key` | case-action-asset | Orquestador SOAR, o componente específico responsable según arquitectura. |
| `impact_approval` | required | Orquestador SOAR, o componente específico responsable según arquitectura. |
| `timeout` | contextual | Orquestador SOAR, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** SOAR verifica activo, precondiciones, aprobación, duplicados y alcance
- **Destino:** EDR aplica control y confirma estado; SOAR verifica resultado y rollback
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** No repetir efecto; devolver estado previo o reconciliar
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "idempotency_key": "case-action-asset",
  "impact_approval": "required",
  "timeout": "contextual"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
