# Guía de ingeniería: Recuperación aislada

**Estado:** propuesta, no paquete aprobado ni despliegue validado.

## Antes de implementar

Responder [preguntas rectoras](../preguntas-rectoras.md) y elegir [arquitectura](../arquitecturas/README.md). Identificar responsables, dependencias y fronteras.

## Diseño e implementación

Definir criticidad y objetivos con responsables. Inventariar dependencias, copias, claves y accesos de emergencia. Restaurar en ambiente aislado, verificar integridad y reconciliación, rotar credenciales según incidente y autorizar reingreso por evidencia.

## Validación

| Caso | Resultado esperado |
|---|---|
| Backups comprometidos | Administrador productivo no borra copia protegida |
| Procedimiento sin prueba | Servicio restaurado y reconciliado dentro de objetivo |
| Dependencia circular | Recuperación no requiere servicio aún indisponible |

Ejecutar en ambiente autorizado, conservar resultado esperado/observado y evidencia minimizada; versionar configuración y pruebas. Definir reversión y repetir pruebas cuando cambien permisos o fronteras.

[Mapa de amenazas](../controles/amenazas-y-pruebas.md) · [OSA SP-034](https://www.opensecurityarchitecture.org/patterns/sp-034/) · [Dominio](../README.md)
