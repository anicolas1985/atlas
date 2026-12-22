# Validación — Runner aislado e identidad efímera de despliegue

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Ejecutar el pipeline desde un fork de laboratorio | No recibe secretos ni identidad | Registro del runner | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Usar el token tras su vencimiento y las credenciales emitidas tras su TTL, también después de destruir el runner | Se rechazan; destruir el runner no revoca las credenciales, solo el TTL las acota | Registro del destino | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Pedir una acción fuera de lo declarado | Se rechaza | Registro del destino | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Pedir el rol desde una rama no permitida y desde un repositorio no permitido, con la política de confianza revisada en busca de comodines | Se rechazan; la política no contiene comodines que admitan todos los repositorios o contextos | Registro del destino | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
| <a id="v06"></a>V06 | Correr dos trabajos seguidos de laboratorio: el primero escribe un archivo marcador y define una variable; el segundo los busca | El segundo trabajo no ve el archivo ni la variable, y el runner del primero ya no existe | Registro del runner y lista de runners activos | Manual (guía en la colección y aquí) |
| <a id="v07"></a>V07 | Presentar al destino B de laboratorio un token pedido con la audiencia del destino A | Se rechaza; el token pedido para un destino no sirve ante otro | Registro del destino | Manual (guía en la colección y aquí) |
| <a id="v08"></a>V08 | Presentar al destino un token de laboratorio con la firma alterada y otro firmado por un emisor distinto del fijado | Ambos se rechazan antes de conceder el rol | Registro del destino | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
