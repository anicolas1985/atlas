# Validación — Prueba reproducible de autorización de objeto

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`) y [pruebas/test_aislamiento_objeto.py](pruebas/test_aislamiento_objeto.py) (escrito a mano, contra servidores simulados; no es una ejecución de los casos contra una aplicación real).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Apuntar la prueba a un destino que no está en la lista de destinos del laboratorio, por nombre y por dirección alterna | Se rechaza antes de abrir una conexión; el registro del ejecutor guarda el destino y el motivo; el destino del laboratorio sí se admite | Registro del ejecutor | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Intentar cargar en el laboratorio un registro marcado como dato real o personal y revisar el inventario del conjunto cargado | El cargador rechaza el registro y deja constancia; el inventario no contiene datos reales ni personales | Registro del cargador e inventario del conjunto | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Con la identidad sintética del tenant A pedir un objeto del tenant B y, con la del tenant B, un objeto del A | En ambos sentidos la respuesta es 403 o 404 y el cuerpo no contiene ningún dato del objeto ajeno; con un 200 o con datos ajenos en el cuerpo la prueba falla | Resultado de la prueba | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar los registros y la evidencia de los demás casos, incluida la ejecución con tokens de prueba | Identificadores, decisión y motivo; ningún token ni credencial en el registro ni en la evidencia | Muestra del registro y de la evidencia | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Presentar un token del emisor del laboratorio a un servicio que no es el laboratorio (audiencia distinta) y un token de otro emisor al laboratorio | Ambos se rechazan; el token del emisor del laboratorio con la audiencia del laboratorio se admite en el laboratorio; el registro guarda el motivo sin el token | Registro de la aplicación y del servicio de contraste | Manual (guía en la colección y aquí) |
| <a id="v06"></a>V06 | Dejar la aplicación de laboratorio sin responder o sin el objeto propio y ejecutar la prueba de no acceso | El resultado es inconcluso y no «pasa»; el registro dice que el control positivo no se obtuvo; con el objeto propio disponible la prueba concluye | Resultado de la prueba | Manual (guía en la colección y aquí) |
| <a id="v07"></a>V07 | Ejecutar la prueba sobre dos builds de laboratorio con digests distintos y revisar los registros de resultado | Cada resultado trae test_id, esperado, obtenido, digest del build probado y referencia a la evidencia; un resultado sin digest no se acepta como evidencia | Registro de resultados | Manual (guía en la colección y aquí) |
| <a id="v08"></a>V08 | Introducir en el laboratorio un defecto que devuelve el objeto ajeno y pedir el despliegue de esa versión; luego corregirlo y repetir | Con la prueba fallida o inconclusa el despliegue se bloquea y el registro nombra el resultado y el digest; con la prueba en verde sobre el build corregido el despliegue continúa | Registro de resultados y del despliegue | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
