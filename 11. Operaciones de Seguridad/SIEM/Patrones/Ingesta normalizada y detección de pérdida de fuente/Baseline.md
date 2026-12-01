# Security baseline — Ingesta normalizada y detección de pérdida de fuente

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `source_heartbeat` | contextual | Colector y normalizador, o componente específico responsable según arquitectura. |
| `raw_retention` | approved | Colector y normalizador, o componente específico responsable según arquitectura. |
| `token_fields` | excluded | Colector y normalizador, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Colector autentica origen, valida esquema y reloj; normalizador conserva referencia original protegida
- **Destino:** SIEM comprueba cobertura, latencia y duplicados; genera alerta por fuente ausente
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Detectar pérdida dentro del objetivo definido; no inferir ausencia de amenazas
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "source_heartbeat": "contextual",
  "raw_retention": "approved",
  "token_fields": "excluded"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
