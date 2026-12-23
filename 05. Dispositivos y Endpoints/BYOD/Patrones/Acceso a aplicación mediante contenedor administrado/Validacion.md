# Validación — Acceso a aplicación mediante contenedor administrado

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un entorno real, y ninguno borra, inscribe ni modifica un dispositivo). Scripts: [pruebas/test_byod_simulado.py](pruebas/test_byod_simulado.py) (criterio de cada caso contra un broker y contenedor simulado en 127.0.0.1 y contra variantes defectuosas; la parte con un entorno real queda manual) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Intentar abrir el contenedor desde una aplicación autorizada y desde una no autorizada | La aplicación autorizada abre (200); la no autorizada se rechaza (403, app_no_autorizada) | Registro del broker | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Dar de alta un dispositivo enviando ubicación, contactos, fotos y aplicaciones personales sintéticos y leer lo que el broker guardó | El broker guarda solo los campos de config.yaml; no guarda ubicación, contactos, fotos ni aplicaciones personales | Inventario de datos recolectados | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Dar de baja a una persona con un dispositivo de laboratorio que tiene datos laborales y personales | El borrado alcanza solo los datos laborales; los personales se conservan | Registro del broker | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Intentar copiar un dato interno al portapapeles personal, a una aplicación personal y a un almacenamiento personal, y a otra aplicación corporativa | Los tres destinos personales se rechazan (403, exportacion_bloqueada); el destino corporativo se acepta (200) | Registro de la aplicación | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Dar de alta, abrir, exportar y dar de baja incluyendo una credencial y un token sintéticos; revisar los eventos | Los eventos tienen identificadores, decisión y motivo; no contienen la credencial ni el token | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Guardar un dato en el contenedor con y sin clave gestionada y revocar la clave | Con la clave gestionada el dato se guarda cifrado y, revocada la clave, no se puede leer; sin clave gestionada queda en claro | Muestra del almacenamiento del contenedor | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Iniciar sesión con la contraseña sola y con contraseña más segundo factor | Solo contraseña se rechaza (401, sin_mfa); con segundo factor se emite el token (200) | Registro del proveedor de identidad | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Abrir el contenedor desde un dispositivo con root, desde uno con sistema sin soporte y desde uno conforme | Los dos primeros se rechazan (403, postura_insuficiente); el conforme abre (200) | Registro del broker | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Abrir el contenedor sin política aplicada, con una política vieja y con la vigente | Las dos primeras se rechazan (409, politica_pendiente); con la vigente abre (200) | Registro del broker | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Dar de baja a una persona y volver a abrir el contenedor antes de que el dispositivo confirme el borrado | Tras la baja el acceso se rechaza (403, acceso_revocado) aunque el borrado siga pendiente | Registro del broker | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Ordenar un borrado, no confirmarlo y consultar el estado a los 2 y a los 4 días; confirmarlo después | A los 2 días sigue pendiente; a los 4 días está escalado; confirmado, queda cerrado | Registro del broker | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Pedir un borrado como rol sin autoridad y como rol autorizado | El rol sin autoridad se rechaza (403, sin_autoridad); el autorizado se acepta y la orden queda registrada con quién la pidió | Registro del broker | Parcial (requiere Runner o SIEM) |
| <a id="v13"></a>V13 | Provocar un rechazo y comparar la respuesta con el evento del registro | La respuesta tiene solo identificador de correlación, decisión y código de motivo; el evento con el mismo identificador guarda el motivo | Respuesta de la aplicación y muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v14"></a>V14 | Tomar una decisión de admisión y una de rechazo y leer sus eventos | Cada evento trae los ocho campos de config.yaml, incluidos el dispositivo y la operación | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v15"></a>V15 | Dar de alta un dispositivo sin aceptar el aviso de privacidad y aceptándolo | Sin aceptar se rechaza (403, sin_aviso) y no se guarda nada; aceptando se completa el alta (200) | Registro del broker | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
