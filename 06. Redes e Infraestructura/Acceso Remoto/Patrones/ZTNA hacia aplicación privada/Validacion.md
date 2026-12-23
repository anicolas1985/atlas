# Validación — ZTNA hacia aplicación privada

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un entorno real, y ninguno genera tráfico real ni toca un broker, un conector o una red reales). Scripts: [pruebas/test_ztna_simulado.py](pruebas/test_ztna_simulado.py) (criterio de cada caso contra un broker de acceso simulado en 127.0.0.1 y contra variantes defectuosas de `config.yaml`) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Pedir una aplicación asignada a otra persona y una asignada a la persona de prueba | La no asignada se rechaza (403) y la asignada se admite (200) | Registro del broker | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Abrir una sesión con postura conforme, degradar la postura del dispositivo y volver a usar la sesión | La sesión se corta en el uso siguiente a la degradación (401); sin cambio de postura sigue abierta | Registro del broker | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Con una sesión de la aplicación A, intentar llegar a la aplicación B y a otro host de la misma subred | No hay ruta a ningún destino distinto de la aplicación autorizada (403) | Registro de red | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Intentar la consola administrativa por el túnel de un usuario común | Se rechaza (403) y el motivo queda en el registro | Registro del broker | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Enviar solicitudes con una credencial y un token sintéticos y revisar los eventos de todos los casos | Los eventos traen identificadores, decisión y motivo y no contienen la credencial ni el token | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Autenticar con un solo factor, con dos factores iguales y con dos factores distintos | Con uno o con dos iguales se rechaza (401); con dos distintos se admite (200) | Registro del proveedor de identidad | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Pedir acceso con una postura medida hace 5 minutos y otra medida hace 30 | La reciente se admite y la vencida se rechaza (403); el límite de config.yaml no pasa de 15 minutos | Registro del broker | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Pedir una aplicación que no está en el catálogo y otra que sí tiene regla para la persona | La aplicación sin regla se rechaza (403); la que tiene regla se admite (200) | Registro del broker | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Usar una sesión a los 100 minutos y a los 500 minutos desde su inicio | A los 100 se admite (200); a los 500 se corta y exige autenticar de nuevo (401); el máximo de config.yaml no pasa de 480 | Registro del broker | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Usar una instrucción de enlace dos veces y otra instrucción pasados 120 segundos de su emisión | El primer uso se admite (200); el segundo y el de la instrucción vencida se rechazan (403); la vigencia de config.yaml no pasa de 60 segundos | Registro del conector | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Pedir el túnel cifrado y con el extremo autenticado, sin cifrar y con el extremo sin autenticar | Solo el túnel cifrado y con ambos extremos autenticados se admite (200); los otros se rechazan (403) | Registro del conector | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Provocar un rechazo y comparar la respuesta con el evento | La respuesta trae solo correlation_id, decisión y reason_code, y el evento con el mismo identificador trae el detalle | Respuesta del broker y registro | Parcial (requiere Runner o SIEM) |
| <a id="v13"></a>V13 | Provocar una decisión admitida y otra rechazada y leer los eventos | Cada evento trae marca de tiempo, correlation_id, sujeto, decisión, motivo, versión de política y recurso | Registro del broker | Parcial (requiere Runner o SIEM) |
| <a id="v14"></a>V14 | Abrir una sesión, revocar la cuenta y usar la sesión al plazo máximo de revocación | Al plazo máximo la sesión se corta (401); el plazo de config.yaml no pasa de 300 segundos | Registro del broker | Parcial (requiere Runner o SIEM) |
| <a id="v15"></a>V15 | Pedir acceso cuando la evaluación de política no responde | Se rechaza (503) y no se abre ninguna ruta alternativa | Registro del broker | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
