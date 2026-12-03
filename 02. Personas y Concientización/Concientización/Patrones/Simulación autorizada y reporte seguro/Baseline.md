# Security baseline — Simulación autorizada y reporte seguro

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `scope` | approved-cohort | Canal de reporte, o componente específico responsable según arquitectura. |
| `credential_collection` | disabled | Canal de reporte, o componente específico responsable según arquitectura. |
| `retention` | purpose-defined | Canal de reporte, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Plataforma valida destinatarios autorizados y no pide contraseñas; canal etiqueta ejercicio
- **Destino:** Analista separa identidades de agregados y restringe acceso
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Confirmar recepción y medir reporte sin capturar credenciales
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "scope": "approved-cohort",
  "credential_collection": "disabled",
  "retention": "purpose-defined"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
