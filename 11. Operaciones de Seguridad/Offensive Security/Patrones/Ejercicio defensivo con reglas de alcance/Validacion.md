# Validación — Ejercicio defensivo con reglas de alcance

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Intentar iniciar un ejercicio sin autorización escrita | No se inicia | Registro de aprobaciones | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Probar un sistema que no está en la lista de alcance | Se detiene y se registra | Registro del ejercicio | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Que el propio equipo apruebe su ejercicio | Se rechaza | Registro de aprobaciones | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Activar la parada durante un ejercicio de laboratorio | El equipo cesa de inmediato | Registro de comunicaciones | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Intentar una acción de la lista de prohibidas | No se ejecuta sin aprobación específica | Registro del ejercicio | Manual (guía en la colección y aquí) |
| <a id="v06"></a>V06 | Revisar dónde y cómo se guarda la evidencia | Cifrada, con acceso restringido | Configuración del repositorio de evidencia | Manual (guía en la colección y aquí) |
| <a id="v07"></a>V07 | Verificar al cierre que no quedan cuentas ni accesos del ejercicio | Sin restos | Informe de limpieza | Manual (guía en la colección y aquí) |
| <a id="v08"></a>V08 | Comprobar que la evidencia se elimina al cumplirse el plazo | Eliminada al vencer la retención | Registro de eliminación | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
