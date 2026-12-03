# Security baseline — Función por evento con permisos acotados

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `lab_timeout_seconds` | 5 | Trigger y función, o componente específico responsable según arquitectura. |
| `lab_max_concurrency` | 10 | Trigger y función, o componente específico responsable según arquitectura. |
| `idempotency` | event-id | Trigger y función, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Trigger comprueba origen; función valida esquema, deduplicación y permiso de operación
- **Destino:** Destino autoriza rol de función solo para recurso permitido; registrar resultado
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** No repetir efecto no idempotente ni procesar origen inválido
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "lab_timeout_seconds": "5",
  "lab_max_concurrency": "10",
  "idempotency": "event-id"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
