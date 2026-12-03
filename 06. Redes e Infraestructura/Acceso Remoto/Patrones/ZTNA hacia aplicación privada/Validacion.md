# Validación — ZTNA hacia aplicación privada

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Solicitar una aplicación no asignada | Se rechaza | Registro del broker | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Alterar la postura del dispositivo de laboratorio durante la sesión | Se corta o se reduce el acceso | Registro del broker | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Intentar llegar a otro sistema desde el túnel | No hay ruta | Registro de red | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Intentar una acción administrativa por el túnel de usuario | Se rechaza | Registro del broker | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
