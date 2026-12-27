# Dominio 13 Resiliencia y Recuperación: 5 patrones elevados al rigor ADR-002 a ADR-010 (global v2)

Esta pasada verifica las correcciones de la global v1. El commit 4437a92 cambia cuatro archivos de texto: declara en el README de Operación degradada el retiro de `rpo`, declara en el de Restauración ordenada el renombre `environment.*` a `recovery_env.*` y la relación con Recuperación limpia, y agrega la relación inversa en el README de Recuperación limpia. Las tres declaraciones coinciden con `config.yaml`, `politica.json`, `contrato.json`, el simulador y `main`. Las 361 pruebas pasan, `f02.py audit` da 0 errores y 0 enlaces sin resolver (gap_count 97), los tres `--check` dan 0 desactualizados y fuera del dominio solo cambian el OSCAL, el visor y las revisiones.

Watch for: (1) la explicación de v1 punto 4 es cierta, pero el efecto no es solo cosmético: con `fuente` en forma `NIST SP 800-53 CP-2`, `build_oscal.py` no vincula la regla y el control sale en OSCAL con "Fundamento citado por el patrón; sin regla de política asociada", en Restauración ordenada y Copia segregada (confirmado, no bloqueante). (2) `Explorar/ATLAS.html` coincide byte a byte con la salida del generador, salvo el hash de revisión embebido (confirmado, no bloqueante). (3) La nota de `rpo` dice que el RPO "es de Continuidad del Negocio", pero el patrón vive en esa misma capacidad (confirmado, redacción).

**Verdict**: APPROVED

## High-level view

Las tres correcciones de v1 quedan aplicadas. Operación degradada modela RTO (activación) y MTD (tope y escalamiento) y ninguna regla usa el RPO; el README y `parametros.json` ya no lo piden. Restauración ordenada y Recuperación limpia se remiten entre sí y explican los 60 minutos y las 12 horas como valores de laboratorio independientes.

El formato de `fuente` sigue sin unificar. La razón dada es verdadera, pero la consecuencia no se declaró: en Restauración ordenada y Copia segregada se pierde el vínculo regla-control en OSCAL.

<details>
<summary>Issues (3)</summary>

1. **`fuente` con prefijo pierde el vínculo regla-control en OSCAL** (confirmado) — en Restauración ordenada y Copia segregada los controles NIST citados en reglas con `NIST SP 800-53 X` salen con "sin regla de política asociada". Declararlo en los README afectados, o pasar `fuente` a id pelado y regenerar OSCAL en una pasada posterior (no bloqueante).
2. **Nota de `rpo` dice que el RPO es de Continuidad del Negocio** (confirmado) — el patrón pertenece a esa capacidad. Cambiar a "es del análisis de impacto y de Backup y Restauración" (redacción, no bloqueante).
3. **Hash de revisión del visor un commit atrás** (confirmado) — `ATLAS.html` registra 4437a92 y HEAD es 1936f3d. Es inherente a confirmar el visor; no requiere acción.

</details>

<details>
<summary>Details</summary>

### Formato de `fuente` y el generador OSCAL

`build_oscal.py` (líneas 56 a 60) solo vincula una regla de `politica.json` con un control si `CTRL.fullmatch(r["fuente"])` acepta el valor completo, es decir un id pelado como `CP-2` o `CP-9(1)`. Con `NIST SP 800-53 CP-2` el vínculo no se hace, así que la explicación dada es cierta. El control igual aparece en OSCAL si el texto del diagrama lo cita, pero su descripción cae al texto de relleno. Medido en `atlas-component-definition.json`: Operación degradada no tiene requisitos sin regla; Restauración ordenada tiene los 11 sin regla y Copia segregada los 14, ambas con `fuente` prefijada. Ejercicio de falla también tiene los 10 sin regla, pero sus `fuente` son `Principles of Chaos Engineering` y similares, que no son ids de control, así que no es el mismo problema.

El formato prefijado es minoritario en el repositorio (21 casos contra 783 ids pelados) y Restauración ordenada ya lo usaba en `main` para tres reglas. `--check` pasa porque el OSCAL committed se generó con el mismo código. Lo que falta es declararlo: quien lea el OSCAL de esos dos componentes no verá qué regla respalda cada control. Acción posible: una línea en cada README afectado, o normalizar y regenerar.

### Nota de `rpo` en Operación degradada

`main` tenía `rpo: approved-by-BIA` en `contrato.json` (línea 72) y `config.yaml` solo `continuity.rto`. La rama ya no tiene `rpo` en ningún archivo del patrón salvo el paso de adopción del README (línea 558), donde figura como contenido del análisis de impacto. El RTO de 4 horas y el MTD de 24 están en el ejemplo de F05 de `contrato.json` (líneas 55 y 56) y en los datos del simulador, no en `config.yaml`, como dice la nota. Un matiz: la nota dice que el RPO "es de Continuidad del Negocio y de Backup y Restauración", pero el propio patrón pertenece a Continuidad del Negocio; la frase debería decir que es del análisis de impacto.

### Relación entre Restauración ordenada y Recuperación limpia

Los README declaran los dos valores con el mismo número que `config.yaml` (`ttl_minutes: 60` y `ttl_hours: 12`). La remisión de Restauración ordenada a Recuperación limpia (línea 547) y la inversa (línea 577) cierran el vínculo que v1 señaló. Los otros tres patrones siguen sin referenciarse entre sí, pero v1 solo pidió esta relación.

### Visor Explorar/ATLAS.html

Regeneré en un directorio temporal con `search.py --graph | viewer.py` (PyYAML 6.0.3). Dos corridas consecutivas dan el mismo resultado (determinista). Contra el archivo committed, la única diferencia es el campo `revision` del grafo embebido (línea 35): el committed trae 4437a92 y la regeneración trae HEAD, 1936f3d. Reemplazando ese hash, la salida es idéntica byte a byte (mismo tamaño, 4.588.274 bytes). Esto cierra la reserva de v1.

### Verificaciones sin hallazgos

El renombre `recovery_env.*` (`politica.json` líneas 53 y 59, simulador líneas 126 a 129 y 457, `config.yaml` línea 18) y su motivo (`environment: synthetic_lab` sigue en `config.yaml`) coinciden con la nota. Las pruebas dan 71, 68, 88, 67 y 67 aprobadas, y `git status` queda limpio tras las corridas. El diff 711e0d2..1936f3d no toca bloques Mermaid, así que los ids no cambian.

</details>

<details>
<summary>File map</summary>

Diff completo: `git diff origin/main` en la rama `ola-13-resiliencia`. Correcciones revisadas: `git diff 711e0d2 1936f3d`.

- `Operación degradada derivada de BIA/README.md` y `parametros.json`: retiro de RPO declarado y fila de objetivos con RTO y MTD.
- `Restauración ordenada por dependencias/README.md`: nota del renombre de rutas y relación con Recuperación limpia.
- `Recuperación limpia con credenciales independientes/README.md`: relación con Restauración ordenada.
- `Explorar/ATLAS.html`: visor regenerado (revisión embebida 4437a92).
- `.atlas/decisiones/evidencia/ola-13/revisiones/2026-12-27-121300-review-global.md`: revisión global v1.

</details>
