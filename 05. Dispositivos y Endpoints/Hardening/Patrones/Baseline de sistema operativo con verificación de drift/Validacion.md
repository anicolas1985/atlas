# Validación — Baseline de sistema operativo con verificación de drift

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un entorno real, y ninguno cambia la configuración de un dispositivo). Scripts: [pruebas/test_baseline_simulado.py](pruebas/test_baseline_simulado.py) (criterio de cada caso contra un gestor de configuración y verificador de drift simulado en 127.0.0.1 y contra variantes defectuosas; la parte con un entorno real queda manual) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Habilitar el acceso directo de root en un host de laboratorio y medir; medir también un host conforme | El host con root directo se marca como drift en el control ssh_root_login; el host conforme no tiene diferencias | Registro del verificador | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Dejar el archivo en «no» y cambiar la opción solo en tiempo de ejecución; medir | Se detecta el drift porque la configuración efectiva difiere del archivo | Registro del verificador | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Aplicar un cambio de línea base en un host de laboratorio y pedir la reversión; repetir con la reversión sin exigir | La reversión devuelve el valor anterior; sin reversión exigida la petición falla (409) | Registro del gestor | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Enviar una credencial y un token sintéticos en dos peticiones rechazadas y revisar los eventos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Presentar al gestor una línea base con firma inválida, una sin firma y una con firma válida | Las dos primeras se rechazan (422); la de firma válida se acepta (200) | Registro del gestor | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Proponer un cambio de línea base y revisarlo con la misma persona, sin revisor y con otra persona | Con la misma persona se rechaza (403); sin revisor queda pendiente (409); con otra persona se acepta (200) | Registro de la revisión | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Pedir una excepción a 365 días, otra a 30 días, y medir un host con esa excepción a los 10 y a los 31 días | La de 365 días se rechaza (422); la de 30 días se acepta; a los 10 días la diferencia es excepción vigente y a los 31 días vuelve a ser drift | Registro del verificador | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Pedir una excepción sin motivo, una con el mismo solicitante como aprobador, una sin aprobador y una con motivo y otro aprobador | Sin motivo se rechaza (422); autoconcedida se rechaza (403); sin aprobador se rechaza (409); con motivo y otro aprobador se acepta (200) | Registro de excepciones | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Aplicar un cambio que bloquea el acceso administrativo y uno que no lo bloquea | El que bloquea se rechaza (409) y el acceso queda intacto; el otro se aplica (200) | Registro del gestor | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Consultar el estado de un host con la última verificación de hace 5 horas y de hace 30 horas | A las 5 horas es conforme; a las 30 horas es no conforme por verificación vencida | Registro del verificador | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Medir un host con un valor (umask) que la línea base no contempla | La diferencia aparece como drift; no se descarta | Registro del verificador | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Detectar un drift el día 10 y pedir su remediación | La tarea nace con responsable y vencimiento no posterior al día 17 | Registro del verificador | Parcial (requiere Runner o SIEM) |
| <a id="v13"></a>V13 | Pedir al gestor la lectura de una versión anterior, de un borrador y de la versión aprobada y vigente | La anterior y el borrador se rechazan (409); la aprobada y vigente se lee (200) | Registro del gestor | Parcial (requiere Runner o SIEM) |
| <a id="v14"></a>V14 | Medir un host con telnet activo y otro sin servicios de la lista | El host con telnet activo muestra drift en el servicio; el otro no | Registro del verificador | Parcial (requiere Runner o SIEM) |
| <a id="v15"></a>V15 | Aprobar una excepción con otro aprobador y rechazar otra por autoaprobación, y leer los eventos | Cada evento lleva sello de tiempo, correlación, sujeto, decisión, motivo, versión de política, operación y objeto; el aprobado, además, el aprobador | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v16"></a>V16 | Provocar un rechazo y comparar la respuesta con el evento | La respuesta trae solo correlation_id, decisión y reason_code, y el evento con el mismo identificador trae el detalle | Respuesta del gestor y registro | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
