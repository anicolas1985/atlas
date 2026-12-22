# ADR-006 · Política de fuentes

**Estado** — Propuesto para revisión. No agrega ninguna fuente por sí mismo.

## Contexto

[ranking.md](evidencia/ranking.md) detecta 15 citas fuera de los prefijos de [`sources.json`](../feature-02/sources.json). Los hosts son `www.rfc-editor.org` (4 patrones), `www.iso.org` (3), `eur-lex.europa.eu` (2), `cloudsecurityalliance.org` (1), `genai.owasp.org` (1) y una cita sin enlace a OpenID Connect Core 1.0. El catálogo OSA solo mapea por dominio, no por patrón. OSA se publica con licencia CC BY-SA 4.0.

## Decisión

1. Se registran en `sources.json`, con el esquema existente, las fuentes **ya citadas** por los patrones: genai.owasp.org, EUR-Lex, ISO y OpenID Connect Core, además de las RFC, OWASP y NIST ya registradas en el PR #26. El registro lo hace la ola que primero las necesita, y el cambio se revisa en su PR.
2. RFC 7519 y RFC 9068 quedan **solo como propuesta**, sin aprobación. `cloudsecurityalliance.org` no figuraba en la lista aprobada y también queda pendiente de decisión del usuario.
3. No se agregan fuentes nuevas sin aprobación del usuario.
4. Se contrasta con Open Security Architecture (`osa/patterns/sp-0NN`) solo cuando existe un patrón equivalente, decidido caso a caso. OSA se cita, no se copia en extenso (CC BY-SA 4.0).

## Alternativas consideradas

- **Registrar todo lo detectado.** Amplía el universo de fuentes sin revisión de licencia ni confianza.
- **Prohibir fuentes fuera del registro.** Obliga a degradar a hipótesis citas legítimas.

## Consecuencias

- Una cita a una fuente no registrada ni aprobada se trata como no respaldada (ver [ADR-004](ADR-004-hipotesis-y-citas.md)).
- `license_review` de las fuentes nuevas queda en `pending` hasta que el usuario lo revise.

Ver también: [índice](README.md).
