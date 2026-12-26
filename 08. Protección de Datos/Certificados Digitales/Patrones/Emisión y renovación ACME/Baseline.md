# Security baseline — Emisión y renovación ACME

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `challenge` | dns-01 | CA, o componente específico responsable según arquitectura. |
| `renew_before` | validity-and-risk-based | Cliente ACME, o componente específico responsable según arquitectura. |
| `renew_at_remaining_fraction` | 0.33 | Cliente ACME, o componente específico responsable según arquitectura. |
| `renewal_failure_alert` | alert-before-expiry | Cliente ACME, o componente específico responsable según arquitectura. |
| `private_key` | local-protected | Endpoint TLS, o componente específico responsable según arquitectura. |
| `account_key` | separate-from-certificate-key | Endpoint TLS, o componente específico responsable según arquitectura. |
| `request_auth` | signed-with-nonce | CA, o componente específico responsable según arquitectura. |
| `token_min_bits` | 128 | CA, o componente específico responsable según arquitectura. |
| `token_source` | ca-random | CA, o componente específico responsable según arquitectura. |
| `dns_validation` | dnssec-resolver | CA, o componente específico responsable según arquitectura. |
| `validation_targets` | public-only | CA, o componente específico responsable según arquitectura. |
| `rate_limit_per_account_per_day` | 50 | CA, o componente específico responsable según arquitectura. |
| `chain_check` | certificates-only | Endpoint TLS, o componente específico responsable según arquitectura. |
| `key_cert_match` | verify-before-deploy | Endpoint TLS, o componente específico responsable según arquitectura. |
| `issuance_policy` | approved-domains | CA, o componente específico responsable según arquitectura. |
| `policy_change` | approved-and-logged | Administración de la política de emisión, o componente específico responsable según arquitectura. |
| `error_detail` | reason_code_only | CA, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** El cliente ACME firma cada petición con la clave de su cuenta y un nonce, crea la orden y demuestra el control del identificador; la CA elige el token, valida con DNSSEC y solo hacia destinos públicos, y comprueba la política de dominios
- **Destino:** El endpoint genera y guarda su clave privada, recibe el certificado, comprueba que la cadena solo tenga certificados y que clave y certificado correspondan, y el monitor renueva con margen
- **Operación:** confirmar F01 y F05, alertar las renovaciones fallidas (F07), aprobar los cambios de política (F08) y correlacionar F04; asegurar acceso mínimo y protección de la evidencia.
- **Fallo de control:** Si la CA, el DNS o el desafío fallan, no se emite y se alerta con el certificado vigente; no se cae a certificados autofirmados
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V02 y V03. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "challenge": "dns-01",
  "renew_before": "validity-and-risk-based",
  "renew_at_remaining_fraction": 0.33,
  "renewal_failure_alert": "alert-before-expiry",
  "private_key": "local-protected",
  "account_key": "separate-from-certificate-key",
  "request_auth": "signed-with-nonce",
  "token_min_bits": 128,
  "token_source": "ca-random",
  "dns_validation": "dnssec-resolver",
  "validation_targets": "public-only",
  "rate_limit_per_account_per_day": 50,
  "chain_check": "certificates-only",
  "key_cert_match": "verify-before-deploy",
  "issuance_policy": "approved-domains",
  "policy_change": "approved-and-logged",
  "error_detail": "reason_code_only"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
