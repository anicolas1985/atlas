# Validación — Dataset versionado con control de integridad

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Leer un dataset de laboratorio sin estar en la lista | Se rechaza | Registro del pipeline | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Alterar un dataset de laboratorio después de aprobarlo | La verificación de integridad falla | Registro del pipeline | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Revisar datasets de laboratorio con propósito cumplido | Se programa su retiro | Registro del pipeline | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
