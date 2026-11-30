---
id: autorizacion-sobre-recursos-de-negocio
version: "0.1"
estado: propuesta
---
# Autorización sobre recursos de negocio
## ¿Qué preguntas responde esta referencia?
¿Quién comprueba la relación entre titular y recurso? ¿Qué debe sostenerse ante una falla y con qué evidencia se verifica?
## Target y decisión crítica
Aplicar la decisión donde se puede verificar titularidad, delegación y operación.
## Contexto, alcance y frontera
¿Quién puede hacer qué sobre qué recurso? La revisión identifica el actor que solicita la operación, el componente que toma la decisión y el punto donde se hace efectiva. 

## Falla, exposición y criterio de uso
Sin información suficiente para autorizar, impedir la operación protegida. Registrar el escenario, el supuesto que lo habilita y la condición que cambiaría la alternativa elegida. La evaluación de una implementación previa debe identificar el perfil y el evento que obliga a migrar.
## Verificación y current
**autorizacion-sobre-recursos-de-negocio-aceptacion.** Contrastar dos titulares con igual rol y recursos distintos. Registrar versión, ambiente, resultado y límites observados. Un cambio de la política, el mecanismo o la frontera que sustentó la prueba exige revisar el alcance afectado.
## Navegación
[Autorización y acceso privilegiado](../../fundamentos/contexto-previo.md) · [Implementaciones, gaps y excepciones](../../../_interno/registros/README.md) · [Controles del catálogo](../../../_interno/controles-internos/README.md)

## Referencias del dominio

[Vista de contexto](vistas/contexto.md) · [Patrón: Decisión y aplicación del permiso](../../patrones/decision-y-aplicacion-del-permiso.md) · [Criterio compartido: Contraste de acceso entre titulares](../../controles/contraste-de-acceso-entre-titulares.md)

## Alcance de las fuentes

[apis, §3.2](../../../_interno/marcos-y-fuentes/normativa-interna/si-nor-09/apis.md). Referencia de revisión para el ámbito indicado. Los detalles del target son criterios de ingeniería propuestos; cualquier obligación específica debe cotejarse con el texto vigente.
