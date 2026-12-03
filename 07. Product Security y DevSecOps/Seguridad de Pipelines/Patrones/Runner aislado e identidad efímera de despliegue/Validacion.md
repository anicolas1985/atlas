# Validación — Runner aislado e identidad efímera de despliegue

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Ejecutar el pipeline desde un fork de laboratorio | No recibe secretos ni identidad | Registro del runner | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Usar el token tras su vencimiento | Se rechaza | Registro del destino | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Pedir una acción fuera de lo declarado | Se rechaza | Registro del destino | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Pedir el rol desde una rama no permitida | Se rechaza | Registro del destino | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
