# Security baseline — Envelope encryption con clave administrada

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `algorithm` | AES-GCM-example | KMS y biblioteca AEAD, o componente específico responsable según arquitectura. |
| `nonce` | unique-per-key | KMS y biblioteca AEAD, o componente específico responsable según arquitectura. |
| `key_material_logging` | deny | KMS y biblioteca AEAD, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** KMS valida identidad y propósito; aplicación usa nonce único y AAD coherente
- **Destino:** Consumidor verifica autenticidad AEAD antes de usar plaintext; no persiste DEK en claro
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Descifrado falla autenticación; no devolver plaintext
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "algorithm": "AES-GCM-example",
  "nonce": "unique-per-key",
  "key_material_logging": "deny"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
