# Security baseline — Política declarativa de admisión

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `mode` | enforce-in-lab | Motor de políticas, o componente específico responsable según arquitectura. |
| `default` | deny-for-this-rule | Motor de políticas, o componente específico responsable según arquitectura. |
| `policy_tests` | required | Motor de políticas, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Motor valida input y regla versionada; PEP verifica decisión y maneja indisponibilidad
- **Destino:** PEP bloquea cambio y registra correlación
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Decisión deny y no creación
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "mode": "enforce-in-lab",
  "default": "deny-for-this-rule",
  "policy_tests": "required"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
