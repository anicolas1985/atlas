---
id: gestion-de-secretos-para-aplicaciones
version: "0.1"
estado: propuesta
---
# Gestión de secretos para aplicaciones
## ¿Qué preguntas responde esta referencia?
¿Dónde guardo una API key y cómo la obtiene únicamente la carga autorizada? ¿Qué debe sostenerse ante una falla y con qué evidencia se verifica?
## Target y decisión crítica
Separar referencia y valor; el gestor corporativo aprobado autoriza la entrega por identidad y ambiente.
## Contexto, alcance y frontera
¿Necesito custodiar un secreto, usar una clave o administrar un certificado? La revisión identifica el actor que solicita la operación, el componente que toma la decisión y el punto donde se hace efectiva. 

**Dependencia de diseño.** [Identidad de cargas de trabajo](../../../identidad-y-autenticacion/arquitecturas-de-referencia/identidad-de-cargas-de-trabajo/README.md). En el current debe quedar documentado el alcance efectivamente heredado y la evidencia de la parte local.
## Falla, exposición y criterio de uso
Una instancia nueva sin credencial queda fuera de servicio; para instancias activas documentar caché, sesiones y revocación. Registrar el escenario, el supuesto que lo habilita y la condición que cambiaría la alternativa elegida. La evaluación de una implementación previa debe identificar el perfil y el evento que obliga a migrar.
## Verificación y current
**gestion-de-secretos-para-aplicaciones-aceptacion.** Probar consumidor permitido y denegado, rotación en destino y ausencia de valores sensibles en eventos. Registrar versión, ambiente, resultado y límites observados. Un cambio de la política, el mecanismo o la frontera que sustentó la prueba exige revisar el alcance afectado.
## Navegación
[Criptografía claves y secretos](../../README.md) · [Implementaciones, gaps y excepciones](../../../../registros/README.md) · [Controles del catálogo](../../../../controles-internos/README.md)

## Diseño, perfiles y ejemplos

- [preguntas rectoras](diseno/preguntas-rectoras.md)
- [contexto](vistas/contexto.md)
- [entrega y custodia](decisiones/entrega-y-custodia.md)
- [consumidor externo](perfiles/exposicion/consumidor-externo.md)
- [kubernetes](perfiles/implementacion/kubernetes.md)
- [maquina virtual](perfiles/implementacion/maquina-virtual.md)
- [aislamiento y revocacion](verificacion/aislamiento-y-revocacion.md)
- [Ejemplo · rotacion de credencial de base de datos](ejemplos/rotacion-de-credencial-de-base-de-datos.md)
- [Ejemplo · reemplazo de api key de tercero](ejemplos/reemplazo-de-api-key-de-tercero.md)
- [Ejemplo · credencial temporal para una tarea](ejemplos/credencial-temporal-para-una-tarea.md)

[Gestión de configuración y variables](../../../proteccion-de-plataformas-y-cargas-de-trabajo/arquitecturas-de-referencia/gestion-de-configuracion-y-variables/README.md) · [Fuente de custodia y rotación](../../../../marcos-y-fuentes/secretos.md)

## Referencias del dominio

[Vista de contexto](vistas/contexto.md) · [Patrón: Rotación con coexistencia temporal](../../patrones/rotacion-con-coexistencia-temporal.md) · [Criterio compartido: Ensayo de retiro de credencial](../../criterios-compartidos/ensayo-de-retiro-de-credencial.md)

## Alcance de las fuentes

[infraestructura cloud y kubernetes, §3.1 y 3.8](../../../../marcos-y-fuentes/normativa-interna/si-nor-09/infraestructura-cloud-y-kubernetes.md). Referencia de revisión para el ámbito indicado. Los detalles del target son criterios de ingeniería propuestos; cualquier obligación específica debe cotejarse con el texto vigente.
