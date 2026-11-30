---
id: evaluacion-adaptativa-de-operaciones
version: "0.1"
estado: propuesta
---
# Evaluación adaptativa de operaciones
## ¿Qué preguntas responde esta referencia?
¿Qué decisión consume el producto ante señales de riesgo? ¿Qué debe sostenerse ante una falla y con qué evidencia se verifica?
## Target y decisión crítica
Vincular decisión, operación y vigencia; identificar el componente que efectivamente aplica el desafío o bloqueo.
## Contexto, alcance y frontera
¿Cómo reducir el abuso preservando el flujo legítimo? La revisión identifica el actor que solicita la operación, el componente que toma la decisión y el punto donde se hace efectiva. 

**Dependencia de diseño.** [Autenticación de personas y gestión de sesión](../../../identidad-y-autenticacion/arquitecturas/autenticacion-de-personas-y-gestion-de-sesion/README.md). En el current debe quedar documentado el alcance efectivamente heredado y la evidencia de la parte local.
## Falla, exposición y criterio de uso
Definir por operación qué ocurre si el motor está indisponible. Registrar el escenario, el supuesto que lo habilita y la condición que cambiaría la alternativa elegida. La evaluación de una implementación previa debe identificar el perfil y el evento que obliga a migrar.
## Verificación y current
**evaluacion-adaptativa-de-operaciones-aceptacion.** Contrastar permitir, desafiar, bloquear y respuesta ausente en escenarios sintéticos. Registrar versión, ambiente, resultado y límites observados. Un cambio de la política, el mecanismo o la frontera que sustentó la prueba exige revisar el alcance afectado.
## Navegación
[Protección frente al abuso y fraude digital](../../fundamentos/contexto-previo.md) · [Implementaciones, gaps y excepciones](../../../_interno/registros/README.md) · [Controles del catálogo](../../../_interno/controles-internos/README.md)

## Referencias del dominio

[Vista de contexto](vistas/contexto.md) · [Patrón: Vinculación de decisión y operación](../../patrones/vinculacion-de-decision-y-operacion.md) · [Criterio compartido: Comprobación de rechazo ante decisión vencida](../../controles/comprobacion-de-rechazo-ante-decision-vencida.md)

## Alcance de las fuentes

[web, §3.6](../../../_interno/marcos-y-fuentes/normativa-interna/si-nor-09/web.md). Referencia de revisión para el ámbito indicado. Los detalles del target son criterios de ingeniería propuestos; cualquier obligación específica debe cotejarse con el texto vigente.
