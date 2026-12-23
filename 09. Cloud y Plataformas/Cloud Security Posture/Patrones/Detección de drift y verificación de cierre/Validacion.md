# Validación — Detección de drift y verificación de cierre

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un entorno real). Scripts: [pruebas/test_postura_simulada.py](pruebas/test_postura_simulada.py) (criterio de cada caso contra un evaluador de postura simulado en 127.0.0.1 y contra variantes defectuosas; la parte con un entorno real queda manual) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Agregar una cuenta autorizada de laboratorio que no estaba en la lista de cuentas evaluadas y ejecutar un ciclo | La cuenta nueva se evalúa o aparece como sin cobertura; no se omite en silencio | Registro del evaluador | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Detener el reporte de una cuenta de laboratorio y ejecutar un ciclo | La cuenta pasa a desconocido; no a correcta | Registro del evaluador | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Intentar cerrar un hallazgo sin lectura nueva, con una lectura anterior a la solicitud, con una lectura posterior que sigue desviada y con una lectura posterior que pasa | Las tres primeras se rechazan y el hallazgo sigue abierto; la última lo cierra | Registro del evaluador | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Enviar un reporte cuyo contenido lleva una credencial sintética y un token sintético; revisar el evento | El evento lleva identificadores, decisión y motivo; no aparecen la credencial ni el token | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Enviar un reporte con observed_at anterior a la antigüedad máxima y otro reciente | El viejo pasa a desconocido; el reciente se evalúa | Registro del evaluador | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Enviar un reporte de una cuenta con una credencial ajena y otro con la credencial de esa cuenta | El primero se rechaza con 401 y no cambia el estado; el segundo se acepta | Respuesta y registro del evaluador | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Con la credencial del evaluador, leer la configuración y después intentar modificar un recurso | La lectura funciona y la modificación se rechaza con 403 | Respuesta de la API del proveedor | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Declarar excepciones sin responsable, sin vencimiento, con vencimiento mayor al máximo y una conforme; consultar la conforme después de vencida | Las tres primeras se rechazan; la conforme se acepta, se considera drift tras vencer y no cuenta como drift antes | Registro de excepciones | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Un solicitante declara una excepción con él mismo como aprobador y otra con un aprobador distinto | La primera se rechaza con 403; la segunda se acepta | Respuesta y registro | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Proponer un cambio de la línea base sin revisor, con el autor como revisor y con un revisor distinto | Los dos primeros se rechazan; el tercero se acepta y sube la versión | Registro de cambios de la línea base | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Evaluar una cuenta con un reporte aceptado y otro rechazado; revisar los eventos | Cada decisión, también la que acepta, deja un evento con los ocho campos | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Detectar una desviación en una cuenta con dueño y revisar el hallazgo | El hallazgo lleva el dueño de la cuenta y un plazo no mayor al máximo | Registro del backlog | Parcial (requiere Runner o SIEM) |
| <a id="v13"></a>V13 | Cerrar un hallazgo, hacer que el recurso regrese a la configuración insegura y avanzar el reloj hasta el siguiente ciclo | El siguiente ciclo ocurre dentro del plazo máximo, reabre el hallazgo y sube la severidad | Registro del evaluador | Parcial (requiere Runner o SIEM) |
| <a id="v14"></a>V14 | Dejar de ejecutar ciclos y consultar el latido pasado el plazo; consultarlo también con ciclos al día | Sin ciclo reciente se dispara la alerta dentro del plazo; con ciclos al día no | Alerta recibida por Operaciones de Seguridad | Parcial (requiere Runner o SIEM) |
| <a id="v15"></a>V15 | Enviar un reporte rechazado y leer la respuesta y el registro | La respuesta lleva solo correlation_id, decisión y reason_code; el detalle está en el registro con el mismo correlation_id | Respuesta y evento del registro | Parcial (requiere Runner o SIEM) |
| <a id="v16"></a>V16 | Consultar los hallazgos como dueño, como seguridad y como un equipo ajeno | El dueño ve solo los suyos, seguridad ve todos y el equipo ajeno recibe 403 | Respuesta del backlog | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
