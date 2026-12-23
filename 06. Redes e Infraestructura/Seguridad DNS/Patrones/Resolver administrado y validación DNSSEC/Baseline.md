# Security baseline — Resolver administrado y validación DNSSEC

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se alineó con `config.yaml` en la ola 6; la fuente de verdad es `config.yaml`.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `dns.resolver_allowlist` | explicit | Resolver recursivo |
| `dns.resolver_redundancy` | 2 | Resolver recursivo |
| `dns.recursion_scope` | internal-clients-only | Resolver recursivo |
| `dns.client_transport` | encrypted-authenticated | Resolver recursivo |
| `dns.cleartext_fallback` | disabled | Resolver recursivo |
| `dns.egress_blocked` | ["udp53", "tcp53", "dot853", "doh-known", "doq853"] | Resolver recursivo |
| `dns.dnssec_validation` | enabled | Resolver recursivo |
| `dns.bogus` | SERVFAIL | Resolver recursivo |
| `dns.bad_cache_ttl_seconds` | 30 | Resolver recursivo |
| `dns.trust_anchor` | root | Resolver recursivo |
| `dns.trust_anchor_update` | automated | Resolver recursivo |
| `dns.trust_anchor_holddown_days` | 30 | Resolver recursivo |
| `dns.time_source` | authenticated-primary-and-backup | Resolver recursivo |
| `dns.query_log` | enabled | Resolver recursivo |
| `dns.query_log_retention_days` | 30 | Resolver recursivo |
| `dns.max_queries_per_client_per_minute` | 50 | Resolver recursivo |
| `dns.max_label_length_alert` | 40 | Resolver recursivo |
| `response.detail` | rcode_only | Resolver recursivo |
| `audit.fields` | ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "dnssec_status"] | Registro protegido |
| `audit.exclude` | ["credentials", "tokens", "session_contents"] | Registro protegido |

## Integración y responsabilidades

- **Origen:** Resolver valida política de consulta y cadena DNSSEC cuando zona firmada; gestiona respuestas bogus
- **Destino:** Cliente consume solo resolver autorizado; política de salida restringe bypass según caso
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Resolver no entrega datos como válidos
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir los casos de `Validacion.md` que cubren los parámetros cambiados (V01 a V19). No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "dns": {
    "resolver_allowlist": "explicit",
    "resolver_redundancy": 2,
    "recursion_scope": "internal-clients-only",
    "client_transport": "encrypted-authenticated",
    "cleartext_fallback": "disabled",
    "egress_blocked": [
      "udp53",
      "tcp53",
      "dot853",
      "doh-known",
      "doq853"
    ],
    "dnssec_validation": "enabled",
    "bogus": "SERVFAIL",
    "bad_cache_ttl_seconds": 30,
    "trust_anchor": "root",
    "trust_anchor_update": "automated",
    "trust_anchor_holddown_days": 30,
    "time_source": "authenticated-primary-and-backup",
    "query_log": "enabled",
    "query_log_retention_days": 30,
    "max_queries_per_client_per_minute": 50,
    "max_label_length_alert": 40
  },
  "response": {
    "detail": "rcode_only"
  },
  "audit": {
    "fields": [
      "timestamp",
      "correlation_id",
      "subject_ref",
      "decision",
      "reason_code",
      "policy_version",
      "dnssec_status"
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
