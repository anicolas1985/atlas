# Revisión global de la ola 10, dominio «08. Protección de Datos», ocho patrones elevados al rigor ADR-002 a ADR-010 (v1)

La rama `ola-08-datos` (HEAD 759e6be) eleva los ocho patrones del dominio 08 contra `origin/main`: ACME, Envelope encryption, Etiquetado, Separación de roles de administración y uso, DLP, Eliminación por propósito y retención, Roles separados y consultas parametrizadas, y Bóveda reversible. Cada patrón gana flujos, filas STRIDE con caso, parámetros con fundamento, casos de prueba y un simulador en `pruebas/` que solo escucha en 127.0.0.1. El diff toca únicamente los 8 patrones, `.atlas/oscal/atlas-component-definition.json`, `Explorar/ATLAS.html` y las seis revisiones por tanda. Esta pasada verificó lo que las revisiones por tanda no cubrían: el último fix (759e6be), la pérdida de amenazas o etapas entre `origin/main` y HEAD, y la coherencia entre los ocho patrones.

Watch for: (1) tres patrones citan fuentes en hosts que no están en `sources.json` y quedan declarados como hipótesis o fuente no registrada: ACME (rfc-editor.org, 10 citas), Eliminación (eur-lex.europa.eu, 7 citas) y Bóveda (listings.pcisecuritystandards.org, 4 parámetros sin contrastar); es una decisión pendiente del dueño de `sources.json`, **confirmed**. (2) «Roles separados y consultas parametrizadas» sigue por debajo de los umbrales de profundidad (7 nodos, 7 flujos, 11 parámetros, 11 casos), **confirmed**. (3) Ninguna amenaza ni etapa se perdió sin reemplazo, y el puntaje total baja de 739,5 a 620,0 como declaró el coder.

**Verdict**: APPROVED

## High-level view

El dominio quedó homogéneo: los ocho patrones usan la misma estructura (flujos F01 a F04 de canal, auditoría y respuesta, más flujos propios), cada fila STRIDE apunta a un caso V y los parámetros llevan fuente o la declaran como hipótesis. La estructura anterior se conserva: todos los IDs de flujo previos siguen en `arquitectura.json` y cada fila STRIDE previa tiene equivalente. Lo que cambió fue reasignación de casos (por ejemplo, los casos que no probaban su amenaza) y renombre de etapas en tres diagramas.

Los solapes entre patrones están registrados como dependencia sin editar al vecino: DLP y Etiquetado se reparten contenido y etiqueta, Bases de Datos nombra los patrones del dominio 07 y del 04, y Envelope, Tokenización, ACME y Roles de administración remiten la custodia y la rotación de claves a «Gestión de Claves». No hay cambios en otros dominios ni en `sources.json`.

La verificación mecánica pasa: 560 pruebas de los ocho patrones (simuladores y `test_politica`) más 32 de `.atlas/visual`, `build_oscal.py --check` con 0 desactualizados, y `f02.py refresh --apply` sobre una copia limpia de HEAD no cambia ningún derivado, incluido `Explorar/ATLAS.html`. El último fix (759e6be) queda coherente entre README, `arquitectura.json` y `parametros.json`.

<details>
<summary>Issues (4)</summary>

1. **Fuentes en hosts no registrados**: ACME, Eliminación y Bóveda citan textos leídos en hosts fuera de `sources.json` (rfc-editor.org, eur-lex.europa.eu, listings.pcisecuritystandards.org). Decidir en otra tanda si se registran; mientras tanto, las declaraciones del README alcanzan.
2. **Bases de Datos por debajo de los umbrales**: 7 nodos, 7 flujos, 11 parámetros y 11 casos frente a 8, 9, 12 y 12. Es el patrón más corto de la ola; si el umbral es exigible, sumar un flujo con su caso en una tanda posterior.
3. **Cuatro parámetros sin contrastar en Bóveda**: rol de destokenización separado, token no derivable, tope de destokenizaciones y token distinguible dependen del suplemento PCI y quedan como hipótesis. Contrastarlos cuando el host se registre.
4. **Constancia imprecisa en el cierre técnico**: `cierre-tecnico.md` dice que los elementos quitados en DLP y Privacidad «no se reubicaron uno por uno»; en realidad todos tienen reemplazo (ver «Diff estructural»). Corregir la frase si el cierre se publica.

</details>

<details>
<summary>Details</summary>

### Diff estructural: amenazas, flujos y etapas

Corrí un script propio (fuera del repo) que compara, para cada patrón, las filas del bloque `atlas:stride` y los flujos de `arquitectura.json` entre `origin/main` y HEAD, y los controles y riesgos de `diagrama.json`. Resultado confirmado: todos los IDs de flujo previos siguen presentes y las 56 filas STRIDE previas (7 por patrón) tienen equivalente en HEAD. Cuatro filas cambiaron de forma y conviene tenerlas a la vista.

En Separación de roles de administración y uso, la fila F02 «Claves sin rotar durante años» salió como F02 con etiqueta D y volvió como F05 con etiqueta I (**confirmed**, README línea 341). El cambio de etiqueta está explicado en el README (el daño es divulgación sostenida, no denegación) y la amenaza no se pierde. En Bóveda, las dos filas de F01 («asociación valor y token accesible», «consumidor destokeniza sin permiso») pasaron a F05 y F06, que son los flujos nuevos que las contienen. En Bases de Datos, «La auditoría guarda datos sensibles» (F02) quedó cubierta por la F04 «El registro guarda credenciales, tokens o valores sensibles» (V04); F02 conserva en HEAD otras amenazas de su propio flujo. En DLP y Eliminación, las filas de F03 y F01 (suplantación) se reformularon («se bloqueó», «se negó la solicitud») y la de Eliminación se reasignó a F08, de modo que la amenaza de pedir la eliminación ajena queda cubierta por V05 en lugar de V02.

Las etapas del diagrama cambiaron así. Envelope y ACME sumaron una etapa «Administrar» y Envelope renumeró «No filtrar» a la 5. DLP renombró «Identificar» a «Clasificar», «Evidenciar» a «Excepciones» y agregó «Administrar». Eliminación rehízo las cuatro etapas (Definir, Decidir, Eliminar, Copias, Evidencia). Comparé el texto de cada control y riesgo viejo contra el diagrama nuevo y todos aparecen con cobertura de palabras de al menos 80 %; los únicos elementos que salieron como tales son tres, y los tres están justificados:

El fundamento CA-5 de DLP (plan de acciones y hitos, que no sostiene una excepción de flujo) lo reemplazan AC-4, AC-4(1), AC-4(4), AC-21 y AC-16. El fundamento PT-2 de Eliminación (autoridad para tratar datos, no plazo) lo reemplaza PT-3. El riesgo «No se puede explicar un bloqueo» de DLP lo reemplazan «No se puede demostrar qué decisión se tomó» (V11) y «La respuesta revela por qué se bloqueó» (V10). OSCAL refleja los dos controles retirados, y son los únicos controles que `origin/main` tenía y HEAD ya no (**confirmed**, comparación de `atlas-component-definition.json`).

### Coherencia entre los ocho patrones y con los dominios vecinos

El reparto DLP/Etiquetado es consistente en ambos sentidos: Etiquetado declara fuera de alcance la inspección de contenido y remite a DLP, y DLP lista la clasificación como dependencia («usa estas etiquetas y no las define»). La parte de claves está repartida con el mismo criterio en los cuatro patrones que la tocan: Gestión de Claves deja el ciclo de vida y la custodia a otro patrón de la capacidad, Envelope remite la gestión del ciclo de vida de claves, Tokenización remite la rotación y el respaldo de la clave de la bóveda y ACME remite la gestión de claves y el cifrado al mismo dominio. Ninguno afirma cubrir lo de otro. Los cuatro registran la identidad como dependencia del dominio 04 y la auditoría de la plataforma como dependencia del dominio 10.

Bases de Datos nombra explícitamente a «Validación en servidor y consultas parametrizadas» (dominio 07) y a «Autorización por objeto y tenant» (dominio 04), declara el solape en «consultas parametrizadas» y rol mínimo, y aclara que no editó ninguno de los dos (README líneas 477 y 478). Los ocho patrones usan la misma redacción para la decisión abierta sobre el OWASP Cheat Sheet Series (ADR-009), con la lista de parámetros afectados.

### Último fix 759e6be (Bases de Datos)

El commit cambia cuatro archivos. La fila F04 del STRIDE y su equivalente en `arquitectura.json` pasan a «El registro guarda credenciales, tokens o valores sensibles», igual que la mitigación. El parámetro «Credencial propia por servicio y rol» agrega que la credencial de administración es distinta de las de lectura y escritura, que la presenta solo el servicio de migraciones, y que dónde se guarda y quién puede leerla queda como práctica manual. La misma redacción aparece en el README (líneas 345 y 434) y en `arquitectura.json` (línea 208), por lo que no hay divergencia entre los tres archivos (**confirmed**). El caso V07 prueba solo que las credenciales de otros roles se rechazan con 401; la restricción «la presenta solo el servicio de migraciones» no tiene caso propio, y el texto ya la deja como práctica manual.

### sources.json, otros dominios y derivados

`git diff origin/main --name-only` no incluye `sources.json` ni archivos de otros dominios. Solo cambian los 8 patrones, `.atlas/oscal/atlas-component-definition.json`, `Explorar/ATLAS.html` y las seis revisiones. Sobre una copia de HEAD exportada con `git archive`, `f02.py refresh --apply` dejó `ATLAS.html` con el mismo hash y no cambió ningún otro archivo versionado; `f02.py audit` informa 0 errores estructurales y 0 enlaces sin resolver. `build_oscal.py --check` da «Desactualizados: 0» y los ocho patrones tienen entre 9 y 18 controles NIST cada uno (por ejemplo ACME 13, Envelope 9, DLP 18, Eliminación 9).

### Secretos, certificados y red en las pruebas

No hay claves, certificados ni tokens reales versionados. Las únicas cadenas con aspecto de PEM están en `test_acme_simulado.py` (líneas 53 y 54) y son sintéticas («SINTETICO-CERT», «SINTETICO-CLAVE»). Los `__pycache__` están ignorados por git y no hay ninguno rastreado. Los ocho simuladores abren `ThreadingHTTPServer(("127.0.0.1", 0), ...)` y no hay otro `bind`, `connect` ni `urlopen`. Las únicas direcciones no loopback son `10.255.255.1:3128`, que aparece como valor de `HTTP_PROXY` en una prueba que comprueba que el cliente ignora el proxy del entorno. Hay también una prueba por patrón que afirma que el simulador solo escucha en loopback. Las claves de las pruebas de Envelope son efímeras y distintas en cada simulador.

### Pruebas y puntaje

Pasan los 8 conjuntos: ACME 86, Envelope 76, Etiquetado 66, Roles de administración 63, DLP 65, Eliminación 68, Bases de Datos 60 y Bóveda 76 (incluyen `test_politica` del patrón); `.atlas/visual` pasa 32. `medir_profundidad.py --brechas` da total 620,0 sobre los 94 patrones, igual que el valor del coder, y 29,0 corresponden a este dominio: ACME 10,0 (10 fuentes no registradas), Eliminación 7,0 (7) y Bóveda 12,0 (4 parámetros sin contrastar a 2 puntos más 4 fuentes no registradas). Los otros cinco patrones puntúan 0. No hay incoherencias, parámetros sin fundamento ni filas STRIDE sin caso en ninguno. Los umbrales de profundidad los cumplen ACME, Envelope y Bóveda (nivel A); los demás tienen faltantes: Bases de Datos nodos, flujos, parámetros y casos; Roles de administración zonas y flujos; DLP, Eliminación y Etiquetado flujos.

### Fuentes en hosts no registrados

El README de cada patrón afectado declara la situación en su apartado de límites y marca los parámetros como hipótesis cuando la fuente no alcanza. En Bóveda, el README (línea 559) lista los cuatro parámetros afectados. No bloquea: la declaración cumple el criterio de ADR-009, y registrar un host es una decisión sobre `sources.json`, que esta ola no debía editar.

</details>

<details>
<summary>Mapa de archivos</summary>

Diff completo: `git diff origin/main` (96 archivos).

- Cada patrón (10 archivos de contenido, más `pruebas/`): `README.md`, `Baseline.md`, `Validacion.md`, `arquitectura.json`, `casos.json`, `config.yaml`, `contrato.json`, `diagrama.json`, `parametros.json`, `politica.json` ampliados y un simulador nuevo en `pruebas/`.
- `.atlas/oscal/atlas-component-definition.json`: controles NIST por patrón, con CA-5 y PT-2 retirados.
- `Explorar/ATLAS.html`: derivado regenerado.
- `.atlas/decisiones/evidencia/ola-08/revisiones/`: seis revisiones por tanda (v1 y v2).

</details>
