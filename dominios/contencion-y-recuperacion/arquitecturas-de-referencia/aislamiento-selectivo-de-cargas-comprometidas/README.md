---
id: aislamiento-selectivo-de-cargas-comprometidas
version: "0.1"
estado: propuesta
---
# Aislamiento selectivo de cargas comprometidas
## ¿Qué preguntas responde esta referencia?
¿Qué se puede aislar conservando evidencia y servicios críticos? ¿Qué debe sostenerse ante una falla y con qué evidencia se verifica?
## Target y decisión crítica
Definir unidades de contención, dependencias y acceso de investigación.
## Contexto, alcance y frontera
¿Qué permite aislar y retomar sin perder garantías? La revisión identifica el actor que solicita la operación, el componente que toma la decisión y el punto donde se hace efectiva. 

**Dependencia de diseño.** [Segmentación entre zonas de confianza](../../../segmentacion-y-comunicaciones-seguras/arquitecturas-de-referencia/segmentacion-entre-zonas-de-confianza/README.md). En el current debe quedar documentado el alcance efectivamente heredado y la evidencia de la parte local.
## Falla, exposición y criterio de uso
Documentar impacto del aislamiento y condiciones de reversión. Registrar el escenario, el supuesto que lo habilita y la condición que cambiaría la alternativa elegida. La evaluación de una implementación previa debe identificar el perfil y el evento que obliga a migrar.
## Verificación y current
**aislamiento-selectivo-de-cargas-comprometidas-aceptacion.** Probar contención con una carga de ensayo y verificar flujos autorizados de investigación. Registrar versión, ambiente, resultado y límites observados. Un cambio de la política, el mecanismo o la frontera que sustentó la prueba exige revisar el alcance afectado.
## Navegación
[Contención y recuperación](../../README.md) · [Implementaciones, gaps y excepciones](../../../../registros/README.md) · [Controles del catálogo](../../../../controles-internos/README.md)

## Referencias del dominio

[Vista de contexto](vistas/contexto.md) · [Patrón: Retorno gradual a un estado confiable](../../patrones/retorno-gradual-a-un-estado-confiable.md) · [Criterio compartido: Reconciliación posterior a restauración](../../criterios-compartidos/reconciliacion-posterior-a-restauracion.md)

## Alcance de las fuentes

[reglas de oro, §4.2.7](../../../../marcos-y-fuentes/normativa-interna/si-nor-09/reglas-de-oro.md). Referencia de revisión para el ámbito indicado. Los detalles del target son criterios de ingeniería propuestos; cualquier obligación específica debe cotejarse con el texto vigente.
