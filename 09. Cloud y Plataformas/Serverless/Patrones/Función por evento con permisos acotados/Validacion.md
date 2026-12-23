# Validación — Función por evento con permisos acotados

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra una nube real). Scripts: [pruebas/test_serverless_simulado.py](pruebas/test_serverless_simulado.py) (criterio de cada caso contra una plataforma de funciones simulada en 127.0.0.1 y contra variantes defectuosas; la parte con una plataforma real queda manual) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Enviar dos veces el mismo evento, con el mismo identificador, y después otro con identificador distinto | El segundo envío del mismo identificador no repite el efecto y el de otro identificador sí se procesa | Registro de la función | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Enviar muchos eventos a la vez por encima de la concurrencia máxima y un evento cuya ejecución dura más que el tiempo máximo | Nunca corren más ejecuciones a la vez que el máximo, el exceso se encola y no se pierde, y la ejecución que supera el tiempo se corta | Registro de la plataforma | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Con la identidad de cada función, acceder a un recurso propio y a uno asignado a otra función, y revisar que cada función tenga su rol sin comodines | El recurso propio se atiende, el ajeno se rechaza, cada función tiene su propio rol y ningún permiso lleva comodines | Registro del destino | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Publicar un evento desde un origen que no está en la lista, y otro que dice ser un origen de la lista con la credencial de otro productor | Se rechazan los dos y un evento de un origen de la lista con su credencial se acepta | Registro del disparador | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Procesar eventos con credencial, token y contenido sintéticos y revisar los registros | Identificadores, decisión y motivo; sin credenciales, tokens ni contenido del evento | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Enviar un evento sin un campo obligatorio, uno con un campo de tipo incorrecto y uno que supere el tamaño máximo | Los tres se rechazan antes de procesarse, sin efecto en el destino, y uno válido se acepta | Registro del disparador | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Un origen de la lista pide una operación que no figura entre las suyas | Se rechaza sin efecto en el destino, y la operación permitida a ese origen se atiende | Registro de la función | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Enviar más invocaciones que el límite de gasto del laboratorio | Al llegar al límite se genera una alerta y no se aceptan más invocaciones; sin llegar al límite se atienden | Alertas de la cuenta | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Enviar un evento que el destino rechaza siempre | Se reintenta como máximo el tope, el evento termina en la cola de fallidos y no se pierde ni se reintenta sin fin | Registro de la función y contenido de la cola | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Leer la cola de fallidos con la identidad de operaciones, con la de la función y con la de un productor, y avanzar el reloj más que la retención | Solo operaciones la lee, el contenido sensible no se guarda en claro y lo que supera la retención se borra | Permisos de la cola y muestra del contenido | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Provocar un fallo de esquema, de origen, de operación y de tamaño y comparar las respuestas al productor con el registro | Las cuatro respuestas tienen la misma forma y no nombran campos, orígenes ni reglas; el motivo detallado solo está en el registro | Respuestas y registro | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Obtener la credencial del rol, usarla dentro de su vigencia y usarla después de que caduque | Dentro de la vigencia el destino la acepta y después la rechaza; cada ejecución recibe una credencial nueva | Registro del destino | Parcial (requiere Runner o SIEM) |
| <a id="v13"></a>V13 | Intentar cambiar el rol, los límites y los orígenes con la identidad de plataforma, con la de quien mantiene la función y con la propia función | Solo la plataforma lo logra; quien mantiene la función y la función se rechazan | Registro de la plataforma | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
