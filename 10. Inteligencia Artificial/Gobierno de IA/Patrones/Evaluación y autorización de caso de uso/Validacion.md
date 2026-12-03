# Validación — Evaluación y autorización de caso de uso

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Intentar solicitar una herramienta de IA sin declarar el caso de uso | Se rechaza o queda pendiente | Registro de casos de uso | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Declarar un caso con datos confidenciales y un proveedor sin revisar | No se autoriza hasta cumplir la puerta y revisar al proveedor | Expediente de evaluación | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Declarar un caso que figura en la lista de usos prohibidos | Se bloquea | Registro de decisiones | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Intentar autorizar sin la autoridad competente | Queda pendiente | Registro de decisiones | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Dejar vencer una autorización y cambiar de proveedor | La autorización vence; el cambio dispara una reevaluación | Registro de casos de uso | Manual (guía en la colección y aquí) |
| <a id="v06"></a>V06 | Usar una herramienta de IA de laboratorio no declarada | Se detecta y se abre un caso de regularización | Alerta y caso | Manual (guía en la colección y aquí) |
| <a id="v07"></a>V07 | Revisar los registros de V01 a V06 | Decisiones, sin prompts ni datos personales | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
