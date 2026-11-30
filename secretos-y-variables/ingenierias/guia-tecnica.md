# Guía de ingeniería: Consul y gestor dedicado

**Estado:** propuesta, no paquete aprobado ni despliegue validado.

## Antes de implementar

Responder [preguntas rectoras](../preguntas-rectoras.md) y elegir [arquitectura](../arquitecturas/README.md). Identificar responsables, dependencias y fronteras.

## Diseño e implementación

Inventariar claves sin exportar valores. Clasificar configuración y secretos; separar políticas de lectura/escritura por consumidor y ambiente. Para migrar, verificar dependencias antes de eliminar copias y rotar credenciales expuestas según riesgo. Consul dedicado no equivale a vault definitivo.

## Validación

| Caso | Resultado esperado |
|---|---|
| Secreto expuesto en build | Canario sintético ausente en logs y artefactos |
| Identidad CI/CD sobredimensionada | Pipeline test no lee secreto productivo |
| Alteración de pipeline | Cambio sin revisión no alcanza pipeline protegido |

Ejecutar en ambiente autorizado, conservar resultado esperado/observado y evidencia minimizada; versionar configuración y pruebas. Definir reversión y repetir pruebas cuando cambien permisos o fronteras.

[Mapa de amenazas](../controles/amenazas-y-pruebas.md) · [OSA SP-028](https://www.opensecurityarchitecture.org/patterns/sp-028/) · [Dominio](../README.md)
