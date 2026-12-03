# Validación — Detección de fallos repetidos con contexto

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Generar 5 fallos sintéticos en 5 minutos | La regla dispara | Registro del SIEM | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Generar 4 fallos sintéticos | La regla no dispara | Registro del SIEM | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Modificar la regla de laboratorio | Queda una nueva versión | Registro de cambios | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
