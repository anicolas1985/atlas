# Tanda 3 de la ola 2, dominio 04: Passkeys WebAuthn, Aprovisionamiento y baja SCIM, Autorización por objeto y tenant (v1)

Revisión de `ola-04-identidades` (commits 6c5abe6, 88f8f85, 4b2b313 y fd071c1, base 0c3bdc8). Los tres patrones pasan de 5 a 11 o 12 parámetros y casos, con STRIDE ampliado y una prueba escrita contra un simulador en 127.0.0.1. Releí en el texto real WebAuthn L3 (secciones 6.1.1, 7.2, 13.4.3, 13.4.9, 15.1), RFC 7644 (2, 3.6, 7.2, 7.4, 7.5.1), RFC 7643 (4.1.1), RFC 8725 (3.3, 3.8, 3.9), las hojas OWASP de Session Management, Authorization y Multi-Tenant Security, y NIST (AC-2(3), AC-5, AC-12, IA-2(8), PS-4, SC-23) en el catálogo OSCAL local. La mayoría de las cláusulas son fieles y conservan sus condiciones. Cuatro atribuyen a la fuente un valor o una condición que no dice.

Watch for: «sin comodines» se atribuye a WebAuthn 13.4.9, que admite otros métodos de validación, incluido un subdominio del RP ID (confirmed). «TLS 1.2 o superior» se atribuye a RFC 7644 7.2, que solo exige que el proveedor soporte TLS 1.2 (confirmed). La vigencia de 300 s del desafío se apoya en el valor por defecto del tiempo de espera de la ceremonia, y 13.4.3 pide una vigencia parecida al límite superior del rango (likely).

**Verdict**: NEEDS_CHANGES

## High-level view

Verificación. Con `env -i` y el venv `_venv2` pasan 42 (Passkeys), 47 (SCIM) y 40 (Autorización) pruebas. `f02.py audit` sale sin errores estructurales, `build_diagramas.py --check` y `build_pruebas.py --check` dan 0 desactualizados, y `pytest .atlas/feature-02 .atlas/visual` da 53 pasadas. Parámetros, casos, pruebas de Validacion.md y filas STRIDE se corresponden uno a uno en los tres patrones.

Citas. Las cláusulas de OWASP, NIST y RFC 8725 son literales o paráfrasis fieles, con la cobertura parcial declarada. Los cuatro desajustes están en WebAuthn y RFC 7644: un valor del patrón presentado como si lo dijera la fuente, sin la marca de «Cobertura parcial» que sí llevan otros parámetros equivalentes (el contador de firmas y el valor de «un solo uso»).

Fuentes no registradas. WebAuthn L3, RFC 7643 y RFC 7644 respaldan 11 parámetros como «contrastada con el texto leído». La lectura es real y el README de cada patrón declara que la fuente no está registrada. La regla literal del brief solo permite buscar cláusula en fuentes registradas, y las nuevas se proponen sin agregarlas. La cláusula en `parametros.json` no lleva esa marca, así que el viewer y las mediciones leen una cita contrastada sin aviso. Es una decisión para el orquestador, no un defecto de honestidad.

STRIDE y flujos. Cada fila STRIDE tiene mitigación, parámetro y caso. Los cuatro flujos sin STRIDE llevan razón y riesgo residual. La razón de SCIM F05 es la más débil, porque el flujo consulta reglas cuya edición es administrativa.

Coherencia. `config.yaml`, `politica.json` y los parámetros coinciden salvo `auth_method` en Passkeys. `Baseline.md` y `contrato.json` quedan sin alinear, declarado en el README y en las notas.

<details>
<summary>Issues (9)</summary>

1. **«Sin comodines» atribuido a WebAuthn 13.4.9** (confirmed) — la sección dice que la validación puede hacerse por coincidencia exacta «o cualquier otro método» y da como ejemplo aceptar cualquier subdominio del RP ID. Marcar el valor y la regla `wildcard_origin_allowed` de `politica.json` como criterio del patrón con «Cobertura parcial», y conservar lo que sí dice la sección (MUST validar, MUST NOT aceptar valores inesperados).
2. **Vigencia del desafío de 300 s** (likely) — 13.4.3 dice que el desafío debería valer un tiempo parecido al límite superior del rango y valor por defecto del tiempo de espera; el rango es 300–600 s y 300 s es el valor por defecto de la ceremonia, no de la vigencia del desafío. Quitar «el valor de 300 s es el de la especificación como valor por defecto» o declarar que 300 s es el piso del rango y la elección del patrón.
3. **«TLS 1.2 o superior» en SCIM** (confirmed) — RFC 7644 7.2 dice que el proveedor debe soportar TLS 1.2 y puede soportar otros mecanismos; no fija un mínimo ni prohíbe versiones anteriores. Agregar «Cobertura parcial: la especificación exige soportar TLS 1.2; rechazar versiones anteriores es criterio del patrón» en el parámetro y en la recomendación «solo acepta».
4. **Condiciones omitidas de RFC 8725 3.8** (confirmed) — validar que las claves pertenecen al emisor aplica cuando el JWT contiene `iss`, y validar el sujeto cuando contiene `sub`. La cláusula de «Validación del token antes de usar el tenant» las presenta sin condición. Agregarlas.
5. **«Deny by Default» con modal elevado y cobertura incompleta** (confirmed) — la hoja dice que se debería poder justificar un permiso concedido; la cláusula dice «debe». La hoja tampoco trata el caso «el motor de decisiones no responde» que recoge el valor. Corregir el modal y declarar cobertura parcial para la falla del motor.
6. **`auth_method` solo en `config.yaml` y la prueba de Passkeys** (confirmed) — el parámetro «Campos del evento de decisión» no lo lista, y su cláusula AU-3 dice que no nombra campos propios. Agregarlo al parámetro, a V10 y al README, o quitarlo de `config.yaml` y de la prueba.
7. **Fuentes no registradas sin marca en `parametros.json`** (confirmed) — 11 cláusulas dicen «contrastada con el texto ... leído» sin indicar que la fuente no está en `sources.json`. Agregar «fuente no registrada, propuesta» a la cláusula, o registrar las tres como RFC-9700 (enabled false, license_review pending) si el orquestador lo autoriza. El orquestador decide también si estas citas cumplen la regla (b) del brief.
8. **Dos hipótesis de SCIM que podrían tener respaldo registrado** (possible) — «Autenticación de la fuente de eventos» (NIST IA-9, Service Identification and Authentication) y «Respuesta de error genérica» (NIST SI-11, Error Handling) están en el catálogo OSCAL, que está registrado. Leer ambos controles y, si respaldan el valor, citarlos con cobertura parcial; si no, anotar que se buscaron.
9. **SCIM F05 sin STRIDE** (possible) — la razón dice que el flujo no cruza un límite, pero el propio texto reconoce que quien edita las reglas cambia el comportamiento del orquestador, y la regla (a) pide STRIDE en flujos administrativos. Dar una fila E o T con parámetro y caso, o justificar por qué la edición queda fuera del patrón.

</details>

<details>
<summary>Details</summary>

## Origen y vigencia del desafío en Passkeys

WebAuthn 13.4.9 dice que la Relying Party debe validar el origen y no debe aceptar valores inesperados, y que una aplicación servida solo en `https://example.org` debería exigir igualdad exacta. La misma sección admite validar «por coincidencia exacta de cadenas o cualquier otro método», y entre los ejemplos están listas de orígenes, orígenes relacionados y analizar la URL para aceptar el RP ID o cualquiera de sus subdominios, con una nota sobre los riesgos de esa opción. El valor «estricta, sin comodines», la regla `wildcard_origin_allowed: false` de `politica.json` (fuente «WebAuthn 13.4.9») y el caso V02 son una decisión del patrón, más estricta que la especificación. La cláusula cita bien las partes normativas, pero no marca esa diferencia como lo hace el parámetro del contador.

La vigencia sigue el mismo patrón. 13.4.3 dice que los desafíos deberían valer un tiempo parecido al límite superior del rango recomendado y valor por defecto del tiempo de espera. El rango de 15.1 es de 300000 a 600000 ms y el valor por defecto, 300000 ms. «Parecido al límite superior» apunta a 600 s para la vigencia del desafío, y el valor «300 s» de `config.yaml` queda en el piso del rango. La regla `entre 300 y 600` de `politica.json` es compatible con la especificación; la frase «el valor de 300 s es el de la especificación como valor por defecto» atribuye el valor por defecto del tiempo de espera de la ceremonia a la vigencia del desafío.

## TLS y token en el cliente SCIM

RFC 7644 7.2 dice que clientes y proveedores deben exigir un mecanismo de seguridad de capa de transporte, que el proveedor debe soportar TLS 1.2 y puede soportar otros, y que el cliente debe comprobar la identidad del servidor. El parámetro «Canal cifrado en SCIM» tiene el valor «TLS 1.2 o superior», la recomendación «solo acepta SCIM por TLS 1.2 o superior» y `min_tls_version: '1.2'`, sin la nota de cobertura parcial. 7.4 sí se cita fielmente: los tokens bearer deben tener vida limitada y entropía suficiente, y deben intercambiarse por TLS. El parámetro reconoce que no fija el valor y declara 1 hora como hipótesis de laboratorio.

## Fuentes fuera de `sources.json` y regla del brief

El brief da dos reglas que se tocan aquí. La (b) permite buscar cláusula, para una hipótesis, solo en fuentes registradas, y dice que la cita «contrastada» exige haber leído la fuente. La (e) dice que las fuentes nuevas solo se proponen. El coder leyó WebAuthn L3, RFC 7643 y RFC 7644 completos en las secciones citadas (verificado arriba) y declaró en cada README que no están registradas. Eso cumple la parte de honestidad de (b). No cumple la lectura literal de que la cláusula solo viene de fuentes registradas, y la marca no llega al `parametros.json` que consumen el viewer y los derivados. Las dos salidas razonables son marcar la cláusula con «fuente no registrada, propuesta para su aprobación», o bajar esos parámetros a hipótesis sin cláusula, que cuesta lo mismo en la medición y pierde la lectura. Recomiendo la primera, más el registro de las tres fuentes como pendientes si el orquestador lo permite. La decisión es del orquestador y debe quedar en ADR-009.

## Validación de token y denegación por defecto en Autorización

RFC 8725 3.3 y 3.9 están citadas con sus condiciones (rechazar el JWT entero si falla una operación; audiencia obligatoria cuando el mismo emisor emite para varias aplicaciones). En 3.8 el texto exige validar la pertenencia de las claves al emisor cuando el JWT trae `iss`, y la validez del sujeto cuando trae `sub`; la cláusula las enuncia sin condición. La cláusula declara bien que el RFC no trata el vencimiento ni el claim de tenant.

En «Denegación por defecto», la hoja Authorization dice que la aplicación «debería» configurarse para denegar por defecto y que se «debería» poder justificar un permiso concedido. La cláusula escribe «debe poder justificarse» y no recoge la frase de denegar por defecto, que es la que respalda el valor. «Si el motor de decisiones no responde» viene de «Exit Safely», que habla de fallas de la comprobación, y el caso V08 lo prueba, pero la cláusula no lo declara como cobertura parcial.

## `auth_method` en el evento de Passkeys

`config.yaml` y la prueba `test_rp_simulada.py` registran `auth_method` en el evento de decisión. El parámetro «Campos del evento de decisión», su recomendación y el caso V10 listan timestamp, correlation_id, subject_ref, decision, reason_code y policy_version. La cláusula AU-3 dice que no nombra campos propios, pero el campo extra no se declara en ninguna parte. El README solo lo menciona en F02 como parte del mensaje a la sesión.

## Flujos sin STRIDE y STRIDE de SCIM

Passkeys F06 (navegador y autenticador, misma zona) y F08 (alta de passkeys, fuera de alcance) y Autorización F05 (misma zona; emisión del token fuera de alcance) tienen razón y riesgo residual, y se sostienen. SCIM F05 consulta las reglas del ciclo de vida. La razón dice que no cruza un límite y no lleva secretos, y añade que quien edita las reglas cambia qué hace el orquestador. Esa edición es un acto administrativo con efecto directo sobre altas y bajas, y el patrón no tiene parámetro ni caso para ella. Si el alcance del patrón la excluye, la razón debe decirlo; si no, el flujo necesita una fila.

## Hipótesis de SCIM

Quedan como hipótesis idempotencia, autenticación de la fuente de eventos, reintentos y error genérico. Las notas del coder dicen que no hay fuente leída que los respalde, pero no mencionan haber buscado en el catálogo NIST registrado. IA-9 y SI-11 existen en `_src/nist.json` y tratan la autenticación de servicios y el manejo de errores; no verifiqué si sus textos respaldan los valores concretos (evento firmado, un único mensaje de rechazo), por eso queda como possible. Idempotencia y reintentos no tienen candidato evidente.

## Criterio de V08 y alineación de archivos

En Passkeys, el criterio de V08 dice «contador menor o igual al guardado» y omite la excepción de que ambos sean cero, que el código sí aplica (`if (d["counter"] or previo)`) y que 7.2 exige. `Baseline.md` y `contrato.json` quedan sin alinear. El `contrato.json` de Passkeys cita WebAuthn Level 2 mientras el resto del patrón cita Level 3, y el README lo declara.

</details>

<details>
<summary>Mapa de archivos</summary>

Por patrón, en `04. Identidades y Accesos/`: README, Validacion.md, arquitectura.json, casos.json, config.yaml (Passkeys, SCIM, Autorización; SCIM con 9 líneas nuevas), diagrama.json, parametros.json, politica.json y una prueba nueva en `pruebas/` (`test_rp_simulada.py`, `test_orquestador_simulado.py`, `test_backend_simulado.py`). Derivados: `Explorar/ATLAS.html`. Diff: `git diff 6c5abe6^..fd071c1` en `/projects/sandbox/atlas-wt/ola-04-identidades`. Notas del coder: `notas/tanda-3.md`.

</details>

**Verdict**: NEEDS_CHANGES
