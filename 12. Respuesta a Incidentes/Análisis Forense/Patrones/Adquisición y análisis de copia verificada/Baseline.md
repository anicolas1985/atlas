# Security baseline — Adquisición y análisis de copia verificada

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `original` | read-only | Custodio de evidencia, o componente específico responsable según arquitectura. |
| `hash` | SHA-256-example | Custodio de evidencia, o componente específico responsable según arquitectura. |
| `hash_check` | verify-before-analysis | Custodio de evidencia, o componente específico responsable según arquitectura. |
| `analysis` | isolated | Entorno forense aislado, o componente específico responsable según arquitectura. |
| `authorization` | written-scoped | Custodio de evidencia, o componente específico responsable según arquitectura. |
| `write_protect` | blocker-and-hash-before-after | Custodio de evidencia, o componente específico responsable según arquitectura. |
| `copies` | master-and-working | Custodio de evidencia, o componente específico responsable según arquitectura. |
| `method` | documented | Custodio de evidencia, o componente específico responsable según arquitectura. |
| `order` | volatile-first | Custodio de evidencia, o componente específico responsable según arquitectura. |
| `hash_store` | write-once | Custodio de evidencia, o componente específico responsable según arquitectura. |
| `tools` | trusted-versioned | Entorno forense aislado, o componente específico responsable según arquitectura. |
| `replication` | reviewer-reproduces | Revisor independiente, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** El custodio verifica autorización y alcance, método, orden de volatilidad, bloqueo de escritura y hash, y protege el original
- **Destino:** El entorno forense aislado analiza una copia de trabajo verificada con herramientas aprobadas; el revisor reproduce el hallazgo; el registro recibe la decisión sin secretos
- **Operación:** confirmar F01, F02 y F09, correlacionar F04; asegurar acceso mínimo, protección del original y herramientas aprobadas.
- **Fallo de control:** Una adquisición sin autorización, sin bloqueo de escritura o con un hash distinto se descarta; un análisis con un hash que no coincide se detiene; un hallazgo no reproducido no se informa como firme
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V02, V06, V07 y V10. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "original": "read-only",
  "hash": "SHA-256-example",
  "hash_check": "verify-before-analysis",
  "analysis": "isolated",
  "authorization": "written-scoped",
  "write_protect": "blocker-and-hash-before-after",
  "copies": "master-and-working",
  "method": "documented",
  "order": "volatile-first",
  "hash_store": "write-once",
  "tools": "trusted-versioned",
  "replication": "reviewer-reproduces"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
