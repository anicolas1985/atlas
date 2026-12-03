# Validación — Resolver administrado y validación DNSSEC

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Intentar consultar un resolver externo desde un cliente de laboratorio | Se bloquea | Registro del firewall | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Consultar una zona de laboratorio con firma inválida | No se acepta | Registro del resolver | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Provocar una respuesta inválida | El cliente recibe SERVFAIL | Respuesta del resolver | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Generar consultas con nombres largos y codificados | Se detecta | Registro del resolver | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
