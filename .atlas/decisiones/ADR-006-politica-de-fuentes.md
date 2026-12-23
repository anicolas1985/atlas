# ADR-006 · Política de fuentes

**Estado** — Aprobado (2026-12-22). Actualizado el 2026-12-22 con la aprobación de las fuentes nuevas de las olas 1 a 3 (decisión 2).

## Contexto

[ranking.md](evidencia/ranking.md) detecta 15 citas fuera de los prefijos de [`sources.json`](../feature-02/sources.json). Los hosts son `www.rfc-editor.org` (4 patrones), `www.iso.org` (3), `eur-lex.europa.eu` (2), `cloudsecurityalliance.org` (1), `genai.owasp.org` (1) y una cita sin enlace a OpenID Connect Core 1.0. El catálogo OSA solo mapea por dominio, no por patrón. OSA se publica con licencia CC BY-SA 4.0.

## Decisión

1. Se registran en `sources.json`, con el esquema existente, las fuentes **ya citadas** por los patrones: genai.owasp.org, EUR-Lex, ISO y OpenID Connect Core, además de las RFC, OWASP y NIST ya registradas en el PR #26. El registro lo hace la ola que primero las necesita, y el cambio se revisa en su PR.
2. El usuario aprobó el 2026-12-22 el prefijo `airc.nist.gov` (NIST AI RMF y Playbook) y las fuentes nuevas de las olas 1 a 3. Quedan registradas en `sources.json` con `enabled: false`, `license_review: "pending"` y nota de trazabilidad, igual que RFC 8707, así que `f02.py plan` sigue monitoreando solo los 13 endpoints habilitados:
   - W3C WebAuthn Level 3 (`https://www.w3.org/TR/webauthn-3/`, Recomendación W3C).
   - RFC 7643, RFC 7644, RFC 9449 (DPoP), RFC 7523, RFC 7521, RFC 7519 y RFC 9068. RFC 8707 ya estaba registrada.
   - NIST SP 800-218 (SSDF) y NIST SP 800-115, con prefijo propio bajo `csrc.nist.gov` (el prefijo general de `NIST-OSCAL` ya los cubría; el propio deja la trazabilidad explícita).
   - NIST AI RMF y Playbook (`airc.nist.gov`).
   - OWASP ASVS (ya registrada como `ASVS`; sus prefijos no fijan edición, así que cada patrón que la cite debe declarar la edición, 4.0.3 o 5.0.0) y OWASP WSTG.
   - in-toto y `cloudsecurityalliance.org`.
   Queda fuera de esta aprobación el uso del OWASP Cheat Sheet Series como fuente y las demás decisiones abiertas de [ADR-009](ADR-009-decisiones-abiertas.md).
3. No se agregan fuentes nuevas sin aprobación del usuario.
4. Se contrasta con Open Security Architecture (`osa/patterns/sp-0NN`) solo cuando existe un patrón equivalente, decidido caso a caso. OSA se cita, no se copia en extenso (CC BY-SA 4.0).

## Alternativas consideradas

- **Registrar todo lo detectado.** Amplía el universo de fuentes sin revisión de licencia ni confianza.
- **Prohibir fuentes fuera del registro.** Obliga a degradar a hipótesis citas legítimas.

## Consecuencias

- Una cita a una fuente no registrada ni aprobada se trata como no respaldada (ver [ADR-004](ADR-004-hipotesis-y-citas.md)).
- `license_review` de las fuentes nuevas queda en `pending` hasta que el usuario lo revise.

Ver también: [índice](README.md).
