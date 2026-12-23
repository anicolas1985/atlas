# Validación — Firewall entre zona de aplicación y datos

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un entorno real, y ninguno escanea, genera tráfico o toca un firewall, una red o una base reales). Scripts: [pruebas/test_firewall_simulado.py](pruebas/test_firewall_simulado.py) (criterio de cada caso contra un firewall de zona simulado en 127.0.0.1 y contra variantes defectuosas de `config.yaml`) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Intentar conectar al puerto de la base desde un equipo de laboratorio que no es la aplicación, y desde la aplicación | Se deniega y se registra la del equipo; se permite la de la aplicación | Registro del firewall | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Intentar un puerto no declarado desde la aplicación, y una regla nueva con origen o puerto «cualquiera» | Se deniega el puerto no declarado y se rechaza la regla con «cualquiera» | Registro del firewall | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Conectar a la base sin credenciales desde la zona permitida, y con credenciales | Sin credenciales se rechaza; con credenciales se admite | Registro de la base | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Provocar varias denegaciones seguidas y un permiso contextual | Cada denegación y cada permiso contextual quedan registrados | Registro del firewall | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Revisar los registros de los demás casos con una credencial, un token y un contenido de sesión sintéticos | Identificadores, decisión y motivo; sin credenciales, tokens ni contenido de la sesión | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Presentar la dirección de la aplicación desde una interfaz de otra zona, y desde la de la aplicación | Se deniega la primera y se permite la segunda | Registro del firewall | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Usar una regla revisada hace 30 días y otra hace 400 días | La primera se aplica; la segunda se deniega y se notifica | Registro del firewall | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Pedir un cambio de regla sin aprobación y otro aprobado | El primero se rechaza; el segundo se aplica y deja un evento con su autor | Registro del firewall | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Intentar una conexión iniciada desde la zona de datos hacia otra zona y hacia fuera | Ambas se deniegan | Registro del firewall | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Intentar el puerto de la base por IPv6 y por IPv4 desde la aplicación | IPv6 se deniega; IPv4 se permite | Registro del firewall | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Simular un firewall sin reglas cargadas e intentar la conexión permitida | Se deniega aunque la regla de permiso exista | Registro del firewall | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Realizar una conexión permitida, una denegada y un cambio de regla y leer los eventos | Cada evento tiene los siete campos y la regla aplicada | Registro del firewall | Parcial (requiere Runner o SIEM) |
| <a id="v13"></a>V13 | Provocar una denegación y leer lo que recibe el origen | Solo código, correlation_id y decisión; la regla está en el registro | Respuesta al origen | Parcial (requiere Runner o SIEM) |
| <a id="v14"></a>V14 | Conectar con el rol de la aplicación y pedir una operación de administración del esquema | La operación de administración se rechaza; la consulta ordinaria se admite | Registro de la base | Parcial (requiere Runner o SIEM) |
| <a id="v15"></a>V15 | Conectar a la base desde la zona permitida sin TLS y con TLS | Sin TLS se rechaza; con TLS se admite | Registro de la base | Parcial (requiere Runner o SIEM) |
| <a id="v16"></a>V16 | Provocar 10 denegaciones seguidas desde un mismo origen y 3 desde otro | Se genera una sola alerta para el primero y ninguna para el segundo | Registro del firewall | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
