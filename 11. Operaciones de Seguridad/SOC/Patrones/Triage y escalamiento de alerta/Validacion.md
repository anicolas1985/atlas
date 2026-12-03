# Validación — Triage y escalamiento de alerta

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Inyectar una alerta de laboratorio y comprobar que queda con dueño | Entra a la cola con responsable | Cola de triage | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Alerta sobre un activo crítico y un usuario administrador | Se enriquece y recibe prioridad alta | Alerta enriquecida | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Comprobar que cada nivel recibe su plazo | Cada alerta lleva el plazo de su prioridad | Cola de triage | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Dejar vencer el plazo de una alerta P1 de laboratorio | Escala a la persona siguiente | Registro de escalamiento | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Escalar una alerta fuera de horario | Se notifica a la persona de guardia | Registro de guardia | Manual (guía en la colección y aquí) |
| <a id="v06"></a>V06 | Intentar cerrar un caso sin motivo | Se rechaza el cierre | Registro de casos | Manual (guía en la colección y aquí) |
| <a id="v07"></a>V07 | Revisar los registros de V01 a V06 | Referencias a la evidencia, sin credenciales ni datos completos | Muestra del registro | Manual (guía en la colección y aquí) |
| <a id="v08"></a>V08 | Generar una alerta P1 de laboratorio | La dirección es notificada por el canal acordado | Registro de notificaciones | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
