# Security baseline — TLS 1.3 con validación de nombre

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `preferred_tls` | 1.3 | Handshake autenticado, o componente específico responsable según arquitectura. |
| `peer_verification` | required | Handshake autenticado, o componente específico responsable según arquitectura. |
| `legacy_exception` | explicit | Handshake autenticado, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Cliente valida cadena, nombre, vigencia y política de confianza; servidor prueba posesión de clave
- **Destino:** Aplicación mantiene autenticación y autorización propias; no registra claves de sesión
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Abortar conexión; no desactivar validación
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "preferred_tls": "1.3",
  "peer_verification": "required",
  "legacy_exception": "explicit"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
