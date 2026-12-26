# Tanda 2 de la ola 10, dominio 08 Protección de Datos: Emisión y renovación ACME y Etiquetado y control de transferencia (v1)

Los commits 39ae50c y a68a8aa elevan los dos patrones al rigor ADR-002 a ADR-010: ACME pasa a 9 flujos, 17 parámetros y 17 casos; Etiquetado, a 8 flujos, 13 parámetros y 13 casos. Los dos agregan un flujo administrativo (cambio de política) y una prueba escrita contra un servidor simulado en 127.0.0.1. Corrí las 86 y 66 pruebas (todas pasan), `f02.py refresh` (0 desactualizados, sin errores estructurales ni enlaces sin resolver) y `build_oscal.py --check` (0). Contrasté con el texto de la RFC 8555 y con el catálogo OSCAL 5.2.0 una muestra amplia de las citas. Casi todas son fieles, con los MUST, SHOULD y RECOMMENDED conservados, pero las filas de SP 800-57 de ACME apuntan a un apartado equivocado.

Watch for: (1) **confirmado**, V02 y V13 de ACME citan «apartado 5.3.5, 5.3.6» de SP 800-57, pero 5.3.5 trata de claves simétricas; el texto que se usa está en 5.3.4 (renovación de certificados) y 5.3.6 (clave privada de firma, uno a tres años). (2) **confirmado**, las citas a RFC 8555 dicen «ese host no figura en sources.json», pero `www.rfc-editor.org` sí figura en el registro (RFC 9700, 8725, 8705, 6749, 1918); lo que falta es el prefijo de la RFC 8555. (3) **likely**, V07, V09 y V11 de ACME se apoyan solo en la RFC 8555 no registrada y quedan `revisada`; ADR-006 trata una cita no registrada como no respaldada.

**Verdict**: NEEDS_CHANGES

## High-level view

Etiquetado queda sólido. La taxonomía, la baja de etiqueta con segunda persona, los destinos, el vencimiento y la caída del catálogo salen cada uno de una fila STRIDE con caso. Los 13 parámetros llevan controles NIST contrastados con el catálogo local, y los cinco que no tienen cláusula que los sostenga (etiqueta desconocida, vencimiento, excepciones del dueño, respuesta mínima, campos del evento) están declarados `hipotesis`. Las pruebas matan 12 de 13 mutaciones de `config.yaml` que probé.

ACME tiene la misma estructura y el contenido técnico es correcto: los MUST de la RFC 8555 (JWS, nonce, token de 128 bits, CSR sin clave de la cuenta, rechazo de PEM con algo distinto de CERTIFICATE) están citados con su fuerza normativa, y las 17 mutaciones que probé sobre `config.yaml` fallan como corresponde. Los problemas están en cómo se registran las fuentes: un número de apartado equivocado en dos parámetros, una frase sobre el registro que no es cierta y tres parámetros que dependen de una fuente que el programa todavía no aceptó.

Las tres filas STRIDE que el coder cambió de patrón de parámetro y caso en cada patrón (ACME F02 T, F03 I y F04 R; Etiquetado F02 E, F03 I y F04 R) quedaron correctas: cada una apunta ahora al parámetro que prueba la mitigación (correspondencia entre clave y certificado, error sin contenido, campos del evento; vencimiento, respuesta mínima, campos del evento). Nada estructural se quitó: se conservan los IDs F01 a F07, V01 a V04, los cuatro parámetros originales, el ID de política y el atlas-id.

<details>
<summary>Issues (5)</summary>

1. **Apartado equivocado de SP 800-57 en ACME V02 y V13 (confirmado)** - cambiar «apartado 5.3.5, 5.3.6» por «5.3.4 y 5.3.6» en `parametros.json` y regenerar README, contrato y visor. La afirmación sobre el notAfter y «uno a tres años» es correcta; solo el número de apartado no.
2. **Frase sobre el registro de fuentes inexacta (confirmado)** - las 10 citas de RFC 8555 y las de SP 800-57 dicen «ese host no figura en sources.json». Para `www.rfc-editor.org` es falso; reescribir como «la RFC 8555 no figura en sources.json» (y para SP 800-57, el prefijo del PDF de nvlpubs.nist.gov).
3. **Tres parámetros `revisada` con solo fuente no registrada (likely)** - ACME V07, V09 y V11 tienen únicamente la RFC 8555. Según ADR-004 y ADR-006 corresponde registrar la RFC 8555 en `sources.json` en esta ola (decisión 2 de las notas) o bajarlos a `hipotesis`; hoy el patrón queda con 10 puntos de «fuente no registrada» en la medición.
4. **Etiqueta D en Etiquetado F02, catálogo caído (possible)** - «el punto de salida transfiere sin poder verificar la etiqueta» es una divulgación por fallo abierto, más que agotamiento de un servicio. Confirmar con el dueño si debe ser I o E; el parámetro y el caso V13 no cambian.
5. **Taxonomía ampliada sobrevive a las pruebas (possible)** - con `taxonomy` de cinco valores, las 66 pruebas siguen pasando; si el criterio es que solo valen los valores aprobados, falta una variante que lo ejerza. Verificar si el caso V05 prueba algo más que un valor fuera de la lista.

</details>

<details>
<summary>Details</summary>

## Citas de SP 800-57 en ACME

V02 (renovación anticipada) y V13 (margen de renovación) citan «apartado 5.3.5, 5.3.6». En la publicación, 5.3.5 es «Symmetric Key Usage Periods and Cryptoperiods». La frase de que los certificados renovados no pueden extenderse más allá del criptoperiodo está en 5.3.4 (asimétricas), y las dos afirmaciones que el patrón usa (el criptoperiodo de la clave privada de firma termina en el notAfter del último certificado emitido, y un máximo recomendado de «about one to three years») están en 5.3.6, punto 1. Lo que dice el parámetro es verdadero y se contrastó con el PDF; falla la ubicación, y el lector que vaya a 5.3.5 no lo encuentra. 
## Fuentes no registradas y fuerza de la cita

Las citas de RFC 8555 que verifiqué contra el texto completo (6.2, 6.5, 6.6, 7.4, 8.4, 10.3, 10.4, 10.5, 11.1, 11.2, 11.3 y 11.4) son fieles: JWS y nonce con MUST, token de 128 bits con MUST, la tasa con `rateLimited` (MUST) y `Retry-After` (SHOULD), DNS por TCP con SHOULD, resolutores con DNSSEC como RECOMMENDED, destinos públicos como «should ensure» (el README lo traduce como «deberían», sin elevarlo a obligación), PEM con SHOULD y MUST. No hay comillas sobre paráfrasis. El único tropiezo de forma es «se RECOMMENDED usar» en V05, que mezcla español y término normativo; conviene «la RFC recomienda (RECOMMENDED) usar».

El problema es el registro. `sources.json` registra `www.rfc-editor.org` con prefijos por RFC (9700, 8725, 8705, 6749, 1918, entre otras), pero no la 8555. La nota repetida en cada cita, «ese host no figura», es inexacta y la medición cuenta 10 fuentes no registradas. El cierre honesto es registrar la RFC 8555 en esta ola, como indica ADR-006 punto 1, o declarar la limitación con la frase correcta. Mientras tanto, V07 (token), V09 (destinos públicos) y V11 (cadena PEM) tienen como único apoyo esa RFC y figuran `revisada`; ADR-006 dice que una cita no registrada se trata como no respaldada. La decisión es del dueño, y las notas del coder ya la dejan planteada.

## Filas STRIDE reasignadas y flujos sin STRIDE

En ACME, F02 (T) pasó de «Clave privada local protegida» (V03) a «Correspondencia entre clave y certificado» (V12); F03 (I) de V04 a V17 y F04 (R) de V04 a V16. En Etiquetado, F02 (E, excepciones que no vencen) pasó de V03 a V08, F03 de V04 a V10 y F04 de V04 a V11. Cada fila anterior citaba un parámetro que no probaba la amenaza (la clave local no prueba la correspondencia; «datos excluidos» no prueba la falta de evidencia ni la respuesta con detalle), de modo que el cambio es una corrección y no una pérdida. Todos los parámetros tienen al menos una fila y cada fila tiene mitigación, parámetro y caso (`stride_sin_caso` 0 en ambos).

F06 de ACME (CA a registro de transparencia) y F06 de Etiquetado (evaluación interna del motor) están declarados `sin_stride` en `arquitectura.json` con razón, y el README repite la razón; ningún flujo tiene filas y declaración a la vez (incoherencias 0). La razón de ACME reconoce el riesgo residual de nombres publicados.

La fila de Etiquetado F02 D («el catálogo no responde y el punto de salida transfiere sin poder verificar la etiqueta») describe un fallo abierto que expone datos. El daño es de confidencialidad, y la categoría D describe la causa. No es un error de contenido, pero un lector que filtre por I no la encuentra.

## Pruebas simuladas y derivados

Las dos pruebas escuchan solo en 127.0.0.1, ignoran proxys, generan las claves con `secrets` al ejecutar y no escriben nada; los PEM son cadenas sintéticas («SINTETICO-CERT»). No hay CA, DNS ni host real, ni claves, certificados o tokens versionados. Al relajar cada clave de `config.yaml` (17 de ACME, 13 de Etiquetado) las pruebas fallan en 29 de 30 casos. El caso que sobrevive es la ampliación de la taxonomía a cinco valores, y vale la pena revisarlo solo si el diseño dice que un valor no aprobado debe fallar con cualquier lista.

OSCAL se regeneró y pasa `--check`; el visor `Explorar/ATLAS.html` contiene las filas nuevas de ambos patrones. Los controles NIST del diagrama (13 y 17) existen en el catálogo; contrasté SC-17, SC-20, SC-21, SC-7(5), SC-7(18), AC-16, AC-16(2), AC-16(7), AC-16(9), AC-21, CA-3, RA-2 y SI-11, y sus resúmenes y avisos de cobertura parcial coinciden con el texto. RA-2 se retiró correctamente de la etiqueta desconocida.

## Coherencia entre archivos y decisiones registradas

Los IDs de parámetro, caso y fila STRIDE coinciden entre `parametros.json`, `casos.json`, `arquitectura.json` y las tablas del README, y la medición da 0 incoherencias, 0 parámetros sin contrastar y 0 citas sospechosas. Etiquetado puntúa 0,0 y ACME 10,0 (todo de la fuente no registrada). Las notas de OWASP (ADR-009) están en ambos README con los parámetros afectados, como se aceptó en la tanda 1. La etiqueta desconocida va a revisión en Etiquetado y a restringido en DLP; el README lo declara y lo deja como pregunta al usuario.

</details>

## Archivos

<details>
<summary>File map</summary>

Cada patrón: `README.md`, `Validacion.md`, `Baseline.md`, `parametros.json`, `casos.json`, `arquitectura.json`, `diagrama.json`, `contrato.json`, `politica.json`, `config.yaml` y la prueba `pruebas/test_acme_simulado.py` o `pruebas/test_etiquetado_simulado.py`, ampliados al nuevo rigor. Además, `.atlas/oscal/atlas-component-definition.json` y `Explorar/ATLAS.html` regenerados. Diff completo: `git diff 15e6572`.

</details>

**Verdict**: NEEDS_CHANGES
