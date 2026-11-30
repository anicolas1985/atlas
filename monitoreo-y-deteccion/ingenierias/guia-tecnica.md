# Guía de ingeniería: SIEM y Detection-as-Code

**Estado:** propuesta, no paquete aprobado ni despliegue validado.

## Antes de implementar

Responder [preguntas rectoras](../preguntas-rectoras.md) y elegir [arquitectura](../arquitecturas/README.md). Identificar responsables, dependencias y fronteras.

## Diseño e implementación

Definir contrato por fuente: evento, campos, reloj, volumen esperado y responsable. Normalizar sin perder origen, detectar ausencia de eventos y versionar reglas. Asociar cada caso de uso a hipótesis y prueba reproducible; no equiparar cantidad de reglas con cobertura.

## Validación

| Caso | Resultado esperado |
|---|---|
| Alteración de evidencia | Operador no elimina registro protegido |
| Ataque cloud invisible | Evento representativo llega y activa regla esperada |
| Alerta crítica perdida por saturación | Ejercicio conserva tratamiento de alerta crítica |

Ejecutar en ambiente autorizado, conservar resultado esperado/observado y evidencia minimizada; versionar configuración y pruebas. Definir reversión y repetir pruebas cuando cambien permisos o fronteras.

[Mapa de amenazas](../controles/amenazas-y-pruebas.md) · [OSA SP-031](https://www.opensecurityarchitecture.org/patterns/sp-031/) · [Dominio](../README.md)
