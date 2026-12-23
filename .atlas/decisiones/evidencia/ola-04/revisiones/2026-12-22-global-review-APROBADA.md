# Ola 2 del dominio 04: nueve patrones de identidades elevados al rigor de API REST (v1)

La rama `ola-04-identidades` (base `0c3bdc8`, HEAD `8859858`) lleva nueve patrones del dominio 04 al rigor del programa ADR-002..010: cláusulas de fuente contrastadas con su texto, cobertura parcial declarada, STRIDE por flujo con parámetro y caso, un simulador local por patrón y derivados regenerados (OSCAL y visor). El cambio toca solo carpetas del dominio 04, más `sources.json` (un prefijo SPIFFE), el JSON OSCAL y `Explorar/ATLAS.html`. Los 25 hallazgos de las revisiones por tanda (7 y 1 de la tanda 1, 8 de la 2, 9 de la 3) están resueltos en el código, las citas que corregí y una muestra de las que nadie había releído coinciden con la fuente, y el CI local pasa completo. Queda pendiente una decisión del usuario sobre tres fuentes sin registrar y una limitación del mapeo OSCAL que ya estaba documentada.

Watch for: (1) WebAuthn L3, RFC 7643 y RFC 7644 sostienen 11 cláusulas y no están en `sources.json`; llevan la marca «fuente no registrada, propuesta» y esperan la decisión del usuario (confirmed). (2) El export OSCAL declara 0 controles NIST para 6 de los 9 patrones aunque sus `parametros.json` citan entre 1 y 12 (confirmed). (3) Las pruebas de mutación (`mutar.py`) no se volvieron a correr desde la tanda 2 (confirmed).

**Verdict**: APPROVED

## High-level view

Los nueve patrones comparten esqueleto y los archivos de cada uno son coherentes entre sí; no encontré referencias cruzadas rotas. Hay excepciones declaradas: V01 de SVID es el camino feliz y no tiene fila STRIDE, y los flujos F05 de SCIM y F06, F07 y F11 de Acceso contextual quedan como `sin_stride` con el riesgo residual escrito.

Las citas son fieles a la fuente. Las correcciones de las tandas (letras de AC-2 en JIT, «should» de SP 800-207, condición de SPIFFE 6.2, «MUST deny / SHOULD revoke» de RFC 6749, TLS 1.2 en SCIM, 13.4.9 y 13.4.3 de WebAuthn, condiciones de RFC 8725 3.8) coinciden con el texto. Una muestra de unas 40 cláusulas que las revisiones no habían releído (SPIFFE, RFC 7644, RFC 8725, OIDC Core, RFC 9700, hojas de OWASP, controles NIST) también coincide.

Las fuentes sin registrar son el único punto que depende de una persona. Las cláusulas de WebAuthn L3 (6) y de RFC 7643/7644 (5) dicen «fuente no registrada, propuesta». Registrarlas o aceptar la marca es decisión del usuario (ADR-009). El mapeo OSCAL sigue incompleto en seis patrones porque `build_oscal.py` solo lee el primer control de cada ítem del diagrama; se resolvió sin tocar el generador en tres patrones.

<details>
<summary>Issues (4)</summary>

1. **Fuentes sin registrar** (confirmed) — WebAuthn L3, RFC 7643 y RFC 7644 sostienen 11 cláusulas (Passkeys 6, SCIM 5) y no están en `.atlas/feature-02/sources.json`. El usuario debe decidir entre registrarlas (`enabled: false`, `license_review: pending`, como RFC-9700) o aceptar la marca actual.
2. **OSCAL sin controles en seis patrones** (confirmed) — PAM, Passkeys, Autorización, Federación OIDC, SCIM y Acceso contextual tienen 0 controles en `atlas-component-definition.json`, porque sus etiquetas de diagrama con lista y sin «Rev.5» no las lee `build_oscal.py`. Dividir las etiquetas en un ítem por control, como se hizo en JIT, Dynamic Secrets y SVID, o ajustar el generador en una ola propia.
3. **Mutación sin verificar** (confirmed) — los 17/17, 17/17 y 11/11 de `mutar.py` de la tanda 2 no se repitieron tras las correcciones de citas y de `config.yaml`. Correrlo antes de cerrar la ola si el programa lo exige para el cierre.
4. **Nota de Dynamic Secrets inexacta** (confirmed, menor) — `notas/dynamic-secrets.md` línea 28 dice que se perdió el mapeo a AC-3, pero el OSCAL regenerado sigue listando `ac-3` (viene del ítem «NIST SP 800-53 · AC-3» del diagrama). Corregir la frase.

</details>

<details>
<summary>Details</summary>

## Hallazgos de las revisiones por tanda: estado en el código

Los siete hallazgos de la tanda 1 v1 están resueltos. Federación OIDC dice ahora que el servidor «MUST deny» el segundo uso y «SHOULD revoke (when possible)» los tokens, igual que RFC 6749 4.1.2. En Acceso contextual la comilla de 800-207 5.5 es «that data becomes a target for attackers», que es el texto de la fuente; «Decisión por defecto» tiene su fila E en F01 (V01); F11 declara `sin_stride` con el riesgo residual de la decisión entre PDP y PEP y ya no dice «firmada». En PAM, la fila de F02 incluye el enmascarado de secretos como criterio del patrón y el parámetro «Registro de la sesión» dice que ningún texto lo pide; F08 separa T (modifica o borra) de I (lee sin ser auditor), ambas con V12. El único hallazgo de la v2 (la cláusula de AC-2 en «Acceso directo denegado») quedó reescrita: cita las cuentas compartidas, dice que la guía también lista las de emergencia entre las prohibibles y aclara que la vía de emergencia (V05) es criterio propio y no la respalda esa cláusula. Lo comprobé en el catálogo OSCAL: AC-2 lista «shared, group, emergency, anonymous, temporary, and guest accounts» y pide cambiar los autenticadores compartidos al salir alguien del grupo.

De la tanda 2 (ocho hallazgos) y la tanda 3 (nueve), todo está aplicado como lo describe `notas/revision-tandas-2-3.md`. Dos decisiones del coder se sostienen con la fuente. «Uso breve» en JIT no se quitó: la guía de AC-2 termina con «Temporary and emergency accounts are intended for short-term use», así que el hallazgo 2 de la tanda 2 era erróneo y la cláusula reescrita es correcta. SCIM F05 queda sin fila STRIDE con la razón escrita en `sin_stride` y en el README (la edición de reglas no tiene flujo, actor ni parámetro en el patrón), lo que cumple lo que pedía la revisión como alternativa («justificar por qué la edición queda fuera del patrón»).

## Contraste con la fuente: lo releído y lo que sigue sin releer

Releí contra la fuente local, además de las citas corregidas: WebAuthn 7.2 (bandera UV solo si `userVerification` es «required»), 6.1.1 y 7.2 (contador de firmas como señal, no prueba), 13.4.3 (16 bytes); RFC 7644 3.6 (404 tras DELETE), 7.2 (TLS 1.2 soportado, otros mecanismos permitidos) y 7.4 (entropía, TLS y vida limitada de los bearer tokens); RFC 8725 3.8; SPIFFE Workload Endpoint 5 (MUST NOT exigir autenticación directa, SHOULD comprobaciones externas), X509-SVID 5.2 y SPIFFE-ID 4.1.1; OIDC Core 2 (holgura de reloj «usually no more than a few minutes»), 3.1.3.7 y 5.7 («sub» e «iss» juntos, «MUST NOT be used as unique identifiers»); RFC 9700 4.4.2 y 4.4.2.1; hoja de Session Management (SameSite, HttpOnly), hoja de Secrets Management (TTL del gestor, revocación explícita), hoja de Multi-Tenant Security (404 en lugar de 403, rol sin BYPASSRLS, falla cerrada); y los controles AC-2 (incluida la frase de uso de corto plazo), AC-2(2), AC-2(3), AC-2(6), IA-2(8), SC-23 y PS-4 en `_src/nist.json`. Ninguna discrepancia.

Sin releer queda lo demás: la mayoría de las cláusulas de NIST SP 800-207 (15 en total, solo se contrastaron los principios 2 y 3), la hoja de Authentication más allá de «Authentication Responses», SPIFFE Workload API 4.6, WebAuthn 13.4.8 (citada como referencia cruzada) y RFC 8725 3.10. Es una muestra, no una cobertura total.

## Coherencia entre archivos de cada patrón

Un chequeo cruzado de los nueve patrones (parámetro a caso, caso a Validación y README, STRIDE a parámetros y casos, flujo con STRIDE o `sin_stride`, cláusula de `parametros.json` presente en la tabla del README) no encontró diferencias. Los README comparten las trece secciones base; siete tienen «El recorrido de una petición» y Passkeys y SCIM usan una variante («de un inicio de sesión», «de un evento de baja»).

## Alcance, identificadores y enlaces

La diferencia contra la base toca 84 archivos: 9 patrones × (8 archivos + 1 simulador), más `sources.json`, el JSON OSCAL y `Explorar/ATLAS.html`. No hay cambios en otros dominios ni en archivos de la API REST, ni `__pycache__` ni `derived/` versionados. El cambio de `sources.json` agrega `https://github.com/spiffe/spiffe/` a los prefijos de la fuente SPIFFE ya registrada (las especificaciones se citan desde ahí); el archivo es transversal a todos los dominios y la nota de SVID lo documenta.

`extraer-estructura.py --diff baseline-ids.json` no muestra IDs V, anclas ni enlaces internos quitados. Lo quitado son: el encabezado `## Controles por etapa` en los nueve README (nadie lo enlaza; `f02.py audit` reporta 0 enlaces sin resolver), los títulos de grupo de los diagramas, los casos pasados de manual a parcial, las filas STRIDE reescritas, y las URLs de OWASP API 2023 y de `spiffe.io` reemplazadas por las fuentes locales. En SVID el parámetro «mTLS entre servicios» pasó de V05 a V08 y el caso V04 ya no cita «Dominio de confianza explícito», cambios coherentes con la reescritura.

## Mapeo OSCAL: tres patrones resueltos, seis con 0 controles

`build_oscal.py` toma, por ítem del diagrama, solo el primer control tras «800-53 Rev.5 · ». JIT (9 controles), Dynamic Secrets (4) y SVID (3) ahora salen completos porque se dividieron las etiquetas. PAM (12 controles citados), SCIM (6), Passkeys (3), Acceso contextual (4), Autorización (2) y Federación (1) siguen en cero, igual que en la base. La nota de las tandas 2 y 3 lo declara como limitación. El efecto es que el artefacto OSCAL entregado dice que seis patrones no implementan ningún control NIST cuando sus parámetros citan hasta doce; es una subdeclaración, no una afirmación falsa, y `--check` pasa porque compara contra lo que el generador produce.

En Dynamic Secrets el OSCAL perdió ac-12, ac-2, ia-4, ia-5 e ia-5.1. Viene de retirar citas que no respaldaban el valor y la nota del patrón lo explica.

## CI local

Con `/projects/sandbox/_venv2/bin/python` y `env -i` para las pruebas de patrón: `f02.py audit` sin errores estructurales ni enlaces sin resolver (97 vacíos informativos); `pytest .atlas/feature-02 .atlas/visual` 53 pasadas; `test_maintain.py`, `test_f02.py`, `test_search.py` y `test_viewer.py` con código 0; `build_oscal.py --check` 0 y `unittest test_build_oscal` OK; simuladores: JIT 13, PAM 14, Passkeys 11, Autorización 11, Federación 15, SCIM 12, Dynamic Secrets 10, SVID 12, Acceso contextual 14; `test_politica.py`: 34, 37, 31, 29, 36, 35, 25, 34 y 40. Todos pasan. Los pasos de CI que dependen de red o de GitHub (`gh repo clone`, empaquetado de conocimiento, `check_mcp`, nube semántica, `refresh --apply`) no los corrí.

</details>

<details>
<summary>File map</summary>

Todos los archivos están bajo `04. Identidades y Accesos/<área>/Patrones/<patrón>/`: README.md (13 secciones base, tabla de parámetros, STRIDE, «Qué respalda cada cita»), Validacion.md (casos con ancla), arquitectura.json (zonas, flujos y filas STRIDE), casos.json (casos con modo, parámetros y pasos), config.yaml (valores del baseline), diagrama.json (vistas y fundamentos), parametros.json (valor, cláusulas, cobertura), politica.json (reglas) y `pruebas/test_<simulador>.py`. Los nueve patrones son Concesión de rol con revocación efectiva (Accesos Just-in-Time), Sesión administrativa intermediada por PAM (Accesos Privilegiados), Passkeys WebAuthn resistentes a phishing (Autenticación), Autorización por objeto y tenant (Autorización), Federación OIDC por emisor y cliente (Federación de Identidades), Aprovisionamiento y baja SCIM (Gestión de Identidades), Dynamic Secrets (Gestión de Secretos), Identidad de workload con SVID (Identidades No Humanas) y Acceso contextual por recurso (Zero Trust).

Fuera del dominio: `.atlas/feature-02/sources.json` (prefijo SPIFFE), `.atlas/oscal/atlas-component-definition.json` (regenerado) y `Explorar/ATLAS.html` (regenerado).

Diff completo: `git diff 0c3bdc8..HEAD` en `/projects/sandbox/atlas-wt/ola-04-identidades`.

</details>
