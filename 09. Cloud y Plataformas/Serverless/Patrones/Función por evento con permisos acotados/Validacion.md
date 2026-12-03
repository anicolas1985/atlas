# Validación — Función por evento con permisos acotados

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Enviar dos veces el mismo evento | El segundo no repite el efecto | Registro de la función | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Enviar más eventos que la concurrencia máxima | Se limitan o se encolan | Registro de la plataforma | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Intentar con la función un recurso no asignado | Se rechaza | Registro del destino | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Publicar un evento desde un origen no permitido | Se rechaza | Registro del disparador | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
