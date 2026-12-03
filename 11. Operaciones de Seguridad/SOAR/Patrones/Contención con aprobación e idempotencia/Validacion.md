# Validación — Contención con aprobación e idempotencia

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Enviar dos veces el mismo webhook de laboratorio | La segunda no ejecuta | Registro del orquestador | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Pedir una acción de alto impacto sin aprobación | Se rechaza | Registro del orquestador | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Simular que el EDR no responde | Se reintenta con límite y se alerta | Registro del orquestador | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
