# Security baseline — Baseline de sistema operativo con verificación de drift

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `ssh_root_login` | no-in-example | Gestor de configuración, o componente específico responsable según arquitectura. |
| `validation` | sshd-effective-config | Gestor de configuración, o componente específico responsable según arquitectura. |
| `rollback` | required | Gestor de configuración, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Gestor comprueba compatibilidad, autorización y excepción; prepara rollback
- **Destino:** Verificador usa configuración efectiva, no solo archivo fuente; probar acceso alternativo
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Detectar drift y remediar o escalar según política
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "ssh_root_login": "no-in-example",
  "validation": "sshd-effective-config",
  "rollback": "required"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
