# Validación — Cuotas de costo en borde y aplicación

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Superar la cuota con tráfico autorizado de laboratorio | Se rechaza tras el límite | Registro del gateway | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Provocar un rechazo | Incluye el tiempo de reintento | Respuesta del gateway | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Revisar el origen de los umbrales | Provienen de pruebas | Informe de capacidad | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
