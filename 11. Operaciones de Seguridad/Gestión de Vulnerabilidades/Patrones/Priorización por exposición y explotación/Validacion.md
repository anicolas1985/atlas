# Validación — Priorización por exposición y explotación

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un entorno real, y ninguno usa credenciales ni datos reales). Scripts: [pruebas/test_priorizacion_simulada.py](pruebas/test_priorizacion_simulada.py) (criterio de cada caso contra un motor de priorización y un backlog simulados en 127.0.0.1, con hallazgos y marcas de explotación sintéticos en memoria, sin consultar ningún feed, y contra variantes defectuosas; la parte que depende de sistemas reales queda manual y se declara en cada caso) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Priorizar un hallazgo expuesto con exploit público y otro de severidad base 9,8, interno, sin explotación y de baja criticidad | El expuesto con exploit recibe P1 y el plazo más corto (7 días); el interno de severidad 9,8 recibe P3 (90 días) | Registro del motor | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Crear una excepción incompleta y una completa con vencimiento al día 10, y reevaluar el día 5 y el día 11 | La incompleta se rechaza (400) con el motivo excepcion_incompleta; la completa se acepta; el día 5 sigue vigente y el día 11 está vencida y el hallazgo vuelve a su prioridad | Registro del motor | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Intentar cerrar un hallazgo sin retest y con un retest confirmado | Sin retest se rechaza (409) con el motivo retest_requerido; con el retest confirmado se acepta (200) y queda cerrado | Registro del backlog | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Provocar rechazos con una credencial, un token, un contenido de sesión y un detalle técnico sintéticos, y leer los eventos | Identificadores, decisión y motivo; sin credenciales, tokens, contenido de sesión ni detalle técnico de la vulnerabilidad | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Priorizar un hallazgo de severidad 4,0, interno y de baja criticidad, con explotación conocida y sin ella | Con explotación conocida recibe P1 con un plazo de 7 días o menos; sin ella no recibe P1 | Registro del motor | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Priorizar hallazgos internos de baja criticidad con EPSS de 0,50, de 0,02 y de 0,00 con explotación conocida | Con 0,50 sube a P2, no a P1; con 0,02 queda P3; con explotación conocida y EPSS 0,00 recibe P1 | Registro del motor | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Priorizar el mismo hallazgo con un dato de explotación de 1 día y con uno de 5 días | Con 1 día queda P3 sin marca; con 5 días queda P2 y provisional | Registro del motor | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Priorizar un hallazgo sin validar la coincidencia de versión y otro validado | El no validado se rechaza (409) con el motivo coincidencia_sin_validar; el validado se acepta (200) | Registro del motor | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Priorizar un hallazgo de un activo que no está en el inventario, sin datos de exposición | Se trata como expuesto: la exposición queda como supuesta y la prioridad es P2 o mayor | Registro del motor | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Priorizar un hallazgo de un activo interno sin criticidad ni dueño | La criticidad queda en alta y la prioridad es P2 o mayor | Registro del motor | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Crear tickets sin dueño, sin plazo y con ambos | Sin dueño se rechaza (400) con el motivo dueno_requerido; sin plazo se rechaza (400) con el motivo plazo_requerido; con ambos se acepta (200) | Registro del backlog | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Cerrar un hallazgo con retest confirmado por el mismo dueño y con otro verificador | El mismo dueño se rechaza (403) con el motivo verificador_no_independiente; otro verificador se acepta (200) | Registro del backlog | Parcial (requiere Runner o SIEM) |
| <a id="v13"></a>V13 | Provocar un rechazo y comparar la respuesta con el evento del registro | La respuesta trae solo la decisión, el código de motivo y la correlación; el identificador del hallazgo y el dato de explotación no aparecen | Respuesta y registro | Parcial (requiere Runner o SIEM) |
| <a id="v14"></a>V14 | Priorizar un hallazgo aceptado y uno rechazado, y leer los eventos | Cada evento lleva sello de tiempo, correlación, sujeto, decisión, motivo, versión de política, hallazgo, prioridad y referencia del activo; sin detalle técnico | Muestra del registro | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
