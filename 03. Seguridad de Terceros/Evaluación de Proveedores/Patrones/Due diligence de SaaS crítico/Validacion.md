# Validación — Due diligence de SaaS crítico

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Evaluar un proveedor crítico de laboratorio con el nivel básico | Se rechaza | Registro del evaluador | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Presentar evidencia de laboratorio vencida | Se rechaza | Registro del evaluador | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Adjudicar con una condición pendiente | Se bloquea | Registro de contratación | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
