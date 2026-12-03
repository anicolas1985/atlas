# Security baseline — Priorización por exposición y explotación

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `sla` | risk-based | Motor de riesgo contextual, o componente específico responsable según arquitectura. |
| `exception` | authorized-expiring | Motor de riesgo contextual, o componente específico responsable según arquitectura. |
| `closure` | retest | Motor de riesgo contextual, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Analista verifica coincidencia de versión, exposición, exploit y controles; no usa CVSS solo
- **Destino:** Dueño corrige y verificador confirma versión y exposición
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Mantener estado no verificado
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "sla": "risk-based",
  "exception": "authorized-expiring",
  "closure": "retest"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
