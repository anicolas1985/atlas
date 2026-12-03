# Validación — Aislamiento reversible y verificación

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Ordenar el aislamiento de un activo fuera del caso | Se rechaza | Registro del operador | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Aislar y revertir un activo de laboratorio | Se restablece | Registro del operador | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Intentar salir del aislamiento sin verificación | No se permite | Registro del operador | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
