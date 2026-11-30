# Guía de ingeniería: Autenticación adaptativa y señales

**Estado:** propuesta, no paquete aprobado ni despliegue validado.

## Antes de implementar

Responder [preguntas rectoras](../preguntas-rectoras.md) y elegir [arquitectura](../arquitecturas/README.md). Identificar responsables, dependencias y fronteras.

## Diseño e implementación

Separar evaluación de contexto de autenticación y autorización. Vincular decisión a usuario, operación, ambiente y vigencia; exigir challenge o bloqueo según política. No tratar fingerprint como prueba absoluta ni fijar umbrales sin calibración con Fraudes. Medir falsos positivos y fraude residual.

## Validación

| Caso | Resultado esperado |
|---|---|
| Autenticación biométrica burlada | Verificación inválida no habilita operación |
| Garantías de dispositivo degradadas | Dispositivo de alto riesgo sigue política definida |
| Datos sensibles expuestos localmente | Canario sintético ausente de almacenamiento evaluado |

Ejecutar en ambiente autorizado, conservar resultado esperado/observado y evidencia minimizada; versionar configuración y pruebas. Definir reversión y repetir pruebas cuando cambien permisos o fronteras.

[Mapa de amenazas](../controles/amenazas-y-pruebas.md) · [OSA SP-050](https://www.opensecurityarchitecture.org/patterns/sp-050/) · [Dominio](../README.md)
