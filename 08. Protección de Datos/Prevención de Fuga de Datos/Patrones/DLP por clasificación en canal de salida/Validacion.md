# Validación — DLP por clasificación en canal de salida

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un entorno real, y ninguno envía datos reales ni contacta a un destino real). Scripts: [pruebas/test_dlp_simulado.py](pruebas/test_dlp_simulado.py) (criterio de cada caso contra un punto de control DLP simulado en 127.0.0.1 y contra variantes defectuosas; la parte con canales, detectores y destinos reales queda manual) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).


<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Enviar un archivo restringido de laboratorio a un destino externo aprobado, uno público y uno interno | El restringido se bloquea (403) con el motivo restringido_externo; el público al exterior y el restringido a un destino interno se permiten (200) | Registro del control | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Pedir una excepción con un aprobador que no es el dueño, con el mismo solicitante como aprobador y con el dueño | El aprobador ajeno recibe un rechazo (403) con el motivo sin_autoridad; la auto aprobación se rechaza (403) con el motivo auto_aprobacion; la del dueño se acepta (200) y permite el envío (200) | Registro del control | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Bloquear un envío restringido y revisar el evento | El evento lleva la huella del objeto y la decisión, y no el contenido | Registro del control | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Enviar una credencial, un token y un contenido de sesión sintéticos en dos envíos bloqueados y revisar los eventos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Enviar al exterior un dato sin etiqueta y uno público | El dato sin etiqueta se bloquea (403) con el motivo restringido_externo; el público se permite (200) | Registro del control | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Enviar al exterior un archivo cifrado sintético y uno sin cifrar | El cifrado se bloquea (422) con el motivo contenido_no_inspeccionable; el sin cifrar público se permite (200) | Registro del control | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Enviar al exterior un dato etiquetado como público cuyo contenido tiene un marcador restringido sintético | Se bloquea (403) con el motivo restringido_externo | Registro del control | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Enviar un dato interno a un destino externo aprobado y a otro que no está en la lista | Al aprobado se envía (200); al no aprobado se rechaza (403) con el motivo destino_no_aprobado | Registro del control | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Pedir excepciones sin vencimiento, a 120 días y a 30 días, y enviar a los 10 y a los 31 días | Sin vencimiento se rechaza (422) con el motivo sin_vencimiento; a 120 días, con el motivo plazo_excesivo; la de 30 días permite el envío a los 10 días y no a los 31 | Registro del control | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Provocar un bloqueo y comparar la respuesta con el evento | La respuesta trae solo correlation_id, decisión y reason_code, y el evento con el mismo identificador trae el detalle | Respuesta del sistema y registro | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Bloquear un envío, permitir otro y leer los dos eventos | Cada evento lleva sello de tiempo, correlación, sujeto, decisión, motivo, versión de política, regla, huella del objeto y destino | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Desactivar una regla sin aprobación, con la aprobación de otra persona, y enviar un dato restringido en cada caso | Sin aprobación se rechaza (403) con el motivo cambio_sin_aprobacion y la regla sigue bloqueando; con aprobación se acepta (200) y queda un evento del cambio | Registro del control | Parcial (requiere Runner o SIEM) |
| <a id="v13"></a>V13 | Simular la caída del punto de control y enviar al exterior un dato restringido y uno público | El restringido se rechaza (503) con el motivo control_no_disponible; el público sigue (200) | Registro del control | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
