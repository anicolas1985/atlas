# Validación — Promoción de release por evidencia

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Con un artefacto de laboratorio evaluado, intentar desplegar una vez por etiqueta y otra por el digest evaluado | La etiqueta se rechaza y no se crea ningún despliegue; el digest evaluado se admite; el registro del desplegador guarda decisión y motivo | Registro del desplegador | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Promover sin uno de los resultados requeridos | La promoción se rechaza y el registro del motor nombra el resultado ausente; con todos los resultados del contexto de destino se promueve | Registro del motor | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Usar una excepción vencida | La excepción vencida no aplica y el resultado bloquea; el registro del motor guarda la excepción, su vencimiento y la decisión | Registro del motor | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Con la identidad del pipeline de laboratorio, intentar modificar el resultado de la evidencia de un digest y reasignarla a otro digest | Ambas operaciones se rechazan; la evidencia original queda intacta y ligada a su digest; una evidencia nueva se agrega como registro aparte; el intento queda registrado | Registro del almacén de evidencia | Manual (guía en la colección y aquí) |
| <a id="v06"></a>V06 | Con el motor de política de laboratorio detenido y, aparte, con un destino sin regla, pedir una promoción con evidencia completa | En ambos casos la promoción se bloquea y el registro guarda el motivo; no hay vía implícita | Registro del motor | Manual (guía en la colección y aquí) |
| <a id="v07"></a>V07 | Con la identidad del autor de una release de laboratorio de riesgo alto, intentar aprobar su propia promoción | La autoaprobación se rechaza y la promoción queda pendiente; la aprobación de un rol distinto la desbloquea; el registro guarda ambas decisiones | Registro de aprobaciones | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
