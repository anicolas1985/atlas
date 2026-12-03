# Validación — Plan revisado y aplicación por identidad separada

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Revisar el almacenamiento del estado | Está cifrado y con acceso mínimo | Inspección del almacenamiento | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Modificar el plan tras la aprobación | La aplicación se rechaza | Registro del runner | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Intentar una acción fuera del alcance desde la identidad de aplicación | Se rechaza | Registro del proveedor | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Proponer un plan que hace público un almacenamiento | El gate lo bloquea | Registro del gate | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
