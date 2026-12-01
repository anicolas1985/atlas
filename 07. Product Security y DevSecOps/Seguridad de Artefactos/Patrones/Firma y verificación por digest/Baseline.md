# Security baseline — Firma y verificación por digest

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `mutable_tag_only` | deny | Registro y verificador de firma, o componente específico responsable según arquitectura. |
| `signer_allowlist` | explicit | Registro y verificador de firma, o componente específico responsable según arquitectura. |
| `verification` | at-admission | Registro y verificador de firma, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Registro restringe push; verificador valida firma y digest contra identidad permitida
- **Destino:** Admisión verifica digest y política de firma antes de admitir
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Rechazar despliegue
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "mutable_tag_only": "deny",
  "signer_allowlist": "explicit",
  "verification": "at-admission"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
