# Validación — Separación de configuración y secretos

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Subir una variable de laboratorio con forma de secreto | El pipeline falla | Registro del pipeline | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Cargar una variable sin ámbito | Se rechaza | Registro del pipeline | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Arrancar la aplicación con una variable de laboratorio sensible | El valor no aparece en el registro | Registro de la aplicación | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar la configuración inyectada | Solo hay referencias | Configuración inyectada | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
