# Guía de ingeniería: API Gateway, OpenAPI y servicios

**Estado:** propuesta, no paquete aprobado ni despliegue validado.

## Antes de implementar

Responder [preguntas rectoras](../preguntas-rectoras.md) y elegir [arquitectura](../arquitecturas/README.md). Identificar responsables, dependencias y fronteras.

## Diseño e implementación

Inventariar contratos y rutas. Autenticar consumidores; validar audiencia y autorización por objeto en el servicio. Aplicar esquema, límites de tamaño, cuota, concurrencia y timeout. Correlacionar gateway/backend sin guardar tokens. Para terceros, validar destinos y contratos.

## Validación

| Caso | Resultado esperado |
|---|---|
| BOLA/IDOR | Usuario A no consulta ni modifica objeto de B |
| Inyección por parámetros | Entrada fuera de contrato rechazada |
| Agotamiento de recursos | Carga excedente no consume recursos ilimitados |

Ejecutar en ambiente autorizado, conservar resultado esperado/observado y evidencia minimizada; versionar configuración y pruebas. Definir reversión y repetir pruebas cuando cambien permisos o fronteras.

[Mapa de amenazas](../controles/amenazas-y-pruebas.md) · [OSA SP-030](https://www.opensecurityarchitecture.org/patterns/sp-030/) · [Dominio](../README.md)
