---
id: enrolamiento-y-recuperacion-de-autenticadores
version: "0.1"
estado: propuesta
---
# Enrolamiento y recuperación de autenticadores
## ¿Qué preguntas responde esta referencia?
¿Cómo se recupera el acceso sin rebajar la garantía de identidad? ¿Qué debe sostenerse ante una falla y con qué evidencia se verifica?
## Target y decisión crítica
Vincular el nuevo autenticador al titular verificado y retirar el anterior según el escenario.
## Contexto, alcance y frontera
¿Quién acredita a una persona o carga antes de concederle una sesión? La revisión identifica el actor que solicita la operación, el componente que toma la decisión y el punto donde se hace efectiva. 
## Falla, exposición y criterio de uso
Una recuperación interrumpida debe dejar un estado inequívoco. Registrar el escenario, el supuesto que lo habilita y la condición que cambiaría la alternativa elegida. La evaluación de una implementación previa debe identificar el perfil y el evento que obliga a migrar.
## Verificación y current
**enrolamiento-y-recuperacion-de-autenticadores-aceptacion.** Verificar identidad, notificación y estado de ambos autenticadores ante reintentos. Registrar versión, ambiente, resultado y límites observados. Un cambio de la política, el mecanismo o la frontera que sustentó la prueba exige revisar el alcance afectado.
## Navegación
[Identidad y autenticación](../00-fundamentos/contexto-previo.md) · [Implementaciones, gaps y excepciones](../../_interno/registros/README.md) · [Controles del catálogo](../../_interno/controles-internos/README.md)

## Referencias del dominio

[Vista de contexto](vistas/contexto.md) · [Patrón: Vinculación de identidad y contexto](../compartidos/patrones/vinculacion-de-identidad-y-contexto.md) · [Criterio compartido: Rechazo de identidad de otro ambiente](../03-identidad-de-cargas-de-trabajo/controles/rechazo-de-identidad-de-otro-ambiente.md)

## Alcance de las fuentes

[reglas de oro, §4.2.1](../../_interno/marcos-y-fuentes/normativa-interna/si-nor-09/reglas-de-oro.md). Referencia de revisión para el ámbito indicado. Los detalles del target son criterios de ingeniería propuestos; cualquier obligación específica debe cotejarse con el texto vigente.
