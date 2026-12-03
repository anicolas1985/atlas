# Security baseline — Responsabilidad compartida en almacenamiento

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `public_access` | deny-in-lab | Control de configuración del cliente, o componente específico responsable según arquitectura. |
| `customer_responsibilities` | documented | Control de configuración del cliente, o componente específico responsable según arquitectura. |
| `restore_test` | required | Control de configuración del cliente, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Cliente valida política, exposición, cifrado y logging de su responsabilidad; proveedor gestiona infraestructura según servicio
- **Destino:** Verificador consulta configuración efectiva y prueba permisos
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Bloquear o detectar según control configurado y verificar remediación
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "public_access": "deny-in-lab",
  "customer_responsibilities": "documented",
  "restore_test": "required"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
