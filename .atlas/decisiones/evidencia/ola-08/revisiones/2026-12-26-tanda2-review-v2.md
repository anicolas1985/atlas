# Tanda 2 de la ola 10, dominio 08 Protección de Datos: Emisión y renovación ACME y Etiquetado y control de transferencia (v2)

El commit e57a12b atiende la v1 tocando solo `README.md` y `parametros.json` de ACME (más el visor y el export OSCAL regenerados). Los tres hallazgos confirmados o probables de la v1 quedaron resueltos: V02 y V13 citan ahora «apartados 5.3.4 y 5.3.6» de SP 800-57, la frase sobre el registro distingue host y prefijo, y V07, V09 y V11 pasaron a `hipotesis`. Los dos hallazgos «possible» (categoría D de F02 y taxonomía de cinco valores en Etiquetado) se dejaron sin cambio con una justificación que se sostiene. Corrí las 86 y 66 pruebas con Python 3.11 y `pylib` bajo `env -i` (todas pasan), `f02.py refresh` (0 desactualizados, sin errores estructurales ni enlaces sin resolver) y `build_oscal.py --check` (0 desactualizados). El árbol de trabajo quedó limpio.

Watch for: no queda nada bloqueante. El patrón ACME conserva 10 puntos de «fuente no registrada» en la medición hasta que el dueño registre el prefijo de la RFC 8555 (decisión 2 de las notas); es una decisión ya planteada, no un defecto del cambio.

**Verdict**: APPROVED

## High-level view

La corrección de citas de ACME quedó completa. En `parametros.json` y en el README no queda ninguna aparición de «5.3.5» ni de «se RECOMMENDED», y ninguna de «ese host no figura». Las citas de RFC 8555 dicen ahora que la RFC no figura en `sources.json` y que `www.rfc-editor.org` sí figura con otras RFC; las de SP 800-57 dicen que falta el prefijo del PDF de `nvlpubs.nist.gov`.

Los parámetros V07, V09 y V11 conservan la cita y la declaran no registrada, pero ya no figuran como `revisada`. Eso cumple ADR-006 sin tocar `sources.json`, como pedía la restricción de la ola. El README de ACME marca los tres con «hipótesis de laboratorio, sin fundamento normativo» y el conteo de hipótesis pasa a seis de 17.

En Etiquetado no hubo cambios de contenido tras la v1. El coder justificó mantener la categoría D de F02 y la taxonomía de cinco valores; ambas justificaciones son coherentes con el diseño.

<details>
<summary>Issues (1)</summary>

1. **Fuente de la RFC 8555 sin registrar (confirmado, decisión del dueño)** - la medición de ACME sigue en 10 puntos porque cuenta las citas no registradas aunque el parámetro sea hipótesis. Registrar el prefijo `https://www.rfc-editor.org/rfc/rfc8555` en `sources.json` en una ola con permiso para editarlo; después V07, V09 y V11 podrían volver a `revisada`.

</details>

<details>
<summary>Details</summary>

## Atención de los hallazgos de la v1

El apartado de SP 800-57 se corrigió en las dos filas que lo tenían (V02 y V13), y la lista de apartados leídos del README pasó de «5.3.5, 5.3.6» a «5.3.4, 5.3.6». La afirmación de fondo no cambió, y la v1 ya la había contrastado con el PDF: el criptoperiodo de la clave de firma termina en el notAfter del último certificado emitido, con un máximo recomendado de uno a tres años. El cambio es solo de ubicación.

La nueva fórmula del registro es exacta: para la RFC 8555 dice que no figura el prefijo y aclara que el host sí figura; para SP 800-57 dice que no figura `nvlpubs.nist.gov` y que falta el prefijo del PDF. Es una variante distinta de la fórmula «ese host no figura en sources.json» de olas anteriores, que sigue en esos patrones. Esa unificación queda fuera del alcance de esta tanda.

V07, V09 y V11 mantienen la cláusula con su fuerza normativa intacta (MUST de 128 bits en el token, «deberían asegurar» en destinos públicos como recomendación, MUST de rechazo en PEM). Bajarlos a `hipotesis` no altera las pruebas del simulador ni las filas STRIDE, que siguen apuntando a los mismos parámetros y casos. Los 86 casos pasan, igual que antes.

## Hallazgos que se dejaron sin cambio

La fila F02 de Etiquetado (catálogo caído) conserva la categoría D. La nota del coder explica que la categoría describe la amenaza al servicio y que el diseño responde con fail-closed; la divulgación que sugiere la frase solo ocurriría con una configuración abierta, y el caso V13 mata esa variante. La redacción de la amenaza («transfiere sin poder verificar») sigue describiendo el fallo abierto, pero el README cierra la categoría con «porque el control deja de proteger». Queda aceptado; si el dueño prefiere I o E, solo cambia la categoría de la fila.

La taxonomía de cinco valores sigue sin variante defectuosa. El criterio de V05 prueba que un valor fuera de la lista vigente se rechaza (`ultra-secreto` da 422 con `etiqueta_fuera_de_taxonomia`) y que uno válido pasa, y la lista es la de `config.yaml`. Ampliar la lista es un cambio de política (F08, V12), no una falla de V05. El README declara los tres valores como ilustrativos del laboratorio.

## Derivados

El commit regenera el export OSCAL (69 líneas) y el visor; `--check` y `refresh` dan 0 desactualizados. El visor no indexa el texto de las cláusulas (el conteo de las cadenas nuevas en el HTML es 0), así que la corrección de las citas se verificó en las fuentes y no en el visor.

</details>

## Archivos

<details>
<summary>File map</summary>

El commit e57a12b cambia `Emisión y renovación ACME/README.md` (fórmula del registro, apartados 5.3.4 y 5.3.6, «la RFC recomienda (RECOMMENDED)») y `parametros.json` (mismas citas, V07, V09 y V11 en `hipotesis`), además de `.atlas/oscal/atlas-component-definition.json` y `Explorar/ATLAS.html` regenerados. Etiquetado no cambia respecto de la v1. Diff completo: `git diff 15e6572`.

</details>

**Verdict**: APPROVED
