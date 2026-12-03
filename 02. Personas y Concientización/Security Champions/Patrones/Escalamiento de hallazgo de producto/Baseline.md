# Security baseline — Escalamiento de hallazgo de producto

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `escalation_route` | SAE | SAE y dueño de riesgo, o componente específico responsable según arquitectura. |
| `acceptance` | delegated-authority | SAE y dueño de riesgo, o componente específico responsable según arquitectura. |
| `closure` | retest | SAE y dueño de riesgo, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Champion valida evidencia y alcance; SAE define tratamiento sin delegar aceptación al champion
- **Destino:** Backlog exige responsable y criterio de cierre
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Mantener abierto y escalar decisión
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "escalation_route": "SAE",
  "acceptance": "delegated-authority",
  "closure": "retest"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
