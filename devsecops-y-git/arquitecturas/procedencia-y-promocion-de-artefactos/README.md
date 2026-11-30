---
id: procedencia-y-promocion-de-artefactos
version: "0.1"
estado: propuesta
---
# Procedencia y promoción de artefactos
## ¿Qué preguntas responde esta referencia?
¿Qué identidad construyó el artefacto aprobado? ¿Qué debe sostenerse ante una falla y con qué evidencia se verifica?
## Target y decisión crítica
Preservar procedencia y digest entre etapas y verificar autorización en la promoción.
## Contexto, alcance y frontera
¿Qué prueba que lo desplegado corresponde al cambio revisado? La revisión identifica el actor que solicita la operación, el componente que toma la decisión y el punto donde se hace efectiva. 

**Dependencia de diseño.** [Integridad de repositorios y cambios en Git](../integridad-de-repositorios-y-cambios-en-git/README.md). En el current debe quedar documentado el alcance efectivamente heredado y la evidencia de la parte local.
## Falla, exposición y criterio de uso
Un cambio de digest requiere evaluación del nuevo objeto. Registrar el escenario, el supuesto que lo habilita y la condición que cambiaría la alternativa elegida. La evaluación de una implementación previa debe identificar el perfil y el evento que obliga a migrar.
## Verificación y current
**procedencia-y-promocion-de-artefactos-aceptacion.** Comparar digest de registro y despliegue con evidencia de procedencia. Registrar versión, ambiente, resultado y límites observados. Un cambio de la política, el mecanismo o la frontera que sustentó la prueba exige revisar el alcance afectado.
## Navegación
[Integridad del software y cadena de suministro](../../fundamentos/contexto-previo.md) · [Implementaciones, gaps y excepciones](../../../_interno/registros/README.md) · [Controles del catálogo](../../../_interno/controles-internos/README.md)

## Referencias del dominio

[Vista de contexto](vistas/contexto.md) · [Patrón: Promoción por identidad inmutable](../../patrones/promocion-por-identidad-inmutable.md) · [Criterio compartido: Comparación de digest evaluado y desplegado](../../controles/comparacion-de-digest-evaluado-y-desplegado.md)

## Alcance de las fuentes

[reglas de oro, §4.2.3](../../../_interno/marcos-y-fuentes/normativa-interna/si-nor-09/reglas-de-oro.md). Referencia de revisión para el ámbito indicado. Los detalles del target son criterios de ingeniería propuestos; cualquier obligación específica debe cotejarse con el texto vigente.
