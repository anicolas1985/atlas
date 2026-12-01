# Guía de redacción de ATLAS

Criterios de estilo para los documentos de ATLAS. Se redacta en español formal rioplatense: tratamiento de voseo en las indicaciones al lector y registro formal en el resto del texto, con la sobriedad propia de un documento normativo de banco.

## Tratamiento

- **Indicaciones al lector**: voseo. *Encontrá*, *Explorá*, *Comprobá*, *Registrá*, *Revisá*. Nunca *encuentra* ni *usted*.
- **Texto descriptivo**: impersonal o tercera persona. *El servicio valida el token.* *Se registra la versión.*
- **Obligaciones**: presente con sentido normativo, o *deberá* / *corresponde*. *Debe registrarse la versión.* *Corresponde revocar la credencial.*
- **Recomendaciones**: *conviene*, *se recomienda*. Diferenciarlas siempre de las obligaciones.
- No mezclar *vos* y *usted* dentro de una misma frase. No usar *tú*.

## Forma

- Oraciones cortas, con un solo sujeto y un solo verbo principal.
- Una idea por párrafo. Los párrafos de más de cinco líneas se dividen.
- Títulos en sentence case: *Criterios de aceptación*, no *Criterios De Aceptación*.
- Listas para enumerar requisitos o pasos; prosa para argumentar.
- Tablas para comparar y para navegar. Cada tabla tiene encabezado.
- Sin adjetivos de marketing (*robusto*, *potente*, *innovador*) ni superlativos.
- Sin muletillas (*a nivel de*, *en términos de*, *de cara a*, *el hecho de que*).

## Vocabulario

| Usar | Evitar | Motivo |
|---|---|---|
| arquitectura | diseño, blueprint | Término del catálogo. |
| ingeniería | implementación, artefacto (cuando se refiere a la ficha) | Distingue la ficha de distribución del artefacto. |
| patrón | plantilla, receta | Término del catálogo. |
| control | medida, check | Término del catálogo. |
| ficha | página, documento | Unidad de contenido. |
| criterio de aceptación | requisito de prueba | Término del catálogo. |
| capacidad OSA | área, categoría | Referencia a OSA. |
| configuración | config (en texto corrido) | Forma completa en prosa. |
| autenticación | auth (en texto corrido) | Forma completa en prosa. |
| credencial | clave (cuando se refiere a secretos) | Evita ambigüedad con *claves criptográficas*. |

Los términos técnicos en inglés se mantienen cuando son nombres propios o convenciones del oficio: *API*, *token*, *pipeline*, *Kubernetes*, *digest*, *GitOps*, *SBOM*. Se escriben en cursiva la primera vez si no son de uso general.

## Estructura de cada ficha

1. **Título**: nombre de la arquitectura, patrón o control.
2. **Frase de propósito**: una oración que responde *qué garantiza*. Sin verbo en infinitivo genérico.
3. **Alcance**: a qué aplica y a qué no.
4. **Contexto y necesidad**: el problema que resuelve.
5. **Diseño y fronteras**: qué se decide y dónde termina la responsabilidad.
6. **Criterios de aceptación**: verificables, redactados como obligaciones o condiciones.
7. **Relaciones**: bloque fijo con los cinco vínculos de la propuesta de estructura.
8. **Estado de revisión**: versión, fecha y responsable de la revisión.

## Ejemplos

| Mal | Bien |
|---|---|
| Tenés que revisar que el secreto esté cifrado. | Revisá que el secreto esté cifrado en reposo. |
| El sistema debería rotar las credenciales. | Corresponde rotar la credencial antes de su vencimiento. |
| Usted debe registrar la excepción. | Registrá la excepción con su fecha de vencimiento. |
| Esta solución es muy robusta y escalable. | La solución mantiene el acceso con un único punto de revocación. |
| Hay que ver si cumple. | Verificá el cumplimiento con el criterio CTL correspondiente. |

## Revisión

Antes de publicar una ficha, comprobar:

- [ ] Indicaciones en voseo y texto descriptivo en tercera persona.
- [ ] Ninguna mezcla de *vos* y *usted* en una misma frase.
- [ ] Términos del vocabulario respetados.
- [ ] Criterios de aceptación verificables.
- [ ] Bloque de relaciones completo, o marcado como pendiente.
- [ ] Enlaces validados.

La revisión de estilo es manual. La validación de enlaces y de estructura es automática y se propone en el plan de implementación.
