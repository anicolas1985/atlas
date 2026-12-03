# Validación — Responsabilidad compartida en almacenamiento

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Intentar leer un objeto sin identidad y crear una política pública | Lectura rechazada; la política pública se bloquea | Respuesta y registro de acceso | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Con una identidad de solo lectura, intentar escribir y listar otros contenedores | Denegado | Registro de acceso | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Intentar acceder sin cifrado | Rechazado | Registro de acceso | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Comprobar que los objetos están cifrados y que la clave rota | Cifrado activo; rotación dentro del plazo | Configuración del servicio y de la clave | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Borrar un objeto de laboratorio y recuperarlo | Se recupera la versión anterior | Historial de versiones | Manual (guía en la colección y aquí) |
| <a id="v06"></a>V06 | Intentar purgar versiones sin aprobación | Se rechaza o queda pendiente | Registro de aprobaciones | Manual (guía en la colección y aquí) |
| <a id="v07"></a>V07 | Revisar el registro de acceso a datos tras V01 a V06 | Eventos con principal y operación, sin contenido ni claves | Muestra de eventos | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
