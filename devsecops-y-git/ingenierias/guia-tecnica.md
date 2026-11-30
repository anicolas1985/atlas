# Guía de ingeniería: Pipeline seguro y procedencia

**Estado:** propuesta, no paquete aprobado ni despliegue validado.

## Antes de implementar

Responder [preguntas rectoras](../preguntas-rectoras.md) y elegir [arquitectura](../arquitecturas/README.md). Identificar responsables, dependencias y fronteras.

## Diseño e implementación

Versionar reglas; SAST, SCA, secretos e IaC según stack y SBOM. Construir una vez; asociar resultados a commit y digest. Publicar artefacto firmado, verificar antes de promoción y registrar excepciones con vigencia. El gate no debe estar bajo control unilateral del autor.

## Validación

| Caso | Resultado esperado |
|---|---|
| Dependencia comprometida | Dependencia fuera de política impide promoción |
| Artefacto cambiado después del build | Digest diferente del evaluado rechazado |
| Cambio sin autorización | Cambio sin gate no alcanza producción |

Ejecutar en ambiente autorizado, conservar resultado esperado/observado y evidencia minimizada; versionar configuración y pruebas. Definir reversión y repetir pruebas cuando cambien permisos o fronteras.

[Mapa de amenazas](../controles/amenazas-y-pruebas.md) · [OSA SP-028](https://www.opensecurityarchitecture.org/patterns/sp-028/) · [Dominio](../README.md)
