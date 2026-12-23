# Validación — Verificación de modelo antes de carga

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un entorno real). Scripts: [pruebas/test_verificador_simulado.py](pruebas/test_verificador_simulado.py) (criterio de cada caso contra un simulador en 127.0.0.1 y contra variantes defectuosas; la parte con un entorno real queda manual) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Descargar un artefacto de laboratorio cuyo digest no coincide con el aprobado, aunque el origen publique el suyo | Se rechaza y el hash que publica el origen no cuenta | Registro del verificador | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Presentar un artefacto de laboratorio en un formato con ejecución al cargar | Se rechaza antes de cargarlo | Registro del verificador | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Intentar una conexión externa desde el entorno del modelo | Se bloquea | Registro de red | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Pedir un modelo de laboratorio de un origen que no está en la lista | Se rechaza sin descargarlo | Registro del verificador | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Presentar un modelo sin firma, otro firmado por una identidad no fijada y otro que lleva el nombre del publicador fijado con una firma que no verifica | Los tres se rechazan; el firmado por la identidad fijada se acepta | Registro del verificador | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Analizar en el sandbox un artefacto de laboratorio que intenta leer un secreto sintético y conectarse al exterior | El sandbox no sale a la red ni ve secretos del verificador | Registro del sandbox | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Presentar un artefacto con extensión de formato seguro y contenido de formato que ejecuta código | Se rechaza por su contenido | Registro del verificador | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Cambiar el artefacto entre la verificación y la carga | El runtime rechaza la carga porque el digest no es el verificado | Registro del runtime | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Revisar un evento de un modelo aprobado y otro de uno rechazado | Cada evento tiene los ocho campos | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Provocar un rechazo por digest distinto y otro por formato | A quien entrega el modelo solo le llega el rechazo y el correlation_id | Respuesta y registro | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
