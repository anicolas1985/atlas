# Security baseline — Identidad de workload con SVID

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `static_credentials` | avoid | Agente y emisor SPIFFE, o componente específico responsable según arquitectura. |
| `svid_ttl` | short-contextual | Agente y emisor SPIFFE, o componente específico responsable según arquitectura. |
| `trust_domain` | explicit | Agente y emisor SPIFFE, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Agente verifica atestación de nodo y workload; servidor emite identidad solo para registro autorizado
- **Destino:** Receptor valida cadena, vigencia, trust domain e identidad exacta autorizada
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Rechazar autorización de servicio
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "static_credentials": "avoid",
  "svid_ttl": "short-contextual",
  "trust_domain": "explicit"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
