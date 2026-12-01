# Security baseline — Restauración ordenada por dependencias

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `dependency_order` | explicit | Orquestador DR, o componente específico responsable según arquitectura. |
| `failback` | controlled | Orquestador DR, o componente específico responsable según arquitectura. |
| `rto_rpo` | BIA-approved | Orquestador DR, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Orquestador verifica identidad, integridad, red, capacidad y secuencia
- **Destino:** Dueño verifica funcionalidad, integridad y tiempo real; mide RTO/RPO
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** No declarar servicio recuperado; corregir dependencia y retest
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "dependency_order": "explicit",
  "failback": "controlled",
  "rto_rpo": "BIA-approved"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
