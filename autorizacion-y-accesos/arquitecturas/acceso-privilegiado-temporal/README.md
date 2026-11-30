---
id: acceso-privilegiado-temporal
version: "0.1"
estado: propuesta
---
# Acceso privilegiado temporal
## ¿Qué preguntas responde esta referencia?
¿Cómo termina una elevación de privilegios? ¿Qué debe sostenerse ante una falla y con qué evidencia se verifica?
## Target y decisión crítica
Acotar identidad, finalidad, activo y ventana temporal; identificar el mecanismo de retiro.
## Contexto, alcance y frontera
¿Quién puede hacer qué sobre qué recurso? La revisión identifica el actor que solicita la operación, el componente que toma la decisión y el punto donde se hace efectiva. 

## Falla, exposición y criterio de uso
Una sesión iniciada antes del vencimiento requiere tratamiento explícito. Registrar el escenario, el supuesto que lo habilita y la condición que cambiaría la alternativa elegida. La evaluación de una implementación previa debe identificar el perfil y el evento que obliga a migrar.
## Verificación y current
**acceso-privilegiado-temporal-aceptacion.** Probar elevación, caducidad, revocación y acciones posteriores. Registrar versión, ambiente, resultado y límites observados. Un cambio de la política, el mecanismo o la frontera que sustentó la prueba exige revisar el alcance afectado.
## Navegación
[Autorización y acceso privilegiado](../../fundamentos/contexto-previo.md) · [Implementaciones, gaps y excepciones](../../../_interno/registros/README.md) · [Controles del catálogo](../../../_interno/controles-internos/README.md)

## Referencias del dominio

[Vista de contexto](vistas/contexto.md) · [Patrón: Decisión y aplicación del permiso](../../patrones/decision-y-aplicacion-del-permiso.md) · [Criterio compartido: Contraste de acceso entre titulares](../../controles/contraste-de-acceso-entre-titulares.md)

## Alcance de las fuentes

[infraestructura cloud y kubernetes, §3.8](../../../_interno/marcos-y-fuentes/normativa-interna/si-nor-09/infraestructura-cloud-y-kubernetes.md). Referencia de revisión para el ámbito indicado. Los detalles del target son criterios de ingeniería propuestos; cualquier obligación específica debe cotejarse con el texto vigente.
