# Validación — Revisión de diseño mediante ADR

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Intentar reescribir un ADR aprobado de laboratorio | Se exige un ADR nuevo que lo reemplace | Historial del repositorio | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Agregar un flujo externo de laboratorio sin revisión | Se bloquea el merge | Registro del pull request | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Aprobar un ADR de laboratorio por su propio autor | Se rechaza | Registro del repositorio | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
