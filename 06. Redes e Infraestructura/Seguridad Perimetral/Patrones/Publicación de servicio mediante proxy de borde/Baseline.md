# Security baseline — Publicación de servicio mediante proxy de borde

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `public_ports` | 443 | Proxy inverso y firewall, o componente específico responsable según arquitectura. |
| `backend_inbound` | proxy-only | Proxy inverso y firewall, o componente específico responsable según arquitectura. |
| `admin_network` | separate | Proxy inverso y firewall, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Borde valida host, ruta, TLS y reglas de exposición; elimina headers de identidad no confiables
- **Destino:** Backend valida identidad del proxy y acceso del usuario si aplica
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** No alcanzable; registrar exposición si prueba falla
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "public_ports": "443",
  "backend_inbound": "proxy-only",
  "admin_network": "separate"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
