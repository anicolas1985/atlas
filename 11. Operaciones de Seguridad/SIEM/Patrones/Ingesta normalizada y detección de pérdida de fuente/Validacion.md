# Validación — Ingesta normalizada y detección de pérdida de fuente

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Detener el envío de una fuente de laboratorio | Se alerta su ausencia | Registro del SIEM | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Recuperar el evento original de un evento normalizado | Está disponible | Registro del colector | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Enviar un evento de laboratorio con un token | No se almacena | Registro del colector | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
