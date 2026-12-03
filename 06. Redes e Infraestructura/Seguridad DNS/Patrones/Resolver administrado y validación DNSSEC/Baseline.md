# Security baseline — Resolver administrado y validación DNSSEC

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `resolver_allowlist` | explicit | Resolver recursivo, o componente específico responsable según arquitectura. |
| `dnssec_validation` | enabled | Resolver recursivo, o componente específico responsable según arquitectura. |
| `bogus` | SERVFAIL | Resolver recursivo, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Resolver valida política de consulta y cadena DNSSEC cuando zona firmada; gestiona respuestas bogus
- **Destino:** Cliente consume solo resolver autorizado; política de salida restringe bypass según caso
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Resolver no entrega datos como válidos
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "resolver_allowlist": "explicit",
  "dnssec_validation": "enabled",
  "bogus": "SERVFAIL"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
