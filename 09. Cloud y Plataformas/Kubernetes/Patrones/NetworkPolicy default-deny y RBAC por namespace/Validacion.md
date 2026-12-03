# Validación — NetworkPolicy default-deny y RBAC por namespace

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Un pod de otro namespace intenta conectar a un pod protegido | La conexión se descarta | Registro de flujos del CNI | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Un pod intenta conectar a un destino externo no permitido | La conexión se descarta; DNS sigue funcionando | Registro de flujos del CNI | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Revisar las políticas buscando reglas sin origen ni puerto concretos | Todas las reglas tienen nombre, origen y puerto | Listado de políticas | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Listar los enlaces de rol que otorgan cluster-admin a cuentas de carga | Ninguno | Listado de enlaces de rol | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Buscar roles con «*» en verbos o recursos | Ninguno sin excepción documentada | Listado de roles | Manual (guía en la colección y aquí) |
| <a id="v06"></a>V06 | Comprobar si un pod que no usa la API tiene el token montado | No montado | Descripción del pod | Manual (guía en la colección y aquí) |
| <a id="v07"></a>V07 | Aplicar una política de denegación y comprobar que se aplica | La conexión bloqueada deja de funcionar | Prueba de conexión antes y después | Manual (guía en la colección y aquí) |
| <a id="v08"></a>V08 | Revisar los eventos de auditoría de la API tras V04 a V06 | Con usuario, verbo y recurso, sin valores de secretos ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
| <a id="v09"></a>V09 | Comprobar que existe una revisión periódica de enlaces con evidencia | Hay una revisión vigente dentro del plazo | Registro de la revisión | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
