# Validación — Bóveda reversible con permiso de destokenización

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un entorno real, y ninguno usa claves, credenciales ni datos reales). Scripts: [pruebas/test_tokenizacion_simulado.py](pruebas/test_tokenizacion_simulado.py) (criterio de cada caso contra un servicio de tokenización simulado en 127.0.0.1, con valores sintéticos y claves y credenciales efímeras generadas en tiempo de ejecución, y contra variantes defectuosas; la parte con un servicio, una bóveda y una red reales queda manual) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).


<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Pedir el valor original con un consumidor sin el permiso de destokenización y con el rol autorizado | El consumidor recibe un rechazo (403) con el motivo rol_no_permitido; el rol autorizado recupera el valor (200) | Registro del servicio | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Usar un token con el propósito con el que se emitió y con otro propósito | Con otro propósito se rechaza (403) con el motivo proposito_distinto; con el propio se acepta (200) | Registro del servicio | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Intentar leer la bóveda con una cuenta de aplicación, con una de consumidor y con la cuenta del servicio | Las cuentas de aplicación y de consumidor reciben un rechazo (403) con el motivo acceso_denegado; la del servicio lee (200) y ve solo cifrado | Registro de la bóveda | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Provocar rechazos con una credencial, un token de acceso, un contenido de sesión y un valor sensible sintéticos y revisar los eventos | Identificadores, decisión y motivo; sin credenciales, tokens de acceso, contenido de sesión ni el valor sensible | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Tokenizar el mismo valor dos veces con el mismo propósito y una vez con otro, y comparar con un resumen del valor | El mismo valor y propósito dan el mismo token; otro propósito da otro token; ningún token es un resumen del valor | Respuestas del servicio | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Destokenizar con una finalidad incluida en el permiso y con otra que no lo está | La finalidad no incluida se rechaza (403) con el motivo finalidad_no_permitida; la incluida recupera el valor (200) | Registro del servicio | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Destokenizar 21 tokens en una misma hora con una identidad autorizada | Las primeras 20 se aceptan (200); la 21 se rechaza (429) con el motivo limite_excedido | Registro del servicio | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Asignar con el administrador el permiso de destokenizar a sí mismo y a la identidad autorizada | A sí mismo se rechaza (403) con el motivo rol_no_permitido; a la identidad autorizada se acepta (200) | Registro del servicio | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Tokenizar con una credencial que no es la de la identidad y con la suya | La credencial ajena recibe un rechazo (401) con el motivo identidad_no_autenticada; la propia se acepta (200) | Registro del servicio | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Leer la bóveda con la cuenta del servicio y buscar en ella la clave y el valor original | Ni la clave ni el valor original aparecen en lo que se lee de la bóveda | Lectura de la bóveda | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Tokenizar el valor por un canal en claro y por uno cifrado | El canal en claro se rechaza (426) con el motivo canal_no_protegido; el cifrado se acepta (200) | Registro del servicio | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Destokenizar con una identidad autorizada hacia un destino aprobado y hacia otro que no lo está | El destino no aprobado se rechaza (403) con el motivo destino_no_aprobado; el aprobado recibe el valor (200) | Registro del servicio | Parcial (requiere Runner o SIEM) |
| <a id="v13"></a>V13 | Provocar un rechazo y comparar la respuesta con el evento | La respuesta trae solo correlation_id, decisión y reason_code, y el evento con el mismo identificador trae el detalle | Respuesta del sistema y registro | Parcial (requiere Runner o SIEM) |
| <a id="v14"></a>V14 | Tokenizar, destokenizar y destokenizar con una finalidad no permitida, y leer los eventos | Cada evento lleva sello de tiempo, correlación, sujeto, decisión, motivo, versión de política, operación, finalidad y referencia opaca del token; la referencia no es el token | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v15"></a>V15 | Preguntar al servicio si un token y un valor original sintéticos son tokens | El token se reconoce como token y el valor original no | Respuesta del servicio | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
