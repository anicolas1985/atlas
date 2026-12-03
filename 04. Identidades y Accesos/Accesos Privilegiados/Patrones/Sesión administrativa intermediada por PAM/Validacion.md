# Validación — Sesión administrativa intermediada por PAM

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Intentar abrir una sesión sin segundo factor | Se rechaza | Registro del broker | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Pedir una sesión sin aprobación o fuera de ventana | Se rechaza | Registro del broker | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Intentar conectar directo al sistema de laboratorio | La conexión se rechaza | Registro del sistema y de red | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Ejecutar comandos en una sesión de laboratorio | La sesión queda registrada y atribuida | Registro de la sesión | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Usar la vía de emergencia en laboratorio | Se concede, alerta y queda para revisión | Alerta y registro | Manual (guía en la colección y aquí) |
| <a id="v06"></a>V06 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
