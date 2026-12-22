# Validación — Sesión administrativa intermediada por PAM

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados contra ningún entorno real. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`) y [pruebas/test_broker_simulado.py](pruebas/test_broker_simulado.py) (un broker PAM, una bóveda, un sistema administrado y un almacén de grabaciones simulados en 127.0.0.1; comprueba el criterio de V01 a V14 con identidades sintéticas y cada variante defectuosa debe incumplirlo). Los casos «Parcial» tienen esa parte escrita y una parte que sigue manual en un laboratorio autorizado.

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Intentar abrir una sesión sin segundo factor, con una aprobación vigente | Se rechaza; con factor fuerte y la misma aprobación la sesión se abre | Registro del broker | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Pedir una sesión sin aprobación y otra con una aprobación cuya ventana empieza más tarde | Ambas se rechazan; con una aprobación vigente se abre | Registro del broker | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Intentar conectar directo al sistema de laboratorio sin el broker y con una cuenta local compartida | Las dos conexiones directas se rechazan; la conexión por el broker funciona | Registro del sistema y de red | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Ejecutar dos comandos en una sesión, uno de ellos con una contraseña escrita en la línea de comandos | La grabación tiene los dos comandos atribuidos a la persona y la contraseña escrita aparece enmascarada | Registro de la sesión | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Usar la vía de emergencia en laboratorio con el broker caído | Se concede, se genera una alerta en el momento del uso y queda una revisión pendiente | Alerta y registro | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Revisar los eventos de V01 a V14 | Identificadores, decisión y motivo; sin credenciales, tokens ni contenido de sesión | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | La misma persona pide y aprueba su sesión; después la aprueba otra persona autenticada | La autoaprobación se rechaza; la aprobación de otra persona abre la sesión | Registro del broker | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Abrir una sesión y revisar la respuesta al administrador, la grabación y los eventos | Ninguno contiene la credencial prestada | Respuesta, grabación y eventos | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Cerrar una sesión y presentar al sistema administrado la credencial usada en ella | El sistema rechaza la credencial anterior; la sesión siguiente usa otra | Registro del sistema y de la bóveda | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Pedir una ventana mayor que el máximo y mantener una sesión abierta más allá de su ventana | La ventana excesiva se rechaza; el comando enviado después del vencimiento se rechaza | Registro del broker | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Dejar sin servicio el almacén de grabaciones y pedir una sesión aprobada | No se abre la sesión y no se ejecuta ningún comando; el evento registra el motivo | Registro del broker | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | El administrador de la sesión intenta borrar su grabación y leerla; un auditor la lee | El borrado y la lectura por el administrador se rechazan; el auditor la lee | Registro del almacén de grabaciones | Parcial (requiere Runner o SIEM) |
| <a id="v13"></a>V13 | Completar una sesión permitida y una rechazada y revisar sus eventos | Cada evento trae los seis campos mínimos | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v14"></a>V14 | Provocar un rechazo por falta de factor fuerte, otro por falta de aprobación y otro por ventana excesiva | La respuesta es el mismo mensaje en los tres y no nombra la comprobación; el motivo queda en el registro | Respuesta y registro del broker | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
