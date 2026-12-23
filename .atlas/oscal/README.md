# Exportación OSCAL

OSCAL (Open Security Controls Assessment Language, NIST) es un formato JSON/YAML/XML estándar para describir controles y cómo se implementan, de modo que otras herramientas puedan leerlos.

`atlas-component-definition.json` es una *component definition* OSCAL 1.1.2: cada uno de los 94 patrones es un componente (`guidance`) y, cuando cita controles NIST SP 800-53 Rev.5 (91 de 94), lista los `control-id` que referencia (por ejemplo `sa-11`, `ac-6.1`).

- Se genera con `python3 .atlas/oscal/build_oscal.py` y se comprueba con `--check` (también en CI).
- Es un mapeo propuesto: no implica equivalencia ni cumplimiento. Contenido sintético, sin pruebas ejecutadas.
- Esquema OSCAL 1.1.2 validado el 2026-12-09 (0 errores, con los 106 `control-id` de entonces). Con los 120 `control-id` actuales se comprobó solo que existen en el catálogo NIST 800-53 Rev.5 (OSCAL 5.2.0). Se repite con `python3 -I .atlas/oscal/validar.py` (necesita red; no corre en CI). Las pruebas de CI comprueban forma, unicidad de UUID y determinismo.
- Los 3 patrones sin controles NIST no tienen `control-implementations`.
