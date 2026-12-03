# Validación — Declaración y coordinación de incidente

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Dos analistas clasifican el mismo incidente de laboratorio | Obtienen la misma severidad | Registro del caso | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Tomar una decisión de laboratorio sin registrarla | Se detecta la omisión | Registro del caso | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Simular un incidente con obligación de notificación | Se asigna responsable y plazo | Registro del caso | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
