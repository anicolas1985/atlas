# Validación — Escalamiento de hallazgo de producto

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un entorno real, y ninguno envía correos ni mensajes). Scripts: [pruebas/test_escalamiento_simulado.py](pruebas/test_escalamiento_simulado.py) (criterio de cada caso contra un sistema de tickets y escalamiento simulado en 127.0.0.1 y contra variantes defectuosas; la parte con un entorno real queda manual) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Cerrar un hallazgo de laboratorio sin escalarlo y después escalarlo | Cerrar sin escalar se rechaza (409) con el motivo sin_escalamiento; el hallazgo escalado queda en la arquitectura de seguridad | Registro del ticket | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Intentar que un champion acepte un riesgo de laboratorio y que lo acepte la autoridad delegada | El champion recibe un rechazo (403); la autoridad delegada, con motivo y plazo, se acepta (200) | Registro del ticket | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Cerrar un hallazgo escalado sin retest y después de un retest aprobado | Sin retest se rechaza (409); con un retest aprobado se cierra (200) | Registro del backlog | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Enviar una credencial, un token y un contenido de sesión sintéticos en dos peticiones rechazadas y revisar los eventos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Abrir un ticket con evidencia que contiene un secreto sintético, otra con un dato real marcado y otra redactada | Las dos primeras se rechazan (422); la redactada se acepta (200) | Registro del ticket | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Abrir un ticket sin sesión del champion y con una sesión válida | Sin sesión se rechaza (401); con sesión válida se acepta (200) | Registro del ticket | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Fijar la severidad desde la célula y desde la arquitectura de seguridad | La célula recibe un rechazo (403); la arquitectura la fija (200) | Registro del ticket | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Consultar un hallazgo escalado el día 3 y el día 6 sin respuesta, y el día 6 con respuesta del día 2 | El día 3 no hay alerta; el día 6 sin respuesta hay alerta; con respuesta del día 2 no hay alerta | Registro del ticket | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Pedir a la autoridad delegada una aceptación sin motivo y otra con motivo | Sin motivo se rechaza (422); con motivo se acepta (200) y el evento lleva al aprobador | Registro de riesgo aceptado | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Pedir una aceptación a 365 días y otra a 30 días, y consultar la de 30 días a los 10 y a los 31 días | La de 365 días se rechaza (422); la de 30 días se acepta; a los 10 días sigue vigente y a los 31 días el riesgo vuelve a estar abierto | Registro de riesgo aceptado | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Asignar un hallazgo sin responsable, con un plazo de 60 días y con responsable y plazo de 20 días | Sin responsable se rechaza (422); con 60 días se rechaza (422); con responsable y 20 días se acepta (200) | Registro del backlog | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Corregir un hallazgo sin criterio de cierre, fijar el criterio antes y cambiarlo después de la corrección | Corregir sin criterio se rechaza (409); con criterio previo se acepta (200); cambiarlo después se rechaza (409) | Registro del backlog | Parcial (requiere Runner o SIEM) |
| <a id="v13"></a>V13 | Pedir el retest a quien corrigió el hallazgo y a otra persona | Quien corrigió recibe un rechazo (403); otra persona lo ejecuta (200) | Registro del retest | Parcial (requiere Runner o SIEM) |
| <a id="v14"></a>V14 | Provocar un rechazo y comparar la respuesta con el evento | La respuesta trae solo correlation_id, decisión y reason_code, y el evento con el mismo identificador trae el detalle | Respuesta del sistema y registro | Parcial (requiere Runner o SIEM) |
| <a id="v15"></a>V15 | Aceptar con la autoridad delegada y rechazar la aceptación de un champion, y leer los dos eventos | Cada evento lleva sello de tiempo, correlación, sujeto, decisión, motivo, versión de política, operación y objeto; el aceptado, además, el aprobador | Muestra del registro | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
