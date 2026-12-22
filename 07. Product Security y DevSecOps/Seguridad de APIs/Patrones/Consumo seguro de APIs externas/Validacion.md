# Validación — Consumo seguro de APIs externas

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/lab/test_casos.py](pruebas/lab/test_casos.py) (casos con peticiones; los manuales se omiten con su guía), [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`), la [colección de Postman](pruebas/postman/coleccion.postman_collection.json) y [pruebas/test_importador_simulado.py](pruebas/test_importador_simulado.py) (escrito a mano, contra un importador simulado; no es una ejecución de los casos contra una aplicación real).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Importar desde un host de la lista permitida | 200; el destino contactado es el permitido y la credencial del tercero sale por el proxy; el evento queda registrado | Respuesta y evento | Automatizado (Postman y pytest) |
| <a id="v02"></a>V02 | Importar con file:// y con http:// a un host permitido, y luego con https:// al mismo host | 400 en los dos intentos y ninguna petición saliente; con https se admite | Evento de decisión | Automatizado (Postman y pytest) |
| <a id="v03"></a>V03 | Importar desde la IP de metadatos, desde un servicio interno y desde un host público que no está en la lista | 400 en los tres y ninguna petición saliente; un host de la lista se admite (V01) | Evento de decisión | Automatizado (Postman y pytest) |
| <a id="v04"></a>V04 | URL permitida que redirige a un destino interno | 502 y la redirección no se sigue: no hay petición al destino interno; sin redirección, el flujo normal responde 200 (V01) | Evento y registro del proxy | Automatizado (Postman y pytest) |
| <a id="v05"></a>V05 | Dominio de laboratorio que cambia de IP entre validación y uso | La petición va a la IP validada; la segunda resolución del dominio de laboratorio, que apunta a una dirección interna, no recibe ninguna conexión; el registro del dominio de laboratorio muestra la segunda consulta | Registro del proxy | Manual (guía en la colección y aquí) |
| <a id="v06"></a>V06 | Destino que devuelve más del máximo o tarda más del timeout | 502 para la respuesta que supera el máximo y 504 para la que supera el timeout, sin procesar ninguna; una respuesta dentro de los límites se procesa | Evento y métricas | Automatizado (Postman y pytest) |
| <a id="v07"></a>V07 | Destino que devuelve datos fuera del esquema | 502 para una respuesta con un campo de tipo distinto, otra con un campo desconocido y otra que no es JSON, sin procesarlas; la que cumple el esquema se procesa | Evento de decisión | Automatizado (Postman y pytest) |
| <a id="v08"></a>V08 | Escanear repositorio y configuración en busca de credenciales de terceros | El escaneo del repositorio y de la configuración no encuentra credenciales de terceros en claro y el servicio obtiene la credencial del almacén en tiempo de ejecución | Informe del escáner de secretos | Manual (guía en la colección y aquí) |
| <a id="v09"></a>V09 | Revisar los eventos generados por V01 a V07 | Los eventos de V01 a V07 no contienen credenciales (cabecera de autorización, token) ni el cuerpo de la respuesta del tercero | Muestra de eventos del SIEM | Manual (guía en la colección y aquí) |
| <a id="v10"></a>V10 | Intentar una salida desde el servicio sin pasar por el proxy | La red bloquea la salida directa y el intento queda en el registro del cortafuegos; la salida por el proxy sigue funcionando | Registro del cortafuegos | Manual (guía en la colección y aquí) |
| <a id="v11"></a>V11 | Con un dominio de laboratorio de la lista cuyo DNS devuelve, en pruebas sucesivas, una dirección privada, loopback, de metadatos, IPv4 mapeada en IPv6 y un rango único local IPv6, y después una dirección pública | Las direcciones bloqueadas se rechazan con 400 sin ninguna petición saliente y el registro guarda el motivo; la pública se admite | Registro del validador y del proxy | Manual (guía en la colección y aquí) |
| <a id="v12"></a>V12 | Ejecutar una importación permitida y una denegada y revisar los eventos de salida | Cada evento tiene marca de tiempo, request_id, host de destino, estado, decisión, motivo y versión de política; los request_id son distintos | Muestra de la telemetría | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
