# Vista de contexto · Publicación de APIs mediante gateway

## ¿Qué propiedad cruza la frontera?
¿Qué controla el gateway y qué controla la API?

| Perspectiva | Lectura de diseño |
|---|---|
| Control en la frontera | Validar acceso a la ruta en el gateway y autorización por recurso en el componente con contexto de negocio. |
| Dependencia degradada | Restringir rutas alternativas y documentar fallas de dependencias de autorización. |
| Verificación | Verificar trazabilidad, ruta permitida y rechazo para otro titular con el mismo rol. |
