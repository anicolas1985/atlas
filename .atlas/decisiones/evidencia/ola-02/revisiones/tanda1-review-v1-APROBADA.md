# Tanda 1 de la ola 7, dominio 02. Personas y Concientización: Laboratorio de hardening con rúbrica y Escalamiento de hallazgo de producto (v1)

La tanda sube dos patrones a 16 y 15 parámetros y casos, con 9 flujos cada uno, STRIDE con mitigación, parámetro y caso V##, un simulador en 127.0.0.1 por patrón (`pruebas/test_*_simulado.py`) y `politica.json`. Los IDs previos se conservan. Contrasté contra el texto real SP 800-50 Rev. 1 (2.4.1, 2.7.2, 3.1.2.4, 3.2.1.1 y glosario), SP 800-181 Rev. 1 (2.3 y 3.3), el catálogo OSCAL 5.2.0 local de SP 800-53 (SA-3(2), SI-12(2), AT-4, AC-5, RA-7, CA-2(1), PM-9) y las tres páginas de la OWASP Security Champions Guide en GitHub. Las citas se sostienen, con "debe" conservado y hosts no registrados declarados. Pasan 80 y 77 pruebas bajo `env -i`, el audit de f02, `build_diagramas`, `build_pruebas` y `build_oscal --check` salen limpios, y mutar cada valor de `config.yaml` (29 por patrón) solo deja vivos `status`, `authority` y `environment`.

Watch for: (1) el criterio de STRIDE en flujos dentro de una misma zona se aplica de forma desigual: el flujo F08 de Escalamiento lleva STRIDE y su espejo F07 va `sin_stride`, y F08 no figura en el criterio del README; likely. (2) `lab_max_hours` se acota a 24 horas en la prueba (`MAX_PLAZO_H`) y ese tope no aparece en README, `casos.json` ni `parametros.json`; confirmed. (3) `Explorar/ATLAS.html` está modificado en el worktree y sin commitear; confirmed.

**Verdict**: APPROVED

## High-level view

Laboratorio de hardening cubre aislamiento de red, datos sintéticos, imagen por digest, rúbrica versionada, evaluación independiente y el registro de formación como dato personal de empleados (acceso mínimo, retención, corrección con segunda revisión). Las citas más débiles bajan a hipótesis de laboratorio y las que se sostienen (SA-3(2), SI-12(2), SP 800-50 2.4.1) dicen qué cubren y qué no.

Escalamiento de hallazgo de producto separa tres poderes: el champion escala, la arquitectura fija severidad y la autoridad delegada acepta con motivo y vencimiento, y el cierre exige un retest de otra persona. La cita de OWASP sobre el mandato del champion se declara como discrepancia con el patrón, que no le da la aceptación de riesgos. Las citas anteriores de PM-15 y SA-11 para la ruta de escalamiento se retiraron y quedó hipótesis.

El único punto de criterio discutible es qué flujos de una misma zona llevan STRIDE. Las pruebas son simuladores en memoria y 127.0.0.1 con `ProxyHandler({})`, sin correo ni mensajería ni datos personales, y el estado "propuesto, sintético, no ejecutado" se mantiene en los documentos.

<details>
<summary>Issues (3)</summary>

1. **STRIDE en flujos de una misma zona (likely)** : en Escalamiento, F08 (retest hacia backlog, ambos en "Backlog y verificación") lleva STRIDE y F07 (backlog hacia retest, misma zona) va `sin_stride`; F08 no figura en el "Criterio" del README. En Laboratorio, F05 (instructor hacia imagen, misma zona) y F08 (evaluador hacia rúbrica, misma zona) se justifican como "administrativos". Agregar F08 al criterio con su razón (el resultado del retest decide el cierre) o pasar F08 a `sin_stride` con riesgo residual, y justificar F08 de Laboratorio por integridad de la rúbrica, no por flujo administrativo.
2. **Tope de 24 horas sin declarar (confirmed)** : `test_laboratorio_simulado.py:44` fija `MAX_PLAZO_H = 24` y la prueba V11 lo exige; README, `casos.json` y `parametros.json` solo mencionan 8 horas (y el tope de 730 días de retención, que sí está declarado). Declarar el tope de 24 horas como valor de laboratorio en el README y en el caso V11, como ya se hace con 730.
3. **Visor sin commitear (confirmed)** : `Explorar/ATLAS.html` figura modificado respecto de HEAD, y la versión del worktree contiene el contenido nuevo («Referencia seudónima del aprendiz») que la de HEAD no tiene. Las reglas piden el commit "regenera el visor" si cambia: commitearlo o descartar el cambio antes del PR.

</details>

<details>
<summary>Details</summary>

## Criterio de STRIDE en flujos internos

Escalamiento declara un solo flujo `sin_stride`, F07, con razón completa y riesgo residual (la orden alterada hace probar otra cosa y no hay caso sobre la orden misma). La razón de F07 dice que no cruza límite, no lleva secretos y no es administrativa, y deriva el análisis a F08. Pero F08 va de `TST` a `C`, dos nodos de la misma zona "Backlog y verificación", sin identidad ni datos sensibles, y lleva dos filas STRIDE (V03 y V13). El "Criterio" del README enumera como analizados los flujos F05, F06, F09 y F02, no F08. La amenaza de F08 es real (se cierra sin verificar, o retesta quien corrigió), así que no se pide quitarla: falta el argumento de por qué ese flujo califica y F07 no. Confianza: likely, porque el criterio de ADR-002 es el que la ola usa y no releí el ADR completo contra cada flujo. F09 (aceptación hacia registro de riesgo, misma zona de identidad) se sostiene como decisión administrativa sobre el riesgo, que el criterio sí declara.

En Laboratorio, F05 (`A` hacia `IMG`, zona instructor) y F08 (`C` hacia `RUB`, zona evaluación) están dentro de una zona. El README los llama "administrativos" ("la publicación de la imagen y la lectura de la rúbrica"). La publicación de la imagen sí es administrativa. La lectura de la rúbrica es una lectura, y lo que la amenaza T sostiene es la integridad de la rúbrica; conviene decirlo así. Sección "Flujos sin análisis STRIDE" dice "Ninguno" con una razón por flujo agregado; es coherente con `arquitectura.json` (9 flujos con STRIDE). Confianza: possible.

## Tope de 24 horas del laboratorio

La prueba V11 pasa solo si `lab_max_hours <= MAX_PLAZO_H` (24) y destruye el laboratorio de 20 horas por plazo. Eso funciona y mata el mutante `8760`. Pero el lector del README ve "8 horas" y "tope de 730" y no sabe que la pasada se rompe con 25 horas. En Escalamiento los topes (10, 180 y 90 días) sí figuran en el README. Confianza: confirmed.

## Contraste de citas

No encontré discrepancias. SP 800-50 Rev. 1: el glosario y 2.7.2 describen el cyber range como entorno seguro («sandbox») con práctica realista, y la cláusula del patrón dice que no exige aislamiento de red; 3.2.1.1 lista tipos de evaluación y métricas; 2.4.1 dice que los registros de formación suelen ser parte de registros de empleo o contrato y pueden vincularse con evaluaciones de desempeño, y que quien administra el programa debe identificar y gestionar esos riesgos. SP 800-181 Rev. 1: 3.3 define la competencia con nombre, descripción, método de evaluación y enunciados, y 2.3 define habilidad como capacidad de una acción observable. OSCAL 5.2.0: SI-12(2) menciona desidentificación y datos sintéticos, SA-3(2) incluye la formación entre los usos de información personal en pruebas, AT-4 no habla de quién lee los registros, AC-5 trata de separar funciones del sistema, CA-2(1) pide evaluadores sin conflicto de interés. OWASP: «Trust your champions» da a los champions el mandato de decidir sobre seguridad dentro del apetito de riesgo y pide dejar claro su rol y mandato, y «Secure management support» dice que cuando chocan las prioridades ganan las formalizadas. Los hosts nvlpubs.nist.gov, owasp.org y github.com se declaran "fuente no registrada" (sources.json solo trae csrc.nist.gov, nist.gov y otros prefijos).

No leí: la página de csrc.nist.gov de SP 800-53 (los patrones también lo dicen), el centro de recursos NICE, el Security Champions Playbook y el RGPD (el README de Laboratorio declara que no lo pudo leer y no lo cita). Tampoco contrasté las tarjetas locales OSA SP-014 y SP-012 más allá de los identificadores citados.

## Visor Explorar/ATLAS.html

`git status` muestra `Explorar/ATLAS.html` modificado (3,27 a 3,34 MB). Su fecha de modificación coincide con la del último commit de la tanda, o sea que lo generó el autor antes de esta revisión, y no lo toqué. La versión de HEAD no contiene «Referencia seudónima del aprendiz» y la del disco sí, así que el visor commiteado está desactualizado frente a los patrones. No es un defecto de los patrones.

</details>

<details>
<summary>File map</summary>

Dos directorios, cada uno con README.md, Validacion.md, Baseline.md, arquitectura.json, casos.json, config.yaml, contrato.json, diagrama.json, parametros.json, politica.json y `pruebas/test_*_simulado.py`, más `.atlas/oscal/atlas-component-definition.json`. Diff completo: `git diff 817e2ea..HEAD`.

- `02. Personas y Concientización/Formación Técnica/Patrones/Laboratorio de hardening con rúbrica/`: 16 parámetros, 16 casos, 9 flujos (todos con STRIDE), 80 pruebas.
- `02. Personas y Concientización/Security Champions/Patrones/Escalamiento de hallazgo de producto/`: 15 parámetros, 15 casos, 9 flujos (F07 `sin_stride`), 77 pruebas.
- `.atlas/oscal/atlas-component-definition.json`: controles de ambos patrones regenerados (15 y 11).

</details>

**Verdict**: APPROVED
