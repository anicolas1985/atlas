# Validación — Revisión de nuevo flujo de datos sensibles

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Proponer un cambio de laboratorio que envía datos sensibles sintéticos a un destinatario externo nuevo, y otro que no agrega datos ni límites | El primer cambio dispara la revisión y no avanza sin decisión registrada; el segundo sigue sin revisión | Registro de cambios | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Cerrar una revisión sin diagrama ni decisión | No se acepta el cierre; el registro de revisión indica qué falta (diagrama o decisión); con ambos versionados se acepta | Registro de revisión | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Saltar la revisión sin autorización | No se admite; el registro de revisión guarda el intento y la identidad; con autorización, motivo y fecha límite se admite | Registro de revisión | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Presentar una propuesta de laboratorio con un diagrama que omite al destinatario externo y otra sin diagrama | La propuesta sin diagrama no abre la revisión; la del diagrama incompleto vuelve con la omisión señalada; solo una propuesta con cada destinatario y límite avanza | Registro de revisión | Manual (guía en la colección y aquí) |
| <a id="v06"></a>V06 | Declarar como no sensible un dato sintético que el dueño clasificó como sensible y pedir la revisión | La clase queda sin confirmar y el cambio dispara la revisión con la clase del dueño; el cambio de clase queda registrado con identidad | Registro de clasificación | Manual (guía en la colección y aquí) |
| <a id="v07"></a>V07 | Con la identidad del arquitecto de laboratorio y con la de la autoridad designada, intentar aceptar el mismo riesgo residual | La aceptación del arquitecto se rechaza y el riesgo sigue abierto; la de la autoridad se registra con identidad, fecha y motivo | Registro de aceptación | Manual (guía en la colección y aquí) |
| <a id="v08"></a>V08 | Revisar un cambio de laboratorio que envía correo y documento sintéticos a un proveedor externo sin contrato de tratamiento de datos | La decisión no se registra mientras falte una respuesta para el destinatario, el propósito, la autenticación o la minimización; con las cuatro respuestas se registra | Decisión de arquitectura | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
