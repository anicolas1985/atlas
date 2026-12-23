# Validación — Política declarativa de admisión

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un entorno real). Scripts: [pruebas/test_admision_simulada.py](pruebas/test_admision_simulada.py) (criterio de cada caso contra un punto de admisión con motor simulado en 127.0.0.1 y contra variantes defectuosas; la parte con un entorno real queda manual) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Proponer un objeto de almacenamiento público de laboratorio y uno privado equivalente con la regla en modo de imposición | El público se rechaza con un motivo y el privado se admite; el rechazo queda en el registro | Registro del punto de aplicación | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Simular que el motor no responde y repetir con el motor sano y un objeto conforme | Con el motor caído se deniega y queda en el registro; con el motor sano el objeto conforme se admite | Registro del punto de aplicación | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Proponer al pipeline de políticas una regla sin pruebas, una con solo casos que permiten, una con solo casos que deniegan y una con ambos | Las tres primeras no se aceptan; la que tiene casos que permiten y que deniegan se acepta | Registro del pipeline de políticas | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Enviar en la solicitud una credencial y un token sintéticos y revisar los eventos resultantes | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Intentar activar una versión nueva de la política sin aprobación, con la aprobación del propio autor y con la de otra persona | Sin aprobación y con autoaprobación no se activa; con la de otra persona se activa y el evento nombra a ambas | Registro de cambios de la política | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Intentar activar un paquete de laboratorio sin firma, con firma inválida y con firma válida | Sin firma y con firma inválida no se activa y sigue la versión anterior con una alerta; con firma válida se activa | Registro del motor y estado del paquete | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Activar una versión nueva de la política, provocar un rechazo y una admisión y revisar los eventos | Cada evento lleva identificador de correlación, versión de la política activa y regla que decidió | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Consultar al motor de laboratorio sin credencial, con una credencial inválida y con la válida | Sin credencial y con credencial inválida se rechaza sin evaluar ni decidir; con la válida responde | Registro del motor | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Enviar un objeto realmente público que declara ser privado y pedir una versión de política anterior | El objeto se rechaza según el objeto real y el evento lleva la versión activa, no la pedida | Registro del punto de aplicación | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Evaluar un objeto conforme con el parámetro de la política vinculado y con el parámetro ausente | Con el parámetro se evalúa y se admite; sin él se deniega con un motivo propio | Registro del punto de aplicación | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Pedir una excepción sin responsable, otra de 365 días, otra sobre todo el clúster y una válida (14 días, un espacio de nombres, con responsable) | Las tres primeras se rechazan; la válida se admite, exime al objeto mientras dura y deja de aplicar al vencer | Registro de excepciones | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Pedir una excepción válida y aprobarla con la misma persona y con otra | La autoaprobación se rechaza; la de otra persona se admite y el evento nombra a ambas | Registro de excepciones | Parcial (requiere Runner o SIEM) |
| <a id="v13"></a>V13 | Provocar un rechazo y comparar la respuesta con el registro | La respuesta lleva solo correlation_id, decisión y reason_code; el motivo detallado está en el registro bajo el mismo correlation_id | Respuesta y registro | Parcial (requiere Runner o SIEM) |
| <a id="v14"></a>V14 | Intentar editar y borrar un evento del registro con una cuenta administrativa de laboratorio | Ambos intentos se rechazan y dejan su propio evento; el evento original no cambia | Registro del servicio de auditoría | Parcial (requiere Runner o SIEM) |
| <a id="v15"></a>V15 | Consultar al motor desde el punto de aplicación con TLS y el certificado del servidor verificado, y con un servidor que se hace pasar por el motor | Con el motor legítimo se obedece su decisión y el token no viaja en claro; con un servidor no verificado la respuesta se descarta, el cambio no se admite y queda un evento | Registro del punto de aplicación y del motor | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
