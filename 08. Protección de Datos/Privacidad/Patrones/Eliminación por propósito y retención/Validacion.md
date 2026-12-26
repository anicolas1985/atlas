# Validación — Eliminación por propósito y retención

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un entorno real, y ninguno usa datos personales reales ni toca un sistema real). Scripts: [pruebas/test_eliminacion_simulada.py](pruebas/test_eliminacion_simulada.py) (criterio de cada caso contra un orquestador de retención simulado en 127.0.0.1 y contra variantes defectuosas; la parte con sistemas, respaldos y personas reales queda manual) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).


<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Solicitar eliminar un dataset de laboratorio bajo bloqueo y otro sin bloqueo | El que está bajo bloqueo no se elimina (409) con el motivo bloqueo_legal; el otro se elimina (200) | Registro del orquestador | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Registrar datasets con propósito y plazo, sin propósito y con un plazo mayor al aprobado, y consultar los vencidos a los 400 días | Sin propósito se rechaza (422) con el motivo sin_proposito; el plazo mayor al aprobado, con el motivo plazo_excede_proposito; el vencido se programa para eliminar | Registro del orquestador | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Eliminar con dos sistemas, uno de los cuales no confirma, y confirmar después | Con un sistema sin confirmar la solicitud queda pendiente; al confirmar el último, completada | Registro del orquestador | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Enviar una credencial, un token y un contenido de sesión sintéticos en dos solicitudes rechazadas y revisar los eventos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Solicitar la eliminación con dudas sobre la identidad sin verificar, y después de verificar | Sin verificación queda pendiente y se rechaza (403) con el motivo identidad_no_verificada; verificada se acepta (200) | Registro del orquestador | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Recibir una solicitud, consultar el plazo a los 29 y a los 31 días, y probar una prórroga informada a los 20 días y otra a los 31 | A los 29 días sin alerta y a los 31 con la alerta plazo_vencido; con prórroga informada a los 20 días no hay alerta a los 31 y sí a los 91; la prórroga a los 31 días se rechaza (422) con el motivo prorroga_tardia | Registro del orquestador | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Eliminar un dataset con la consulta del bloqueo legal sin respuesta y con respuesta | Sin respuesta no se elimina (409) con el motivo bloqueo_desconocido; con respuesta sin bloqueo se elimina (200) | Registro del orquestador | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Eliminar los datos de un titular en un sistema que guarda también los de otro | Se eliminan los datos del titular y los del otro titular siguen | Registro del sistema | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Eliminar un dato que también está en un respaldo y purgar los respaldos a los 80 y a los 91 días | A los 80 días el respaldo sigue; a los 91 días se purga | Registro del orquestador | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Eliminar un dato, restaurar un respaldo anterior y buscar el dato | Tras restaurar, el dato eliminado no aparece | Registro del sistema | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Provocar un rechazo y comparar la respuesta con el evento | La respuesta trae solo correlation_id, decisión y reason_code, y el evento con el mismo identificador trae el detalle | Respuesta del sistema y registro | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Rechazar una solicitud, aceptar otra y leer los dos eventos | Cada evento lleva sello de tiempo, correlación, sujeto, decisión, motivo, versión de política, operación y objeto | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v13"></a>V13 | Eliminar los datos de un titular sintético y buscar su nombre, su correo y el dato en los eventos | No aparecen; el evento lleva una referencia seudónima | Muestra del registro | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
