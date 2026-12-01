# Open Security Architecture (OSA): copia de patrones

Copia en Markdown de los patrones de seguridad de [Open Security Architecture](https://www.opensecurityarchitecture.org/) (OSA), hecha el 2026-12-01 para este repositorio.

## Atribución

- **Autoría original:** Open Security Architecture (OSA), https://www.opensecurityarchitecture.org/
- **Licencia:** [Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)](https://creativecommons.org/licenses/by-sa/4.0/). Ver [LICENSE.md](./LICENSE.md).
- **Fuente de cada archivo:** el pie de cada patrón (sección «Fuentes») enlaza la página original, la tarjeta en Markdown y la API JSON.

Como la licencia es CC BY-SA 4.0, cualquier redistribución de este contenido debe mantener la atribución y publicarse bajo la misma licencia.

## Qué incluye

- `patterns/`: los 55 patrones publicados o en borrador del sitio (SP-000 a SP-054, con SP-041 marcado como obsoleto), en Markdown, con el índice en [patterns/README.md](./patterns/README.md).

## Qué no incluye

El sitio original tiene además 317 controles NIST SP 800-53, 96 mapeos de marcos normativos, artículos del blog y la matriz MITRE ATT&CK. No se copiaron en esta versión. Se pueden agregar siguiendo el mismo esquema.

## Cómo se obtuvo

Cada archivo es la tarjeta Markdown que el sitio sirve para `/patterns/{id}` cuando la petición pide `Accept: text/markdown`. Solo se convirtieron los enlaces relativos del sitio en enlaces absolutos. El texto no fue modificado.

## Aviso

Esta copia no está respaldada por OSA. Para la versión vigente, usar siempre el sitio original.
