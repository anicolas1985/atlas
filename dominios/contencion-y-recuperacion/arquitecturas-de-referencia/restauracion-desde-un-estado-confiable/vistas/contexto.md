# Vista de contexto · Restauración desde un estado confiable

## ¿Qué propiedad cruza la frontera?
¿Cómo comprobar la integridad del estado restaurado?

| Perspectiva | Lectura de diseño |
|---|---|
| Control en la frontera | Proteger copias y verificar datos, configuración e identidades antes de reabrir servicio. |
| Dependencia degradada | Si falla la validación, mantener el entorno aislado. |
| Verificación | Restaurar una muestra y reconciliar registros y permisos con una referencia confiable. |
