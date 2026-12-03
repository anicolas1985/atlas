# Validación — Evaluación de política con excepciones acotadas

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Evaluar sin versión de política | Se rechaza | Registro del motor | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Aplicar una excepción vencida a un hallazgo bloqueante | El hallazgo bloquea | Registro del motor | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Retirar el resultado de una herramienta requerida | El gate deniega | Registro del motor | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
