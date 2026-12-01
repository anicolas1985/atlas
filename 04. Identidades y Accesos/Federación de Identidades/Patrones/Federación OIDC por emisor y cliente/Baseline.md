# Security baseline — Federación OIDC por emisor y cliente

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `issuer_allowlist` | explicit | Relying Party, o componente específico responsable según arquitectura. |
| `redirect_match` | exact | Relying Party, o componente específico responsable según arquitectura. |
| `pkce` | S256 | Relying Party, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** RP verifica state, intercambia código, valida firma, iss, aud, exp y nonce del ID token
- **Destino:** Aplicación vincula cuenta mediante issuer y sub; no usa email mutable como identidad única
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Rechazar inicio de sesión
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "issuer_allowlist": "explicit",
  "redirect_match": "exact",
  "pkce": "S256"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
