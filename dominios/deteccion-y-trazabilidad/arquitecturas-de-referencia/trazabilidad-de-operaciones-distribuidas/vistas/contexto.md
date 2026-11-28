# Vista de contexto · Trazabilidad de operaciones distribuidas

## ¿Qué propiedad cruza la frontera?
¿Cómo unir una operación sin registrar datos sensibles?

| Perspectiva | Lectura de diseño |
|---|---|
| Control en la frontera | Propagar identificadores de correlación y relacionar identidad, decisión y resultado. |
| Dependencia degradada | Si se pierde contexto, marcar el tramo de trazabilidad incompleta. |
| Verificación | Reconstruir una operación de prueba entre componentes sin copiar payloads sensibles. |
