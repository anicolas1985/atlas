# Security baseline — Triage y escalamiento de alerta

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `triage_sla` | severity-based | Analista SOC, o componente específico responsable según arquitectura. |
| `dedup` | alert-id | Analista SOC, o componente específico responsable según arquitectura. |
| `closure` | evidence-required | Analista SOC, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** SOC valida fuente, contexto, cobertura, duplicados e impacto; no confía solo en severidad del producto
- **Destino:** Gestor confirma responsable, severidad y evidencia
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Investigar y registrar incertidumbre; no cerrar sin fundamento
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "triage_sla": "severity-based",
  "dedup": "alert-id",
  "closure": "evidence-required"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
