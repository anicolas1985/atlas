# Validación — Validación en servidor y consultas parametrizadas

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Enviar un campo no definido y uno demasiado largo | Se rechazan | Registro del backend | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Enviar `' OR '1'='1` en un campo de búsqueda de laboratorio | Se trata como texto | Registro de la base | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Con el rol de la aplicación, intentar leer una tabla no relacionada y una sentencia que altere el esquema | Se rechaza | Registro de la base | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Guardar `<script>` en un nombre y mostrarlo | Se muestra como texto | Respuesta del backend | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
| <a id="v06"></a>V06 | Provocar un fallo de validación y un error de base con datos sintéticos y leer la respuesta y el registro | La respuesta es genérica y trae el correlation_id; no incluye texto SQL, nombres de tabla, rutas ni traza; el detalle está solo en el registro | Respuesta del backend y registro | Manual (guía en la colección y aquí) |
| <a id="v07"></a>V07 | Enviar un nombre con CR y LF y un texto que imite una entrada de registro | El registro tiene una sola entrada por petición, con el valor escapado y acotado; no aparece una entrada falsa | Muestra del registro | Manual (guía en la colección y aquí) |
| <a id="v08"></a>V08 | Enviar un cuerpo mayor que el límite del laboratorio y otro con anidamiento mayor que el máximo | Ambos se rechazan antes de analizarse; el consumo del backend no crece con el tamaño enviado | Respuesta, registro y métrica de consumo del laboratorio | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
