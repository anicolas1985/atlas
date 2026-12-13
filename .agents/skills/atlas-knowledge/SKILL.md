---
name: atlas-knowledge
description: Buscar requisitos, patrones, amenazas, pruebas y evidencias en ATLAS. Usar para consultas de arquitectura, seguridad de APIs, cumplimiento o trazabilidad.
---

Desde la raíz de ATLAS, buscá primero por ID si existe.

```sh
python3 .atlas/feature-02/retrieval/search.py "BAN-03" --limit 1
python3 .atlas/feature-02/retrieval/search.py "scope insuficiente en API REST" --limit 4
```

Si el entorno tiene los pesos y dependencias locales, agregá `--semantic` para consultas en lenguaje natural. Los pasos de instalación y los modos están en [Consulta de ATLAS](../../../.atlas/feature-02/retrieval/README.md).

1. Leé `hits` y `related`. Para preguntas sobre un patrón, restringí con `--scope PAT-…`. Si aparece un ID nuevo, repetí con ese ID y `--limit 1`.
2. Confirmá en la fuente el texto recuperado. `path` identifica el archivo, `locator` indica líneas o un puntero JSON y `revision` fija el contexto Git. Si hay cambios locales, el SHA de contenido refleja el archivo que se leyó.
3. Citá la fuente y diferenciá criterio, prueba escrita y resultado observado. `pendiente` y `no_ejecutada` indican falta de evidencia empírica.
4. Si el grafo se queda corto, consultá por separado los documentos versionados. Los vínculos `referencia_caso` sirven para navegar y requieren revisar la cobertura real. Evitá extrapolar obligaciones bancarias a un servicio cuya aplicabilidad se desconoce.
