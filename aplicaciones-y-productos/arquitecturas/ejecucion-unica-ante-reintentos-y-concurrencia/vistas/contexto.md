# Vista de contexto · Ejecución única ante reintentos y concurrencia

## ¿Qué propiedad cruza la frontera?
¿Cómo evitar dos efectos económicos por una misma intención?

| Perspectiva | Lectura de diseño |
|---|---|
| Control en la frontera | Identificar la intención y persistir atómicamente su resultado o su estado recuperable. |
| Dependencia degradada | Una respuesta perdida requiere consultar el estado antes de repetir el efecto. |
| Verificación | Reenviar solicitudes simultáneas y verificar un solo asiento o efecto final. |
