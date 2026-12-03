# Security baseline — IOC con procedencia y expiración

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `expired` | exclude | Curación CTI, o componente específico responsable según arquitectura. |
| `automatic_blocking` | separate-policy | Curación CTI, o componente específico responsable según arquitectura. |
| `source_provenance` | required | Curación CTI, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Analista comprueba origen, vigencia, contexto, autorización de redistribución y falsos positivos
- **Destino:** Consumidor respeta TTL y política; no convierte confianza en certeza
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** No aplicar bloqueo automático; marcar para revisión
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "expired": "exclude",
  "automatic_blocking": "separate-policy",
  "source_provenance": "required"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
