# Security baseline — Ejercicio defensivo con reglas de alcance

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `target_scope` | lab | Coordinador y equipo autorizado, o componente específico responsable según arquitectura. |
| `production_actions` | not-authorized | Coordinador y equipo autorizado, o componente específico responsable según arquitectura. |
| `stop` | immediate | Coordinador y equipo autorizado, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Coordinador verifica autorización, objetivos, ventana y alcance; monitoriza stop
- **Destino:** SOC valida telemetría y revisor comprueba evidencia reproducible
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Detener, notificar y preservar evidencia
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "target_scope": "lab",
  "production_actions": "not-authorized",
  "stop": "immediate"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
