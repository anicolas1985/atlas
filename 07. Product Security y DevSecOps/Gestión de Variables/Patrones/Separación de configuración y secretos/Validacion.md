# Validación — Separación de configuración y secretos

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Subir una variable de laboratorio con forma de secreto | El pipeline falla | Registro del pipeline | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Cargar una variable sin ámbito | Se rechaza | Registro del pipeline | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Arrancar la aplicación con una variable de laboratorio sensible | El valor no aparece en el registro | Registro de la aplicación | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar la configuración inyectada y el entorno de ejecución del workload | Solo hay referencias; ningún valor de secreto viaja con la configuración | Configuración inyectada | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
| <a id="v06"></a>V06 | Subir al repositorio de laboratorio un valor sintético de cada tipo (clave privada, clave de API, contraseña, cadena de conexión, token) y un cambio que intenta omitir el escaneo | El escaneo falla en cada tipo y un cambio sin escaneo no se puede integrar | Registro del pipeline y de la protección de rama | Manual (guía en la colección y aquí) |
| <a id="v07"></a>V07 | Con la identidad del pipeline de laboratorio, resolver la referencia de un secreto sintético y pedir su valor | La referencia se resuelve y el valor se rechaza; el valor no aparece en el registro del pipeline | Registro del gestor y del pipeline | Manual (guía en la colección y aquí) |
| <a id="v08"></a>V08 | Pedir un secreto sintético sin identidad y con la identidad de otro workload de laboratorio | Ambas peticiones se rechazan; solo el workload dueño lo lee | Registro del gestor | Manual (guía en la colección y aquí) |
| <a id="v09"></a>V09 | Impedir en el laboratorio el acceso al gestor de secretos y arrancar la aplicación | La aplicación no arranca, no usa un valor por defecto y el error no incluye valores | Registro de la aplicación | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
