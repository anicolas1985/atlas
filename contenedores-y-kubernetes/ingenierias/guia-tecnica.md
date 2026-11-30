# Guía de ingeniería: Admisión y runtime Kubernetes

**Estado:** propuesta, no paquete aprobado ni despliegue validado.

## Antes de implementar

Responder [preguntas rectoras](../preguntas-rectoras.md) y elegir [arquitectura](../arquitecturas/README.md). Identificar responsables, dependencias y fronteras.

## Diseño e implementación

Aplicar Pod Security Admission según compatibilidad, runAsNonRoot, seccomp, capabilities mínimas y límites; separar cuentas y namespaces. Establecer NetworkPolicy de denegación inicial, comprobar soporte CNI y verificar imágenes mediante admisión por digest y procedencia.

## Validación

| Caso | Resultado esperado |
|---|---|
| Imagen comprometida | Imagen sin procedencia exigida rechazada |
| Identidad sobredimensionada | Service account no accede a namespace ajeno |
| Drift | Desviación genera alerta o rechazo |

Ejecutar en ambiente autorizado, conservar resultado esperado/observado y evidencia minimizada; versionar configuración y pruebas. Definir reversión y repetir pruebas cuando cambien permisos o fronteras.

[Mapa de amenazas](../controles/amenazas-y-pruebas.md) · [OSA SP-028](https://www.opensecurityarchitecture.org/patterns/sp-028/) · [Dominio](../README.md)
