# Security baseline — Firewall entre zona de aplicación y datos

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `default_action` | deny | Firewall de zona, o componente específico responsable según arquitectura. |
| `allow` | app-to-db-5432 | Firewall de zona, o componente específico responsable según arquitectura. |
| `log` | denies-and-contextual-allows | Firewall de zona, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Firewall evalúa regla explícita por origen, destino, dirección y vigencia
- **Destino:** DB autentica cliente y limita rol; permitir red no concede acceso a datos
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Denegar y registrar flujo
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "default_action": "deny",
  "allow": "app-to-db-5432",
  "log": "denies-and-contextual-allows"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
