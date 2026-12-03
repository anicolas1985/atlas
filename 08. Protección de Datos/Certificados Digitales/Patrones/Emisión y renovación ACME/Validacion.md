# Validación — Emisión y renovación ACME

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Pedir un certificado sin cumplir el desafío | La CA lo rechaza | Registro de la CA | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Simular una renovación fallida | Se alerta antes del vencimiento | Registro del cliente | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Buscar la clave privada fuera del endpoint | No existe | Inspección del entorno | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
