# Security baseline — Ejercicio de falla de dependencia con criterios medibles

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `test_scope` | authorized | Entorno autorizado y observador, o componente específico responsable según arquitectura. |
| `stop` | required | Entorno autorizado y observador, o componente específico responsable según arquitectura. |
| `retest` | required-after-remediation | Entorno autorizado y observador, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Coordinador verifica alcance y condiciones de parada; observador registra tiempos y datos
- **Destino:** Evaluador compara contra objetivos aprobados y confirma evidencia; no usa números de ejemplo como SLA
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Detener y registrar brecha y acciones
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "test_scope": "authorized",
  "stop": "required",
  "retest": "required-after-remediation"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
