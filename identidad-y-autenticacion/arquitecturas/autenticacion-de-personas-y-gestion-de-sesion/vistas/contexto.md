# Vista de contexto · Autenticación de personas y gestión de sesión

## ¿Qué propiedad cruza la frontera?
¿Cuándo debe volver a autenticarse el usuario?

| Perspectiva | Lectura de diseño |
|---|---|
| Control en la frontera | Definir vigencia y revocación de sesión según operación y contexto. |
| Dependencia degradada | Una sesión revocada debe perder acceso dentro del plazo justificado en el perfil. |
| Verificación | Probar vencimiento, revocación y sesión concurrente en todos los componentes que la aceptan. |
