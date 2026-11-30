# Guía de ingeniería: Clasificación y datos de prueba

**Estado:** propuesta, no paquete aprobado ni despliegue validado.

## Antes de implementar

Responder [preguntas rectoras](../preguntas-rectoras.md) y elegir [arquitectura](../arquitecturas/README.md). Identificar responsables, dependencias y fronteras.

## Diseño e implementación

Inventariar campos, finalidad y destinos. Minimizar respuesta y aplicar enmascaramiento o datos sintéticos en no productivo. Definir retención de originales, réplicas y backups; validar utilidad y riesgo de reidentificación. OSA incluye controles históricos retirados; no usar AC-15 como obligación vigente.

## Validación

| Caso | Resultado esperado |
|---|---|
| Exfiltración | Exportación fuera de alcance bloqueada |
| Residuos tras eliminación | Datos eliminados no quedan accesibles por rutas evaluadas |
| Clasificación insuficiente | Dataset sensible recibe controles acordes |

Ejecutar en ambiente autorizado, conservar resultado esperado/observado y evidencia minimizada; versionar configuración y pruebas. Definir reversión y repetir pruebas cuando cambien permisos o fronteras.

[Mapa de amenazas](../controles/amenazas-y-pruebas.md) · [OSA SP-013](https://www.opensecurityarchitecture.org/patterns/sp-013/) · [Dominio](../README.md)
