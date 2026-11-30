---
id: deteccion-de-perdida-de-telemetria
version: "0.1"
estado: propuesta
---
# Detección de pérdida de telemetría
## ¿Qué preguntas responde esta referencia?
¿Cómo distinguir silencio operativo de un sensor caído? ¿Qué debe sostenerse ante una falla y con qué evidencia se verifica?
## Target y decisión crítica
Definir señal de salud y control de continuidad según la fuente.
## Contexto, alcance y frontera
¿Qué necesita observar Blue y qué puede reconstruir? La revisión identifica el actor que solicita la operación, el componente que toma la decisión y el punto donde se hace efectiva. 

**Dependencia de diseño.** [Recolección e integridad de eventos de seguridad](../recoleccion-e-integridad-de-eventos-de-seguridad/README.md). En el current debe quedar documentado el alcance efectivamente heredado y la evidencia de la parte local.
## Falla, exposición y criterio de uso
Escalar ausencia de señal dentro de la ventana definida por el perfil. Registrar el escenario, el supuesto que lo habilita y la condición que cambiaría la alternativa elegida. La evaluación de una implementación previa debe identificar el perfil y el evento que obliga a migrar.
## Verificación y current
**deteccion-de-perdida-de-telemetria-aceptacion.** Simular silencio de fuente y pérdida de transporte y comprobar diferenciación. Registrar versión, ambiente, resultado y límites observados. Un cambio de la política, el mecanismo o la frontera que sustentó la prueba exige revisar el alcance afectado.
## Navegación
[Detección y trazabilidad](../../fundamentos/contexto-previo.md) · [Implementaciones, gaps y excepciones](../../../_interno/registros/README.md) · [Controles del catálogo](../../../_interno/controles-internos/README.md)

## Referencias del dominio

[Vista de contexto](vistas/contexto.md) · [Patrón: Correlación entre dominios de confianza](../../patrones/correlacion-entre-dominios-de-confianza.md) · [Criterio compartido: Reconstrucción de secuencia con pérdida parcial](../../controles/reconstruccion-de-secuencia-con-perdida-parcial.md)

## Alcance de las fuentes

[reglas de oro, §4.2.4](../../../_interno/marcos-y-fuentes/normativa-interna/si-nor-09/reglas-de-oro.md). Referencia de revisión para el ámbito indicado. Los detalles del target son criterios de ingeniería propuestos; cualquier obligación específica debe cotejarse con el texto vigente.
