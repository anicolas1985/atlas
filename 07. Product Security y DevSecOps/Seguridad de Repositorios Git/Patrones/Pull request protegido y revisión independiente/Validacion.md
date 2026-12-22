# Validación — Pull request protegido y revisión independiente

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Con una cuenta de escritura y con una cuenta de administrador de laboratorio, intentar subir directo a la rama protegida | Ambos intentos se rechazan y no se crea ningún commit en la rama; el registro del servicio Git guarda cuenta, rama y motivo | Registro del servicio Git | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Con la cuenta del autor, aprobar el propio pull request de laboratorio y luego pedir la aprobación de otra persona con permiso sobre el código | La autoaprobación no cuenta y la fusión sigue bloqueada; la aprobación de otra persona la desbloquea; el registro guarda ambas decisiones | Registro del servicio Git | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Aprobar un pull request de laboratorio, agregar un commit que cambia el código aprobado y repetir con un pull request sin cambios nuevos | La aprobación se descarta tras el commit nuevo y la fusión se bloquea hasta una nueva aprobación; sin commits nuevos la aprobación sigue vigente | Registro del servicio Git | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Intentar fusionar un pull request de laboratorio sin una verificación requerida, con una fallida y con todas las requeridas en verde | Sin la verificación y con la fallida la fusión se bloquea y el registro nombra la verificación; con todas en verde se permite | Registro del servicio Git | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
| <a id="v06"></a>V06 | Con un pull request de laboratorio con verificaciones en verde, agregar un commit nuevo e intentar fusionar con los resultados del commit anterior; luego intentar publicar el estado con una identidad que no es el verificador requerido | Con el commit nuevo los resultados anteriores no cuentan y la fusión se bloquea hasta que el verificador requerido publique el resultado del commit nuevo; un estado publicado por otra identidad no cuenta; el registro nombra el motivo | Registro del servicio Git | Manual (guía en la colección y aquí) |
| <a id="v07"></a>V07 | En un pull request de laboratorio que modifica una ruta con dueño, aprobar solo con una persona con permiso de escritura que no es dueña y luego con un dueño distinto del autor | La aprobación de quien no es dueño no desbloquea la fusión; la de un dueño distinto del autor la desbloquea; si el autor es el único dueño, la fusión sigue bloqueada; el registro guarda las decisiones | Registro del servicio Git | Manual (guía en la colección y aquí) |
| <a id="v08"></a>V08 | En un pull request de laboratorio, modificar el archivo de dueños para quitar a los dueños de una ruta y cambiar en el mismo pull request esa ruta | La aprobación se exige a un dueño actual y no a los dueños que el cambio deja; sin esa aprobación la fusión se bloquea; el registro guarda las decisiones | Registro del servicio Git | Manual (guía en la colección y aquí) |
| <a id="v09"></a>V09 | Ejecutar en laboratorio una evasión de emergencia de la regla de la rama y revisar el registro, el aviso y la revisión posterior | La evasión queda en el registro con quién, commit y motivo; se emite el aviso inmediato; sin revisión posterior, la evasión queda marcada como pendiente; no existe vía de evasión sin registro | Registro del servicio Git y aviso | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
