# Security baseline — Pull request protegido y revisión independiente

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `direct_push` | restricted | Servicio Git, o componente específico responsable según arquitectura. |
| `required_checks` | policy-defined | Servicio Git, o componente específico responsable según arquitectura. |
| `stale_review` | dismiss-on-material-change | Servicio Git, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Servicio Git verifica permiso y reglas; checks se vinculan al commit exacto
- **Destino:** Repositorio verifica revisión válida y ausencia de bypass no autorizado
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Rechazar y registrar intento
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "direct_push": "restricted",
  "required_checks": "policy-defined",
  "stale_review": "dismiss-on-material-change"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
