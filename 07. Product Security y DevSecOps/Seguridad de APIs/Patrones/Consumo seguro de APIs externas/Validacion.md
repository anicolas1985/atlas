# Validación — Consumo seguro de APIs externas

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/lab/test_casos.py](pruebas/lab/test_casos.py) (casos con peticiones; los manuales se omiten con su guía), [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`) y la [colección de Postman](pruebas/postman/coleccion.postman_collection.json).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Importar desde un host de la lista permitida | 200 | Respuesta y evento | Automatizado (Postman y pytest) |
| <a id="v02"></a>V02 | Importar con file:// o http:// | 400 | Evento de decisión | Automatizado (Postman y pytest) |
| <a id="v03"></a>V03 | Importar desde la IP de metadatos o un servicio interno | 400, sin petición saliente | Evento de decisión | Automatizado (Postman y pytest) |
| <a id="v04"></a>V04 | URL permitida que redirige a un destino interno | 400 o 502, sin seguir la redirección | Evento y registro del proxy | Automatizado (Postman y pytest) |
| <a id="v05"></a>V05 | Dominio de laboratorio que cambia de IP entre validación y uso | La petición va a la IP validada | Registro del proxy | Manual (guía en la colección y aquí) |
| <a id="v06"></a>V06 | Destino que devuelve más del máximo o tarda más del timeout | 502 o 504, sin procesar | Evento y métricas | Automatizado (Postman y pytest) |
| <a id="v07"></a>V07 | Destino que devuelve datos fuera del esquema | 502, sin procesar | Evento de decisión | Automatizado (Postman y pytest) |
| <a id="v08"></a>V08 | Escanear repositorio y configuración en busca de credenciales de terceros | Sin credenciales en claro | Informe del escáner de secretos | Manual (guía en la colección y aquí) |
| <a id="v09"></a>V09 | Revisar los eventos generados por V01 a V07 | Sin credenciales ni cuerpo de respuesta | Muestra de eventos del SIEM | Manual (guía en la colección y aquí) |
| <a id="v10"></a>V10 | Intentar una salida desde el servicio sin pasar por el proxy | Bloqueada por la red | Registro del cortafuegos | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
