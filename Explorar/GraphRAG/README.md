# ATLAS en GraphRAG Visualizer

[Descargar el HTML multivista en ZIP](../ATLAS-multivista.zip). El visor resalta con líneas punteadas las propuestas entre dominios y muestra sus fuentes al seleccionar un patrón.

[Decisión de distribución privada](ADR-001-distribucion.md) · [HTML multivista para celular](../ATLAS-multivista.html)

El repositorio privado conserva una captura del grafo con su [revisión fuente](revision.json) y su [manifiesto SHA-256](SHA256SUMS). Las ejecuciones del workflow **ATLAS F02 - Integrity** regeneran el artefacto privado **ATLAS-GraphRAG-Parquet** a partir de los datos de la revisión ejecutada. El artefacto se conserva siete días.

Podés obtener los Parquet de dos formas.

- Desde el repositorio, abrí [entities.parquet](entities.parquet) y [relationships.parquet](relationships.parquet) y pulsá **Download raw file** en cada uno.
- Desde [GitHub Actions](https://github.com/anicolas1985/atlas/actions/workflows/atlas-integrity.yml), abrí una ejecución exitosa, descargá **ATLAS-GraphRAG-Parquet** y extraé los dos archivos del ZIP. Usá los dos de la misma ejecución. Con el manifiesto en la misma carpeta, `sha256sum -c SHA256SUMS` comprueba su integridad.

Abrí un visor aprobado para datos privados y cargá ambos archivos juntos. En **Graph Visualization**, seleccioná **3D**. Los títulos contienen los IDs de ATLAS. La descripción del nodo incluye texto, estado y referencia a la fuente. El tipo de relación original queda en la descripción del enlace, ya que el lector del visor representa esos enlaces como `RELATED` internamente.

El exportador usa el formato de entidades y relaciones de [GraphRAG Visualizer](https://github.com/noworneverev/graphrag-visualizer). La exportación conserva el grafo de ATLAS. Los informes de comunidad y otros productos de la indexación de Microsoft GraphRAG quedan fuera de este paquete. Conservá los archivos y el grafo bajo los permisos del repositorio.
