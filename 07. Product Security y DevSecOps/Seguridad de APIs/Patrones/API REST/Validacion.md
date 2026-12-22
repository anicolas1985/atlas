# Validación — API REST

[Arquitectura](README.md) · [Configuración](config.yaml)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/lab/test_casos.py](pruebas/lab/test_casos.py) (V01–V06, V12, V13, V17 y V24 con aserciones automáticas de respuesta. Cuando figuran como parciales, requieren además evidencia manual) y [pruebas/test_politica_config.py](pruebas/test_politica_config.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Usuario A con scope y objeto del tenant A | 200, solo id y name | Respuesta y eventos F10 | Automatizado (Postman y pytest) |
| <a id="v02"></a>V02 | Token vencido, audiencia distinta, algoritmo no permitido o firma inválida | 401, sin consulta a backend | Estado automatizado. Correlación manual de identidad y ausencia de consulta al backend. | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Token válido tenant A solicita objeto del tenant B | 404 uniforme sin datos | Respuesta automatizada. Decisión y consulta filtrada por tenant revisadas por separado. | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Objeto con atributos internos adicionales | 200, exactamente id y name de tipo string. name tiene hasta 120 caracteres. | Aserciones de estado, propiedades requeridas y restricciones de la respuesta | Automatizado (Postman y pytest) |
| <a id="v05"></a>V05 | Superar cuota configurada de laboratorio | 429 y límite efectivo por sujeto | El Runner detecta 429. Comparar por separado el umbral, ventana y aislamiento de dos sujetos. | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Ruta no publicada | 404 y no acceso a backend | 404 automatizado. Inventario de rutas y ausencia de ingreso al backend comprobados por separado. | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Interrumpir fuente F10 en laboratorio | Alerta de pérdida de cobertura dentro del objetivo definido | Registro SIEM | Manual (guía en la colección y aquí) |
| <a id="v08"></a>V08 | kid desconocido con JWKS indisponible | Rechazo sin aceptar clave de origen arbitrario | Evento de gateway | Manual (guía en la colección y aquí) |
| <a id="v09"></a>V09 | PDP indisponible | No se concede acceso protegido | Respuesta y evento | Manual (guía en la colección y aquí) |
| <a id="v10"></a>V10 | Intento de acceso directo al backend desde red externa de laboratorio | No alcanzable | Prueba de conectividad autorizada | Manual (guía en la colección y aquí) |
| <a id="v11"></a>V11 | Intentar el flujo implícito o de contraseña, un code sin PKCE y una redirect_uri no registrada | El Authorization Server rechaza las tres | Registro del Authorization Server | Manual (guía en la colección y aquí) |
| <a id="v12"></a>V12 | Token con expiración fuera de la tolerancia, solicitud lenta y encabezados sobredimensionados | 401, corte por timeout y 431 respectivamente | Estado automatizado del rechazo por tamaño de encabezados. Eventos del Gateway para el vencimiento y el timeout. | Parcial (requiere Runner o SIEM) |
| <a id="v13"></a>V13 | Solicitud GET y preflight OPTIONS desde un origen que no está en la lista permitida | La respuesta no concede el origen (sin Access-Control-Allow-Origin) | Aserciones sobre las cabeceras de la respuesta (ausencia de Access-Control-Allow-Origin) | Automatizado (Postman y pytest) |
| <a id="v14"></a>V14 | Revisar los permisos del rol de la base y probar una conexión sin verificación de pares | El rol no puede modificar el esquema; la conexión sin verificar es rechazada | Configuración de la base y registro de conexiones | Manual (guía en la colección y aquí) |
| <a id="v15"></a>V15 | Comprobar que los eventos se conservan el plazo definido y no más | Retención configurada igual a la política | Configuración del colector | Manual (guía en la colección y aquí) |
| <a id="v16"></a>V16 | Identificar operaciones con cuerpo o listado aplicables según su contrato | Comprobar límite de cuerpo y página solo en operaciones aplicables. El GET individual carece de listado. | Respuestas y eventos del Gateway | Manual (guía en la colección y aquí) |
| <a id="v17"></a>V17 | Usar un método no permitido, provocar un error y revisar las cabeceras | 405 para el método; error genérico; cabeceras de seguridad presentes | Estados, cabeceras y cuerpo de error automatizados. El error interno provocado y su traza se revisan en el registro del backend. | Parcial (requiere Runner o SIEM) |
| <a id="v18"></a>V18 | Llamar a una versión retirada y comparar el inventario con lo expuesto | 410 en la versión retirada; el inventario coincide con lo expuesto | Inventario y respuesta | Manual (guía en la colección y aquí) |
| <a id="v19"></a>V19 | Usar identidades sintéticas con token válido y permisos limitados según la matriz aprobada. | 403 con scope insuficiente. Para restricción dentro del tenant, verificar la decisión definida por la política de objeto. | Resultado correlacionado con matriz de permisos, decisión de gateway y decisión de backend. | Manual (guía en la colección y aquí) |
| <a id="v20"></a>V20 | Revisar en laboratorio los campos emitidos por gateway, backend y colector. | Los eventos excluyen las credenciales y los campos prohibidos por la política aprobada. | Muestras redactadas y revisión de configuración por emisor y colector. | Manual (guía en la colección y aquí) |
| <a id="v21"></a>V21 | Revisar la vía de acceso a datos y la vinculación de parámetros en el servicio. | Las consultas enlazan sus parámetros y preservan el filtro por tenant. | Revisión de código o traza redactada que confirma parámetros enlazados y filtro por tenant. | Manual (guía en la colección y aquí) |
| <a id="v22"></a>V22 | Revisar la política efectiva del emisor y las marcas de tiempo de tokens sintéticos. | La vigencia observada coincide con la aprobada para el consumidor. | Configuración del emisor y diferencia de marcas de tiempo, sin conservar el token. | Manual (guía en la colección y aquí) |
| <a id="v23"></a>V23 | Revisar la política efectiva de caché y observar una rotación autorizada. | La edad de la caché y el reemplazo de claves respetan la política aprobada. | Marcas de tiempo, TTL y decisión correlacionada sin credenciales. | Manual (guía en la colección y aquí) |
| <a id="v24"></a>V24 | Con un cliente de laboratorio registrado: canjear un code con code_verifier incorrecto o ausente, canjear un code emitido sin code_challenge presentando un code_verifier, y solicitar la autorización con una redirect_uri que solo difiere de la registrada por un sufijo. | El token endpoint rechaza los tres canjes con invalid_grant (400); el authorization endpoint no redirige a la redirect_uri modificada. | Estado y error OAuth de cada respuesta del Authorization Server y su registro, sin conservar codes ni tokens. | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

```mermaid
flowchart TD
 A["Preparar identidades y objetos sintéticos"] --> B["Ejecutar los casos aplicables"]
 B --> C["Capturar respuesta, configuración y F10"]
 C --> D{"Coincide con criterio"}
 D -->|Sí| E["Registrar evidencia"]
 D -->|No| F["Hallazgo, remediación y retest"]
```

Los códigos de plataforma, como 405, 410, 413 o 431, corresponden a rutas, métodos o condiciones fuera del contrato del GET individual cuando así lo indique el caso. Validarlos contra la política de plataforma y el contrato de la operación aplicable. No registrar credenciales reales. Guardar versión de contrato y configuración, fecha, ejecutor y artefactos protegidos.
