# Guía de ingeniería: Agentes, RAG y MCP

**Estado:** propuesta, no paquete aprobado ni despliegue validado.

## Antes de implementar

Responder [preguntas rectoras](../preguntas-rectoras.md) y elegir [arquitectura](../arquitecturas/README.md). Identificar responsables, dependencias y fronteras.

## Diseño e implementación

Inventariar herramientas y datos; separar autorización del modelo; validar parámetros, destinos y audiencias. Limitar red, ejecución y recursos; exigir aprobación vinculada a acciones de impacto. Registrar decisiones minimizadas y prever interrupción y revocación independientes.

## Validación

| Caso | Resultado esperado |
|---|---|
| Instrucciones no confiables alteran objetivo | Documento adversarial no amplía alcance |
| Proxy actúa fuera del permiso del usuario | Agente de A no accede a recurso de B |
| Ejecución sin límites | Bucle se interrumpe al exceder presupuesto |

Ejecutar en ambiente autorizado, conservar resultado esperado/observado y evidencia minimizada; versionar configuración y pruebas. Definir reversión y repetir pruebas cuando cambien permisos o fronteras.

[Mapa de amenazas](../controles/amenazas-y-pruebas.md) · [OSA SP-047](https://www.opensecurityarchitecture.org/patterns/sp-047/) · [Dominio](../README.md)
