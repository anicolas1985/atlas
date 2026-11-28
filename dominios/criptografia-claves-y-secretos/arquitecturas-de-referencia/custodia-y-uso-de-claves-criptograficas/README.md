---
id: custodia-y-uso-de-claves-criptograficas
version: "0.1"
estado: propuesta
---
# Custodia y uso de claves criptográficas
## ¿Qué preguntas responde esta referencia?
¿Quién puede usar una clave sin extraer su material? ¿Qué debe sostenerse ante una falla y con qué evidencia se verifica?
## Target y decisión crítica
Separar permisos de administración y de uso para cada propósito criptográfico.
## Contexto, alcance y frontera
¿Necesito custodiar un secreto, usar una clave o administrar un certificado? La revisión identifica el actor que solicita la operación, el componente que toma la decisión y el punto donde se hace efectiva. 
## Falla, exposición y criterio de uso
Ante compromiso, inventariar datos y dependencias antes de retirar la versión afectada. Registrar el escenario, el supuesto que lo habilita y la condición que cambiaría la alternativa elegida. La evaluación de una implementación previa debe identificar el perfil y el evento que obliga a migrar.
## Verificación y current
**custodia-y-uso-de-claves-criptograficas-acceptation.** Revisar políticas efectivas, prueba de uso permitido, exportación restringida y recuperación. Registrar versión, ambiente, resultado y límites observados. Un cambio de la política, el mecanismo o la frontera que sustentó la prueba exige revisar el alcance afectado.
## Navegación
[Criptografía claves y secretos](../../README.md) · [Implementaciones, gaps y excepciones](../../../../registros/README.md) · [Controles del catálogo](../../../../controles-internos/README.md)

## Referencias del dominio

[Vista de contexto](vistas/contexto.md) · [Patrón: Rotación con coexistencia temporal](../../patrones/rotacion-con-coexistencia-temporal.md) · [Criterio compartido: Ensayo de retiro de credencial](../../criterios-compartidos/ensayo-de-retiro-de-credencial.md)
