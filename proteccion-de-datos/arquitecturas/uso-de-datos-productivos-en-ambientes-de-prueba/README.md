---
id: uso-de-datos-productivos-en-ambientes-de-prueba
version: "0.1"
estado: propuesta
---
# Uso de datos productivos en ambientes de prueba
## ¿Qué preguntas responde esta referencia?
¿Qué información puede salir hacia un entorno de prueba? ¿Qué debe sostenerse ante una falla y con qué evidencia se verifica?
## Target y decisión crítica
Seleccionar atributos mínimos y transformar identificadores antes de la copia.
## Contexto, alcance y frontera
¿Qué tratamiento preserva el uso permitido del dato? La revisión identifica el actor que solicita la operación, el componente que toma la decisión y el punto donde se hace efectiva. 
## Falla, exposición y criterio de uso
Ante una columna nueva sin tratamiento se detiene la transferencia. Registrar el escenario, el supuesto que lo habilita y la condición que cambiaría la alternativa elegida. La evaluación de una implementación previa debe identificar el perfil y el evento que obliga a migrar.
## Verificación y current
**uso-de-datos-productivos-en-ambientes-de-prueba-aceptacion.** Usar datos sintéticos para verificar transformación, relaciones y tratamiento de columnas nuevas. Registrar versión, ambiente, resultado y límites observados. Un cambio de la política, el mecanismo o la frontera que sustentó la prueba exige revisar el alcance afectado.
## Navegación
[Protección de datos](../../fundamentos/contexto-previo.md) · [Implementaciones, gaps y excepciones](../../../_interno/registros/README.md) · [Controles del catálogo](../../../_interno/controles-internos/README.md)

## Referencias del dominio

[Vista de contexto](vistas/contexto.md) · [Patrón: Transformación antes de transferencia](../../patrones/transformacion-antes-de-transferencia.md) · [Criterio compartido: Comparación de estructura y contenido de salida](../../controles/comparacion-de-estructura-y-contenido-de-salida.md)

## Alcance de las fuentes

[datos e integraciones, §3.3](../../../_interno/marcos-y-fuentes/normativa-interna/si-nor-09/datos-e-integraciones.md). Referencia de revisión para el ámbito indicado. Los detalles del target son criterios de ingeniería propuestos; cualquier obligación específica debe cotejarse con el texto vigente.
