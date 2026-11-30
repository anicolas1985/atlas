---
id: confianza-en-dispositivos-y-senales
version: "0.1"
estado: propuesta
---
# Confianza en dispositivos y señales
## ¿Qué preguntas responde esta referencia?
¿Qué representa la señal y cuándo pierde validez? ¿Qué debe sostenerse ante una falla y con qué evidencia se verifica?
## Target y decisión crítica
Registrar procedencia, frescura, límites y correlación antes de usarla en decisiones.
## Contexto, alcance y frontera
¿Cómo reducir el abuso preservando el flujo legítimo? La revisión identifica el actor que solicita la operación, el componente que toma la decisión y el punto donde se hace efectiva. 
## Falla, exposición y criterio de uso
Una señal faltante o inconsistente requiere una respuesta explícita. Registrar el escenario, el supuesto que lo habilita y la condición que cambiaría la alternativa elegida. La evaluación de una implementación previa debe identificar el perfil y el evento que obliga a migrar.
## Verificación y current
**confianza-en-dispositivos-y-senales-aceptacion.** Verificar tratamiento de señales ausentes, cambios legítimos y repeticiones. Registrar versión, ambiente, resultado y límites observados. Un cambio de la política, el mecanismo o la frontera que sustentó la prueba exige revisar el alcance afectado.
## Navegación
[Protección frente al abuso y fraude digital](../../fundamentos/contexto-previo.md) · [Implementaciones, gaps y excepciones](../../../_interno/registros/README.md) · [Controles del catálogo](../../../_interno/controles-internos/README.md)

## Referencias del dominio

[Vista de contexto](vistas/contexto.md) · [Patrón: Vinculación de decisión y operación](../../patrones/vinculacion-de-decision-y-operacion.md) · [Criterio compartido: Comprobación de rechazo ante decisión vencida](../../controles/comprobacion-de-rechazo-ante-decision-vencida.md)

## Alcance de las fuentes

[movil, §3.2 y 3.3](../../../_interno/marcos-y-fuentes/normativa-interna/si-nor-09/movil.md). Referencia de revisión para el ámbito indicado. Los detalles del target son criterios de ingeniería propuestos; cualquier obligación específica debe cotejarse con el texto vigente.
