# Validación — Dynamic Secrets

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados contra ningún entorno real. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`) y [pruebas/test_gestor_simulado.py](pruebas/test_gestor_simulado.py) (un gestor de secretos y una base de datos simulados en 127.0.0.1; comprueba el criterio de V01 a V10 con identidades y credenciales sintéticas y cada variante defectuosa debe incumplirlo). Los casos «Parcial» tienen esa parte escrita y una parte que sigue manual en un laboratorio autorizado.

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Presentar un token de laboratorio con otra audiencia, otro con otro emisor y otro vencido | Los tres se rechazan; uno válido se acepta | Registro del gestor | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Pedir un rol de otra aplicación y usar la credencial de laboratorio para una operación fuera de su rol | El rol ajeno se rechaza y la operación fuera del rol la rechaza la base | Registro de la base | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Usar la credencial de laboratorio tras vencer su lease | Se rechaza | Registro de la base | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Mantener abierta una sesión de laboratorio al vencer el lease | La credencial se revoca y la sesión se cierra | Registro de la base | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Pedir la credencial y conectar a la base sin TLS | Ambas se rechazan; por TLS se aceptan | Registro del gestor y de la base | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Renovar un lease con un token vencido y con uno válido | El vencido no renueva; el válido sí | Registro del gestor | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Provocar una emisión, un rechazo y una revocación | Cada evento lleva los campos mínimos | Muestra de eventos | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Provocar un rechazo por audiencia, otro por emisor y otro por rol ajeno | La respuesta es el mismo mensaje en los tres y no nombra la comprobación; el motivo queda en el registro | Respuesta y registro del gestor | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Hacer que la base no confirme la revocación al vencer el lease | El gestor alerta y deja la credencial como no revocada | Registro del gestor | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
