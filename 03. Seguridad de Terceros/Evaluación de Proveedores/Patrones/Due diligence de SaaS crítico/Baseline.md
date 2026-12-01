# Security baseline — Due diligence de SaaS crítico

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `tier` | criticality-based | Evaluador de terceros, o componente específico responsable según arquitectura. |
| `evidence_freshness` | contextual | Evaluador de terceros, o componente específico responsable según arquitectura. |
| `approval` | delegated | Evaluador de terceros, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Evaluador verifica alcance, vigencia, independencia de evidencia y responsabilidades
- **Destino:** Compras verifica condiciones antes de adjudicación
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Condicionar aprobación o elevar riesgo; no marcar control verificado
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "tier": "criticality-based",
  "evidence_freshness": "contextual",
  "approval": "delegated"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
