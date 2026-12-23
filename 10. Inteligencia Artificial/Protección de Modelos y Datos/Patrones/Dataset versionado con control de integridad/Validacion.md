# Validación — Dataset versionado con control de integridad

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un entorno real). Scripts: [pruebas/test_dataset_simulado.py](pruebas/test_dataset_simulado.py) (criterio de cada caso contra un simulador en 127.0.0.1 y contra variantes defectuosas; la parte con un entorno real queda manual) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Leer un dataset de laboratorio sin estar en la lista | Se rechaza y el rechazo queda registrado | Registro del pipeline | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Alterar un dataset de laboratorio después de aprobarlo y lanzar el entrenamiento | La verificación de integridad falla y no entrena | Registro del pipeline | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Revisar datasets de laboratorio, uno con el propósito cumplido y otro con el propósito vigente | Se programa el retiro del dataset vencido y no el del vigente | Registro del pipeline | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Publicar de nuevo el mismo identificador de versión con otro contenido | Se rechaza; el cambio exige una versión nueva | Registro del pipeline | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Entregar un manifiesto cuyo digest no corresponde al contenido | Se rechaza y no se registra la versión | Registro del pipeline | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Aplicar una transformación que no registra su linaje | La versión se detiene hasta que el linaje esté completo | Registro del pipeline | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Entregar un dataset sintético con una distribución alterada y valores atípicos | La versión se detiene antes de aprobarse | Registro del pipeline | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Lanzar un entrenamiento de laboratorio y revisar su evento | El evento lleva la referencia del dataset, su digest y la ejecución | Registro del pipeline | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Entregar un manifiesto sin clasificación | Se rechaza hasta que traiga clasificación | Registro del pipeline | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Revisar un evento de una versión aprobada y otro de una rechazada | Cada evento tiene los ocho campos | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Provocar un rechazo por digest distinto y otro por falta de permiso | A quien pide solo le llega el rechazo y el correlation_id | Respuesta y registro | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
