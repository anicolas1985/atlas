# Validación — Publicación de servicio mediante proxy de borde

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un entorno real, y ninguno escanea, genera tráfico o carga ni toca un firewall, un proxy, un WAF o un backend reales). Scripts: [pruebas/test_proxy_simulado.py](pruebas/test_proxy_simulado.py) (criterio de cada caso contra un proxy de borde simulado en 127.0.0.1 y contra variantes defectuosas de `config.yaml`) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Conectar al borde de laboratorio en los puertos 443, 80, 8080 y 22 | Solo responde el 443 | Registro del firewall | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Intentar llegar al backend desde Internet y desde el proxy | Desde Internet se rechaza (403); desde el proxy se admite (200) | Registro del backend | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Intentar la ruta de administración desde la interfaz pública y desde la red de administración | Desde la interfaz pública se rechaza (403); desde la red de administración se admite (200) | Registro del proxy | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Enviar una petición con una credencial y un token sintéticos y revisar los eventos | Los eventos traen identificadores, decisión y motivo y no contienen la credencial ni el token | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Enviar una petición con un encabezado de usuario falso y leer lo que recibe el backend | El backend no recibe el encabezado de identidad del cliente | Registro del backend | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Pedir desde fuera la ruta publicada y las rutas de administración, salud y métricas | La ruta publicada responde (200); las otras responden 404 | Registro del proxy | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Enviar una petición con el Host publicado, con otro nombre, sin Host y con dos Host | Con el Host publicado se atiende (200); con otro nombre responde 404; sin Host o con dos responde 400 | Registro del proxy | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Conectar al backend como el proxy (con su certificado) y como otro host que usa la dirección del proxy sin certificado | El proxy se admite (200); quien usa su dirección sin certificado se rechaza (403) | Registro del backend | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Enviar una petición con Content-Length y Transfer-Encoding y otra con solo Content-Length | La ambigua se rechaza (400) y no llega al backend; la otra se admite (200) | Registro del proxy | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Enviar una petición con una línea de 8000 bytes y otra de 8193 declaradas | La de 8000 se admite (200); la de 8193 se rechaza (414); el máximo de config.yaml está entre 8000 y 16384 | Registro del proxy | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Enviar una petición normal y otra con una ruta que intenta salir del directorio (../) | La normal se admite (200); la otra se bloquea (403) y no llega al backend | Registro del WAF | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Reportar 2 fallos y luego un tercero de salud del primer backend y pedir una respuesta tras cada uno | Tras 2 fallos el primer backend sigue en el balanceo; tras el tercero lo atiende el segundo | Registro del balanceador | Parcial (requiere Runner o SIEM) |
| <a id="v13"></a>V13 | Enviar una petición desde una dirección con un encabezado de reenvío que declara otra | El backend y el registro ven la dirección observada, no la declarada | Registro del proxy | Parcial (requiere Runner o SIEM) |
| <a id="v14"></a>V14 | Pedir una ruta publicada y leer los encabezados de la respuesta | La respuesta no trae la versión del software ni el nombre interno del backend y trae un Via con un seudónimo del proxy | Respuesta del proxy | Parcial (requiere Runner o SIEM) |
| <a id="v15"></a>V15 | Pedir una ruta publicada y leer el canal que usó el proxy hacia el backend | El proxy usó TLS hacia el backend | Registro del proxy | Parcial (requiere Runner o SIEM) |
| <a id="v16"></a>V16 | Provocar un rechazo del WAF y comparar la respuesta con el evento | La respuesta trae solo status, correlation_id y decisión, y el evento con el mismo identificador trae el motivo | Respuesta del proxy y registro | Parcial (requiere Runner o SIEM) |
| <a id="v17"></a>V17 | Provocar una petición admitida y otra rechazada y leer los eventos | Cada evento trae marca de tiempo, correlation_id, referencia del origen, decisión, motivo, versión de política y ruta | Registro del proxy | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
