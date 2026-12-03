# Validación — Adquisición y análisis de copia verificada

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Intentar escribir sobre la imagen original de laboratorio | Se impide | Registro del custodio | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Modificar un byte de la copia de laboratorio | La verificación falla | Registro del custodio | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Intentar una conexión externa desde el entorno forense | Se bloquea | Registro de red | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
