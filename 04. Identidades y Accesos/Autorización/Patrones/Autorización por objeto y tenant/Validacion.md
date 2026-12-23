# Validación — Autorización por objeto y tenant

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados contra ningún entorno real. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`) y [pruebas/test_backend_simulado.py](pruebas/test_backend_simulado.py) (un backend con motor de decisiones y un repositorio simulados; comprueba el criterio de V01 a V11 con tenants, objetos, tokens y reloj sintéticos y cada variante defectuosa debe incumplirlo). Los casos «Parcial» tienen esa parte escrita y una parte que sigue manual en un laboratorio autorizado.

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Con un usuario del tenant A pedir un objeto del tenant B, otro del tenant A sin permiso y otro propio con permiso | Los dos primeros se rechazan; el propio se acepta | Registro del backend | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Listar objetos enviando en el cuerpo un tenant distinto al del contexto | Se ignora el valor del cliente y solo se devuelven objetos del tenant del contexto | Registro del backend | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Hacer que el backend olvide el filtro de tenant al listar | El repositorio devuelve solo objetos del tenant del contexto | Registro del repositorio | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Hacer una petición permitida, revocar el permiso y repetirla enseguida | Se deniega de inmediato; si no se invalidara, la decisión cacheada vence en 60 s como máximo | Registro del backend | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Presentar un token con el tenant alterado, otro con otra audiencia, otro vencido y uno válido | Los tres primeros se rechazan; el válido se acepta | Registro del backend | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Con el mismo identificador de usuario y de objeto en dos tenants, permitir en uno y pedir en el otro | La decisión del primer tenant no se reutiliza en el segundo | Registro del backend | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Hacer que el motor no responda y pedir un objeto propio y uno sin regla | Ambos se deniegan | Registro del backend | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Ejecutar con el rol de la aplicación una consulta sin contexto de tenant | Se rechaza y no devuelve filas | Registro del repositorio | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Pedir un objeto de otro tenant, uno inexistente y uno propio sin permiso | La respuesta es la misma en los tres y el motivo queda en el registro | Respuesta y registro del backend | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Provocar un acceso permitido y uno denegado | Cada evento lleva los campos mínimos, con el tenant y el objeto | Muestra de eventos | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
