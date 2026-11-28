# Vista de contexto · Confirmación e integridad de operaciones

## ¿Qué propiedad cruza la frontera?
¿Qué aprobó exactamente la persona?

| Perspectiva | Lectura de diseño |
|---|---|
| Control en la frontera | Vincular la confirmación a los datos significativos y al estado de la operación. |
| Dependencia degradada | Si cambia importe o destinatario después de confirmar, requerir una decisión nueva. |
| Verificación | Cambiar un atributo en un escenario sintético y verificar que la confirmación anterior pierde efecto. |
