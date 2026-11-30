---
id: incorporacion-y-actualizacion-de-dependencias
version: "0.1"
estado: propuesta
---
# Incorporación y actualización de dependencias
## ¿Qué preguntas responde esta referencia?
¿Qué terceros ingresan al producto? ¿Qué debe sostenerse ante una falla y con qué evidencia se verifica?
## Target y decisión crítica
Identificar dependencias directas y transitivas en el artefacto entregado y registrar decisiones de actualización.
## Contexto, alcance y frontera
¿Qué prueba que lo desplegado corresponde al cambio revisado? La revisión identifica el actor que solicita la operación, el componente que toma la decisión y el punto donde se hace efectiva. 

**Dependencia de diseño.** [Integridad de repositorios y cambios en Git](../integridad-de-repositorios-y-cambios-en-git/README.md). En el current debe quedar documentado el alcance efectivamente heredado y la evidencia de la parte local.
## Falla, exposición y criterio de uso
Una dependencia sin origen verificable requiere tratamiento antes de promoción. Registrar el escenario, el supuesto que lo habilita y la condición que cambiaría la alternativa elegida. La evaluación de una implementación previa debe identificar el perfil y el evento que obliga a migrar.
## Verificación y current
**incorporacion-y-actualizacion-de-dependencias-aceptacion.** Contrastar manifiesto, lockfile y SBOM del build y seguir un hallazgo hasta su resolución. Registrar versión, ambiente, resultado y límites observados. Un cambio de la política, el mecanismo o la frontera que sustentó la prueba exige revisar el alcance afectado.
## Navegación
[Integridad del software y cadena de suministro](../../fundamentos/contexto-previo.md) · [Implementaciones, gaps y excepciones](../../../_interno/registros/README.md) · [Controles del catálogo](../../../_interno/controles-internos/README.md)

## Referencias del dominio

[Vista de contexto](vistas/contexto.md) · [Patrón: Promoción por identidad inmutable](../../patrones/promocion-por-identidad-inmutable.md) · [Criterio compartido: Comparación de digest evaluado y desplegado](../../controles/comparacion-de-digest-evaluado-y-desplegado.md)

## Alcance de las fuentes

[web, §3.8](../../../_interno/marcos-y-fuentes/normativa-interna/si-nor-09/web.md). Referencia de revisión para el ámbito indicado. Los detalles del target son criterios de ingeniería propuestos; cualquier obligación específica debe cotejarse con el texto vigente.
