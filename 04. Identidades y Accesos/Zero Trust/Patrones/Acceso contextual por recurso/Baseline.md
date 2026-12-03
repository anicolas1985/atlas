# Security baseline — Acceso contextual por recurso

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `signal_max_age` | contextual | PDP con PEP, o componente específico responsable según arquitectura. |
| `continuous_recheck` | on-risk-change | PDP con PEP, o componente específico responsable según arquitectura. |
| `fallback` | explicit | PDP con PEP, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** PDP comprueba emisor, frescura, riesgo y recurso; PEP aplica decisión acotada
- **Destino:** Aplicación conserva autorización por acción; no confiar solo en proxy
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Reevaluar y denegar o restringir según política de riesgo
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "signal_max_age": "contextual",
  "continuous_recheck": "on-risk-change",
  "fallback": "explicit"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
