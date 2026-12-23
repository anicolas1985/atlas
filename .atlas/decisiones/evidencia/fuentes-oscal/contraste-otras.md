# Contraste de otras fuentes aprobadas con su texto (FEAT-003)

Propuesto, sintético, no ejecutado. Lectura hecha el 2026-12-23 con `curl` (HTTP 200) y extracción de texto de https://www.w3.org/TR/webauthn-3/ (606 168 caracteres), https://www.rfc-editor.org/rfc/rfc7643.html, https://www.rfc-editor.org/rfc/rfc7644.html, https://www.rfc-editor.org/rfc/rfc7519.html y https://cloudsecurityalliance.org/research/guidance. Las fuentes `WEBAUTHN-L3`, `RFC-7643`, `RFC-7644`, `RFC-7519` y `CSA` quedaron registradas en `sources.json` en FEAT-001 (enabled false). El método es el de `contraste-airc.md`: se marca «contrastada» solo si el texto leído corresponde a la cláusula; las extensiones del patrón ya estaban declaradas como cobertura parcial.

| Patrón | Parámetro | Cita | URL leída | Fecha | Resultado | Motivo |
|---|---|---|---|---|---|---|
| Passkeys | Desafío de un solo uso | WebAuthn L3 · 13.4.3 y 7.2 | https://www.w3.org/TR/webauthn-3/ | 2026-12-23 | contrastada | fiel: MUST aleatorio en entorno de confianza, MUST coincidir, SHOULD guardarlo; 7.2 verifica base64url. La cobertura parcial («un solo uso» es del patrón) ya estaba declarada |
| Passkeys | Verificación de origen y rpId | WebAuthn L3 · 7.2 y 13.4.9 | https://www.w3.org/TR/webauthn-3/ | 2026-12-23 | contrastada | fiel: MUST validar origin, MUST NOT aceptar valores inesperados, SHOULD exigir igualdad exacta en el ejemplo de un solo dominio, MAY por otros métodos. Rechazar comodines es criterio del patrón y está declarado |
| Passkeys | Verificación de usuario | WebAuthn L3 · 7.2 | https://www.w3.org/TR/webauthn-3/ | 2026-12-23 | contrastada | fiel: se verifica UP; UV SHOULD exigirse si y solo si userVerification es required; si no, se ignora UV |
| Passkeys | Longitud mínima del desafío | WebAuthn L3 · 13.4.3 | https://www.w3.org/TR/webauthn-3/ | 2026-12-23 | contrastada | fiel: MUST tener entropía suficiente; SHOULD tener al menos 16 bytes |
| Passkeys | Vigencia del desafío | WebAuthn L3 · 13.4.3 y 15.1 | https://www.w3.org/TR/webauthn-3/ | 2026-12-23 | contrastada | fiel: SHOULD valer un tiempo similar al límite superior del rango; 15.1: rango 300000 a 600000 ms, valor por defecto 300000 ms. El patrón usa 300 s (piso del rango) y lo declara |
| Passkeys | Tratamiento del contador de firmas | WebAuthn L3 · 6.1.1 y 7.2 | https://www.w3.org/TR/webauthn-3/ | 2026-12-23 | contrastada | fiel: contador no creciente es señal y no prueba; rechazar o actualizar es decisión de la Relying Party |
| SCIM | Estado «active» y baja | RFC 7643 · 4.1.1 | https://www.rfc-editor.org/rfc/rfc7643.html | 2026-12-23 | contrastada | fiel: «active» es el estado administrativo; el significado lo determina el proveedor; false como ejemplo típico de cuenta suspendida |
| SCIM | Confirmación de la baja | RFC 7644 · 3.6 y RFC 7643 · 4.1.1 | https://www.rfc-editor.org/rfc/rfc7644.html | 2026-12-23 | contrastada | fiel: MAY no borrar, MUST devolver 404 en todas las operaciones. Que el cliente lea y exija 404 o active en falso es criterio del patrón y está declarado |
| SCIM | Datos excluidos del registro | RFC 7644 · 7.2 y 7.5.1 | https://www.rfc-editor.org/rfc/rfc7644.html | 2026-12-23 | contrastada | fiel: los recursos contienen información sensible incluidas contraseñas; 7.5.1 MUST considerar la privacidad de RFC 7643. No habla de registro, declarado |
| SCIM | Autenticación del cliente SCIM | RFC 7644 · 2 y 7.4 | https://www.rfc-editor.org/rfc/rfc7644.html | 2026-12-23 | contrastada | fiel: MUST mapear al cliente autenticado a una política de acceso; bearer MUST tener vida limitada y entropía suficiente, MUST usar TLS. El valor de 1 hora es hipótesis y está declarado |
| SCIM | Canal cifrado en SCIM | RFC 7644 · 7.2 | https://www.rfc-editor.org/rfc/rfc7644.html | 2026-12-23 | contrastada | fiel: MUST exigir transporte seguro; el proveedor MUST soportar TLS 1.2; el cliente MUST verificar la identidad del servidor. Exigir TLS 1.2 como mínimo es criterio del patrón y está declarado |
| Responsabilidad compartida en almacenamiento | Bloqueo de acceso público | Cloud Security Alliance (guía) | https://cloudsecurityalliance.org/research/guidance | 2026-12-23 | declarada (sin contrastar) | la página es una presentación de la guía v5: solo dice que incluye información sobre el modelo de responsabilidad compartida y no afirma que el cliente responda por la configuración; el texto de la guía está en un PDF descargable que no se leyó |

## Otras menciones regularizadas

- RFC 7519 aparecía como «no registrada» en Autorización por objeto y tenant, Dynamic Secrets y Acceso contextual por recurso (parámetros `parametros.json` y README). Solo se nombra para decir que RFC 8725 no trata el vencimiento («exp»); no es una cita con enlace. Se quitó la leyenda porque la fuente quedó registrada. Las cláusulas de RFC 8725 no se tocaron.
- RFC 9207 en Federación OIDC por emisor y cliente sigue «no registrada»: no está entre las fuentes aprobadas.
- `https://www.iso.org/standard/27001` en «Registro de aplicabilidad y evidencia» sigue declarada (fuente no aprobada); es la única cita con `fuentes_no_registradas` distinto de 0.
- No se encontraron otras citas a RFC 9068, 9449, 7523, 7521, SP 800-218, SP 800-115, WSTG ni in-toto marcadas como propuesta. Las citas existentes a ASVS y WSTG en los patrones de dominios 07, 10 y 11 ya caen bajo prefijos registrados y no se modificaron.

## contrato.json de Passkeys

`contrato.json` citaba `https://www.w3.org/TR/webauthn-2/` con el mapeo «reference related to scenario; detailed clauses not fully reviewed». Las seis cláusulas del patrón se contrastaron con L3 (13.4.3, 13.4.9, 7.2, 6.1.1, 15.1), por eso la URL pasó a `https://www.w3.org/TR/webauthn-3/`. El texto del mapeo no cambió.

## Correcciones de la segunda revisión

- Se agregaron anclas verificadas en el texto leído: WebAuthn L3 `#sctn-cryptographic-challenges` (13.4.3), `#sctn-verifying-assertion` (7.2) y `#sctn-sign-counter` (6.1.1); RFC 7643/7644 con `.html#section-N`.
- Se quitaron las comillas «…» de la frase traducida de WebAuthn 13.4.9 (el original es inglés; ahora es paráfrasis sin comillas).
- Fecha de lectura de Passkeys y SCIM unificada en 2026-12-23.
