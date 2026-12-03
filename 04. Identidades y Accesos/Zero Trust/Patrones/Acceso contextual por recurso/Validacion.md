# Validación — Acceso contextual por recurso

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Usuario con dispositivo conforme y contexto adecuado accede a un recurso permitido | Acceso permitido | Decisión registrada | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Acceder a un recurso sensible desde un dispositivo que no cumple la postura | Acceso denegado o paso adicional | Decisión registrada | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Intentar llegar al recurso sin pasar por el punto de aplicación | Bloqueado | Registro de red del recurso | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Dejar sin servicio una fuente de contexto y solicitar un recurso sensible | Denegado, no abierto | Decisión registrada | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Cambiar la postura del dispositivo tras una decisión permitida | El acceso se retira al vencer la vigencia | Decisiones registradas | Manual (guía en la colección y aquí) |
| <a id="v06"></a>V06 | Revisar los eventos generados por V01 a V05 | Sin tokens ni identificadores de dispositivo | Muestra de eventos | Manual (guía en la colección y aquí) |
| <a id="v07"></a>V07 | Acceder a un recurso sensible con una autenticación más antigua que el máximo | Se exige una nueva autenticación | Decisión registrada | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
