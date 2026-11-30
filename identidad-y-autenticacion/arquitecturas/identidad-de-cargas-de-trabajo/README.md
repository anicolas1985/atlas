---
id: identidad-de-cargas-de-trabajo
version: "0.1"
estado: propuesta
---
# Identidad de cargas de trabajo
## ¿Qué preguntas responde esta referencia?
¿Cómo identifica el gestor a la aplicación que pide una credencial? ¿Qué debe sostenerse ante una falla y con qué evidencia se verifica?
## Target y decisión crítica
Vincular identidad, emisor, destinatario y ambiente al proceso consumidor.
## Contexto, alcance y frontera
¿Quién acredita a una persona o carga antes de concederle una sesión? La revisión identifica el actor que solicita la operación, el componente que toma la decisión y el punto donde se hace efectiva. 
## Falla, exposición y criterio de uso
Si la identidad expira o el emisor deja de ser confiable, denegar nuevas entregas. Registrar el escenario, el supuesto que lo habilita y la condición que cambiaría la alternativa elegida. La evaluación de una implementación previa debe identificar el perfil y el evento que obliga a migrar.
## Verificación y current
**identidad-de-cargas-de-trabajo-aceptacion.** Contrastar una carga habilitada con otra de distinto ambiente y registrar identidad y resultado. Registrar versión, ambiente, resultado y límites observados. Un cambio de la política, el mecanismo o la frontera que sustentó la prueba exige revisar el alcance afectado.
## Navegación
[Identidad y autenticación](../../fundamentos/contexto-previo.md) · [Implementaciones, gaps y excepciones](../../../_interno/registros/README.md) · [Controles del catálogo](../../../_interno/controles-internos/README.md)

## Referencias del dominio

[Vista de contexto](vistas/contexto.md) · [Patrón: Vinculación de identidad y contexto](../../patrones/vinculacion-de-identidad-y-contexto.md) · [Criterio compartido: Rechazo de identidad de otro ambiente](../../controles/rechazo-de-identidad-de-otro-ambiente.md)

## Alcance de las fuentes

[infraestructura cloud y kubernetes, §3.8](../../../_interno/marcos-y-fuentes/normativa-interna/si-nor-09/infraestructura-cloud-y-kubernetes.md). Referencia de revisión para el ámbito indicado. Los detalles del target son criterios de ingeniería propuestos; cualquier obligación específica debe cotejarse con el texto vigente.
