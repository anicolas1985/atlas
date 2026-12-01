# Security baseline — Etiquetado y control de transferencia

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `unknown_label` | review | Motor de clasificación, o componente específico responsable según arquitectura. |
| `label_authority` | data-owner | Motor de clasificación, o componente específico responsable según arquitectura. |
| `external_transfer` | policy-based | Motor de clasificación, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Dueño verifica impacto y finalidad; motor comprueba taxonomía aprobada
- **Destino:** Punto de salida valida destino, etiqueta y excepción vigente
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Bloquear o escalar según política; no tratar como público
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "unknown_label": "review",
  "label_authority": "data-owner",
  "external_transfer": "policy-based"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
