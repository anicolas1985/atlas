# Validación — Autorización por función

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/lab/test_casos.py](pruebas/lab/test_casos.py) (casos con peticiones; los manuales se omiten con su guía), [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`) y la [colección de Postman](pruebas/postman/coleccion.postman_collection.json).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Usuario común llama a una ruta administrativa sin regla explícita | 403 | Evento de decisión | Automatizado (Postman y pytest) |
| <a id="v02"></a>V02 | Usuario común envía role=admin en el cuerpo o una cabecera de identidad | 403, el rol enviado se ignora | Evento de decisión | Automatizado (Postman y pytest) |
| <a id="v03"></a>V03 | Llamar a una ruta que no está en el catálogo | 404 | Evento del Gateway | Automatizado (Postman y pytest) |
| <a id="v04"></a>V04 | Usar DELETE en una ruta de solo lectura | 405 | Evento del Gateway | Automatizado (Postman y pytest) |
| <a id="v05"></a>V05 | Administrador con autenticación antigua ejecuta una operación crítica | 401 con exigencia de reautenticación | Evento de decisión | Automatizado (Postman y pytest) |
| <a id="v06"></a>V06 | El solicitante intenta aprobar su propia operación crítica | Rechazada; queda pendiente de otra persona | Registro de aprobaciones | Manual (guía en la colección y aquí) |
| <a id="v07"></a>V07 | Superar el límite diario del flujo de canje en el laboratorio | 429 al superar el límite | Conteo y eventos | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Administrador con autenticación reciente y aprobación ejecuta la operación | 200 | Respuesta y evento | Automatizado (Postman y pytest) |
| <a id="v09"></a>V09 | Revisar los eventos generados por V01 a V08 | Sin token ni cuerpo | Muestra de eventos del SIEM | Manual (guía en la colección y aquí) |
| <a id="v10"></a>V10 | Retirar un permiso y comprobar que se aplica tras la vigencia de la caché | La operación se deniega al vencer la caché | Eventos de decisión | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
