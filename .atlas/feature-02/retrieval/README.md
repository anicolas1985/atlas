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
