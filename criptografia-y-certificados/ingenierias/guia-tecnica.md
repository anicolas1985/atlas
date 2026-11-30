# Guía de ingeniería: PKI, KMS/HSM y agilidad criptográfica

**Estado:** propuesta, no paquete aprobado ni despliegue validado.

## Antes de implementar

Responder [preguntas rectoras](../preguntas-rectoras.md) y elegir [arquitectura](../arquitecturas/README.md). Identificar responsables, dependencias y fronteras.

## Diseño e implementación

Inventariar algoritmos, certificados y claves; asignar custodios y restricciones de exportación. Automatizar renovaciones con alertas. Evaluar exposición de datos de larga vida y dependencia de proveedores antes de migrar a PQC.

## Validación

| Caso | Resultado esperado |
|---|---|
| Inventario incompleto | Inventario identifica responsable y dependencias |
| Algoritmos incrustados | Cambio aprobado pasa compatibilidad |
| Ruptura de PKI en migración | Clientes validan cadena y revocación |

Ejecutar en ambiente autorizado, conservar resultado esperado/observado y evidencia minimizada; versionar configuración y pruebas. Definir reversión y repetir pruebas cuando cambien permisos o fronteras.

[Mapa de amenazas](../controles/amenazas-y-pruebas.md) · [OSA SP-040](https://www.opensecurityarchitecture.org/patterns/sp-040/) · [Dominio](../README.md)
