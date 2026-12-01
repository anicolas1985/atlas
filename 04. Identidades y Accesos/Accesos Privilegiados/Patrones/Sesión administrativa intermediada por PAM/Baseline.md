# Security baseline — Sesión administrativa intermediada por PAM

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `direct_access` | deny | Broker PAM, o componente específico responsable según arquitectura. |
| `session_recording` | policy-defined | Broker PAM, o componente específico responsable según arquitectura. |
| `break_glass` | audited | Broker PAM, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** PAM verifica identidad, aprobación, ventana y recurso; credencial no se entrega al usuario si broker lo permite
- **Destino:** Destino restringe acceso directo y cuenta; PAM registra sesión según política de privacidad
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Bloquear salvo emergencia autorizada y registrada
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "direct_access": "deny",
  "session_recording": "policy-defined",
  "break_glass": "audited"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
