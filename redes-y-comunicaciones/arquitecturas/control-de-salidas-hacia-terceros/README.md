---
id: control-de-salidas-hacia-terceros
version: "0.1"
estado: propuesta
---
# Control de salidas hacia terceros
## ¿Qué preguntas responde esta referencia?
¿Qué destinos externos necesita cada carga? ¿Qué debe sostenerse ante una falla y con qué evidencia se verifica?
## Target y decisión crítica
Acotar salidas por carga y finalidad, registrar destino y decisión.
## Contexto, alcance y frontera
¿Qué caminos de red deben existir y quién puede utilizarlos? La revisión identifica el actor que solicita la operación, el componente que toma la decisión y el punto donde se hace efectiva. 

**Dependencia de diseño.** [Segmentación entre zonas de confianza](../segmentacion-entre-zonas-de-confianza/README.md). En el current debe quedar documentado el alcance efectivamente heredado y la evidencia de la parte local.
## Falla, exposición y criterio de uso
Definir comportamiento ante pérdida de resolución o intermediario. Registrar el escenario, el supuesto que lo habilita y la condición que cambiaría la alternativa elegida. La evaluación de una implementación previa debe identificar el perfil y el evento que obliga a migrar.
## Verificación y current
**control-de-salidas-hacia-terceros-aceptacion.** Verificar salida permitida, destino denegado y registro correlacionado. Registrar versión, ambiente, resultado y límites observados. Un cambio de la política, el mecanismo o la frontera que sustentó la prueba exige revisar el alcance afectado.
## Navegación
[Segmentación y comunicaciones seguras](../../fundamentos/contexto-previo.md) · [Implementaciones, gaps y excepciones](../../../_interno/registros/README.md) · [Controles del catálogo](../../../_interno/controles-internos/README.md)

## Referencias del dominio

[Vista de contexto](vistas/contexto.md) · [Patrón: Lista de flujos autorizados](../../patrones/lista-de-flujos-autorizados.md) · [Criterio compartido: Comprobación de caminos permitidos y denegados](../../controles/comprobacion-de-caminos-permitidos-y-denegados.md)

## Alcance de las fuentes

[infraestructura cloud y kubernetes, §3.5](../../../_interno/marcos-y-fuentes/normativa-interna/si-nor-09/infraestructura-cloud-y-kubernetes.md). Referencia de revisión para el ámbito indicado. Los detalles del target son criterios de ingeniería propuestos; cualquier obligación específica debe cotejarse con el texto vigente.
