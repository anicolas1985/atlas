# Security baseline — Validación en servidor y consultas parametrizadas

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `schema` | allowlist | Backend de aplicación, o componente específico responsable según arquitectura. |
| `query` | parameterized | Backend de aplicación, o componente específico responsable según arquitectura. |
| `response_encoding` | contextual | Backend de aplicación, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Backend valida esquema, longitud, autenticación, autorización de objeto y codificación de salida
- **Destino:** DB ejecuta sentencia preparada con rol mínimo; no concatena entrada
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** 400 o tratamiento literal seguro; no altera consulta
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "schema": "allowlist",
  "query": "parameterized",
  "response_encoding": "contextual"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
