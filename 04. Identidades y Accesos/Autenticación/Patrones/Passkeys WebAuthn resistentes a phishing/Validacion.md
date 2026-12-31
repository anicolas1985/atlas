# Validación — Passkeys WebAuthn resistentes a phishing

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados contra ningún entorno real. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`) y [pruebas/test_rp_simulada.py](pruebas/test_rp_simulada.py) (una Relying Party simulada en 127.0.0.1; comprueba el criterio de V01 a V11 con aserciones, firmas y reloj sintéticos y cada variante defectuosa debe incumplirlo). Los casos «Parcial» tienen esa parte escrita y una parte que sigue manual en un laboratorio autorizado.

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Reenviar una aserción ya usada y presentar otra con un desafío que el servidor no emitió | Ambas se rechazan; una aserción nueva con un desafío vigente se acepta | Registro del servidor | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Presentar una aserción generada para otro origen, otra con un subdominio no esperado y otra con otro rpIdHash | Las tres se rechazan; con el origen y el rpIdHash esperados se acepta | Registro del servidor | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Presentar una aserción sin verificación de usuario ante una acción que la exige y otra ante una que no | Se rechaza donde se exige y se acepta donde no; sin presencia de usuario se rechaza siempre | Registro del servidor | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Inspeccionar los atributos de la cookie tras iniciar sesión | Lleva Secure, HttpOnly y SameSite explícito (Strict o Lax) | Respuesta del servidor | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin tokens, identificadores de sesión ni credenciales | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Pedir varios desafíos y medir su longitud y su repetición | Todos tienen al menos 16 bytes y no se repiten | Desafíos emitidos en laboratorio | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Presentar una aserción cuyo desafío ya venció | Se rechaza; antes del vencimiento se acepta | Registro del servidor | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Presentar una aserción con un contador menor o igual al guardado | Si el contador guardado o el recibido es distinto de cero y el recibido no es mayor, se rechaza y queda registrada; con un contador mayor se acepta; con ambos en cero se acepta | Registro del servidor | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Iniciar una sesión anónima, autenticar y comparar los identificadores | El identificador cambia y el anterior deja de servir | Respuesta del servidor | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Provocar una autenticación aceptada y otra rechazada | Cada evento lleva los campos mínimos, incluido auth_method | Muestra de eventos | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Provocar un rechazo por origen, otro por desafío y otro por contador | La respuesta es el mismo mensaje en los tres y el motivo queda en el registro | Respuesta y registro del servidor | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Pedir autenticación cuando el autenticador de passkey no está disponible. | No se ofrece contraseña, SMS ni pregunta de recuperación. | Pantalla o respuesta del relying party, sin secreto. | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
