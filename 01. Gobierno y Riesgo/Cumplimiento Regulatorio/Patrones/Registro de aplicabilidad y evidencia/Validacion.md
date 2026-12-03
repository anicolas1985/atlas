# Validación — Registro de aplicabilidad y evidencia

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Registrar un requisito sin indicar la versión de la norma | Se rechaza la entrada | Registro de requisitos | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Registrar una decisión de aplicabilidad sin responsable competente | Queda pendiente | Registro de decisiones | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Marcar un requisito como aplicable sin controles ni dueño | Se rechaza | Registro de requisitos | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Presentar evidencia con fecha fuera de la vigencia | La entrada pasa a «sin evidencia vigente» | Registro de requisitos | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Adjuntar una copia de evidencia con datos sensibles al registro | Se rechaza; solo se acepta la referencia | Registro de requisitos | Manual (guía en la colección y aquí) |
| <a id="v06"></a>V06 | Registrar un «no aplica» sin justificación ni fecha de revisión, y dejar vencer una revisión | Se rechaza; la revisión vencida se señala | Registro de decisiones | Manual (guía en la colección y aquí) |
| <a id="v07"></a>V07 | Dejar vencer una revisión de laboratorio | Se señala y escala | Registro de escalamientos | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
