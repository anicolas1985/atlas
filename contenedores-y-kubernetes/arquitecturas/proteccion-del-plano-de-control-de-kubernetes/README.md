---
id: proteccion-del-plano-de-control-de-kubernetes
version: "0.1"
estado: propuesta
---
# Protección del plano de control de Kubernetes
## ¿Qué preguntas responde esta referencia?
¿Quién puede alterar las políticas del clúster? ¿Qué debe sostenerse ante una falla y con qué evidencia se verifica?
## Target y decisión crítica
Segregar administración del clúster de despliegue de aplicaciones y auditar cambios.
## Contexto, alcance y frontera
¿Bajo qué condiciones puede ejecutarse una carga? La revisión identifica el actor que solicita la operación, el componente que toma la decisión y el punto donde se hace efectiva. 

**Dependencia de diseño.** [Acceso privilegiado temporal](../../../autorizacion-y-accesos/arquitecturas/acceso-privilegiado-temporal/README.md). En el current debe quedar documentado el alcance efectivamente heredado y la evidencia de la parte local.
## Falla, exposición y criterio de uso
Proteger acceso de contingencia y su trazabilidad. Registrar el escenario, el supuesto que lo habilita y la condición que cambiaría la alternativa elegida. La evaluación de una implementación previa debe identificar el perfil y el evento que obliga a migrar.
## Verificación y current
**proteccion-del-plano-de-control-de-kubernetes-aceptacion.** Revisar permisos efectivos y demostrar que un desplegador carece de facultad para cambiar el control. Registrar versión, ambiente, resultado y límites observados. Un cambio de la política, el mecanismo o la frontera que sustentó la prueba exige revisar el alcance afectado.
## Navegación
[Protección de plataformas y cargas de trabajo](../../../cloud-e-infraestructura/fundamentos/contexto-previo.md) · [Implementaciones, gaps y excepciones](../../../_interno/registros/README.md) · [Controles del catálogo](../../../_interno/controles-internos/README.md)

## Referencias del dominio

[Vista de contexto](vistas/contexto.md) · [Patrón: Configuración efectiva por ambiente](../../../secretos-y-variables/patrones/configuracion-efectiva-por-ambiente.md) · [Criterio compartido: Contraste de parámetros declarados y aplicados](../../../secretos-y-variables/controles/contraste-de-parametros-declarados-y-aplicados.md)

## Alcance de las fuentes

[infraestructura cloud y kubernetes, §3.1 y 3.8](../../../_interno/marcos-y-fuentes/normativa-interna/si-nor-09/infraestructura-cloud-y-kubernetes.md). Referencia de revisión para el ámbito indicado. Los detalles del target son criterios de ingeniería propuestos; cualquier obligación específica debe cotejarse con el texto vigente.
