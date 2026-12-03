# Validación — Política declarativa de admisión

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Proponer un objeto público de laboratorio | Se bloquea | Registro del punto de aplicación | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Simular que el motor no responde | Se deniega | Registro del punto de aplicación | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Proponer una regla sin pruebas | No se acepta | Registro del pipeline de políticas | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
