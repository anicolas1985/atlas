# Tanda 1 de la ola 8, dominio 03 Seguridad de Terceros: Due diligence de SaaS crítico y Gestión de incidente de proveedor (v1)

La rama `ola-03-terceros` (base `03febf3`) eleva dos patrones al rigor ADR-002 a ADR-010: «Due diligence de SaaS crítico» y «Gestión de incidente de proveedor». Cada uno pasa a 15 parámetros, 15 casos V01 a V15 (`modo: parcial`, `not_run`) y 10 flujos con STRIDE (16 y 18 filas), con un simulador local en 127.0.0.1 y `politica.json`. Se regeneraron el export OSCAL y `Explorar/ATLAS.html`. Las citas se contrastaron contra el texto real en casi todos los casos; hallé un error de traducción en una cita de SP 800-161 y algunas desviaciones menores de criterio.

Watch for: (1) la cita de SR-6 (guía C-SCRM de SP 800-161) traduce «completeness» como «integridad» en `parametros.json` y `README.md` de Due diligence (confirmed); (2) varias hipótesis se apoyan solo en fuentes de hosts no registrados, lo que roza la regla «hipótesis con cláusula solo de fuentes registradas» (possible, decisión del orquestador); (3) F06 lleva STRIDE en ambos patrones aunque es un flujo dentro de una sola zona, mientras F07 de Due diligence queda `sin_stride` por ese mismo motivo (possible).

**Verdict**: NEEDS_CHANGES

## High-level view

La evidencia de rigor se sostiene. Las cifras declaradas coinciden con lo medido: 15 parámetros y 15 casos por patrón; 16 y 18 filas STRIDE, todas con mitigación, parámetro y caso coherentes en ambos sentidos; 78 y 74 pruebas pasan bajo `env -i`; 30 y 27 mutaciones de `config.yaml` dejan vivas solo `status`, `authority` y `environment`; el puntaje de profundidad baja de 19,0 a 7,0 en cada patrón y los 7 puntos restantes son citas a `eur-lex.europa.eu` y `www.eba.europa.eu`, declaradas como fuente no registrada.

Las citas de DORA (17, 18, 28, 29, 30), NIS2 (21, 23), EBA (67, 68, 75), CSF 2.0 (GV.SC, ID.RA-10, RS.MA, RS.AN), SP 800-161 (IR-6(3), SR-6, SR-8) y SP 800-53 (SR-6, SR-8, IR-6(3)) coinciden con el texto descargado en `_ola8src/` y con el catálogo OSCAL local, salvo el punto (1). No hay comillas sobre paráfrasis, ISO/IEC 27036 se declara no leída, y las normas aplicables solo a entidades reguladas se marcan como contexto.

Los simuladores escuchan solo en 127.0.0.1 con `ProxyHandler({})`; hay una prueba que lo fija y otra que verifica que se ignora `HTTP_PROXY`. No se conservó ni perdió ningún ID de flujo, parámetro o caso, ni ancla ni enlace del README o de Validacion.md. `relaciones-transversales.json` no cambia. OSCAL (`--check` en 0) trae los 13 y 14 controles NIST de cada patrón, y `Explorar/ATLAS.html` es idéntico byte a byte al generado en `_ola8src/ATLAS.new.html`.

<details>
<summary>Issues (5)</summary>

1. **SR-6 «completeness» traducido como «integridad»** (confirmed): la guía C-SCRM de SR-6 dice relevancia, completitud y exactitud; el patrón escribe «relevancia, integridad, exactitud» en `parametros.json` (V02) y en el README de Due diligence. Cambiar a «completitud».
2. **Hipótesis con fuentes solo no registradas** (possible): Due diligence V11 cita solo DORA y EBA; Gestión de incidente V14 solo CSF 2.0 y DORA, y varias más combinan una fuente registrada con otras no registradas. Decidir si la regla permite hipótesis con cláusulas de hosts no registrados declarados; si no, bajarlas a hipótesis sin cita.
3. **Declaración del host nvlpubs.nist.gov** (confirmed): las cláusulas de SP 800-161 y CSF 2.0 dicen «ese host no figura en `sources.json`» y no «fuente no registrada» como las de EUR-Lex y EBA, y su `enlace` apunta a csrc.nist.gov o nist.gov/cyberframework, no al PDF leído. Unificar la fórmula y, si se quiere, citar el host leído.
4. **EBA 75(j) sin «should»** (confirmed): el apartado dice que el acuerdo «should set out at least» las obligaciones de información; la cláusula de Gestión de incidente V07 afirma «fija». Conservar el modal (por ejemplo «debería fijar como mínimo»).
5. **STRIDE en un flujo dentro de una sola zona** (possible): F06 de Due diligence (evaluador a nivel por criticidad, zona EVA) y F06 de Gestión de incidente (gestor a deduplicación, zona GES) llevan filas STRIDE, mientras F07 de Due diligence queda `sin_stride` por no cruzar un límite. Alinear el criterio o dejar la razón de F06 explícita en las notas.

</details>

<details>
<summary>Details</summary>

### Cita de SR-6 en la vigencia de la evidencia (Due diligence, V02)

La cláusula de NIST SP 800-161 Rev. 1 sobre SR-6 dice, en el texto del PDF, que la calidad de la información usada en una evaluación se juzga por su relevancia, completitud y exactitud. `parametros.json` la reproduce como «relevancia, integridad, exactitud», y el README repite la frase. Integridad y completitud son propiedades distintas, y la primera es una de las tres de seguridad, así que el lector podría atribuirle a NIST una exigencia que no hace. El resto de la cláusula (conjunto uniforme de factores base, comparación entre proveedores y en el tiempo, documentar las fuentes de referencia) coincide con el texto, y la cobertura parcial declarada es correcta: SR-6 no fija una antigüedad máxima, de modo que los 365 días y el tope de 730 quedan como hipótesis de laboratorio.

### Hipótesis apoyadas en hosts no registrados

La regla de la ola pide que una hipótesis tenga cláusula solo de fuentes registradas y, si no, quede como hipótesis sin cita. En Due diligence, V11 (evidencia de recuperación) cita únicamente DORA 28(8) y 29(2) y EBA 68(e), y V10 y V03 los combinan con SR-6, SA-4 o RA-7. En Gestión de incidente, V14 (severidad en avisos repetidos) cita solo CSF 2.0 y DORA 18(1), V08 y V12 los combinan con SP 800-53, y V07 pone DORA, EBA y NIS2 junto a SR-8 y SA-9. Cada cláusula declara el host y la cobertura parcial, y las citas son fieles al texto leído, de modo que el problema es de lectura de la regla y no de exactitud. Si la regla se entiende estrictamente, esas cláusulas deberían quedar como hipótesis declaradas sin cita; si se entiende como «declarar el host», basta el punto 3. Las notas del autor (`notas/due-diligence-saas.md`, `notas/incidente-proveedor.md`) proponen registrar `nvlpubs.nist.gov`, `eur-lex.europa.eu/eli/reg/2022/2554`, `eli/dir/2022/2555` y `www.eba.europa.eu`; registrar esas fuentes resolvería los puntos 2 y 3 a la vez.

### Fidelidad de los modales y de las comillas

Las guías C-SCRM conservan «debería» donde el texto dice «should» (IR-6(3), IA-9, AU-3), y las cláusulas de DORA y NIS2 conservan el imperativo de «shall». Ninguna cláusula de `parametros.json` lleva comillas sobre paráfrasis. La excepción de modal es EBA/GL/2019/02, apartado 75: el texto dice que el acuerdo «should set out at least» sus elementos, y la cláusula de Gestión de incidente V07 escribe que el acuerdo «fija las obligaciones de información del proveedor», sin el modal. Es una afirmación más fuerte que la de la fuente.

### Criterio de STRIDE por flujo

En Gestión de incidente los diez flujos tienen STRIDE y el README lo declara con riesgo residual (F06 y F08 dependen de decisiones del SOC que ningún caso prueba con personas, y F07 depende de que la devolución de llamada se haga al dato registrado). En Due diligence solo F07 va `sin_stride`, con razón y riesgo residual en `arquitectura.json` y en el README. La razón de F07 es que ambos extremos están en la misma zona, el flujo no lleva secretos ni datos sensibles y no es administrativo. F06 de Due diligence (B a TIE, ambos en EVA) y F06 de Gestión de incidente (B a DED, ambos en GES) cumplen esas tres condiciones y llevan filas STRIDE (V01; V02 y V14). Las amenazas son reales (profundidad equivocada, `event_id` repetido entre proveedores, severidad rebajada), pero son decisiones de política sobre datos que ya entraron por otro flujo; la regla pide STRIDE por flujo solo si cruza el límite, toca identidad o secretos o es administrativo. No se vuelve bloqueante porque cada fila tiene mitigación, parámetro y caso coherentes, y quitar las filas dejaría esos casos sin amenaza asociada.

### Pruebas, simuladores y aislamiento

Ambos simuladores usan solo `http.server`, `urllib` y `127.0.0.1`, y el cliente es un opener con `ProxyHandler({})`. Una prueba fija `HTTP_PROXY=http://10.255.255.1:3128` y comprueba que el simulador igual responde, lo que demuestra que nada sale por proxy. Todo el material declara «propuesto, sintético, no ejecutado» y `contrato.json` marca los 15 casos como `not_run`. Rehice las mutaciones con `mut_inc.py` adaptado (30 en Due diligence, 27 en Gestión de incidente) y confirman las cifras de las notas: solo `status`, `authority` y `environment` sobreviven, porque no son valores de política.

### Coherencia de artefactos y regeneración

Verifiqué con un script que cada parámetro apunta a un caso que lo lista y que cada fila STRIDE referencia un parámetro cuyo caso coincide; `contrato.json` trae los mismos IDs que `casos.json`; las rutas de `politica.json` resuelven contra `config.yaml` y los `test_politica.py` pasan; `f02.py audit`, `build_diagramas.py --check`, `build_pruebas.py --check` y `build_oscal.py --check` terminan en 0 y el árbol queda limpio. El OSCAL solo reemplaza controles que el patrón dejó de citar (`sr-5` y `ir-6`) y agrega los nuevos. Los em dashes que aparecen en las líneas de etapas del README y en los títulos de Validacion.md y Baseline.md los genera la herramienta (`diagrama.json` no los contiene); no son del autor.

</details>

<details>
<summary>Mapa de archivos</summary>

Diff completo: `git diff origin/main` en `/projects/sandbox/atlas-wt/ola-03-terceros`.

- `03. Seguridad de Terceros/Evaluación de Proveedores/Patrones/Due diligence de SaaS crítico/`: README, Validacion, Baseline, arquitectura, casos, config, contrato, diagrama, parámetros y política elevados; `pruebas/test_due_diligence_simulado.py` nuevo.
- `03. Seguridad de Terceros/Servicios Externalizados/Patrones/Gestión de incidente de proveedor/`: mismos artefactos elevados; `pruebas/test_incidente_proveedor_simulado.py` nuevo.
- `.atlas/oscal/atlas-component-definition.json`: controles de los dos patrones regenerados.
- `Explorar/ATLAS.html`: visor regenerado.

</details>

**Verdict**: NEEDS_CHANGES
