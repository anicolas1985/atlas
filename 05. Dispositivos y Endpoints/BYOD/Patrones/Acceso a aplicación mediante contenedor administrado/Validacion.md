# Validación — Acceso a aplicación mediante contenedor administrado

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Intentar acceder a datos laborales desde una aplicación no administrada | Se rechaza | Registro del broker | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Revisar lo que recolecta el broker | Solo señales de postura | Inventario de datos recolectados | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Revocar el acceso laboral a un dispositivo de laboratorio | Se borran solo los datos laborales | Registro del broker | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Intentar copiar datos laborales a una aplicación personal | Se bloquea | Registro de la aplicación | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
