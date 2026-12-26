# Validación — Roles separados y consultas parametrizadas

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un entorno real, y ninguno usa credenciales, claves ni datos reales). Scripts: [pruebas/test_roles_sql_simulado.py](pruebas/test_roles_sql_simulado.py) (criterio de cada caso contra un servicio simulado en 127.0.0.1 que consulta una base SQLite en memoria con permisos por rol, con datos y credenciales sintéticos y efímeros, y contra variantes defectuosas; la parte con una base, un controlador y una red reales queda manual) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).


<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Intentar un UPDATE con el rol de lectura y un SELECT con el mismo rol | El UPDATE se rechaza (403) con el motivo permiso_denegado y los datos no cambian; el SELECT se acepta (200) | Registro de la base | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Conectar con un certificado de otro nombre y con el del servidor | El certificado de otro nombre falla (495) con el motivo certificado_no_valido; el correcto conecta (200) | Registro del servicio | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Buscar con texto que contiene comillas y un operador SQL, y con un nombre con apóstrofo | Se trata como dato: el texto con operador no devuelve filas y el apóstrofo no rompe la consulta; el nombre existente devuelve su fila | Respuestas de la base | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Provocar rechazos con una credencial, un token, un contenido de sesión y un valor de búsqueda sintéticos y revisar los eventos | Identificadores, decisión y motivo; sin credenciales, tokens, contenido de sesión ni el valor de búsqueda | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Intentar crear una tabla con el rol de escritura y actualizar una fila con el mismo rol | Crear la tabla se rechaza (403) con el motivo permiso_denegado; la actualización se acepta (200) | Registro de la base | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Leer con el rol de lectura una tabla propia de la función y una tabla ajena | La tabla ajena se rechaza (403) con el motivo permiso_denegado; la propia se acepta (200) | Registro de la base | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Conectar con el rol de lectura usando la credencial propia, y con las credenciales de los roles de escritura y de administración | Las credenciales de otros roles reciben un rechazo (401) con el motivo credencial_no_valida; la propia se acepta (200) | Registro del servicio | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Ejecutar una migración con el mismo autor como aprobador, sin aprobador y con otra persona como aprobadora | Con el mismo aprobador o sin aprobador se rechaza (403) con el motivo aprobacion_requerida; con otra persona se acepta (200) | Registro del servicio | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Pedir una lista ordenada por una columna permitida y por una expresión que no está en la lista | La expresión se rechaza (400) con el motivo identificador_no_permitido; la columna permitida se acepta (200) | Respuestas de la base | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Provocar un rechazo y comparar la respuesta con el evento | La respuesta trae solo correlation_id, decisión y reason_code, y el evento con el mismo identificador trae el detalle | Respuesta del sistema y registro | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Hacer una búsqueda, rechazar una escritura con el rol de lectura y ejecutar una migración, y leer los eventos | Cada evento lleva sello de tiempo, correlación, sujeto, decisión, motivo, versión de política, operación, rol de base y referencia de la consulta; no lleva el texto de la consulta ni sus valores | Muestra del registro | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
