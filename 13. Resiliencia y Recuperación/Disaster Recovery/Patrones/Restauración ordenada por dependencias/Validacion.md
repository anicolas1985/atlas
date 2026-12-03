# Validación — Restauración ordenada por dependencias

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Ejercicio de laboratorio: intentar restaurar la aplicación antes que la identidad | El orquestador rechaza el orden y restaura identidad, red, datos y aplicación en secuencia | Registro del orquestador | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Alterar un byte de una copia de laboratorio | La verificación de integridad falla y se usa la copia anterior verificada | Registro del orquestador | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Restaurar la base pero dejar sin funcionar el servicio de identidad | El servicio no se declara recuperado | Resultado de salud y registro | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Intentar desde el entorno alterno usar una credencial o ruta de producción | Se rechaza | Registro de red y de acceso | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Ejercicio completo de laboratorio con cronómetro | Quedan tiempos por capa y el total contra el objetivo | Registro protegido | Manual (guía en la colección y aquí) |
| <a id="v06"></a>V06 | Revisar los registros de V01 a V05 | Identificadores, decisión y tiempos; sin contenido de copias ni credenciales | Muestra del registro | Manual (guía en la colección y aquí) |
| <a id="v07"></a>V07 | Intentar volver a producción sin aprobación ni verificación | Se rechaza; con aprobación y sin divergencia, se permite | Registro del orquestador | Manual (guía en la colección y aquí) |
| <a id="v08"></a>V08 | Revisar el registro de ejercicios del último año | Hay al menos un ejercicio completo en el año y uno parcial en el trimestre | Registro de ejercicios | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
