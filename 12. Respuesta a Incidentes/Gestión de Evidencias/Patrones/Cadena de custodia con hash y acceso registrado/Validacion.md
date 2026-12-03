# Validación — Cadena de custodia con hash y acceso registrado

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Acceder a la evidencia de otro caso de laboratorio | Se rechaza | Registro del repositorio | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Cargar una evidencia de laboratorio sin hash | Se rechaza | Registro del repositorio | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Intentar modificar una evidencia de laboratorio | Se impide | Registro del repositorio | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Intentar eliminar una evidencia bajo bloqueo | Se impide | Registro del repositorio | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
