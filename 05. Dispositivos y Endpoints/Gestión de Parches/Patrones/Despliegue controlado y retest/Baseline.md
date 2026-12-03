# Security baseline — Despliegue controlado y retest

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `deployment_ring` | test-first | Orquestador de parcheo, o componente específico responsable según arquitectura. |
| `rollback` | defined | Orquestador de parcheo, o componente específico responsable según arquitectura. |
| `sla` | risk-based | Orquestador de parcheo, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Orquestador verifica origen, aplicabilidad, dependencia y autorización
- **Destino:** Validador confirma versión efectiva y salud; no cerrar solo por envío de tarea
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Detener expansión, rollback autorizado y retest
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "deployment_ring": "test-first",
  "rollback": "defined",
  "sla": "risk-based"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
