# Security baseline — Copia segregada y prueba de restauración

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `retention` | approved | Gestor de backup aislado, o componente específico responsable según arquitectura. |
| `retention_days` | 35 | Gestor de backup aislado, o componente específico responsable según arquitectura. |
| `immutability` | contextual | Gestor de backup aislado, o componente específico responsable según arquitectura. |
| `immutable_min_days` | 14 | Gestor de backup aislado, o componente específico responsable según arquitectura. |
| `restore_test` | required | Entorno de restauración, o componente específico responsable según arquitectura. |
| `restore_test_interval_days` | 30 | Entorno de restauración, o componente específico responsable según arquitectura. |
| `admin_domain` | separate-from-production | Gestor de backup aislado, o componente específico responsable según arquitectura. |
| `separate_site` | required | Gestor de backup aislado, o componente específico responsable según arquitectura. |
| `delete_authorization` | dual | Gestor de backup aislado, o componente específico responsable según arquitectura. |
| `integrity` | verify-each-copy | Gestor de backup aislado, o componente específico responsable según arquitectura. |
| `encryption` | required | Gestor de backup aislado, o componente específico responsable según arquitectura. |
| `key_custody` | separate-recoverable | Gestor de backup aislado, o componente específico responsable según arquitectura. |
| `restore_target` | isolated-staging | Entorno de restauración, o componente específico responsable según arquitectura. |
| `malware_scan` | before-valid-and-catalog | Entorno de restauración, o componente específico responsable según arquitectura. |
| `failure_alert` | required | Gestor de backup aislado, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** El gestor verifica alcance, permisos, integridad, retención y escaneo; la administración usa credenciales separadas de producción y la clave se custodia aparte
- **Destino:** El entorno de restauración aislado comprueba la consistencia de la aplicación; el sitio separado conserva una copia; el registro recibe la decisión sin secretos
- **Operación:** confirmar F01, F07 y F02, correlacionar F04 y atender las alertas de F11; asegurar acceso mínimo, doble autorización y protección de la clave y de la evidencia.
- **Fallo de control:** Una copia sin verificar, sin escanear o infectada no cuenta ni se restaura; una prueba de restauración fallida se alerta y se corrige antes de confiar en la copia
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V02, V03, V08 y V11. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "retention": "approved",
  "retention_days": 35,
  "immutability": "contextual",
  "immutable_min_days": 14,
  "restore_test": "required",
  "restore_test_interval_days": 30,
  "admin_domain": "separate-from-production",
  "separate_site": "required",
  "delete_authorization": "dual",
  "integrity": "verify-each-copy",
  "encryption": "required",
  "key_custody": "separate-recoverable",
  "restore_target": "isolated-staging",
  "malware_scan": "before-valid-and-catalog",
  "failure_alert": "required"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
