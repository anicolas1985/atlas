# Validación — Verificación de modelo antes de carga

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Descargar un artefacto de laboratorio con otro digest | Se rechaza | Registro del verificador | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Presentar un artefacto de laboratorio en un formato con ejecución al cargar | Se rechaza | Registro del verificador | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Intentar una conexión externa desde el entorno del modelo | Se bloquea | Registro de red | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
