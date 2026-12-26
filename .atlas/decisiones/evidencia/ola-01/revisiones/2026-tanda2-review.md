# Tanda 2 de Gobierno y Riesgo: tres patrones elevados al rigor ADR-002 a ADR-010 (v1)

La tanda eleva «Decisión delegada y registro de autoridad» (19 parámetros, 19 casos), «Revisión de diseño mediante ADR» (16 y 16) y «Registro de aplicabilidad y evidencia» (20 y 19). Cada patrón pasa a tener análisis STRIDE por flujo, citas contrastadas con el catálogo OSCAL 5.2.0 y con PDF de NIST, diagrama con controles Rev.5 y un simulador local en 127.0.0.1 con `ProxyHandler({})`. Los commits de patrón, OSCAL y visor son coherentes entre sí. Todas las verificaciones mecánicas pasan y las pruebas fallan cuando se relaja el comportamiento.

Watch for: (1) varias hipótesis conservan cláusulas leídas en nvlpubs.nist.gov, host fuera de `sources.json`; están declaradas «fuente no registrada», pero la regla de la ola pide hipótesis solo con fuentes registradas (possible, no bloqueante, mismo criterio que en la tanda 1); (2) en el patrón 4, «Otorgante con autoridad propia» y «Decisiones reservadas» figuran `revisada` aunque su propia cláusula declara cobertura parcial sobre el punto que el valor exige (possible, no bloqueante); (3) la discrepancia con SP 800-37 R-4 está declarada en el patrón 4, pero el patrón 1 no la enlaza de vuelta (confirmed, no bloqueante).

**Verdict**: APPROVED

## High-level view

El patrón 4 define el registro de autoridad de cualquier decisión de seguridad. Su relación con el patrón 1 (riesgo residual) está escrita sin duplicar: el patrón 4 es dueño de las reglas generales de la delegación (otorgante, alcance, vencimiento, revocación, sub-delegación, verificación al decidir) y el patrón 1 de qué rol acepta cada severidad. Reconoce que SP 800-37 R-4 dice que la aceptación explícita del riesgo no se delega, limita su reserva a la clase crítica y deja la decisión de ampliarla al usuario. No existe un «puntaje residual 1,0» como parámetro: el 1,0 de las notas es la medición de profundidad, cuya única brecha es el quórum de 3 votantes, que figura como parámetro sin fundamento y «Hipótesis sin cita» en README, parámetros y notas.

El patrón 5 se alinea con el formato de `.atlas/decisiones/` y lo amplía, con una tabla de diferencias que coincide con los ADR reales (secciones, estados, «Propuesto para revisión» en ADR-001, excepción de ADR-009). El diff no toca ningún archivo de `.atlas/decisiones/` ni de `Explorar/GraphRAG/`. La entrada de Nygard se declara «fuente no registrada» (cognitect.com) y su contenido coincide con el texto actual de la página: contexto, estado «proposed/deprecated/superseded», consecuencias positivas, negativas y neutras.

El patrón 6 sale de 0 controles NIST a 18 en OSCAL (PM-1, PM-9, PL-1, PL-2, CA-1, CA-2, CA-5, CA-7, SA-9, AC-3, AC-5, IA-2, AU-3, AU-9, AU-10, AU-11, SI-7, SI-12). ISO/IEC 27001 y COBIT figuran «no leída», sin cláusula y sin marca de contrastada; no aparecen en OSCAL. Los patrones 4 y 5 tienen 16 y 17 controles.

Las citas de 800-53 se sostienen. Releí contra el catálogo local los extractos de PM-1, PM-9, PM-10, PM-29, PL-1, PL-2, PL-8, CA-1 a CA-7, AC-2, AC-3, AC-5, CM-3, CM-3(1), CM-3(4), CM-4, CM-5, SA-8, SA-9, SA-10, RA-3, PS-5, IA-2, AU-3, AU-9, AU-10, AU-11, SI-7 y SI-12, incluidas las afirmaciones sobre la guía (comités de control de cambios, modelado de amenazas, fronteras de seguridad, hash criptográfico, registros de CA-2, CA-5, CA-7 y PL-2 en SI-12). Ninguna se desvía del texto.

<details>
<summary>Issues (5)</summary>

1. **Hipótesis con cláusulas de host no registrado** (possible) — p. ej. «Versión de la fuente registrada» y «Revisión ante cambio regulatorio» (patrón 6, CSF 2.0 e IR 8286 en nvlpubs) y varias del patrón 4. Decidir si basta la declaración «fuente no registrada» o registrar el host (propuesto en las notas).
2. **`revisada` con cobertura parcial sobre el punto central** (possible) — patrón 4: «Otorgante con autoridad propia» (la cláusula dice que no trata de quién revoca ni del auto-otorgamiento, que son parte del valor recomendado) y «Decisiones reservadas» (las clases reservadas son decisión de la organización). Bajar a hipótesis o dejarlo como criterio del usuario.
3. **Patrón 1 no enlaza al patrón 4** (confirmed) — la relación y la discrepancia con R-4 solo figuran en el patrón 4; el patrón 1 (tanda 1, aprobada) afirma la delegación por severidad sin mencionarlo. Registrar la dependencia en las notas o agregar una línea al patrón 1 en un cambio aparte.
4. **Delegación de aceptación frente a SP 800-37 R-4** (confirmed, declarada) — sigue abierta la decisión del usuario: seguir R-4 al pie de la letra obliga a reservar todas las clases de aceptación y a que el patrón 1 deje de asignar autoridad por severidad.
5. **README de `revisiones/` ausente** (confirmed) — la ola exige un README en `.atlas/decisiones/evidencia/ola-01/revisiones/` que indique la revisión aprobada. Crearlo al cerrar.

</details>

<details>
<summary>Details</summary>

## Patrón 4 frente a «Tratamiento y aceptación de riesgo residual» y SP 800-37 R-4

El README del patrón 4 reparte la responsabilidad en tres puntos y los valores de laboratorio coinciden: 365 días de vencimiento máximo en ambos `config.yaml` y 730 como tope de pruebas en ambos simuladores. La clase `critical-risk-acceptance` queda reservada a su titular, que en el patrón 1 es el comité de riesgos, y ninguno la delega. Para las severidades menores, el patrón 1 asigna la aceptación a roles por severidad, y es ahí donde choca con R-4. El texto de R-4 (la aceptación explícita no se delega en otros funcionarios) está citado con cobertura parcial y la discrepancia aparece en tres lugares del README (relación, parámetro «Decisiones reservadas», riesgo residual), de modo que no hay contradicción oculta. Lo que queda es de asimetría: solo el patrón 4 conoce la relación.

El quórum es el único parámetro sin cita del patrón. `fundamento` vacío, `revision: hipotesis`, y el README lo marca «Hipótesis sin cita» y «sin fundamento normativo: criterio a resolver». No hay cita inventada.

## «Revisada» con cobertura parcial en el patrón 4

«Otorgante con autoridad propia» se apoya en SP 800-37 (delegación de tareas), PM-29 y AC-2, y cada cláusula dice que no cubre lo que el valor exige: quién revoca, el auto-otorgamiento, quién otorga una delegación. El valor recomendado («solo el titular otorga y solo él o su superior revoca; nadie se otorga una delegación a sí mismo») queda sin fuente leída que lo diga. Las cláusulas no son falsas; el estado `revisada` es más fuerte que lo que las cláusulas respaldan. La tanda 1 dejó una observación del mismo tipo con IR 8286.

## Revisión de diseño mediante ADR frente a `.atlas/decisiones/`

La tabla de diferencias coincide con los archivos reales: ADR-002 a ADR-010 usan «**Estado** — Aprobado (2026-12-22)» con raya, ADR-001 usa «Propuesto para revisión», ADR-009 documenta la excepción del 2026-12-22 para anotar fuentes aprobadas sin ADR nuevo, y los ADR actuales no tienen fecha de revisión ni enlace a la implementación. El patrón lo nombra como diferencia y no como incumplimiento. `git diff origin/main --stat -- .atlas/decisiones` no devuelve cambios.

El patrón admite que un ADR vencido deja de autorizar cambios nuevos sin ser un estado. Esa regla es de diseño del patrón y el README lo dice; ningún ADR actual tiene fecha de revisión, así que si se aplicara al repositorio hoy dejaría todos «vencidos». El README aclara que el repositorio no declara cumplir el patrón.

## Registro de aplicabilidad y evidencia: controles y fuentes de pago

Las cláusulas de 800-53 revisadas coinciden con el catálogo. Del CSF 2.0 se citan GV.OC-03, GV.RR-02 y GV.PO-02 (leídos en CSWP 29, nvlpubs) y de IR 8286 un párrafo sobre cambios regulatorios, todos con «fuente no registrada». ISO/IEC 27001 aparece en el README en varios sitios, siempre como «no leída, no se marca contrastada y no sostiene ninguna cláusula»; ningún parámetro la cita. COBIT figura «no leído». Las hipótesis del patrón (15 de 20) llevan cobertura parcial declarada y no inventan plazos: 365, 180, 30, 90 y 1825 días van como valores de laboratorio.

La dependencia con el dominio 10 (cumplimiento) se declara en el README como relación, sin editar otro dominio.

## Pruebas: qué demuestran

Los tres simuladores escuchan en 127.0.0.1, usan `ProxyHandler({})` y una prueba fija un proxy hostil. Sin llamadas externas. En copias fuera del árbol, relajé cada clave de `config.yaml`, salvo `status`, `authority` y `environment`: 20 mutaciones en el patrón 4, 24 en el 5 y 41 en el 6, todas hacen fallar la suite (ninguna sobrevive). Deshabilitar en el simulador la verificación de decisiones reservadas (patrón 4) y la independencia del revisor (patrón 5) hace fallar una prueba cada una. Resultados de la suite en el árbol con `env -i`: 92, 96 y 131 pruebas pasan.

No probado: mutaciones sobre `casos.json` o `contrato.json`, y mutaciones del simulador del patrón 6. Las pruebas comprueban la coherencia entre política y criterio de aceptación, no un sistema desplegado; el README lo dice y todo figura «propuesto, sintético, no ejecutado» (todos los casos en `parcial`).

## Verificaciones mecánicas y conservación

`f02.py audit` sin errores estructurales ni enlaces sin resolver; `build_oscal.py --check`, `build_diagramas.py --check` y `build_pruebas.py --check` dan 0 desactualizados. En los tres patrones no se perdieron flujos, parámetros, casos ni enlaces del README respecto de origin/main, y `atlas-id.json` es idéntico. No hay cambios en `Políticas/`, ni en otro dominio, salvo el OSCAL y `Explorar/ATLAS.html` regenerados. La base `origin/main` es 8f14260 y coincide con el merge-base de la rama.

</details>

<details>
<summary>File map</summary>

Cada patrón (`01. Gobierno y Riesgo/<capacidad>/Patrones/<patrón>/`) cambió: README (fundamentos, STRIDE, flujos sin STRIDE, hipótesis, relación con otros patrones; en el patrón 5, formato del ADR), Validacion.md y Baseline.md regenerados, arquitectura.json (zonas, flujos, STRIDE, `sin_stride`), casos.json, parametros.json (19, 16 y 20), config.yaml, contrato.json y politica.json, diagrama.json (controles Rev.5) y `pruebas/test_*_simulad*.py` (simulador 127.0.0.1). Además: `.atlas/oscal/atlas-component-definition.json` y `Explorar/ATLAS.html` regenerados. Diff completo: `git diff origin/main` en la rama `ola-01-gobierno`.

</details>

**Verdict**: APPROVED
