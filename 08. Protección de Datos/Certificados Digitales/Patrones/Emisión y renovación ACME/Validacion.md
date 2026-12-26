# Validación — Emisión y renovación ACME

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un entorno real, y ninguno contacta a una CA real ni usa claves, certificados o tokens reales). Scripts: [pruebas/test_acme_simulado.py](pruebas/test_acme_simulado.py) (criterio de cada caso contra una CA ACME simulada en 127.0.0.1, con claves efímeras generadas al ejecutar, y contra variantes defectuosas; la parte con CA, DNS y software real queda manual) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).


<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Crear una orden y finalizarla sin publicar el registro del desafío, y después publicarlo con el valor correcto y finalizar de nuevo | Sin el registro, la CA rechaza (403) con el motivo desafio_no_cumplido; con el valor correcto emite (200) | Registro de la CA | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Emitir un certificado de 90 días, pasar al día 61 con una falla de renovación y comparar con un sistema que renueva solo al vencimiento | Se alerta (503, motivo renovacion_fallida, alerta verdadera) mientras el certificado sigue vigente | Registro del cliente | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Enviar una orden que incluye una clave privada sintética generada en la prueba y revisar el estado de la CA | La CA rechaza (400) con el motivo clave_privada_recibida y el valor no aparece en su estado ni en sus eventos | Estado y eventos de la CA | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Pedir una orden con una credencial, un token y un contenido de sesión sintéticos, una aceptada y una rechazada, y revisar los eventos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Pedir una orden cuyo CSR trae la clave pública de la cuenta y otra con una clave distinta | La primera se rechaza (400) con el motivo clave_de_cuenta_reutilizada; la segunda se acepta (200) | Registro de la CA | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Enviar una orden firmada, repetir la misma petición con el mismo nonce y enviar otra firmada con una clave que no es de la cuenta | La repetición se rechaza (400, badNonce) y la firma ajena (401, firma_invalida); la primera se acepta (200) | Registro de la CA | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Crear dos órdenes, una con un token propuesto por el cliente, y medir la longitud de los tokens | Los tokens tienen al menos 128 bits, son distintos entre sí y el propuesto por el cliente se ignora | Respuesta de la CA | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Publicar el registro correcto en una zona firmada, una vez como respuesta con firma y otra como respuesta sin firma | La respuesta con firma emite (200); la respuesta sin firma se rechaza (403) con el motivo dnssec_invalido | Registro de la CA | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Pedir la validación hacia un destino público, hacia uno interno y hacia uno público que redirige a uno interno | El público se acepta (200); el interno y la redirección al interno se rechazan (403) con el motivo destino_no_publico | Registro de la CA | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Enviar 101 órdenes firmadas de una misma cuenta en un día | Antes de la orden 101, la CA responde (429) con el motivo rateLimited | Registro de la CA | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Desplegar una cadena PEM sintética que incluye un bloque PRIVATE KEY y otra con solo certificados | La primera se rechaza (422) con el motivo cadena_invalida; la segunda se acepta (200) | Registro del endpoint | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Desplegar un certificado con la clave local que corresponde y con otra clave | El que corresponde se acepta (200); el otro se rechaza (422) con el motivo clave_no_corresponde | Registro del endpoint | Parcial (requiere Runner o SIEM) |
| <a id="v13"></a>V13 | Emitir un certificado de 90 días y consultar al monitor en el día 50 y en el día 61 | El día 50 no renueva (200, no_aun) y el día 61 renueva (200, renovado) | Registro del cliente | Parcial (requiere Runner o SIEM) |
| <a id="v14"></a>V14 | Pedir una orden para un dominio aprobado y otra para uno que no está en la política | La aprobada se acepta (200); la otra se rechaza (403) con el motivo identificador_no_aprobado | Registro de la CA | Parcial (requiere Runner o SIEM) |
| <a id="v15"></a>V15 | Cambiar la política sin aprobación, con la misma persona como aprobadora y con otra, y pedir una orden para el dominio nuevo en cada caso | Sin aprobación y con auto aprobación se rechaza (403) con el motivo cambio_sin_aprobacion y el dominio sigue rechazado; con otra persona se acepta (200) y queda un evento del cambio | Registro de la CA | Parcial (requiere Runner o SIEM) |
| <a id="v16"></a>V16 | Emitir un certificado, rechazar otra orden y leer los dos eventos | El evento de la emisión lleva los nueve campos y el del rechazo al menos los seis básicos y el identificador | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v17"></a>V17 | Provocar un desafío fallido cuyo servidor validado responde con un marcador sintético y leer la respuesta y el evento | La respuesta trae solo correlation_id, decisión y reason_code; el marcador no aparece en la respuesta | Respuesta del sistema | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
