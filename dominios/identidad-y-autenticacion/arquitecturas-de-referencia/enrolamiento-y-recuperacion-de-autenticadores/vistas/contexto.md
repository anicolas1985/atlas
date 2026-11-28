# Vista de contexto · Enrolamiento y recuperación de autenticadores

## ¿Qué propiedad cruza la frontera?
¿Cómo se recupera el acceso sin rebajar la garantía de identidad?

| Perspectiva | Lectura de diseño |
|---|---|
| Control en la frontera | Vincular el nuevo autenticador al titular verificado y retirar el anterior según el escenario. |
| Dependencia degradada | Una recuperación interrumpida debe dejar un estado inequívoco. |
| Verificación | Verificar identidad, notificación y estado de ambos autenticadores ante reintentos. |
