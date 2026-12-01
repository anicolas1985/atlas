# Security baseline — Roles separados y consultas parametrizadas

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `reader_write` | deny | Control de roles SQL, o componente específico responsable según arquitectura. |
| `tls_peer_verification` | required | Control de roles SQL, o componente específico responsable según arquitectura. |
| `parameterized` | true | Control de roles SQL, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** DB valida rol y esquema; aplicación valida tenant y objeto antes de consulta
- **Destino:** Aplicación filtra respuesta; auditoría excluye datos sensibles no necesarios
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Rechazar por permisos sin modificar fila
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "reader_write": "deny",
  "tls_peer_verification": "required",
  "parameterized": "true"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
