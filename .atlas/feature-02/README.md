# Feature 02 — Continuous Knowledge Management

Estado: implementación inicial, no aceptación integral. Autorizado para construcción; sin promociones ni publicación automática. F01 mantiene sus criterios de aceptación.

## Uso
Desde la raíz, Python 3.10+ sin dependencias:
```sh
python3 .atlas/feature-02/maintain.py audit
python3 .atlas/feature-02/maintain.py index --apply
python3 .atlas/feature-02/maintain.py repair-links --base HEAD
python3 .atlas/feature-02/maintain.py repair-links --base HEAD --apply
python3 .atlas/feature-02/maintain.py monitor
```

## Renombrar una carpeta
Usar git mv, conservar atlas-id.json con su ID. Antes del commit, ejecutar repair-links con base HEAD; después de un commit, indicar el SHA anterior al movimiento. Revisar el JSON, aplicar únicamente si corresponde, regenerar el índice y revisar git diff. Las referencias ambiguas y los destinos faltantes se informan. La reparación cubre enlaces Markdown inline simples; no anchors, enlaces externos compartidos, HTML, referencias Markdown indirectas, ni rutas no detectadas por Git. El archivo de identidad no depende de su ubicación. El índice generado no sustituye los índices contextuales existentes.

## Alcance actual
- Descubrimiento de entidades por ID, detección de IDs duplicados, índice regenerable y auditoría de enlaces locales.
- Reparación conservadora de enlaces ante renombres reconocidos por Git; dry run predeterminado.
- Monitor de SHA de fuentes GitHub públicas permitidas; sin ingesta, sin credenciales, sin modificación de la fuente. La referencia last_sha requiere registro tras revisión.
- Detección preliminar de artefactos faltantes en patrones registrados.
- No hay scheduler activo, PR automático, motor IA, generación de diagramas, actualización OSCAL ni publicación entre niveles. Pendientes de completar y validar. No se declara ninguna prueba ejecutada.

## Seguridad
No ejecutar contenido externo. No promover contenido ni ampliar permisos. Las recomendaciones siguen siendo no vinculantes. La revisión humana es necesaria antes de incorporar novedades y cambiar baselines.