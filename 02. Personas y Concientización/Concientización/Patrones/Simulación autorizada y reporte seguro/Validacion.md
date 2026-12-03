# Validación — Simulación autorizada y reporte seguro

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Incluir a un usuario fuera de la cohorte | Se rechaza | Registro de la plataforma | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Enviar contraseñas de laboratorio al formulario del ejercicio | No se almacenan | Registro de la plataforma | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Revisar los datos individuales tras vencer su retención | Se eliminan | Registro del gestor | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
