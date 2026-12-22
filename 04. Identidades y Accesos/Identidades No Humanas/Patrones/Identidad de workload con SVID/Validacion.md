# Validación — Identidad de workload con SVID

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados contra ningún entorno real. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`) y [pruebas/test_workload_simulado.py](pruebas/test_workload_simulado.py) (un agente y un receptor simulados en 127.0.0.1, con certificados sintéticos; comprueba el criterio de V01 a V12 y cada variante defectuosa debe incumplirlo). Los casos «Parcial» tienen esa parte escrita y una parte que sigue manual en un laboratorio autorizado.

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Un servicio con SVID válido y autorizado llama al receptor | La llamada se acepta | Respuesta y evento F09 | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Un proceso de otro grupo abre el socket; uno del grupo pero no registrado pide identidad; otro declara los selectores de un workload registrado | El primero no conecta; los otros dos no reciben identidad y el agente registra el intento | Registro del agente | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Escanear el workload en busca de claves de larga vida y comprobar la vigencia del SVID | Sin claves estáticas; vigencia dentro de lo configurado y por debajo del tope de la política | Informe del escáner y del certificado | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Presentar un certificado válido de un dominio de confianza distinto, cuyo bundle el receptor conoce | El receptor rechaza por el dominio aunque la cadena sea válida | Registro del receptor | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Un servicio con identidad válida llama a una función para la que no está permitido, y otro que no está en ninguna lista | Ambos se rechazan; el par de la lista se acepta | Registro del receptor | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Dejar vencer un SVID y observar la rotación | Se rechaza el vencido y el workload obtiene uno nuevo antes de vencer | Registro del agente y del receptor | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Revisar los eventos generados por V01 a V06 y V08 | Sin claves privadas ni cabeceras | Muestra de eventos | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Llamar al receptor sin presentar un SVID | El receptor rechaza la llamada y registra la decisión | Registro del receptor | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Presentar un certificado de firma, uno con dos URI SAN, uno con esquema distinto de spiffe y uno sin ruta | Los cuatro se rechazan; una hoja correcta se acepta | Registro del receptor | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Retirar una clave del bundle publicado y presentar un SVID firmado con ella antes y después del plazo de refresco | Pasado el plazo de refresco (y como máximo el tope de la política) el receptor rechaza el SVID | Registro del receptor | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Emitir SVID de dos dominios de confianza de laboratorio y comparar la clave que los firma; presentar el de uno a un receptor que solo comprueba la cadena | Cada dominio usa su propia clave y el receptor que solo comprueba la cadena no acepta el del otro | Certificados de laboratorio y registro del receptor | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Provocar una emisión, una rotación, una decisión permitida y una denegada | Cada evento lleva los campos mínimos y la decisión; el de la denegada incluye el motivo | Muestra de eventos | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
