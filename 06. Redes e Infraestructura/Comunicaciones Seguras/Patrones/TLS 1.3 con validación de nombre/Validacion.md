# Validación — TLS 1.3 con validación de nombre

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un entorno real, y ninguno genera tráfico ni toca un cliente, un servidor TLS, una CA o un servicio OCSP reales). Scripts: [pruebas/test_tls_simulado.py](pruebas/test_tls_simulado.py) (criterio de cada caso contra un handshake TLS simulado en 127.0.0.1 y contra variantes defectuosas de `config.yaml`) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Intentar conectar con servidores de laboratorio que solo ofrecen TLS 1.1, TLS 1.2 y TLS 1.3, sin excepción | Se rechazan TLS 1.1 y TLS 1.2 y se admite TLS 1.3 | Registro del servidor | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Presentar un certificado vencido, uno de una CA no confiable y uno válido | Los dos primeros fallan y el válido se admite | Registro del cliente | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Usar TLS 1.2 con una excepción vigente completa, con una vencida y con una sin responsable | Solo la excepción vigente y completa se admite | Registro del servidor | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos con una credencial, un token y un contenido de sesión sintéticos en la solicitud | Identificadores, decisión y motivo; sin credenciales, tokens ni contenido de la sesión | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Conectar esperando api.lab.example y presentar certificados con ese nombre, con otro, con mayúsculas y solo con Common Name | Se admiten el nombre igual y el que solo difiere en mayúsculas; se rechazan el nombre distinto y el que solo tiene Common Name | Registro del cliente | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Recibir TLS 1.2 con la señal de degradación en el valor aleatorio, con una excepción vigente, y sin la señal | Con la señal se aborta; sin la señal y con excepción se admite | Registro del cliente | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Intentar conectar cuando el servidor de laboratorio no ofrece TLS | La conexión falla; no se continúa en texto claro | Registro del cliente | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Enviar un SNI que el servidor de laboratorio no sirve | El servidor aborta con la alerta 112 y no presenta ningún certificado | Registro del servidor | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Comparar *.lab.example contra api.lab.example, a.b.lab.example y lab.example, y los comodines a*.lab.example y *.*.lab.example | Solo api.lab.example coincide; los demás se rechazan | Registro del cliente | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Presentar un certificado revocado, uno con estado desconocido y uno vigente | Se rechazan el revocado y el de estado desconocido; se admite el vigente | Registro del cliente | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Presentar un certificado emitido por lab-root-ca y otro por una CA que no está en el almacén | Se admite el primero y se rechaza el segundo | Registro del cliente | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Presentar un certificado válido sin demostrar posesión de la clave y otro demostrándola | Se rechaza el primero y se admite el segundo | Registro del cliente | Parcial (requiere Runner o SIEM) |
| <a id="v13"></a>V13 | Enviar los mismos datos 0-RTT dos veces con el mismo ticket | El servidor rechaza ambos envíos y exige un handshake completo | Registro del servidor | Parcial (requiere Runner o SIEM) |
| <a id="v14"></a>V14 | Completar un handshake y buscar claves de sesión en el registro | No aparece ninguna clave de sesión | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v15"></a>V15 | Pedir una excepción de 400 días, una de 60 y una ya vencida | Se rechazan la de 400 días y la vencida; se admite la de 60 | Registro del servidor | Parcial (requiere Runner o SIEM) |
| <a id="v16"></a>V16 | Realizar una conexión admitida y una rechazada y leer los eventos | Cada evento tiene los ocho campos y la decisión de cada una | Registro del cliente | Parcial (requiere Runner o SIEM) |
| <a id="v17"></a>V17 | Provocar un rechazo y leer lo que recibe la aplicación | Solo código, correlation_id y decisión; el motivo está en el registro | Respuesta a la aplicación | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
