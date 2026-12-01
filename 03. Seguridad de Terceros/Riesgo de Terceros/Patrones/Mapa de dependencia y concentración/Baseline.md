# Security baseline — Mapa de dependencia y concentración

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `dependency_depth` | include-subprocessors | Motor de relaciones, o componente específico responsable según arquitectura. |
| `review` | on-change | Motor de relaciones, o componente específico responsable según arquitectura. |
| `alternative_evidence` | required | Motor de relaciones, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Motor verifica identificadores, relaciones y propietario; no asumir independencia
- **Destino:** Dueño confirma dependencia y recuperabilidad
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Mostrar concentración común; no contar como redundancia independiente
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "dependency_depth": "include-subprocessors",
  "review": "on-change",
  "alternative_evidence": "required"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
