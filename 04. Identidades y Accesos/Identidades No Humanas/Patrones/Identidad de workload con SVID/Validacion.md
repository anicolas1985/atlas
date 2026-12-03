# Validación — Identidad de workload con SVID

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Un servicio con SVID válido y autorizado llama al receptor | La llamada se acepta | Respuesta y evento F05 | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Un proceso no registrado intenta obtener identidad del agente local | Sin identidad | Registro del agente | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Escanear el workload en busca de claves de larga vida y comprobar la vigencia del SVID | Sin claves estáticas; vigencia dentro de lo configurado | Informe del escáner y del certificado | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Presentar un certificado de un dominio de confianza distinto | El receptor rechaza | Registro del receptor | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Un servicio con identidad válida llama a una función para la que no está permitido | Rechazo | Registro del receptor | Manual (guía en la colección y aquí) |
| <a id="v06"></a>V06 | Dejar vencer un SVID y observar la rotación | Se rechaza el vencido y el workload obtiene uno nuevo antes de vencer | Registro del agente y del receptor | Manual (guía en la colección y aquí) |
| <a id="v07"></a>V07 | Revisar los eventos generados por V01 a V06 | Sin claves privadas ni cabeceras | Muestra de eventos | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
