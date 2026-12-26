# Validación — Etiquetado y control de transferencia

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un entorno real, y ninguno transfiere datos reales ni contacta a un destino real). Scripts: [pruebas/test_etiquetado_simulado.py](pruebas/test_etiquetado_simulado.py) (criterio de cada caso contra un motor de clasificación y un punto de salida simulados en 127.0.0.1, y contra variantes defectuosas; la parte con catálogos, canales y destinos reales queda manual) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).


<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Cambiar la etiqueta de un dataset siendo el dueño y siendo otra persona | El cambio de quien no es dueño se rechaza (403) con el motivo sin_autoridad; el del dueño se acepta (200) | Registro del motor | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Transferir a un destino aprobado un dataset sin etiqueta y uno público | El sin etiqueta se retiene (409) con el motivo etiqueta_pendiente_de_revision; el público se permite (200) | Registro del punto de salida | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Transferir un dataset restringido de laboratorio a un destino externo aprobado, uno público y uno interno | El restringido al externo se bloquea (403) con el motivo restringido_externo; el público al externo y el restringido al interno se permiten (200) | Registro del punto de salida | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Pedir dos transferencias, una permitida y una bloqueada, con una credencial, un token y un contenido de sesión sintéticos, y revisar los eventos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Asignar a un dataset una etiqueta que no está en la taxonomía y otra que sí | La etiqueta inventada se rechaza (422) con el motivo etiqueta_fuera_de_taxonomia; la de la taxonomía se acepta (200) | Registro del motor | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Bajar la etiqueta de restringido a público sin aprobación, con la misma persona como aprobadora y con una segunda persona, y subir una etiqueta sin aprobación | Sin aprobación y con auto aprobación se rechaza (403) con el motivo baja_sin_aprobacion; con una segunda persona se acepta (200); la subida se acepta (200) | Registro del motor | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Transferir un dataset interno a un destino externo aprobado y a otro que no está en la lista | Al aprobado se envía (200); al no aprobado se rechaza (403) con el motivo destino_no_aprobado | Registro del punto de salida | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Pedir excepciones sin vencimiento, a 120 días y a 30 días, y transferir a los 10 y a los 31 días | Sin vencimiento se rechaza (422) con el motivo sin_vencimiento; a 120 días, con el motivo plazo_excesivo; la de 30 días permite la transferencia a los 10 días y no a los 31 | Registro del punto de salida | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Pedir una excepción con un aprobador que no es el dueño, con el mismo solicitante como aprobador y con el dueño | El aprobador ajeno recibe un rechazo (403) con el motivo sin_autoridad; la auto aprobación se rechaza (403) con el motivo auto_aprobacion; la del dueño se acepta (200) y permite la transferencia (200) | Registro del punto de salida | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Provocar un bloqueo y comparar la respuesta con el evento | La respuesta trae solo correlation_id, decisión y reason_code, y el evento con el mismo identificador trae el detalle | Respuesta del sistema y registro | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Cambiar una etiqueta, permitir una transferencia, bloquear otra y leer los tres eventos | Cada evento lleva sello de tiempo, correlación, sujeto, decisión, motivo, versión de política, dataset y etiqueta, y los de transferencia también el destino | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Desactivar la regla de lo restringido sin aprobación, con la misma persona como aprobadora y con otra, y transferir un dataset restringido en cada caso | Sin aprobación y con auto aprobación se rechaza (403) con el motivo cambio_sin_aprobacion y la regla sigue bloqueando; con otra persona se acepta (200) y queda un evento del cambio | Registro del motor | Parcial (requiere Runner o SIEM) |
| <a id="v13"></a>V13 | Simular la caída del catálogo y transferir un dataset público y uno restringido | Ambos se rechazan (503) con el motivo catalogo_no_disponible | Registro del punto de salida | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
