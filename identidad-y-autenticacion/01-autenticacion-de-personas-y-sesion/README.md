---
id: autenticacion-de-personas-y-gestion-de-sesion
version: "0.1"
estado: propuesta
---
# Autenticación de personas y gestión de sesión
## ¿Qué preguntas responde esta referencia?
¿Cuándo debe volver a autenticarse el usuario? ¿Qué debe sostenerse ante una falla y con qué evidencia se verifica?
## Target y decisión crítica
Definir vigencia y revocación de sesión según operación y contexto.
## Contexto, alcance y frontera
¿Quién acredita a una persona o carga antes de concederle una sesión? La revisión identifica el actor que solicita la operación, el componente que toma la decisión y el punto donde se hace efectiva. 
## Falla, exposición y criterio de uso
Una sesión revocada debe perder acceso dentro del plazo justificado en el perfil. Registrar el escenario, el supuesto que lo habilita y la condición que cambiaría la alternativa elegida. La evaluación de una implementación previa debe identificar el perfil y el evento que obliga a migrar.
## Verificación y current
**autenticacion-de-personas-y-gestion-de-sesion-aceptacion.** Probar vencimiento, revocación y sesión concurrente en todos los componentes que la aceptan. Registrar versión, ambiente, resultado y límites observados. Un cambio de la política, el mecanismo o la frontera que sustentó la prueba exige revisar el alcance afectado.
## Navegación
[Identidad y autenticación](../00-fundamentos/contexto-previo.md) · [Implementaciones, gaps y excepciones](../../_interno/registros/README.md) · [Controles del catálogo](../../_interno/controles-internos/README.md)

## Referencias del dominio

[Vista de contexto](vistas/contexto.md) · [Patrón: Vinculación de identidad y contexto](../compartidos/patrones/vinculacion-de-identidad-y-contexto.md) · [Criterio compartido: Rechazo de identidad de otro ambiente](../03-identidad-de-cargas-de-trabajo/controles/rechazo-de-identidad-de-otro-ambiente.md)

## Alcance de las fuentes

[web, §3.4](../../_interno/marcos-y-fuentes/normativa-interna/si-nor-09/web.md). Referencia de revisión para el ámbito indicado. Los detalles del target son criterios de ingeniería propuestos; cualquier obligación específica debe cotejarse con el texto vigente.
