---
id: conectividad-privada-entre-entornos
version: "0.1"
estado: propuesta
---
# Conectividad privada entre entornos
## ¿Qué preguntas responde esta referencia?
¿Qué confianza agrega una interconexión privada? ¿Qué debe sostenerse ante una falla y con qué evidencia se verifica?
## Target y decisión crítica
Limitar rutas, participantes y servicios alcanzables y documentar autenticación en cada extremo.
## Contexto, alcance y frontera
¿Qué caminos de red deben existir y quién puede utilizarlos? La revisión identifica el actor que solicita la operación, el componente que toma la decisión y el punto donde se hace efectiva. 

**Dependencia de diseño.** [Segmentación entre zonas de confianza](../segmentacion-entre-zonas-de-confianza/README.md). En el current debe quedar documentado el alcance efectivamente heredado y la evidencia de la parte local.
## Falla, exposición y criterio de uso
Un cambio de rutas o identidad requiere revalidación. Registrar el escenario, el supuesto que lo habilita y la condición que cambiaría la alternativa elegida. La evaluación de una implementación previa debe identificar el perfil y el evento que obliga a migrar.
## Verificación y current
**conectividad-privada-entre-entornos-aceptacion.** Contrastar rutas anunciadas y alcanzabilidad de servicios fuera de alcance. Registrar versión, ambiente, resultado y límites observados. Un cambio de la política, el mecanismo o la frontera que sustentó la prueba exige revisar el alcance afectado.
## Navegación
[Segmentación y comunicaciones seguras](../../fundamentos/contexto-previo.md) · [Implementaciones, gaps y excepciones](../../../_interno/registros/README.md) · [Controles del catálogo](../../../_interno/controles-internos/README.md)

## Referencias del dominio

[Vista de contexto](vistas/contexto.md) · [Patrón: Lista de flujos autorizados](../../patrones/lista-de-flujos-autorizados.md) · [Criterio compartido: Comprobación de caminos permitidos y denegados](../../controles/comprobacion-de-caminos-permitidos-y-denegados.md)

## Alcance de las fuentes

[cifrado, §4](../../../_interno/marcos-y-fuentes/normativa-interna/si-nor-09/cifrado.md). Referencia de revisión para el ámbito indicado. Los detalles del target son criterios de ingeniería propuestos; cualquier obligación específica debe cotejarse con el texto vigente.
