# Vista de contexto · Integridad de repositorios y cambios en Git

## ¿Qué propiedad cruza la frontera?
¿Quién puede modificar código, pipeline y reglas de aprobación?

| Perspectiva | Lectura de diseño |
|---|---|
| Control en la frontera | Proteger cambios críticos y separar revisión de escritura y bypass administrativo. |
| Dependencia degradada | Toda excepción de emergencia requiere trazabilidad y revisión posterior. |
| Verificación | Comparar permisos efectivos, intentos denegados y evidencia de revisión sobre un PR de prueba. |
