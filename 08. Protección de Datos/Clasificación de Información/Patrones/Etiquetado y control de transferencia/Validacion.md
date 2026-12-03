# Validación — Etiquetado y control de transferencia

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Cambiar la etiqueta sin ser dueño | Se rechaza | Registro del motor | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Intentar transferir un dataset sin etiqueta | Se retiene para revisión | Registro del punto de salida | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Intentar sacar un dataset restringido de laboratorio | Se bloquea | Registro del punto de salida | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
