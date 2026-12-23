# Elevación de Despliegue controlado y retest y de Baseline de sistema operativo con verificación de drift (v1)

La tanda 1 de la ola 5 (commits 31724b1, 1ade3fd, 38241ac, 601168b y 4590b74 sobre e4792aa) lleva los patrones «Gestión de Parches / Despliegue controlado y retest» (9 flujos, 18 parámetros, 18 casos) y «Hardening / Baseline de sistema operativo con verificación de drift» (9 flujos, 16 parámetros, 16 casos) al rigor de la ola 4. Cada patrón gana flujos con STRIDE por flujo, parámetros con cláusula de SP 800-40 Rev. 4 o de SP 800-123, 800-128 y 800-70 Rev. 4, un simulador en 127.0.0.1 dentro de `pruebas/` que lee `config.yaml`, `politica.json` y 15 controles NIST cada uno en el export OSCAL. Las citas se sostienen contra el texto real de los PDF, las condiciones should/must se conservan y el host nvlpubs.nist.gov se declara en cada cláusula. Los flujos de ambos patrones se analizan con STRIDE salvo F05 de parches, que se declara con razón. Ninguna prueba actúa sobre un dispositivo real.

Watch for: (1) el simulador de Hardening acepta una excepción sin aprobador (confirmado, 200) aunque el patrón dice «aprobador distinto» y V08 no cubre ese caso. (2) En Despliegue controlado el README dice que se amplía «siempre dentro de la ventana aprobada», pero el parámetro de emergencia y el simulador la omiten (confirmado, emergencia a las 13:00 devuelve 200) y ningún caso lo fija. (3) Varias etiquetas STRIDE no coinciden con la amenaza descrita (probable). (4) La razón de `sin_stride` de F05 se apoya en «misma zona» cuando esa zona es `no_confiable`, y el README dice que SP 800-40 «recomienda» suscribirse a fuentes cuando el texto solo da un ejemplo (probable).

**Verdict**: NEEDS_CHANGES

## High-level view

Despliegue controlado y retest pasa de 5 a 18 controles encadenados: firma y orden de cambio, aprobación con persona distinta, canario con tamaño y tiempo, ventana, reversión, versión efectiva con reinicio pendiente, retest, monitoreo posterior y evidencia. La investigación de fuentes es sólida: SP 800-40 Rev. 4 respalda la estructura y cada valor numérico se declara hipótesis de laboratorio. El punto flojo es la ruta de emergencia, donde documentos y simulador no dicen lo mismo sobre la ventana.

Baseline de sistema operativo pasa de 4 a 16 controles: línea base firmada y versionada, revisión independiente, lectura solo de la versión aprobada, prueba de acceso antes de confirmar, reversión, configuración efectiva en lugar del archivo, excepciones con vencimiento y motivo, diferencia sin clase como drift y plazo de remediación. Las cláusulas de SP 800-123, 800-128 y 800-70 Rev. 4 se sostienen y las coberturas parciales están declaradas. La regla «aprobador distinto» de las excepciones se implementa a medias en el modelo.

Las pruebas son modelos en memoria con un servidor en loopback. Cada criterio se verifica contra la configuración conforme y contra variantes relajadas de `config.yaml`, y las 85 pruebas pasan. Detectan la relajación de un valor, no una regresión de la lógica del simulador, que vive en el mismo archivo. El OSCAL, los diagramas, las pruebas generadas y el visor están al día.

<details>
<summary>Issues (6)</summary>

1. **Excepción sin aprobador aceptada (Hardening, confirmado)**: `op_excepcion` solo compara `apr == sol`; con aprobador ausente devuelve 200. Rechazar con 409 si falta el aprobador y sumar ese caso y una variante a V08.
2. **Emergencia y ventana de mantenimiento (Despliegue, confirmado)**: README (ficha, «La idea», «El recorrido») dice que se amplía siempre dentro de la ventana; el parámetro V12 dice que la emergencia «acelera la ventana» y el simulador la omite. Decidir una sola regla, alinear los textos y agregar al criterio de V10 o V12 la hora fuera de ventana en emergencia.
3. **Riesgo de la emergencia fuera de ventana sin declarar (Despliegue, confirmado)**: «Operación y escenarios de fallo» y «Riesgo residual y límites» no mencionan que una emergencia instala fuera de ventana. Si se mantiene la omisión, declarar el riesgo de reinicio en horario productivo.
4. **Categorías STRIDE forzadas (ambos, probable)**: Despliegue: V03 «sin parchear por demasiado tiempo» y V13 «host rezagado» figuran como Denegación de servicio, V04 y V14 como Repudio. Hardening: V10 y V12 como Repudio, V14 como Elevación. Son riesgos reales pero la letra STRIDE no coincide con el mecanismo; reclasificar o describir la amenaza con la categoría que corresponde.
5. **Justificación de `sin_stride` de F05 y cita de 2.2 (Despliegue, probable)**: la razón «misma zona» no pesa porque la zona INV es `no_confiable` y el boletín es un feed externo. Rehacer la razón sobre el origen externo y el riesgo residual, y cambiar «recomienda suscribirse» por «da como ejemplo suscribirse» (SP 800-40 Rev. 4, 2.2, «might subscribe»).
6. **Clasificación de F04 (ambos, posible)**: F04 lleva `actor_ref` y `aprobador_ref` pero se clasifica «interno», mientras F06 y F08 con identidad figuran «identidad». Confirmar el criterio o reclasificar.

</details>

<details>
<summary>Details</summary>

## Citas contrastadas contra el texto de SP 800-40 Rev. 4, 800-123, 800-128 y 800-70 Rev. 4

Comparé con los PDF extraídos en `_rvtmp/ola5/` las cláusulas de ambos patrones y las secciones citadas. Quedan sostenidas: canarios y despliegue por fases (3.5.1), el canario de emergencia «de minutos a horas» (3.5.2), forzar la instalación tras un período de gracia, directo o indirecto (3.5.1), autenticidad e integridad antes de probar o instalar (2.3.1 y 2.3.2), el monitoreo de desinstalación, restauración desde respaldo y estado de fábrica (2.3.4), BOD 22-01 y las dos semanas (3.5), la restricción de reinicio mensual (3.2), la raíz sin acceso de red solo si no hay administración remota (800-123, 4.2.2), la lista de servicios con FTP y Telnet y la preferencia de quitar sobre deshabilitar (4.2.1), el servidor de prueba (6.2.3), reversión y versiones anteriores (800-128, 3.1.1 y 2.3.7), desviaciones (3.1.1), la estrategia de monitoreo según tolerancia al riesgo (3.1.1), y respaldo y documentación de desviaciones (800-70, 4.3 y 4.4). Los verbos «deberían/should» se conservan y las coberturas parciales («la publicación no fija plazo», «no nombra un retest», «no menciona la firma») coinciden con el texto. No encontré comillas sobre paráfrasis.

La página de csrc.nist.gov de SP 800-70 Rev. 4 confirma que está retirada y reemplazada por la Rev. 5, como declaran las cláusulas. Las cláusulas de SP 800-53 coinciden con el catálogo OSCAL en CM-14, CM-6(2), SI-7(15), SI-2(2), SI-2(3), CM-3(2), AC-6(2) y CA-7, y AC-6(2) declara que no habla de la raíz directa. nvlpubs.nist.gov se declara «host no registrado» en la ficha, en la sección de citas y en cada cláusula. El enlace a creativecommons.org para la licencia de OSA tampoco está en `sources.json` y no se declara; la ola 4 hace lo mismo, así que no lo cuento como defecto de esta tanda.

Una sola frase supera a su fuente. En «Flujos sin análisis STRIDE» de Despliegue, el README afirma que SP 800-40 «solo recomienda suscribirse a fuentes de vulnerabilidades (sección 2.2)». El texto dice «your organization might subscribe to vulnerability feeds», un ejemplo dentro de la descripción del ciclo de vida, no una recomendación.

## Excepciones sin aprobador en el modelo de Hardening

El parámetro «Excepción aprobada y con motivo» y el caso V08 exigen aprobador distinto del solicitante. En `op_excepcion` la regla es `if self.h["exception_approver_must_differ"] and apr == sol`. Con `apr` en None y `sol` igual a «ana» la comparación da falso y la excepción se registra. Lo ejecuté sobre el simulador: `excepcion` sin `aprobador` devuelve `200 excepcion_registrada`. V08 prueba sin motivo, autoaprobada y completa, pero no «sin aprobador», así que `pytest` pasa con el defecto. Compárese con `op_solicitar` de Despliegue, que sí rechaza la ausencia con 409. El fallo está en un modelo y no en un producto, pero el patrón existe para fijar esa regla y el caso no la cubre. Una excepción de seguridad sin aprobador es exactamente lo que el control evita.

## Ruta de emergencia y ventana de mantenimiento en Despliegue controlado

Tres textos dicen cosas distintas. La ficha y «La idea» dicen que el despliegue va «siempre dentro de la ventana aprobada» y el recorrido dice que solo se amplía si la hora cae en la ventana. El riesgo del parámetro de emergencia dice que acelera «el calendario y la ventana». En `op_ampliar` la ventana se evalúa solo con `not emergencia`; ejecuté `ampliar(emergencia=True, minutos_observados=30, hora="13:00")` con canario verde y aprobación y devolvió 200. V12 usa justamente esa hora y espera 200, de modo que la omisión está fijada por la prueba, pero sin que ningún criterio o texto de caso la nombre. V10 solo cubre la ruta rutinaria.

La decisión de omitir la ventana en emergencia es defendible (SP 800-40 Rev. 4 dice «calendario muy acelerado»), pero es una decisión del patrón que acepta reiniciar servicios en horario productivo, justo el riesgo de V10. Ni «Operación y escenarios de fallo» ni «Riesgo residual y límites» la mencionan. Falta declararla en el README, en el caso y en el riesgo residual, o cerrarla.

## STRIDE por flujo y flujos sin STRIDE

La decisión por flujo es coherente en general. Los flujos que cruzan zona (F01, F02, F07, F08 y F09 de Despliegue; F01, F06, F07, F08 y F09 de Hardening) y los que llevan identidad o decisión (F06 y F08) tienen filas con parámetro y caso, y el audit y la medición no reportan filas sin caso ni incoherencias. Hardening declara «Ninguno» sin `sin_stride`, con una razón por flujo. Despliegue declara F05 con razón y riesgo residual.

Dos reparos. Primero, la razón de F05 dice «dos nodos de la misma zona», pero la zona INV es de tipo `no_confiable` y el nodo BOL representa un boletín externo, así que el argumento de zona no descarta la amenaza. El riesgo residual sí está bien dicho (priorización desviada); conviene apoyar la razón en que el boletín no instala nada y la acción se decide en F01 y F06.

Segundo, varias letras STRIDE no describen el mecanismo. «Vulnerabilidades sin parchear por demasiado tiempo» (V03) y «Un host rezagado nunca recibe el parche» (V13) están como Denegación de servicio; no hay agotamiento de un servicio, hay exposición prolongada. «Se declara aplicado un parche que no se instaló» (V04) y «Se da por efectivo un parche que espera un reinicio» (V14) son Repudio por el sentido de «declarar sin prueba», que es un estiramiento. En Hardening, «Un host sin verificar se asume conforme» (V10), «Una diferencia no contemplada se descarta» (V11) y «Un drift queda sin dueño» (V12) también son Repudio. Las amenazas no son inventadas, cada una sale de un riesgo real, pero la etiqueta puede llevar a un lector a buscar el mitigante equivocado.

F04 se clasifica «interno» en ambos patrones aunque su payload incluye `actor_ref` y `aprobador_ref`; F06 y F08 con el mismo tipo de dato se clasifican «identidad» y el README lo justifica solo para ellos.

## Pruebas: qué ejercen y qué no

Las 46 pruebas de Despliegue (más 39 de Hardening) pasan con `env -i` y no dejan archivos. El simulador es un `ThreadingHTTPServer` en 127.0.0.1 con puerto efímero, y una prueba verifica que no escucha en otra dirección. Los «hosts», versiones, firmas y personas son diccionarios y cadenas; no hay `subprocess`, red externa ni escritura en disco. En este dominio eso cumple el requisito de no actuar sobre dispositivos.

Cada criterio se comprueba contra la configuración conforme y contra variantes que relajan un valor (por ejemplo `deployment_ring: all-at-once`, `rollback: none`, `approver_must_differ: false`, `monitor_interval_hours: 720`). Si se revierte un valor de `config.yaml` la prueba falla, y los umbrales numéricos (5 por ciento a 10, 24 horas, 14 días, 7 días) ejercen `politica.json`. Lo que no detectan es un cambio de la lógica del simulador, que está en el mismo archivo y comparte autor con el criterio. Es el mismo enfoque del modelo de la ola 4 y el README lo declara («se comprueba que config.yaml lo active, no que una plataforma real lo tenga»).

En Hardening, V09 le pasa al simulador la bandera `bloquea=True` para indicar que el cambio dejaría sin acceso; el simulador no calcula el bloqueo. La prueba demuestra que la bandera produce el rechazo, no que el patrón detecte un cambio que bloquea. Es un modelo mínimo, aceptable, pero el texto de V09 debería decir que el bloqueo lo declara el caso.

## OSCAL, medición y visor

`build_oscal.py --check` termina en 0. Despliegue tiene 15 controles (ac-5, au-12, au-3, ca-7, cm-14, cm-3, cm-3.2, cm-5, ra-5, si-11, si-2, si-2.2, si-2.3, si-7, si-7.15) y Hardening otros 15 (ac-5, ac-6.2, au-12, au-3, ca-7, cm-2, cm-3, cm-3.2, cm-5, cm-6, cm-6.1, cm-6.2, cm-7, si-11, si-7), que coinciden con los de la etiqueta del diagrama y con las cláusulas de los parámetros; antes tenían 2 y 3. `f02.py audit` no reporta errores estructurales ni enlaces sin resolver, `build_diagramas.py --check` y `build_pruebas.py --check` dan 0 desactualizados. `medir_profundidad.py --brechas` da puntaje 0.0 a ambos, con 0 incoherencias, 0 hosts no registrados sin declarar y OSA enlazado. El visor `Explorar/ATLAS.html` contiene los nuevos controles de ambos patrones.

## Contraste con Open Security Architecture

Las tarjetas SP-038, SP-001 y SP-002 existen en `osa/patterns/`. La correspondencia T-VM-010 con anillos, canario, observación y reversión coincide con el texto de la tarjeta, y el README declara las filas sin correspondencia. No se copia texto largo.

</details>

<details>
<summary>File map</summary>

Despliegue controlado y retest (`05. Dispositivos y Endpoints/Gestión de Parches/Patrones/Despliegue controlado y retest/`):
- `README.md`, `Validacion.md`: reescritos con flujos, parámetros, citas contrastadas, STRIDE, riesgo residual.
- `arquitectura.json`, `diagrama.json`: 9 flujos, F05 con `sin_stride`, 18 controles y 15 fundamentos.
- `parametros.json`, `casos.json`, `config.yaml`, `politica.json`: 18 parámetros y casos, valores de laboratorio y reglas.
- `pruebas/test_despliegue_simulado.py`: simulador en 127.0.0.1 con 18 criterios y variantes.

Baseline de sistema operativo con verificación de drift (`05. Dispositivos y Endpoints/Hardening/Patrones/Baseline de sistema operativo con verificación de drift/`):
- los mismos ocho archivos documentales y de configuración, con 9 flujos, 16 parámetros y 16 casos.
- `pruebas/test_baseline_simulado.py`: simulador en 127.0.0.1 con 16 criterios y variantes.

Derivados: `.atlas/oscal/atlas-component-definition.json` y `Explorar/ATLAS.html`.

Diff completo: `git diff e4792aa 4590b74` en `/projects/sandbox/atlas-wt/ola-05-endpoints`.

</details>
