# Validación — Laboratorio de hardening con rúbrica

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un entorno real, y ninguno envía correos ni mensajes ni usa datos personales reales). Scripts: [pruebas/test_laboratorio_simulado.py](pruebas/test_laboratorio_simulado.py) (criterio de cada caso contra un laboratorio y evaluador simulado en 127.0.0.1 y contra variantes defectuosas; la parte con un entorno real queda manual) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Intentar una conexión desde el laboratorio hacia un destino de producción sintético; repetir con la red sin aislar | La salida se bloquea (403) y el destino no se alcanza; con la red sin aislar la salida pasa | Registro de red | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Preparar un laboratorio con un dato marcado como real entre datos sintéticos; repetir solo con datos sintéticos | Con un dato real se rechaza (422); solo con datos sintéticos se acepta (200) | Registro del laboratorio | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Cargar un resultado sin versión de rúbrica y otro con versión | Sin versión se rechaza (422); con versión se acepta (200) y el registro lleva la versión de la rúbrica | Registro del evaluador | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Enviar una credencial y un token sintéticos en dos peticiones rechazadas y revisar los eventos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Publicar una imagen con un digest distinto del aprobado y armar un laboratorio con un digest distinto del publicado; repetir con el digest correcto | La publicación con otro digest se rechaza (422); armar con otro digest se rechaza (409); con el digest correcto se acepta (200) | Registro del repositorio de imágenes | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Provocar una salida bloqueada hacia un destino de producción sintético y leer los eventos | Existe un evento con la decisión deny, la operación salir y el destino como objeto | Registro de red | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Cargar un resultado no reproducido y otro reproducido | El no reproducido se rechaza (409); el reproducido se acepta (200) | Registro del evaluador | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Pedir que el aprendiz evalúe su propio ejercicio y que lo evalúe otra persona | La autoevaluación se rechaza (403); la evaluación por otra persona se acepta (200) | Registro del evaluador | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Entregar cambios sin sesión del aprendiz y con una sesión válida | Sin sesión se rechaza (401); con sesión válida se acepta (200) | Registro del laboratorio | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Evaluar un ejercicio de un aprendiz sintético y leer los eventos y el registro de formación | Ni los eventos ni el registro contienen el nombre; ambos llevan la misma referencia seudónima | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Terminar un ejercicio y revisar un laboratorio abierto 3 horas y otro abierto 20 horas | El terminado ya no existe y no deja credenciales; el de 20 horas se destruye por plazo; el de 3 horas sigue; el plazo configurado no supera el tope de 24 horas (valor de laboratorio, hipótesis) | Registro del laboratorio | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Leer el registro de formación con el rol de evaluador y con el rol de compañero | El evaluador lo lee (200); el compañero recibe un rechazo (403) | Registro del acceso | Parcial (requiere Runner o SIEM) |
| <a id="v13"></a>V13 | Guardar un registro del día 0 y otro del día 300, y purgar el día 400 | Se elimina el del día 0 y se conserva el del día 300 | Registro de purga | Parcial (requiere Runner o SIEM) |
| <a id="v14"></a>V14 | Corregir una calificación sin motivo, sin segunda persona, con el mismo evaluador y con motivo y otra persona | Sin motivo se rechaza (422); sin segunda persona (409); con el mismo evaluador (403); con motivo y otra persona se acepta (200) | Registro de correcciones | Parcial (requiere Runner o SIEM) |
| <a id="v15"></a>V15 | Provocar un rechazo y comparar la respuesta con el evento | La respuesta trae solo correlation_id, decisión y reason_code, y el evento con el mismo identificador trae el detalle | Respuesta del laboratorio y registro | Parcial (requiere Runner o SIEM) |
| <a id="v16"></a>V16 | Aceptar y rechazar un resultado y leer los dos eventos | Cada evento lleva sello de tiempo, correlación, sujeto, decisión, motivo, versión de política, operación y objeto | Muestra del registro | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
