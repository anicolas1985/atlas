# Revisiones de la ola 12 (dominio 13. Resiliencia y Recuperación)

Solo `2026-12-27-121156-review-global-v2-APROBADA.md` cierra la ola con veredicto APPROVED (HEAD 1936f3d, el contenido revisado). Las demás quedan como historial de los hallazgos que se corrigieron en el camino. Las tandas 1 y 2 empezaron con una v1 NEEDS_CHANGES y terminaron con una v2 APPROVED. La global v1 fue APPROVED con observaciones menores (retiro de `rpo`, relación entre Restauración ordenada y Recuperación limpia, renombre de rutas), que se corrigieron en 4437a92, y la global v2 lo confirmó. Los nombres de las dos revisiones globales no siguen el orden de las versiones porque la v1 quedó con la marca de hora posterior (121300 frente a 121156).

Observaciones no bloqueantes que la global v2 dejó abiertas:

- Formato de `fuente` en `politica.json`: con la forma `NIST SP 800-53 CP-2`, `build_oscal.py` no vincula la regla. Restauración ordenada y Copia segregada salen en OSCAL con "Fundamento citado por el patrón; sin regla de política asociada" para 11 y 14 requisitos respectivamente.
- La nota de `rpo` dice que el RPO "es de Continuidad del Negocio", pero debería decir que es del análisis de impacto y de Backup y Restauración.

| Archivo | Alcance | Veredicto |
|---|---|---|
| `2026-12-27-025735-review-tanda1.md` | Tanda 1, v1 | NEEDS_CHANGES |
| `2026-12-27-030912-review-tanda1-v2.md` | Tanda 1, v2 | APPROVED |
| `2026-12-27-034444-review-tanda2.md` | Tanda 2, v1 | NEEDS_CHANGES |
| `2026-12-27-120100-review-tanda2-v2.md` | Tanda 2, v2 | APPROVED |
| `2026-12-27-121156-review-global-v2-APROBADA.md` | Ola completa, v2 (HEAD 1936f3d) | APPROVED |
| `2026-12-27-121300-review-global.md` | Ola completa, v1 | APPROVED (observaciones menores, corregidas en 4437a92) |
