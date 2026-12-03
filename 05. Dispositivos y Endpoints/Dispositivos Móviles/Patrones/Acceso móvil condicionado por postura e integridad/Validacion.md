# Validación — Acceso móvil condicionado por postura e integridad

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Reportar una versión sin soporte desde un dispositivo de laboratorio | Se niega o limita | Registro del servicio | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Reportar un dispositivo con root | Se niega el acceso sensible | Registro del servicio | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Presentar una postura vencida | Se trata como desconocida | Registro del servicio | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Pedir un objeto ajeno con postura buena | Se rechaza | Registro del backend | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
