# Validación — Política este-oeste por identidad de workload

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Una carga de laboratorio sin permiso intenta la misma conexión | Se rechaza | Registro de enforcement | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Cambiar la etiqueta de una carga de laboratorio | No obtiene el permiso | Registro de enforcement | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Observar un flujo legítimo que la política no contempla | Aparece antes de imponer | Telemetría de observación | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
