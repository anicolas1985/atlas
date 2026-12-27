# Security baseline — Aislamiento reversible y verificación

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `scope` | case-authorized | Operador de contención, o componente específico responsable según arquitectura. |
| `rollback` | predefined | Operador de contención, o componente específico responsable según arquitectura. |
| `exit` | verified | Activo afectado, o componente específico responsable según arquitectura. |
| `order` | signed-scoped-expiring | Operador de contención, o componente específico responsable según arquitectura. |
| `impact` | owner-approved-before | Operador de contención, o componente específico responsable según arquitectura. |
| `evidence` | preserve-before-shutdown | Operador de contención, o componente específico responsable según arquitectura. |
| `management_channel` | preserved | Operador de contención, o componente específico responsable según arquitectura. |
| `review_hours_emergency` | 24 | Operador de contención, o componente específico responsable según arquitectura. |
| `review_days_temporary` | 14 | Operador de contención, o componente específico responsable según arquitectura. |
| `lift` | explicit-order | Operador de contención, o componente específico responsable según arquitectura. |
| `eradication` | all-affected-verified | Operador de contención, o componente específico responsable según arquitectura. |
| `automation` | allowlist-noncritical | Automatización de contención, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** El operador verifica firma, vigencia, alcance, impacto y autorización; apagar exige evidencia preservada o una decisión registrada; la automatización se limita a una lista
- **Destino:** El activo queda aislado con un canal de gestión preservado; la alerta recibe toda medida vencida; el registro recibe la decisión sin secretos
- **Operación:** confirmar F01, F02 y F08, correlacionar F04 y atender las alertas de F11; asegurar acceso mínimo, órdenes firmadas y protección de la evidencia.
- **Fallo de control:** Una orden sin firma, fuera de alcance o sin acuerdo del responsable no se ejecuta; un aislamiento que no se puede verificar o revertir se detiene; un incidente no se declara erradicado sin verificar todos los activos
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V02, V03, V08 y V10. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "scope": "case-authorized",
  "rollback": "predefined",
  "exit": "verified",
  "order": "signed-scoped-expiring",
  "impact": "owner-approved-before",
  "evidence": "preserve-before-shutdown",
  "management_channel": "preserved",
  "review_hours_emergency": 24,
  "review_days_temporary": 14,
  "lift": "explicit-order",
  "eradication": "all-affected-verified",
  "automation": "allowlist-noncritical"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
