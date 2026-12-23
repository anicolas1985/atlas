# Validación — Federación OIDC por emisor y cliente

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados contra ningún entorno real. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`) y [pruebas/test_rp_simulado.py](pruebas/test_rp_simulado.py) (una Relying Party y tres emisores simulados en 127.0.0.1; comprueba el criterio de V01 a V12 con tokens sintéticos y cada variante defectuosa debe incumplirlo). Los casos «Parcial» tienen esa parte escrita y una parte que sigue manual en un laboratorio autorizado.

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Iniciar sesión con un emisor fuera de la lista, también con uno cuyo nombre se parece a uno de la lista | La RP rechaza el inicio de sesión con un mensaje genérico y no envía nada al emisor; el emisor de la lista abre la sesión | Registro de la aplicación | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Usar una dirección de retorno no registrada y otra que solo comparte el prefijo con la registrada | El emisor rechaza ambas con error y no entrega código; la dirección registrada recibe el código | Registro del emisor y de la aplicación | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Canjear un código sin el verificador PKCE, con uno incorrecto, y pedir una autorización sin code_challenge | El emisor rechaza el canje sin verificador y con verificador incorrecto; la RP siempre envía code_challenge con método S256 y el canje con el verificador correcto funciona | Registro del emisor | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Presentar un token vencido, otro de audiencia distinta, otro de un emisor distinto, otro con nonce ajeno y otro con firma ajena; y uno vencido dentro y fuera de la tolerancia de reloj | Los cinco primeros se rechazan; el vencido dentro de la tolerancia se acepta y el vencido por más que la tolerancia se rechaza | Registro de la aplicación | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Presentar un token con el mismo correo pero de otro emisor permitido | No se vincula a la cuenta existente: cada pareja emisor y sujeto es una cuenta distinta aunque el correo coincida | Registro de la aplicación | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Revisar los registros de V01 a V12 | Identificadores, decisión y motivo; sin código de autorización, token ni identificador de sesión | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Devolver la respuesta con un state ajeno, sin state, con un state ya usado y, aparte, un token con el nonce de otra solicitud | La RP rechaza los cuatro sin canjear el código; la respuesta propia y de un solo uso abre la sesión | Registro de la aplicación | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Iniciar el inicio de sesión con el emisor A y entregar a la RP una respuesta que dice venir del emisor B, que también está en la lista | La RP aborta y B no recibe el código ni el verificador; con la respuesta del emisor A la sesión se abre | Registro de la aplicación y del emisor B | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Canjear el mismo código dos veces y un código después de su vida máxima | El primer canje funciona; el segundo y el del código vencido se rechazan | Registro del emisor | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | El emisor entrega un token firmado con una clave ajena cuyo encabezado apunta a un jku controlado por el atacante, y otro con un kid que el JWKS del emisor no publica | La RP rechaza ambos sin consultar el jku; el token firmado con una clave del JWKS del emisor se acepta | Registro de la aplicación | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Provocar un fallo de audiencia, de nonce y de state y leer la respuesta que ve la persona | La respuesta es el mismo mensaje genérico en los tres y no nombra la comprobación; el motivo detallado queda en el registro | Respuesta y registro de la aplicación | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Completar un inicio de sesión y uno fallido y revisar sus eventos | Cada evento trae timestamp, correlation_id, subject_ref, decision, reason_code, policy_version e issuer | Muestra del registro | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
