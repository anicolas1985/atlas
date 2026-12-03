# Validación — Guardrail organizacional de creación de recursos

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Intentar en una cuenta de laboratorio una acción que la política deniega | Falla aunque IAM la permita | Registro de auditoría | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Crear un recurso en una región prohibida | Se rechaza | Registro de auditoría | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Revisar el uso de la cuenta de administración | Uso mínimo y protegido | Registro de acceso | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
