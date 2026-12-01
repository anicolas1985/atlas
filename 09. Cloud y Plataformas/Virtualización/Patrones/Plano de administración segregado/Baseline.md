# Security baseline — Plano de administración segregado

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `management_network` | separate | Consola y firewall de gestión, o componente específico responsable según arquitectura. |
| `rbac` | least-privilege | Consola y firewall de gestión, o componente específico responsable según arquitectura. |
| `direct_guest_management` | deny | Consola y firewall de gestión, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Firewall valida zona; consola autentica y evalúa RBAC; cambios sensibles requieren autorización
- **Destino:** Hypervisor verifica privilegio y registra acción; invitados no acceden a gestión
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** No alcanzable salvo flujo explícito autorizado
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "management_network": "separate",
  "rbac": "least-privilege",
  "direct_guest_management": "deny"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
