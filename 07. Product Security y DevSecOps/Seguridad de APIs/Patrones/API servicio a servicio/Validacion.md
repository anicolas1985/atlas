# Validación — API servicio a servicio

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/lab/test_casos.py](pruebas/lab/test_casos.py) (casos con peticiones; los manuales se omiten con su guía), [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`) y la [colección de Postman](pruebas/postman/coleccion.postman_collection.json).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Servicio cliente con token y scope correctos | 200 | Respuesta y evento F07 | Automatizado (Postman y pytest) |
| <a id="v02"></a>V02 | Token válido sin el scope requerido | 403, sin datos | Evento del recurso | Automatizado (Postman y pytest) |
| <a id="v03"></a>V03 | Sin token, vencido, audiencia distinta o firma inválida | 401, sin consulta al recurso | Evento del Gateway | Automatizado (Postman y pytest) |
| <a id="v04"></a>V04 | Presentar un token válido con otro certificado o sin certificado | 401 | Evento del Gateway | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Pedir token con secreto compartido o con una assertion inválida | El AS rechaza (401) | Registro del Authorization Server | Manual (guía en la colección y aquí) |
| <a id="v06"></a>V06 | Superar la cuota por client_id en el laboratorio | 429 | Conteo y eventos | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Revisar los eventos generados por V01 a V06 | Sin token, assertion ni clave privada | Muestra de eventos del SIEM | Manual (guía en la colección y aquí) |
| <a id="v08"></a>V08 | Escanear repositorio, imagen y variables del servicio cliente | Sin credenciales en claro | Informe del escáner de secretos | Manual (guía en la colección y aquí) |
| <a id="v09"></a>V09 | Rotar la credencial y revocar un cliente | La credencial vieja deja de servir y el cliente revocado falla tras el vencimiento del token | Registro del AS y del almacén | Manual (guía en la colección y aquí) |
| <a id="v10"></a>V10 | Pedir un token con otro flujo y presentar un token vencido fuera de la tolerancia | El AS rechaza el flujo; el Gateway rechaza el token vencido | Registro del AS y del Gateway | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
