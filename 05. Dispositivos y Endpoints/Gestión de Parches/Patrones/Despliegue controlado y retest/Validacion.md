# Validación — Despliegue controlado y retest

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Aplicar un parche defectuoso en el anillo de prueba | No avanza | Registro del orquestador | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Revertir un parche en laboratorio | El sistema vuelve a su estado previo | Registro del orquestador | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Dejar vencer el plazo de un parche crítico de laboratorio | Se escala | Registro del orquestador | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Simular una instalación que no se completa | No se cierra | Registro del verificador | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
