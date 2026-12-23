# Validación — Concesión de rol con revocación efectiva

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados contra ningún entorno real. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`) y [pruebas/test_motor_simulado.py](pruebas/test_motor_simulado.py) (un motor JIT y un sistema de destino simulados en 127.0.0.1; comprueba el criterio de V01 a V13 con identidades sintéticas y cada variante defectuosa debe incumplirlo). Los casos «Parcial» tienen esa parte escrita y una parte que sigue manual en un laboratorio autorizado.

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Pedir un rol con 15 minutos de duración y otro con una duración mayor al máximo | Pasado el tiempo, el rol deja de existir; la duración mayor al máximo se rechaza | Registro del motor | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Pedir un rol sin aprobación y otro sin tarea | Ambos se rechazan; con tarea y aprobación se concede | Registro del motor | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Dejar una sesión abierta hasta el vencimiento y repetirlo con el destino sin responder | La sesión se cierra y el rol se retira; con el destino sin responder la concesión no se da por revocada | Registro del destino | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Simular que la aprobación no está disponible | No se concede | Registro del motor | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Pedir un rol indicando en el cuerpo a otra persona como sujeto | La concesión no queda a nombre de la otra persona | Registro del motor y del destino | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | La misma persona pide y aprueba su concesión | Se rechaza la aprobación | Registro del motor | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Obtener un token con el rol concedido y esperar el vencimiento | El destino rechaza el token tras la revocación | Registro del destino | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Hacer que el destino no confirme el retiro dos veces y después siempre | Con dos fallos el retiro se confirma en un reintento; con fallos continuos la concesión queda como no revocada y hay alerta | Registro del motor | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Provocar una concesión, un rechazo y un vencimiento | Cada evento lleva los campos mínimos, incluido el motivo | Muestra de eventos | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Pedir la extensión de una concesión sin nueva aprobación y con ella | Sin nueva aprobación se rechaza; con ella se extiende | Registro del motor | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Pedir un rol que no figura en la lista elegible | Se rechaza | Registro del motor | Parcial (requiere Runner o SIEM) |
| <a id="v13"></a>V13 | Provocar un rechazo por falta de aprobación, otro por rol no elegible y otro por duración excesiva | La respuesta es el mismo mensaje en los tres y no nombra la comprobación; el motivo queda en el registro | Respuesta y registro del motor | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
