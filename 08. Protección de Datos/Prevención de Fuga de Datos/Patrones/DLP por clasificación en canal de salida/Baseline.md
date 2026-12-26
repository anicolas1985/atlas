# Security baseline — DLP por clasificación en canal de salida

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `restricted_external` | deny | Punto de control DLP, o componente específico responsable según arquitectura. |
| `exceptions` | owner-authorized | Excepción con motivo, o componente específico responsable según arquitectura. |
| `content_retention` | minimized | Punto de control DLP, o componente específico responsable según arquitectura. |
| `unlabeled` | treat-as-restricted | Punto de control DLP, o componente específico responsable según arquitectura. |
| `uninspectable` | block | Inspección de contenido, o componente específico responsable según arquitectura. |
| `content_finding` | overrides-label | Inspección de contenido, o componente específico responsable según arquitectura. |
| `destinations` | approved-list | Punto de control DLP, o componente específico responsable según arquitectura. |
| `exception_max_days` | 30 | Excepción con motivo, o componente específico responsable según arquitectura. |
| `rule_change` | approved-and-logged | Administración de reglas, o componente específico responsable según arquitectura. |
| `on_control_failure` | fail-closed | Punto de control DLP, o componente específico responsable según arquitectura. |
| `detail` | reason_code_only | Punto de control DLP, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** El usuario o proceso intenta enviar un dato; el control lee la etiqueta (un dato sin etiqueta es restringido), inspecciona el contenido y comprueba el destino contra una lista aprobada
- **Destino:** El destino externo solo recibe lo que la regla permite: lo restringido solo con una excepción del dueño, con vencimiento; la evidencia guarda huella y decisión
- **Operación:** confirmar F01 y F02, revisar las excepciones antes de su vencimiento (F07), aprobar los cambios de reglas (F08) y correlacionar F04; asegurar acceso mínimo y protección de la evidencia.
- **Fallo de control:** Se bloquea el envío restringido, sin etiqueta o no inspeccionable; si el control cae, lo restringido no sale (fallo cerrado) y lo público sigue
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V02 y V03. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "restricted_external": "deny",
  "exceptions": "owner-authorized",
  "content_retention": "minimized",
  "unlabeled": "treat-as-restricted",
  "uninspectable": "block",
  "content_finding": "overrides-label",
  "destinations": "approved-list",
  "exception_max_days": 30,
  "rule_change": "approved-and-logged",
  "on_control_failure": "fail-closed",
  "detail": "reason_code_only"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
