# Guía de ingeniería: Microsegmentación y comunicaciones

**Estado:** propuesta, no paquete aprobado ni despliegue validado.

## Antes de implementar

Responder [preguntas rectoras](../preguntas-rectoras.md) y elegir [arquitectura](../arquitecturas/README.md). Identificar responsables, dependencias y fronteras.

## Diseño e implementación

Inventariar flujos origen/destino/protocolo/propósito. Aplicar denegación predeterminada y controles por identidad o contexto donde sea viable. Introducir cambios con observación, excepción temporal y reversión. Validar rutas alternativas y puntos efectivos de enforcement.

## Validación

| Caso | Resultado esperado |
|---|---|
| Propagación lateral | Origen fuera de matriz no alcanza destino |
| Intercepción interna | Certificado no confiable rechazado |
| Camino que evita el control | Ruta directa no evita política |

Ejecutar en ambiente autorizado, conservar resultado esperado/observado y evidencia minimizada; versionar configuración y pruebas. Definir reversión y repetir pruebas cuando cambien permisos o fronteras.

[Mapa de amenazas](../controles/amenazas-y-pruebas.md) · [OSA SP-029](https://www.opensecurityarchitecture.org/patterns/sp-029/) · [Dominio](../README.md)
