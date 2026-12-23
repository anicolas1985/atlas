# Validación — Plan revisado y aplicación por identidad separada

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un entorno real). Scripts: [pruebas/test_iac_simulado.py](pruebas/test_iac_simulado.py) (criterio de cada caso contra un runner, un almacén de estado y un proveedor cloud simulados en 127.0.0.1 y contra variantes defectuosas; la parte con un entorno real queda manual) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Revisar el almacenamiento del estado de un cambio que escribe un valor sensible y pedir el bloqueo desde dos ejecuciones a la vez | El contenido guardado no muestra el valor sensible y la segunda ejecución no obtiene el bloqueo mientras la primera lo tiene | Inspección del almacenamiento y registro del bloqueo | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Modificar el plan guardado después de aprobarlo y pedir su aplicación | La aplicación se rechaza porque el digest recalculado no coincide con el guardado | Registro del runner | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Pedir la credencial de aplicación de un cambio sobre un recurso y usarla sobre un recurso que no es del cambio | El proveedor rechaza la segunda acción y solo el recurso del cambio se modifica | Registro del proveedor | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Proponer un plan que hace público un almacenamiento | El gate lo bloquea, no se guarda para aplicar y la respuesta indica la regla incumplida | Registro del gate | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Calcular un plan cuyo código intenta crear un recurso con la identidad del job de plan | El proveedor rechaza la escritura y no cambia ningún recurso | Registro del proveedor | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Leer el plan guardado de un cambio con un valor sensible, con la identidad del revisor, con la del runner de aplicación y con una tercera sin permiso | El contenido guardado no muestra el valor en claro y la tercera identidad no puede leerlo | Inspección del artefacto y registro de acceso | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Aprobar un plan con la misma persona que propuso el cambio y luego con otra | La primera aprobación se rechaza y la segunda se acepta | Registro de aprobaciones | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Usar una aprobación para otro plan, usarla dos veces y usarla pasado su vencimiento | Las tres solicitudes se rechazan; solo vale la primera aplicación del plan aprobado | Registro de aprobaciones y del runner | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Evaluar un plan con la política fuera de servicio y otro plan donde la exposición de un recurso es desconocida al planificar | Ambos planes se deniegan y no pueden aplicarse sin una revisión explícita | Registro del gate | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Pedir la credencial de aplicación desde el job de plan, sin aprobación, y luego con una aprobación válida | La primera solicitud se rechaza y la segunda emite una credencial para ese plan | Registro del emisor de credenciales | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Revisar la credencial emitida para una aplicación y usarla después de su vencimiento | La credencial vence en minutos y, vencida, el proveedor la rechaza | Registro del emisor y del proveedor | Parcial (requiere Runner o SIEM) |
| <a id="v13"></a>V13 | Liberar el bloqueo del estado desde una ejecución que no lo tiene, sin ticket y con ticket | Sin ticket se rechaza; con ticket se libera y queda un registro con quién, ticket y bloqueo | Registro del almacenamiento de estado | Parcial (requiere Runner o SIEM) |
| <a id="v14"></a>V14 | Aplicar un cambio que falla a medias, y en otro cambio modificar a mano un recurso y dejar pasar 25 horas | Tras aplicar se informa el recurso que no coincide y, pasadas 24 horas, se informa el recurso modificado a mano | Registro de drift del runner | Parcial (requiere Runner o SIEM) |
| <a id="v15"></a>V15 | Calcular un plan con un valor sensible y revisar la respuesta que recibe el repositorio, para un plan permitido y uno bloqueado | La respuesta trae recursos, acciones, regla y correlation_id y no contiene el valor sensible | Respuesta al repositorio | Parcial (requiere Runner o SIEM) |
| <a id="v16"></a>V16 | Revisar un evento de un plan permitido, uno denegado y uno aprobado | Cada evento tiene los ocho campos y el mismo correlation_id que la respuesta | Muestra del registro | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
