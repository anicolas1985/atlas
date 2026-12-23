# Validación — Despliegue controlado y retest

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un entorno real, y ninguno instala, revierte ni reinicia nada en un dispositivo). Scripts: [pruebas/test_despliegue_simulado.py](pruebas/test_despliegue_simulado.py) (criterio de cada caso contra un orquestador de parcheo simulado en 127.0.0.1 y contra variantes defectuosas; la parte con un entorno real queda manual) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Aplicar un parche defectuoso en el anillo de prueba, con el healthcheck en rojo, y pedir ampliar el despliegue; repetir con el healthcheck en verde | Con el canario en rojo no se amplía (409); con el canario en verde y las demás condiciones cumplidas se amplía (200) | Registro del orquestador | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Instalar un parche en un host de laboratorio y pedir la reversión; repetir con la reversión sin definir | El host vuelve a la versión anterior y reporta la salud en verde; sin reversión definida la petición falla | Registro del orquestador | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Dejar vencer el plazo de un parche crítico de laboratorio (15 días abierto) y consultar el estado; repetir con 5 días | A los 15 días se escala; a los 5 días no | Registro del orquestador | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Simular una instalación que no se completa (la versión no cambia) y un host que no responde; repetir con una instalación correcta | La instalación fallida y el host fuera de línea quedan pendientes (409); la correcta se cierra (200) | Registro del verificador | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Enviar una credencial y un token sintéticos en una orden y revisar los eventos resultantes | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Presentar un parche con firma inválida, uno sin firma y uno con firma válida | Los dos primeros se rechazan (422) antes de probarlos; el de firma válida se acepta (200) | Registro del orquestador | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Presentar un parche con una orden de cambio inexistente, una de otro parche y una aprobada | Las dos primeras se rechazan (403); la aprobada se acepta (200) | Registro del orquestador | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Pedir un canario de 40 % del grupo, uno de 0 hosts y uno de 5 % | El de 40 % y el de 0 hosts se rechazan (422); el de 5 % se acepta (200) | Registro del orquestador | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Con el canario en verde, pedir ampliar a los 5 minutos y a las 24 horas | A los 5 minutos no se amplía (409); a las 24 horas sí (200) | Registro del orquestador | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Pedir ampliar a las 13:00 y a las 03:00 con el canario ya observado | A las 13:00 queda pendiente (403); a las 03:00 se instala (200) | Registro del orquestador | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Solicitar un grupo crítico con la misma persona como aprobadora, sin aprobación y con otra persona | La autoaprobación se rechaza (403); sin aprobación queda pendiente (409); con otra persona se admite (200) | Registro de aprobaciones | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Declarar una emergencia sin aprobación, con aprobación pero ampliando sin canario, y con aprobación y canario de 30 minutos | Sin aprobación se rechaza (409); ampliar sin canario se rechaza (409); con aprobación y canario se amplía (200) | Registro del orquestador | Parcial (requiere Runner o SIEM) |
| <a id="v13"></a>V13 | Consultar un parche rutinario sin instalar a los 10 y a los 31 días desde su publicación | A los 10 días queda en gracia; a los 31 días el orquestador fuerza la instalación | Registro del orquestador | Parcial (requiere Runner o SIEM) |
| <a id="v14"></a>V14 | Verificar un host con la versión nueva y reboot_required verdadero, y de nuevo tras reiniciar | Con el reinicio pendiente queda pendiente (409); tras reiniciar se cierra (200) | Registro del verificador | Parcial (requiere Runner o SIEM) |
| <a id="v15"></a>V15 | Pedir el cierre sin resultado de retest, con el retest fallido y con el retest correcto | Sin resultado y con retest fallido no se cierra (409); con el retest correcto se cierra (200) | Registro del orquestador | Parcial (requiere Runner o SIEM) |
| <a id="v16"></a>V16 | Cerrar un host, retroceder su versión a las 2 horas y dejar avanzar el reloj 30 horas | El monitoreo posterior detecta el retroceso y reabre la tarea; con un monitoreo deshabilitado o demasiado espaciado no | Registro del orquestador | Parcial (requiere Runner o SIEM) |
| <a id="v17"></a>V17 | Autorizar un despliegue con aprobador y rechazar otro, y leer los eventos | Cada evento lleva sello de tiempo, correlación, sujeto, decisión, motivo, versión de política, operación y objeto; el aprobado, además, el aprobador | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v18"></a>V18 | Provocar un rechazo y comparar la respuesta con el evento | La respuesta trae solo correlation_id, decisión y reason_code, y el evento con el mismo identificador trae el detalle | Respuesta del orquestador y registro | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
