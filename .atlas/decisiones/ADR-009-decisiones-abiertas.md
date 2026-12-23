# ADR-009 · Decisiones que siguen abiertas

**Estado** — Aprobado (2026-12-22). Este registro lista lo que **no** se decidió. Ninguna ola las resuelve por su cuenta.

## Contexto

Al preparar el programa se identificaron decisiones que corresponden al usuario o al dueño de ATLAS. Registrarlas evita que se cierren de hecho dentro de un PR de ola.

## Abiertas, del patrón de referencia API REST

| Decisión | Estado |
|---|---|
| Vigencia del token: 300 s | Abierta |
| Caché de JWKS: 300 s | Abierta |
| Tolerancia de reloj: 30 s | Abierta |
| Exigir el encabezado `typ` | Abierta |
| Token ligado al remitente (sender-constrained) | Abierta |
| Uso del OWASP Cheat Sheet Series como fuente | Abierta |
| 431 frente a 400 en el caso V12 | Abierta |

## Abiertas, del programa

| Decisión | Estado |
|---|---|
| Selección de modelos de IA (hoy todo en Auto) | Abierta |
| Fuentes nuevas de las olas 1 a 3 y prefijo `airc.nist.gov` ([ADR-006](ADR-006-politica-de-fuentes.md)): WebAuthn Level 3, RFC 7643, 7644, 9449, 7523, 7521, 7519 y 9068, NIST SSDF SP 800-218, OWASP ASVS, OWASP WSTG, NIST SP 800-115, in-toto, `cloudsecurityalliance.org` | Cerrada, Aprobado (2026-12-22) |
| Laboratorio autorizado para ejecutar pruebas ([ADR-005](ADR-005-alcance-de-pruebas.md)) | Abierta; hoy no existe |
| Criterio para que `medir_profundidad.py` lea un flujo «sin análisis STRIDE» declarado ([ADR-003](ADR-003-flujos-sin-stride.md)) | Cerrada por [ADR-010](ADR-010-lectura-de-flujos-sin-stride.md), Aprobado (2026-12-22) |

## Consecuencias

- Las olas que dependan de una de estas decisiones dejan el valor actual como hipótesis declarada y lo reportan.
- Al decidir, se registra en un ADR nuevo que reemplaza a este; este se conserva con estado «Reemplazado». Por decisión del usuario del 2026-12-22, la aprobación de fuentes se anota directamente en este ADR y en ADR-006, sin ADR nuevo, como excepción a esta regla de reemplazo; el resto de las decisiones sigue abierto, entre ellas el uso del OWASP Cheat Sheet Series.

Ver también: [índice](README.md).
