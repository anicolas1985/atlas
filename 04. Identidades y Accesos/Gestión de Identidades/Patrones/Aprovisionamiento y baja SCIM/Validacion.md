# Validación — Aprovisionamiento y baja SCIM

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados contra ningún entorno real. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`) y [pruebas/test_orquestador_simulado.py](pruebas/test_orquestador_simulado.py) (un orquestador y una aplicación SCIM simulados en 127.0.0.1; comprueba el criterio de V01 a V12 con eventos, tokens, firmas y reloj sintéticos y cada variante defectuosa debe incumplirlo). Los casos «Parcial» tienen esa parte escrita y una parte que sigue manual en un laboratorio autorizado.

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Enviar dos veces el mismo evento de alta, tras la baja de esa persona, y un evento con fecha efectiva anterior a la de la baja | Ni el duplicado ni el evento anterior reactivan la cuenta | Registro del orquestador | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Crear en laboratorio una cuenta sin persona activa y esperar el intervalo de reconciliación | La reconciliación la detecta y la deshabilita | Registro de la reconciliación | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Mantener una sesión abierta con su token y dar de baja a la persona | La cuenta queda deshabilitada y la sesión y el token dejan de servir | Registro de la aplicación | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Simular que la aplicación responde con error a la baja y que acepta la petición sin deshabilitar la cuenta | La baja no se da por completada | Registro del orquestador | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Enviar un evento de baja sin firma válida de la fuente | Se rechaza sin efecto; con firma válida se acepta | Registro del orquestador | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Enviar un PATCH sin token, otro con el token vencido y otro con el token vigente | Los dos primeros se rechazan; el vigente se acepta | Registro de la aplicación | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Enviar una petición SCIM sin TLS y otra con TLS 1.0 | Ambas se rechazan; con TLS 1.2 se acepta | Registro de la aplicación | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Hacer que la aplicación falle siempre ante la baja | Se reintenta un número acotado de veces, queda pendiente y hay una alerta | Registro del orquestador | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Pedir un cambio sensible aprobado por el mismo solicitante y otro sin aprobación | Ambos se rechazan; con un aprobador distinto se aplica | Registro del orquestador | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Provocar un alta, una baja, un rechazo y una reconciliación | Cada evento lleva los campos mínimos | Muestra de eventos | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Provocar un rechazo por firma, otro por aprobación y otro por orden | La respuesta es el mismo mensaje en los tres y el motivo queda en el registro | Respuesta y registro del orquestador | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
