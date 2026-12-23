# Tanda 2 de la ola 8, dominio 03 (Mapa de dependencia y concentración; Requisitos de seguridad en contratación) (v1)

Los dos patrones pasan de 7 flujos, 4 parámetros y 4 casos manuales a 11 flujos, 16 parámetros y 16 casos (Mapa) y a 12 flujos, 20 parámetros y 20 casos (Requisitos). Cada uno trae un simulador local en 127.0.0.1, política con 17 y 21 reglas, y diagrama con un ítem por control NIST. Los commits cb0ccb2 (OSCAL) y 55acc66 (visor) regeneran los derivados. Las citas de SP 800-161, CSF 2.0, DORA, NIS2 y EBA se sostienen contra los textos de `_ola8src/`, y las pruebas, `audit`, `--check` de OSCAL y de los diagramas y la trazabilidad STRIDE-parámetro-caso pasan. Quedan dos desajustes de redacción, ninguno bloqueante.

Watch for: (1) la declaración de host no registrado usa tres variantes y no la única fórmula fijada en la v2 de la tanda 1, en 13 cláusulas de Mapa y 21 de Requisitos (confirmed); (2) hay hipótesis que llevan cláusulas de hosts no registrados, contra la letra de `reglas.md`, con el precedente aceptado en la v2 de la tanda 1 (confirmed).

El puntaje 21,0 de Requisitos (antes 19,0) y el 13,0 de Mapa (antes 19,0) corresponden solo a citas a `eur-lex.europa.eu` y `www.eba.europa.eu` (confirmed: la medición da `fuentes_no_registradas` 21 y 13, y todos los demás contadores en 0). No refleja un defecto de contenido.

**Verdict**: APPROVED

## High-level view

Mapa de dependencia pasa a tratar al proveedor como tercero fuera del límite de confianza. El patrón exige subencargados declarados, un identificador canónico de plataforma y un propietario por servicio. Marca concentración por plataforma, también a través de subencargados, y sólo cuenta una alternativa que sea independiente y tenga una prueba vigente. La relación declarada por el proveedor se guarda con su origen y no se presenta como verificada.

Requisitos de seguridad en contratación convierte el catálogo de cláusulas en 20 parámetros revisables. Cubre aviso de incidentes con máximo numérico, auditoría, subcontratación, ubicación, devolución de datos, salida, terminación y personal externo. Añade verificación de la versión final contra la matriz, aprobación de la firma y control de desviaciones del catálogo. La contrapropuesta del proveedor es la entrada no confiable. El máximo de 24 horas (tope 72) coincide con `vendor_notice_max_hours: 24` de Gestión de incidente de proveedor.

Las citas de DORA, NIS2 y EBA se leyeron en EUR-Lex y en el PDF de la EBA, hosts que no figuran en `sources.json`. Cada cláusula lo declara. El costo es el puntaje y no un error de cita. Ningún ID, flujo, caso, parámetro, nodo ni enlace del README se perdió respecto de origin/main.

<details>
<summary>Issues (4)</summary>

1. **Fórmula de host no registrado sin unificar** (confirmed) — En `parametros.json` y en los README, 13 cláusulas de Mapa (8 de EUR-Lex, incluida NIS2, y 5 de EBA) y 21 de Requisitos (12 de EUR-Lex y 9 de EBA) dicen «ese enlace de eur-lex.europa.eu no figura en sources.json; aplica a …» o «eba.europa.eu no figura en sources.json». La v2 de la tanda 1 fijó «fuente no registrada: ese host no figura en sources.json». Unificar y mover «aplica a entidades …» fuera de la fórmula.
2. **Hipótesis con cláusulas de hosts no registrados** (confirmed) — Por ejemplo «Umbral de concentración» (4 cláusulas no registradas) y «Plazo máximo de notificación del proveedor» (DORA y NIS2). `reglas.md` pide para hipótesis cláusulas solo de fuentes registradas. La v2 de la tanda 1 aceptó el criterio; confirmar que rige también aquí o dejar esas hipótesis sin cita y mover el texto a las notas.
3. **Costo de puntaje por hosts no registrados** (confirmed) — 13 puntos en Mapa y 21 en Requisitos hasta que se registren `eur-lex.europa.eu` y `www.eba.europa.eu`. Decisión del usuario sobre `sources.json`, ya propuesta en las notas.
4. **Comillas sobre una traducción** (possible) — «cuando proceda» (EBA 82 y 107) entrecomilla una versión en español de «where relevant». Es un marcador de modal, pero el original es inglés. Citarlo como paráfrasis sin comillas o con el término inglés.

</details>

<details>
<summary>Details</summary>

## Citas contra el texto leído

Se contrastaron contra `_ola8src/sp161.txt`, `csf.txt`, `dora.txt`, `nis2.txt` y `eba.txt` las cláusulas de Requisitos sobre DORA 30(2)(a) a (h) y 30(3)(b), (e) y (f), NIS2 21(2)(d) y 23(4), EBA 75(j), 78, 79, 82, 83, 87, 92, 98, 99 y 100, SP 800-161 en SA-9(3), SA-4, SR-8, IR-6(3) y PS-7, y CSF GV.SC-05, 06, 07 y 10. Todas coinciden. Sirven de ejemplo la excepción de microempresa de DORA 30(3), el «sin coste adicional o a un coste determinado con anterioridad» del 30(2)(f) y el «must meet the same personnel security requirements» de PS-7. Los modales se conservan («incluirán por lo menos», «debería», «deberían», «debe cumplir»). No hay comillas sobre paráfrasis salvo el caso del issue 4. Las cláusulas de Mapa (DORA 28 y 29, EBA 54, 55, 107, CSF GV.SC) no se contrastaron una a una contra los textos en esta pasada; se revisaron su estructura, el formato de fuente no registrada y las discrepancias declaradas en las notas (SR-3 base y CP-2 base retirados, CP-8(2) y CP-7(1) por analogía con cobertura parcial). Las citas de Mapa que coinciden con las de Requisitos (SP 800-161, CSF, DORA 28 a 30) usan el mismo patrón de redacción.

«Cláusula contrastada con la fuente» sólo figura en las filas del README para cláusulas de los textos efectivamente leídos o, en 7 y 12 filas, con la aclaración «el valor sigue siendo criterio». ISO/IEC 27036 aparece sólo como «no se leyó ni se marca contrastada» en ambos README. Las cláusulas de SP 800-161 y CSF 2.0 enlazan a csrc.nist.gov (registrado) y declaran que el texto salió de nvlpubs.nist.gov. Esa convención ya se aprobó en la tanda 1.

## Fórmula de host no registrado

Las cláusulas de nvlpubs.nist.gov usan la fórmula única. Las de EUR-Lex y EBA añaden el dominio y un «aplica a …», y las de EBA omiten «ese host». Semánticamente son equivalentes y el lector ve «fuente no registrada» y el host, pero la v1 de la tanda 1 ya pidió una sola fórmula y la v2 la dio por cerrada en ese sentido. Las 13 y 21 citas contadas por el medidor son exactamente esas cláusulas.

## Trazabilidad STRIDE, parámetros y casos

Verificado por script en ambos patrones: toda fila STRIDE tiene mitigación, parámetro y caso existentes, el caso lista el parámetro de la fila, y ningún caso ni parámetro queda sin fila. Cada flujo lleva STRIDE o `sin_stride` con razón no vacía (Mapa: F06; Requisitos: F05). En Requisitos F05 es una lectura interna del catálogo sin identidad, secretos ni decisiones. La sección «Flujos sin análisis STRIDE» existe en los dos README. Las filas reasignadas de V04 se declaran en el README. `casos.json`, `contrato.json` (16 y 20 pruebas `proposed_not_tested`, autoridad `advisory`), `config.yaml` y `parametros.json` son coherentes entre sí. El modo de los casos es `parcial` y todo figura como «propuesto, sintético, no ejecutado» en README y Validacion.md.

## Simuladores y pruebas

Ambos simuladores escuchan en `127.0.0.1` con puerto efímero, usan `ProxyHandler({})` y una prueba verifica que `HTTP_PROXY` no los desvía. No hay otros destinos de red ni lectura de datos reales. Ejecución bajo `env -i` con `_venv-ola5`: 77 pruebas pasan en Mapa y 93 en Requisitos, como declaran las notas. `.atlas` completo (63 pruebas), `test_viewer.py` y las de OSCAL pasan. `f02.py audit` y `build_diagramas.py --check` y `build_pruebas.py --check` salen en 0. No se reejecutaron las 28 y 32 mutaciones de `config.yaml` de las notas, ni los casos de variantes defectuosas por separado.

## OSCAL y visor

`build_oscal.py --check` sale en 0. El componente de Mapa trae 16 controles (SR-6, SR-3(1), SR-2, RA-3(1), CP-2(7), CP-4, CP-7(1), CP-8(2), SA-9, PM-30, CM-8, AC-6, AC-3, SI-11, AU-3, AU-12) y el de Requisitos 17 (incluye IR-6(3), PS-7, SA-9(1), SA-9(5), SR-8). Ambos coinciden con las notas. El visor `Explorar/ATLAS.html` contiene los parámetros nuevos y su prueba pasa. Los commits de la tanda 1 no interactúan con estos archivos.

## Sin pérdidas ni em dashes

Contra origin/main no se pierde ningún flujo, caso, parámetro, nodo ni enlace del README en los dos patrones. Las líneas añadidas no contienen guiones largos escritos a mano. Los que aparecen son la plantilla de las etapas del README («**1 · Inventariar** — …»), que ya existe en origin/main para otros patrones.

</details>

## Archivos

<details>
<summary>File map</summary>

Diff completo: `git diff origin/main` en `/projects/sandbox/atlas-wt/ola-03-terceros`.

- Mapa de dependencia y concentración (3659e91): README, Validacion, Baseline, arquitectura, casos, config, contrato, diagrama, parametros, politica y `pruebas/test_mapa_dependencia_simulado.py`.
- Requisitos de seguridad en contratación (21944ef): los mismos archivos, con `pruebas/test_contratacion_simulado.py`.
- `.atlas/oscal/atlas-component-definition.json` (cb0ccb2) y `Explorar/ATLAS.html` (55acc66): derivados regenerados.

</details>

**Verdict**: APPROVED
