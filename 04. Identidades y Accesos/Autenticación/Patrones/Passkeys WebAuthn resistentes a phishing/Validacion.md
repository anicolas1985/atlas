# Validación — Passkeys WebAuthn resistentes a phishing

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Reenviar una aserción ya usada | Se rechaza | Registro del servidor | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Presentar una aserción generada para otro origen | Se rechaza | Registro del servidor | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Presentar una aserción sin verificación de usuario ante una acción que la exige | Se rechaza | Registro del servidor | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Inspeccionar la cookie tras iniciar sesión | Lleva Secure, HttpOnly y SameSite, e identificador nuevo | Respuesta del servidor | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
