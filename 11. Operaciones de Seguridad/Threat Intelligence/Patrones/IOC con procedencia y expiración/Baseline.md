# Security baseline — IOC con procedencia y expiración

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `expired` | exclude | Curación CTI, o componente específico responsable según arquitectura. |
| `automatic_blocking` | separate-policy | SIEM o herramienta defensiva, o componente específico responsable según arquitectura. |
| `source_provenance` | required | Curación CTI, o componente específico responsable según arquitectura. |
| `sources` | approved-allowlist | Curación CTI, o componente específico responsable según arquitectura. |
| `default_ttl_days` | 30 | Curación CTI, o componente específico responsable según arquitectura. |
| `max_ttl_days` | 90 | Curación CTI, o componente específico responsable según arquitectura. |
| `min_confidence_block` | 70 | SIEM o herramienta defensiva, o componente específico responsable según arquitectura. |
| `tlp_redistribution` | respect | Curación CTI, o componente específico responsable según arquitectura. |
| `protected_assets` | never-block | SIEM o herramienta defensiva, o componente específico responsable según arquitectura. |
| `false_positive` | suspend-block | SIEM o herramienta defensiva, o componente específico responsable según arquitectura. |
| `revoked_source` | withdraw-indicators | Curación CTI, o componente específico responsable según arquitectura. |
| `detail` | reason_code_only | Curación CTI, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** El analista comprueba origen, vigencia, contexto, marca TLP y confianza; sin procedencia o de una fuente no aprobada, el indicador se rechaza
- **Destino:** El consumidor respeta la vigencia y la política de bloqueo; no convierte confianza en certeza y no bloquea activos propios
- **Operación:** confirmar F01, F08 y F09, correlacionar F04 y revisar F07; asegurar acceso mínimo y protección de la evidencia.
- **Fallo de control:** No aplicar bloqueo automático y marcar para revisión; un indicador vencido, sin procedencia, de una fuente no aprobada o sin vigencia válida se rechaza
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V02 y V05. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "expired": "exclude",
  "automatic_blocking": "separate-policy",
  "source_provenance": "required",
  "sources": "approved-allowlist",
  "default_ttl_days": 30,
  "max_ttl_days": 90,
  "min_confidence_block": 70,
  "tlp_redistribution": "respect",
  "protected_assets": "never-block",
  "false_positive": "suspend-block",
  "revoked_source": "withdraw-indicators",
  "detail": "reason_code_only"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
