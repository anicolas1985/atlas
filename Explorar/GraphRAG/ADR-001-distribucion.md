# ADR-001 · Distribución privada del grafo de ATLAS

**Estado** — Propuesto para revisión.

## Contexto

ATLAS mantiene el grafo y sus fuentes en un repositorio privado. GraphRAG Visualizer acepta entidades y relaciones en Parquet. Descargar el ZIP, extraer ambos archivos y cargarlos en un visor implica varios pasos, sobre todo desde el celular.

## Decisión

Mantener una captura de los Parquet en la [carpeta privada del repositorio](README.md) y regenerar un ZIP por revisión en [GitHub Actions](https://github.com/anicolas1985/atlas/actions/workflows/atlas-integrity.yml). El workflow comprueba referencias, relee los Parquet, valida las sumas SHA-256 y conserva el artefacto privado durante siete días. Los archivos incluyen la revisión de origen. Usar los dos Parquet del mismo paquete.

Distribuir también un [HTML autónomo](../ATLAS-multivista.html) con los datos de la revisión indicada al pie. Este archivo permite explorar el grafo con un solo archivo y funciona sin conexión una vez descargado. Los archivos derivados conservan la clasificación del repositorio. La carga en un visor externo requiere un entorno aprobado para esos datos.

## Consecuencias

GitHub Actions genera y empaqueta los Parquet. GraphRAG Visualizer los dibuja después de que el usuario los carga. El HTML de ATLAS incorpora los datos y dibuja las vistas directamente en el navegador. Su vista semántica proyecta los embeddings existentes en tres dimensiones mediante PCA. Los colores indican dominios y las líneas representan las relaciones del catálogo.

En el repositorio privado, cada ejecución exitosa publica el HTML, su ZIP y el manifiesto SHA-256 en el artefacto **ATLAS-Visor-Multivista**. Se usa la misma revisión que para los Parquet. La captura del repositorio se puede regenerar cuando cambian las fuentes. Desde la raíz de ATLAS, con las dependencias del modo semántico instaladas y la caché del modelo disponible:

```bash
python3 .atlas/feature-02/retrieval/semantic_cloud.py --cache /ruta/a/cache-atlas > Explorar/ATLAS-multivista.html
```
