# Security baseline — Passkeys WebAuthn resistentes a phishing

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `challenge` | unique-one-time | Relying Party, o componente específico responsable según arquitectura. |
| `user_verification` | required-if-policy | Relying Party, o componente específico responsable según arquitectura. |
| `cookie` | Secure-HttpOnly-SameSite | Relying Party, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** RP valida challenge de un solo uso, origin, rpIdHash, firma, flags UP/UV según política y contador cuando aplicable
- **Destino:** Aplicación verifica sesión y autorización; no recibe clave privada
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Rechazar sin emitir sesión
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "challenge": "unique-one-time",
  "user_verification": "required-if-policy",
  "cookie": "Secure-HttpOnly-SameSite"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
