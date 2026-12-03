# Security baseline — Dataset versionado con control de integridad

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `dataset_acl` | required | Pipeline de preparación, o componente específico responsable según arquitectura. |
| `version_pin` | true | Pipeline de preparación, o componente específico responsable según arquitectura. |
| `retention` | purpose-defined | Pipeline de preparación, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Pipeline comprueba autorización, integridad, procedencia, minimización y esquema
- **Destino:** Entrenamiento verifica versión exacta; consumidor limita acceso y monitorea usos
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Detener antes de entrenamiento; investigar
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "dataset_acl": "required",
  "version_pin": "true",
  "retention": "purpose-defined"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
