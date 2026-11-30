# Guía de ingeniería: Backend y lógica transaccional

**Estado:** propuesta, no paquete aprobado ni despliegue validado.

## Antes de implementar

Responder [preguntas rectoras](../preguntas-rectoras.md) y elegir [arquitectura](../arquitecturas/README.md). Identificar responsables, dependencias y fronteras.

## Diseño e implementación

Modelar estados y transiciones de negocio. Validar autorización y entradas en servidor; usar claves de idempotencia ligadas a identidad, intención y parámetros, con restricción única y actualización atómica. Separar error interno de respuesta al cliente.

## Validación

| Caso | Resultado esperado |
|---|---|
| Inyección | Entrada inválida no altera consulta |
| Falla de lógica de negocio | Repetición concurrente no duplica operación |
| Explotación sin trazabilidad | Prueba negativa genera evento sin datos sensibles |

Ejecutar en ambiente autorizado, conservar resultado esperado/observado y evidencia minimizada; versionar configuración y pruebas. Definir reversión y repetir pruebas cuando cambien permisos o fronteras.

[Mapa de amenazas](../controles/amenazas-y-pruebas.md) · [OSA SP-012](https://www.opensecurityarchitecture.org/patterns/sp-012/) · [Dominio](../README.md)
