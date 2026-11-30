---
id: publicacion-de-apis-mediante-gateway
version: "0.1"
estado: propuesta
---
# Publicación de APIs mediante gateway
## ¿Qué preguntas responde esta referencia?
¿Qué controla el gateway y qué controla la API? ¿Qué debe sostenerse ante una falla y con qué evidencia se verifica?
## Target y decisión crítica
Validar acceso a la ruta en el gateway y autorización por recurso en el componente con contexto de negocio.
## Contexto, alcance y frontera
¿Dónde se autentica, autoriza y controla cada intercambio? La revisión identifica el actor que solicita la operación, el componente que toma la decisión y el punto donde se hace efectiva. 

**Dependencia de diseño.** [Autorización sobre recursos de negocio](../../../autorizacion-y-accesos/arquitecturas/autorizacion-sobre-recursos-de-negocio/README.md). En el current debe quedar documentado el alcance efectivamente heredado y la evidencia de la parte local.
## Falla, exposición y criterio de uso
Restringir rutas alternativas y documentar fallas de dependencias de autorización. Registrar el escenario, el supuesto que lo habilita y la condición que cambiaría la alternativa elegida. La evaluación de una implementación previa debe identificar el perfil y el evento que obliga a migrar.
## Verificación y current
**publicacion-de-apis-mediante-gateway-aceptacion.** Verificar trazabilidad, ruta permitida y rechazo para otro titular con el mismo rol. Registrar versión, ambiente, resultado y límites observados. Un cambio de la política, el mecanismo o la frontera que sustentó la prueba exige revisar el alcance afectado.
## Navegación
[Exposición segura de APIs e integraciones](../../fundamentos/contexto-previo.md) · [Implementaciones, gaps y excepciones](../../../_interno/registros/README.md) · [Controles del catálogo](../../../_interno/controles-internos/README.md)

## Referencias del dominio

[Vista de contexto](vistas/contexto.md) · [Patrón: Aplicación de controles en fronteras sucesivas](../../patrones/aplicacion-de-controles-en-fronteras-sucesivas.md) · [Criterio compartido: Correlación de decisión en gateway y servicio](../../controles/correlacion-de-decision-en-gateway-y-servicio.md)

## Alcance de las fuentes

[apis, §3.2](../../../_interno/marcos-y-fuentes/normativa-interna/si-nor-09/apis.md). Referencia de revisión para el ámbito indicado. Los detalles del target son criterios de ingeniería propuestos; cualquier obligación específica debe cotejarse con el texto vigente.

## Perfiles de diseño y verificación

- [¿Dónde se valida cada entrada y cómo se construye la salida?](../../perfiles/validacion-de-entradas-y-salidas.md)
