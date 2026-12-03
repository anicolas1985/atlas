# Validación — DLP por clasificación en canal de salida

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Enviar un archivo restringido de laboratorio a un destino prohibido | Se bloquea | Registro del control | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Usar una excepción sin autorización del dueño | No aplica | Registro del control | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Revisar la evidencia de un bloqueo | No guarda el contenido completo | Registro del control | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
