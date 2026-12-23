# Validación — Acceso contextual por recurso

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados contra ningún entorno real. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`) y [pruebas/test_pdp_pep_simulado.py](pruebas/test_pdp_pep_simulado.py) (PEP, PDP y recurso simulados en 127.0.0.1; comprueba el criterio de V01 a V13 con tokens sintéticos y cada variante defectuosa debe incumplirlo). Los casos «Parcial» tienen esa parte escrita y una parte que sigue manual en un laboratorio autorizado.

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Usuario con dispositivo conforme, autenticación reciente y token válido accede a un recurso con regla; luego pide un recurso sin regla definida | 200 en el recurso con regla; 403 con reason_code default_deny en el recurso sin regla; ambas decisiones quedan registradas | Decisiones registradas | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Acceder a un recurso sensible desde un dispositivo que no cumple la postura, también con la cabecera de red interna | 403 y decisión registrada con el motivo; estar en la red interna no cambia el resultado | Decisión registrada | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Intentar llegar al recurso sin pasar por el punto de aplicación | El recurso rechaza con 403 la petición que no trae la credencial del PEP; la petición que pasa por el PEP responde 200 | Registro de red del recurso | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Dejar sin servicio una fuente de contexto y, por separado, el punto de decisión, y solicitar un recurso sensible | Denegado en ambos casos, con reason_code signal_missing o pdp_unavailable; no se abre el acceso | Decisión registrada | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Cambiar la postura del dispositivo tras una decisión permitida y avanzar el tiempo | Dentro de la vigencia la decisión en caché se reutiliza; pasada la vigencia, la siguiente solicitud se deniega | Decisiones registradas | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Revisar los eventos generados por V01 a V13 | Ningún evento contiene tokens, cabecera de autorización ni número de serie del dispositivo; sí aparecen sujeto, recurso, decisión y motivo | Muestra de eventos | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Acceder a un recurso sensible con una autenticación más antigua que el máximo, y a otro no sensible | Recurso sensible: 401 con exigencia de nueva autenticación (decisión mfa); recurso no sensible: 200 | Decisión registrada | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Presentar al PEP un token con la audiencia de otro servicio, uno vencido, uno con emisor distinto, uno firmado con una clave ajena y uno con un kid que no pertenece al emisor | 401 en los cinco casos y ninguna consulta al PDP; el token válido responde 200 | Registro del PEP | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | El MDM tiene una atestación conforme más antigua que la vigencia máxima para un recurso sensible | Denegado con reason_code signal_missing; con una atestación vigente y conforme se permite | Decisión registrada | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Enviar una cabecera que declara el dispositivo conforme y de bajo riesgo desde un dispositivo no conforme, y un identificador de dispositivo que el MDM no conoce | 403 en ambos y la cabecera se ignora; el motivo registra la postura que informó el MDM | Decisión registrada | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Generar una decisión permitida y una denegada y revisar los eventos del PDP y del PEP | Cada evento del PDP trae los ocho campos y el evento del PEP repite su request_id | Muestra de eventos | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | El motor de riesgo reporta riesgo alto para una cuenta con dispositivo conforme y autenticación reciente | 403 con reason_code high_risk; con riesgo bajo la misma cuenta recibe 200 | Decisión registrada | Parcial (requiere Runner o SIEM) |
| <a id="v13"></a>V13 | Dos personas consultan el mismo recurso a través de la aplicación | Cada persona recibe solo sus filas y la consulta a los datos lleva la identidad delegada; con una cuenta de servicio amplia ambas ven todo y la prueba falla | Registro de la consulta | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
