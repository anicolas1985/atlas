# Security baseline — Comité de crisis y comunicaciones alternativas

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `activation` | approved-criteria | Comité de crisis, o componente específico responsable según arquitectura. |
| `alternate_channel` | required | Comité de crisis, o componente específico responsable según arquitectura. |
| `external_message` | authorized | Comité de crisis, o componente específico responsable según arquitectura. |
| `authority` | designated-with-deputies | Comité de crisis, o componente específico responsable según arquitectura. |
| `channel_independence` | out-of-band | Comité de crisis, o componente específico responsable según arquitectura. |
| `channel_auth` | authenticated-members | Comité de crisis, o componente específico responsable según arquitectura. |
| `legal_review` | required | Comité de crisis, o componente específico responsable según arquitectura. |
| `recipients` | authorized-groups | Comité de crisis, o componente específico responsable según arquitectura. |
| `message_version` | approved-version | Comité de crisis, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** El coordinador informa la situación; el comité verifica criterios de activación, autoridad y suplentes
- **Destino:** Las partes interesadas autorizadas reciben el mensaje aprobado y revisado por el canal alterno; el registro recibe la decisión sin secretos
- **Operación:** confirmar F01, F02 y F06, correlacionar F04; mantener al día los suplentes, los autenticadores y los grupos de destinatarios.
- **Fallo de control:** Una activación sin criterio, una decisión sin autoridad, un mensaje sin aprobación o sin revisión legal, un canal alterno en la infraestructura comprometida o un destinatario no autorizado se rechazan y no se reintentan sin autorización
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V05, V06 y V10. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "activation": "approved-criteria",
  "alternate_channel": "required",
  "external_message": "authorized",
  "authority": "designated-with-deputies",
  "channel_independence": "out-of-band",
  "channel_auth": "authenticated-members",
  "legal_review": "required",
  "recipients": "authorized-groups",
  "message_version": "approved-version"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
