# Validación — Pull request protegido y revisión independiente

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Intentar subir directo a la rama protegida | Se rechaza | Registro del servicio Git | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Aprobar el propio pull request | No cuenta | Registro del servicio Git | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Modificar el código tras la aprobación | La aprobación se descarta | Registro del servicio Git | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Fusionar sin una verificación requerida | Se bloquea | Registro del servicio Git | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
