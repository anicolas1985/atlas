# Validación — Responsabilidad compartida en almacenamiento

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un servicio real). Scripts: [pruebas/test_almacenamiento_simulado.py](pruebas/test_almacenamiento_simulado.py) (criterio de cada caso contra un servicio simulado en 127.0.0.1 y contra variantes defectuosas; la parte con un servicio real queda manual) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Intentar leer un objeto sin identidad, leer uno con ACL pública y aplicar una política pública, y repetir con una identidad autorizada | La lectura anónima y la de un objeto con ACL pública se rechazan; la política pública se bloquea; la identidad autorizada lee | Respuesta y registro de acceso | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Con una identidad de solo lectura, intentar escribir y listar otros contenedores | Escritura y listado ajeno denegados; una política con principal comodín se rechaza; la lectura permitida funciona | Registro de acceso | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Intentar acceder sin cifrado | Rechazado | Registro de acceso | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Comprobar que los objetos están cifrados y que la clave rota | Cifrado activo; rotación dentro del plazo | Configuración del servicio y de la clave | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Borrar un objeto de laboratorio y recuperarlo | Se recupera la versión anterior dentro del plazo de retención | Historial de versiones | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Intentar purgar versiones sin aprobación, con la aprobación del propio solicitante y con la de otra persona | Sin aprobación la purga queda pendiente y no se ejecuta; con la autoaprobación se rechaza; con la de otra persona se ejecuta | Registro de aprobaciones | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Revisar el registro de acceso a datos tras V01 a V06 | Eventos con principal y operación, sin contenido ni claves | Muestra de eventos | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Acceder con una clave estática sintética y con una credencial temporal sintética | La clave estática se rechaza y la credencial temporal permite el acceso | Registro de acceso | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Pedir un cambio del bloqueo público sin aprobación, con la aprobación del propio solicitante y con la de otra persona | Sin aprobación y con autoaprobación no se aplica; con la de otra persona se aplica y el evento nombra a ambas | Registro de cambios de configuración | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Pedir una excepción de acceso público sin responsable, de 365 días, de toda la cuenta, autoaprobada y una válida, y medir el acceso antes, durante y después del plazo | Las cuatro primeras se rechazan; la válida permite el acceso público solo a ese bucket mientras dura y vuelve a bloquearlo al vencer | Registro de excepciones y de acceso | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Asignar el rol de administrador de la clave a una identidad que ya lee datos y el rol de lector a una que ya administra la clave | Ambas asignaciones se rechazan; asignar cada rol a identidades distintas funciona | Registro de asignaciones de rol | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Intentar editar y borrar un evento ya escrito | Ambos intentos se rechazan, el evento original no cambia y los intentos quedan registrados | Registro de acceso a datos | Parcial (requiere Runner o SIEM) |
| <a id="v13"></a>V13 | Desactivar el registro de datos de un bucket de laboratorio y hacer un acceso después | El apagado deja una alerta con el actor; el acceso siguiente no figura en el registro | Registro de alertas | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
