# Validación — Plano de administración segregado

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Intentar la consola desde la red general | Se rechaza | Registro del firewall | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Intentar con un rol limitado una operación no asignada | Se rechaza | Registro de la consola | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Intentar desde una VM de laboratorio la conexión al plano de gestión | Se rechaza | Registro del hipervisor | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Intentar un cambio sensible sin segunda aprobación | No se ejecuta | Registro de la consola | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
