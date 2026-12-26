# Gobierno y Riesgo: seis patrones elevados al rigor ADR-002 a ADR-010 (revisión global v1)

La rama `ola-01-gobierno` (11 commits sobre `8f14260`, que coincide con `origin/main`) eleva los seis patrones del dominio 01: riesgo residual, evaluación por resultados observables, cobertura de telemetría, decisión delegada, revisión de diseño mediante ADR y registro de aplicabilidad. Cada patrón pasa a tener entre 16 y 21 parámetros y casos, STRIDE por flujo administrativo o que cruza un límite de confianza, flujos `sin_stride` con razón, un simulador local en 127.0.0.1 y control NIST visible en OSCAL. Todo queda «propuesto, sintético, no ejecutado» (`contrato.json` en `proposed_not_tested`, todas las pruebas `not_run`, todos los casos `parcial`). Las verificaciones mecánicas pasan; las preocupaciones restantes son de contenido y no bloquean.

Watch for: (1) entre 7 y 16 parámetros por patrón quedan en `hipotesis` y varias cláusulas vienen de `nvlpubs.nist.gov`, host fuera de `sources.json`; están declaradas «fuente no registrada» (possible, ya señalado en la tanda 2, sigue abierto); (2) la decisión de seguir o no SP 800-37 R-4 en la delegación de aceptación de riesgo sigue pendiente del usuario (confirmed, declarada); (3) `Explorar/ATLAS.html` no se pudo verificar como regenerado desde el estado final (possible, ver Issues).

**Verdict**: APPROVED

## High-level view

La elevación es homogénea. Los seis patrones comparten la misma estructura de artefactos y los IDs de casos (V01 en adelante) coinciden entre `casos.json`, `contrato.json`, `parametros.json`, `arquitectura.json`, `Validacion.md` y README. Cada fila STRIDE apunta a un parámetro y a un caso existentes.

El rigor de fuentes se respeta donde más cuesta. ISO/IEC 27001 aparece solo como «no leída» y sin cláusula, y 27005 y 31000 no se marcan contrastadas en ningún archivo tocado. Los controles de 800-53 se contrastan con el catálogo OSCAL local, y los hosts no registrados (nvlpubs.nist.gov, cognitect.com) se declaran en cada cláusula.

«Revisión de diseño mediante ADR» documenta su diferencia con `.atlas/decisiones/` en una tabla que coincide con los ADR reales (secciones, estados, «Propuesto para revisión» de ADR-001, excepción de ADR-009 del 2026-12-22). No se toca ningún ADR existente ni `Explorar/GraphRAG/`.

Los enlaces a `01. Gobierno y Riesgo/Políticas/` y los IDs de política quedan intactos: el diff no modifica ese directorio y los README enlazados resuelven.

<details>
<summary>Issues (4)</summary>

1. **Hipótesis con cláusulas de host no registrado** (possible) — en los seis patrones hay hipótesis cuya cláusula viene de nvlpubs.nist.gov. La regla pide hipótesis solo con fuentes registradas. Decidir si basta la declaración o registrar el host (propuesto en las notas).
2. **Proporción alta de hipótesis en dos patrones** (confirmed) — «Registro de aplicabilidad y evidencia» tiene 15 de 20 parámetros en `hipotesis` y «Cobertura de telemetría» 16 de 21. El valor recomendado de la mayoría es de laboratorio. Mantener la declaración y no promoverlos a `revisada` sin fuente.
3. **ATLAS.html sin verificación** (possible) — el repo no documenta un comando de `--check` para `Explorar/ATLAS.html`, así que no se comprobó que el commit `1595cdd` refleje el estado final tras el commit de evidencia `ddb69a4` (que solo toca `.atlas/decisiones/evidencia/`). Confirmar con la herramienta del repo antes del merge.
4. **Evidencia con fila pendiente** (confirmed) — `.atlas/decisiones/evidencia/ola-01/revisiones/README.md` deja la revisión global como «_pendiente_». Completar con este archivo, el HEAD revisado y el veredicto al cerrar la ola.

</details>

<details>
<summary>Details</summary>

## Verificación mecánica ejecutada

Sobre el HEAD de la rama: `f02.py audit` sin errores estructurales ni enlaces sin resolver, `f02.py refresh` sin cambios en el árbol, `build_oscal.py --check`, `build_diagramas.py --check` y `build_pruebas.py --check` en 0 desactualizados, tests de `.atlas/feature-02` y `.atlas/visual` (53 pasan) y las pruebas de los seis patrones bajo `env -i` (96, 131, 97, 92, 99 y 101 pasan). `.atlas/feature-02/derived/` no existe. Los seis patrones tienen su ID en el export OSCAL.

Un script propio comparó los seis patrones: cada ID V## de `casos.json` aparece en contrato, parámetros, arquitectura, Validacion.md y README; el criterio de cada prueba del contrato es idéntico al criterio del caso; ningún flujo tiene STRIDE y `sin_stride` a la vez ni queda vacío; ninguna fila STRIDE referencia un parámetro o caso inexistente; todo parámetro tiene al menos un caso.

## Estándar de fuentes y hosts no registrados

Los parámetros en `hipotesis` conservan cláusulas leídas del PDF en nvlpubs.nist.gov y las declaran con la fórmula «fuente no registrada: ese host no figura en sources.json» (22 en riesgo residual, 19 en cobertura, 15 en delegada, 13 en evaluación, 5 en registro). En ADR, las cuatro cláusulas de Nygard declaran lo mismo para cognitect.com. La regla de la ola dice «hipótesis con cláusula solo de fuentes registradas; si no, hipótesis declarada sin inventar cita». La declaración cumple la parte de transparencia, pero no la letra de la regla; la tanda 2 ya lo marcó como posible y sigue sin resolverse. La decisión es del dueño: registrar nvlpubs.nist.gov o bajar esas cláusulas.

«Registro de aplicabilidad y evidencia» sale de 0 a 18 controles NIST en OSCAL. Su etiqueta de fundamentos dice «ISO/IEC 27001 no leída» y el README repite que no sostiene ninguna cláusula, lo que cumple la regla de normas de pago.

## Alineación de «Revisión de diseño mediante ADR» con .atlas/decisiones/

La tabla de diferencias del README (líneas 246 a 280) coincide con ADR-002, ADR-009 y el encabezado de ADR-001. La plantilla del patrón usa «**Estado**:» con dos puntos mientras los ADR usan una raya; el README lo anota como diferencia tipográfica. El patrón dice que no migra los ADR existentes y el diff lo confirma. Queda como decisión del usuario si se alinean los ADR existentes con las secciones nuevas (amenazas, riesgo residual, trazabilidad, fecha de revisión), brecha declarada en las notas.

## Solapamiento entre patrones 1, 4 y 5

El patrón 4 (delegada) es dueño de las reglas de delegación, y el patrón 1 asigna autoridad de aceptación por severidad. La tanda 2 ya registró que SP 800-37 R-4 es más estricto que esa asignación y que la decisión es del usuario; el patrón 1 no enlaza al 4 (señalado en la tanda 2). Se mantiene como discrepancia abierta, no como defecto de esta rama. 

Diff completo: `git diff 8f14260`. `Explorar/ATLAS.html` es binario y no se leyó.

</details>

<details>
<summary>File map</summary>

- `01. Gobierno y Riesgo/Gestión de Riesgos/Patrones/Tratamiento y aceptación de riesgo residual/`: artefactos elevados y simulador de aceptación.
- `01. Gobierno y Riesgo/Madurez de Capacidades/Patrones/Evaluación basada en resultados observables/`: ídem, simulador de madurez.
- `01. Gobierno y Riesgo/Métricas y Mediciones/Patrones/Cobertura de telemetría con denominador verificable/`: ídem, simulador de cobertura.
- `01. Gobierno y Riesgo/Gobierno de Seguridad/Patrones/Decisión delegada y registro de autoridad/`: ídem, simulador de delegación.
- `01. Gobierno y Riesgo/Arquitectura de Seguridad/Patrones/Revisión de diseño mediante ADR/`: ídem, simulador de registro de ADR y tabla de alineación.
- `01. Gobierno y Riesgo/Cumplimiento Regulatorio/Patrones/Registro de aplicabilidad y evidencia/`: ídem, simulador de registro y 18 controles NIST.
- `.atlas/oscal/atlas-component-definition.json`: export regenerado (2 commits).
- `Explorar/ATLAS.html`: visor regenerado (2 commits).
- `.atlas/decisiones/evidencia/ola-01/revisiones/`: dos revisiones de tanda y README con fila global pendiente.

</details>
