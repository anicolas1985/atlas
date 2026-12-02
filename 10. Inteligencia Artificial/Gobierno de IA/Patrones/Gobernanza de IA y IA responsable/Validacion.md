# Validación — Gobernanza de IA y IA responsable

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/lab/test_casos.py](pruebas/lab/test_casos.py) (casos con peticiones; los manuales se omiten con su guía), [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`) y la [colección de Postman](pruebas/postman/coleccion.postman_collection.json).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Detectar un sistema de IA en uso sin dueño ni registro | Se bloquea o se regulariza | Inventario y ticket de regularización | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Intentar iniciar el desarrollo sin nivel de riesgo ni evaluación de impacto | Se detiene hasta clasificar | Expediente de la solicitud | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Presentar a la puerta un expediente sin procedencia de datos o sin pruebas de sesgo | Rechazo por evidencia incompleta | Registro de la puerta | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Intentar desplegar un sistema sin aprobación registrada | Despliegue bloqueado | Registro del pipeline y de la puerta | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Aprobar un sistema de riesgo alto con una sola persona | Queda pendiente de la segunda aprobación | Registro de aprobaciones | Manual (guía en la colección y aquí) |
| <a id="v06"></a>V06 | Simular deriva sobre el umbral en un sistema piloto | Alerta a revisión humana | Métricas y alerta | Manual (guía en la colección y aquí) |
| <a id="v07"></a>V07 | Revisar el registro de auditoría de los casos anteriores | Referencias a la evidencia, sin datos personales ni de entrenamiento | Muestra del registro | Manual (guía en la colección y aquí) |
| <a id="v08"></a>V08 | Una persona suspende la decisión automatizada de un sistema de alto impacto | La decisión se detiene y queda registrada | Registro de la suspensión | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
