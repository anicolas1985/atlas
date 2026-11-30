# Guía de ingeniería: AWS: organización y guardrails

**Estado:** propuesta, no paquete aprobado ni despliegue validado.

## Antes de implementar

Responder [preguntas rectoras](../preguntas-rectoras.md) y elegir [arquitectura](../arquitecturas/README.md). Identificar responsables, dependencias y fronteras.

## Diseño e implementación

Definir OU, cuentas, roles y regiones. SCP limita permisos, no los concede; complementar con IAM y políticas de recursos. Centralizar auditoría y alertar cambios de controles. Evaluar alcance y excepciones antes de activar guardrails. Simular y verificar en cuenta autorizada.

## Validación

| Caso | Resultado esperado |
|---|---|
| Exposición pública por error | Recurso público no autorizado denegado o detectado |
| Acceso ilegítimo al plano de gestión | Identidad dev no administra producción |
| Falla de aislamiento entre tenants | Acceso cruzado fuera de política rechazado |

Ejecutar en ambiente autorizado, conservar resultado esperado/observado y evidencia minimizada; versionar configuración y pruebas. Definir reversión y repetir pruebas cuando cambien permisos o fronteras.

[Mapa de amenazas](../controles/amenazas-y-pruebas.md) · [OSA SP-011](https://www.opensecurityarchitecture.org/patterns/sp-011/) · [Dominio](../README.md)
