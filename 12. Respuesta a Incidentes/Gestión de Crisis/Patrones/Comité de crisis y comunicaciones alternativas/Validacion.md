# Validación — Comité de crisis y comunicaciones alternativas

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Informar al comité simulado un evento sintético que no cumple los criterios y otro que sí | El evento que no cumple los criterios no activa el comité (409) con el motivo criterios_no_cumplidos; el que cumple lo activa (201) y el evento lo registra | Registro del comité | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Simular la falla del canal corporativo y coordinar por el primario y por el alternativo | Coordinar por el canal primario caído falla (503) con el motivo canal_primario_no_disponible; coordinar por el alternativo funciona (200) y el evento lo registra | Registro del ejercicio | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Intentar enviar un mensaje externo sintético sin aprobador, con un aprobador que no es de la función responsable y con uno que sí lo es | Sin aprobador y con un aprobador no designado se rechaza (403) con el motivo mensaje_sin_autorizacion; con el aprobador designado se acepta (200) y el envío registra el aprobador y la versión | Registro del comité | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Provocar rechazos con una credencial, un token y un contenido de sesión sintéticos y leer los eventos | Identificadores, decisión y motivo; sin credenciales, tokens ni contenido de sesión | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Pedir una decisión a quien no tiene autoridad, al titular, y al suplente cuando el titular está ausente | Quien no tiene autoridad se rechaza (403) con el motivo sin_autoridad; el titular decide (200); con el titular ausente decide el suplente (200) y el evento lo registra | Registro del comité | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Declarar comprometida la infraestructura corporativa sintética y coordinar por un canal alterno que corre sobre ella y por otro que no | El canal alterno sobre la infraestructura comprometida se rechaza (409) con el motivo canal_no_independiente; el externo se acepta (200) | Registro del ejercicio | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Pedir entrar al canal alterno a un miembro con una prueba sintética válida, a otro con una prueba inválida y a alguien que no es miembro | La prueba inválida se rechaza (401) con el motivo miembro_no_autenticado y quien no es miembro se rechaza (403) con el motivo no_es_miembro; el miembro autenticado entra (200); la prueba no queda en el registro | Registro del ejercicio | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Enviar un mensaje externo sintético autorizado sin revisión legal y otro con revisión legal aprobada | Sin revisión legal se rechaza (409) con el motivo sin_revision_legal; con la revisión aprobada se acepta (200) | Registro del comité | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Enviar un mensaje sintético a un grupo que no está autorizado para él y a otro que sí | El grupo no autorizado se rechaza (403) con el motivo destinatario_no_autorizado; el autorizado se acepta (200) | Registro del comité | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Aprobar un mensaje sintético, enviar una versión modificada y enviar la versión aprobada | La versión modificada se rechaza (409) con el motivo version_no_aprobada; la aprobada se acepta (200) y el envío registra la versión y el aprobador | Registro del comité | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
