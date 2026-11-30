---
id: aislamiento-y-ejecucion-de-contenedores
version: "0.1"
estado: propuesta
---
# Aislamiento y ejecución de contenedores
## ¿Qué preguntas responde esta referencia?
¿Qué recursos y permisos puede usar el proceso? ¿Qué debe sostenerse ante una falla y con qué evidencia se verifica?
## Target y decisión crítica
Limitar identidades, montajes y permisos al mínimo requerido por la carga.
## Contexto, alcance y frontera
¿Bajo qué condiciones puede ejecutarse una carga? La revisión identifica el actor que solicita la operación, el componente que toma la decisión y el punto donde se hace efectiva. 

**Dependencia de diseño.** [Identidad de cargas de trabajo](../../../identidad-y-autenticacion/arquitecturas/identidad-de-cargas-de-trabajo/README.md). En el current debe quedar documentado el alcance efectivamente heredado y la evidencia de la parte local.
## Falla, exposición y criterio de uso
Ante una violación de política, impedir el ingreso o aislar según el punto de control. Registrar el escenario, el supuesto que lo habilita y la condición que cambiaría la alternativa elegida. La evaluación de una implementación previa debe identificar el perfil y el evento que obliga a migrar.
## Verificación y current
**aislamiento-y-ejecucion-de-contenedores-aceptacion.** Comparar manifiesto y estado efectivo y probar separación de recursos en un entorno controlado. Registrar versión, ambiente, resultado y límites observados. Un cambio de la política, el mecanismo o la frontera que sustentó la prueba exige revisar el alcance afectado.
## Navegación
[Protección de plataformas y cargas de trabajo](../../../cloud-e-infraestructura/fundamentos/contexto-previo.md) · [Implementaciones, gaps y excepciones](../../../_interno/registros/README.md) · [Controles del catálogo](../../../_interno/controles-internos/README.md)

## Referencias del dominio

[Vista de contexto](vistas/contexto.md) · [Patrón: Configuración efectiva por ambiente](../../../secretos-y-variables/patrones/configuracion-efectiva-por-ambiente.md) · [Criterio compartido: Contraste de parámetros declarados y aplicados](../../../secretos-y-variables/controles/contraste-de-parametros-declarados-y-aplicados.md)

## Alcance de las fuentes

[infraestructura cloud y kubernetes, §3.3](../../../_interno/marcos-y-fuentes/normativa-interna/si-nor-09/infraestructura-cloud-y-kubernetes.md). Referencia de revisión para el ámbito indicado. Los detalles del target son criterios de ingeniería propuestos; cualquier obligación específica debe cotejarse con el texto vigente.
