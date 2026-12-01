# Security baseline — ZTNA hacia aplicación privada

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `resources` | explicit-allowlist | Broker de acceso, o componente específico responsable según arquitectura. |
| `session_recheck` | risk-based | Broker de acceso, o componente específico responsable según arquitectura. |
| `admin_access` | separate | Broker de acceso, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Broker valida autenticación, postura, asignación y ventana
- **Destino:** Aplicación verifica identidad y permiso; no expone red completa
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Denegar sin crear ruta hacia aplicación
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "resources": "explicit-allowlist",
  "session_recheck": "risk-based",
  "admin_access": "separate"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
