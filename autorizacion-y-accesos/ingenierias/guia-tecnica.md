# Guía de ingeniería: RBAC, ABAC y PAM/JIT

**Estado:** propuesta, no paquete aprobado ni despliegue validado.

## Antes de implementar

Responder [preguntas rectoras](../preguntas-rectoras.md) y elegir [arquitectura](../arquitecturas/README.md). Identificar responsables, dependencias y fronteras.

## Diseño e implementación

Inventariar sujetos, recursos, acciones y atributos. Denegar por defecto y comprobar titularidad en backend. Emitir privilegios temporales ligados a tarea y aprobación; definir break-glass con auditoría independiente.

## Validación

| Caso | Resultado esperado |
|---|---|
| Escalamiento por permisos excesivos | Identidad sin privilegios no obtiene acceso admin |
| Cuenta compartida sin atribución | Sesión ligada al operador |
| Cuenta privilegiada huérfana | Baja elimina permisos dentro del SLA acordado |

Ejecutar en ambiente autorizado, conservar resultado esperado/observado y evidencia minimizada; versionar configuración y pruebas. Definir reversión y repetir pruebas cuando cambien permisos o fronteras.

[Mapa de amenazas](../controles/amenazas-y-pruebas.md) · [OSA SP-037](https://www.opensecurityarchitecture.org/patterns/sp-037/) · [Dominio](../README.md)
