# Tanda 1 de la ola 10, dominio 08 Protección de Datos: Envelope encryption, DLP por clasificación y Eliminación por propósito (v2)

El commit ce8f4fc atiende los siete hallazgos de la v1 en seis archivos de contenido y el visor regenerado. Los tres README declaran ahora la decisión abierta sobre el OWASP Cheat Sheet Series (ADR-009) con la lista de parámetros afectados, la fila STRIDE F02 de DLP cita el caso que la prueba, el apartado «Flujos sin análisis STRIDE» quedó coherente, la fila de suplantación duplicada de Eliminación se eliminó y el texto de F03 se ajustó a cada patrón. Volví a correr las pruebas (76, 65 y 68 pasan, incluido `test_politica.py` de cada patrón) y `f02.py audit` no da errores estructurales ni enlaces sin resolver. Sobre el bloqueante de la v1: dejar los cinco parámetros como `revisada` con la decisión abierta declarada sigue la práctica ya fusionada en el dominio 07, y lo acepto con una salvedad para el dueño de ADR-009.

Watch for: (1) **confirmado**, la lectura literal de ADR-009 («dejan el valor actual como hipótesis declarada y lo reportan») es más estricta que lo que hicieron el dominio 07 y esta tanda; no bloquea, pero conviene que el dueño de ADR-009 confirme la lectura. (2) **possible**, la fila F08 de Eliminación sigue etiquetada D para una solicitud que vence sin respuesta. (3) **confirmado**, las citas siguen sin revisión independiente según los README.

**Verdict**: APPROVED

## High-level view

El bloqueante de la v1 se resolvió con la misma forma que el dominio 07. Los README de Envelope (tres parámetros), DLP y Eliminación (uno cada uno) agregan la nota «Uso del OWASP Cheat Sheet Series como fuente: decisión abierta del programa» con enlace a ADR-009, nombran los parámetros que dependen de esa decisión y dicen qué cubre el control NIST que queda y qué no. Los parámetros siguen `revisada`. El dominio 07 hace exactamente eso: «Datos excluidos del registro» figura como `revisada` en todos los patrones del dominio 07, con una nota equivalente en «Separación de configuración y secretos» (línea 437), que ya está en `main`. Exigir hipótesis aquí dejaría al dominio 08 con un criterio distinto al de patrones fusionados, y el cambio de criterio le corresponde al dueño de ADR-009, no a una tanda.

DLP F02 cita ahora «Campos del evento de decisión» (V11), y el README, el `arquitectura.json` y la etiqueta «el bloqueo que no se registra es repudio» coinciden. En Eliminación, la fila F01 duplicada salió y se conservó la de F08, con la explicación en «Filas reasignadas y nuevas». Las amenazas de F03 dicen «se bloqueó» (DLP) y «se negó la solicitud» (Eliminación), y el `diagrama.json` de Eliminación se actualizó con el mismo texto.

Nada se quitó de lo que revisé en la v1: los IDs de flujos, casos y parámetros no cambiaron en ce8f4fc, solo salió una fila STRIDE, que era duplicada. El visor `Explorar/ATLAS.html` se regeneró y contiene el texto nuevo.

<details>
<summary>Issues (3)</summary>

1. **Lectura de ADR-009 para los cinco parámetros apoyados en OWASP (confirmado, no bloqueante)**: Envelope V04, V05 y V07, DLP V04 y Eliminación V04 siguen `revisada` con la decisión declarada, como el dominio 07. Pedir al dueño de ADR-009 que confirme esa lectura; si resuelve que corresponde hipótesis, hay que cambiarlo en los dominios 07 y 08 a la vez, no solo aquí.
2. **Etiqueta D en Eliminación F08 (possible)**: «La solicitud queda sin respuesta y vence el plazo legal» es incumplimiento de plazo del responsable, no agotamiento de un servicio. Verificar con el dueño del patrón si se prefiere R; el README lo explica como denegación del derecho del titular y no cambió desde la v1.
3. **Revisión independiente de las citas pendiente (confirmado)**: Los README declaran que las citas no tuvieron revisión independiente. Esta revisión y la v1 cubren una muestra (SP 800-53 contra OSCAL 5.2.0, SP 800-38D, 800-57, 800-88, 800-122 y tres hojas de OWASP); el texto del RGPD no se contrastó. Lo no cubierto sigue pendiente.

</details>

<details>
<summary>Details</summary>

## Decisión sobre los parámetros apoyados solo en OWASP

ADR-006 dejó fuera de la aprobación del 2026-12-22 el uso del OWASP Cheat Sheet Series, y ADR-009 conserva la decisión como abierta. Su consecuencia dice que las olas que dependan de una decisión abierta «dejan el valor actual como hipótesis declarada y lo reportan». ADR-004 (punto 4) agrega que, si el texto citado apenas trata el tema, el valor sigue siendo hipótesis de laboratorio.

Leídas en sentido literal, esas dos reglas pedirían `hipotesis` para Envelope «Material de claves fuera de los registros», «Datos excluidos del registro» y «Clave maestra no exportable», y para «Datos excluidos del registro» en DLP y Eliminación. No lo exijo por tres razones. Primero, la práctica fusionada del dominio 07 es la contraria y es explícita: «Datos excluidos del registro» está `revisada` en los patrones de 07 con la nota de decisión abierta, y en «Separación de configuración y secretos» ocho de nueve parámetros dependen de OWASP bajo la misma nota. Segundo, la nota de esta tanda reporta lo que ADR-009 pide reportar: qué parámetros dependen de la decisión, qué cubre el control NIST (AU-3 «no dice qué excluir»; SC-12 «no dice que la clave maestra no se exporte») y que el valor depende de la aprobación. Tercero, cambiar el criterio solo para el dominio 08 dejaría dos prácticas distintas para el mismo caso, y la única forma coherente de cambiarlo es una decisión del dueño de ADR-009 aplicada a ambos dominios.

El costo de esta lectura es que `revisada` sobre un valor que la propia nota llama «apoyado solo en» un control de cobertura parcial roza el punto 4 de ADR-004. Queda anotado como salvedad (Issue 1) y no como bloqueo, porque el programa ya aceptó ese costo en 07.

## Verificación de las correcciones de la v1

Los hallazgos 2, 3, 4 y 6 de la v1 están resueltos y coinciden entre archivos. DLP F02 cita V11 en `arquitectura.json` y en el README, y la explicación de etiquetas dice «el bloqueo que no se registra». El apartado «Flujos sin análisis STRIDE» dice ahora «Ninguno: todos los flujos cruzan un límite de confianza o tocan identidad, secretos, claves o datos sensibles, y tienen filas STRIDE», sin la frase sobre flujos «declarados aquí». Eso es lo que `arquitectura.json` sostiene: no hay `sin_stride` en ninguno de los tres. Eliminación pasó de 15 a 14 filas STRIDE (F08 conserva S y D), y el README no menciona ya la fila F01 de suplantación en su tabla.

El hallazgo 5 de la v1 (categoría D en F08) quedó sin cambios y sigue como `possible`. El hallazgo 7 es estructural y depende de una revisión independiente que esta tanda no puede darse a sí misma.

## Comprobaciones

Instalé `pyyaml` y `pytest` en un directorio temporal fuera del repositorio. Pasaron 76 pruebas en Envelope, 65 en DLP y 68 en Eliminación, que incluyen la coherencia de `config.yaml` con `politica.json`. `f02.py audit` informa `structural_errors: []` y `unresolved_links: []`. El árbol de trabajo quedó sin cambios, salvo este archivo. No volví a descargar los PDF de NIST ni a leer el RGPD, y la verificación de citas de la v1 sigue vigente porque ce8f4fc no toca citas ni parámetros. `validar.py` no se corrió por falta de `jsonschema`.

</details>

<details>
<summary>File map</summary>

Revisión de `git diff origin/main` en `/projects/sandbox/atlas-wt/ola-08-datos`, con foco en ce8f4fc.

- Envelope, DLP y Eliminación `README.md`: nota de decisión abierta de OWASP, apartado de flujos sin STRIDE y textos de STRIDE ajustados.
- DLP `arquitectura.json`: fila F02 reasignada a V11 y amenaza de F03 reformulada.
- Eliminación `arquitectura.json` y `diagrama.json`: fila F01 duplicada eliminada y amenaza de F03 reformulada.
- `Explorar/ATLAS.html`: visor regenerado.

</details>

**Verdict**: APPROVED
