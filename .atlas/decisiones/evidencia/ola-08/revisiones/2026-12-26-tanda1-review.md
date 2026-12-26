# Tanda 1 de la ola 10, dominio 08 Protección de Datos: Envelope encryption, DLP por clasificación y Eliminación por propósito (v1)

Los tres patrones pasan a 15, 13 y 13 parámetros y casos (Envelope tenía 5 parámetros y puntaje de brecha 21,5 según las notas de la tanda), con flujos nuevos (administración de la clave maestra, cambio de reglas, solicitud del titular), filas STRIDE con mitigación, parámetro y caso V##, citas contrastadas, una prueba escrita contra un simulador en 127.0.0.1 por patrón y controles NIST nuevos en el diagrama. Las citas que contrasté contra el catálogo OSCAL 5.2.0 y contra los textos de NIST SP 800-38D, 800-57, 800-88, 800-122 y las hojas de OWASP se sostienen. Los archivos son coherentes entre sí, no falta ningún ID estructural y las pruebas pasan. El defecto es de gobierno de fuentes: cinco parámetros marcados «revisada» se apoyan en la práctica solo en el OWASP Cheat Sheet Series, cuyo uso como fuente sigue abierto en ADR-009, y a diferencia de los patrones del dominio 07 ninguno de los tres README declara esa decisión abierta.

Watch for: (1) **confirmado**, cinco parámetros «revisada» dependen solo de las hojas de OWASP y el README no reporta la decisión abierta de ADR-009 (ver el punto 1 de Issues). (2) **confirmado**, la fila STRIDE F02 de DLP (repudio) cita un parámetro y un caso que prueban el bloqueo y no el registro. (3) **confirmado**, el apartado «Flujos sin análisis STRIDE» de los tres README dice que los flujos restantes «se declaran aquí con su razón», pero no hay ninguno declarado ni `sin_stride` en el JSON. (4) **confirmado**, las citas siguen sin revisión independiente según los README; esta revisión cubre solo la muestra descrita abajo.

**Verdict**: NEEDS_CHANGES

## High-level view

Los tres patrones se elevaron con el mismo método: parámetros nuevos derivados de una amenaza STRIDE, casos V## uno a uno, `config.yaml` con valores que `politica.json` obliga a mantener y un simulador HTTP en 127.0.0.1 con una variante defectuosa por cada valor relajado. Los IDs previos se conservaron y cada parámetro nuevo aparece en una fila STRIDE con su caso.

El fundamento es sólido donde se apoya en NIST. Las cláusulas de SP 800-53 coinciden con el texto del catálogo OSCAL, y las de SP 800-38D, 800-57, 800-88 y 800-122 coinciden con los PDF. Las cláusulas con cobertura parcial lo declaran («Cobertura parcial: ...») y los valores sin respaldo numérico quedan como `hipotesis` (8 en Envelope, 6 en DLP, 6 en Eliminación). El problema está en las hojas de OWASP: tres parámetros de registro y uno de claves se apoyan casi solo en ellas, y el programa todavía no aprobó esa fuente.

El análisis STRIDE se aplicó a todos los flujos, sin ninguna declaración `sin_stride`. Para flujos que tocan claves, datos clasificados, datos personales o administración es defendible. Dos filas quedan flojas (la de repudio de F02 en DLP y una duplicada de suplantación en Eliminación) y el README afirma una declaración de flujos sin STRIDE que no existe.

Las pruebas son solo escritas, sintéticas y locales. Sin red, sin claves ni certificados reales, y con una prueba que impide que el simulador escuche fuera de 127.0.0.1 o use `HTTP_PROXY`. Pasan 76, 65 y 68 casos (209 en total). `build_oscal.py --check` informa 0 desactualizados y `f02.py audit` no da errores estructurales ni enlaces sin resolver.

<details>
<summary>Issues (7)</summary>

1. **OWASP Cheat Sheet Series sin declarar como decisión abierta (confirmado)**: Envelope V04 (material de claves fuera de los registros), V05 (datos excluidos), V07 (clave maestra no exportable), DLP V04 y Eliminación V04 tienen como único apoyo sustantivo una hoja de OWASP (AU-3 y SC-12 declaran cobertura parcial sobre exclusión y exportación). ADR-009 dice que las olas que dependen de esa decisión dejan el valor como hipótesis y lo reportan. Pasá esos cinco a `hipotesis` o agregá en «Riesgo residual y límites» de cada README la nota que usa el dominio 07 («Uso del OWASP Cheat Sheet Series como fuente: decisión abierta», ADR-009) con la lista de parámetros afectados.
2. **Fila STRIDE F02 de DLP con parámetro y caso que no la prueban (confirmado)**: `arquitectura.json`, F02, repudio, «No se puede explicar un bloqueo», mitigación «Regla y decisión registradas», cita «Restringido hacia el exterior denegado» y V01. V01 prueba que se bloquea, no que se registre. La fila equivalente de F04 sí se reasignó a «Campos del evento de decisión» (V11). Reasignar esta a V11 o ajustar la mitigación.
3. **Apartado «Flujos sin análisis STRIDE» incoherente (confirmado)**: Los tres README dicen «Ninguno» y a continuación que los demás flujos «se declaran aquí con su razón». No hay flujos declarados ni campo `sin_stride`. Dejar solo la primera mitad, o declarar con razón los flujos que no cruzan un límite (por ejemplo F03 y F04 donde corresponda).
4. **Suplantación duplicada en Eliminación (confirmado)**: F01 y F08 tienen una fila S sobre «otra persona pide la eliminación» con el mismo parámetro y caso (V05). Conservar la de F08 (el titular entra por ahí) y declarar el motivo, o diferenciar el riesgo de F01 (por ejemplo, un orquestador que acepta una solicitud que no pasó por F08).
5. **Categoría STRIDE discutible en Eliminación F08 (possible)**: «La solicitud queda sin respuesta y vence el plazo legal» está como D (denegación). Es incumplimiento de plazo del responsable, no agotamiento de un servicio. Verificar con el dueño del patrón si se prefiere R o dejarlo como D con la explicación del README.
6. **Texto de F03 copiado entre patrones (confirmado)**: «La respuesta revela por qué falló la validación» se repite en Envelope, DLP y Eliminación. En DLP y Eliminación no hay una «validación» que falle: se trata del motivo de un bloqueo o de una negativa. Ajustar la amenaza a cada caso.
7. **Revisión independiente de las citas pendiente (confirmado)**: Los README declaran «Las citas no tuvieron revisión independiente» y las cláusulas dicen «contrastada». Según ADR-004 la palabra se usa tras revisión independiente. Esta revisión cubre la muestra de abajo; las no cubiertas siguen pendientes.

</details>

<details>
<summary>Details</summary>

## Fuentes de las hojas de OWASP y alcance de ADR-009

ADR-006 deja fuera de la aprobación del 2026-12-22 «el uso del OWASP Cheat Sheet Series como fuente», y ADR-009 lo mantiene abierto con la consecuencia explícita de que los parámetros que dependan de esa decisión quedan como hipótesis declarada y se reportan. El host `cheatsheetseries.owasp.org` sí figura en `sources.json`, así que la métrica `fuentes_no_registradas` no lo marca. La distinción entre host registrado y uso aprobado es la que ADR-009 protege.

Los parámetros afectados son los cinco del punto 1 de Issues. En esos cinco la otra cita es de SP 800-53 y trae «Cobertura parcial: no trata de claves», «no dice qué excluir» o «no dice que la clave maestra no se exporte». Sin la hoja de OWASP, el valor no tendría respaldo. El dominio 07 en `main` resolvió lo mismo con una nota de riesgo residual (por ejemplo «Separación de configuración y secretos», línea 437 del README). Los tres README de esta tanda no tienen esa nota (búsqueda de «ADR-009» y «Cheat Sheet Series» sin resultados).

El resto de los parámetros de Envelope (V01, V03, V10) y DLP V03 combinan una fuente NIST sustantiva con la hoja, y no dependen de ella para el valor.

## Contraste de citas realizado

Contra el catálogo OSCAL 5.2.0 (`NIST_SP-800-53_rev5_catalog.json`) verifiqué el texto o la guía de SC-12, SC-13, SC-28 y SC-28(1), AU-3 y AU-3(3), AU-12, AC-3, AC-4, AC-4(1), AC-4(4), AC-5, AC-6, AC-16, AC-21, CA-3, CM-3, CM-5, SC-7, SC-7(5), SC-7(10), SC-7(18), SI-4(10), SI-11 y SI-12. Todas las paráfrasis del README y de `parametros.json` coinciden. La mención de AC-4 a filtrar «por su contenido» aparece en la guía («message-filtering capability based on message content»). Las opciones de AC-4(4) (descifrar, bloquear, terminar comunicaciones) son las opciones de parámetro del control.

Contra los PDF de nvlpubs.nist.gov (descargados en esta revisión): SP 800-38D (FAIL en el descifrado autenticado; 2^-32 en la unicidad del IV, apartado 8; 2^32 invocaciones, apartado 8.3), SP 800-57 Parte 1 Rev. 5 (apartado 5.2 un solo propósito y limitar el daño; tabla 1, clave de envoltura simétrica menor de 2 años y menor que OUP + 3 años), SP 800-88 Rev. 1 (apartados 2.6.3, 4.7.3 y 4.8), SP 800-122 (nota 7 sobre calendarios de retención y litigios, apartado 4.2.1). Todas se sostienen. No volví a leer el apartado 8.3.4 de SP 800-57 a texto completo.

Contra las hojas de OWASP en su repositorio: Cryptographic Storage (autenticados con GCM y CCM como primera preferencia; KEK separada de la DEK en otro sistema), Key Management (una clave para un solo propósito; el código de aplicación no lee ni usa claves en bruto), Logging (no registrar identificadores de sesión, tokens de acceso, contraseñas, claves de cifrado, y datos de clasificación mayor a la que el registro puede almacenar). Se sostienen. La cita «Key Usage» de Key Management y la de rotación de la KEK no las verifiqué literalmente.

No verifiqué el texto del RGPD (artículos 5.1.e, 12.3, 12.6, 17.1, 17.3.b y e, 28.3.g) porque no lo descargué. El README declara que lo leyó en boe.es, fuente no registrada, y que el enlace de eur-lex.europa.eu tampoco figura en `sources.json`. Es la declaración que ADR-006 exige. El valor «30 días, ampliable hasta 60 más» traduce «un mes» y «dos meses», y el README lo dice. Un mes de calendario no es 30 días, y eso queda como hipótesis de laboratorio, no como requisito.

## STRIDE: cobertura total y filas flojas

Ningún flujo de los tres patrones está declarado `sin_stride`. Envelope tiene 17 filas en 9 flujos, DLP 16 en 8 y Eliminación 15 en 8, todas con mitigación, parámetro y caso. En Envelope el criterio de ADR-003 se cumple sin forzar: todos los flujos tocan claves, identidad, datos cifrados o administración. En DLP y Eliminación, F03 (resultado al origen) y F05 en DLP (leer la etiqueta) tienen una sola fila cada uno, y son defendibles porque cruzan el límite del origen o hablan de la evasión por etiqueta.

Hay cuatro defectos de calidad, ninguno de contenido grave (puntos 2 a 6 de Issues). La fila F02 de DLP es preexistente, pero el autor reasignó filas hermanas con el mismo defecto (F03 y F04), así que corresponde corregirla en la misma tanda. El apartado «Flujos sin análisis STRIDE» de los tres README afirma una declaración que no existe en `arquitectura.json`, lo que contradice la lectura de ADR-010 (el campo `sin_stride` es la fuente de verdad).

## Coherencia entre archivos y estructura

`test_politica.py` de los tres patrones pasa, lo que valida `config.yaml` contra `politica.json` y la coherencia entre `parametros.json`, `casos.json` y `arquitectura.json`. `medir_profundidad.py --brechas` da cero incoherencias, cero filas sin caso y cero parámetros sin fundamento en los tres. Todos los nombres de parámetros, sus valores y los V## aparecen en cada README. `contrato.json` trae 15, 13 y 13 pruebas `not_run` con estado `proposed_not_tested`, en línea con ADR-005 (ningún caso sin `evidence_ref` figura como ejecutado). Los `atlas-id.json` no cambiaron.

No se quitó ningún ID: comparé flujos, casos, parámetros y vistas contra `origin/main` y no falta ninguno. Dos controles del diagrama sí salieron: CA-5 en DLP y PT-2 en Eliminación. Ambos están justificados en el README del patrón (CA-5 es plan de acciones y no el dueño de una excepción; PT-2 trata de la autoridad para tratar datos y no del plazo) y reemplazados por AC-4/AC-21 y PT-3. `build_oscal.py` los refleja y `--check` da 0 desactualizados. No corrí `validar.py` porque `jsonschema` no está instalado en este entorno.

## Pruebas simuladas

Los tres archivos se escribieron a mano (la cabecera lo dice), escuchan en `("127.0.0.1", 0)`, usan un opener sin proxy y tienen una prueba que fija `HTTP_PROXY` a una dirección inaccesible para demostrarlo. Los datos son marcadores sintéticos (`SYN-REST-`, `s3cr3t-sintetico-0001`, `alice@example.test`). En Envelope el «cifrado» es HMAC-SHA256 de la biblioteca estándar y las claves nacen con `os.urandom` por simulador, sin guardarse. Cada caso comprueba el conjunto conforme y una variante defectuosa por valor relajado. Los README declaran que el simulador modela el patrón y no un producto, y que `config.yaml` activa el comportamiento que se comprueba.

Instalé `pyyaml` y `pytest` en un directorio fuera del repositorio para correr las pruebas, así que el árbol de trabajo quedó sin cambios.

No probado: la cobertura real de canales y detectores de DLP, la renovación real de excepciones, el comportamiento del dispositivo ante fallos, el registro real, los respaldos y el borrado criptográfico en Eliminación (ningún caso lo prueba), y la liberación de claves en un KMS real.

## Redacción

Hay 13 líneas con raya larga en los README añadidos, todas del bloque generado del recorrido por etapas («**2 · Parámetros seguros**, raya, _¿...?_<br>»). Es el formato del generador y el README previo ya tenía 4. Editarlas a mano rompería la regeneración, por lo que no cuentan como defecto de esta tanda. El resto del texto está en español con voseo. No encontré inflado: cada parámetro nuevo tiene una amenaza y un caso, y los apartados «Qué respalda cada cita y qué falta» y «Riesgo residual y límites» nombran lo que falta.

El visor `Explorar/ATLAS.html` contiene los parámetros nuevos de los tres patrones. No pude reproducir su generación, así que no verifico que sea byte a byte la salida del generador. Los derivados de `.atlas/feature-02/derived/` no están versionados y muestran la misma divergencia en `origin/main`, por lo que no son parte de esta tanda.

</details>

<details>
<summary>File map</summary>

Rama `ola-08-datos` contra `origin/main` (`git diff origin/main`, 35 archivos). Por patrón (Envelope en `08. Protección de Datos/Cifrado/Patrones/`, DLP en `.../Prevención de Fuga de Datos/Patrones/`, Eliminación en `.../Privacidad/Patrones/`):

- README.md: reescrito con ficha ampliada, flujos nuevos, tabla STRIDE, parametría y riesgo residual.
- Validacion.md, Baseline.md, contrato.json: regenerados desde `config.yaml`, `arquitectura.json` y `casos.json`.
- arquitectura.json, diagrama.json: flujos, zonas, vistas y controles nuevos; IDs previos conservados.
- parametros.json, casos.json, politica.json, config.yaml: 13 a 15 parámetros y casos con reglas de política y secciones nuevas.
- pruebas/test_envelope_simulado.py, test_dlp_simulado.py, test_eliminacion_simulada.py: simuladores en 127.0.0.1 con variantes defectuosas.
- `.atlas/oscal/atlas-component-definition.json`: controles nuevos y dos reemplazos (CA-5, PT-2).
- `Explorar/ATLAS.html`: visor regenerado.

Diff completo: `git diff origin/main` en `/projects/sandbox/atlas-wt/ola-08-datos`.

</details>

**Verdict**: NEEDS_CHANGES
