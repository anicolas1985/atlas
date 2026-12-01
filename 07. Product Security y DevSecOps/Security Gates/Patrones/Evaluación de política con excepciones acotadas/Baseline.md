# Security baseline — Evaluación de política con excepciones acotadas

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `policy_version` | required | Motor de políticas, o componente específico responsable según arquitectura. |
| `exceptions` | scope-and-expiry | Motor de políticas, o componente específico responsable según arquitectura. |
| `missing_required_result` | explicit-deny-in-lab | Motor de políticas, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Motor valida integridad de resultado, política, riesgo y excepción por digest o alcance
- **Destino:** Deployer comprueba decisión para digest exacto; no aceptar resultado de build previo
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Rechazar promoción y registrar motivo
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "policy_version": "required",
  "exceptions": "scope-and-expiry",
  "missing_required_result": "explicit-deny-in-lab"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
