# Tanda 2 de la ola 7, dominio 02. Personas y Concientización: Intervención proporcional con revisión humana y Simulación autorizada y reporte seguro (v1)

La tanda sube dos patrones a 15 y 16 parámetros y casos, con 9 y 13 flujos, STRIDE con mitigación, parámetro y caso V## en todos los flujos, un simulador en 127.0.0.1 por patrón (`pruebas/test_*_simulado.py`) y `politica.json`. El commit `bba08de` atiende las dos observaciones de la tanda 1 (criterio STRIDE de F08 y tope de 24 horas) y el visor `Explorar/ATLAS.html` ya está commiteado. Contrasté contra el catálogo OSCAL 5.2.0 local (PS-8, PM-12, AU-3, SI-11, SI-12(1), SI-12(3), AT-4, AT-2(1), AT-2(3), IR-4(6), IR-6, PT-3, PT-5, AC-5, AC-6, CA-2(1)), el texto de SP 800-50 Rev. 1 (2.7.2), el texto de TN 2276, el art. 22 de gdpr-info.eu y las tarjetas OSA SP-014 y SP-037. Las citas de 800-53, el art. 22 y TN 2276 se sostienen. Pasan 79 y 82 pruebas bajo `env -i`, y `f02 audit`, `build_diagramas`, `build_pruebas`, `build_oscal --check`, las pruebas de `.atlas/feature-02` y `.atlas/visual` (53) y las de `retrieval` (11) salen limpias. Los IDs previos (flujos, parámetros, V01 a V04) se conservan con los mismos títulos y parámetros.

Watch for: (1) Simulación convierte «es importante informar» de SP 800-50 Rev. 1 en «se debe informar» y «debe informarse», lo que cambia el peso del texto fuente; confirmed. (2) En Simulación, la amenaza de repudio de F04 (no se puede demostrar qué decisión se tomó) cita el parámetro «Datos excluidos del registro», que trata de otra cosa, y los campos del evento no tienen parámetro; quitar `timestamp`, `policy_version` u `object_ref` de `audit.fields` no rompe ninguna prueba; confirmed. (3) En Intervención, el umbral de dos evidencias vive solo en el simulador (`evidencias < 2`) y en el README, no en `config.yaml`; confirmed.

**Verdict**: NEEDS_CHANGES

## High-level view

Intervención proporcional separa tres decisiones humanas: quien corrobora, quien revisa y decide de una lista cerrada, y la persona que impugna. El análisis STRIDE cubre los nueve flujos y el README justifica que F06 y F02, que ocurren dentro de una misma zona, lleven STRIDE por ser decisiones sobre una persona, con lo que el criterio queda alineado con lo que se pidió en la tanda 1. Las citas de PS-8, PM-12, IR-4(6) y del art. 22 declaran su cobertura parcial y bajan a hipótesis lo que ninguna fuente respalda.

Simulación autorizada cubre cohorte aprobada, plantilla sin captura de credenciales, aprobación independiente, aviso del programa, reenvío de reportes reales y uso no punitivo. Es el patrón con más texto tomado de SP 800-50 Rev. 1, y ahí aparece el cambio de peso de «debe». La trazabilidad del registro de eventos quedó más débil que en Intervención.

Las pruebas de ambos patrones comprueban un modelo escrito dentro del propio test, alimentado por `config.yaml`. Mutar cada valor de `config.yaml` mata casi todo, con las excepciones que se listan abajo. Los dos patrones no envían correo ni mensajes, usan nombres sintéticos y `ProxyHandler({})`.

<details>
<summary>Issues (6)</summary>

1. **«Debe informarse» sin respaldo en la fuente (confirmed)** : SP 800-50 Rev. 1 2.7.2 dice «it is important to tell employees» y «should not be punitive». En Simulación, `parametros.json` (líneas 268 y 304) y las filas «Uso no punitivo» y «Aviso del programa» del README (líneas 548 y 550, 574) dicen «se debe informar» o «debe informarse». Cambiar a «es importante informar» o «se recomienda informar» en el README y en `parametros.json`, y volver a correr `f02.py refresh --apply`.
2. **Repudio de F04 con parámetro equivocado (confirmed)** : en Simulación, la fila F04 «No se puede demostrar qué decisión se tomó y por qué» cita «Datos excluidos del registro» (V04), que verifica la exclusión de credenciales. Intervención ya separó este caso en «Campos del evento de decisión» (V12). Agregar un parámetro de campos del evento (ID nuevo, sin tocar los existentes) o citar el que corresponda, y moverle el caso.
3. **Campos del evento sin cobertura en Simulación (confirmed)** : quitar `timestamp`, `policy_version` y `object_ref` de `audit.fields` en `config.yaml` deja las 82 pruebas en verde. Agregar una verificación del conjunto completo de campos, como la de Intervención, donde quitar cualquier campo falla.
4. **Umbral de dos evidencias fuera de la configuración (confirmed)** : en Intervención, el README lo declara hipótesis de laboratorio junto a los valores de `config.yaml`, pero la clave no existe (solo `human_review: required`) y el `2` está fijo en el simulador. Agregar `humanrisk.min_evidence: 2` a `config.yaml`, a `politica.json` y al parámetro de V06, o dejar de presentarlo como valor de configuración.
5. **Valor de parámetro preexistente cambiado sin registro (confirmed)** : en Simulación, el valor de «Datos excluidos del registro» pasó de «credenciales y tokens» a «credenciales, tokens y contenido de sesión». `config.yaml` ya traía `session_contents`, y el cambio es coherente, pero el README no lo registra como cambio de un valor existente. Mencionarlo en «Filas reasignadas y nuevas» o en la nota del patrón.
6. **STRIDE D en F13 y F10 estirado (possible)** : las dos filas de denegación de servicio de Simulación (ejercicio en marcha durante un incidente real, reporte real que no llega) usan D en sentido amplio, y el README lo declara. Revisar si es más claro etiquetar F13 como T o E. Confirmar con el criterio de ADR-002; no lo contrasté contra el ADR completo.

</details>

<details>
<summary>Details</summary>

## «Debe informarse» frente a «es importante informar» en Simulación

El texto de 2.7.2 de SP 800-50 Rev. 1 que se leyó en el PDF dice que el equipo legal «should be included» en el diseño y la revisión, que «it is important to tell employees» que se hacen ejercicios de forma aleatoria y que los resultados guían el aprendizaje, y que estas actividades «should not be punitive». Las cláusulas de «Revisión legal» («debería participar») y «Uso no punitivo» («no deberían ser punitivas») conservan el peso de SHOULD. La segunda mitad de la cláusula de «Uso no punitivo» y la de «Aviso del programa» lo suben a «debe informarse» y «se debe informar», que se lee como MUST. La regla de la ola pide conservar MUST y SHOULD, y las filas dicen además «cláusula contrastada con la fuente». La corrección es de redacción, no de contenido, pero toca un campo regenerable (`parametros.json`), así que hay que rehacer los bloques `<!-- atlas:parametros -->`. Confianza: confirmed, contra `sp50.txt` líneas 1443 a 1447.

## Trazabilidad del registro de eventos en Simulación

Intervención separa «Respuesta mínima al origen» (V11), «Campos del evento de decisión» (V12) y «Datos excluidos del registro» (V04), cada uno con su amenaza. Simulación tiene el mismo `audit.fields` de nueve campos en `config.yaml` y la misma `response.detail`, pero solo dos parámetros (V04 y V16). La fila de repudio de F04 mitiga con «evento correlacionado por decisión» y cita V04, cuyo criterio habla de que no hay credenciales ni tokens en el evento. El caso no falla si el evento pierde `timestamp`, `policy_version` u `object_ref`. En mi mutación, quitar esos tres campos dejó todo en verde (`audit.fields` posiciones 0, 5 y 7); quitar `correlation_id`, `subject_ref`, `decision`, `reason_code`, `operation` o `approver_ref` sí falló. En Intervención, quitar cualquiera de los nueve campos falla. Es una asimetría entre los dos patrones de la misma tanda, y la misma fila ya había sido corregida en uno.

## Umbral de dos evidencias fuera de `config.yaml` en Intervención

El README lista «la exigencia de dos evidencias» entre los valores de laboratorio de `config.yaml`, y la tabla de riesgos escribe «al menos dos evidencias independientes». `config.yaml` solo tiene `human_review: required`. El simulador compara `b.get("evidencias", 0) < 2` con el 2 fijo. Un lector que quiera cambiar el umbral no tiene dónde hacerlo, y `politica.json` no puede vigilarlo. Hay un efecto menor: la hipótesis de PM-12 que respalda la corroboración queda con un número que no se puede configurar. Confianza: confirmed (grep de `evidenc` en `config.yaml` y `politica.json` no devuelve nada).

## Valor preexistente cambiado en Simulación

«Datos excluidos del registro» valía «credenciales y tokens» en la base. Ahora vale «credenciales, tokens y contenido de sesión». El `config.yaml` de la base ya excluía `session_contents`, así que el valor nuevo describe lo que ya se configuraba. El ID y el nombre del parámetro se conservan. Solo falta decir que el valor se ajustó.

## Lo que se contrastó y se sostiene

Las cláusulas de 800-53 siguen el texto del catálogo local: PS-8 (proceso formal de sanciones, consulta a asesoría jurídica), PM-12 (la guía advierte preocupaciones significativas de privacidad al usar registros de recursos humanos y pide participación legal), AU-3 (guía sobre información de personas en los registros), SI-11 (la información personal entre lo explotable), IR-4(6), PT-5, AT-4, AT-2(1) («no-notice»), AT-2(3), IR-6, CA-2(1), AC-5 y AC-6, todas con cobertura parcial declarada donde corresponde. El art. 22(3) de gdpr-info.eu coincide con la paráfrasis («points (a) and (c) of paragraph 2», derecho a intervención humana, a expresar el punto de vista y a impugnar), y la cláusula declara «fuente no registrada» y «transcripción no oficial». Las cláusulas de SP 800-50 Rev. 1 también declaran `nvlpubs.nist.gov` como no registrado. La licencia del Phish Scale coincide con TN 2276 («free to use for academic purposes», licencia para uso comercial). El PS-4 retirado de Intervención y el AT-2(3) retirado de «Captura de credenciales» son retiros correctos. Las tarjetas OSA SP-014 (T-AT-001, T-AT-002, T-AT-008, T-AT-010) y SP-037 (T-PUM-005) tienen los controles que el README cita.

## Criterio STRIDE en flujos de una misma zona

Ninguno de los dos patrones deja flujos sin STRIDE y ambos lo justifican. Intervención nombra F06 y F02 como decisiones humanas dentro de una misma zona, y el comentario sobre F08 de la tanda 1 se resolvió con el criterio explícito. En Simulación, F09 (aviso entre personas de una misma zona) se incluye por obligación de transparencia, dicho en el README. Todas las amenazas se atan a una situación concreta del patrón. La única que se estira es D en F10 y F13 (Issue 6), que el README declara.

## Pruebas: qué falla y qué no

Los simuladores solo escuchan en 127.0.0.1, usan `ProxyHandler({})`, nombres sintéticos («Persona Sintetica Uno») y no envían nada. Corrí una mutación por valor de `config.yaml` en copias fuera del repo (69 mutaciones entre los dos patrones). En ambos patrones sobreviven `status`, `authority` y `environment`, que no gobiernan nada. Las mutaciones que agregan un elemento a `audit.fields` o `audit.exclude` también sobreviven, lo cual es esperable porque no relajan la regla. El resto de las mutaciones, incluida cada entrada de `allowed_actions`, cada exclusión del registro y cada valor numérico, mata alguna prueba, salvo los tres campos de Simulación ya descritos. Queda una limitación que los dos patrones declaran: el simulador vive en el test, así que revertir el código del patrón no tiene sentido; lo que se revierte es el valor de `config.yaml`.

Casos no cubiertos que el README declara manuales: la detección real de señales, la verificación de identidad de la persona, la aplicación real de la medida técnica (Intervención); el envío real, la firma del mensaje y el cruce de agregados solapados (Simulación).

## Coherencia entre artefactos

Todos los parámetros tienen caso y todos los casos aparecen en alguna fila STRIDE. Los criterios de `casos.json` aparecen textuales en `Validacion.md`. `modo` es `parcial` en todos, y el estado dice «propuesto, sintético, no ejecutado». Los controles de la etiqueta del diagrama (14 por patrón) coinciden con los del OSCAL regenerado, y `PS-4` salió de Intervención. El visor se regeneró y `retrieval/test_viewer.py` pasa. Los em dashes que aparecen en `README.md`, `Validacion.md` y `Baseline.md` son de plantillas del generador, no de la tanda.

</details>

<details>
<summary>File map</summary>

Rutas bajo `02. Personas y Concientización/`. Diff completo: `git diff 817e2ea..293250b` en la rama `ola-02-personas`.

- `Laboratorio de hardening con rúbrica/` y `Escalamiento de hallazgo de producto/` (`bba08de`): criterio STRIDE de F08 y tope de 24 horas en README, `Validacion.md` y `casos.json`.
- `Riesgo Humano/Patrones/Intervención proporcional con revisión humana/` (`446bead`): README, `Validacion.md`, `Baseline.md`, `parametros.json`, `casos.json`, `arquitectura.json`, `diagrama.json`, `config.yaml`, `contrato.json`, `politica.json`, `pruebas/test_intervencion_simulado.py`.
- `Concientización/Patrones/Simulación autorizada y reporte seguro/` (`50a6011`): los mismos artefactos con `pruebas/test_simulacion_simulado.py`.
- `.atlas/oscal/atlas-component-definition.json` (`3b4096e`, `62b5db3`): controles NIST Rev.5 de los dos patrones.
- `Explorar/ATLAS.html` (`293250b`): visor regenerado.

</details>
