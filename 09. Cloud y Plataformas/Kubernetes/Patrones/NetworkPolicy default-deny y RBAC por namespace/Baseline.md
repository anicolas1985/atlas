# Security baseline — NetworkPolicy default-deny y RBAC por namespace

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `rbac` | namespace-scoped | API server y CNI compatible, o componente específico responsable según arquitectura. |
| `network_default` | deny | API server y CNI compatible, o componente específico responsable según arquitectura. |
| `dns_egress` | explicit | API server y CNI compatible, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** API server aplica RBAC por recurso; CNI aplica NetworkPolicy según selectores, no sustituye RBAC
- **Destino:** Destino autentica workload y autoriza aplicación
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Conexión bloqueada; verificar CNI efectivamente aplica políticas
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "rbac": "namespace-scoped",
  "network_default": "deny",
  "dns_egress": "explicit"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
