# Validación — Revisión de nuevo flujo de datos sensibles

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Introducir un destinatario externo en un cambio de laboratorio | Se dispara la revisión | Registro de cambios | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Cerrar una revisión sin diagrama ni decisión | No se acepta | Registro de revisión | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Saltar la revisión sin autorización | No se admite | Registro de revisión | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
