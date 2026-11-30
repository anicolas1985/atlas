# Vista de contexto · Autorización entre servicios

## ¿Qué propiedad cruza la frontera?
¿Cómo limitar un servicio que opera por cuenta propia?

| Perspectiva | Lectura de diseño |
|---|---|
| Control en la frontera | Asignar permisos a la identidad del servicio y al propósito de la integración. |
| Dependencia degradada | Ante una credencial inválida denegar antes de ejecutar acciones. |
| Verificación | Comprobar acción habilitada y acción fuera del permiso en el servicio destino. |
