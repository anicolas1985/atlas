# Validación — Política este-oeste por identidad de workload

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un entorno real, y ninguno genera tráfico ni toca un agente, una malla, una autoridad de identidad o una red reales). Scripts: [pruebas/test_microsegmentacion_simulado.py](pruebas/test_microsegmentacion_simulado.py) (criterio de cada caso contra un punto de aplicación simulado en 127.0.0.1 y contra variantes defectuosas de `config.yaml`) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Una carga de laboratorio sin permiso intenta la misma conexión que el frontend, y el frontend la intenta | Se rechaza la primera y se admite la del frontend | Registro de enforcement | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Cambiar la etiqueta de una carga de laboratorio por «frontend» sin tener el certificado del frontend, o con el certificado de otra carga | No obtiene el permiso; el frontend con su certificado sí | Registro de enforcement | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | En la fase de observación, enviar un flujo legítimo que la política no contempla, y repetirlo en la fase de imposición | En observación pasa y queda registrado como «se habría denegado»; en imposición se rechaza | Telemetría de observación | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos con una credencial, un token y un contenido de sesión sintéticos | Identificadores, decisión y motivo; sin credenciales, tokens ni contenido de la sesión | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Presentar un certificado válido, uno de otro dominio de confianza, uno de CA, uno con dos identidades y uno vencido | Solo el válido se admite | Registro de enforcement | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Pedir un certificado de 10080 minutos y otro de 30 minutos | La vigencia concedida no pasa de la configurada; la de 30 minutos se concede entera | Registro de la autoridad de identidad | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Consultar el estado de un certificado al 60 % de su vigencia y al 10 % | Al 60 % toca renovar y no está vencido; al 10 % no toca renovar | Registro de la autoridad de identidad | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Revocar la identidad del frontend y volver a intentar la conexión, con su certificado aún vigente | Se rechaza en el siguiente intento | Registro de enforcement | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Intentar la conexión desde el backend hacia el frontend en el puerto permitido | Se rechaza | Registro de enforcement | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Intentar la conexión de un frontend de producción hacia un backend de desarrollo | Se rechaza | Registro de enforcement | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Simular que el servicio de política no responde e intentar la conexión permitida | Se deniega | Registro de enforcement | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Pedir un cambio de política sin aprobación, otro aprobado y otro con origen «cualquiera» | El primero y el tercero se rechazan; el segundo se aplica y deja un evento con su autor | Registro de enforcement | Parcial (requiere Runner o SIEM) |
| <a id="v13"></a>V13 | Realizar una conexión admitida, una denegada en observación y un cambio de política y leer los eventos | Cada evento tiene los ocho campos y el modo | Registro de enforcement | Parcial (requiere Runner o SIEM) |
| <a id="v14"></a>V14 | Provocar una denegación y leer lo que recibe el origen | Solo código, correlation_id y decisión; la política está en el registro | Respuesta al origen | Parcial (requiere Runner o SIEM) |
| <a id="v15"></a>V15 | Pedir el paso a imposición con 3 días de observación y con 14 días | Con 3 días se rechaza; con 14 se admite | Registro de enforcement | Parcial (requiere Runner o SIEM) |
| <a id="v16"></a>V16 | Pedir la misma identidad para dos cargas distintas | La segunda se rechaza | Registro de la autoridad de identidad | Parcial (requiere Runner o SIEM) |
| <a id="v17"></a>V17 | Llegar al backend con la política de red permitida y sin la autorización propia, y con ella | Sin autorización se rechaza; con ella se admite | Registro del backend | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
