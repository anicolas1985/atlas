# Vista de contexto · Emisión renovación y revocación de certificados

## ¿Qué propiedad cruza la frontera?
¿Qué debe ocurrir antes del vencimiento o ante compromiso?

| Perspectiva | Lectura de diseño |
|---|---|
| Control en la frontera | Inventariar emisor, consumidor, vínculo con clave privada y proceso de renovación. |
| Dependencia degradada | Una cadena inválida debe producir el comportamiento previsto por el perfil. |
| Verificación | Probar renovación completa, recarga en consumidores y rechazo de una cadena inválida. |
