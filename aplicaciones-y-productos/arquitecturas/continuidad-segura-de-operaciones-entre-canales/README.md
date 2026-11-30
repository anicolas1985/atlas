---
id: continuidad-segura-de-operaciones-entre-canales
version: "0.1"
estado: propuesta
---
# Continuidad segura de operaciones entre canales
## ¿Qué preguntas responde esta referencia?
¿Qué se conserva cuando una operación cambia de canal? ¿Qué debe sostenerse ante una falla y con qué evidencia se verifica?
## Target y decisión crítica
Vincular el traspaso a titular, operación, estado y vencimiento.
## Contexto, alcance y frontera
¿Qué condición de negocio debe preservarse de punta a punta? La revisión identifica el actor que solicita la operación, el componente que toma la decisión y el punto donde se hace efectiva. 

**Dependencia de diseño.** [Autenticación de personas y gestión de sesión](../../../identidad-y-autenticacion/arquitecturas/autenticacion-de-personas-y-gestion-de-sesion/README.md). En el current debe quedar documentado el alcance efectivamente heredado y la evidencia de la parte local.
## Falla, exposición y criterio de uso
Un traspaso vencido o ya consumido queda inutilizable. Registrar el escenario, el supuesto que lo habilita y la condición que cambiaría la alternativa elegida. La evaluación de una implementación previa debe identificar el perfil y el evento que obliga a migrar.
## Verificación y current
**continuidad-segura-de-operaciones-entre-canales-aceptacion.** Probar traspaso válido, cruce de titular y doble consumo. Registrar versión, ambiente, resultado y límites observados. Un cambio de la política, el mecanismo o la frontera que sustentó la prueba exige revisar el alcance afectado.
## Navegación
[Seguridad de productos digitales](../../fundamentos/contexto-previo.md) · [Implementaciones, gaps y excepciones](../../../_interno/registros/README.md) · [Controles del catálogo](../../../_interno/controles-internos/README.md)

## Referencias del dominio

[Vista de contexto](vistas/contexto.md) · [Patrón: Vinculación de intención y resultado](../../patrones/vinculacion-de-intencion-y-resultado.md) · [Criterio compartido: Reintento y reconciliación de estados](../../controles/reintento-y-reconciliacion-de-estados.md)

## Alcance de las fuentes

[movil, §3.3](../../../_interno/marcos-y-fuentes/normativa-interna/si-nor-09/movil.md). Referencia de revisión para el ámbito indicado. Los detalles del target son criterios de ingeniería propuestos; cualquier obligación específica debe cotejarse con el texto vigente.
