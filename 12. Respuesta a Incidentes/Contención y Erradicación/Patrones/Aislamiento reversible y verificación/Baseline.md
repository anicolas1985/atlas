# Security baseline — Aislamiento reversible y verificación

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `scope` | case-authorized | Operador de contención, o componente específico responsable según arquitectura. |
| `rollback` | predefined | Operador de contención, o componente específico responsable según arquitectura. |
| `exit` | verified | Operador de contención, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Operador verifica identidad de activo, impacto, alcance y autorización
- **Destino:** Equipo verifica que propagación cesa y canal de gestión funciona; erradicación se valida por separado
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Detener expansión y activar rollback o decisión de crisis
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "scope": "case-authorized",
  "rollback": "predefined",
  "exit": "verified"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
