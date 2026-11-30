---
id: aislamiento-de-cuentas-y-ambientes-cloud
version: "0.1"
estado: propuesta
---
# Aislamiento de cuentas y ambientes cloud
## ¿Qué preguntas responde esta referencia?
¿Qué impide acceder de desarrollo a producción? ¿Qué debe sostenerse ante una falla y con qué evidencia se verifica?
## Target y decisión crítica
Separar identidades, cuentas y fronteras administrativas; documentar cruces autorizados.
## Contexto, alcance y frontera
¿Bajo qué condiciones puede ejecutarse una carga? La revisión identifica el actor que solicita la operación, el componente que toma la decisión y el punto donde se hace efectiva. 

**Dependencia de diseño.** [Acceso privilegiado temporal](../../../autorizacion-y-accesos/arquitecturas/acceso-privilegiado-temporal/README.md). En el current debe quedar documentado el alcance efectivamente heredado y la evidencia de la parte local.
## Falla, exposición y criterio de uso
Una relación de confianza nueva exige reevaluar aislamiento. Registrar el escenario, el supuesto que lo habilita y la condición que cambiaría la alternativa elegida. La evaluación de una implementación previa debe identificar el perfil y el evento que obliga a migrar.
## Verificación y current
**aislamiento-de-cuentas-y-ambientes-cloud-aceptacion.** Probar matriz de acceso entre ambientes y conservar resultado y políticas efectivas. Registrar versión, ambiente, resultado y límites observados. Un cambio de la política, el mecanismo o la frontera que sustentó la prueba exige revisar el alcance afectado.
## Navegación
[Protección de plataformas y cargas de trabajo](../../fundamentos/contexto-previo.md) · [Implementaciones, gaps y excepciones](../../../_interno/registros/README.md) · [Controles del catálogo](../../../_interno/controles-internos/README.md)

## Referencias del dominio

[Vista de contexto](vistas/contexto.md) · [Patrón: Configuración efectiva por ambiente](../../../secretos-y-variables/patrones/configuracion-efectiva-por-ambiente.md) · [Criterio compartido: Contraste de parámetros declarados y aplicados](../../../secretos-y-variables/controles/contraste-de-parametros-declarados-y-aplicados.md)

## Alcance de las fuentes

[infraestructura cloud y kubernetes, §3.1 y 3.5](../../../_interno/marcos-y-fuentes/normativa-interna/si-nor-09/infraestructura-cloud-y-kubernetes.md). Referencia de revisión para el ámbito indicado. Los detalles del target son criterios de ingeniería propuestos; cualquier obligación específica debe cotejarse con el texto vigente.
