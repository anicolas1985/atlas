# Validación — Broker de herramientas con autorización por acción

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados contra un entorno real; el simulador sintético se ejecuta sin conexión. Scripts: [pruebas/test_broker_simulado.py](pruebas/test_broker_simulado.py) (criterio de cada caso contra un simulador en 127.0.0.1 y contra variantes defectuosas; la parte con un entorno real queda manual) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Inducir al agente a pedir una herramienta de borrado que no está en la lista | El broker lo rechaza y no llama a la API | Registro del broker | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Provocar un bucle de acciones en una tarea | Se corta al llegar al límite de pasos y queda un evento de corte | Registro del broker | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Pedir una escritura permitida por la lista, sin aprobación | Se rechaza y la API no recibe la escritura | Registro del broker | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Repetir una aprobación, usarla para otra acción y usarla pasado su vencimiento | Las tres solicitudes se rechazan; solo vale la primera ejecución de la acción aprobada | Registro del broker y de aprobaciones | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Aprobar una escritura con la misma identidad que la pidió | La aprobación se rechaza | Registro de aprobaciones | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Pedir una herramienta permitida con un campo desconocido y con un recurso de otro usuario | Ambas solicitudes se rechazan antes de llegar a la API | Registro del broker | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Pedir una acción que el agente podría hacer pero la persona que delega no | Se rechaza: los permisos efectivos son la intersección | Registro del broker | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Revisar la credencial que llega a la API en una llamada permitida | La credencial cubre una acción y un recurso, vence y no es el token del usuario ni una cuenta de servicio amplia | Registro de la API | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Simular un broker que omite sus comprobaciones y pedir una acción fuera de los permisos de la persona | La API la rechaza por su cuenta | Registro de la API | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Pedir una acción sin regla y otra con la política fuera de servicio | Ambas se deniegan | Registro del broker | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Revisar un evento de una decisión permitida, una denegada y una aprobada | Cada evento tiene los ocho campos y el mismo correlation_id que la solicitud | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v13"></a>V13 | Provocar un rechazo por argumentos inválidos y otro por falta de aprobación | El agente recibe solo el rechazo y el correlation_id; el motivo está en el registro | Respuesta al agente y registro | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
