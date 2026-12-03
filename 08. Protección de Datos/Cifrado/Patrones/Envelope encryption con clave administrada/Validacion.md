# Validación — Envelope encryption con clave administrada

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Modificar un byte del dato cifrado de laboratorio | El descifrado falla | Registro de la aplicación | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Cifrar dos datos con el mismo nonce y clave | La biblioteca lo impide o lo detecta | Registro de la biblioteca | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Usar una clave para otro propósito | Se rechaza | Registro del servicio de claves | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Buscar claves y datos en claro en los registros de laboratorio | No aparecen | Registros de la aplicación | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
