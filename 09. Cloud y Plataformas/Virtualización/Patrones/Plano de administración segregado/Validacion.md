# Validación — Plano de administración segregado

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un entorno real). Scripts: [pruebas/test_administracion_simulada.py](pruebas/test_administracion_simulada.py) (criterio de cada caso contra una consola de gestión simulada en 127.0.0.1 y contra variantes defectuosas; la parte con un entorno real queda manual) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Intentar abrir la consola desde un equipo de la red general que usa una dirección de origen permitida, y desde la red de gestión con esa misma dirección | El intento desde la red general se rechaza aunque la dirección figure en la lista; el de la red de gestión se admite | Registro del firewall | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Con un rol limitado intentar una operación no asignada (eliminar una VM) y una asignada (encender); con el rol de planificación intentar apagar una VM | La operación no asignada se rechaza; la asignada se admite; el rol de planificación lista las VM pero no las apaga | Registro de la consola | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Desde una VM de laboratorio intentar la conexión al plano de gestión y una conexión que no es de gestión | La conexión al plano de gestión se rechaza; la otra no se ve afectada | Registro del hipervisor | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Intentar un cambio sensible (eliminar una VM) sin segunda aprobación y con la aprobación de otra persona | Sin aprobación no se ejecuta; con aprobación de otra persona se ejecuta | Registro de la consola | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Autenticar con una credencial y un token sintéticos en la petición y revisar los eventos resultantes | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Abrir la consola desde un puesto de la red de gestión que no es el host de salto y desde el host de salto | El puesto distinto se rechaza; el host de salto se admite | Registro del firewall | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Abrir una sesión de administración por un canal sin cifrar y por uno cifrado | El canal sin cifrar se rechaza; el cifrado se admite | Registro del host de salto | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Autenticar con la contraseña sola y con contraseña y segundo factor | Sin segundo factor se rechaza; con segundo factor se admite | Registro del servicio de MFA | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Autenticar con un segundo factor reciente y con uno anterior al plazo | El reciente se admite; el que supera el plazo se rechaza | Registro del servicio de MFA | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Simular que el servicio de MFA no responde y que el firewall no puede cargar su política | Ambos intentos se rechazan; con los servicios disponibles se admite | Registro del firewall y del servicio de MFA | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Con un rol de administrador del grupo de producción operar una VM del grupo y una VM del grupo marcada como sensible | La VM sensible se rechaza por la denegación explícita; la otra se admite | Registro de la consola | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Pedir un cambio sensible y aprobarlo con la misma cuenta, y con otra cuenta | La autoaprobación se rechaza; la aprobación de otra persona se admite | Registro de la consola | Parcial (requiere Runner o SIEM) |
| <a id="v13"></a>V13 | Operar un hipervisor de laboratorio con una cuenta local, sin pasar por la consola, y por la consola | La operación directa se rechaza; la de la consola se admite | Registro del hipervisor | Parcial (requiere Runner o SIEM) |
| <a id="v14"></a>V14 | Intentar desde una VM de laboratorio el portapapeles compartido y el intercambio de archivos con el anfitrión, y una operación normal | Los dos servicios de intercambio se rechazan; la operación normal no se ve afectada | Registro del hipervisor | Parcial (requiere Runner o SIEM) |
| <a id="v15"></a>V15 | Ejecutar una operación aprobada y una rechazada y revisar sus eventos | Cada evento lleva identificador de correlación, hora, sujeto, decisión, motivo, versión de política, operación, objeto y aprobador (si lo hay) | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v16"></a>V16 | Autenticar con una cuenta compartida y con una cuenta nominal y revisar el sujeto del evento | La cuenta compartida se rechaza; la nominal se admite y queda en el evento | Registro del host de salto | Parcial (requiere Runner o SIEM) |
| <a id="v17"></a>V17 | Provocar un rechazo y comparar la respuesta con el registro | La respuesta lleva solo correlation_id, decisión y reason_code; el motivo detallado está en el registro bajo el mismo correlation_id | Respuesta y registro | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
