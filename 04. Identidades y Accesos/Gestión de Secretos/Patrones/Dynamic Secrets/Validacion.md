# Validación — Dynamic Secrets

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Presentar un token de laboratorio con otra audiencia | Se rechaza | Registro del gestor | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Usar la credencial de laboratorio para una operación no autorizada | Se rechaza | Registro de la base | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Usar la credencial de laboratorio tras vencer su lease | Se rechaza | Registro de la base | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Mantener abierta una sesión de laboratorio tras revocar | La sesión se cierra | Registro de la base | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
