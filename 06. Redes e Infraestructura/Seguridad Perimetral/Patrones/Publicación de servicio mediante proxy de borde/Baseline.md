# Security baseline — Publicación de servicio mediante proxy de borde

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se alineó con `config.yaml` en la ola 6; la fuente de verdad es `config.yaml`.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `perimeter.public_ports` | [443] | Proxy inverso y firewall |
| `perimeter.backend_inbound` | proxy-only | Proxy inverso y firewall |
| `perimeter.admin_network` | separate | Proxy inverso y firewall |
| `perimeter.published_routes` | explicit | Proxy inverso y firewall |
| `perimeter.allowed_hosts` | explicit | Proxy inverso y firewall |
| `perimeter.strip_identity_headers` | true | Proxy inverso y firewall |
| `perimeter.client_address_source` | proxy-observed | Proxy inverso y firewall |
| `perimeter.upstream_auth` | mutual-tls | Proxy inverso y firewall |
| `perimeter.upstream_transport` | tls-required | Proxy inverso y firewall |
| `perimeter.reject_ambiguous_length` | true | Proxy inverso y firewall |
| `perimeter.max_request_line_bytes` | 8192 | Proxy inverso y firewall |
| `perimeter.waf_mode` | block | Proxy inverso y firewall |
| `perimeter.health_failures_to_eject` | 3 | Proxy inverso y firewall |
| `perimeter.response_headers` | sanitized | Proxy inverso y firewall |
| `response.detail` | generic | Proxy inverso y firewall |
| `audit.fields` | ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "route_ref"] | Registro protegido |
| `audit.exclude` | ["credentials", "tokens", "session_contents"] | Registro protegido |

## Integración y responsabilidades

- **Origen:** Borde valida host, ruta, TLS y reglas de exposición; elimina headers de identidad no confiables
- **Destino:** Backend valida identidad del proxy y acceso del usuario si aplica
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** No alcanzable; registrar exposición si prueba falla
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir los casos de `Validacion.md` que cubren los parámetros cambiados (V01 a V17). No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "perimeter": {
    "public_ports": [
      443
    ],
    "backend_inbound": "proxy-only",
    "admin_network": "separate",
    "published_routes": "explicit",
    "allowed_hosts": "explicit",
    "strip_identity_headers": true,
    "client_address_source": "proxy-observed",
    "upstream_auth": "mutual-tls",
    "upstream_transport": "tls-required",
    "reject_ambiguous_length": true,
    "max_request_line_bytes": 8192,
    "waf_mode": "block",
    "health_failures_to_eject": 3,
    "response_headers": "sanitized"
  },
  "response": {
    "detail": "generic"
  },
  "audit": {
    "fields": [
      "timestamp",
      "correlation_id",
      "subject_ref",
      "decision",
      "reason_code",
      "policy_version",
      "route_ref"
    ],
    "exclude": [
      "credentials",
      "tokens",
      "session_contents"
    ]
  }
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
