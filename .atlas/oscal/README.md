# Exportación OSCAL

OSCAL (Open Security Controls Assessment Language, NIST) es un formato JSON/YAML/XML estándar para describir controles y cómo se implementan, de modo que otras herramientas puedan leerlos.

`atlas-component-definition.json` es una *component definition* OSCAL 1.1.2: cada uno de los 94 patrones es un componente (`guidance`) y, cuando cita controles NIST SP 800-53 Rev.5 (73 de 94), lista los `control-id` que referencia (por ejemplo `sa-11`, `ac-6.1`).

- Se genera con `python3 .atlas/oscal/build_oscal.py` y se comprueba con `--check` (también en CI).
- Es un mapeo propuesto: no implica equivalencia ni cumplimiento. Contenido sintético, sin pruebas ejecutadas.
- No está validado contra el esquema JSON oficial de OSCAL ni los `control-id` contra el catálogo en esta etapa; las pruebas solo comprueban forma, unicidad de UUID y determinismo.
- Los 21 patrones sin controles NIST no tienen `control-implementations`.
