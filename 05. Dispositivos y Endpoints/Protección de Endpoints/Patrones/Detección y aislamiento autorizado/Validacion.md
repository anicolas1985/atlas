# Validación — Detección y aislamiento autorizado

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un entorno real, y ninguno aísla, apaga, borra ni reconfigura un equipo). Scripts: [pruebas/test_aislamiento_simulado.py](pruebas/test_aislamiento_simulado.py) (criterio de cada caso contra una consola de detección y aislamiento simulada en 127.0.0.1 y contra variantes defectuosas; la parte con un entorno real queda manual) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Reportar telemetría de dos equipos sintéticos, dejar que uno siga reportando y el otro no, y consultar la salud 16 minutos después | El equipo sin reporte aparece como silencioso (alerta de cobertura); el que reportó no | Registro de la consola | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Pedir el aislamiento de un equipo de impacto alto sin aprobación, con una aprobación válida y de uno de impacto bajo sin aprobación | El de impacto alto sin aprobación se rechaza (403, sin_aprobacion); con aprobación válida se acepta (200); el de impacto bajo se acepta (200) | Registro de la consola | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Aislar un equipo sintético y revertirlo desde la consola; repetir con un canal de gestión cortado | Con el canal preservado se revierte (200) y la red vuelve a normal; sin canal la reversión falla (409) | Registro de la consola | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Telemetría, solicitud, aprobación, aislamiento y reversión con una credencial y un token sintéticos; revisar los eventos | Los eventos tienen identificadores, decisión y motivo; no contienen la credencial ni el token | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Enviar telemetría con firma de agente inválida y con firma válida | La inválida se rechaza (401, agente_no_autenticado) y no actualiza el último reporte; la válida se acepta (200) | Registro de la consola | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Abrir un caso con evidencia de 5 minutos y otro con evidencia de 60 minutos | El primero avanza (200); el segundo se rechaza (409, evidencia_vieja) y pide revalidar | Registro de la consola | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Pedir una autorización para el host del caso, para tres hosts y para un host que no es el del caso | Solo la del host del caso se acepta (200); las otras dos se rechazan (403, alcance_excedido) | Registro de la consola | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Aprobar con la misma persona que solicitó y con otra | La misma persona se rechaza (403, autoaprobacion); otra se acepta (200) | Registro de la consola | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Usar una aprobación dos veces, después de su vencimiento y para otro host | La primera vez se acepta (200); la reutilizada, la vencida y la de otro host se rechazan (403, aprobacion_invalida) | Registro de la consola | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Enviar al agente simulado una orden con firma inválida y otra con firma válida | La inválida se descarta (403, orden_no_firmada) y el equipo no cambia; la válida se aplica (200) | Registro del agente simulado | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Aislar un equipo sintético y consultar su estado a la hora y a las 25 horas | A la hora sigue aislado; a las 25 horas figura como vencido y pendiente de revisión | Registro de la consola | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Pedir el aislamiento de red y pedir apagar el equipo | El aislamiento de red se acepta (200) y conserva el equipo encendido; apagar se rechaza (403, accion_destructiva) | Registro de la consola | Parcial (requiere Runner o SIEM) |
| <a id="v13"></a>V13 | Provocar un rechazo y comparar la respuesta con el evento del registro | La respuesta tiene solo identificador de correlación, decisión y código de motivo; el evento con el mismo identificador guarda el motivo | Respuesta de la consola y muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v14"></a>V14 | Tomar una decisión de aislamiento y una de rechazo y leer sus eventos | Cada evento trae los nueve campos de config.yaml, incluidos el equipo, el caso y el aprobador | Muestra del registro | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
