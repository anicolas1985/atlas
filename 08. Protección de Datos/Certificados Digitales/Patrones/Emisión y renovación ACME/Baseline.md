# Security baseline — Emisión y renovación ACME

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `challenge` | dns-01-example | CA, o componente específico responsable según arquitectura. |
| `renew_before` | validity-and-risk-based | CA, o componente específico responsable según arquitectura. |
| `private_key` | local-protected | CA, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** CA verifica control de identificador y política de emisión; cliente protege clave privada
- **Destino:** Endpoint comprueba correspondencia clave/certificado; cliente TLS valida cadena y nombre
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** No emitir certificado
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "challenge": "dns-01-example",
  "renew_before": "validity-and-risk-based",
  "private_key": "local-protected"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
