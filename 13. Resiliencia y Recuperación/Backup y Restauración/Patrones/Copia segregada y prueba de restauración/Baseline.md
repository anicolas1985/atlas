# Security baseline — Copia segregada y prueba de restauración

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `retention` | approved | Gestor de backup aislado, o componente específico responsable según arquitectura. |
| `immutability` | contextual | Gestor de backup aislado, o componente específico responsable según arquitectura. |
| `restore_test` | required | Gestor de backup aislado, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Gestor verifica alcance, permisos, integridad y retención; administración separada de origen
- **Destino:** Operador comprueba consistencia de aplicación, no solo checksum
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** No declarar recuperable; usar versión alternativa y escalar
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "retention": "approved",
  "immutability": "contextual",
  "restore_test": "required"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
