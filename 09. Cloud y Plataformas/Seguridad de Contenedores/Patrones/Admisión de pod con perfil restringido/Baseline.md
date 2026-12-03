# Security baseline — Admisión de pod con perfil restringido

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `enforce` | restricted | Pod Security Admission, o componente específico responsable según arquitectura. |
| `version` | pin-to-supported-minor | Pod Security Admission, o componente específico responsable según arquitectura. |
| `exceptions` | explicit | Pod Security Admission, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Admisión evalúa perfil y versión del estándar; kubelet aplica contexto; política de firma es control separado
- **Destino:** Runtime verifica identidad y límites configurados; observar eventos de incumplimiento
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Admisión rechaza creación
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "enforce": "restricted",
  "version": "pin-to-supported-minor",
  "exceptions": "explicit"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
