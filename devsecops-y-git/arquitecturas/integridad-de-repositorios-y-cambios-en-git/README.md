---
id: integridad-de-repositorios-y-cambios-en-git
version: "0.1"
estado: propuesta
---
# Integridad de repositorios y cambios en Git
## ¿Qué preguntas responde esta referencia?
¿Quién puede modificar código, pipeline y reglas de aprobación? ¿Qué debe sostenerse ante una falla y con qué evidencia se verifica?
## Target y decisión crítica
Proteger cambios críticos y separar revisión de escritura y bypass administrativo.
## Contexto, alcance y frontera
¿Qué prueba que lo desplegado corresponde al cambio revisado? La revisión identifica el actor que solicita la operación, el componente que toma la decisión y el punto donde se hace efectiva. 

**Dependencia de diseño.** [Identidad de cargas de trabajo](../../../identidad-y-autenticacion/arquitecturas/identidad-de-cargas-de-trabajo/README.md). En el current debe quedar documentado el alcance efectivamente heredado y la evidencia de la parte local.
## Falla, exposición y criterio de uso
Toda excepción de emergencia requiere trazabilidad y revisión posterior. Registrar el escenario, el supuesto que lo habilita y la condición que cambiaría la alternativa elegida. La evaluación de una implementación previa debe identificar el perfil y el evento que obliga a migrar.
## Verificación y current
**integridad-de-repositorios-y-cambios-en-git-aceptacion.** Comparar permisos efectivos, intentos denegados y evidencia de revisión sobre un PR de prueba. Registrar versión, ambiente, resultado y límites observados. Un cambio de la política, el mecanismo o la frontera que sustentó la prueba exige revisar el alcance afectado.
## Navegación
[Integridad del software y cadena de suministro](../../fundamentos/contexto-previo.md) · [Implementaciones, gaps y excepciones](../../../_interno/registros/README.md) · [Controles del catálogo](../../../_interno/controles-internos/README.md)

## Referencias del dominio

[Vista de contexto](vistas/contexto.md) · [Patrón: Promoción por identidad inmutable](../../patrones/promocion-por-identidad-inmutable.md) · [Criterio compartido: Comparación de digest evaluado y desplegado](../../controles/comparacion-de-digest-evaluado-y-desplegado.md)

## Alcance de las fuentes

[reglas de oro, §4.2.3](../../../_interno/marcos-y-fuentes/normativa-interna/si-nor-09/reglas-de-oro.md). Referencia de revisión para el ámbito indicado. Los detalles del target son criterios de ingeniería propuestos; cualquier obligación específica debe cotejarse con el texto vigente.
