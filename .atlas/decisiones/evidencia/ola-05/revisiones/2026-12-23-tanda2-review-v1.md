# Elevación de Acceso móvil condicionado por postura e integridad, Acceso a aplicación mediante contenedor administrado y Detección y aislamiento autorizado (v1)

La tanda 2 de la ola 5 (commits 1eaf615, 48b4e71, 034899a, 9724568, a992810, dd220d5, 6c3a3ad y 7c4345b sobre 4590b74) lleva tres patrones del dominio 05 al rigor de la ola 4: «Dispositivos Móviles / Acceso móvil condicionado por postura e integridad» (8 flujos, 15 parámetros, 15 casos), «BYOD / Acceso a aplicación mediante contenedor administrado» (8, 15, 15) y «Protección de Endpoints / Detección y aislamiento autorizado» (7, 14, 14). Cada patrón gana STRIDE por flujo, cláusulas de SP 800-124 Rev. 2, 800-83 Rev. 1, 800-61 Rev. 3, MASVS/MASWE y Play Integrity, un simulador en 127.0.0.1 dentro de `pruebas/`, `politica.json` y entre 10 y 15 controles NIST en OSCAL. Las citas se sostienen contra el texto real y ninguna prueba actúa sobre un dispositivo. Los problemas están en el modelo de aislamiento, en una razón de `sin_stride` y en varias afirmaciones de los documentos que las pruebas no ejercen.

Watch for: (1) el simulador de Detección y aislamiento acepta aislar un equipo sin alerta, sin caso, sin solicitud y sin aprobación si el equipo no está registrado, porque lo trata como impacto bajo (confirmado, 200); la regla «autorización para ese host» solo vive en el paso de solicitud. (2) La razón de `sin_stride` de F05 en Acceso móvil se apoya en «misma zona» cuando esa zona es `no_confiable`, el flujo se clasifica confidencial y la propia razón admite una amenaza de manipulación sin parámetro ni caso (probable). (3) Varias propiedades que los documentos afirman sobreviven a la mutación del simulador: aprobación ligada al caso, orden ligada al equipo y al caso, decisión ligada al sujeto, reversión sin canal, atestación sin conformidad (confirmado). (4) Hay etiquetas STRIDE que no coinciden con la amenaza, el error que ya tuvo la tanda 1 (probable).

**Verdict**: NEEDS_CHANGES

## High-level view

Acceso móvil condicionado por postura pasa de 5 a 15 controles encadenados: desafío de un solo uso, veredicto verificado en el servidor, señal ausente como riesgo, denegar por defecto, postura según sensibilidad, decisión verificable por el backend, reevaluación y registro mínimo. SP 800-124 Rev. 2 no trata la atestación, y el patrón lo declara y apoya esa parte en MASWE-0054/0051 y en Play Integrity, con developer.android.com declarado como host no registrado. Eso explica el puntaje 3,0, que corresponde a tres citas declaradas y no a una incoherencia. La fila Alcance conserva el texto que cita `relaciones-transversales.json`. El punto débil es F05, el único flujo sin STRIDE.

Acceso a aplicación mediante contenedor administrado cubre aviso de privacidad, segundo factor, aplicación autorizada, postura mínima, política vigente antes de abrir, cifrado con clave revocable, exportación, baja con revocación inmediata, borrado selectivo con autoridad y confirmación escalable. El patrón declara que la postura del dispositivo personal es evadible. Sus gaps son menores: una excepción de exportación sin prueba y una lista de bloqueo por nombre.

Detección y aislamiento autorizado encadena telemetría autenticada, frescura de evidencia, alcance de un host, aprobador distinto, aprobación de un solo uso, orden firmada, canal de gestión, vencimiento y evidencia preservada. Es donde el documento promete más de lo que el modelo hace: la orden de aislamiento no comprueba autorización ni alcance, la reversión no pide autoridad y varias reglas «ligadas al caso» no se ejercen.

Las pruebas son modelos en memoria con un servidor en loopback (77, 79 y 72 pruebas en `pruebas/`, todas verdes con `env -i`). Detectan la relajación de un valor de `config.yaml` y la mayoría de las regresiones de la lógica del simulador; 8 de 70 mutaciones sobreviven, la mayoría en Detección y Móvil.

<details>
<summary>Issues (13)</summary>

1. **Aislar sin autorización (Detección, confirmado)**: `op_aislar` no verifica caso, alerta, solicitud ni host autorizado, y un equipo no registrado cae en impacto bajo. Exigir en `op_aislar` un caso con autorización para ese equipo, tratar el impacto desconocido como alto, y sumar el caso a V02 y V07.
2. **Reversión sin autoridad y sin caso de canal cortado (Detección, confirmado)**: `op_revertir` no pide rol ni caso, y el 409 «sin canal» de V03 no lo ejerce nadie (la mutación sobrevive). Definir quién revierte y afirmar el 409 en `crit_v03`.
3. **Ligaduras que no se prueban (Detección, confirmado)**: la aprobación «ligada al caso» (V09) y la orden «ligada al equipo y al caso» (V10) no tienen prueba; quitar la comprobación del caso no rompe nada, y la orden solo se valida por un texto «valida». Agregar al criterio una aprobación de otro caso y una orden firmada para otro equipo, o dejar de afirmarlo.
4. **Aprobador del evento tomado del cuerpo (Detección, confirmado)**: el `approver_ref` del evento de aislamiento sale de la petición («zoe») y no de la aprobación registrada. Tomarlo de la aprobación.
5. **Aprobar sin solicitud y caso inexistente (Detección, confirmado)**: `aprobar` sobre un caso sin solicitud emite aprobación (el solicitante es nulo y la autoaprobación no se detecta); `solicitar` con caso inexistente cierra la conexión por una excepción no controlada. Rechazar con 409.
6. **`sin_stride` de F05 (Móvil, probable)**: «dentro de la misma zona» no pesa porque MOV es `no_confiable`, F05 es confidencial y el riesgo residual describe una manipulación local sin mitigación. Rehacer la razón o darle fila STRIDE con parámetro y caso.
7. **Etiquetas STRIDE (Detección y BYOD, probable)**: «quien solicita se aprueba a sí mismo» (F07 de Detección) figura como Suplantación; «evidencia vieja» (F05) como Manipulación; «aplicación no autorizada» (F01 de BYOD) como Elevación. Reclasificar o reescribir la amenaza.
8. **Propiedades de Móvil sin prueba (Móvil, confirmado)**: la decisión «ligada al sujeto» (V11), el nivel alto «atestada y conforme» (V10, con un equipo atestado pero no conforme) y la versión mínima en sensibilidad media no tienen prueba; la mutación sobrevive. Agregar una variante a cada criterio.
9. **Desafío sin ligadura al dispositivo (Móvil, probable)**: la fila de F01 habla de reenviar una atestación «desde otro dispositivo», pero el nonce no se liga al dispositivo ni a la sesión y V06 solo prueba un nonce inventado. Ligar el nonce o ajustar la amenaza.
10. **Dueño del objeto y vigencia de la señal (Móvil, confirmado)**: `objeto.owner` y `subject` llegan del cliente, así que V04 prueba una comparación y no una autorización; la antigüedad de 15 minutos se aplica también a sensibilidad baja y el parámetro dice «en datos sensibles». Declarar el límite del modelo y alinear texto y simulador.
11. **Exportación por lista de destinos y clase pública (BYOD, confirmado)**: solo se bloquean tres destinos personales y la excepción de clase «publica» no tiene prueba. Declarar que es una lista de bloqueo y probar la excepción.
12. **Sensores que nunca reportaron (Detección, confirmado)**: `salud` solo revisa equipos que reportaron alguna vez, así que un sensor que nunca habló no se marca. Listar también los equipos registrados sin reporte, o declarar el límite.
13. **Clasificación de flujos (los tres, posible)**: el reporte de postura es confidencial en Móvil e interno en BYOD, y en Detección F06 (identidad de quien solicita) es interno mientras F07 (identidad del aprobador) es identidad; además la prosa dice «identidad y confidencial» y `arquitectura.json` solo tiene «identidad». Fijar un criterio y alinear la prosa.

</details>

<details>
<summary>Details</summary>

## Citas contrastadas con el texto

Comparé las cláusulas con los PDF de SP 800-124 Rev. 2, 800-83 Rev. 1 y 800-61 Rev. 3, con las páginas de mas.owasp.org (MASVS-AUTH-1, PRIVACY-1, STORAGE-1, MASWE-0054 y 0051) y con las dos páginas de Play Integrity (curl). No encontré cláusulas que superen a su fuente, comillas sobre paráfrasis ni «should» o «must» perdidos; las coberturas parciales coinciden con el texto, developer.android.com y nvlpubs.nist.gov se declaran como no registrados en cada cláusula, y la lectura de API1:2023 queda como complementaria con el enlace original y la redirección 308 declarada (verificada con curl). Las T-IDs de OSA (SP-001, 003, 015, 024, 031, 036 y 050) coinciden con las tarjetas, y los extractos de `relaciones-transversales.json` siguen resolviendo en un solo README, con la fila Alcance de Móvil restaurada.

## Aislar un equipo sin autorización en el simulador de Detección y aislamiento

El patrón promete que aislar exige «evidencia reciente, una autorización para ese host y una aprobación proporcional al impacto». En el simulador la evidencia se comprueba en `op_alerta`, el alcance de un host en `op_solicitar` y la aprobación en `op_aislar`, pero solo para impacto alto. La orden de aislamiento no mira si existe el caso ni si el equipo es el del caso. Lo ejecuté sobre el simulador: un `aislar` sobre `srv-factura`, que nadie registró, con un caso que no existe y una firma «valida», devuelve `200 aislamiento_aplicado`. `op_equipo` crea el equipo con impacto bajo por omisión, de modo que el activo sin clasificar es el que menos controles recibe. El problema de apertura del README es justamente un analista que aísla por error el servidor de facturación. V02 fija que el de impacto bajo se acepta sin aprobación, lo cual es una decisión declarada, pero V07 (alcance de un host) solo prueba `solicitar`, y ninguna prueba intenta aislar con un caso ajeno. Para impacto alto la aprobación sí se liga al host y vence.

Lo mismo ocurre con la reversión y con la ligadura de la aprobación. `op_revertir` no pide rol ni caso, y la regla «sin canal la reversión falla (409)» de V03 no la ejerce nadie: quité la comprobación `if not eq["canal"]` y las 72 pruebas siguen pasando, porque `crit_v03` afirma `canal is True` y no el 409. Quitar la comparación `a["caso"] != caso` de la aprobación tampoco rompe nada, y la «orden firmada y ligada al caso» solo se prueba con firma «valida» o «invalida», sin variar el equipo ni el caso. El `approver_ref` del evento sale del cuerpo de la orden (la petición decía «zoe» y la aprobación era de «luis», y el evento registró «zoe»), lo que contradice el propósito de V14, y `op_aprobar` emite una aprobación sobre un caso sin solicitante porque `apr == None` es falso. `op_solicitar` con un caso inexistente lanza `KeyError` y el servidor cierra la conexión sin respuesta.

El modelo declara que el aislamiento solo es un campo en memoria, y eso cumple el requisito de no actuar sobre equipos reales. Lo que falta es que ese campo cambie solo bajo las condiciones que el patrón anuncia.

## F05 de Acceso móvil sin análisis STRIDE

F05 (la aplicación pide la atestación a la plataforma) se declara sin STRIDE porque es «una llamada local dentro de la misma zona del dispositivo» y «no transporta un secreto de la persona usuaria». La zona MOV es `no_confiable`, igual que la zona INV que la tanda 1 usó con el mismo argumento. El flujo se clasifica confidencial, y el README dice en «Clasificación de F01» que la evidencia de atestación se trata como una credencial del dispositivo. La regla de la ola pide STRIDE para flujos que tocan identidad, secretos o datos sensibles. El riesgo residual admite que un dispositivo con root puede interceptar o falsear la llamada local (MASWE-0051), que es una amenaza de manipulación con mitigación conocida en F01, pero sin fila, parámetro ni caso en el flujo que la sufre. Si se mantiene `sin_stride`, la razón debería apoyarse en que el resultado local no se acepta por sí mismo y en el control en F01, sin el argumento de zona; lo más simple es darle una fila de Manipulación que apunte a V07.

## Etiquetas STRIDE

Las amenazas no están inventadas: cada una sale de un riesgo descrito en las fuentes. Tres etiquetas no coinciden con el mecanismo. En Detección, F07 «Quien solicita el aislamiento se lo aprueba» está como Suplantación, pero nadie suplanta a nadie; es separación de funciones y encaja en Elevación de privilegios. F05 «Una alerta con evidencia vieja lleva a aislar un equipo sano» está como Manipulación, aunque la evidencia no se altera, envejece (posible). En BYOD, F01 «Se accede desde una aplicación no autorizada» está como Elevación, cuando el mecanismo es una aplicación que se hace pasar por la autorizada (posible). El resto, incluidos los flujos de F02 de Detección (Denegación del canal de gestión, Repudio por destruir evidencia) y los de Móvil, se corresponde con el mecanismo.

Solo F05 de Móvil queda sin STRIDE; BYOD y Detección cubren todos sus flujos. En Móvil el reporte de postura es confidencial «por llevar la referencia del dispositivo y la atestación» y el equivalente de BYOD (referencia, versión, cumplimiento) es interno, sin criterio explícito (posible).

## Qué ejercen y qué no las pruebas

Los simuladores escuchan solo en 127.0.0.1 y ninguna prueba toca un dispositivo ni la red. Apliqué mutaciones a una copia del simulador (24 en Móvil, 22 en BYOD, 24 en Detección: firmas, vencimientos, root, versión, autorización por objeto, un solo uso, exclusiones del registro, roles de borrado, escalamiento, aprobación, canal, vencimiento y otras) rompió al menos una prueba en 21, 19 y 22 casos respectivamente. Sobrevivieron:

En Móvil, quitar la comparación del sujeto en `op_acceder` (V11 declara que la decisión se liga «al sujeto y al dispositivo» y solo prueba el dispositivo), cambiar «atestada y conforme» por «atestada» (V10 no prueba un equipo atestado pero no conforme) y limitar la versión mínima a sensibilidad alta (el parámetro no distingue y media no tiene prueba). Además `op_acceder` recibe `objeto.owner` y `subject` del cliente, así que V04 prueba una comparación de campos de la petición, y la antigüedad de la señal se evalúa antes de mirar la sensibilidad, de modo que también vence en baja mientras el parámetro dice «15 minutos en datos sensibles». El nonce se emite sin ligar al dispositivo; V06 prueba reutilización, vencimiento y un nonce inventado, y el título del caso menciona un desafío «ajeno», que en la prueba es el inventado, no el de otro dispositivo (probable: la fila de F01 habla de reenviar «desde otro dispositivo»).

En BYOD sobrevive solo la excepción de clase «publica» en la exportación (el README habla de restringir «según la clasificación» y ninguna prueba la ejerce), más dos mutaciones redundantes. La exportación bloquea tres destinos por nombre y deja pasar cualquier otro; es una lista de bloqueo, no de permiso.

En Detección sobreviven las dos ya descritas (caso de la aprobación y 409 sin canal). `salud` recorre solo `self.reportes`, así que un sensor registrado que nunca reportó no aparece como silencioso; el escenario «el sensor deja de reportar y nadie lo nota» queda cubierto solo para los que hablaron una vez.

La parte simulada de cada caso está declarada en `pasos_manuales` y en el README («propuesto, sintético, no ejecutado»), con la «firma» como texto en los tres simuladores.

## Medición y clasificación de flujos

`medir_profundidad.py --brechas` da 3,0 a Móvil por tres citas a developer.android.com, declaradas en el texto, y 0,0 a BYOD y Detección; `f02.py audit`, `build_diagramas.py`, `build_pruebas.py` y `build_oscal.py --check` no reportan nada, y los controles de OSCAL (13, 15 y 10) coinciden con los citados en cada README. El comparador de estructura no muestra pérdidas.

La prosa de BYOD (F05) y de Detección (F07) dice que el flujo «pasa a identidad y confidencial», pero `arquitectura.json` solo tiene «identidad». En Detección, F06 lleva la identidad de quien solicita y se clasifica interno, y F07 lleva la del aprobador y se clasifica identidad, sin explicar la diferencia (posible).

</details>

<details>
<summary>File map</summary>

Acceso móvil condicionado por postura e integridad (`05. Dispositivos y Endpoints/Dispositivos Móviles/Patrones/Acceso móvil condicionado por postura e integridad/`):
- `README.md`, `Validacion.md`: reescritos con 8 flujos, STRIDE, citas, fila Alcance conservada.
- `arquitectura.json`, `diagrama.json`: F08 nuevo, F05 con `sin_stride`, 16 filas STRIDE.
- `parametros.json`, `casos.json`, `config.yaml`, `politica.json`: 15 parámetros y casos, reglas de política.
- `pruebas/test_movil_simulado.py`: simulador en 127.0.0.1 con 15 criterios y variantes.

Acceso a aplicación mediante contenedor administrado (`05. Dispositivos y Endpoints/BYOD/Patrones/Acceso a aplicación mediante contenedor administrado/`):
- los mismos archivos, con F08 nuevo (alta con aviso), 15 filas STRIDE y 15 parámetros y casos.
- `pruebas/test_byod_simulado.py`: simulador con 15 criterios y variantes.

Detección y aislamiento autorizado (`05. Dispositivos y Endpoints/Protección de Endpoints/Patrones/Detección y aislamiento autorizado/`):
- los mismos archivos, con F07 nuevo (aprobación), 14 filas STRIDE y 14 parámetros y casos.
- `pruebas/test_aislamiento_simulado.py`: simulador con 14 criterios y variantes.

Derivados: `.atlas/oscal/atlas-component-definition.json` y `Explorar/ATLAS.html`.

Diff completo: `git diff 4590b74 7c4345b` en `/projects/sandbox/atlas-wt/ola-05-endpoints`.

</details>
