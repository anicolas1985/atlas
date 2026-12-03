# Validación — Autorización por objeto y tenant

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Usuario del tenant A pide un objeto del tenant B | Se rechaza | Registro del backend | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Enviar un tenant distinto en el cuerpo de la petición | Se ignora o rechaza | Registro del backend | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Intentar una consulta de laboratorio sin filtro de tenant | Se rechaza o no devuelve filas ajenas | Registro del repositorio | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revocar un permiso y repetir la petición | Se deniega de inmediato | Registro del backend | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
