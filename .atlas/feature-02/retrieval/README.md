# Consulta y grafo de ATLAS

[Inicio](../../../README.md) · [Mantenimiento F02](../README.md) · [Skill atlas-knowledge](../../../.agents/skills/atlas-knowledge/SKILL.md)

El índice lee las fuentes del checkout y reutiliza la jerarquía de F02. Indexa dominios, capacidades y los patrones registrados con sus flujos, amenazas, parámetros, pruebas y evidencia esperada. Seguridad de APIs suma los vínculos propuestos de política, lineamiento, estándar y validación bancaria.

## Búsqueda

Desde la raíz del repo, con Python 3.10 o superior.

```sh
python3 .atlas/feature-02/retrieval/search.py --stats
python3 .atlas/feature-02/retrieval/search.py "BAN-03" --limit 1
python3 .atlas/feature-02/retrieval/search.py "autorización por objeto" --scope PAT-07-API-REST-OAUTH-JWT
```

La búsqueda léxica funciona con la biblioteca estándar. El modo híbrido suma un modelo multilingüe de 384 dimensiones. Las fuentes y las consultas se procesan localmente. La primera carga puede descargar los pesos públicos. Los vectores derivados se conservan en una caché local por huella del corpus. Usar `--cache` para elegir una ubicación.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r .atlas/feature-02/retrieval/requirements.txt
.venv/bin/python .atlas/feature-02/retrieval/search.py "segundo débito sin confirmación" --semantic
```

## Exportación del plano

```sh
.venv/bin/python .atlas/feature-02/retrieval/search.py --map2d --graph > /tmp/atlas-grafo.json
```

`points` contiene coordenadas PCA para cada ID. `nodes` aporta tipo, texto, fuente y estado. `edges` contiene ternas en orden origen, relación y destino. El ranking usa similitud sobre los vectores completos y coincidencias léxicas. Las coordenadas sirven para visualizar.

## Alcance

La indexación generaliza la recuperación documental. Los vínculos de gobierno detallados corresponden al piloto de APIs. La similitud y los enlaces son pistas de recuperación. Revisar la fuente y distinguir expectativa de resultado observado. El registro empírico, la aprobación de la política y la validación regulatoria requieren evidencia y autoridades de la entidad. Los comandos no ejecutan pruebas contra servicios.

## Explorador interactivo

[Vista previa](../../../Explorar/ATLAS.png) · [Descargar el catálogo interactivo](../../../Explorar/ATLAS.html)

Descargá el archivo HTML desde GitHub y abrilo localmente. El visor abre los 13 dominios en 3D. Los colores representan dominios y la ubicación agrupa los elementos por capacidad. El modo 3D suma profundidad a esa distribución. Las líneas corresponden a relaciones del índice. El plano semántico PCA se exporta por separado.

Buscá por texto o ID, elegí un resultado y seguí las conexiones en el panel. Las flechas muestran el sentido de la relación. Cada fuente apunta a la revisión indicada al pie. Para una demostración, buscá BAN-03, seguí la prueba VB-03 y abrí su evidencia esperada.

El HTML de Explorar es una captura autónoma. Cada ejecución de integridad genera una copia actualizada y su JSON en el artefacto ATLAS-F02-reports. El archivo contiene documentación del repositorio y debe conservar los mismos permisos de acceso. Para regenerar desde una revisión local limpia, ejecutá desde la raíz en Bash.

```bash
set -o pipefail
python3 .atlas/feature-02/retrieval/search.py --graph | python3 .atlas/feature-02/retrieval/viewer.py > Explorar/ATLAS.html
```


### Integridad del visor

El empaquetador comprueba las huellas SHA-256 de las fuentes locales, sus líneas o punteros JSON, las relaciones y los estados de las propuestas. Las pruebas verifican que el archivo distribuido refleje los datos y la plantilla actuales. Al modificar el catálogo, confirmá primero los cambios de las fuentes en Git para obtener una revisión citable y regenerá el HTML con el comando anterior. Revisá la captura al cambiar la presentación.

En los artefactos de la ejecución de GitHub, verificá los archivos descargados desde la carpeta del informe con `sha256sum -c SHA256SUMS`. El manifiesto permite detectar cambios en los archivos desde su generación.


## Relaciones entre dominios

El [registro de relaciones](relaciones-transversales.json) documenta cómo se complementan patrones de distintos dominios. Cada propuesta guarda el motivo y un extracto de alcance o control por patrón. La construcción exige una coincidencia única de cada extracto y resuelve archivo, línea y huella. Si cambia un extracto, revisá la propuesta antes de actualizarla.

En el visor, los enlaces transversales propuestos aparecen punteados. Al seleccionar un extremo, el panel muestra la justificación y las dos fuentes. MCP devuelve esos mismos datos como `traceability` al recorrer una conexión. Para probarlo, partí de `PAT-07-API-REST-OAUTH-JWT` y buscá sus conexiones con autorización por objeto en Identidades y acceso a datos parametrizado en Protección de Datos.

[Guía de exportación y ADR](../../../Explorar/GraphRAG/README.md).


### Capas de gobierno y ejecución

En **Capas**, elegí **Ensayar BAN-03** para recorrer política, lineamiento, proceso, procedimiento, control, parametría y verificación. El catálogo y los nodos de diseño conservan su referencia en una franja adicional. La [ficha del ensayo](../../../07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Capas-BAN-03.md) documenta los artefactos propuestos y deja pendientes los valores de parametría.
