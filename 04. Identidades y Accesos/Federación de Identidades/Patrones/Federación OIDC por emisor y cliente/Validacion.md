# Validación — Federación OIDC por emisor y cliente

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Presentar un token firmado por un emisor fuera de la lista | Se rechaza | Registro de la aplicación | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Usar una dirección de retorno no registrada | Se rechaza | Registro del emisor y de la aplicación | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Canjear un código sin el verificador PKCE correcto | Se rechaza | Registro del emisor | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Presentar un token vencido y otro de audiencia distinta | Ambos se rechazan | Registro de la aplicación | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Presentar un token con el mismo correo pero de otro emisor permitido | No se vincula a la cuenta existente | Registro de la aplicación | Manual (guía en la colección y aquí) |
| <a id="v06"></a>V06 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
