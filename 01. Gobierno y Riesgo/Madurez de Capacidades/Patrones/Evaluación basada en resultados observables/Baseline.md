# Security baseline — Evaluación basada en resultados observables

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `rubric_version` | required | Evaluador independiente, o componente específico responsable según arquitectura. |
| `sample_scope` | declared | Evaluador independiente, o componente específico responsable según arquitectura. |
| `missing_evidence` | not-demonstrated | Evaluador independiente, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Evaluador distingue diseño, implantación y resultado operativo
- **Destino:** Revisor confirma evidencia y rúbrica versionada
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** No asignar nivel operativo
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "rubric_version": "required",
  "sample_scope": "declared",
  "missing_evidence": "not-demonstrated"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
