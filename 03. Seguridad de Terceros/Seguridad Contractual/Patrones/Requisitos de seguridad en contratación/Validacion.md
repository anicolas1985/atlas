# Validación — Requisitos de seguridad en contratación

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Revisar un contrato de laboratorio sin plazo de notificación | Se señala | Registro de la revisión | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Revisar un contrato de laboratorio sin derechos de auditoría | Se señala | Registro de la revisión | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Revisar un contrato crítico de laboratorio sin plan de salida | Se bloquea | Registro de la revisión | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
