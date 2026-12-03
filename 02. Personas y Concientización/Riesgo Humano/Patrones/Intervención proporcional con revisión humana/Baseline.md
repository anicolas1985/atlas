# Security baseline — Intervención proporcional con revisión humana

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `automated_sanctions` | disabled | Analista autorizado, o componente específico responsable según arquitectura. |
| `access` | need-to-know | Analista autorizado, o componente específico responsable según arquitectura. |
| `retention` | purpose-defined | Analista autorizado, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Analista verifica finalidad, contexto y evita inferencias no sustentadas
- **Destino:** Responsable verifica autoridad y proporcionalidad
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** No sancionar automáticamente; solicitar revisión humana
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "automated_sanctions": "disabled",
  "access": "need-to-know",
  "retention": "purpose-defined"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
