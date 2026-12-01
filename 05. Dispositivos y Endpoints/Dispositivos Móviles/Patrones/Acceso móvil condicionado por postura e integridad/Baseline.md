# Security baseline — Acceso móvil condicionado por postura e integridad

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `os_minimum` | supported-risk-based | MDM/servicio de postura, o componente específico responsable según arquitectura. |
| `root_jailbreak` | policy-defined | MDM/servicio de postura, o componente específico responsable según arquitectura. |
| `signal_age` | contextual | MDM/servicio de postura, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Servicio valida atestación cuando disponible, origen y frescura; señales no equivalen a identidad
- **Destino:** Backend valida token, postura confiable y permiso de objeto
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Rechazar o requerir remediación según criticidad
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "os_minimum": "supported-risk-based",
  "root_jailbreak": "policy-defined",
  "signal_age": "contextual"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
