# Ola 7, dominio 02. Personas y Concientización: elevación de cuatro patrones al rigor ADR-002 a ADR-010 y correcciones de la tanda 2 (v1)

La rama `ola-02-personas` (`817e2ea..50bc11a`) sube cuatro patrones (Laboratorio de hardening con rúbrica, Escalamiento de hallazgo de producto, Intervención proporcional con revisión humana, Simulación autorizada y reporte seguro) a 16, 15, 15 y 17 parámetros y casos, con STRIDE con mitigación, parámetro y caso V## en todos los flujos salvo F07 de Escalamiento (`sin_stride` justificado), un simulador en 127.0.0.1 por patrón y `politica.json`. Los cuatro commits de corrección de la tanda 2 resuelven las seis observaciones de la reseña previa en lo que tocan (cinco resueltas, una "possible" que se dejó como estaba y está declarada). Las verificaciones mecánicas salen limpias: `f02.py audit` sin errores estructurales ni enlaces rotos, `build_diagramas`, `build_pruebas` y `build_oscal --check` con 0 desactualizados, 94, 80, 82 y 77 pruebas bajo `env -i`, 53 pruebas de `.atlas/feature-02` y `.atlas/visual`, y `refresh --apply` sobre una copia del HEAD no cambia `Explorar/ATLAS.html` ni ningún otro archivo versionado. El árbol está limpio.

Watch for: (1) el fix del umbral de evidencias de Intervención agregó `humanrisk.min_evidence: 2` a `config.yaml` y `politica.json`, pero `Baseline.md` y `contrato.json` del mismo patrón no lo incluyen, aunque `Baseline.md` declara que se deriva de `config.yaml`; confirmed. (2) `contrato.json` de Laboratorio conserva el criterio de V11 sin el tope de 24 horas que `bba08de` agregó a `casos.json` y `Validacion.md`; confirmed. (3) Faltan las notas por patrón de la tanda 1 (Laboratorio y Escalamiento) y FEAT-002 y FEAT-004 siguen en `pending`; confirmed.

**Verdict**: NEEDS_CHANGES

## High-level view

Los cuatro patrones comparten el mismo modelo: un simulador HTTP en 127.0.0.1 con nombres sintéticos y `ProxyHandler({})` que lee `config.yaml`, y variantes defectuosas por cada valor relajado. Ninguna prueba envía correo ni mensajes ni toca datos de personas reales, y todos los servidores ligan a `("127.0.0.1", 0)`.

Las correcciones de la tanda 2 cierran lo importante. Simulación suma el parámetro «Campos del evento de decisión» (V17), y la prueba quita cada uno de los nueve campos de `audit.fields` y falla en todos. Intervención lleva el mínimo de dos evidencias a la configuración y a la política, y el simulador lo lee de `config.yaml`. El texto de SP 800-50 Rev. 1 vuelve a «es importante informar» y el cambio de valor de «Datos excluidos del registro» queda registrado en «Filas reasignadas y nuevas».

El defecto restante es de coherencia entre artefactos derivados a mano: dos fixes tocaron `config.yaml` o `casos.json` sin llegar a `Baseline.md` y `contrato.json`. Es el mismo tipo de desvío que las olas 4 a 6 corrigieron en sus revisiones globales. Además, el cierre administrativo de la ola (notas de tanda 1, estado de FEAT, evidencia de revisiones) no está hecho.

<details>
<summary>Issues (5)</summary>

1. **`min_evidence` ausente de Baseline.md y contrato.json de Intervención (confirmed)**: `config.yaml:13` y `politica.json` tienen `humanrisk.min_evidence: 2`, pero `Baseline.md` (tabla y bloque JSON, `human_review` en la línea 15 y 40) y el bloque de configuración de `contrato.json` (línea 141) no lo listan. Regenerar o editar ambos archivos para que reflejen `config.yaml`, y revisar que ningún otro valor agregado por los fixes haya quedado fuera.
2. **Tope de 24 horas ausente del contrato de Laboratorio (confirmed)**: V11 en `contrato.json` (líneas 214 a 217) termina en «el de 3 horas sigue», mientras `casos.json` y `Validacion.md` agregan «el plazo configurado no supera el tope de 24 horas (valor de laboratorio, hipótesis)». Copiar el criterio completo al `expected` del contrato.
3. **Valor «nueve campos y el aprobador» incoherente con `config.yaml` (confirmed)**: `audit.fields` tiene nueve entradas que ya incluyen `approver_ref`, y la recomendación enumera ocho campos más el aprobador. «Nueve campos y el aprobador» se lee como diez. Cambiar a «nueve campos, con el aprobador cuando lo hay» o equivalente en `parametros.json` (valor) y en las filas del README (líneas 549, 574, 599), y volver a correr `f02.py refresh --apply` si hay bloques derivados.
4. **Notas por patrón de la tanda 1 ausentes (confirmed)**: `ola7/notas/` solo tiene `intervencion-proporcional.md` y `simulacion-autorizada.md`. Escribir las de Laboratorio de hardening y Escalamiento (qué había, qué quedó, fuentes leídas y no leídas, hipótesis abiertas, fuentes propuestas, dependencia con el dominio 11).
5. **Cierre administrativo pendiente (confirmed)**: FEAT-002 (tanda 1) y FEAT-004 (cierre) siguen en `pending`, aunque los commits de la tanda 1 existen, y no hay `.atlas/decisiones/evidencia/ola-02/revisiones/` con README que indique la reseña aprobada. Actualizar status y findings de FEAT-002, y crear la evidencia al aprobarse esta revisión.

</details>

<details>
<summary>Details</summary>

## Resolución de las seis observaciones de la tanda 2

La observación del peso de «debe informarse» queda resuelta en `parametros.json` y en el README: ya no aparece «debe informar» ni «se debe informar» en Simulación, y las dos cláusulas dicen «es importante informar», con la cobertura parcial y la declaración de `nvlpubs.nist.gov` como fuente no registrada intactas. Las de «Revisión legal» y «Uso no punitivo» siguen en el peso de SHOULD.

La asimetría de trazabilidad entre Intervención y Simulación se cerró con un parámetro nuevo en lugar de reasignar uno existente, que es lo que se pidió: «Campos del evento de decisión» cita AU-3 y AU-12 con cobertura parcial declarada, tiene caso V17, aparece en la fila de repudio de F04, en `diagrama.json`, `contrato.json`, `casos.json`, `Validacion.md`, README (tabla de parámetros, de hipótesis y de componentes) y en una regla nueva de `politica.json`. El criterio de V17 en el simulador exige el conjunto completo menos `subject_ref` en la aprobación y menos `approver_ref` en los envíos, y trae una variante defectuosa por cada campo de `audit.fields` (nueve), con lo que la mutación que antes sobrevivía (quitar `timestamp`, `policy_version` u `object_ref`) ahora falla. Los IDs V01 a V16 y sus títulos se conservan.

El umbral de dos evidencias pasó a `humanrisk.min_evidence`, el simulador lo lee de `config.yaml`, y V06 tiene dos variantes defectuosas nuevas (1 y 3). El valor del parámetro cambió a «obligatoria, con al menos dos evidencias», registrado en el README. Hay una asimetría menor que no bloquea: `politica.json` usa el operador `ge`, de modo que 3 pasa la política, mientras la prueba trata 3 como defectuoso (el criterio de V06 acepta dos evidencias). Es coherente con que el valor de laboratorio sea exactamente 2, pero la política es más laxa que la prueba (likely, no bloquea).

El cambio de valor de «Datos excluidos del registro» quedó explicado en el README («se ajustó al `audit.exclude` de `config.yaml`, que ya excluía `session_contents`»). La observación 6 (D en F13 y F10 de Simulación) no cambió; sigue siendo "possible" y no la tomo como bloqueante.

## Baseline.md y contrato.json que no siguen a config.yaml

`Baseline.md` de Intervención se presenta como derivado de `config.yaml` y repite sus claves en una tabla y en un bloque JSON. Tras `7213c71`, `config.yaml` tiene `min_evidence: 2` y esos dos lugares no. El bloque de configuración de `contrato.json` (el que contiene `human_review`) tampoco. Un lector que use el contrato o el baseline como fuente de valores recomendados no verá el umbral, y es justo el valor que se pidió volver visible. Ninguna herramienta lo detecta: `build_pruebas --check` y `build_oscal --check` no miran `Baseline.md`, y `f02 refresh --apply` no lo regenera (lo verifiqué sobre una copia del HEAD). Por eso la revisión global de la ola 6 pidió comprobarlo a mano.

En Laboratorio, el commit `bba08de` corrigió `README.md`, `Validacion.md` y `casos.json` para incorporar el tope de 24 horas, pero no `contrato.json`. El criterio de V11 del contrato es el anterior. El resto de los contratos de los cuatro patrones coincide con `casos.json` caso por caso (17, 16, 15 y 15 IDs, mismos criterios). Todo `criterio` de `casos.json` aparece textual en `Validacion.md`.

## Texto del valor de «Campos del evento de decisión»

El valor `nueve campos y el aprobador` (parametros.json, README líneas 549, 574 y 599) cuenta mal. `config.yaml` tiene exactamente nueve campos y el noveno es `approver_ref`; la recomendación enumera ocho (sello de tiempo, correlación, referencia seudónima, decisión, motivo, versión de política, operación, objeto) y el aprobador cuando existe. Es un error de redacción, no de comportamiento: la prueba y la política exigen los nueve.

## Cumplimiento de ADR-002 a ADR-010 en el conjunto

STRIDE: los cuatro patrones asocian a cada fila amenaza, mitigación, parámetro y caso existente, y todo caso aparece en alguna fila y todo parámetro tiene caso. Solo F07 de Escalamiento va `sin_stride`, con razón y riesgo residual en el README. Parámetros y casos superan el mínimo de 12 (16, 15, 15 y 17 con 11, 10, 7 y 7 hipótesis declaradas, respectivamente, y 16, 15, 15 y 17 casos). Todos los casos son `parcial` y se declaran "propuesto, sintético, no ejecutado".

Citas: las cláusulas con «contrastada» sobre SP 800-50 Rev. 1, SP 800-181 Rev. 1 y gdpr-info.eu declaran el host no registrado; en Laboratorio lo hacen con la fórmula «host no registrado en sources.json» y no con «fuente no registrada» literal. Es una variación de redacción que no cambia la declaración, pero si se quiere un único criterio textual convendría unificarla (possible, no incluido en la lista).

Seguridad de las pruebas: los cuatro simuladores ligan a `("127.0.0.1", 0)`, usan opener con `ProxyHandler({})` y las pruebas de Simulación fijan `HTTP_PROXY` a una dirección inalcanzable para demostrar que se ignora. No hay envíos reales, hosts externos ni direcciones de correo en los archivos de pruebas.

OSCAL: cada patrón tiene su componente con 14, 15, 14 y 11 controles implementados (Simulación, Laboratorio, Intervención y Escalamiento). Los controles de la etiqueta del diagrama aparecen todos en el OSCAL (las mejoras de control con la forma `sa-3.2`, `ca-2.1`, `ir-4.6`). `PS-4` salió de Intervención. El visor `Explorar/ATLAS.html` es idéntico byte a byte al que regenera `refresh --apply` sobre el HEAD, y `.atlas/feature-02/derived/` no está versionado.

Los em dashes que aparecen en las líneas agregadas (22) son de las etiquetas generadas por las plantillas de diagrama (por ejemplo «1 · Autorizar, ¿A quién se simula…»), no de texto escrito para la ola.

## Cierre administrativo de la ola

Las reglas de la ola piden notas por patrón, estado de FEAT y evidencia de revisiones. Para la tanda 2 hay notas con una sección «Correcciones de la reseña de la tanda 2», pero la nota de Simulación abre con «16 parámetros y 16 casos (V01 a V16)» y la sección de correcciones dice 17; conviene corregir la línea inicial para que no contradiga el estado final (confirmed, menor). Para la tanda 1 no hay notas, FEAT-002 y FEAT-004 están en `pending` y `.atlas/decisiones/evidencia/ola-02/` no existe. Esto no afecta al código del repo, pero impide cerrar la ola.

</details>

<details>
<summary>File map</summary>

Rutas bajo `02. Personas y Concientización/`. Diff completo: `git diff 817e2ea..HEAD` en la rama `ola-02-personas` (46 archivos, 8534 inserciones, 906 eliminaciones).

- `Formación Técnica/Patrones/Laboratorio de hardening con rúbrica/` (`18c0f7e`, `bba08de`): README, Validacion, Baseline, parametros, casos, arquitectura, diagrama, config, contrato, politica, `pruebas/test_laboratorio_simulado.py`.
- `Security Champions/Patrones/Escalamiento de hallazgo de producto/` (`3df145c`, `3785367`, `bba08de`): los mismos artefactos con `pruebas/test_escalamiento_simulado.py`.
- `Riesgo Humano/Patrones/Intervención proporcional con revisión humana/` (`446bead`, `7213c71`): los mismos artefactos con `pruebas/test_intervencion_simulado.py`; `min_evidence` en `config.yaml`, `politica.json`, parámetro, README y simulador.
- `Concientización/Patrones/Simulación autorizada y reporte seguro/` (`50a6011`, `4d3698c`): los mismos artefactos con `pruebas/test_simulacion_simulado.py`; V17 y parámetro de campos del evento.
- `.atlas/oscal/atlas-component-definition.json` (`0ef6431`, `3b4096e`, `62b5db3`, `213d238`): controles NIST Rev.5 de los cuatro patrones.
- `Explorar/ATLAS.html` (`293250b`, `50bc11a`): visor regenerado.

</details>

**Verdict**: NEEDS_CHANGES
