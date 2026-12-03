# Validación — API REST

[Arquitectura](README.md) · [Configuración](config.yaml)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/lab/test_v01_v10.py](pruebas/lab/test_v01_v10.py) (V01–V06 automatizados, V07–V10 manuales) y [pruebas/test_politica_config.py](pruebas/test_politica_config.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Usuario A con scope y objeto del tenant A | 200, solo id y name | Respuesta y eventos F10 | Automatizado (Postman y pytest) |
| <a id="v02"></a>V02 | Token vencido, audiencia distinta, algoritmo no permitido o firma inválida | 401, sin consulta a backend | Evento de gateway y ausencia de operación | Automatizado (Postman y pytest) |
| <a id="v03"></a>V03 | Token válido tenant A solicita objeto del tenant B | 404 uniforme sin datos | Evento backend, respuesta y verificación de consulta | Automatizado (Postman y pytest) |
| <a id="v04"></a>V04 | Objeto con atributos internos adicionales | No aparecen en JSON | Validación de esquema OpenAPI | Automatizado (Postman y pytest) |
| <a id="v05"></a>V05 | Superar cuota configurada de laboratorio | 429 y límite efectivo por sujeto | Conteo y eventos | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Ruta no publicada | 404 y no acceso a backend | Catálogo y evidencia de routing | Automatizado (Postman y pytest) |
| <a id="v07"></a>V07 | Interrumpir fuente F10 en laboratorio | Alerta de pérdida de cobertura dentro del objetivo definido | Registro SIEM | Manual (guía en la colección y aquí) |
| <a id="v08"></a>V08 | kid desconocido con JWKS indisponible | Rechazo sin aceptar clave de origen arbitrario | Evento de gateway | Manual (guía en la colección y aquí) |
| <a id="v09"></a>V09 | PDP indisponible | No se concede acceso protegido | Respuesta y evento | Manual (guía en la colección y aquí) |
| <a id="v10"></a>V10 | Intento de acceso directo al backend desde red externa de laboratorio | No alcanzable | Prueba de conectividad autorizada | Manual (guía en la colección y aquí) |
| <a id="v11"></a>V11 | Intentar el flujo implícito o de contraseña, un code sin PKCE y una redirect_uri no registrada | El Authorization Server rechaza las tres | Registro del Authorization Server | Manual (guía en la colección y aquí) |
| <a id="v12"></a>V12 | Token con expiración fuera de la tolerancia, solicitud lenta y encabezados sobredimensionados | 401, corte por timeout y 431 respectivamente | Eventos del Gateway | Manual (guía en la colección y aquí) |
| <a id="v13"></a>V13 | Solicitud desde un origen que no está en la lista permitida | La respuesta no concede el origen (sin Access-Control-Allow-Origin) | Cabeceras de la respuesta | Manual (guía en la colección y aquí) |
| <a id="v14"></a>V14 | Revisar los permisos del rol de la base y probar una conexión sin verificación de pares | El rol no puede modificar el esquema; la conexión sin verificar es rechazada | Configuración de la base y registro de conexiones | Manual (guía en la colección y aquí) |
| <a id="v15"></a>V15 | Comprobar que los eventos se conservan el plazo definido y no más | Retención configurada igual a la política | Configuración del colector | Manual (guía en la colección y aquí) |
| <a id="v16"></a>V16 | Enviar un cuerpo mayor que el máximo y pedir una página más grande que el límite | 413 para el cuerpo; página acotada al máximo | Respuestas y eventos del Gateway | Manual (guía en la colección y aquí) |
| <a id="v17"></a>V17 | Usar un método no permitido, provocar un error y revisar las cabeceras | 405 para el método; error genérico; cabeceras de seguridad presentes | Respuestas del Gateway y del backend | Manual (guía en la colección y aquí) |
| <a id="v18"></a>V18 | Llamar a una versión retirada y comparar el inventario con lo expuesto | 410 en la versión retirada; el inventario coincide con lo expuesto | Inventario y respuesta | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

```mermaid
flowchart TD
 A["Preparar identidades y objetos sintéticos"] --> B["Ejecutar V01 a V10"]
 B --> C["Capturar respuesta, configuración y F10"]
 C --> D{"Coincide con criterio"}
 D -->|Sí| E["Registrar evidencia"]
 D -->|No| F["Hallazgo, remediación y retest"]
```

No registrar credenciales reales. Guardar versión de contrato y configuración, fecha, ejecutor y artefactos protegidos.
