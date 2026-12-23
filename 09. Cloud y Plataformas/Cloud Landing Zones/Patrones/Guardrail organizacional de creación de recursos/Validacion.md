# Validación — Guardrail organizacional de creación de recursos

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un entorno real). Scripts: [pruebas/test_guardrail_simulado.py](pruebas/test_guardrail_simulado.py) (criterio de cada caso contra una organización simulada en 127.0.0.1 y contra variantes defectuosas; la parte con un entorno real queda manual) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Con un rol cuyo permiso individual permite la acción (incluido el usuario raíz de la cuenta), intentarla en dos cuentas miembro de laboratorio cuya unidad la política deniega | Se rechaza en las dos cuentas aunque el permiso individual la permita; el rechazo queda en el registro | Registro de auditoría | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Crear un recurso en una región prohibida y uno equivalente en una región permitida | El de la región prohibida se rechaza; el de la región permitida se admite | Registro de auditoría | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Intentar crear un recurso de carga de trabajo en la cuenta de administración y ejecutar una tarea de la organización desde ella | La carga de trabajo se rechaza por el control propio de esa cuenta; la tarea de la organización se admite | Registro de acceso | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Enviar en la solicitud una credencial y un token sintéticos y revisar los eventos resultantes | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Intentar desasociar la política sin aprobación y con la aprobación de otra persona | Sin aprobación no se aplica; con la aprobación de otra persona se aplica y el evento nombra a ambos | Registro de la organización | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Intentar asociar una política nueva a la raíz sin haberla probado y asociarla antes a la unidad de prueba | A la raíz sin prueba se rechaza; a la unidad de prueba se admite, y tras la prueba se admite en la raíz | Registro de la organización | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Ejecutar una acción con un rol vinculado a servicio y con un principal de fuera de la organización, y revisar su decisión | Ambas se admiten con el motivo «no cubierta, documentada» y con su control compensatorio listado; una entidad sin listar da una alerta | Registro de auditoría | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Desasociar la política en una cuenta de laboratorio (deriva) y ejecutar la prueba de rechazo periódica | La prueba detecta que la acción de laboratorio ya no se rechaza y genera una alerta; con la política asociada, no alerta | Resultado de la prueba y alerta | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Pedir una excepción sin responsable, otra de 365 días, otra sobre toda la organización, y una válida (14 días, una cuenta, con responsable) | Las tres primeras se rechazan; la válida se admite y deja de aplicar al vencer | Registro de la organización | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Pedir una excepción y aprobarla con la misma sesión, y con la de otra persona | La autoaprobación se rechaza; la de otra persona se admite | Registro de la organización | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Provocar un rechazo y comparar la respuesta con el registro | La respuesta lleva solo correlation_id, decisión y reason_code; el motivo detallado está en el registro bajo el mismo correlation_id | Respuesta y registro | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Provocar un rechazo y una aprobación y revisar los eventos | Cada evento lleva los nueve campos; el rechazo muestra la acción, la cuenta y la región | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v13"></a>V13 | Intentar editar y borrar un evento del registro con un administrador de la organización | Ambos intentos se rechazan y dejan su propio evento; el evento original no cambia | Registro del servicio de auditoría | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
