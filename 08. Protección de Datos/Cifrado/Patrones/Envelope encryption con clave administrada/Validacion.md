# Validación — Envelope encryption con clave administrada

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un entorno real, y ninguno usa claves, certificados ni datos reales). Scripts: [pruebas/test_envelope_simulado.py](pruebas/test_envelope_simulado.py) (criterio de cada caso contra un servicio de claves simulado en 127.0.0.1, con claves efímeras generadas en tiempo de ejecución, y contra variantes defectuosas; la parte con un servicio de claves, una biblioteca y un almacenamiento reales queda manual) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).


<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Modificar un byte del dato cifrado de laboratorio y descifrar | El descifrado falla (422) con el motivo autenticacion_fallida y no devuelve el dato; el original se descifra (200) | Registro de la aplicación | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Cifrar dos datos con la misma clave y llegar al tope de usos de la clave | Los dos nonces son distintos y al llegar al tope se rechaza (409) con el motivo limite_de_usos | Registro de la biblioteca | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Pedir una clave de datos para otro propósito que el de la clave | Se rechaza (403) con el motivo proposito_distinto; el propósito correcto se acepta (200) | Registro del servicio de claves | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Cifrar y desenvolver con una clave de laboratorio y buscar la clave de datos y la clave maestra en los eventos | Ni la clave de datos ni la clave maestra aparecen en los eventos | Registros de la aplicación | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Enviar una credencial, un token y un contenido de sesión sintéticos en dos operaciones rechazadas y revisar los eventos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Pedir claves de datos para dos objetos distintos con la misma clave maestra | Cada objeto recibe una clave de datos distinta | Registro del servicio de claves | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Pedir al servicio la exportación de la clave maestra | Se rechaza (403) con el motivo exportacion_denegada y la clave maestra no aparece en la respuesta | Registro del servicio de claves | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Cifrar un dato y revisar lo que la biblioteca dejó en disco, en la caché y en los eventos | La clave de datos en claro no está en el disco, en la caché ni en los eventos | Revisión de la aplicación | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Desenvolver la clave de datos de un objeto con el contexto de otro y con el suyo | Con el contexto de otro objeto se rechaza (403) con el motivo contexto_distinto; con el propio se acepta (200) | Registro del servicio de claves | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Pedir y desenvolver una clave de datos con una identidad autorizada y con una que no lo está | La identidad no autorizada recibe un rechazo (403) con el motivo sin_autorizacion; la autorizada se acepta (200) | Registro del servicio de claves | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Pedir una clave de datos a los 400 días de la clave maestra, rotarla y desenvolver una clave envuelta antes de la rotación | Sin rotar se rechaza (409) con el motivo rotar_clave; tras rotar se acepta (200) y la clave envuelta anterior sigue desenvolviéndose | Registro del servicio de claves | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Rotar la clave con el rol administrador, con la aplicación, y desenvolver una clave de datos con el administrador | La aplicación no puede rotar (403) y el administrador no puede desenvolver (403) con el motivo rol_no_permitido; el administrador rota (200) | Registro del servicio de claves | Parcial (requiere Runner o SIEM) |
| <a id="v13"></a>V13 | Pedir destruir la clave maestra, desenvolver a los 3 días, cancelar, programar de nuevo y desenvolver a los 8 y a los 10 días | Durante la espera (a los 3 y a los 8 días) la clave sigue desenvolviendo (200) y la destrucción se puede cancelar; a los 10 días la clave se destruye y desenvolver da 410 con el motivo clave_destruida | Registro del servicio de claves | Parcial (requiere Runner o SIEM) |
| <a id="v14"></a>V14 | Provocar un rechazo y comparar la respuesta con el evento | La respuesta trae solo correlation_id, decisión y reason_code, y el evento con el mismo identificador trae el detalle | Respuesta del sistema y registro | Parcial (requiere Runner o SIEM) |
| <a id="v15"></a>V15 | Rechazar una llamada, aceptar otra y leer los dos eventos | Cada evento lleva sello de tiempo, correlación, sujeto, decisión, motivo, versión de política, operación y referencia de la clave | Muestra del registro | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
