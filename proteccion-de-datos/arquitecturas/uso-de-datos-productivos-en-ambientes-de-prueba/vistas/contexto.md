# Vista de contexto · Uso de datos productivos en ambientes de prueba

## ¿Qué propiedad cruza la frontera?
¿Qué información puede salir hacia un entorno de prueba?

| Perspectiva | Lectura de diseño |
|---|---|
| Control en la frontera | Seleccionar atributos mínimos y transformar identificadores antes de la copia. |
| Dependencia degradada | Ante una columna nueva sin tratamiento se detiene la transferencia. |
| Verificación | Usar datos sintéticos para verificar transformación, relaciones y tratamiento de columnas nuevas. |
