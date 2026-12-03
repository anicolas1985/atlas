# Validación — Intervención proporcional con revisión humana

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Generar una señal de laboratorio sin revisión humana | No produce acción | Registro del expediente | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Intentar leer un expediente de laboratorio sin el rol | Se rechaza | Registro de acceso | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Revisar un expediente de laboratorio tras su retención | Se elimina | Registro del analista | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
