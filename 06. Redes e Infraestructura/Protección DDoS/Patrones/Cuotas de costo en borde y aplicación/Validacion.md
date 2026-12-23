# Validación — Cuotas de costo en borde y aplicación

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un entorno real, y ninguno genera tráfico, carga ni gasto reales ni toca un gateway, una caché o un servicio de terceros). Scripts: [pruebas/test_cuotas_simulado.py](pruebas/test_cuotas_simulado.py) (criterio de cada caso contra un gateway de cuotas y una aplicación simulados en 127.0.0.1 y contra variantes defectuosas de `config.yaml`) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Enviar 61 solicitudes en un minuto con un sujeto sintético y 1 con otro sujeto | Las 60 primeras se admiten, la 61 se rechaza (429) y el otro sujeto no se ve afectado; la cuota de config.yaml no pasa de 1000 | Registro del gateway | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Provocar un rechazo por cuota y leer el tiempo de reintento | La respuesta indica el tiempo de reintento de config.yaml, entre 1 y 3600 segundos | Respuesta del gateway | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Registrar un umbral con un informe de capacidad y otro sin informe | El umbral con informe se acepta (200); el umbral sin informe se rechaza (422) | Informe de capacidad | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Enviar solicitudes con una credencial y un token sintéticos y revisar los eventos | Los eventos traen identificadores, decisión y motivo y no contienen la credencial ni el token | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Enviar 61 solicitudes con el mismo sujeto autenticado y un identificador de cliente distinto en cada una | La solicitud 61 se rechaza (429) aunque cada identificador de cliente sea distinto | Registro del gateway | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Enviar una solicitud con 10 operaciones y otra con 11 | La de 10 se admite (200); la de 11 se rechaza (422) | Registro del gateway | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Pedir una página de 100 registros y otra de 101 | La de 100 se admite (200); la de 101 se rechaza (422) | Registro del gateway | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Enviar una solicitud con un cuerpo de 1000 bytes y otra declarada de 2 MiB | La pequeña se admite (200); la de 2 MiB se rechaza (413) sin llegar a la aplicación | Registro del gateway | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Ejecutar una operación de 2 segundos y otra de 30 segundos simulados | La de 2 s termina (200); la de 30 s se corta (504) y libera sus recursos; el máximo de config.yaml no pasa de 10 s | Registro de la aplicación | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Llamar 11 veces a una ruta de costo 50 y 60 veces a una ruta de costo 1 | La ruta cara se rechaza en la solicitud 11 (429, cuota de costo) aunque la cuota por solicitud no se haya agotado; la barata admite las 60 | Registro del gateway | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Iniciar 5 ejecuciones simultáneas de una operación cara directo en la aplicación y una sexta | Las 5 primeras se admiten (200); la sexta se rechaza (503) sin pasar por el gateway; el máximo de config.yaml no pasa de 5 | Registro de la aplicación | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Con el almacén de contadores no disponible, enviar 31 solicitudes del mismo sujeto | La 31 se rechaza (429) por el límite local; el gateway no deja pasar todo | Registro del gateway | Parcial (requiere Runner o SIEM) |
| <a id="v13"></a>V13 | Pedir un recurso autenticado como un sujeto y luego como otro; pedir dos veces un recurso público | El segundo sujeto no recibe los datos del primero; el recurso público se sirve desde la caché la segunda vez | Registro de la caché | Parcial (requiere Runner o SIEM) |
| <a id="v14"></a>V14 | Llamar a un servicio de terceros simulado hasta superar las 1000 unidades diarias | La llamada que supera el tope se rechaza (429) y no se envía al tercero; el tope de config.yaml no pasa de 1000 | Registro de la aplicación | Parcial (requiere Runner o SIEM) |
| <a id="v15"></a>V15 | Acumular gasto simulado hasta el 79 %, el 80 % y el 100 % del tope | No hay alerta al 79 %; hay una alerta al 80 %; el porcentaje de config.yaml no pasa de 80 | Registro del responsable | Parcial (requiere Runner o SIEM) |
| <a id="v16"></a>V16 | Provocar un rechazo por cuota y comparar la respuesta con el evento | La respuesta trae solo correlation_id, decisión, reason_code y retry_after, y el evento con el mismo identificador trae el detalle | Respuesta del gateway y registro | Parcial (requiere Runner o SIEM) |
| <a id="v17"></a>V17 | Provocar una decisión admitida y otra rechazada y leer los eventos | Cada evento trae marca de tiempo, correlation_id, sujeto, decisión, motivo, versión de política y ruta | Registro del gateway | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
