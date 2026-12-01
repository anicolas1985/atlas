# Security baseline — Revisión de diseño mediante ADR

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `adr_state` | proposed-approved-superseded | Revisión de seguridad, o componente específico responsable según arquitectura. |
| `review_trigger` | trust-boundary-change | Revisión de seguridad, o componente específico responsable según arquitectura. |
| `approval` | required | Revisión de seguridad, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Revisor verifica límites, datos, dependencias, controles y alternativas
- **Destino:** Repositorio exige aprobación por rol; preservar decisiones supersedidas
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** No declarar diseño aprobado; exigir actualización del DFD
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "adr_state": "proposed-approved-superseded",
  "review_trigger": "trust-boundary-change",
  "approval": "required"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
