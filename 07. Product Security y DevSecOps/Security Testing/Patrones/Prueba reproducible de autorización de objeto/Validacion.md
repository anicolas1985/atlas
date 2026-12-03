# Validación — Prueba reproducible de autorización de objeto

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Apuntar la prueba a un destino no autorizado | Se rechaza | Registro del ejecutor | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Revisar el conjunto de datos del laboratorio | No hay datos reales | Inventario del conjunto de datos | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Pedir un objeto de otro tenant con la identidad de laboratorio | 403 o 404 y sin datos | Resultado de la prueba | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
