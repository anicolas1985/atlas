# Validación — Separación de roles de administración y uso

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un entorno real, y ninguno usa claves, credenciales ni datos reales). Scripts: [pruebas/test_roles_simulado.py](pruebas/test_roles_simulado.py) (criterio de cada caso contra un servicio de claves simulado en 127.0.0.1, con credenciales y claves efímeras generadas en tiempo de ejecución, y contra variantes defectuosas; la parte con un servicio de claves, un proveedor de identidad y un registro reales queda manual) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).


<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Intentar descifrar y darse el rol de uso con una identidad de administrador de claves, y descifrar con una aplicación autorizada | El administrador recibe un rechazo (403) con el motivo rol_no_permitido en las dos peticiones; la aplicación autorizada descifra (200) | Registro del servicio de claves | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Usar con una aplicación una clave que no tiene asignada y la que sí tiene | La clave no asignada se rechaza (403) con el motivo clave_no_asignada; la asignada se acepta (200) | Registro del servicio de claves | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Usar para proteger datos una clave de 400 días, rotarla con el administrador y leer lo protegido antes | Sin rotar se rechaza (409) con el motivo rotar_clave y el evento de ese rechazo queda como alerta; tras rotar se acepta (200) y lo protegido antes se sigue leyendo | Registro del servicio de claves | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Enviar una credencial, un token y un contenido de sesión sintéticos en peticiones rechazadas y revisar los eventos | Identificadores, decisión y motivo; sin credenciales, tokens ni contenido de sesión | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Pedir una rotación con una cuenta compartida, con una cuenta individual sin segundo factor y con una individual con segundo factor | La cuenta compartida y la individual sin factor reciben un rechazo (401) con el motivo identidad_insuficiente; la individual con factor rota (200) | Registro del servicio de claves | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Pedir usar una clave con la identidad de una aplicación pero con una credencial que no es la suya, y con la suya | La credencial ajena recibe un rechazo (401) con el motivo identidad_no_autenticada; la propia se acepta (200) | Registro del servicio de claves | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Pedir la exportación de la clave con una aplicación autorizada y con el administrador | Las dos peticiones se rechazan (403) con el motivo exportacion_denegada y el material de la clave no aparece en ninguna respuesta | Registro del servicio de claves | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Pedir un cambio de política con el mismo administrador como aprobador, sin aprobador y con otro administrador como aprobador | Con el mismo aprobador o sin aprobador se rechaza (403) con el motivo aprobacion_requerida; con otro administrador se acepta (200) | Registro del servicio de claves | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Usar una clave con una asignación de 50 días y con una de 100 días sin revisar, revisarla y usar de nuevo | A los 50 días se acepta (200); a los 100 días sin revisar se rechaza (403) con el motivo revision_vencida; tras la revisión se acepta (200) | Registro del servicio de claves | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Pedir con el administrador el borrado de un evento de una acción suya y con la aplicación el de otro evento | El borrado se rechaza (403) con el motivo registro_protegido y los eventos siguen en el registro | Registro del servicio de claves | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Provocar un rechazo y comparar la respuesta con el evento | La respuesta trae solo correlation_id, decisión y reason_code, y el evento con el mismo identificador trae el detalle | Respuesta del sistema y registro | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Hacer una administración y un uso, rechazar una llamada y leer los eventos | Cada evento lleva sello de tiempo, correlación, sujeto, decisión, motivo, versión de política, operación, referencia de la clave y clase de rol; las clases administración y uso se distinguen | Muestra del registro | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
