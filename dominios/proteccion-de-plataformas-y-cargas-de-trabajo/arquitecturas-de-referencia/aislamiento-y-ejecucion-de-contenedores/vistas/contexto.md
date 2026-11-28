# Vista de contexto · Aislamiento y ejecución de contenedores

## ¿Qué propiedad cruza la frontera?
¿Qué recursos y permisos puede usar el proceso?

| Perspectiva | Lectura de diseño |
|---|---|
| Control en la frontera | Limitar identidades, montajes y permisos al mínimo requerido por la carga. |
| Dependencia degradada | Ante una violación de política, impedir el ingreso o aislar según el punto de control. |
| Verificación | Comparar manifiesto y estado efectivo y probar separación de recursos en un entorno controlado. |
