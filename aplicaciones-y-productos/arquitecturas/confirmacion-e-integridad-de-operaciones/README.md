---
id: confirmacion-e-integridad-de-operaciones
version: "0.1"
estado: propuesta
---
# Confirmación e integridad de operaciones
## ¿Qué preguntas responde esta referencia?
¿Qué aprobó exactamente la persona? ¿Qué debe sostenerse ante una falla y con qué evidencia se verifica?
## Target y decisión crítica
Vincular la confirmación a los datos significativos y al estado de la operación.
## Contexto, alcance y frontera
¿Qué condición de negocio debe preservarse de punta a punta? La revisión identifica el actor que solicita la operación, el componente que toma la decisión y el punto donde se hace efectiva. 

**Dependencia de diseño.** [Autorización sobre recursos de negocio](../../../autorizacion-y-accesos/arquitecturas/autorizacion-sobre-recursos-de-negocio/README.md). En el current debe quedar documentado el alcance efectivamente heredado y la evidencia de la parte local.
## Falla, exposición y criterio de uso
Si cambia importe o destinatario después de confirmar, requerir una decisión nueva. Registrar el escenario, el supuesto que lo habilita y la condición que cambiaría la alternativa elegida. La evaluación de una implementación previa debe identificar el perfil y el evento que obliga a migrar.
## Verificación y current
**confirmacion-e-integridad-de-operaciones-aceptacion.** Cambiar un atributo en un escenario sintético y verificar que la confirmación anterior pierde efecto. Registrar versión, ambiente, resultado y límites observados. Un cambio de la política, el mecanismo o la frontera que sustentó la prueba exige revisar el alcance afectado.
## Navegación
[Seguridad de productos digitales](../../fundamentos/contexto-previo.md) · [Implementaciones, gaps y excepciones](../../../_interno/registros/README.md) · [Controles del catálogo](../../../_interno/controles-internos/README.md)

## Referencias del dominio

[Vista de contexto](vistas/contexto.md) · [Patrón: Vinculación de intención y resultado](../../patrones/vinculacion-de-intencion-y-resultado.md) · [Criterio compartido: Reintento y reconciliación de estados](../../controles/reintento-y-reconciliacion-de-estados.md)

## Alcance de las fuentes

[web, §3.6](../../../_interno/marcos-y-fuentes/normativa-interna/si-nor-09/web.md). Referencia de revisión para el ámbito indicado. Los detalles del target son criterios de ingeniería propuestos; cualquier obligación específica debe cotejarse con el texto vigente.

## Perfiles de diseño y verificación

- [¿Qué puede ejecutar el navegador y qué debe decidir el servidor?](../../perfiles/frontend-web.md)
