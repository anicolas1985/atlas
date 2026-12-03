# Validación — Aprovisionamiento y baja SCIM

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Enviar dos veces el mismo evento de baja | El segundo no tiene efecto | Registro del orquestador | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Crear en laboratorio una cuenta sin persona activa | La reconciliación la detecta | Registro de la reconciliación | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Mantener una sesión abierta y dar de baja a la persona | La sesión se cierra | Registro de la aplicación | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Simular un error 500 en la baja | No se da por completada; se reintenta y alerta | Registro del orquestador | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
