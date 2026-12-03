# Validación — Firewall entre zona de aplicación y datos

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Intentar conectar al puerto de la base desde un equipo de laboratorio | Se deniega y se registra | Registro del firewall | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Intentar un puerto no declarado desde la aplicación | Se deniega | Registro del firewall | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Conectar a la base sin credenciales desde la zona permitida | Se rechaza | Registro de la base | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Provocar varias denegaciones seguidas | Quedan registradas | Registro del firewall | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
