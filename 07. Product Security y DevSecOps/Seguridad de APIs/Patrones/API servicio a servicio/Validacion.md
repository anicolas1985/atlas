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
| <a id="v05"></a>V05 | Pedir token con secreto compartido, con una assertion inválida o con una assertion ya usada (mismo jti) | El AS rechaza la solicitud. Fallo de autenticación del cliente: invalid_client (RFC 6749 §5.2: 401 si el cliente usó el encabezado Authorization; con client_assertion en el cuerpo puede ser 400) | Registro del Authorization Server | Manual (guía en la colección y aquí) |
| <a id="v06"></a>V06 | Superar la cuota por client_id en el laboratorio | 429 | Conteo y eventos | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Revisar en laboratorio un evento del gateway y uno del recurso. | El evento no contiene token, client_assertion ni clave privada, e incluye client_id. | Muestra de eventos del SIEM | Manual (guía en la colección y aquí) |
| <a id="v08"></a>V08 | Escanear repositorio, imagen y variables del servicio cliente | Sin credenciales en claro | Informe del escáner de secretos | Manual (guía en la colección y aquí) |
| <a id="v09"></a>V09 | Rotar la credencial y revocar un cliente | La credencial vieja deja de servir y el cliente revocado falla tras el vencimiento del token | Registro del AS y del almacén | Manual (guía en la colección y aquí) |
| <a id="v10"></a>V10 | Pedir un token con otro flujo y presentar un token vencido fuera de la tolerancia | El AS rechaza el flujo; el Gateway rechaza el token vencido | Registro del AS y del Gateway | Manual (guía en la colección y aquí) |
| <a id="v11"></a>V11 | Llamar con un token sin el scope y una cabecera de identidad de otro servicio; intentar llegar al recurso sin pasar por el Gateway | 403: el recurso decide por el token y no por la cabecera; la conexión directa al recurso se rechaza | Respuesta y evento del recurso | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Llamar con un token válido a una ruta del recurso que no tiene regla de autorización | 403 | Respuesta y evento del recurso | Automatizado (Postman y pytest) |
| <a id="v13"></a>V13 | Presentar un token con un kid que no está en el JWKS y, tras rotar la clave de firma, uno firmado con la clave retirada | 401 en ambos; el segundo, como máximo al vencer la caché; el Gateway no descarga claves de una URL tomada del token | Respuesta, eventos del Gateway y registro de salida de red del laboratorio | Parcial (requiere Runner o SIEM) |
| <a id="v14"></a>V14 | En el laboratorio, presentar al Gateway un certificado de cliente emitido por una CA distinta de la preconfigurada. | El handshake mTLS no se completa. No hay token aceptado ni llamada al recurso. | Registro del Gateway, sin conservar la clave ni el certificado privado. | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
