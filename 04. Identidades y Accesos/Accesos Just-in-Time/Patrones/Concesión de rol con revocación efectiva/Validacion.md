# Validación — Concesión de rol con revocación efectiva

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Pedir un rol con 15 minutos de duración | Pasado el tiempo, el rol deja de existir | Registro del motor | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Pedir un rol sin tarea ni aprobación | Se rechaza | Registro del motor | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Dejar una sesión abierta hasta el vencimiento | La sesión se cierra y el rol se retira | Registro del destino | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Simular que la aprobación no está disponible | No se concede | Registro del motor | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
