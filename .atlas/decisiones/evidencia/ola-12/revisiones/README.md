# Revisiones de la ola 13 (dominio 12. Respuesta a Incidentes)

Solo `2026-12-27-133018-review-global-APROBADA.md` cierra la ola con veredicto APPROVED (HEAD 7939200, el contenido revisado). Las demás quedan como historial de los hallazgos que se corrigieron en el camino. La tanda 1 necesitó tres revisiones: v1 y v2 NEEDS_CHANGES y v3 NEEDS_CHANGES con tres puntos menores sobre AU-9 y una nota inexacta; esos puntos se corrigieron en 6d03024 y los confirmó la revisión global. La tanda 2 fue v1 NEEDS_CHANGES y v2 APPROVED.

Observaciones no bloqueantes que la global dejó abiertas:

- La dependencia con el dominio 02 (ejercicios y capacitación del comité) está en el informe y en la nota de Comité de crisis, pero el README del patrón solo menciona CP-4 e IR-3 en "No modelado" y no nombra el dominio 02.
- `Explorar/ATLAS.html` trae el SHA 6811543 en el campo `revision` embebido, no el HEAD.
- Defecto preexistente de `build_oscal.py`: no vincula `fuente` con ids con paréntesis (AU-9(3), SC-7(20), IR-4(1)).

| Archivo | Alcance | Veredicto |
|---|---|---|
| `2026-12-27-125031-review-tanda1.md` | Tanda 1, v1 | NEEDS_CHANGES |
| `2026-12-27-125427-review-tanda1-v2.md` | Tanda 1, v2 | NEEDS_CHANGES |
| `2026-12-27-125626-review-tanda1-v3.md` | Tanda 1, v3 | NEEDS_CHANGES (corregida en 6d03024) |
| `2026-12-27-131349-review-tanda2.md` | Tanda 2, v1 | NEEDS_CHANGES |
| `2026-12-27-131636-review-tanda2-v2.md` | Tanda 2, v2 | APPROVED |
| `2026-12-27-133018-review-global-APROBADA.md` | Ola completa, v1 (HEAD 7939200) | APPROVED |
