---
id: retencion-y-eliminacion-verificable
version: "0.1"
estado: propuesta
---
# Retención y eliminación verificable
## ¿Qué preguntas responde esta referencia?
¿Cuándo se puede dar por retirado un dato? ¿Qué debe sostenerse ante una falla y con qué evidencia se verifica?
## Target y decisión crítica
Vincular cada copia, réplica y respaldo con la política aplicable y su plazo.
## Contexto, alcance y frontera
¿Qué tratamiento preserva el uso permitido del dato? La revisión identifica el actor que solicita la operación, el componente que toma la decisión y el punto donde se hace efectiva. 
## Falla, exposición y criterio de uso
Una restauración debe preservar restricciones de uso y bajas ya dispuestas. Registrar el escenario, el supuesto que lo habilita y la condición que cambiaría la alternativa elegida. La evaluación de una implementación previa debe identificar el perfil y el evento que obliga a migrar.
## Verificación y current
**retencion-y-eliminacion-verificable-aceptacion.** Trazar un registro de prueba a través de copias, retiro y restauración. Registrar versión, ambiente, resultado y límites observados. Un cambio de la política, el mecanismo o la frontera que sustentó la prueba exige revisar el alcance afectado.
## Navegación
[Protección de datos](../../fundamentos/contexto-previo.md) · [Implementaciones, gaps y excepciones](../../../_interno/registros/README.md) · [Controles del catálogo](../../../_interno/controles-internos/README.md)

## Referencias del dominio

[Vista de contexto](vistas/contexto.md) · [Patrón: Transformación antes de transferencia](../../patrones/transformacion-antes-de-transferencia.md) · [Criterio compartido: Comparación de estructura y contenido de salida](../../controles/comparacion-de-estructura-y-contenido-de-salida.md)

## Alcance de las fuentes

[datos e integraciones, §3.3 y 3.4](../../../_interno/marcos-y-fuentes/normativa-interna/si-nor-09/datos-e-integraciones.md). Referencia de revisión para el ámbito indicado. Los detalles del target son criterios de ingeniería propuestos; cualquier obligación específica debe cotejarse con el texto vigente.
