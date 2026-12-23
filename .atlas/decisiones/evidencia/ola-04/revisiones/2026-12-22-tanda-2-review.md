# Tanda 2 de la ola 2, dominio 04: Identidad de workload con SVID, Concesión de rol con revocación efectiva y Dynamic Secrets (v1)

La tanda eleva tres patrones al rigor de API REST (commits 7b8df28, 86fbfff, 341dbef y 8477f1e, derivados). Cada uno gana STRIDE por flujo con mitigación, parámetro y caso, flujos `sin_stride` con razón y riesgo residual, cláusulas leídas con su cobertura parcial, un simulador en 127.0.0.1 y hipótesis declaradas en lugar de citas dudosas. El V04 de SVID ahora cita «Dominio de confianza», que existe, y las pruebas pasan con `env -i` (46, 47 y 35). Las citas no están todas bien contrastadas: en JIT hay errores de letra y una atribución que el texto de AC-2 no respalda, y en SVID hay un SHOULD de SP 800-207 convertido en «debe» y una condición de SPIFFE omitida.

Watch for: (1) JIT cita «AC-2 (d)» para las aprobaciones y «AC-2 (c)» para especificar roles, pero en Rev. 5 son (e) y (d) (confirmed). (2) JIT atribuye a la guía de AC-2 que las cuentas temporales son «de uso breve» y el «escrutinio adicional» a quienes aprueban; el texto no dice ninguna de las dos cosas así (confirmed). (3) SVID: «mTLS entre servicios» dice que SP 800-207 principio 2 «debe dar autenticación de origen»; el texto es SHOULD (confirmed). (4) SVID: «Dominio de confianza» presenta como regla general lo que SPIFFE 6.2 dice sobre una implementación que no distingue dominios (confirmed).

**Verdict**: NEEDS_CHANGES

## High-level view

Identidad de workload con SVID tiene dos desvíos de cita: la fuerza del principio 2 de SP 800-207 y la condición de SPIFFE 6.2.

Concesión de rol con revocación efectiva tiene las cláusulas AC-2 más flojas de la tanda: letras equivocadas y dos afirmaciones sobre la guía que el catálogo OSCAL no contiene.

Los tres comparten un recorte menor: las citas de la hoja de Logging omiten el «usually» de «should usually not be recorded directly». El mapeo OSCAL derivado de Dynamic Secrets cayó de 8 a 2 controles, porque el generador solo lee el primer control de la etiqueta del diagrama.

<details>
<summary>Issues (8)</summary>

1. **Letras de AC-2 en JIT (confirmed)** — En «Aprobación y tarea obligatorias» y «Roles elegibles», cambiar «AC-2 (d)» por «AC-2 (e)» y «AC-2 (c)» por «AC-2 (d)». Hay que corregirlo en `parametros.json` y en README (tabla de parámetros y «Qué respalda cada cita»).
2. **«Uso breve» sin respaldo en JIT (confirmed)** — En «Duración máxima de la concesión», quitar «La guía de AC-2 dice que esas cuentas son de uso breve». La guía de AC-2(2) dice «predefined time period», y la de AC-2 solo lista los tipos de cuenta.
3. **Escrutinio mal atribuido en JIT (confirmed)** — La guía de AC-2 dice que los usuarios con privilegios administrativos reciben escrutinio adicional de quienes aprueban. La cita lo presenta como escrutinio «de quienes aprueban». Reescribir.
4. **SHOULD convertido en «debe» en SVID (confirmed)** — En «mTLS entre servicios», SP 800-207 principio 2 dice que la comunicación «should» proteger confidencialidad e integridad y «provide source authentication». Decir «debería» en `parametros.json`, en README y en «Qué respalda cada cita».
5. **Condición omitida de SPIFFE 6.2 en SVID (confirmed)** — En «Dominio de confianza», el texto dice que las políticas necesitan configurarse explícitamente cuando la autenticación no distingue dominios. Añadir esa condición en `parametros.json` y en README, donde dice «pide».
6. **Matices recortados (confirmed, menor)** — Quitaron «usually» (hoja de Logging, los tres patrones), «automatically» (800-207 principio 3, SVID) y «likely» (SPIFFE 6.1, «Actualización del bundle»). Restituirlos o parafrasear sin endurecer.
7. **Controles recortados de T-PUM-005 en JIT (confirmed, menor)** — La tarjeta OSA lista AC-12, AU-03, AU-12, AU-06, PM-12 y AC-05, y el README transcribe tres. Completar la lista o decir «entre ellos».
8. **Mapeo OSCAL de Dynamic Secrets (likely, menor)** — `build_oscal.py` toma solo el primer control tras «800-53 Rev.5 ·» y la etiqueta de JIT no incluye «Rev.5». Dynamic Secrets cita AC-3 y AU-3 pero el OSCAL lista solo `ac-6` e `ia-9`, y JIT y SVID no listan ninguno. Documentarlo en notas o ajustar las etiquetas.

</details>

<details>
<summary>Details</summary>

## Citas de AC-2 en Concesión de rol con revocación efectiva

El catálogo OSCAL (`_src/nist.json`, Rev. 5.2.0) da para AC-2 estos apartados: (c) exigir condiciones para la pertenencia a grupos y roles, (d) especificar usuarios autorizados, pertenencia y autorizaciones de acceso, (e) exigir aprobaciones para las solicitudes de crear cuentas. El patrón cita «AC-2 (d)» para las aprobaciones y «AC-2 (c)» para «especificar la pertenencia a grupos y roles y las autorizaciones de acceso». Ambas letras están desplazadas. El contenido de la segunda cita corresponde a (d), y el de (c) es otra cosa. Aparece en `parametros.json` (parámetros «Aprobación y tarea obligatorias» y «Roles elegibles») y en cuatro filas del README (tabla de parámetros y «Qué respalda cada cita»).

La cita de «Duración máxima de la concesión» afirma que «la guía de AC-2 dice que esas cuentas son de uso breve». La guía de AC-2 solo enumera tipos de cuenta (temporal, de emergencia, y otras) y recomienda considerar prohibir las compartidas, de grupo, de emergencia, anónimas, temporales y de invitado. La guía de AC-2(2) habla de retiro o deshabilitación automática «after a predefined time period». Ninguna dice «uso breve». Lo que sí respalda AC-2(2) es el retiro automático pasado un período, que es lo que el parámetro necesita.

La cita de «Aprobación y tarea obligatorias» añade «con escrutinio adicional de quienes aprueban el acceso privilegiado». La guía dice que los usuarios que requieren privilegios administrativos reciben escrutinio adicional del personal responsable de aprobar esas cuentas. El objeto del escrutinio es el usuario con privilegios, y los aprobadores lo ejercen. Como está escrito, la cita sugiere un control sobre el aprobador que el texto no establece, y ese matiz importa justamente en un patrón con un parámetro «Aprobador distinto del solicitante». Los dos errores de letra y las dos afirmaciones van acompañados de «contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0», que en estos puntos no es cierto. Las demás cláusulas NIST del patrón (AC-2(6), AC-12, AC-3, AC-6, AC-5, IA-2, AU-3) coinciden con el catálogo y dicen su cobertura parcial.

## SHOULD y condiciones en las citas de Identidad de workload con SVID

SP 800-207, sección 2.1, principio 2: «All communication should be done in the most secure manner available, protect confidentiality and integrity, and provide source authentication.» La cita de «mTLS entre servicios» escribe «toda comunicación se protege ... y debe dar autenticación de origen», y la tabla «Qué respalda cada cita» dice que el principio «pide protección y autenticación de origen». La cláusula marca la cobertura como parcial porque no nombra TLS mutuo, pero la fuerza normativa también cambia. Como el parámetro vale `obligatorio`, conviene que la cita diga con exactitud que el principio es una recomendación (should), tal como el patrón hace con el SHOULD del Workload Endpoint.

SPIFFE Trust Domain and Bundle 6.2 plantea el caso de una implementación ingenua en la que la autenticación no distingue dominios y cualquier SVID que encadene a una raíz de confianza se acepta. Solo en ese caso, dice, la autorización necesita estar explícitamente configurada para comprobar el dominio. La cita de «Dominio de confianza» lo escribe como regla general («las políticas de autorización deben configurarse de forma explícita»). Es una lectura razonable del propósito del texto, pero la cita debe conservar el «cuando la autenticación no distingue dominios». La segunda cláusula de ese parámetro (Workload API 4.6, sin bundle que coincida el par no es de confianza) coincide con el texto. La parte «conviene mantener una correspondencia uno a uno» también es fiel (el texto la llama «security-in-depth best practice»).

En SPIFFE 6.1 el texto dice que omitir la indicación de refresco «will likely impact» la capacidad de revocar, y la cita de «Actualización del bundle de confianza» dice «afecta». Es el mismo tipo de recorte menor que el siguiente.

## Matices recortados en las citas de la hoja de Logging y otras

La hoja de Logging dice que ciertos datos «should usually not be recorded directly in the logs, but instead should be removed, masked, sanitized, hashed, or encrypted». Las citas de «Datos excluidos» en SVID, JIT y Dynamic Secrets dicen «no se registran directamente», sin el «usually». El principio 3 de SP 800-207 dice que la autorización a un recurso «will not automatically grant» acceso a otro, y la cita de «Autorización por identidad» omite «automatically». Ninguno cambia el valor del parámetro, pero la regla (b) pide conservar las condiciones.

## Estructura STRIDE, parámetros y casos

Un script sobre `arquitectura.json`, `parametros.json`, `casos.json`, `politica.json` y `config.yaml` de los tres patrones no encontró referencias rotas entre parámetros, casos, filas STRIDE y reglas de política. Todo flujo tiene `stride` o `sin_stride` con razón, y todo parámetro aparece en alguna fila STRIDE. V01 de SVID es un caso de aceptación sin parámetro ni fila propia (evidencia: evento F09).

## Pruebas

No volví a correr `mutar.py`, así que la cifra 17/17, 17/17 y 11/11 de las notas queda sin verificar por esta revisión. Los simuladores declaran qué sigue manual (apretón de manos mTLS, X.509 real, permisos reales del socket, distribución del bundle).

## Mapeo OSCAL derivado

`build_oscal.py` toma los controles de las etiquetas de `diagrama.json` con el patrón «800-53 Rev.5 · XX-NN» (solo el primero de la lista) y del campo `fuente` de `politica.json`. En Dynamic Secrets la etiqueta es «NIST SP 800-53 Rev.5 · IA-9, AC-6, AC-3, AU-3» y el componente OSCAL quedó con `ac-6` e `ia-9`: bajó de 8 controles a 2. La baja de IA-4, IA-5 y AC-12 es esperable porque el patrón ya no los cita. AC-3 y AU-3, que sí cita, no aparecen. La etiqueta de JIT dice «NIST SP 800-53 ·» sin «Rev.5», y JIT y SVID siguen sin controles en OSCAL (ya era así en la base). Es una limitación del generador, sin efecto en las pruebas, pero deja el OSCAL de Dynamic Secrets más pobre que lo citado.

## Mapeo OSA en Concesión de rol con revocación efectiva

El README resume T-PUM-005 con «AC-12, AU-03, AC-05». La tarjeta lista AC-12, AU-03, AU-12, AU-06, PM-12 y AC-05.

</details>

<details>
<summary>File map</summary>

Rutas relativas a `04. Identidades y Accesos/`. Diff completo: `git diff 0c3bdc8..8477f1e -- "04. Identidades y Accesos"` en el worktree `ola-04-identidades`.

- `Identidades No Humanas/Patrones/Identidad de workload con SVID/`: README, Validacion, arquitectura, casos, config, diagrama, parametros y politica reescritos; `pruebas/test_workload_simulado.py` nuevo (7b8df28).
- `Accesos Just-in-Time/Patrones/Concesión de rol con revocación efectiva/`: los mismos archivos; `pruebas/test_motor_simulado.py` nuevo (86fbfff).
- `Gestión de Secretos/Patrones/Dynamic Secrets/`: los mismos archivos; `pruebas/test_gestor_simulado.py` nuevo (341dbef).
- `.atlas/feature-02/sources.json`: prefijo `https://github.com/spiffe/spiffe/` añadido a la fuente SPIFFE.
- `.atlas/oscal/atlas-component-definition.json`: componente de Dynamic Secrets regenerado.
- `Explorar/ATLAS.html`: visor regenerado (8477f1e).

</details>
