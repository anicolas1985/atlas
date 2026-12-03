# Validación — Validación en servidor y consultas parametrizadas

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Enviar un campo no definido y uno demasiado largo | Se rechazan | Registro del backend | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Enviar `' OR '1'='1` en un campo de búsqueda de laboratorio | Se trata como texto | Registro de la base | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Intentar una operación fuera del rol | Se rechaza | Registro de la base | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Guardar `<script>` en un nombre y mostrarlo | Se muestra como texto | Respuesta del backend | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
