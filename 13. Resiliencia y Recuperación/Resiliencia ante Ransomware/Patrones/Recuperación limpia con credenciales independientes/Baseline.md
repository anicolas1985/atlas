# Security baseline — Recuperación limpia con credenciales independientes

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `recovery_identity` | independent | Administrador de recuperación aislada, o componente específico responsable según arquitectura. |
| `network` | isolated-until-approved | Administrador de recuperación aislada, o componente específico responsable según arquitectura. |
| `restore` | verified | Administrador de recuperación aislada, o componente específico responsable según arquitectura. |
| `authority` | designated-crisis-team | Administrador de recuperación aislada, o componente específico responsable según arquitectura. |
| `fresh` | issued-from-scratch | Administrador de recuperación aislada, o componente específico responsable según arquitectura. |
| `scope` | recovery-env-only | Administrador de recuperación aislada, o componente específico responsable según arquitectura. |
| `ttl_hours` | 12 | Administrador de recuperación aislada, o componente específico responsable según arquitectura. |
| `access` | recovery-identity-only | Administrador de recuperación aislada, o componente específico responsable según arquitectura. |
| `integrity` | independent-manifest | Administrador de recuperación aislada, o componente específico responsable según arquitectura. |
| `predates_compromise` | required | Administrador de recuperación aislada, o componente específico responsable según arquitectura. |
| `approval` | owner-distinct | Servicio restaurado, o componente específico responsable según arquitectura. |
| `approval_single_use` | True | Servicio restaurado, o componente específico responsable según arquitectura. |
| `rotate_credentials` | before-reconnect | Servicio restaurado, o componente específico responsable según arquitectura. |
| `after_reconnect` | reinforced | Servicio restaurado, o componente específico responsable según arquitectura. |
| `days` | 14 | Servicio restaurado, o componente específico responsable según arquitectura. |
| `on_reappearance` | reisolate | Servicio restaurado, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** El administrador de recuperación verifica que inicie el equipo de crisis designado, que las credenciales sean nuevas y acotadas, que la copia sea anterior al compromiso y coincida con el manifiesto independiente, y que solo se lea con la identidad de recuperación
- **Destino:** El dueño verifica la funcionalidad y la seguridad del servicio restaurado y aprueba la reconexión; el servicio se reconecta con credenciales y claves rotadas y se monitorea con más intensidad
- **Operación:** confirmar F10 y F11 y correlacionar F04; asegurar acceso mínimo, protección de las credenciales de recuperación y de la evidencia.
- **Fallo de control:** No reconectar; volver al aislamiento, usar una copia anterior verificada y repetir la prueba; una señal de reaparición vuelve a aislar el servicio
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "recovery_identity": "independent",
  "network": "isolated-until-approved",
  "restore": "verified",
  "authority": "designated-crisis-team",
  "fresh": "issued-from-scratch",
  "scope": "recovery-env-only",
  "ttl_hours": 12,
  "access": "recovery-identity-only",
  "integrity": "independent-manifest",
  "predates_compromise": "required",
  "approval": "owner-distinct",
  "approval_single_use": true,
  "rotate_credentials": "before-reconnect",
  "after_reconnect": "reinforced",
  "days": 14,
  "on_reappearance": "reisolate"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
