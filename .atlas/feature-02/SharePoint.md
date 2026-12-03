# Exportación HTML para SharePoint

El exportador prepara una copia de revisión local, no publica ni modifica SharePoint. La fuente de verdad continúa en Git. El paquete de la rama SAE-En-Construccion NO está aprobado para distribución general.

## Desde el IDE
```bash
git switch SAE-En-Construccion
git pull --ff-only
python3 -m venv .venv
source .venv/bin/activate
python -m pip install markdown-it-py==3.0.0
python .atlas/feature-02/export_html.py --draft-review
```
En Windows PowerShell activar con `.venv\Scripts\Activate.ps1`. La instalación requiere acceso al índice de paquetes autorizado. No se requiere Node, API de IA, servidor ni credenciales SharePoint.

## Resultado
- dist/atlas-sharepoint/ATLAS.html: biblioteca autocontenida, navegación por anclas, CSS y gráficos integrados.
- dist/atlas-sharepoint/paginas/: páginas individuales, enlaces relativos por nombres.
- dist/atlas-sharepoint/ATLAS-paginas.zip: paquete de páginas individuales.
- No subir el directorio del repositorio, ni .atlas, ni .engineering, ni archivos de trabajo.
- Cada ejecución requiere un destino nuevo, por ejemplo --output dist/atlas-sharepoint-v2; no sobrescribe el anterior.

## SharePoint Online
1. Revisar el HTML localmente y verificar sensibilidad, clasificación, licencia, contenido, navegación y aprobación SAE/SI antes de distribuir. El exportador no certifica contenido ni filtra automáticamente datos sensibles dentro de páginas incluidas.
2. En el sitio autorizado, abrir Site Pages / Páginas del sitio.
3. Si está disponible, seleccionar Create or upload > Upload HTML page (o Upload HTML folder).
4. Para evitar problemas de enlaces relativos, empezar por ATLAS.html. Guardar como borrador y comprobar renderizado, permisos y enlaces. Publicar solo con autorización.
5. Si la opción no existe, consultar al propietario del sitio sobre Allow HTML files y disponibilidad de la funcionalidad. No habilitar custom scripts ni debilitar protecciones. Una biblioteca de documentos normal puede mostrar código o descargar HTML en lugar de ejecutarlo.

Referencia oficial: https://support.microsoft.com/en-us/sharepoint/create-edit-publish-html-pages

## Alcance
Se incluyen dominios registrados, capacidades y patrones existentes, catálogo de referencias OSA y documentos técnicos seleccionados. Las fuentes OSA se conservan en idioma original con atribución; no se declaran traducción integral ni validación. Las comunicaciones Mermaid compatibles se representan como secuencias SVG estáticas y tablas de detalle; no constituyen reproducción exacta de los límites de confianza. Los demás diagramas requieren revisión. No se exportan ontología, código de mantenimiento, registro de vacíos ni metadatos internos como archivos. Los enlaces excluidos se redirigen a una advertencia. La compatibilidad de SVG, imágenes embebidas y enlaces con el tenant debe verificarse. No hay carga automática, sincronización bidireccional ni promoción de ramas.
