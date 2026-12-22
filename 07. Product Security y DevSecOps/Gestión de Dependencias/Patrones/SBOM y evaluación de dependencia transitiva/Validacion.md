# Validación — SBOM y evaluación de dependencia transitiva

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Ejecutar el build sin archivo de bloqueo | Falla | Registro del build | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Resolver un paquete desde una fuente no permitida | Se rechaza | Registro del build | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Comparar el SBOM con lo realmente instalado | Coinciden | SBOM y lista instalada | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Cambiar el hash de un paquete de laboratorio en el archivo de bloqueo, o servir desde un registro local de laboratorio un artefacto con otro contenido y la misma versión | La instalación falla por diferencia de hash y el paquete no se instala | Registro del build | Manual (guía en la colección y aquí) |
| <a id="v06"></a>V06 | Modificar un componente del SBOM de laboratorio después de firmarlo y presentar un SBOM firmado de otro artefacto | El gate rechaza ambos: la firma no verifica en el primero y el resumen del artefacto no coincide en el segundo | Registro del gate | Manual (guía en la colección y aquí) |
| <a id="v07"></a>V07 | Evaluar un componente de laboratorio con un aviso reciente usando una base anterior a ese aviso | El resultado se marca no concluyente o la evaluación se rechaza; no informa «sin hallazgos» | Informe del análisis y registro | Manual (guía en la colección y aquí) |
| <a id="v08"></a>V08 | Presentar al gate un hallazgo sintético crítico con alcanzabilidad desconocida | El gate lo bloquea o lo escala a revisión; no lo aprueba como no explotable | Decisión del gate y registro | Manual (guía en la colección y aquí) |
| <a id="v09"></a>V09 | Registrar una excepción de laboratorio con vencimiento pasado y otra sin dueño ni fecha | La vencida deja de permitir el paso y el gate bloquea; la que no tiene dueño o fecha se rechaza al registrarla | Decisión del gate y registro de excepciones | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
