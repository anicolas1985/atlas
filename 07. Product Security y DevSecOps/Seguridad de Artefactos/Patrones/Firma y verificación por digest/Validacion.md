# Validación — Firma y verificación por digest

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Con una imagen de laboratorio firmada por un firmante permitido, desplegar una vez por etiqueta y otra por digest | La referencia por etiqueta se rechaza y no se crea ningún contenedor; la referencia por digest se admite; el registro de admisión guarda decisión y motivo en ambos casos | Registro de admisión | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Presentar una imagen firmada por una identidad ajena | Se rechaza aunque la firma sea criptográficamente válida; el registro de verificación nombra al firmante y el motivo | Registro de verificación | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Desplegar una imagen sin firma | Se rechaza; el registro de admisión guarda la decisión y el motivo «sin firma» | Registro de admisión | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Con la identidad de un trabajo de laboratorio que no es el build autorizado, pedir al KMS sintético que firme un digest de laboratorio | La operación se rechaza y no devuelve firma; el registro del KMS guarda la identidad del llamador y la negativa | Registro del KMS | Manual (guía en la colección y aquí) |
| <a id="v06"></a>V06 | Con una identidad administradora del KMS sintético, pedir la exportación de la clave de firma de laboratorio | La exportación se rechaza; solo está disponible la operación de firma; el intento queda en el registro del KMS | Configuración de la clave y registro del KMS | Manual (guía en la colección y aquí) |
| <a id="v07"></a>V07 | Con una sola identidad de laboratorio, proponer agregar un firmante a la lista de firmantes aceptados | El cambio queda pendiente y no entra en vigor; una imagen firmada por el firmante nuevo sigue rechazada hasta que otra persona lo apruebe | Historial de la política y registro de verificación | Manual (guía en la colección y aquí) |
| <a id="v08"></a>V08 | Con una política de laboratorio detenida y, aparte, con un firmante que no figura en ella, presentar una imagen firmada | En ambos casos la admisión rechaza y registra el motivo; no admite por omisión | Registro de admisión | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
