# Validación — DFD y amenazas por límite de confianza

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Añadir un flujo sin método aplicado | La revisión lo detecta | Registro de la revisión | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Retirar un control de laboratorio sin actualizar el modelo | Se detecta la amenaza descubierta | Registro de la revisión | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Registrar una amenaza sin prueba | Aparece como brecha | Registro de mitigaciones | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | En el sistema sintético de laboratorio, agregar un flujo que cruza un límite de confianza sin actualizar el DFD | La revisión detecta la diferencia entre el sistema y el DFD, y el flujo no cuenta como analizado hasta que figura en el DFD con su límite | Registro de la revisión y versión del DFD | Manual (guía en la colección y aquí) |
| <a id="v06"></a>V06 | Registrar una mitigación de laboratorio sin dueño y otra sin plazo | Ninguna se cuenta como vigente y ambas aparecen como brecha | Registro de mitigaciones y backlog | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
